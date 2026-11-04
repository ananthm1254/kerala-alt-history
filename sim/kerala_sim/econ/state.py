"""EconState: the engine's named numpy arrays, each with a dims tuple and a unit (DESIGN section 3).

Axes (symbols are used in the dims tuples; sizes live in ``Dims``):

    D draws (first, 1 = canon) . R regions (1 or 5) . S sectors (13) . H household cells (15 per region:
    5 quintiles x 3 communities) . I institutions (6) . C export commodities (16) . P trading partners (4)

Equations kept by the accounts (``accounts.py``):  SAM row sums = column sums;
NFA_t = NFA_{t-1} + saving - investment + valuation;  sum_R x[R] = national total.
Assumption A-EC1: all arrays are float64, shape (D, ...) with D first; money in Rs crore, persons in thousands.
Saved as ``<name>.npz`` (arrays) plus ``<name>.json`` (header: dims sizes, per-field dims and units, year, meta).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

SECTORS = ("rice_food", "plantations", "coconut_coir", "cashew", "fisheries", "forestry_mining",
           "other_traditional", "modern_mfg", "construction_utilities", "trade_transport_tourism",
           "finance_realestate", "public_admin_edu_health", "it_business")
REGIONS5 = ("Travancore", "Cochin", "Malabar", "Canara", "Islands")
INSTITUTIONS = ("households", "firms", "state_enterprises", "banks", "government", "rest_of_world")
# T-0092 Part B: the eight original lines first (indices unchanged: econ_m and saved arrays index by position), then
# the lines that exported nothing before 1956. The new lines are gated by `active_from` in econ_external.yaml, so
# 1948-55 is numerically unchanged (A-EC-G6).
COMMODITIES = ("pepper", "coconut_oil", "copra", "coir", "rubber", "tea", "cashew", "fish",
               "coffee", "cardamom", "spices_other", "coconut_other", "timber", "mineral_sands",
               "traditional_mfg", "manufactures")
PARTNERS = ("india", "ceylon", "gulf", "rest_of_world")
QUINTILES, COMMUNITIES = 5, ("Hindu", "Christian", "Muslim")


@dataclass(frozen=True)
class Dims:
    D: int = 1
    R: int = 5
    S: int = len(SECTORS)
    H: int = QUINTILES * len(COMMUNITIES)
    I: int = len(INSTITUTIONS)
    C: int = len(COMMODITIES)
    P: int = len(PARTNERS)

    def shape(self, dims: tuple[str, ...]) -> tuple[int, ...]:
        return tuple(getattr(self, d) for d in dims)


# name -> (dims, unit, meaning). E1 modules append here (append only).
FIELDS: dict[str, tuple[tuple[str, ...], str, str]] = {
    "gva": (("D", "R", "S"), "Rs crore, current", "gross value added by region and sector"),
    "gva_nat": (("D", "S"), "Rs crore, current", "national gross value added by sector (regions must sum to it)"),
    "employment": (("D", "R", "S"), "thousand", "employed persons"),
    "capital": (("D", "R", "S"), "Rs crore, 1948-49", "capital stock"),
    "tfp": (("D", "R", "S"), "index, 1948 = 1", "total factor productivity"),
    "price": (("D", "S"), "index, 1948 = 1", "sector output price"),
    "population": (("D", "R", "H"), "thousand", "persons by household cell"),
    "hh_income": (("D", "R", "H"), "Rs crore, current", "household income by cell"),
    "sam": (("D", "I", "I"), "Rs crore, current", "payments: sam[d, i, j] = flow received by i from j"),
    "saving": (("D", "I"), "Rs crore, current", "institution saving (incl. capital transfers received)"),
    "investment": (("D", "I"), "Rs crore, current", "institution investment (acquisition of real assets)"),
    "valuation": (("D", "I"), "Rs crore, current", "revaluation of net financial assets"),
    "nfa": (("D", "I"), "Rs crore, current", "net financial assets, end of year; sums to zero over I"),
    "exports": (("D", "C"), "Rs crore, current", "export value by commodity"),
    "exports_partner": (("D", "P"), "Rs crore, current", "export value by partner"),
    # E1-1 production and prices
    "output_real": (("D", "R", "S"), "Rs crore, base-year prices", "real value added"),
    "capacity": (("D", "R", "S"), "Rs crore, base-year prices", "capacity output Y*"),
    "tfp_gap": (("D", "R", "S"), "log", "ln(A / A_frontier)"),
    "vmp_ratio": (("D", "R", "S"), "ratio", "value of marginal product of labour / economy mean"),
    "rent_ratio": (("D", "R", "S"), "ratio", "rental rate of capital / economy mean"),
    "invest_real": (("D", "R", "S"), "Rs crore, base-year prices", "investment arriving next year, by sector"),
    "gdp": (("D",), "Rs crore, current", "GDP at factor cost (sum of sector value added)"),
    "consumption": (("D",), "Rs crore, current", "household consumption"),
    "govt_consumption": (("D",), "Rs crore, current", "government consumption"),
    "investment_total": (("D",), "Rs crore, current", "gross investment"),
    "cpi": (("D", "R"), "index, base = 1", "consumer prices, mean household"),
    "cpi_cell": (("D", "R", "H"), "index, base = 1", "consumer prices by household cell (quintile x community)"),
    "rer_tn": (("D", "R"), "ratio, base = 1", "non-traded / traded prices (rise = real appreciation)"),
    # E1-2 fiscal, E1-3 external, E1-4 labour and households, E1-5 firms and migration (appended)
    "revenue": (("D",), "Rs crore, current", "state revenue receipts incl. central transfers"),
    "tax_revenue": (("D",), "Rs crore, current", "state own tax revenue"),
    "central_transfers": (("D",), "Rs crore, current", "transfers from the Centre (zero in sovereign mode)"),
    "rev_spend": (("D",), "Rs crore, current", "state revenue expenditure incl. interest"),
    "interest": (("D",), "Rs crore, current", "interest on the public debt"),
    "capital_spend": (("D",), "Rs crore, current", "state capital expenditure"),
    "overall_balance": (("D",), "Rs crore, current", "overall budget balance (surplus +)"),
    "debt": (("D",), "Rs crore, current", "public debt, end of year"),
    "imports": (("D",), "Rs crore, current", "imports of goods and services"),
    "exports_total": (("D",), "Rs crore, current", "exports of goods (sum over commodities)"),
    "remittances": (("D",), "Rs crore, current", "emigrant remittances received"),
    "current_account": (("D",), "Rs crore, current", "current account balance (surplus +)"),
    "capital_account": (("D",), "Rs crore, current", "capital account inflow (external borrowing + FDI)"),
    "reserves": (("D",), "Rs crore, current", "Reserve Bank of Kerala reserves (sovereign mode; 0 in real mode)"),
    "notes": (("D",), "Rs crore, current", "Reserve Bank of Kerala notes (sovereign mode)"),
    "labour_force": (("D", "R"), "thousand", "labour force = workers + unemployed"),
    "unemployed": (("D", "R"), "thousand", "unemployed persons"),
    "unemployed_educated": (("D", "R"), "thousand", "educated job seekers (the queue)"),
    "wage": (("D", "R", "S"), "Rs a year", "wage per worker by sector"),
    "poverty": (("D", "R"), "percent", "poverty head-count ratio"),
    "gini": (("D", "R"), "ratio", "Gini of consumption"),
    "emigrant_stock": (("D",), "thousand", "emigrants abroad (pre-Gulf destinations)"),
    "firms_state_share": (("D",), "ratio", "state share of modern capital (firms engine; draw 0 broadcast)"),
    "firms_groups": (("D",), "count", "Kerala business groups alive (firms engine; draw 0 broadcast)"),
}


@dataclass
class EconState:
    year: int = 1948
    dims: Dims = field(default_factory=Dims)
    a: dict[str, np.ndarray] = field(default_factory=dict)
    meta: dict = field(default_factory=dict)

    @classmethod
    def zeros(cls, year: int = 1948, dims: Dims | None = None, **meta) -> "EconState":
        dims = dims or Dims()
        a = {k: np.zeros(dims.shape(v[0]), dtype=np.float64) for k, v in FIELDS.items()}
        return cls(year, dims, a, dict(meta))

    def __getitem__(self, k: str) -> np.ndarray:
        return self.a[k]

    def __setitem__(self, k: str, v) -> None:
        if k not in FIELDS:
            raise KeyError(f"unknown field {k!r}; add it to FIELDS")
        v = np.asarray(v, dtype=np.float64)
        want = self.dims.shape(FIELDS[k][0])
        if v.shape != want:
            raise ValueError(f"{k}: shape {v.shape} != {want} for dims {FIELDS[k][0]}")
        self.a[k] = v

    def copy(self) -> "EconState":
        return EconState(self.year, self.dims, {k: v.copy() for k, v in self.a.items()}, dict(self.meta))

    def header(self) -> dict:
        return {"version": 1, "year": self.year, "dims": self.dims.__dict__,
                "fields": {k: {"dims": list(FIELDS[k][0]), "unit": FIELDS[k][1]} for k in self.a}, "meta": self.meta}

    def save(self, path) -> Path:
        p = Path(path).with_suffix("")
        p.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(p.with_suffix(".npz"), **self.a)
        p.with_suffix(".json").write_text(json.dumps(self.header(), indent=1, default=float), encoding="utf-8")
        return p.with_suffix(".npz")

    @classmethod
    def load(cls, path) -> "EconState":
        p = Path(path).with_suffix("")
        h = json.loads(p.with_suffix(".json").read_text(encoding="utf-8"))
        dims = Dims(**h["dims"])
        with np.load(p.with_suffix(".npz")) as z:
            a = {k: z[k].astype(np.float64) for k in z.files}
        for k, v in a.items():
            if k not in FIELDS or v.shape != dims.shape(FIELDS[k][0]):
                raise ValueError(f"bad field {k} in {p}")
        return cls(h["year"], dims, a, h.get("meta", {}))
