"""Loaders for real-world baseline data.

Raw files (``sim/data/raw``) are kept unchanged; hand-entered, sourced tables live in
``sim/data/manual``. ``build_processed()`` turns raw spreadsheets into tidy CSVs in
``sim/data/processed`` so engines never parse spreadsheets at run time.
Every source is listed in ``sim/data/SOURCES.md``.
"""
from __future__ import annotations

import warnings
from functools import lru_cache

import numpy as np
import pandas as pd

from .paths import MANUAL, PROCESSED, RAW


# ---------------------------------------------------------------- processed builders
def _build_rainfall() -> pd.DataFrame:
    sub = pd.read_csv(RAW / "imd_subdivision_rainfall_1901-2015.csv")
    ind = pd.read_csv(RAW / "imd_allindia_areawt_1901-2015.csv")
    out = pd.DataFrame({"year": range(1901, 2016)})
    for name, key in [("KERALA", "kerala"), ("COASTAL KARNATAKA", "coastal_karnataka")]:
        s = sub[sub.SUBDIVISION == name].set_index("YEAR")
        out[f"{key}_jjas_mm"] = out.year.map(s["Jun-Sep"])
        out[f"{key}_annual_mm"] = out.year.map(s["ANNUAL"])
    i = ind.set_index("YEAR")
    out["india_jjas_mm"] = out.year.map(i["Jun-Sep"])
    return out


def _build_south_india_prices() -> pd.DataFrame:
    """Allen & Studer (2009) Southern India: consolidated rice price (g silver/kg) and CPI."""
    s = pd.read_excel(RAW / "india_allen_studer_v2.xls", "south", header=None)
    d = s.iloc[14:, [0, 72, 85]].copy()
    d.columns = ["year", "rice_g_silver_per_kg", "cpi_south_india"]
    d["year"] = pd.to_numeric(d["year"], errors="coerce")
    d = d[d.year.between(1595, 1950)].astype(float)
    d["year"] = d.year.astype(int)
    return d.reset_index(drop=True)


def _build_pepper_amsterdam() -> pd.DataFrame:
    """VOC auction sales, Amsterdam (de Zwart): black pepper price (guilders/pond) and quantity."""
    v = pd.read_excel(RAW / "voc_auction_sales_1650-1790.xlsx", "data", header=None)
    d = v.iloc[2:, [0, 31, 32]].copy()
    d.columns = ["year", "pepper_fl_per_pond", "pepper_qty_pond"]
    d = d.apply(pd.to_numeric, errors="coerce").dropna(subset=["year"])
    d["year"] = d.year.astype(int)
    return d.reset_index(drop=True)


def _build_maddison() -> pd.DataFrame:
    m = pd.read_excel(RAW / "mpd2023_web.xlsx", "Full data")
    m = m[m.countrycode.isin(["IND", "LKA", "GBR", "IDN", "MYS"]) & m.year.between(1600, 2022)]
    return m[["countrycode", "year", "gdppc", "pop"]].reset_index(drop=True)


BUILDERS = {
    "rainfall": _build_rainfall,
    "south_india_prices": _build_south_india_prices,
    "pepper_amsterdam": _build_pepper_amsterdam,
    "maddison": _build_maddison,
}


def build_processed() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for name, fn in BUILDERS.items():
            fn().to_csv(PROCESSED / f"{name}.csv", index=False)


@lru_cache(maxsize=None)
def processed(name: str) -> pd.DataFrame:
    path = PROCESSED / f"{name}.csv"
    if not path.exists():
        build_processed()
    return pd.read_csv(path)


@lru_cache(maxsize=None)
def manual(name: str) -> pd.DataFrame:
    return pd.read_csv(MANUAL / f"{name}.csv")


# ---------------------------------------------------------------- convenience views
def census(unit: str, min_quality: str = "low") -> pd.DataFrame:
    order = {"low": 0, "medium": 1, "high": 2}
    c = manual("census")
    c = c[(c.unit == unit) & (c.quality.map(order) >= order[min_quality])]
    return c.sort_values("year").reset_index(drop=True)


def kerala_jjas_anomaly() -> pd.Series:
    """Kerala June–September rainfall as fractional anomaly from the 1901–2015 mean."""
    r = processed("rainfall").set_index("year")
    k = r["kerala_jjas_mm"]
    return (k / k.mean() - 1.0).rename("kerala_jjas_anom")


def famine_years(south_only: bool = False) -> set[int]:
    f = manual("famines_india")
    if south_only:
        f = f[f.south_india == 1]
    years: set[int] = set()
    for _, r in f.iterrows():
        years.update(range(int(r.start), int(r.end) + 1))
    return years


def interpolate_census(unit: str, years, min_quality: str = "medium") -> np.ndarray:
    """Log-linear interpolation between census points (for backtest inputs only)."""
    c = census(unit, min_quality)
    return np.exp(np.interp(years, c.year, np.log(c.total.astype(float))))
