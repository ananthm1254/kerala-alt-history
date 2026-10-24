"""Demography v2 in the World (T-0043, deep simulation A-5b): the cohort kit on the array demography.N[t, u, a, s, c]
(80 taluk slots x 3 settlement classes x 101 ages x 2 sexes x 5 communities), conditioned to canon 1949-51 and then
native. It stays in shadow until the user promotes it (no canon engine reads it). Offsets are solved inside bounds and
logged; an offset outside its bounds is used and written as a clash, never clipped (D7 section 3-4).

Assumptions (registered in collab/reports/T-0043.md): A-DM2-1 one age-sex shape for every place; A-DM2-2 taluk x group
totals by IPF on the 2011 shares; A-DM2-3 education grades placeholder; A-DM2-4 activity shares; A-DM2-5 one base rate set
for all divisions; A-DM2-6 town and city shares held at their 1951 values; A-DM2-7 conversions moved before solving;
A-DM2-8 the solve runs on division aggregates (the dynamics are linear and the rates equal in every place);
A-DM2-9 age, sex and community mixes in towns equal the taluk's; A-DM2-10 started late."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ... import paths
from ...politics import geography
from ...politics.params import DEFAULTS as POLITICS_DEFAULTS
from .. import crosswalk
from ..contract import BaseEngine, Result, Tick
from ..kits.cohort import A, Cohort, MonthOut, Rates, mx_from_e0

DIVS = ("travancore", "cochin", "malabar", "canara")
GROUPS = ("hindu", "christian", "muslim")
COMMS = crosswalk.COMMUNITIES                 # savarna, avarna, dalit, christian, muslim
HINDU_C = (0, 1, 2)
N_SLOTS, N_CLASS = crosswalk.N_SLOTS, 3       # classes: rural, town, city
P_UNITS = N_SLOTS * N_CLASS
KICKOFF = paths.RUNS / "kickoff-1949-preview-s1949" / "kickoff.json"
APPROVED_POP = paths.RUNS / "world-1951-03_1951-12-month-1951-s1951" / "world_approved" / "population" / "population.json"
APPROVED_WORLD = paths.RUNS / "world-1951-03_1951-12-month-1951-s1951" / "world_approved" / "world.json"


def load_cfg() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "demography_v2.yaml").read_text(encoding="utf-8"))


def load_conditioning() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "conditioning.yaml").read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------------- canon anchors
def canon_anchors() -> dict:
    """The canon figures this engine is conditioned to (T-0043 'What canon gives'):
    {"jan": {year: {div: {group: persons}}} for 1 Jan 1949 .. 1952, "flows_1949": {div: {...births, deaths, conversions}},
     "vitals": {1950: {...}, 1951: {...}}}. 1 Jan 1949 and the 1949 flows come from the 1949 kickoff, 1 Jan 1950 from
    its jan1950_groups, 1 Jan 1951 and 1952 from the approved 1951 World's population state."""
    k = json.loads(KICKOFF.read_text(encoding="utf-8"))["demography"]
    flows = {r["unit"]: r for r in k["flows_1949"]}
    jan = {1949: {d: {g: float(flows[d][g]) for g in GROUPS} for d in DIVS},
           1950: {d: {g: float(k["jan1950_groups"][d][g]) for g in GROUPS} for d in DIVS}}
    pop = json.loads(APPROVED_POP.read_text(encoding="utf-8"))
    for y in (1950, 1951):
        nxt = pop["groups_by_year"][str(y)]["next"]
        jan[y + 1] = {d: {g: float(nxt[d][g]) for g in GROUPS} for d in DIVS}
    return {"jan": jan, "flows_1949": flows,
            "vitals": {int(y): {"births": float(v["births"]), "deaths": float(v["deaths"])} for y, v in pop["vitals"].items()}}


# ------------------------------------------------------------------------------------------------------- places
class Geo:
    """The 76 taluks of the base map in slot order (crosswalk.taluk_slots(1949)) with the columns the build needs."""

    def __init__(self) -> None:
        base = geography.load_base()
        slots = crosswalk.taluk_slots(1949)
        self.base = base.reset_index(drop=True)
        self.slot = np.array([slots[t] for t in self.base.taluk_id])
        self.div = np.array([DIVS.index(d) for d in self.base.division])
        self.name = list(self.base.taluk)
        self.by_name = {n: i for i, n in enumerate(self.name)}
        slot_div = np.full(N_SLOTS, -1)
        slot_div[self.slot] = self.div
        self.slot_div = slot_div                  # division index (0..3) of each slot, -1 for the four reserved slots


def census_shape(cfg: dict) -> np.ndarray:
    """(A, 2) age-sex shape summing to 1 (A-DM2-1): Census 1951 Kerala 10-year groups split evenly into single years."""
    c = cfg["initial"]
    df = pd.read_csv(paths.SIM / "data" / "manual" / c["census_age_csv"])
    k = df[(df.year == c["census_year"]) & (df.region == c["region"])]
    groups = [("0-4", 0, 5), ("5-9", 5, 10), ("10-14", 10, 15), ("15-24", 15, 25), ("25-34", 25, 35), ("35-44", 35, 45),
              ("45-54", 45, 55), ("55-64", 55, 65), ("65-74", 65, 75), ("75+", 75, 101)]
    shape = np.zeros((A, 2))
    for grp, s, e in groups:
        for sex_i, code in ((0, "f"), (1, "m")):
            shape[s:e, sex_i] = float(k[(k.age_group == grp) & (k.sex == code)]["persons"].iloc[0]) / (e - s)
    for sex_i, code in ((0, "f"), (1, "m")):
        shape[:, sex_i] += float(k[(k.age_group == "Age not stated") & (k.sex == code)]["persons"].iloc[0]) / A
    return shape / shape.sum()


def taluk_group_totals(geo: Geo, div_groups: dict, iters: int = 400) -> np.ndarray:
    """(76, 3) persons by taluk x (hindu, christian, muslim) (A-DM2-2): the 2011 population share of the taluk times its
    religion columns, fitted by IPF to the canon division x group totals (columns exact, rows to 1e-9 or better)."""
    base = geo.base
    M = np.zeros((len(base), 3))
    for g, col in enumerate(GROUPS):
        M[:, g] = base.pop2011.to_numpy() * base[col].to_numpy()
    out = np.zeros_like(M)
    for d, dname in enumerate(DIVS):
        idx = np.where(geo.div == d)[0]
        target_g = np.array([div_groups[dname][g] for g in GROUPS])
        w = base.pop2011.to_numpy()[idx]
        target_t = target_g.sum() * w / w.sum()
        m = M[idx].copy()
        for _ in range(iters):
            m *= (target_t / np.maximum(m.sum(1), 1e-300))[:, None]
            m *= (target_g / np.maximum(m.sum(0), 1e-300))[None, :]
        out[idx] = m
    return out


def community_split(geo: Geo, tg: np.ndarray) -> np.ndarray:
    """(76, 5) persons by taluk x (savarna, avarna, dalit, christian, muslim): dalit = sc share capped at hindu, the rest
    of the Hindus split by politics hindu_split[division] (A-PO-E2)."""
    base = geo.base
    hs = POLITICS_DEFAULTS["hindu_split"]
    out = np.zeros((len(base), 5))
    for i, r in enumerate(base.itertuples()):
        h = tg[i, 0]
        sc_share = min(float(r.sc), float(r.hindu)) / float(r.hindu) if r.hindu > 0 else 0.0
        dalit = h * sc_share
        rest = h - dalit
        f = hs[r.division]
        out[i] = [rest * f, rest * (1 - f), dalit, tg[i, 1], tg[i, 2]]
    return out


def town_shares(geo: Geo, cfg: dict, taluk_pop_1951: np.ndarray) -> tuple[np.ndarray, dict]:
    """(76, 2) town and city share of each taluk (A-DM2-6): the 1951 town populations / the taluk population. Returns
    (shares, info) with info = {"placed": n, "unplaced": [...], "capped": [taluk, ...], "by_taluk": {taluk: {...}}}."""
    s = cfg["settlement"]
    towns = pd.read_csv(paths.SIM / "data" / "manual" / s["towns_csv"])
    city_of = {t: c for c, ts in s["cities"].items() for t in ts}
    table = cfg["towns_to_taluk"]
    town_pop = np.zeros(len(geo.name))
    city_pop = np.zeros(len(geo.name))
    placed, unplaced = 0, []
    for r in towns.itertuples():
        tname = table.get(r.town)
        if tname is None or tname not in geo.by_name:
            unplaced.append(r.town)
            continue
        i = geo.by_name[tname]
        if r.town in city_of:
            city_pop[i] += r.population
        else:
            town_pop[i] += r.population
        placed += 1
    share = np.stack([town_pop, city_pop], axis=1) / np.maximum(taluk_pop_1951, 1.0)[:, None]
    capped = []
    cap = float(s["max_urban_share"])
    tot = share.sum(1)
    for i in np.where(tot > cap)[0]:
        share[i] *= cap / tot[i]
        capped.append(geo.name[i])
    info = {"placed": placed, "unplaced": unplaced, "capped": capped,
            "cities": {c: sum(float(towns[towns.town == t].population.iloc[0]) for t in ts) for c, ts in s["cities"].items()}}
    return share, info


def build_initial(div_groups: dict, growth_to_1951: dict, cfg: dict | None = None, geo: Geo | None = None):
    """The array demography.N (80, 3, 101, 2, 5) at the date of `div_groups` (persons by division x group), with the
    town and city shares taken against the taluk population grown to 1951 by `growth_to_1951[division]` (A-DM2-6).
    Returns (N, info)."""
    cfg = cfg or load_cfg()
    geo = geo or Geo()
    shape = census_shape(cfg)
    tg = taluk_group_totals(geo, div_groups)
    comm = community_split(geo, tg)                                   # (76, 5)
    grow = np.array([growth_to_1951[DIVS[d]] for d in geo.div])
    shares, info = town_shares(geo, cfg, comm.sum(1) * grow)
    cls = np.stack([1.0 - shares.sum(1), shares[:, 0], shares[:, 1]], axis=1)         # rural, town, city
    N = np.zeros((N_SLOTS, N_CLASS, A, 2, 5))
    for i in range(len(geo.name)):
        s = geo.slot[i]
        for u in range(N_CLASS):
            N[s, u] = cls[i, u] * comm[i][None, None, :] * shape[:, :, None]
    info["class_share"] = cls
    return N, info
