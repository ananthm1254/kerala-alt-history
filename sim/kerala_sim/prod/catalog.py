"""The production layer's catalogue (D20 section 2): goods, techniques and their arrays. Pure, no World.

A technique `t` makes one good. Per unit of output (Rs lakh at 1958 prices):
    A[t, g]       input of good g (chains.csv links + the sector's generic inputs, prod.yaml A-PD-2/2b, then the
                  technique's own multipliers and additions)
    lab_rel[t]    labour per unit relative to its sector's base (the calibration sets the sector's workers per unit)
    tier[t, k]    workers by skill tier (sector mix A-PD-3, shifted by the technique)
    cap_rel[t]    capital per unit of capacity relative to the sector's base (A-PD-4)
Base techniques (`<good>.base`) are built here for every good; others come from params/prod/techniques.csv.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ..paths import SIM
from kerala_sim import yamlcache

PDIR = SIM / "params" / "prod"
SECTORS = ("rice_food", "plantations", "coconut_coir", "cashew", "fisheries", "forestry_mining",
           "other_traditional", "modern_mfg", "construction_utilities", "trade_transport_tourism",
           "finance_realestate", "public_admin_edu_health", "it_business")   # = econ.state.SECTORS (checked in tests)
TIERS = 5


def load_params(path: Path | None = None) -> dict:
    return yamlcache.load(Path(path or PDIR / "prod.yaml"))


def _pairs(s) -> dict:
    """'g:0.1;h:-0.02' -> {g: 0.1, h: -0.02}."""
    if not isinstance(s, str) or not s.strip():
        return {}
    out = {}
    for part in s.split(";"):
        if part.strip():
            k, v = part.split(":")
            out[k.strip()] = float(v)
    return out


@dataclass
class Catalog:
    goods: list
    sector_of: np.ndarray        # (G,) sector index
    tradable: np.ndarray         # (G,) bool
    les: list                    # (G,) household category or ""
    elast: np.ndarray            # (G,) income elasticity
    base: pd.DataFrame           # base_1958.csv indexed by good
    tech_ids: list
    good_of: np.ndarray          # (T,)
    A: np.ndarray                # (T, G)
    lab_rel: np.ndarray          # (T,)
    tier: np.ndarray             # (T, 5)
    cap_rel: np.ndarray          # (T,)
    imp_k: np.ndarray            # (T,) imported share of capital
    world_first: np.ndarray      # (T,) year, 0 = always
    india_first: np.ndarray      # (T,) India's first year; a known Kerala first year caps it (A-PD-10b: Kerala is in real India)
    replaces: list               # (T,) tech id or ""
    prereq: list                 # (T,) list of strings
    labour_saving: np.ndarray    # (T,) bool: lab_rel below its predecessor's
    land_rel: np.ndarray         # (T,) land (or stock) per unit of output relative to the base technique (yield = 1 / land_rel)
    cost_decline: np.ndarray     # (T,) yearly fall of the capital cost from the technique's first year (A-PD-25)
    co2: np.ndarray              # (T,) t CO2 per unit output (fossil)
    biomass: np.ndarray          # (T,) t CO2 per unit (biogenic)
    sov_first: np.ndarray = field(default=None)   # (T,) sovereign first year by origin (A-PD-10c); 0 = use the world/India rule
    meta: pd.DataFrame = field(default=None)

    @property
    def G(self) -> int:
        return len(self.goods)

    @property
    def T(self) -> int:
        return len(self.tech_ids)

    def gi(self, g: str) -> int:
        return self.goods.index(g)

    def ti(self, t: str) -> int:
        return self.tech_ids.index(t)

    def va_ratio(self, p: np.ndarray | None = None) -> np.ndarray:
        """(T,) value added per unit of output at prices p (1 at base)."""
        p = np.ones(self.G) if p is None else p
        return p[self.good_of] - self.A @ p

    def available(self, year: int, mode: str, par: dict) -> np.ndarray:
        """(T,) bool: a technique can be used in `year`. Real mode: India's year (or world year + world_lag_real);
        sovereign mode A-PD-10: the earlier of India's year and world year + world_lag_sovereign."""
        return self.first_year(mode, par) <= year

    def cap_rel_at(self, year: int, mode: str, par: dict) -> np.ndarray:
        """(T,) capital per unit relative to the sector base in `year`: falls by cost_decline a year after the technique's first year."""
        fy = self.first_year(mode, par)
        n = np.where((fy > 0) & (fy < 99999), np.maximum(year - fy, 0), 0)
        mult = np.ones(self.T)
        for tid, m in (par.get("tech_capital_mult") or {}).items():       # lever prod.tech_capital_mult.<tech>: a subsidy (<1) or a tax (>1) on its capital
            if tid in self.tech_ids:
                mult[self.ti(tid)] = float(m)
        return self.cap_rel * (1.0 - self.cost_decline) ** n * mult

    def prereq_ok(self, ok: dict | None) -> np.ndarray:
        """(T,) bool: every prerequisite of the technique is met. `ok` maps a prerequisite to True/False; a missing key is met."""
        ok = ok or {}
        return np.array([all(bool(ok.get(x, True)) for x in pr) for pr in self.prereq])

    def first_year(self, mode: str, par: dict) -> np.ndarray:
        """(T,) the first year a technique can be used in Kerala (0 = always)."""
        a = par["adopt"]
        lag = a["world_lag_sovereign"] if mode == "sovereign" else a["world_lag_real"]
        w = np.where(self.world_first > 0, self.world_first + lag, 99999)
        i = np.where(self.india_first > 0, self.india_first, 99999)
        own = np.where((self.world_first == 0) & (self.india_first == 0), 0, np.minimum(w, i))
        if mode == "sovereign" and self.sov_first is not None:          # A-PD-10c: arrival in Asia, not India's year (India was closed)
            own = np.where(self.sov_first > 0, self.sov_first, own)
        if mode == "sovereign":
            for tid, yr in (par.get("tech_first") or {}).items():           # lever prod.tech_first.<tech>: Kerala's own year (own research, licence, delay)
                if tid in self.tech_ids and yr is not None and float(yr) >= 0:
                    own[self.ti(tid)] = int(yr)
        return np.array([max(own[a] for a in self.ancestors[t]) if self.ancestors[t] else own[t] for t in range(self.T)])   # not before its parent

    @property
    def ancestors(self) -> list:
        """(T,) for each technique: itself and the techniques it builds on, base techniques excluded (a chain)."""
        if not hasattr(self, "_anc"):
            ix = {t: j for j, t in enumerate(self.tech_ids)}
            anc = []
            for j, t in enumerate(self.tech_ids):
                chain, k = [], j
                while k is not None and not self.tech_ids[k].endswith(".base"):
                    chain.append(k)
                    k = ix.get(self.replaces[k])
                anc.append(chain)
            object.__setattr__(self, "_anc", anc)
        return self._anc


def _sov_first(r, par) -> int:
    """A-PD-10c (sovereign mode): local origin (bred or set up inside the kingdom) -> Kerala's year (else India's); India origin -> India's
    year (developed next door, carried by the same firms); a sourced first use in Asia outside India -> that year + adopt.asia_lag. 0 = none."""
    o = str(r.get("origin") or "world")
    if o in ("local", "india"):
        return _india_first(r)
    if pd.notna(r.get("asia_first")):
        return int(r["asia_first"]) + int(par["adopt"].get("asia_lag", 2))
    return 0


def _india_first(r) -> int:
    """A-PD-10b: the earlier of India's first year and Kerala's (Kerala's first use is also India's, in real history)."""
    v = [int(r[k]) for k in ("india_first", "kerala_first") if pd.notna(r.get(k))]
    return min(v) if v else 0


def load(par: dict | None = None, extra: Path | None = None) -> Catalog:
    par = par or load_params()
    g = pd.read_csv(PDIR / "goods.csv")
    base = pd.read_csv(PDIR / "base_1958.csv").set_index("good")
    goods = list(g["id"])
    G = len(goods)
    gi = {x: j for j, x in enumerate(goods)}
    sector_of = np.array([SECTORS.index(s) for s in g["sector"]])
    tradable = (g["tradable"] == "T").to_numpy()
    les = [x if isinstance(x, str) else "" for x in g["les_cat"]]
    el = par["income_elasticity"]
    elast = np.array([float(el.get(x, el["default"])) for x in goods])

    ch = pd.read_csv(PDIR / "chains.csv")
    gen, nogen = par["generic_inputs"], set(par.get("no_generic", []))
    tmix = par["tier_mix"]

    def base_inputs(good: str) -> np.ndarray:
        row = np.zeros(G)
        s = SECTORS[sector_of[gi[good]]]
        if good not in nogen:
            for k, v in (gen.get(s) or gen["default"]).items():
                if k != good:
                    row[gi[k]] += float(v)
        for _, r in ch[ch["good"] == good].iterrows():
            row[gi[r["input"]]] += float(r["coef"])
        return row

    rows = []
    for good in goods:
        s = SECTORS[sector_of[gi[good]]]
        rows.append(dict(tech_id=f"{good}.base", good=good, name=f"{good} (1958 practice)", world_first=0, india_first=0,
                         replaces="", A=base_inputs(good), lab_rel=1.0, tier=np.array(tmix[s], float), cap_rel=1.0,
                         prereq=[], source="base", decline=0.0, land=1.0))
    tp = extra or PDIR / "techniques.csv"
    if Path(tp).is_file():
        tx = pd.read_csv(tp)
        for _, r in tx.iterrows():
            good = r["good"]
            s = SECTORS[sector_of[gi[good]]]
            prev = r.get("replaces") if isinstance(r.get("replaces"), str) else f"{good}.base"
            pa = next((x for x in rows if x["tech_id"] == prev), None)
            A = (pa["A"] if pa is not None else base_inputs(good)).copy()
            for k, m in _pairs(r.get("input_mult")).items():
                A[gi[k]] *= m
            for k, v in _pairs(r.get("input_add")).items():
                A[gi[k]] += v
            A = np.maximum(A, 0.0)
            tier = (pa["tier"] if pa is not None else np.array(tmix[s], float)).copy()
            names = par["tiers"]
            for k, v in _pairs(r.get("tier_shift")).items():
                tier[names.index(k)] += v
            tier = np.maximum(tier, 0.0)
            tier = tier / tier.sum()
            lab = float(r["labour_rel"]) if pd.notna(r.get("labour_rel")) else 1.0
            cap = float(r["capital_rel"]) if pd.notna(r.get("capital_rel")) else 1.0
            base_lab = pa["lab_rel"] if pa is not None else 1.0
            base_cap = pa["cap_rel"] if pa is not None else 1.0
            rows.append(dict(tech_id=r["tech_id"], good=good, name=r.get("name", r["tech_id"]),
                             world_first=int(r["world_first"]) if pd.notna(r.get("world_first")) else 0,
                             india_first=_india_first(r), sov_first=_sov_first(r, par),
                             replaces=prev, A=A, lab_rel=base_lab * lab, tier=tier, cap_rel=base_cap * cap,
                             prereq=[x for x in str(r.get("prereq") or "").split(";") if x and x != "nan"],
                             source=r.get("source", ""), decline=float(r["cost_decline"]) if pd.notna(r.get("cost_decline")) else 0.0,
                             land=(pa["land"] if pa is not None else 1.0) * (float(r["land_rel"]) if pd.notna(r.get("land_rel")) else 1.0)))
    T = len(rows)
    A = np.vstack([r["A"] for r in rows])
    good_of = np.array([gi[r["good"]] for r in rows])
    lab_rel = np.array([r["lab_rel"] for r in rows])
    ids = [r["tech_id"] for r in rows]
    rep = [r["replaces"] for r in rows]
    ls = np.array([bool(rep[t]) and lab_rel[t] < lab_rel[ids.index(rep[t])] for t in range(T)])
    em, bm = par["emission"], par["biomass"]
    co2 = sum(A[:, gi[k]] * v for k, v in em.items())
    bio = sum(A[:, gi[k]] * v for k, v in bm.items())
    imp = par["imported_capital"]
    imp_k = np.array([float(imp.get(SECTORS[sector_of[j]], imp["default"])) for j in good_of])
    va = 1.0 - A.sum(axis=1)
    if (va < 0.02).any():
        bad = [ids[t] for t in np.where(va < 0.02)[0]]
        raise ValueError(f"techniques with value added below 2% of output: {bad}")
    meta = pd.DataFrame({"tech_id": ids, "good": [r["good"] for r in rows], "name": [r["name"] for r in rows],
                         "source": [r["source"] for r in rows]})
    return Catalog(goods=goods, sector_of=sector_of, tradable=tradable, les=les, elast=elast, base=base,
                   tech_ids=ids, good_of=good_of, A=A, lab_rel=lab_rel, tier=np.vstack([r["tier"] for r in rows]),
                   cap_rel=np.array([r["cap_rel"] for r in rows]), imp_k=imp_k,
                   world_first=np.array([r["world_first"] for r in rows]), india_first=np.array([r["india_first"] for r in rows]),
                   sov_first=np.array([r.get("sov_first", 0) for r in rows]),
                   replaces=rep, prereq=[r["prereq"] for r in rows], labour_saving=ls, land_rel=np.array([r["land"] for r in rows]), cost_decline=np.array([r["decline"] for r in rows]), co2=co2, biomass=bio, meta=meta)
