"""The elected senate (T-0078 item 1). Pure functions plus a small state dict held on ``Legislature.senate``.

STV is counted on party blocs: each party fields candidates in proportion to its strength; the Droop quota is
V/(S+1). A bloc that holds a quota elects a member and keeps its surplus; the weakest candidate is eliminated and
the votes go to the party (A-SN2) or by proximity of positions (A-SN1), with exhaustion (A-SN3). Transfers are
Claude's weak rule; there are no ballots to count.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
import yaml

from .. import paths
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "senate.yaml"
DIVS = ("travancore", "cochin", "malabar", "canara")


@lru_cache(maxsize=1)
def load() -> dict:
    return dict(yamlcache.load(PATH)["values"])


def _move(pool, active, pos, k, amt, stay, C):
    """Move ``amt`` votes out of bloc k: a share ``stay`` back into k, the rest by proximity to other active blocs,
    less the exhausted share."""
    others = [j for j in sorted(active) if j != k]
    w = {j: math.exp(-float(np.linalg.norm(np.asarray(pos[k], float) - np.asarray(pos[j], float))) / C["tau"]) for j in others}
    s = sum(w.values())
    pool[k] -= amt
    pool[k] += amt * stay
    rest = amt * (1 - stay) * (1 - C["exhaust"])
    if s > 0:
        for j, x in w.items():
            pool[j] += rest * x / s


def stv_count(votes: dict, pos: dict, seats: int, C: dict) -> dict:
    """Seats by party from first-preference ``votes`` {party: v} for ``seats`` seats. Deterministic."""
    votes = {k: float(v) for k, v in votes.items() if v > 0}
    tot = sum(votes.values())
    out = {k: 0 for k in votes}
    if tot <= 0 or seats <= 0:
        return out
    q = tot / (seats + 1)
    pool = dict(votes)
    cands = {k: min(seats, int(math.ceil(v / q)) + 1) for k, v in votes.items()}
    active = set(votes)
    guard = 0
    while sum(out.values()) < seats and active and guard < 2000:
        guard += 1
        left = seats - sum(out.values())
        k = max(sorted(active), key=lambda j: pool[j])
        if pool[k] >= q - 1e-9 and cands[k] > 0:
            out[k] += 1
            cands[k] -= 1
            pool[k] -= q
            if cands[k] == 0:
                _move(pool, active, pos, k, max(pool[k], 0.0), 0.0, C)
                active.discard(k)
            continue
        if sum(cands[j] for j in active) <= left:
            for j in sorted(active):
                out[j] += min(cands[j], seats - sum(out.values()))
            break
        k = min(sorted(active), key=lambda j: pool[j] / max(cands[j], 1))
        amt = pool[k] / max(cands[k], 1)
        cands[k] -= 1
        _move(pool, active, pos, k, amt, C["within_party"] if cands[k] > 0 else 0.0, C)
        if cands[k] == 0:
            _move(pool, active, pos, k, max(pool[k], 0.0), 0.0, C)
            active.discard(k)
    return out


def division_votes(pw, rng, C: dict) -> dict:
    """{division: {party: votes}} from the politics world's expected vote this month, with small log-normal noise."""
    sh, w = pw.intention_cells()
    keys = [p.key for p in pw.parties]
    act = np.array([p.active for p in pw.parties])
    out = {}
    for d, name in enumerate(DIVS):
        m = np.asarray(pw.E.div) == d
        v = (np.asarray(sh)[m] * np.asarray(w)[m][..., None]).sum(tuple(range(np.asarray(sh).ndim - 1))) * act
        tot = v.sum()
        if tot <= 0:
            continue
        s = v / tot
        s = s * np.exp(rng.normal(0.0, C["noise_sd"], len(s)))
        s = s / s.sum()
        out[name] = {k: float(x) for k, x in zip(keys, s) if x >= C["min_share"]}
    return out


def class_sizes(C: dict) -> dict:
    """Seats that retire at the first three-year mark, by division: n // 2, the odd seats going alternately to the
    first and second batches in the order Cochin, Malabar (A-SN6, weak)."""
    out, flip = {}, True
    for d in DIVS:
        n = C["seats"][d]
        out[d] = n // 2 + (1 if (n % 2 and flip) else 0)
        if n % 2:
            flip = not flip
    return out


def _name_members(members: list, pw, year: int, rng, held: frozenset = frozenset()) -> None:
    """A-SN10 (2026-11-03): give each new senator a person from the politicians registry. An elected senator is a member of his party
    who sat or stood for a seat in his division and holds no Assembly seat; if none is left, a new person (◆). A nominee is a new
    public figure (◆) of the appointing party's communities. Each is noted in the registry. `held` (V3-322): pids of senators who keep their seats;
    none of them is named again (no person holds two Senate seats)."""
    import pandas as pd
    from ..politics import candidates as cand
    reg = getattr(pw, "reg", None)
    if reg is None or members is None:
        return
    sitting = {v.get("pid") for v in (getattr(pw, "members", {}) or {}).values()}
    taken = set(sitting) | {m.get("pid") for m in members if m.get("pid")} | set(held)
    seat_div = dict(zip(pw.E.seats["name"], pw.E.seats["division"])) if getattr(pw, "E", None) is not None else {}
    for m in members:
        if m.get("pid"):
            continue
        party, d = m["party"], m["division"]
        pool = reg[(reg.party == party) & (reg.status == "active") & (~reg.pid.isin(taken))]
        if d != "nominated":
            in_div = pool[pool.seats.fillna("").map(lambda s: any(seat_div.get(x.split(":", 1)[-1]) == d for x in str(s).split(";") if x))]
            pool = in_div if len(in_div) else pool.iloc[0:0]
        if len(pool):
            i = pool.index[int(rng.integers(len(pool)))]
        else:
            comms = reg[reg.party == party].community
            comm = str(rng.choice(comms.to_numpy())) if len(comms) else "savarna"
            region = "canara" if d == "canara" else ""
            row = cand.new_person(reg, rng, comm, party, year, region)
            reg = pd.concat([reg, pd.DataFrame([row])], ignore_index=True)
            i = reg.index[-1]
        kind = "nominated senator" if d == "nominated" else f"senator for {d.capitalize()}"
        note = str(reg.at[i, "note"] or "")
        reg.at[i, "note"] = (note + "; " if note else "") + f"{kind} {year}-{m['term_end'][:4]}"
        m["pid"], m["name"] = reg.at[i, "pid"], reg.at[i, "name"]
        taken.add(m["pid"])
    pw.reg = reg


def hold_election(leg, pw, year: int, month: int, rng, first: bool, bar_held: bool = False, seats_override: dict | None = None) -> list[dict]:
    """Elect the senate (every seat at the first election) or the retiring half; update ``leg.senate`` and the
    House's council. Returns event dicts in the legislature's wording style. ``bar_held`` (V3-322, Core v3 from 1962): a sitting senator
    who keeps his seat is not drawn again for a new one. ``seats_override`` (V3-344, reapportionment): {division: seats this election fills}, in place of the
    seats whose terms end."""
    C = load()
    house = leg.house
    iso = f"{year}-{month:02d}-01"
    dv = division_votes(pw, rng, C)
    pos = {k: (v.get("pos") if v.get("pos") is not None else house.electorate_mean) for k, v in house.parties.items()}
    sen = getattr(leg, "senate", None) or {"members": [], "history": []}
    retire = class_sizes(C)
    keep = list(sen["members"])
    new, lots = [], {}
    for d in DIVS:
        if d not in dv:
            continue
        if first:
            seats = C["seats"][d]
        else:
            seats = sum(1 for m in keep if m["division"] == d and m["term_end"] <= iso[:7])
            keep = [m for m in keep if not (m["division"] == d and m["term_end"] <= iso[:7])]
            if seats_override is not None and d in seats_override:
                seats = int(seats_override[d])
        votes = {k: v for k, v in dv[d].items() if k in pos}
        res = stv_count(votes, pos, seats, C)
        lots[d] = res
        mine = [{"party": k, "pos": [float(x) for x in pos[k]], "division": d, "kind": "senator"}
                for k, s in sorted(res.items()) for _ in range(s)]
        if first:                                              # the lot, seeded: which seats take the short term
            order = list(rng.permutation(len(mine)))
            for rank, j in enumerate(order):
                mine[j]["term_end"] = f"{year + 3}-{month:02d}" if rank < retire[d] else f"{year + 6}-{month:02d}"
        else:
            for m in mine:
                m["term_end"] = f"{year + 6}-{month:02d}"
        new += mine
    # A-SN9 (user 2026-11-03): nominated senators, on the advice of the government of the day: the party of the largest governing
    # party; six-year terms by halves; they vote with the party that appointed them, even after it leaves office
    n_nom = int(C.get("nominated", 0))
    if n_nom:
        gov = [k for k in (house.gov or []) if k in pos]
        adv = max(gov, key=lambda k: sum(1 for m in house.members if m.party == k)) if gov else None
        if first:
            seats_nom = n_nom
        else:
            seats_nom = sum(1 for m in keep if m.get("kind") == "nominee" and m["term_end"] <= iso[:7])
            keep = [m for m in keep if not (m.get("kind") == "nominee" and m["term_end"] <= iso[:7])]
        if adv is not None and seats_nom:
            noms = [{"party": adv, "pos": [float(x) for x in pos[adv]], "division": "nominated", "kind": "nominee"} for _ in range(seats_nom)]
            if first:
                order = list(rng.permutation(len(noms)))
                for rank, j in enumerate(order):
                    noms[j]["term_end"] = f"{year + 3}-{month:02d}" if rank < int(C["nominated_short"]) else f"{year + 6}-{month:02d}"
            else:
                for m in noms:
                    m["term_end"] = f"{year + 6}-{month:02d}"
            new += noms
            lots["nominated"] = {adv: seats_nom}
    _name_members(new, pw, year, np.random.default_rng([year, month, 10]), frozenset(m.get("pid") for m in keep if m.get("pid")) if bar_held else frozenset())      # its own stream: naming moves no other draw
    sen["members"] = keep + new
    sen["history"].append({"iso": iso, "first": first, "by_division": {d: dict(r) for d, r in lots.items()}})
    leg.senate = sen
    house.council = [dict(m) for m in sen["members"]]
    house.council_mode = "senate"
    tot = house.council_seats()
    short = lambda k: house.parties.get(k, {}).get("short", k)
    txt = ", ".join(f"{short(k)} {v}" for k, v in sorted(tot.items(), key=lambda kv: -kv[1]))
    nom_txt = ""
    if "nominated" in lots:
        (k, v), = lots["nominated"].items()
        nom_txt = f" The Maharaja nominates {v} senators on the advice of the government ({short(k)})."
    text = (f"The first elections to the Senate are held by single transferable vote in the four divisions.{nom_txt} The {len(house.council)} "
            f"senators sit as: {txt}." if first else
            f"The half of the Senate that retires this year is elected by single transferable vote.{nom_txt} The Senate now stands: {txt}.")
    return [{"date": "1 March", "iso": iso, "section": "politics", "marker": f"(S: {leg.run_id})", "run_id": leg.run_id,
             "importance": "high", "links": [], "text": text}]
