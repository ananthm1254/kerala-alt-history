"""Typed struct-of-arrays state of core v3 (sim/design: collab/core-v3/BRIEF.md section 2). Money in Rs lakh a month unless stated."""
from __future__ import annotations

import copy
import pickle
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

SECTORS = ("rice_food", "plantations", "coconut_coir", "cashew", "fisheries", "forestry_mining", "other_traditional", "modern_mfg",
           "construction_utilities", "trade_transport_tourism", "finance_realestate", "public_admin_edu_health", "it_business")
GOODS = ("rice", "other_food", "clothing", "fuel_light", "housing_services", "other")
DIVISIONS = ("travancore", "cochin", "malabar", "canara", "islands")
SETTLEMENTS = ("rural", "town", "city")
COMMUNITIES = ("savarna", "avarna", "dalit", "christian", "muslim")
CLASSES = ("owner", "tenant", "labourer", "worker", "middle", "business")
INSTITUTIONS = ("hh", "firm", "se", "coop", "bank", "rbk", "gov", "row", "inf")        # V3-53: inf = the informal credit sector (chitty funds and moneylenders)
INSTRUMENTS = ("currency", "deposits", "loans", "gov_debt_dom", "gov_debt_ext", "reserves", "equity", "fund", "chitty", "inf_loans", "small_sav")
IMPORT_GROUPS = ("sugar", "other_food", "cloth", "kerosene_fuel", "fuel_inputs", "raw_cashew", "machinery", "intermediates", "other_consumer")
EXPORT_GROUPS = ("plantations", "coconut_coir", "cashew", "other")
N_BANDS = 21          # 0-4, 5-9, ..., 95-99, 100+


@dataclass(slots=True)
class Population:
    div_of_slot: np.ndarray     # (80,) division index of each taluk slot, -1 inactive
    n: np.ndarray               # (80, 3, 21, 2, 5) persons by taluk slot x settlement x age band x sex x community
    births_ytd: float = 0.0
    deaths_ytd: float = 0.0


@dataclass(slots=True)
class Cells:
    """The 450 household cells (division x settlement x community x class): arrays of shape (5, 3, 5, 6)."""
    cs: np.ndarray              # class share inside (division, settlement, community)
    persons: np.ndarray
    income: np.ndarray          # net of direct tax, Rs lakh a month
    gross: np.ndarray
    tax: np.ndarray
    cons: np.ndarray
    deposits: np.ndarray        # the households' money memo (notes and deposits), Rs lakh
    exp_income: np.ndarray      # expected (smoothed, de-seasonalised) disposable income
    labour_force: np.ndarray    # persons
    employed: np.ndarray
    unemployed: np.ndarray


@dataclass(slots=True)
class Sectors:
    """The 13 econ sectors."""
    output: np.ndarray          # value, Rs lakh a month
    cap: np.ndarray             # capacity: output at utilisation 1.0 and season 1.0 at base prices, Rs lakh a month
    util: np.ndarray
    price: np.ndarray           # price index, 1.0 at 1961-12
    wage_bill: np.ndarray
    surplus: np.ndarray
    employment: np.ndarray      # persons
    export: np.ndarray          # Rs lakh
    inventory: np.ndarray       # Rs lakh (value, finished goods)


@dataclass(slots=True)
class V3State:
    label: str
    pop: Population
    cells: Cells
    sec: Sectors
    ledger_pos: np.ndarray                      # (8 institutions, 8 instruments): assets positive, liabilities negative
    bank_nonfin: float = 0.0                    # bank assets outside the ledger instruments (so that bank net worth = capital)
    sc: dict = field(default_factory=dict)      # named scalar stocks and last-month flows
    cal: dict = field(default_factory=dict)     # calibration constants derived at the cutover (arrays or floats)
    hist: dict = field(default_factory=dict)    # ring buffers and lagged values
    marks: dict = field(default_factory=dict)   # the World's values at the cutover, for the round-trip and cutover checks

    def copy(self) -> "V3State":
        return copy.deepcopy(self)

    def save(self, path: Path) -> None:
        Path(path).write_bytes(pickle.dumps(self, protocol=4))

    @staticmethod
    def load(path: Path) -> "V3State":
        return pickle.loads(Path(path).read_bytes())
