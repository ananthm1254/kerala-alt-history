"""Exogenous paths for the economic engine (packet E1-1): the world's and India's real history, read and never
simulated (DESIGN v1 section 4.1). Real mode uses them as they are; sovereign mode changes them only through named
ledger switches.

    drivers(year) -> Drivers: INR/USD, India's GDP deflator and CPI, world prices by Pink Sheet series, India's and
    the US's TFP growth (PWT), Kerala's population and workers, the schooling gap with India, India's investment
    share and the state's revenue spending as a share of NSDP.

Gaps (A-EC22, C): series are linearly interpolated between observed years and held flat beyond the last one, except
literacy, which follows its last decade's trend (capped at 95%). Kerala's work participation is held at 1981 after 1981.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
import pandas as pd

from .. import data
from . import inputs


def _interp(s: pd.Series, year: float) -> float:
    s = s.dropna().sort_index()
    return float(np.interp(year, s.index.astype(float), s.to_numpy(float)))


def _trend(s: pd.Series, year: float, cap: float) -> float:
    s = s.dropna().sort_index()
    if year <= s.index[-1]:
        return _interp(s, year)
    y1, y0 = s.index[-1], s.index[-2]
    slope = (s.iloc[-1] - s.iloc[-2]) / (y1 - y0)
    return float(min(cap, s.iloc[-1] + slope * (year - y1)))


def _smooth_growth(s: pd.Series, year: int, window: int) -> float:
    """A-EC-G4: the mean yearly log growth of `s` over the `window` years centred on `year`, from the years the series
    has (PWT rtfpna for India starts in 1954, so the early windows are shorter)."""
    g = np.log(s.dropna().sort_index()).diff().dropna()
    h = window // 2
    part = g[(g.index >= year - h) & (g.index <= year + h)]
    return float(part.mean()) if len(part) else 0.0


@lru_cache(maxsize=None)
def _ser(name: str, region: str) -> pd.Series:
    return inputs.series(name, region)


@lru_cache(maxsize=1)
def _kerala_pop() -> pd.Series:
    s = _ser("population", "KERALA")
    return s[s > 1e6] / 1e3                    # persons -> thousand (census rows in lakh are dropped)


@lru_cache(maxsize=1)
def _india_lit() -> pd.Series:
    return data.manual("india_literacy").set_index("year")["literacy_total"] * 100


@lru_cache(maxsize=1)
def _govt_share() -> pd.Series:
    """State revenue spending / NSDP at current prices, at the years both are observed or interpolable."""
    rev = _ser("state_revenue_expenditure", "KERALA")
    nsdp = _ser("nsdp_current:Net State Domestic Product", "KERALA") / 100          # Rs lakh -> crore
    ln = np.log(nsdp)
    return pd.Series({y: rev[y] / float(np.exp(_interp(ln, y))) for y in rev.index})


@dataclass
class Drivers:
    year: int
    e: float                    # INR per US$
    deflator_india: float       # India GDP deflator (WDI, base varies)
    cpi_india: float            # WDI 2010 = 100
    pw: dict = field(default_factory=dict)  # world prices by series, $/unit
    g_india: float = 0.0        # dlnTFP India (PWT rtfpna) from year-1 to year
    g_world: float = 0.0        # dlnTFP USA
    pop: float = 0.0            # Kerala, thousand
    wpr: float = 0.0            # work participation, % of population
    school_gap: float = 0.0     # Kerala minus India, years of schooling (A-MA2: 5 x literacy gap)
    invest_share: float = 0.0   # India gross capital formation / GDP
    govt_share: float = 0.0     # Kerala state revenue spending / NSDP
    # optional overrides set by the pipeline (sovereign mode); None = use the production.yaml placeholder (E1-1)
    g_cons_share: float | None = None    # government consumption / nominal GDP (fiscal.py)
    ca_gdp: float | None = None          # current account surplus / GDP (absorption = income x (1 + remittances - ca)) (external.py)
    remit_gdp: float | None = None       # remittances / GDP (migration.py)
    cpi_link: float | None = None        # one owner (T-0128): the year's gross consumer-price growth the World's price level sets; econ keeps its relative prices
    research_dlnA: object = None         # D24 E5 (A-RS-9): the year's change in research's productivity term by sector (S,); None = off
    trend_add_off: object = None         # D20 (b), A-PD-L2: (S,) 1 where the A-EC-G3/G4 addition is retired (production's index carries it); None = off



def world_series(params: dict) -> list[str]:
    out = set()
    for src in params["price_source"].values():
        if isinstance(src, dict):
            out |= set(src)
    return sorted(out)


def _fx(year: int) -> float:
    """INR per US$: WDI from 1960, the Penn/IMF series (1950-) before it (A-EC22: held flat before 1950)."""
    if year >= 1960:
        return _interp(_ser("PA.NUS.FCRF", "IND"), year)
    return _interp(_ser("exchange_rate_XDC_USD_PA_RT", "IND"), year)


def drivers(year: int, params: dict, years_per_lit: float = 5.0, over: dict | None = None) -> Drivers:
    """``over``: field overrides (sovereign mode: pop, wpr, invest_share, govt_share ...). Pre-1960 world and India
    prices are held at their 1960 level (gap 2 in STATUS.md); a ledger or a data packet replaces them."""
    tf_i, tf_w = _ser("rtfpna", "IND"), _ser("rtfpna", "USA")
    g_i = np.log(_interp(tf_i, year) / _interp(tf_i, year - 1))
    g_w = np.log(_interp(tf_w, year) / _interp(tf_w, year - 1))
    tp = params.get("tfp") or {}
    if year >= int(tp.get("frontier_smooth_from", 9999)):     # A-EC-G4: the frontier's trend, not its harvest years
        w = int(tp.get("frontier_smooth_window", 11))
        g_i, g_w = _smooth_growth(tf_i, year, w), _smooth_growth(tf_w, year, w)
    lit_k = _trend(_ser("literacy_rate_persons", "KERALA"), year, 95.0)
    lit_i = _trend(_india_lit(), year, 95.0)
    wpr = _ser("work_participation_rate", "KERALA")
    d = Drivers(
        year=year, e=_fx(year),
        deflator_india=_interp(_ser("NY.GDP.DEFL.ZS", "IND"), year),
        cpi_india=_interp(_ser("FP.CPI.TOTL", "IND"), year),
        pw={k: _interp(_ser(k, "WLD"), year) for k in world_series(params)},
        g_india=float(g_i), g_world=float(g_w), pop=_interp(_kerala_pop(), year),
        wpr=_interp(wpr, min(year, int(wpr.index.max()))),
        school_gap=years_per_lit * (lit_k - lit_i) / 100,
        invest_share=_interp(_ser("NE.GDI.TOTL.ZS", "IND"), year) / 100,
        govt_share=_interp(_govt_share(), year))
    for k, v in (over or {}).items():
        setattr(d, k, v)
    return d


# ------------------------------------------------------------------------------------------------ T-0116: India's prices before 1960
@lru_cache(maxsize=1)
def _india_wpi_fy() -> dict:
    """India's wholesale price index by fiscal year (April-March), base 1952-53 = 100, from
    `data/manual/india_macro_1948_1960.csv` (RBI, Economic Adviser's index; tagged sources in the file)."""
    from ..paths import SIM
    t = pd.read_csv(SIM / "data" / "manual" / "india_macro_1948_1960.csv")
    t = t[(t["series"] == "india_wpi") & (t["unit"] == "index 1952-53=100") & t["period"].astype(str).str.match(r"^\d{4}-\d{2}$")]
    out = {}
    for p, v in zip(t["period"].astype(str), t["value"]):
        y0, y1 = int(p[:4]), int(p[5:7])
        if y1 == (y0 + 1) % 100 and pd.notna(v):          # a fiscal year "1956-57", not a month "1956-04"
            out[y0] = float(v)
    return out


def india_price_ratio(year: int, cfg: dict) -> float:
    """A-EC-P1 (T-0116): India's price level in calendar ``year`` over ``cfg['chain_base']`` (1956), from the wholesale
    index's fiscal years (calendar y = mean of FY y-1/y and FY y/y+1). FY 1960-61 is an estimate (grade E): FY 1959-60
    rolled forward by WDI's 1960-61 deflator growth (``cfg['fy1960_est_growth']``)."""
    fy = dict(_india_wpi_fy())
    if 1960 not in fy:
        fy[1960] = fy[1959] * (1 + float(cfg["fy1960_est_growth"]))
    cal = lambda y: (fy[y - 1] + fy[y]) / 2
    return cal(min(int(year), 1960)) / cal(int(cfg["chain_base"]))


def india_deflator_chained(year: int, flat_level: float, cfg: dict) -> float:
    """A-EC-P1: the India deflator the econ model reads in sovereign mode from ``cfg['from']`` (1957). Before 1960 WDI
    has no deflator and `drivers` holds its 1960 level (``flat_level``); from the switch the level moves with the
    wholesale index chained at 1956, and from 1960 with WDI's own growth on the chained 1960 level, so there is no step
    at 1957 or at 1960."""
    if year < 1960:
        return flat_level * india_price_ratio(year, cfg)
    wdi = _ser("NY.GDP.DEFL.ZS", "IND")
    return flat_level * india_price_ratio(1960, cfg) * _interp(wdi, year) / _interp(wdi, 1960)
