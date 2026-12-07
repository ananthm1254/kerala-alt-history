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

from ... import paths, yamlcache
from ...politics import geography
from ...politics.params import DEFAULTS as POLITICS_DEFAULTS
from .. import amendments, crosswalk
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak
from ..kits.cohort import A, Cohort, MonthOut, Rates, mx_from_e0

DIVS = ("travancore", "cochin", "malabar", "canara")
GROUPS = ("hindu", "christian", "muslim")
COMMS = crosswalk.COMMUNITIES                 # savarna, avarna, dalit, christian, muslim
HINDU_C = (0, 1, 2)
N_SLOTS, N_CLASS = crosswalk.N_SLOTS, 3       # classes: rural, town, city
P_UNITS = N_SLOTS * N_CLASS
KICKOFF = paths.RUNS / "kickoff-1949-preview-s1949" / "kickoff.json"
APPROVED_POP = amendments.REAL_RUNS / amendments.APPROVED_1951_RUN / "world_approved" / "population" / "population.json"
APPROVED_WORLD = amendments.REAL_RUNS / amendments.APPROVED_1951_RUN / "world_approved" / "world.json"


def load_cfg() -> dict:
    return yamlcache.load(paths.SIM / "params" / "demography_v2.yaml")


def load_conditioning() -> dict:
    return yamlcache.load(paths.SIM / "params" / "conditioning.yaml")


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
    jan = {y: amendments.regroup(g) for y, g in jan.items()}           # A-CA-2: Christians at the Hindu rate (1 Jan 1949 is its base)
    return {"jan": jan, "flows_1949": flows,
            "vitals": {int(y): {"births": float(v["births"]), "deaths": float(v["deaths"])} for y, v in pop["vitals"].items()}}


# ------------------------------------------------------------------------------------------------------- places

def population_from_demography() -> int:
    """A-DM2-12 (user 2026-11-15, "take the data from demography engine"): from this year the World's population total, the headline
    `population_m` and the birth and death rates come from this engine; the legacy population engine passes them on. 9999 = never."""
    import yaml as _y
    p = paths.SIM / "params" / "world_adapters.yaml"
    cfg = (_y.safe_load(p.read_text(encoding="utf-8")) or {}) if p.is_file() else {}
    return int((cfg.get("population") or {}).get("from_demography", 9999))

def society_groups_from_demography() -> int:
    """A-D42-O01: from this year society's population rows (division x hindu/christian/muslim) are demography's, not the legacy population
    engine's projection. world_adapters.yaml population.groups_from_demography; 9999 = never."""
    import yaml as _y
    p = paths.SIM / "params" / "world_adapters.yaml"
    cfg = (_y.safe_load(p.read_text(encoding="utf-8")) or {}) if p.is_file() else {}
    return int((cfg.get("population") or {}).get("groups_from_demography", 9999))


_SLOT_DIV = None


def division_groups(N) -> dict:
    """A-D42-O01: persons by division x (hindu, christian, muslim) from a published demography.N array (slot, class, age, sex, community),
    the same sums as DemographyCore.group_totals (the three Hindu communities together)."""
    global _SLOT_DIV
    if _SLOT_DIV is None:
        _SLOT_DIV = np.asarray(Geo().slot_div)
    N = np.asarray(N, dtype=float)
    per_slot = N.sum(axis=(1, 2, 3))                                       # (80, 5)
    out = {}
    for i, d in enumerate(DIVS):
        t = per_slot[_SLOT_DIV == i].sum(axis=0)
        out[d] = {"hindu": float(t[0] + t[1] + t[2]), "christian": float(t[3]), "muslim": float(t[4])}
    return out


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


def real_taluk_shares(geo: Geo, cfg: dict, year: int, month: int = 1) -> np.ndarray | None:
    """(76,) A-DM2-11: each taluk's share of its division's people at the start of `month` of `year` on the real Census path
    (log-linear between the census dates, held at the last census after it). None if the rebase is not configured."""
    rb = cfg.get("taluk_rebase")
    if not rb:
        return None
    t = pd.read_csv(paths.SIM / "data" / "manual" / rb["csv"], dtype={"taluk_id": str}).set_index("taluk_id")
    cm = (int(rb.get("census_month", 3)) - 1) / 12
    yrs = np.array([1951 + cm, 1961 + cm, 1971 + cm])
    x = min(max(year + (month - 1) / 12, yrs[0]), yrs[-1])
    P = np.log(np.array([[float(t.loc[str(k), f"pop{y}"]) for y in (1951, 1961, 1971)] for k in geo.base.taluk_id]))
    p = np.exp(np.array([np.interp(x, yrs, row) for row in P]))
    out = np.zeros_like(p)
    for d in range(len(DIVS)):
        idx = geo.div == d
        out[idx] = p[idx] / p[idx].sum()
    return out


def rebase_taluks(N: np.ndarray, geo: Geo, shares: np.ndarray, iters: int = 200) -> tuple[np.ndarray, float]:
    """A-DM2-11: move people between the taluks of each division so the taluk totals equal `shares` x the division total,
    by IPF on taluk x community (each division x community total kept exactly). Inside a taluk x community the settlement,
    age and sex mix is kept (one factor). Returns (N, persons moved)."""
    N = np.array(N, float)
    X = N[geo.slot].sum(axis=(1, 2, 3))                               # (76, 5)
    Y = X.copy()
    for d in range(len(DIVS)):
        idx = np.where(geo.div == d)[0]
        m = X[idx].copy()
        cols = m.sum(0)
        rows = shares[idx] * cols.sum()
        for _ in range(iters):
            m *= (rows / np.maximum(m.sum(1), 1e-300))[:, None]
            m *= (cols / np.maximum(m.sum(0), 1e-300))[None, :]
        Y[idx] = m
    f = np.where(X > 0, Y / np.maximum(X, 1e-300), 1.0)
    for i, s in enumerate(geo.slot):
        N[s] *= f[i][None, None, None, :]
    moved = float(np.abs(Y.sum(1) - X.sum(1)).sum() / 2)
    return N, moved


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


# ------------------------------------------------------------------------------------------------------- base rates
def base_rates(cfg: dict) -> tuple[np.ndarray, np.ndarray]:
    """(asfr (7, 5), mx (A, 2, 5)) for the conditioned span (A-DM2-5): the 1971 Kerala ASFR shape x the A-CO11 decade factor
    x (1 + the legacy community differential); mx from mx_from_e0 on the 1971 ASDR standard with the 1951-60 decade e0.
    The same for every division and place."""
    b = cfg["base_rates"]
    vr = pd.read_csv(paths.SIM / "data" / "manual" / b["asfr_csv"])
    k = vr[vr.region == "kerala"]
    asfr_df = k[(k.measure == "asfr") & (k.year.astype(str) == str(b["asfr_year"]))]
    groups = ["15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49"]
    shape = np.array([float(asfr_df[asfr_df.age_group == g]["value"].iloc[0]) / 1000.0 for g in groups])
    diff = np.array([1.0 + float(b["community_differential"][c]) for c in COMMS])
    asfr = shape[:, None] * float(b["decade_factor"]) * diff[None, :]

    asdr = k[(k.measure == "asdr") & (k.year.astype(str) == str(b["asdr_year"]))]
    agroups = ["0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
               "60-64", "65-69", "70+"]
    std = np.zeros((A, 2))
    for sex_i, code in ((0, "f"), (1, "m")):
        for i, g in enumerate(agroups):
            v = float(asdr[(asdr.sex == code) & (asdr.age_group == g)]["value"].iloc[0]) / 1000.0
            std[5 * i: (5 * (i + 1) if i < 14 else A), sex_i] = v
    mx = np.zeros((A, 2))
    mx[:, 0] = mx_from_e0(float(b["e0_female"]), 0, std[:, 0])
    mx[:, 1] = mx_from_e0(float(b["e0_male"]), 1, std[:, 1])
    return asfr, np.repeat(mx[:, :, None], 5, axis=2)


# ------------------------------------------------------------------------------------------------------- conditioning
class Offsets:
    """The year's solved offsets: mort (4,) per division or a single state value repeated, fert (4, 3) per division x group."""

    def __init__(self, mort: np.ndarray, fert: np.ndarray, scope: str) -> None:
        self.mort, self.fert, self.scope = np.asarray(mort, float), np.asarray(fert, float), scope

    @classmethod
    def unit(cls) -> "Offsets":
        return cls(np.ones(4), np.ones((4, 3)), "native")

    def to_plain(self) -> dict:
        return {"scope": self.scope,
                "mortality": ({"state": float(self.mort[0])} if self.scope == "state"
                              else {DIVS[d]: float(self.mort[d]) for d in range(4)}),
                "fertility": {DIVS[d]: {GROUPS[g]: float(self.fert[d, g]) for g in range(3)} for d in range(4)}}


class DemographyCore:
    """The cohort array and its conditioning, with no World in it (the engine and the tests both drive this)."""

    def __init__(self, cfg: dict | None = None, cond: dict | None = None) -> None:
        self.cfg = cfg or load_cfg()
        cond = cond or load_conditioning()
        self.cond = cond["demography"]
        self.default_bounds = tuple(cond.get("default_bounds", (0.75, 1.25)))
        self.geo = Geo()
        asfr, mx = base_rates(self.cfg)
        self.asfr, self.mx = asfr, mx
        self.N: np.ndarray | None = None                 # (80, 3, A, 2, 5)
        self.info: dict = {}
        self.unit_div = np.repeat(self.geo.slot_div, N_CLASS)               # division index of each of the 240 units
        self.rates_full = Rates(asfr=np.broadcast_to(asfr, (P_UNITS, 7, 5)).copy(),
                                mx=np.broadcast_to(mx, (P_UNITS, A, 2, 5)).copy())
        self.rates_agg = Rates(asfr=np.broadcast_to(asfr, (4, 7, 5)).copy(), mx=np.broadcast_to(mx, (4, A, 2, 5)).copy())

    # ---- state
    def init_state(self, div_groups: dict, growth_to_1951: dict) -> None:
        self.N, self.info = build_initial(div_groups, growth_to_1951, self.cfg, self.geo)

    def flat(self) -> np.ndarray:
        """(240, A, 2, 5) view of N for the kit (place = slot x class); reserved slots hold zeros."""
        return self.N.reshape(P_UNITS, A, 2, 5)

    def aggregate(self, flat: np.ndarray | None = None) -> np.ndarray:
        """(4, A, 2, 5): the sum of the places of each division."""
        flat = self.flat() if flat is None else flat
        out = np.zeros((4, A, 2, 5))
        for d in range(4):
            out[d] = flat[self.unit_div == d].sum(axis=0)
        return out

    def group_totals(self, agg: np.ndarray | None = None) -> np.ndarray:
        """(4, 3) persons by division x (hindu, christian, muslim)."""
        agg = self.aggregate() if agg is None else agg
        t = agg.sum(axis=(1, 2))                                         # (4, 5)
        return np.stack([t[:, 0] + t[:, 1] + t[:, 2], t[:, 3], t[:, 4]], axis=1)

    # ---- one month of the full array
    @staticmethod
    def _fert_c(fert: np.ndarray) -> np.ndarray:
        """(4, 3) group offsets -> (4, 1, 5) per community (the three Hindu communities share the Hindu offset)."""
        return np.stack([fert[:, 0], fert[:, 0], fert[:, 0], fert[:, 1], fert[:, 2]], axis=1)[:, None, :]

    def step_full(self, off: Offsets, inn: np.ndarray | None = None, mort_extra: np.ndarray | None = None) -> MonthOut:
        """`mort_extra` (4, A): the factor of the mortality inputs (T-0054, A-HE-5) by division and single age, on top of the offset."""
        flat = self.flat()
        c = Cohort(flat)
        mort = off.mort[np.maximum(self.unit_div, 0)][:, None, None, None]
        if mort_extra is not None:
            me = np.asarray(mort_extra, float)[np.maximum(self.unit_div, 0)]
            mort = mort * (me[:, :, :, None] if me.ndim == 3 else me[:, :, None, None])        # V3-436 (A13): (4, A, 2) = by sex too (the factor the health core's recalibration sets)
        fert = self._fert_c(off.fert)[np.maximum(self.unit_div, 0)]
        out = c.step_month(self.rates_full, mort_mult=mort, fert_mult=fert, inn=inn)
        self.N = c.N.reshape(N_SLOTS, N_CLASS, A, 2, 5)
        return out

    # ---- the aggregate run used by the solver
    def _run_agg(self, agg0: np.ndarray, mort: np.ndarray, fert: np.ndarray, months: int) -> tuple[np.ndarray, np.ndarray]:
        c = Cohort(agg0)
        mm = mort[:, None, None, None]
        ff = self._fert_c(fert)
        deaths = np.zeros(4)
        for _ in range(months):
            out = c.step_month(self.rates_agg, mort_mult=mm, fert_mult=ff)
            deaths += out.deaths.sum(axis=(1, 2, 3))
        return deaths, self.group_totals(c.N)

    @staticmethod
    def _bisect(f, target: np.ndarray, lo0: float, hi0: float, iters: int = 90) -> np.ndarray:
        lo, hi = np.full(target.shape, lo0), np.full(target.shape, hi0)
        for _ in range(iters):
            mid = 0.5 * (lo + hi)
            below = f(mid) < target
            lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
        return 0.5 * (lo + hi)

    def solve(self, year: int, targets_groups: np.ndarray, deaths: np.ndarray | float, months: int = 12) -> tuple[Offsets, dict]:
        """Offsets for the `months` months that end at the next 1 January: mortality (per division when `deaths` is an
        array of 4, one state value when a float) and fertility per division x group. Alternates until every target
        is met to the tolerance (at most max_alternations). Returns (Offsets, report)."""
        lo0, hi0 = self.cond["bracket"]
        tol, nalt = float(self.cond["tolerance"]), int(self.cond["max_alternations"])
        agg0 = self.aggregate()
        per_div = np.ndim(deaths) > 0
        mort, fert = np.ones(4), np.ones((4, 3))
        res_d = res_g = np.inf
        alt = 0
        for alt in range(1, nalt + 1):
            if per_div:
                mort = self._bisect(lambda m: self._run_agg(agg0, m, fert, months)[0], np.asarray(deaths, float), lo0, hi0)
            else:
                m1 = self._bisect(lambda m: np.array([self._run_agg(agg0, np.full(4, m[0]), fert, months)[0].sum()]),
                                  np.array([float(deaths)]), lo0, hi0)
                mort = np.full(4, m1[0])
            fert = self._bisect(lambda f: self._run_agg(agg0, mort, f, months)[1], targets_groups, lo0, hi0)
            d_sim, g_sim = self._run_agg(agg0, mort, fert, months)
            res_g = float(np.max(np.abs(g_sim / targets_groups - 1.0)))
            res_d = (float(np.max(np.abs(d_sim / np.asarray(deaths, float) - 1.0))) if per_div
                     else abs(float(d_sim.sum()) / float(deaths) - 1.0))
            if res_g <= tol and res_d <= tol:
                break
        off = Offsets(mort, fert, "division" if per_div else "state")
        return off, {"alternations": alt, "residual_groups": res_g, "residual_deaths": res_d,
                     "months": months, "simulated_deaths": d_sim.tolist(), "births": None}

    def bounds_clashes(self, year: int, off: Offsets) -> list[dict]:
        """A record for every offset outside its bounds (never clipped)."""
        lo_m, hi_m = self.cond["mortality"].get("bounds", self.default_bounds)
        lo_f, hi_f = self.cond["fertility"].get("bounds", self.default_bounds)
        out = []
        for d in range(4):
            if off.scope == "state" and d > 0:
                continue
            v = float(off.mort[d])
            if not lo_m <= v <= hi_m:
                out.append({"year": year, "kind": "mortality", "division": "state" if off.scope == "state" else DIVS[d],
                            "value": v, "bounds": [lo_m, hi_m], "id": f"A-CC-demography-{year}"})
        for d in range(4):
            for g in range(3):
                v = float(off.fert[d, g])
                if not lo_f <= v <= hi_f:
                    out.append({"year": year, "kind": "fertility", "division": DIVS[d], "group": GROUPS[g], "value": v,
                                "bounds": [lo_f, hi_f], "id": f"A-CC-demography-{year}"})
        return out

    def remove_deaths(self, slot: int, deaths: float, weights: np.ndarray) -> float:
        """T-0055 X03: take `deaths` persons out of taluk slot `slot`, by single age in proportion to the people there times `weights` (A-DS-6: the dead
        of a disaster are weighted to the young and the old), over every class, sex and community. At most 90% of the weighted people go. Returns the
        number removed. The cohort array only: the month's totals are the caller's."""
        cell = self.N[slot]                                   # (N_CLASS, A, 2, 5)
        w = np.asarray(weights, float)[None, :, None, None]
        base = cell * w
        tot = float(base.sum())
        if tot <= 0.0 or deaths <= 0.0:
            return 0.0
        k = min(0.9, float(deaths) / tot)
        self.N[slot] = cell - base * k
        return float((base * k).sum())

    def births_deaths(self, out: MonthOut) -> tuple[np.ndarray, np.ndarray]:
        """(births (4,), deaths (4,)) of one full-array month by division."""
        b = out.births.reshape(P_UNITS, 2, 5).sum(axis=(1, 2))
        d = out.deaths.reshape(P_UNITS, A, 2, 5).sum(axis=(1, 2, 3))
        return (np.array([b[self.unit_div == k].sum() for k in range(4)]),
                np.array([d[self.unit_div == k].sum() for k in range(4)]))


def conversions_1949(flows_1949: dict) -> dict:
    """The 1949 canon conversions between groups by division: NaN (not computed) counts as 0. Raises if any is non-zero
    (the direction is not in the canon record, so there is nothing to move)."""
    out = {}
    for d in DIVS:
        v = flows_1949[d].get("conversions")
        v = 0.0 if v is None or (isinstance(v, float) and np.isnan(v)) else float(v)
        if v != 0.0:
            raise ValueError(f"canon shows {v} conversions in {d} in 1949 but not their direction: move them by hand")
        out[d] = v
    return out


# ------------------------------------------------------------------------------------------------------- migration
def migration_inflow(flows_year: dict, cfg: dict, core: DemographyCore, month: int) -> tuple[np.ndarray | None, list]:
    """Persons arriving this month from flows.year draws (returns, Hajj, Pakistan), spread evenly over the year's
    months with the A-CO9-style age profile (70% 20-34, 30% 35-49, male share 0.85), into the rural class of the division's
    taluks pro rata to their population. Only keys listed in demography_v2.yaml `migration` are moved (a direction
    and a destination division are needed); the rest are returned as unmapped. None when nothing moves."""
    table = (cfg.get("migration") or {})
    unmapped = [k for k, v in (flows_year or {}).items() if v and k not in table]
    inn = None
    prof = cfg["conversions"]["age_profile"]
    male = float(cfg["conversions"]["male_share"])
    for key, spec in table.items():
        n = float((flows_year or {}).get(key, 0.0))
        if n == 0.0:
            continue
        sign = 1.0 if spec.get("direction", "in") == "in" else -1.0
        d = DIVS.index(spec["division"])
        per_month = sign * n / 12.0
        flat = core.flat()
        pop = flat[:, :, :, :].sum(axis=(1, 2, 3))
        w = np.where((core.unit_div == d) & (np.arange(P_UNITS) % N_CLASS == 0), pop, 0.0)
        w = w / w.sum()
        if inn is None:
            inn = np.zeros((P_UNITS, A, 2, 5))
        c = COMMS.index(spec.get("community", "savarna"))
        for band, share in prof.items():
            lo, hi = (int(x) for x in band.split("-"))
            ages = np.arange(lo, hi + 1)
            for sex_i, ss in ((1, male), (0, 1.0 - male)):
                inn[:, ages, sex_i, c] += (per_month * share * ss / len(ages)) * w[:, None]
    return inn, unmapped


# ------------------------------------------------------------------------------------------------------- shares
def society_rows(world, year: int) -> list[dict]:
    """The society engine's stratum rows for `year` (the closest year available): from the World when present, else from the
    approved 1951 World's state."""
    rows = None
    if world is not None:
        try:
            rows = world.get("society.rows", "demography")
        except KeyError:
            rows = None
    if not rows:
        rows = json.loads(APPROVED_WORLD.read_text(encoding="utf-8"))["state"]["society"]["rows"]
    years = sorted({int(r["year"]) for r in rows})
    best = min(years, key=lambda y: abs(y - year))
    return [r for r in rows if int(r["year"]) == best]


def education_shares(rows: list[dict], geo: Geo, cfg: dict) -> np.ndarray:
    """demography.edu (80, 21, 2, 5, 6): literate against none from the society rows by division x stratum x sex; grades above
    literacy by the A-DM2-3 placeholder ratios (ages 5+). The 1961 census education CSV (T-0038) has no data rows."""
    e = cfg["education"]
    by_div = {r["division"]: r for r in rows}
    edu = np.zeros((N_SLOTS, 21, 2, 5, 6))
    edu[..., 0] = 1.0
    keys = ("savarna", "avarna", "bonded", "christian", "muslim")
    split = {"adult": np.array(e["literate_split"]), "child": np.array(e["literate_split_child"]),
             "teen": np.array(e["literate_split_teen"])}
    for i, slot in enumerate(geo.slot):
        r = by_div[DIVS[geo.div[i]]]
        ratio_f = r["lit_female"] / r["lit_male"]
        for c, key in enumerate(keys):
            lit_m = float(r[f"lit_m_{key}"])
            for s_i, lit in ((1, lit_m), (0, min(lit_m * ratio_f, 1.0))):
                for g in range(int(e["min_age_group"]), 21):
                    sp = split["child"] if g in (1, 2) else split["teen"] if g == 3 else split["adult"]
                    edu[slot, g, s_i, c, 0] = 1.0 - lit
                    edu[slot, g, s_i, c, 1:] = lit * sp
    return edu


def activity_shares(div_groups: dict, geo: Geo, cfg: dict) -> np.ndarray:
    """demography.act (80, 21, 2, 5, 9): the electorate's class shares (owner, tenant, labourer, worker, middle, business)
    aggregated to division x community for ages 15+ (A-DM2-4); the unemployed, student and not-in-labour-force shares are 0."""
    from ...politics import electorate
    m = geography.at(1949)
    seats = m.taluks.copy()
    div_pop = {d: sum(div_groups[d].values()) for d in DIVS}
    seats["population"] = seats.division.map(div_pop) * seats.weight
    E = electorate.build(seats, POLITICS_DEFAULTS)
    W = E.W.sum(axis=3)                                              # (76, 5, 6)
    act = np.zeros((N_SLOTS, 21, 2, 5, 9))
    for d, dname in enumerate(DIVS):
        idx = np.where(geo.div == d)[0]
        tot = W[idx].sum(axis=0)                                     # (5, 6)
        share = tot / np.maximum(tot.sum(axis=1, keepdims=True), 1e-300)
        for i in idx:
            act[geo.slot[i], int(cfg["activity"]["min_age_group"]):, :, :, :6] = share[None, None, :, :]
    return act


# ------------------------------------------------------------------------------------------------------- the engine
class Demography(BaseEngine):
    """The World engine (shadow). Conditioned 1949-51, native from 1952; a late start builds the January anchor of its
    first year and conditions over the remaining months (A-DM2-10)."""

    key = "demography"
    cadence = frozenset({"M"})
    phase = "physical"
    after = ("population",)
    handles = ("flood", "landslide", "cyclone")           # T-0055 X03: the dead of a disaster come out of the taluks (native months only)
    reads = ("population.groups", "population.vitals", "society.rows", "~flows.year", "health.mort_mult",
             "~agriculture.mort_mult",         # T-0053 item 7 (A06): the food-stress channel, from 1952-01 (lagged: no read cycle)
             "~education.edu6",                # D24 E3 (A-ED-16): only while education links.demography_edu is live
             "~education.stock")               # D24 E4 (A-ED-19, 20): only while education links.fertility / child_mortality are live
    writes = ("demography.N", "demography.edu", "demography.act", "demography.offsets", "demography.clashes", "demography.vitals")

    def __init__(self) -> None:
        self.core: DemographyCore | None = None
        self.off: Offsets | None = None
        self.start_month: int | None = None
        self.offsets: dict[int, dict] = {}
        self.clashes: list[dict] = []
        self.month_log: dict[str, dict] = {}
        self.year_log: dict[int, dict] = {}
        self.unmapped_flows: set[str] = set()
        self._anchors: dict | None = None
        self._event_deaths: list[dict] = []              # disaster deaths handled this month, applied after the step (T-0055 X03)
        self.disaster_log: list[dict] = []

    # ---- helpers
    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """T-0055 X03: a flood, landslide or cyclone with deaths. The deaths wait for this month's step and then come out of the taluks the event
        names (all taluks by their people when it names none), weighted by age (A-DS-6). Inert while demography is a shadow (1949-51)."""
        if world.mode_of(self.key, tick.year) != "native":
            return Result()
        size = event.get("size") or {}
        deaths = size.get("deaths") if size.get("deaths") is not None else event.get("dead")
        if deaths is None or float(deaths) <= 0.0:
            return Result()
        self._event_deaths.append({"id": event.get("id"), "kind": event.get("kind"), "deaths": float(deaths),
                                   "by_taluk": dict(event.get("deaths_by_taluk") or {}), "taluks": list(event.get("taluks") or [])})
        return Result()

    def _apply_event_deaths(self, tick: Tick) -> np.ndarray:
        """Remove this month's handled disaster deaths from the cohort array; (4,) deaths by division."""
        out = np.zeros(4)
        todo, self._event_deaths = self._event_deaths, []
        if not todo:
            return out
        from ..kits import damage as dk
        core, geo = self.core, self.core.geo
        w = dk.age_weights(ages=core.N.shape[2])
        for ev in todo:
            by = {n: v for n, v in ev["by_taluk"].items() if n in geo.by_name}
            if not by:
                names = [n for n in ev["taluks"] if n in geo.by_name] or list(geo.name)
                pop = np.array([core.N[geo.slot[geo.by_name[n]]].sum() for n in names])
                by = dict(zip(names, ev["deaths"] * pop / max(pop.sum(), 1e-9)))
            removed = 0.0
            for n, d in by.items():
                i = geo.by_name[n]
                r = core.remove_deaths(int(geo.slot[i]), float(d), w)
                out[int(geo.div[i])] += r
                removed += r
            self.disaster_log.append({"label": tick.label, "id": ev["id"], "kind": ev["kind"], "asked": ev["deaths"], "removed": round(removed, 3)})
        return out

    # ---- helpers
    def _women_lit(self, world, tick: Tick, name: str) -> tuple[np.ndarray, dict] | None:
        """(4, 3) women's (15-49) literacy in points by division x religious group (hindu = savarna + avarna + bonded, weighted) from
        the education stock, while education links.<name> is live; and the anchor taken at the link's first use."""
        from . import education as _ed
        es = _ed.read(world, "~education.stock", tick.label, name)
        wl = (es or {}).get("lit_women_15_49_div_comm")
        if not wl:
            return None
        L = np.zeros((4, 3))
        for d, dn in enumerate(DIVS):
            v = wl.get(dn) or {}
            w = np.asarray(v.get("_weights") or [1, 1, 1, 1, 1], float)
            lit = np.array([float(v.get(c, 0.0)) for c in ("savarna", "avarna", "bonded", "christian", "muslim")])
            L[d, 0] = 100 * (lit[:3] * w[:3]).sum() / max(w[:3].sum(), 1e-9)
            L[d, 1], L[d, 2] = 100 * lit[3], 100 * lit[4]
        anc = getattr(self, "edu_anchor", None) or {}
        if name not in anc:
            anc[name] = {"L": L.tolist(), "label": tick.label}
            self.edu_anchor = anc
        return L, anc[name]

    def _edu_fertility(self, world, tick: Tick, off) -> np.ndarray | None:
        """A-ED-19: the fertility offset x (1 + tfr_per_point x (women's literacy now - at the switch) / the cell's TFR at the switch)."""
        from . import education as _ed
        r = self._women_lit(world, tick, "fertility")
        if r is None:
            return None
        L, anc = r
        lp = _ed.par(world, tick.label)["links"]["fertility"]
        if "tfr0" not in anc:
            asfr = base_rates(self.core.cfg)[0]                              # (7, 5)
            g_of = [[0, 1, 2], [3], [4]]
            anc["tfr0"] = [[5.0 * float(asfr[:, g].sum(axis=0).mean()) * float(np.asarray(off.fert)[d, j]) for j, g in enumerate(g_of)]
                           for d in range(4)]
        tfr0 = np.maximum(np.asarray(anc["tfr0"], float), 0.5)
        dL = L - np.asarray(anc["L"], float)
        return np.maximum(1.0 + float(lp["tfr_per_point"]) * dL / tfr0, float(lp["floor"]))

    def mort_extra(self, world, tick: Tick) -> np.ndarray | None:
        """The product of the `mort_inputs` of params/demography_v2.yaml (T-0054 item 4, H01; A06 later) that are in force at
        `tick`: each a channel with (division, age) values, multiplying the base mortality from its `from` month. Before that
        month, and when the channel has no value, it is ignored, so the 1949-51 conditioning is as it was. None if no input applies."""
        extra = None
        for inp in load_cfg().get("mort_inputs") or []:
            if tick.label < str(inp["from"]):
                continue
            try:
                v = world.get(inp["channel"], self.key)
            except (KeyError, ShadowLeak):
                continue
            arr = np.asarray(v, float)
            extra = arr.copy() if extra is None else extra * arr
        from . import education as _ed                     # D24 E4 (A-ED-20): under-5 mortality with women's literacy
        r = self._women_lit(world, tick, "child_mortality")
        if r is not None:
            L, anc = r
            slope = float(_ed.par(world, tick.label)["links"]["child_mortality"]["slope_per_point"])
            if slope != 0.0:
                Ld = (L - np.asarray(anc["L"], float)).mean(axis=1)            # by division (the channel is division x age)
                f = np.ones((4, A))
                f[:, :5] = np.exp(slope * Ld)[:, None]
                extra = f if extra is None else extra * f
        return extra

    def anchors(self) -> dict:
        if self._anchors is None:
            self._anchors = canon_anchors()
        return self._anchors

    def _groups(self, world, y: int, which: str, early: bool = False) -> dict | None:
        """persons by division x group at 1 January of `y` ('jan') or of y+1 ('next'): the World's population engine when it
        holds them, else the canon files."""
        try:
            g = world.get("population.groups", self.key)
        except KeyError:
            g = None
        if g and which in g:
            # early: asked before the population engine has stepped into `y` (the econ plan at January, T-0051), so the groups
            # held are those of y-1 and the January of y is their `next`
            return amendments.regroup(g["next"] if early and which == "jan" else g[which])     # A-CA-2
        jan = self.anchors()["jan"]
        yy = y if which == "jan" else y + 1
        return jan.get(yy)

    def _state_deaths(self, world, y: int) -> float | None:
        try:
            v = world.get("population.vitals", self.key)
        except KeyError:
            v = None
        if v and "deaths" in v:
            return float(v["deaths"])
        got = self.anchors()["vitals"].get(y)
        return float(got["deaths"]) if got else None

    def _setup_state(self, world, tick: Tick, early: bool = False) -> bool:
        y = tick.year
        jan = self._groups(world, y, "jan", early=early)
        if jan is None:
            return False
        self.core = self.core or DemographyCore()
        an = self.anchors()["jan"]
        if y <= 1951 and 1949 <= y and 1951 in an and y in an:
            tot = lambda yy, d: sum(an[yy][d].values())
            growth = {d: tot(1951, d) / tot(y, d) for d in DIVS}
        else:
            growth = {d: 1.0 for d in DIVS}
        self.core.init_state({d: {g: float(jan[d][g]) for g in GROUPS} for d in DIVS}, growth)
        self.start_month = tick.month
        rows = society_rows(world, y)
        self._edu = education_shares(rows, self.core.geo, self.core.cfg)
        self._act = activity_shares({d: {g: float(jan[d][g]) for g in GROUPS} for d in DIVS}, self.core.geo, self.core.cfg)
        return True

    def _solve_year(self, world, tick: Tick) -> list[str]:
        y, m = tick.year, tick.month
        months = 13 - m
        cond_years = self.core.cond["years"]
        assumptions = []
        if y in cond_years:
            nxt = self._groups(world, y, "next")
            targets = np.array([[float(nxt[d][g]) for g in GROUPS] for d in DIVS])
            if y == 1949:
                conversions_1949(self.anchors()["flows_1949"])
                deaths = np.array([float(self.anchors()["flows_1949"][d]["deaths"]) for d in DIVS]) * months / 12.0
            else:
                deaths = float(self._state_deaths(world, y)) * months / 12.0
            off, rep = self.core.solve(y, targets, deaths, months)
            clashes = self.core.bounds_clashes(y, off)
            self.clashes.extend(clashes)
            plain = off.to_plain()
            plain.update({"bounds": {"mortality": list(self.core.cond["mortality"].get("bounds", self.core.default_bounds)),
                                     "fertility": list(self.core.cond["fertility"].get("bounds", self.core.default_bounds))},
                          "solve": rep, "from_month": m, "clashes": len(clashes)})
            self.offsets[y] = plain
            assumptions.append(f"A-CC-demography-{y}")
        else:
            off = self._native_level(y)
            from ..kits import family_planning as fpk          # T-0125 step 7 (P1 b, A-FP1): the programme lowers each community's fertility from the year after protection
            fpf, fprep = fpk.factors(y, self.core.group_totals())
            if fprep.get("births_averted", 0.0) > 0.0:
                off = Offsets(off.mort, off.fert * fpf[None, :], off.scope)
                assumptions.append("A-FP1")
            self.fp_year = fprep
            self.offsets[y] = {**off.to_plain(), "from_month": m}
            if y > max(cond_years) and self.core.cond.get("native_fertility_level", {}).get("enabled"):
                assumptions.append("A-DM-C")
        ef = self._edu_fertility(world, tick, off)                  # D24 E4 (A-ED-19)
        if ef is not None:
            off = Offsets(off.mort, off.fert * ef, off.scope)
            self.offsets[y]["edu_fert_factor"] = ef.round(5).tolist()
            assumptions.append("A-ED-19")
        self.off = off
        self.year_log[y] = {"births": np.zeros(4), "deaths": np.zeros(4), "from_month": m}
        return assumptions

    def _native_level(self, y: int) -> Offsets:
        """D-1 (gate B carry, T-0075a item 6; A-DM-C): from the year after the conditioned span the native fertility is the base ASFR times the
        geometric mean of the conditioned years' fertility offsets, per division and group, so that 1952 continues 1951 (the native base
        fertility is 6-14% below canon's, which dropped the crude birth rate from 42.8 to 39.2 at the handover). Mortality stays at the base rate (1.0).
        Before the span, or with the switch off, the offsets are 1.0."""
        spec = self.core.cond.get("native_fertility_level") or {}
        cond_years = self.core.cond["years"]
        if not spec.get("enabled") or y <= max(cond_years):
            return Offsets.unit()
        cal = spec.get("calibration_from")
        if cal and y >= int(cal):
            # A-DM-B1 (T-0125, G1): from this year the native fertility is the A-CO11 calibration itself (offsets 1.0 x `calibration_scale`),
            # not the 1949-51 canon-fitted level (crude birth rate about 43), which sat 10% above the census-fitted decade rate of 38.9.
            return Offsets(np.ones(4), np.full((4, 3), float(spec.get("calibration_scale", 1.0))), "native")
        tab = spec.get("table")
        if tab:
            return Offsets(np.ones(4), np.array([[float(x) for x in tab[dv]] for dv in DIVS]), "native")
        logs = np.zeros((4, 3))
        n = 0
        for cy in spec.get("from_years") or cond_years:
            rec = self.offsets.get(int(cy))
            if not rec or "fertility" not in rec:
                continue
            logs += np.log(np.array([[float(rec["fertility"][DIVS[d]][GROUPS[g]]) for g in range(3)] for d in range(4)]))
            n += 1
        if n == 0:
            return Offsets.unit()
        return Offsets(np.ones(4), np.exp(logs / n), "native")

    def _community_shares(self) -> dict:
        t = self.core.aggregate().sum(axis=(1, 2))                    # (4, 5)
        out = {}
        for d, dn in enumerate(DIVS):
            h = t[d, :3].sum()
            out[dn] = {"savarna": t[d, 0] / h, "avarna": t[d, 1] / h, "dalit": t[d, 2] / h}
        return out

    # ---- engine interface
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y, m = tick.year, tick.month
        if self.core is None or self.core.N is None:
            if not self._setup_state(world, tick):
                return Result()
        assumptions: list[str] = []
        if m == 1 or self.off is None or y not in self.year_log:
            assumptions = self._solve_year(world, tick)
            from . import education as _ed                 # D24 E3 (A-ED-16): the grades from the education stock while the link is live
            e6 = _ed.read(world, "~education.edu6", tick.label, "demography_edu")
            if e6 is not None and np.shape(e6) == np.shape(self._edu):
                self._edu = np.asarray(e6, float)
                self.edu_source = "education"
                assumptions.append("A-ED-16")
            world.put("demography.edu", self._edu, self.key)
            world.put("demography.act", self._act, self.key)
            world.put("demography.offsets", self.offsets, self.key)
            world.put("demography.clashes", list(self.clashes), self.key)
            self.year_log[y]["shares_jan"] = self._community_shares()
            rb = self.core.cfg.get("taluk_rebase") or {}
            if rb and y >= int(rb["from"]):                              # A-DM2-11: taluks on the real Census path
                sh = real_taluk_shares(self.core.geo, self.core.cfg, y, 1)
                self.core.N, moved = rebase_taluks(self.core.N, self.core.geo, sh)
                self.year_log[y]["taluk_rebase_moved"] = round(moved)
                assumptions.append("A-DM2-11")
        try:
            flows = world.get("~flows.year", self.key)
        except KeyError:
            flows = {}
        inn, unmapped = migration_inflow(flows, self.core.cfg, self.core, m)
        self.unmapped_flows.update(unmapped)

        before = float(self.core.N.sum())
        out = self.core.step_full(self.off, inn=inn, mort_extra=self.mort_extra(world, tick))
        births, deaths = self.core.births_deaths(out)
        removed = self._apply_event_deaths(tick)
        deaths = deaths + removed
        after = float(self.core.N.sum())
        gap = after - (before + float(out.births.sum()) - float(out.deaths.sum()) - float(removed.sum()) - float(out.out.sum()) + float(out.inn.sum()))
        yl = self.year_log[y]
        yl["births"] = yl["births"] + births
        yl["deaths"] = yl["deaths"] + deaths
        pop = after
        self.month_log[tick.label] = {"births": float(births.sum()), "deaths": float(deaths.sum()), "pop": pop,
                                      "identity_gap": gap}
        if m == 12:
            yl["groups_next"] = self.core.group_totals().tolist()
            yl["shares_next"] = self._community_shares()
            yl["pop_end"] = pop
        world.put("demography.N", self.core.N.copy(), self.key)
        world.put("demography.vitals", {"year": y, "month": m, "pop": pop, "births_ytd": float(np.sum(yl["births"])),     # A-DM2-12
                                        "deaths_ytd": float(np.sum(yl["deaths"])), "months": m - int(yl.get("from_month", 1)) + 1}, self.key)
        ind = {
            "demog_pop_m": round(pop / 1e6, 4),
            "demog_cbr_ann": round(float(births.sum()) * 12.0 / pop * 1000.0, 2),
            "demog_cdr_ann": round(float(deaths.sum()) * 12.0 / pop * 1000.0, 2),
        }
        if y >= population_from_demography():                  # A-DM2-12: the headline population is this engine's
            ind["population_m"] = round(pop / 1e6, 3)
        fp = getattr(self, "fp_year", None)                     # T-0125 step 7: family planning (annual figures, repeated monthly)
        if fp is None:                                          # a World loaded mid-year: the report is a pure function of the year (the offsets themselves are saved)
            from ..kits import family_planning as fpk
            fp = self.fp_year = fpk.factors(tick.year, self.core.group_totals())[1]
        if fp and fp.get("clinics", 0.0) > 0.0:
            ind.update({"fp_clinics": fp["clinics"], "fp_acceptors": round(fp["acceptors"]), "fp_births_averted": round(fp["births_averted"]),
                        "fp_sterilised_stock": round(fp["sterilised"])})
        return Result(indicators=ind, assumptions=assumptions)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        """No import mode: canon gives nothing below the state total here (the engine is off before 1949)."""
        return Result()

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "start_month": self.start_month,
            "offsets": {str(k): v for k, v in self.offsets.items()},
            "clashes": self.clashes,
            "month_log": self.month_log,
            "year_log": {str(k): {kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv) for kk, vv in v.items()}
                         for k, v in self.year_log.items()},
            "off": None if self.off is None else {"mort": self.off.mort.tolist(), "fert": self.off.fert.tolist(),
                                                  "scope": self.off.scope},
        }
        if getattr(self, "edu_source", None):                   # D24 E3 (A-ED-16): only once the link has acted
            data["edu_source"] = self.edu_source
        if getattr(self, "edu_anchor", None):                   # D24 E4 (A-ED-19, 20)
            data["edu_anchor"] = self.edu_anchor
        (folder / "demography.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
        if self.core is not None and self.core.N is not None:
            np.savez_compressed(folder / "demography_N.npz", N=self.core.N, edu=self._edu, act=self._act)

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "demography.json"
        if not p.is_file():
            return
        data = json.loads(p.read_text(encoding="utf-8"))
        self.start_month = data.get("start_month")
        if data.get("edu_source"):
            self.edu_source = data["edu_source"]
        if data.get("edu_anchor"):
            self.edu_anchor = data["edu_anchor"]
        self.offsets = {int(k): v for k, v in data.get("offsets", {}).items()}
        self.clashes = list(data.get("clashes", []))
        self.month_log = dict(data.get("month_log", {}))
        self.year_log = {int(k): {kk: (np.array(vv) if kk in ("births", "deaths") else vv) for kk, vv in v.items()}
                         for k, v in data.get("year_log", {}).items()}
        o = data.get("off")
        self.off = None if o is None else Offsets(np.array(o["mort"]), np.array(o["fert"]), o["scope"])
        z = folder / "demography_N.npz"
        if z.is_file():
            with np.load(z) as npz:
                self.core = DemographyCore()
                self.core.N = np.array(npz["N"])
                self._edu, self._act = np.array(npz["edu"]), np.array(npz["act"])
