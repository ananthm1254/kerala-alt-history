"""Prices (DESIGN section 4, packet E1-1): traded and non-traded prices, CPI by quintile, the real exchange rate.
All prices are indices, base year = 1.

Traded (A-EC15):      P_s = sum_c w_sc * P^W_c(t) / P^W_c(0) * e(t) / e(0)       (world-priced; tariff = 0 in real mode)
                      P_s = deflator_India(t) / deflator_India(0)               (India-priced)
Non-traded (A-EC20):  ln P_s = ln P_s(t-1) + dln P_T + (dln A_T - dln A_s) + kappa * ln(Y^d_s / Y*_s)
                      (Balassa-Samuelson cost push plus demand pressure). Given nominal demand D_s the price and
                      output solve P = Pc * (Y/Y*)^kappa, Y = D/P in closed form:  P = (Pc * (D / Y*)^kappa)^(1/(1+kappa)).
CPI by quintile (A-EC19, A-EC20):  CPI_q = sum_k w_qk P_k,  w_qk proportional to w0_k (m_q y / y0)^(eps_k - 1),
                      m_q = mean income of quintile q over the mean under a lognormal with sd sigma (until E1-4).
Real exchange rate:   rer_TN = P_N / P_T (internal; a rise is a real appreciation) and rer_india = CPI / CPI_India.
"""
from __future__ import annotations

from math import erf, sqrt

import numpy as np

from .drivers import Drivers
from .state import SECTORS
from kerala_sim import yamlcache

S = len(SECTORS)


def world_exposure(params: dict, year: int | None = None) -> dict:
    """{sector: share of its output sold to the rest of the world}: sum over the sector's commodities of
    sector_share x export_share x (1 - India's share of that commodity's exports), over the sector's covered share
    (econ_external.yaml, A-EC28/29). Sales to India are interstate and priced at India's domestic level (A-EC50)."""
    import yaml
    from ..paths import SIM
    ext = yamlcache.load((SIM / "params" / "econ_external.yaml"))
    num, den = {}, {}
    late = ext.get("late") or {}
    for c, d in ext["commodities"].items():
        s = d["sector"]
        row, xs = ext["partners"][c], d["export_share"]
        if year is not None and c in late and year >= int(late[c]["from"]):              # T-0105 8d: the `late` rows (1956) once they are in force
            row, xs = late[c]["partners"], late[c]["export_share"]
            ss = float(late[c].get("sector_share", d["sector_share"]))                     # A-TR-7: rubber's smaller share of the sector from 1956
        else:
            ss = d["sector_share"]
        num[s] = num.get(s, 0.0) + ss * xs * (1.0 - row[0])
        den[s] = den.get(s, 0.0) + ss
    if year is not None:
        for c, d in (ext.get("extra_commodities") or {}).items():                        # and the lines that start in 1956 (A-EC-G6)
            if year < int(d.get("active_from", 0)):
                continue
            s = d["sector"]
            row = (late.get(c) or {}).get("partners") or ext["partners_extra"][c]
            num[s] = num.get(s, 0.0) + d["sector_share"] * d["export_share"] * (1.0 - row[0])
            den[s] = den.get(s, 0.0) + d["sector_share"]
    return {s: num[s] / den[s] for s in num}


def traded(drv: Drivers, base: Drivers, params: dict, mode: str = "real") -> np.ndarray:
    """(S,) price index of every sector priced outside Kerala; non-tradables get nan.

    World-priced sectors (A-EC50): P_s = (1 - x_s) P_dom + x_s P_dom^(1-phi) P_border^phi, where P_dom is India's deflator
    index, P_border = world basket x INR/USD, x_s the share sold to the rest of the world and phi the pass-through of
    border prices to producers (real mode: boards, floors, duties and lags damp it; sovereign mode: 1, no Indian controls)."""
    out = np.full(S, np.nan)
    dom = drv.deflator_india / base.deflator_india
    x = world_exposure(params, int(drv.year))
    phi = params.get("passthrough", {}).get(mode, 1.0)
    for j, s in enumerate(SECTORS):
        src = params["price_source"].get(s)
        if src == "india":
            out[j] = dom
        elif isinstance(src, dict):
            w = sum(src.values())
            border = sum(v / w * drv.pw[c] / base.pw[c] for c, v in src.items()) * drv.e / base.e
            xs = x.get(s, 1.0)
            out[j] = (1 - xs) * dom + xs * dom ** (1 - phi) * border ** phi
    return out


def nontraded(p_cost: np.ndarray, demand: np.ndarray, capacity: np.ndarray, kappa: float) -> tuple[np.ndarray, np.ndarray]:
    """Price and real output of non-tradables given cost-push price p_cost and nominal demand (same shapes)."""
    cap = np.where(capacity > 0, capacity, 1.0)
    p = (p_cost * np.maximum(demand, 1e-12) ** kappa / cap ** kappa) ** (1.0 / (1.0 + kappa))
    return p, demand / p


def _phi(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def _phi_inv(p: float) -> float:
    lo, hi = -10.0, 10.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if _phi(mid) < p else (lo, mid)
    return 0.5 * (lo + hi)


def quintile_means(sigma: float) -> np.ndarray:
    """Mean income of each quintile relative to the overall mean, lognormal with log-sd sigma."""
    z = [-np.inf] + [_phi_inv(q / 5) for q in (1, 2, 3, 4)] + [np.inf]
    return np.array([5 * (_phi(z[q + 1] - sigma) - _phi(z[q] - sigma)) for q in range(5)])


def budget_shares(w0: np.ndarray, eps: np.ndarray, y_rel: np.ndarray) -> np.ndarray:
    """(..., S) consumer budget shares at real income y_rel (relative to base mean), from base shares w0."""
    w = w0 * np.power(np.maximum(y_rel, 1e-6)[..., None], eps - 1.0)
    return w / w.sum(axis=-1, keepdims=True)


def cpi_by_quintile(price: np.ndarray, w0: np.ndarray, eps: np.ndarray, y_rel: np.ndarray, sigma: float) -> np.ndarray:
    """(D, 5): price (D, S), y_rel (D,) mean real income per head relative to base."""
    m = quintile_means(sigma)
    w = budget_shares(w0, eps, y_rel[:, None] * m[None, :])          # (D, 5, S)
    return np.einsum("dqs,ds->dq", w, price)


def cpi(price: np.ndarray, w0: np.ndarray, eps: np.ndarray, y_rel: np.ndarray) -> np.ndarray:
    return np.einsum("ds,ds->d", budget_shares(w0, eps, y_rel), price)


def rer_internal(price: np.ndarray, va0: np.ndarray, nt: np.ndarray) -> np.ndarray:
    """P_N / P_T with base-year value-added weights; (D,)."""
    wN, wT = va0 * nt, va0 * ~nt
    return (price @ wN / wN.sum()) / (price @ wT / wT.sum())
