"""Macro engine (v1, 2026-10-19): Kerala's income per head relative to India's, 1888-1947.

Built for the 1888-1947 user directions (a smaller Meiji-style modernisation against strong resistance; private
companies first, then a growing state sector). The **baseline is real**: India's GDP per head (Maddison 2023) and
its literacy, population and price level. Kerala differs from India only through explicit, logged channels, so a
Kerala that does what India did tracks India.

    y_K(t) = y_I(t) * R(t)          (GDP per head, Maddison 2011 $)
    ln R(t) = ln R0 + ln A(t) + alpha * ln k(t) + (1 - alpha) * theta * (s_K - s_I) + land(t) + tot(t)

* ``A`` relative productivity (TFP): grows by ``g_mod * M(t) + g_elec * E(t)`` a year, where M is the modernisation
  programme's realised intensity (0-1, a policy input cut by obstruction) and E power use per head relative to its
  1947 target path (A-MA5, A-MA6). Calibration: Meiji Japan's GDP per head grew about 1.3 points a year faster than
  India's in 1885-1940; a programme "smaller than Japan's" at full intensity is allowed 0.35 points of TFP (A-MA5).
* ``k`` capital per head relative to India: K(t+1) = (1 - delta) K(t) + I(t), with India investing ``s_I`` of GDP
  (A-MA3) and Kerala ``s_trad`` plus its modern private and public investment (from the firms and fiscal blocks).
* ``s`` years of schooling of adults, ~ 5 x literacy (A-MA2); theta = 0.08 (Mincerian return).
* ``land`` diminishing returns on fixed land: -0.24 x ln(relative population growth since 1888) (agriculture
  about 60% of output with a land share of 0.4; A-MA4). This is why real Kerala, which out-schooled India, did not
  out-earn it: its population grew about 0.5-0.8 points a year faster.
* ``tot`` export terms of trade: (x_K - x_I) x ln(P_exp / P_general), Kerala exporting x_K of output against India's
  x_I (A-MA7), with real India export prices 1927-39 and explicit logged war shocks outside them.

Backtest (``backtests/bt_macro.py``): with the real Travancore-Cochin literacy and population paths and no extra
programme, R stays within about 0.95-1.05 to 1947, matching the observation that Kerala's income per head was close
to India's average in the early 1950s (weak: no pre-1950 Kerala income series).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .. import data


@dataclass(frozen=True)
class MacroParams:
    alpha: float = 0.35          # capital share
    theta: float = 0.08          # A-MA2: return to a year of schooling
    years_per_lit: float = 5.0   # A-MA2: years of schooling per literate adult
    delta: float = 0.04          # depreciation
    s_india: float = 0.06        # A-MA3: India's investment share of GDP (Sivasubramonian-type estimates 5-7%)
    s_trad: float = 0.055        # A-MA3: Kerala's traditional (household, farm) investment share
    ky0: float = 2.5             # capital-output ratio in 1888, both
    land: float = 0.24           # A-MA4: agriculture share 0.6 x land elasticity 0.4
    g_mod: float = 0.0035        # A-MA5: TFP gain a year at full modernisation intensity
    g_elec: float = 0.0015       # A-MA6: TFP gain a year at full electrification
    x_kerala: float = 0.25       # A-MA7: export share of output, Kerala
    x_india: float = 0.08        # A-MA7: India (merchandise exports about 8% of national income)
    ni_1931_rs: float = 50.0     # India's national income per head 1931-32 (Rao: Rs 16,890 M / about 338 M)


def india_gdppc(year: int) -> float:
    m = data.processed("maddison")
    s = m[m.countrycode == "IND"].set_index("year")["gdppc"].dropna()
    return float(np.interp(year, s.index, s.values))


def country_gdppc(code: str, year: int) -> float:
    m = data.processed("maddison")
    s = m[m.countrycode == code].set_index("year")["gdppc"].dropna()
    return float(np.interp(year, s.index, s.values))


def india_pop(year: int) -> float:
    m = data.processed("maddison")
    s = m[m.countrycode == "IND"].set_index("year")["pop"].dropna()
    v = float(np.interp(year, s.index, s.values)) * 1000.0
    if year >= 1947:          # Maddison's IND series is partitioned India from 1947: rescale to undivided India
        v *= float(s.loc[1946]) * (s.loc[1946] / s.loc[1945]) / float(s.loc[1947])
    return v


def india_literacy(year: int) -> float:
    s = data.manual("india_literacy").set_index("year")["literacy_total"]
    return float(np.interp(year, s.index, s.values))


def export_tot(year: int, war: dict | None = None) -> float:
    """India's export prices relative to the general price level, normalised to 1927-29 = 1 (real 1927-39);
    1 outside those years except for explicit war shocks ``war`` {year: multiplier} (A-MA7b)."""
    from .economy import _wpi
    e = data.manual("india_export_prices_1927_1939").set_index("year")["export_1914"]
    w = _wpi()
    base = float(np.mean([e.loc[y] / w.loc[y] for y in (1927, 1928, 1929)]))
    v = float(e.loc[year] / w.loc[year] / base) if year in e.index else 1.0
    return v * (war or {}).get(year, 1.0)


def nominal_ni_per_head_india(year: int, p: MacroParams) -> float:
    """India's national income per head in current rupees, scaled from Rao's 1931-32 estimate by Maddison real
    growth and the CPI (A-MA8). Gives about Rs 29 in 1887 (Atkinson's 1895 estimate: Rs 27)."""
    from .economy import cpi
    return p.ni_1931_rs * india_gdppc(year) / india_gdppc(1931) * cpi(year) / cpi(1931)


@dataclass
class MacroState:
    year: int
    lnA: float = 0.0
    K_K: float = 0.0             # Kerala capital stock, Maddison $ (2011 prices)
    k_I: float = 0.0             # India's capital per head, same units
    pop0_K: float = 1.0
    pop0_I: float = 1.0
    lnR0: float = 0.0
    s_gap0: float = 0.0          # schooling gap in the start year (its level is in R0)


def init_state(year: int, pop_K: float, lit_K: float, R0: float, p: MacroParams) -> MacroState:
    y_I = india_gdppc(year)
    return MacroState(year=year, lnA=0.0, K_K=p.ky0 * y_I * R0 * pop_K, k_I=p.ky0 * y_I, pop0_K=pop_K,
                      pop0_I=india_pop(year), lnR0=float(np.log(R0)),
                      s_gap0=p.years_per_lit * (lit_K - india_literacy(year)))


def step(st: MacroState, p: MacroParams, pop_K: float, lit_K: float, M: float, E: float,
         invest_modern_share: float, tot: float) -> dict:
    """Advance one year. ``pop_K`` Kerala's population this year; ``lit_K`` adult literacy (both sexes); ``M``
    realised modernisation intensity; ``E`` electrification index; ``invest_modern_share`` Kerala's modern private and
    public investment as a share of GDP; ``tot`` export terms of trade. Returns the year's values, then moves the
    stocks to the next year."""
    y_I = india_gdppc(st.year)
    s_gap = p.years_per_lit * (lit_K - india_literacy(st.year))
    rel_pop = (pop_K / st.pop0_K) / (india_pop(st.year) / st.pop0_I)
    land = -p.land * np.log(rel_pop)
    k_rel0 = (p.ky0 * y_I * np.exp(st.lnR0)) / (p.ky0 * y_I)          # = R0: Kerala's 1888 capital per head vs India's
    k_rel = (st.K_K / pop_K) / st.k_I / k_rel0
    tot_term = (p.x_kerala - p.x_india) * np.log(tot)
    lnR = st.lnR0 + st.lnA + p.alpha * np.log(k_rel) + (1 - p.alpha) * p.theta * (s_gap - st.s_gap0) + land + tot_term
    R = float(np.exp(lnR))
    y_K = y_I * R
    inv = (p.s_trad + invest_modern_share) * y_K * pop_K
    out = {"year": st.year, "R": R, "gdppc_K": y_K, "gdppc_I": y_I, "k_rel": float(k_rel), "s_gap": s_gap,
           "school_term": (1 - p.alpha) * p.theta * (s_gap - st.s_gap0), "land": float(land),
           "tot_term": float(tot_term), "lnA": st.lnA, "invest_share": p.s_trad + invest_modern_share}
    st.K_K = (1 - p.delta) * st.K_K + inv
    pI0, pI1 = india_pop(st.year), india_pop(st.year + 1)
    st.k_I = ((1 - p.delta) * st.k_I * pI0 + p.s_india * y_I * pI0) / pI1
    st.lnA += p.g_mod * M + p.g_elec * E
    st.year += 1
    return out
