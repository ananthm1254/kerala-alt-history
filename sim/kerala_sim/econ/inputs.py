"""Loader for the economic engine's input digest. Reads ONLY ``sim/data/processed/econ_inputs.csv`` (packet E0-2).

The digest is built by ``sim/data/build_econ_inputs.py`` (series list at the top of that script) and is the one
processed file kept in git. Columns: group, series, region, year, month, value, unit, source. Annual unless month is set.

    inputs.series("Rubber, RSS3", "WLD")                       -> pd.Series indexed by year (USD/kg)
    inputs.series("EMP_2EMP_NB:ECO_SECTOR_AGR", "IND")
    inputs.unit_value("0306", "IND")                           -> export unit value, US$ per tonne, from Comtrade
    inputs.find("rubber")                                      -> matching series names (case-insensitive)
    inputs.meta("Rubber, RSS3", "WLD")                         -> (unit, source)

Assumption A-EC3: the engine core is annual; monthly source series are stored as annual means.
"""
from __future__ import annotations

from functools import lru_cache

import pandas as pd

from ..paths import PROCESSED

DIGEST = PROCESSED / "econ_inputs.csv"
GROUPS = ("world_prices", "india_macro", "frontier", "kerala", "migration", "energy_tourism", "labour", "trade",
          "srilanka")


@lru_cache(maxsize=1)
def load() -> pd.DataFrame:
    if not DIGEST.exists():
        raise FileNotFoundError(f"{DIGEST} missing; run sim/data/build_econ_inputs.py (or git checkout it)")
    return pd.read_csv(DIGEST, dtype={"group": "string", "series": "string", "region": "string", "unit": "string",
                                      "source": "string"})


def _sel(name: str, region: str | None, group: str | None) -> pd.DataFrame:
    d = load()
    d = d[d.series == name]
    if region is not None:
        d = d[d.region == region]
    if group is not None:
        d = d[d.group == group]
    if d.empty:
        raise KeyError(f"no digest rows for series={name!r} region={region!r} group={group!r}")
    return d


def series(name: str, region: str | None = None, group: str | None = None) -> pd.Series:
    """Values indexed by year (or (year, month) when the rows carry a month). Raises KeyError if absent or ambiguous."""
    d = _sel(name, region, group)
    key = ["year", "month"] if d.month.notna().any() else ["year"]
    if d.duplicated(key + ["region"]).any():
        raise KeyError(f"{name!r} is ambiguous (several regions or groups); pass region/group")
    s = d.set_index(key if len(key) > 1 else "year").value.sort_index()
    s.name = name
    return s


def meta(name: str, region: str | None = None) -> tuple[str, str]:
    d = _sel(name, region, None)
    return str(d.unit.iloc[0]), str(d.source.iloc[0])


def find(text: str, group: str | None = None) -> list[str]:
    d = load()
    if group:
        d = d[d.group == group]
    return sorted(d.series[d.series.str.contains(text, case=False, regex=False)].unique())


def unit_value(code: str, region: str = "IND") -> pd.Series:
    """Export unit value in US$ per tonne for an HS heading: Comtrade value / net weight (kg) x 1000."""
    v, w = series(f"H0:{code}", region), series(f"H0:{code}:netwgt_kg", region)
    return (v / w * 1000).dropna()


def regions(name: str) -> list[str]:
    return sorted(load().region[load().series == name].dropna().unique())
