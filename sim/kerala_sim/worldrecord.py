"""Read-only reader of the world record (D17 section 4.1, phase W0).

The tables are built by ``sim/data/build_world_*.py`` into ``sim/data/world/``: ``country``, ``country_year``,
``price_month``, ``trade_year``, ``people_flows``, ``event`` (``votes`` is not built: see ``world/COVERAGE.md``).
Nothing in a run imports this module yet; it changes no number. Each table is read once and cached. A table that is
ignored by git (``country_year``, ``trade_year``) is read from ``paths.WORLD_DATA / 'world'`` (outside OneDrive; the
environment variable KSIM_WORLD_DATA overrides it) and raises ``FileNotFoundError`` until its loader has been run.

Country codes: ``country.csv`` gives each state a unique ``code`` (CEPII ids such as ``DEU.1`` West Germany to 1989 and
``DEU.2`` Germany from 1990) and an ``iso3`` shared by the successive states of one place. ``resolve(iso3, year)`` maps
an iso3 to the code valid that year; every function accepting a ``country`` takes either.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

WORLD_DIR = Path(__file__).resolve().parents[1] / "data" / "world"          # the small tables, in git
BIG_TABLES = ("country_year", "trade_year")                                    # git-ignored; in WORLD_DATA/world (paths.py)
OPEN_END = 9999


@lru_cache(maxsize=None)
def _table(name: str) -> pd.DataFrame:
    from .paths import WORLD_DATA
    p = WORLD_DIR / f"{name}.csv"
    if name in BIG_TABLES or not p.exists():
        q = WORLD_DATA / "world" / f"{name}.csv"
        p = q if q.exists() or name in BIG_TABLES else p
    if not p.exists():
        raise FileNotFoundError(f"{p} is missing; run the loader sim/data/build_world_*.py for this table")
    return pd.read_csv(p, low_memory=False)


@lru_cache(maxsize=None)
def _country() -> pd.DataFrame:
    c = _table("country").copy()
    c["valid_to_n"] = pd.to_numeric(c["valid_to"], errors="coerce").fillna(OPEN_END).astype(int)
    c["valid_from"] = c["valid_from"].astype(int)
    return c


def table(name: str) -> pd.DataFrame:
    """A whole table as read (do not modify it)."""
    return _table(name)


def countries(year: int) -> pd.DataFrame:
    """The country rows valid in ``year`` (valid_from <= year <= valid_to)."""
    c = _country()
    return c[(c.valid_from <= year) & (c.valid_to_n >= year)].drop(columns="valid_to_n").reset_index(drop=True)


def resolve(iso3: str, year: int) -> str | None:
    """The code of the state with this iso3 valid in ``year``. A year before the first state of that iso3 gives its first
    code (the territory's series); a year after the last gives None. A code that is not an iso3 is returned as it is."""
    c = _country()
    g = c[c.iso3 == iso3].sort_values("valid_from")
    if g.empty:
        return iso3 if (c.code == iso3).any() else None
    hit = g[(g.valid_from <= year) & (g.valid_to_n >= year)]
    if len(hit):
        return str(hit.code.iloc[0])
    return str(g.code.iloc[0]) if year < int(g.valid_from.iloc[0]) else None


def _codes(country: str) -> list[str]:
    c = _country()
    if (c.code == country).any():
        return [country]
    return list(c[c.iso3 == country].code)


def series(country: str, name: str, source: str | None = None) -> pd.Series:
    """One country's annual series as a pandas Series indexed by year. ``country`` is a code or an iso3 (all the states
    of that iso3 are joined). With several sources for one series name the first listed is taken, or ``source`` (a
    substring of the source column) picks one."""
    t = _table("country_year")
    d = t[t.country.isin(_codes(country)) & (t.series == name)]
    if source is not None:
        d = d[d.source.str.contains(source, regex=False)]
    if d.empty:
        return pd.Series(dtype=float, name=name)
    first = d.source.iloc[0]
    d = d[d.source == first]
    return d.set_index("year")["value"].astype(float).sort_index().rename(name)


def price(good: str, market: str | None = None) -> pd.DataFrame:
    """Rows of ``price_month`` for a good (and market), sorted by year and month; annual rows have a blank month."""
    t = _table("price_month")
    d = t[t.good == good]
    if market is not None:
        d = d[d.market == market]
    return d.sort_values(["year", "month"]).reset_index(drop=True)


def trade(year: int) -> pd.DataFrame:
    """Bilateral trade of one year: exporter, importer, value (current US$)."""
    t = _table("trade_year")
    return t[t.year == year].reset_index(drop=True)


def flows(year: int) -> pd.DataFrame:
    """Migrant stocks (and flows where present) of one year: origin, destination, kind, value."""
    t = _table("people_flows")
    return t[t.year == year].reset_index(drop=True)


def events(month: str) -> pd.DataFrame:
    """Real events whose date starts with ``month`` (``YYYY-MM``; a ``YYYY`` gives the year)."""
    t = _table("event")
    return t[t.date.str.startswith(month)].reset_index(drop=True)
