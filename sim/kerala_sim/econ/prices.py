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

S = len(SECTORS)


def traded(drv: Drivers, base: Drivers, params: dict) -> np.ndarray:
    """(S,) price index of every sector priced outside Kerala; non-tradables get nan."""
    out = np.full(S, np.nan)
    for j, s in enumerate(SECTORS):
        src = params["price_source"].get(s)
        if src == "india":
            out[j] = drv.deflator_india / base.deflator_india
        elif isinstance(src, dict):
            w = sum(src.values())
            pw = sum(v / w * drv.pw[c] / base.pw[c] for c, v in src.items())
            out[j] = pw * drv.e / base.e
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
