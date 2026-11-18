"""Migration block (DESIGN section 4, packet E1-5): pre-Gulf emigration and the remittances it sends home.

Per destination d (Ceylon, Malaya and Burma), A-EC40 / A-EC41:
    out_d = pop x gross_rate x access_d(year) x (wage_gap_t)^eps x (1 + network x stock / pop)
    stock_d(t) = stock_d(t-1) (1 - return_rate) + out_d
    remittances_d = stock_d x r_d x (income per head_t / income per head_0)^eta          (Rs crore)
wage_gap_t = wage_gap0 x (home real wage_0 / home real wage_t): richer at home, less to gain abroad. The Gulf (from the
early 1970s) is E2: ``gulf_flow`` returns zero here and is the hook. Population is the demography engine's, not reduced here.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import yaml

from ..paths import SIM
from kerala_sim import yamlcache

PARAMS = SIM / "params" / "econ_firms_migration.yaml"
DESTS = ("ceylon", "malaya_burma")


def load_params() -> dict:
    return yamlcache.load(PARAMS)["migration"]


@dataclass
class MigrationState:
    year: int
    stock: np.ndarray            # (D, n_dest) thousand
    outflow: np.ndarray          # (D,) thousand a year
    remittances: np.ndarray      # (D,) Rs crore
    income0: float               # income per head at the base (Rs crore per thousand persons)
    wage0: np.ndarray            # (D,) real wage at the base


def access(par: dict, dest: str, year: int) -> float:
    m = 1.0
    for y, mult in par["access"][dest]:
        if year >= y:
            m = mult
    return float(m)


def gulf_flow(year: int, D: int) -> np.ndarray:
    """E2 hook: Gulf emigration (thousand) and its remittances arrive with the Gulf-era packet."""
    return np.zeros(D)


def initial(par: dict, D: int, Y: np.ndarray, pop: float, real_wage: np.ndarray, year: int = 1948) -> MigrationState:
    stock = np.tile([par["stock_1948"][d] for d in DESTS], (D, 1))
    s = MigrationState(year, stock, np.zeros(D), np.zeros(D), float(Y[0] / pop), real_wage.copy())
    s.remittances = remit_value(par, s, Y, pop)
    return s


def remit_value(par: dict, s: MigrationState, Y: np.ndarray, pop: float) -> np.ndarray:
    r = np.array([par["remit_per_emigrant_rs"][d] for d in DESTS])
    infl = (Y / pop / s.income0) ** par["remit_income_elasticity"]
    return (s.stock * r[None, :]).sum(axis=1) * infl / 1e4 * 1.0      # thousand persons x Rs -> Rs crore: x1e3 / 1e7


def step(par: dict, prev: MigrationState, year: int, Y: np.ndarray, pop: float, real_wage: np.ndarray) -> MigrationState:
    gap = par["wage_gap0"] * prev.wage0 / np.maximum(real_wage, 1e-9)
    out = np.zeros_like(prev.stock)
    for j, d in enumerate(DESTS):
        out[:, j] = (pop * par["gross_rate"] * access(par, d, year) * gap ** par["wage_elasticity"]
                     * (1 + par["network"] * prev.stock[:, j] / pop)) / len(DESTS)
    stock = prev.stock * (1 - par["return_rate"]) + out + gulf_flow(year, len(Y))[:, None] * 0
    s = MigrationState(year, stock, out.sum(axis=1), np.zeros(len(Y)), prev.income0, prev.wage0)
    s.remittances = remit_value(par, s, Y, pop)
    return s
