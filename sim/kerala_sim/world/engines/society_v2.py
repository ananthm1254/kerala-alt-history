"""K4 society v2 (sim/design/D37-society-v2.md, D27 phase 4), first cut. Phase `social`, after households, community, payroll, monthly.
Off to 1958, shadow from 1959-01. Communities: savarna, avarna, dalit, christian, muslim (politics' `bonded` = dalit).

Each month (A-CS-*, sim/ENGINES.md):
  gaps       income per head ratio by community (households.month) against the mean; savarna's threat = the fall of its ratio over 5 years
  exclusion  X (avarna, dalit; 1 at the opening): X falls with literacy gains and enforcement, rises with savarna's threat (A-CS-3)
  hurt       caste hurt = the opening's exclusion term x X + its gap term x (1 + change in the gap / gap_ref); religion hurt = 0.02 x tension index (A-CS-7, 8)
  tension    T by pair (hindu-muslim, hindu-christian, christian-muslim): decays, rises with both sides' organisation pressure and riot
             memory; communal_mult = (T / T0)^k (A-CS-5)
  posts      payroll's filled posts by community: separations, recruitment by quota (levers, 0) then an open merit pool (A-CS-4, 9)

Links: `channels`. Not built yet (D37 section 9): the division dimension, education and land gaps, the politics, endorse,
tension_hazards, org_hurt, org_membership, agitation, reservation (as a live act), edu_admissions, firms_tension and j1 links, new
organisation proposals.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay

FILE = paths.SIM / "params" / "society_v2.yaml"
COMS = ("savarna", "avarna", "dalit", "christian", "muslim")
PAIRS = {"hindu_muslim": (("savarna", "avarna", "dalit"), ("muslim",)), "hindu_christian": (("savarna", "avarna", "dalit"), ("christian",)),
         "christian_muslim": (("christian",), ("muslim",))}
ORG_COM = {"org:nss": "savarna", "org:kerala-brahmana-sabha": "savarna", "org:sndp": "avarna", "org:dalit-bodies": "dalit",
           "org:church-syro-malabar": "christian", "org:church-latin": "christian", "org:church-orthodox": "christian",
           "org:muslim-league": "muslim", "org:samastha": "muslim"}


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "society_v2", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


def pressure_by_com(pressure: dict) -> dict:
    out = {c: 0.0 for c in COMS}
    for org, v in (pressure or {}).items():
        c = ORG_COM.get(org)
        if c:
            out[c] += float(v)
    return out


def tension_step(T: dict, R: dict, pc: dict, p: dict) -> dict:
    t = p["tension"]
    dec = math.exp(-1.0 / float(t["tau_months"]))
    out = {}
    for k, (a, b) in PAIRS.items():
        pa, pb = sum(pc[c] for c in a), sum(pc[c] for c in b)
        out[k] = T[k] * dec + float(t["a_org"]) * pa * pb + float(t["a_mem"]) * R.get(k, 0.0) / 12.0 + float(t["floor"]) * (1.0 - dec)
    return out


def steady(pc: dict, p: dict) -> dict:
    """A-CS-5: the opening tension is the steady state of today's organisation pressure with no riot memory (index 1 at the opening)."""
    t = p["tension"]
    dec = math.exp(-1.0 / float(t["tau_months"]))
    out = {}
    for k, (a, b) in PAIRS.items():
        pa, pb = sum(pc[c] for c in a), sum(pc[c] for c in b)
        out[k] = float(t["a_org"]) * pa * pb / (1.0 - dec) + float(t["floor"])
    return out


def merit_pool(shares: dict, ratios: dict, k: float) -> dict:
    w = {c: shares[c] * max(ratios.get(c, 1.0), 1e-6) ** k for c in shares}
    s = sum(w.values())
    return {c: v / s for c, v in w.items()}


class SocietyV2(BaseEngine):
    key = "society_v2"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("households", "community", "payroll", "society")
    reads = ("households.month", "~community.pressure", "~payroll.year", "~demography.N", "~society.literacy")
    writes = ("society_v2.month",)
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None

    def _shares(self, world) -> dict:
        N = _get(world, "~demography.N", self.key, None)
        if N is None:
            return {"savarna": 0.18, "avarna": 0.32, "dalit": 0.09, "christian": 0.23, "muslim": 0.17}
        t = np.asarray(N).sum(axis=(0, 1, 2, 3))
        return {c: float(t[i] / t.sum()) for i, c in enumerate(COMS)}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        hm = _get(world, "households.month", self.key, {}) or {}
        inc = hm.get("income_head_by_community") or [1.0] * 5
        shares = self._shares(world)
        mean = sum(shares[c] * float(inc[i]) for i, c in enumerate(COMS))
        ratio = {c: float(inc[i]) / mean if mean > 0 else 1.0 for i, c in enumerate(COMS)}
        gap = {c: max(0.0, 1.0 - ratio[c]) for c in COMS}
        lit = float(_get(world, "~society.literacy", self.key, 0.0) or 0.0)
        pc = pressure_by_com(_get(world, "~community.pressure", self.key, {}) or {})
        cad = ((_get(world, "~payroll.year", self.key, {}) or {}).get("cadres") or {})
        posts_tot = sum(float(v.get("posts", 0.0) or 0.0) for v in cad.values())
        if self.st is None:
            pool = merit_pool(shares, ratio, float(p["posts"]["pool_exponent"]))
            T0 = steady(pc, p)
            self.st = {"X": {"avarna": 1.0, "dalit": 1.0}, "gap0": {c: gap[c] for c in COMS}, "T": dict(T0), "T0": dict(T0),
                       "R": {k: 0.0 for k in PAIRS}, "ratio_hist": [ratio["savarna"]], "lit_prev": lit, "posts": {c: posts_tot * pool[c] for c in COMS}, "gap_s": dict(gap),
                       "year": tick.year}
        st = self.st
        e = p["exclusion"]
        if tick.month == 1 and tick.year != st["year"]:
            st["year"] = tick.year
            st["ratio_hist"] = (st["ratio_hist"] + [ratio["savarna"]])[-6:]
            dlit = max(0.0, lit - st["lit_prev"])
            st["lit_prev"] = lit
            threat = max(0.0, st["ratio_hist"][0] - st["ratio_hist"][-1])
            for c in st["X"]:
                x = st["X"][c]
                st["X"][c] = max(0.0, x - (float(e["k_edu"]) * dlit + float(e["k_law"]) * float(e["enforcement"])) * x + float(e["k_back"]) * threat)
        threat = max(0.0, st["ratio_hist"][0] - st["ratio_hist"][-1])
        a = 1.0 / float(p["hurt"]["gap_smooth_months"])                      # the income gap smoothed over the seasons
        st["gap_s"] = {c: (1 - a) * st["gap_s"].get(c, gap[c]) + a * gap[c] for c in COMS}
        gap = st["gap_s"]
        if sum(st["posts"].values()) <= 0 and posts_tot > 0:                 # payroll publishes its first year after the opening month
            pool0 = merit_pool(shares, ratio, float(p["posts"]["pool_exponent"]))
            st["posts"] = {c: posts_tot * pool0[c] for c in COMS}
        # tension and memory (A-CS-5)
        half = float(p["tension"]["memory_years"]) * 12.0
        st["R"] = {k: v * 0.5 ** (1.0 / half) for k, v in st["R"].items()}
        raw = tension_step(st["T"], st["R"], pc, p)
        st["T"] = raw
        ref = float(p["tension"].get("index_ref_product", 0.0) or 0.0)
        if ref > 0:                                                          # A-CS-5b (fix from 1960-01): excess over a normal mobilisation, not over a near-zero opening
            dec = math.exp(-1.0 / float(p["tension"]["tau_months"]))
            t_ref = float(p["tension"]["a_org"]) * ref / (1.0 - dec) + float(p["tension"]["floor"])
            idx = {k: 1.0 + (st["T"][k] - st["T0"][k]) / max(st["T0"][k], t_ref) for k in PAIRS}
        else:
            idx = {k: st["T"][k] / st["T0"][k] for k in PAIRS}
        mult = {k: idx[k] ** float(p["tension"]["k_haz"]) for k in PAIRS}
        # hurt (A-CS-7, 8)
        h = p["hurt"]
        caste = {c: float(h[c]["exclusion"]) * st["X"][c] + float(h[c]["gap"]) * max(0.0, 1.0 + (gap[c] - st["gap0"][c]) / float(h["gap_ref"])) for c in ("avarna", "dalit")}
        caste["savarna"] = float(h["savarna_threat"]) * threat
        religion = float(h["religion_open"]) * (sum(idx.values()) / len(idx))
        # posts (A-CS-4)
        q = p["posts"]
        sep = {c: st["posts"][c] * float(q["separation_rate"]) / 12.0 for c in COMS}
        growth = max(0.0, posts_tot - sum(st["posts"].values()))
        rec = sum(sep.values()) + growth
        quota = {c: float(q["quota"].get(c, 0.0) or 0.0) for c in COMS}
        qs = sum(quota.values())
        if qs > float(q["cap"]):
            quota = {c: v * float(q["cap"]) / qs for c, v in quota.items()}
            qs = float(q["cap"])
        pool = merit_pool(shares, ratio, float(q["pool_exponent"]))
        for c in COMS:
            st["posts"][c] += rec * (quota[c] + (1.0 - qs) * pool[c]) - sep[c]
        ptot = sum(st["posts"].values())
        post_ratio = {c: (st["posts"][c] / ptot) / shares[c] if ptot > 0 and shares[c] > 0 else 0.0 for c in COMS}
        world.put("society_v2.month", {"label": tick.label, "income_ratio": {c: round(v, 5) for c, v in ratio.items()},
                                       "exclusion": {c: round(v, 5) for c, v in st["X"].items()}, "caste_hurt": {c: round(v, 5) for c, v in caste.items()},
                                       "religion_hurt": round(religion, 5), "tension_index": {k: round(v, 5) for k, v in idx.items()},
                                       "communal_mult": {k: round(v, 5) for k, v in mult.items()}, "posts": {c: round(v, 1) for c, v in st["posts"].items()},
                                       "posts_ratio": {c: round(v, 4) for c, v in post_ratio.items()},
                                       "channels": {"caste_gap_jobs_dalit": round(post_ratio["dalit"], 4), "caste_gap_jobs_avarna": round(post_ratio["avarna"], 4),
                                                    "muslim_jobs_ratio": round(post_ratio["muslim"], 4), "exclusion_dalit": round(st["X"]["dalit"], 4),
                                                    "communal_tension_hm": round(idx["hindu_muslim"], 4)}}, self.key)
        return Result(indicators={"cs_exclusion_dalit": round(st["X"]["dalit"], 4), "cs_caste_hurt_dalit": round(caste["dalit"], 4),
                                  "cs_tension_hm": round(idx["hindu_muslim"], 4), "cs_posts_ratio_dalit": round(post_ratio["dalit"], 4),
                                  "cs_posts_ratio_muslim": round(post_ratio["muslim"], 4)},
                      assumptions=["A-CS-3", "A-CS-4", "A-CS-5", "A-CS-7", "A-CS-8", "A-CS-9"])

    def save(self, folder: Path) -> None:
        if self.st is not None:
            Path(folder).mkdir(parents=True, exist_ok=True)
            (Path(folder) / "society_v2.json").write_text(json.dumps(self.st), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "society_v2.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
