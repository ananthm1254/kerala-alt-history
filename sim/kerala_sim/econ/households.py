"""Household block (DESIGN section 4, packet E1-4): income by cell, saving, poverty and the Gini.

Cells are quintile x community (15 per region, state.py). Consumption is lognormal inside the population with log-sd
sigma_t (A-EC34); a quintile's share of the total is Phi(z_{q+1} - s) - Phi(z_q - s), and community c inside a quintile
takes population share x income multiplier (A-EC35). Poverty = Phi((ln z - ln mean + s^2/2) / s) with the line z in
base-year Rs (A-EC37); Gini = 2 Phi(s / sqrt 2) - 1.
Household income = GDP - direct taxes - retained profits + remittances + interest passed through (A-EC38); saving is that
income less consumption (the production closure's C), so a household never saves what it did not earn.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import erf, sqrt

import numpy as np

from . import inputs, prices
from .state import COMMUNITIES, QUINTILES

_Z = [-np.inf] + [float(prices._phi_inv(q / 5)) for q in (1, 2, 3, 4)] + [np.inf]


def _phi(x):
    return 0.5 * (1.0 + np.vectorize(erf)(np.asarray(x, dtype=float) / sqrt(2.0)))


def poverty_line(par: dict) -> float:
    h = par["households"]
    cpi = inputs.series("FP.CPI.TOTL", "IND")
    return h["poverty_line_1973_74_rs_month"] * 12 / float(cpi[h["poverty_line_year"]] / cpi[h["poverty_line_base_year"]])


def survey_ratio(mean_c_rs: float, year: int = 1961) -> float:
    """Model mean consumption per head (Rs a year) over the NSS survey mean (Kerala rural/urban MPCE weighted by the urban
    share, A-EC37): the poverty line is scaled by it so the head count is read against survey-consistent consumption."""
    u = float(inputs.series("urban_share", "KERALA")[year]) / 100
    mpce = (1 - u) * float(inputs.series("nss_mpce_total_rural", "KERALA")[year]) + u * float(
        inputs.series("nss_mpce_total_urban", "KERALA")[year])
    return mean_c_rs / (mpce * 12)


def community_shares(mode: str, par: dict, canon_shares: np.ndarray | None = None) -> np.ndarray:
    if mode == "real" or canon_shares is None:
        return np.array(par["households"]["community_share_real"], dtype=float)
    return np.asarray(canon_shares, dtype=float)


def dualism(v: np.ndarray, L: np.ndarray) -> np.ndarray:
    """Labour-weighted sd of ln(VMP ratio), (D,)."""
    w = L / L.sum(axis=1, keepdims=True)
    lv = np.log(np.maximum(v, 1e-9))
    m = (w * lv).sum(axis=1, keepdims=True)
    return np.sqrt((w * (lv - m) ** 2).sum(axis=1))


@dataclass
class HouseholdState:
    year: int
    income: np.ndarray            # (D, H) Rs crore, cell h = quintile * 3 + community
    income_total: np.ndarray      # (D,)
    saving: np.ndarray            # (D,) household saving, Rs crore
    sigma: np.ndarray
    poverty: np.ndarray           # (D,) percent
    gini: np.ndarray
    mean_consumption: np.ndarray  # (D,) Rs a head a year, base-year prices
    spread0: np.ndarray
    queue0: np.ndarray


def sigma_t(par: dict, mode: str, year: int, spread, spread0, queue_share, queue0, extra: float = 0.0) -> np.ndarray:
    h = par["households"]
    s = h["sigma0"] + h["gamma_dualism"] * (spread - spread0) + h["gamma_queue"] * (queue_share - queue0) + extra
    for sw in (h["switches"].get(mode) or {}).values():
        if year >= sw["year"]:
            s = s + sw["dsigma"]
    return np.clip(s, 0.2, 1.2)


def step(par: dict, mode: str, year: int, ctx: dict, prev: HouseholdState | None = None) -> HouseholdState:
    """``ctx``: Y, C (D,), pop (thousand), cpi (D,), direct_tax, remit, interest (D,), v, L (D, S), queue_share (D,),
    community (3,), optional policy_dsigma (float) and survey_ratio (scales the poverty line)."""
    h = par["households"]
    Y, C = ctx["Y"], ctx["C"]
    inc = Y - ctx["direct_tax"] - ctx.get("retained", h["retained_profit_share"] * Y) + ctx["remit"] + ctx["interest"]
    spread = dualism(ctx["v"], ctx["L"])
    if prev is None:
        spread0, queue0 = spread.copy(), ctx["queue_share"].copy()
    else:
        spread0, queue0 = prev.spread0, prev.queue0
    sg = sigma_t(par, mode, year, spread, spread0, ctx["queue_share"], queue0, ctx.get("policy_dsigma", 0.0))
    D = len(Y)
    comm = np.asarray(ctx["community"], dtype=float)
    cell = comm * np.array(h["community_income"], dtype=float)
    cell = cell / cell.sum()
    q_share = np.array([[float(_phi(_Z[q + 1] - sg[d]) - _phi(_Z[q] - sg[d])) for q in range(QUINTILES)] for d in range(D)])
    income = (inc[:, None, None] * q_share[:, :, None] * cell[None, None, :]).reshape(D, QUINTILES * len(COMMUNITIES))
    mean_c = C * 1e7 / (ctx["pop"] * 1e3) / ctx["cpi"]            # Rs a head a year, base-year prices
    pov = 100 * _phi((np.log(poverty_line(par) * ctx.get("survey_ratio", 1.0)) - np.log(mean_c) + sg ** 2 / 2) / sg)
    gini = 2 * _phi(sg / sqrt(2)) - 1
    return HouseholdState(year, income, inc, inc - C, sg, pov, gini, mean_c, spread0, queue0)
