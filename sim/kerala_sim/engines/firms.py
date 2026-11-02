"""Firms engine (v1, 2026-10-19): the modern sector's capital, who owns it, and how Kerala business groups form.

User directions for 1888-1947: (2) private companies take precedence while the state's involvement keeps growing;
(3) socialist and similar ideas give the state a larger hand: zaibatsu-type groups exist but smaller, and state
enterprises hold much of the economy (mixing IRI, Prussian state railways and mines, Vattenfall, French and Austrian
nationalisations).

Model (assumption-based; sector table in ``params/firms.yaml``)
-------------------------------------------------------------
* Each sector's **private** capital grows by investment ``I_s = K_s * (delta + g_s(t) * credit^e) * pol_s * eps`` (g_s from real-world trends: rubber boom, cashew from the 1920s, the Depression), split between owner types by
  the sector's base shares, re-weighted by policy: Kerala-first concessions, a Kerala capital-class index (bank
  deposits and literacy), and war (enemy property, closed markets).
* **State** capital enters through explicit policy (period scripts): model factories, railways, mines, power,
  the industrial bank, a reconstruction institute, joint ventures. Once held, a state stake reinvests its pro-rata
  share of the sector's investment like any owner (A-FI7). State enterprises earn a logged return that the
  fiscal block books as revenue.
* **Kerala groups**: new Kerala investment comes in chunks; each chunk goes to an existing group with probability
  proportional to size^beta (x affinity if the group is already in the sector) or founds a new group (A-FI3: a Yule
  process, which gives the skewed sizes of real business groups). A new group's community is drawn from the sector's
  weights (A-FI4).
* **Bank deposits** / GDP relax toward 0.03 + 0.2 x literacy (x1.4 with a state industrial bank); private investment
  scales with (d / d0)^0.4 (A-FI5). A **bank panic** has a yearly hazard 0.02 x exp(4 x export-price fall below 1) x
  leverage; in a panic each group with a bank loses a drawn share of its capital, which policy either lets be sold
  off or transfers to a state holding (A-FI6).

Outputs: capital by sector x owner, factory and estate employment, the state share of modern capital, the groups'
sizes, sectors and communities.
"""
from __future__ import annotations

import numpy as np
import yaml

from kerala_sim import yamlcache

from ..paths import SIM

OWNERS = ("eur", "kerala", "state", "mission", "outside", "coop")


def load_params(path=None) -> dict:
    return yamlcache.load(path or SIM / "params" / "firms.yaml")


def growth(sec: dict, y: int) -> float:
    for a, b, g in sec["growth"]:
        if a <= y <= b:
            return float(g)
    return 0.0


def init(p: dict, year: int) -> dict:
    st = {"year": year, "K": {}, "groups": [], "d": p["params"]["d0"], "panics": [], "next_id": 1}
    for s, sec in p["sectors"].items():
        st["K"][s] = {o: sec["K"] * sec["own"].get(o, 0.0) for o in OWNERS}
    # the Kerala share of the 1888 stock starts as a handful of small family firms (one per 5 lakh, at least one)
    rng = np.random.default_rng(1888)
    for s, sec in p["sectors"].items():
        k = st["K"][s]["kerala"]
        n = max(1, int(round(k / 5))) if k > 0 else 0
        for _ in range(n):
            _new_group(st, rng, p, s, k / n, year)
    return st


def _new_group(st, rng, p, sector, size, year):
    comm = p["sectors"][sector]["comm"]
    c = rng.choice(list(comm), p=np.array(list(comm.values())) / sum(comm.values()))
    g = {"id": st["next_id"], "founded": year, "community": str(c), "home": sector, "K": {sector: size}, "bank": False,
         "alive": True}
    st["next_id"] += 1
    st["groups"].append(g)
    return g


def _alloc_kerala(st, rng, p, sector, amount, year):
    pp = p["params"]
    n = max(1, int(amount / pp["chunk"]))
    unit = amount / n
    p_new = pp["p_new"] * (0.6 if year > 1920 else 1.0)
    for _ in range(n):
        alive = [g for g in st["groups"] if g["alive"]]
        if not alive or rng.random() < p_new:
            _new_group(st, rng, p, sector, unit, year)
            continue
        w = np.array([sum(g["K"].values()) ** pp["beta"] * (pp["affinity"] if sector in g["K"] else 1.0) for g in alive])
        g = alive[int(rng.choice(len(alive), p=w / w.sum()))]
        g["K"][sector] = g["K"].get(sector, 0.0) + unit


def step(st: dict, p: dict, rng, y: int, policy: dict, lit: float, gdp_real: float, tot: float) -> dict:
    """One year. ``policy``: ``pol`` {sector: multiplier on private investment}, ``own_w`` {owner: multiplier on new
    shares}, ``own_w_sector`` {sector: {owner: multiplier}}, ``state_inv`` {sector: lakh 1913 Rs this year},
    ``state_bank`` (bool), ``rescue`` ('state' | 'sell') for panics, ``banks_allowed`` (bool), ``seize`` {sector:
    share of 'eur'/'mission' capital moved to 'state' or 'kerala' this year, as (owner_from, owner_to, share)}.
    ``gdp_real`` Kerala GDP in lakh 1913 Rs. Returns a summary row."""
    pp = p["params"]
    d_target = (0.03 + 0.2 * lit) * (1.4 if policy.get("state_bank") else 1.0)
    st["d"] += 0.08 * (d_target - st["d"])
    credit = (st["d"] / pp["d0"]) ** pp["credit_elast"]
    inv = {o: 0.0 for o in OWNERS}
    to_state = 0.0
    for s, sec in p["sectors"].items():
        K = st["K"][s]
        if "seed" in sec and y == sec["seed"][0]:
            for o, sh in sec["own"].items():
                K[o] += sec["seed"][1] * sh
            if sec["own"].get("kerala"):
                _alloc_kerala(st, rng, p, s, sec["seed"][1] * sec["own"]["kerala"], y)
        for (fr, to, sh) in policy.get("seize", {}).get(s, []):
            moved = K[fr] * sh
            K[fr] -= moved; K[to] += moved
            if to == "state":
                to_state += moved
            if fr == "kerala":                     # the groups lose the same share of their holdings in the sector
                for g in st["groups"]:
                    if s in g["K"]:
                        g["K"][s] *= (1 - sh)
            if to == "kerala":
                _alloc_kerala(st, rng, p, s, moved, y)
        priv = sum(v for o, v in K.items() if o != "state")
        st_share = K["state"] / (priv + K["state"]) if (priv + K["state"]) > 0 else 0.0
        for o in OWNERS:
            K[o] *= (1 - pp["delta"])
        for g in st["groups"]:
            if s in g["K"]:
                g["K"][s] *= (1 - pp["delta"])
        g_s = growth(sec, y)
        if priv + K["state"] > 0:
            # review fixes (2026-10-19): credit amplifies only demand-led growth, not replacement; every owner, the
            # state included, reinvests its pro-rata share (A-FI7), so a state stake neither shrinks nor grows by itself
            I_all = max(0.0, (priv + K["state"]) * (pp["delta"] + g_s * (credit if g_s > 0 else 1.0)) * policy.get("pol", {}).get(s, 1.0)
                        * float(rng.lognormal(0, pp["sigma"])))
            K["state"] += I_all * st_share; inv["state"] += I_all * st_share
            I = I_all * (1 - st_share)
            w = {o: sec["new"].get(o, 0.0) * policy.get("own_w", {}).get(o, 1.0)
                 * policy.get("own_w_sector", {}).get(s, {}).get(o, 1.0) for o in OWNERS if o not in ("state", "coop")}
            tot_w = sum(w.values()) or 1.0
            cs = policy.get("coop_share", {}).get(s, 0.0)        # co-operatives take a fixed share of new investment
            w = {o: (1 - cs) * wv / tot_w for o, wv in w.items()}; w["coop"] = cs; tot_w = 1.0
            for o, wv in w.items():
                add = I * wv / tot_w
                K[o] += add; inv[o] += add
                if o == "kerala" and add > 0:
                    _alloc_kerala(st, rng, p, s, add, y)
        for o, add in policy.get("priv_inv", {}).get(s, {}).items():     # explicit private partners (joint ventures)
            K[o] += add; inv[o] += add
            if o == "kerala":
                _alloc_kerala(st, rng, p, s, add, y)
        si = policy.get("state_inv", {}).get(s, 0.0)
        K["state"] += si; inv["state"] += si
    # bank panic (A-FI6)
    banks = [g for g in st["groups"] if g["alive"] and g["bank"]]
    lev = min(2.0, st["d"] / pp["d0"] / 2)
    hz = min(0.6, 0.02 * np.exp(4 * max(0.0, 1 - tot)) * lev) if policy.get("banks_allowed", True) and banks else 0.0
    panic = None
    if banks and rng.random() < hz:
        panic = {"year": y, "hazard": hz, "failed": [], "to_state": 0.0}
        for g in banks:
            if rng.random() < 0.35:                     # a third of the banking groups fail
                lost = 0.6
                moved = 0.0
                for s in list(g["K"]):
                    m = g["K"][s] * lost
                    g["K"][s] -= m
                    st["K"][s]["kerala"] -= m
                    if policy.get("rescue") == "state":
                        st["K"][s]["state"] += m; moved += m
                    else:
                        st["K"][s]["eur" if s in ("plantations", "rubber", "coir") else "outside"] += m * 0.5
                        st["K"][s]["kerala"] += m * 0.5
                        _alloc_kerala(st, rng, p, s, m * 0.5, y)
                g["bank"] = False
                if sum(g["K"].values()) < 1.0:
                    g["alive"] = False
                panic["failed"].append(g["id"]); panic["to_state"] += moved
        st["d"] *= 0.7
        st["panics"].append(panic)
    # groups found or buy banks as they grow (a group above 20 lakh opens a bank with 15% a year)
    for g in st["groups"]:
        if g["alive"] and not g["bank"] and sum(g["K"].values()) > 20 and rng.random() < 0.15 and policy.get("banks_allowed", True):
            g["bank"] = True
    tot_by = {o: sum(st["K"][s][o] for s in st["K"]) for o in OWNERS}
    modern = sum(tot_by.values())
    emp = sum(sum(st["K"][s].values()) * p["sectors"][s]["labour"] for s in st["K"])
    st["year"] = y + 1
    return {"year": y, "modern_K": modern, **{f"K_{o}": v for o, v in tot_by.items()},
            "state_share": tot_by["state"] / modern if modern else 0.0, "employment": emp,
            "invest_private": sum(v for o, v in inv.items() if o != "state"), "invest_state": inv["state"],
            "invest_share": sum(inv.values()) / gdp_real if gdp_real else 0.0, "deposits_gdp": st["d"],
            "panic_hazard": hz, "panic": bool(panic), "n_groups": sum(1 for g in st["groups"] if g["alive"]),
            "seized_to_state": to_state}


def top_groups(st: dict, n: int = 10) -> list:
    alive = [g for g in st["groups"] if g["alive"]]
    alive.sort(key=lambda g: -sum(g["K"].values()))
    return [{"id": g["id"], "founded": g["founded"], "community": g["community"], "home": g["home"],
             "K": round(sum(g["K"].values()), 2), "sectors": {s: round(v, 2) for s, v in sorted(g["K"].items(), key=lambda kv: -kv[1]) if v > 0.2},
             "bank": g["bank"]} for g in alive[:n]]
