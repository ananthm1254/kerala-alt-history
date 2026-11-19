"""The K2 kit (sim/design/D35-migration.md section 3.2, A-K2-*): pure functions for the stock of Kerala nationals abroad, used by the `abroad`
engine and by the standalone backtest (tools/k2_gulf_backtest.py). Stocks in persons; flows a year (the engine spreads them over months).

Gulf demand (A-K2-3, A-K2-4): the six GCC states' employment (PWT `emp`, data/world/country_year.csv, 1970-2019; before 1970 scaled back by
their population, WDI SP.POP.TOTL; after the last year at the last five years' growth) x a foreign share = foreign jobs F. Openings a year =
the growth of F + F / the foreign workers' stay (replacement). Kerala's share of the openings = k0 x access x air x (1 + network x Kerala's
stock / F). Returns = stock / Kerala's stay, plus forced returns (params/abroad_shocks.yaml). Deaths abroad at a flat rate."""
from __future__ import annotations

import csv
import functools

from ... import paths

GCC = ("SAU", "ARE", "KWT", "OMN", "QAT", "BHR")


@functools.lru_cache(maxsize=None)
def gcc_series() -> tuple[dict, dict]:
    """({year: GCC employment, persons}, {year: GCC population}) from data/world/country_year.csv."""
    emp: dict[int, dict] = {}
    pop: dict[int, dict] = {}
    with open(paths.WORLD_DATA / "world" / "country_year.csv", encoding="utf-8") as f:   # outside the tree (paths.WORLD_DATA), as fate.py
        for r in csv.DictReader(f):
            if r["country"] in GCC and r["series"] in ("emp", "SP.POP.TOTL") and r["value"]:
                (emp if r["series"] == "emp" else pop).setdefault(int(r["year"]), {})[r["country"]] = float(r["value"])
    e = {y: sum(v.values()) * 1e6 for y, v in emp.items() if len(v) == len(GCC)}
    p = {y: sum(v.values()) for y, v in pop.items() if len(v) == len(GCC)}
    return e, p


def gcc_employment(year: int) -> float:
    e, p = gcc_series()
    y0, y1 = min(e), max(e)
    if year < y0:
        yp = max(min(p), year)
        return e[y0] * p[yp] / p[y0]
    if year > y1:
        g = (e[y1] / e[y1 - 5]) ** 0.2
        return e[y1] * g ** (year - y1)
    return e[year]


def gulf_openings(year: int, foreign_share: float, foreign_stay: float) -> tuple[float, float]:
    """(foreign jobs F in `year`, openings in `year`)."""
    f1 = foreign_share * gcc_employment(year)
    f0 = foreign_share * gcc_employment(year - 1)
    return f1, max(0.0, f1 - f0) + f0 / foreign_stay


def gulf_year(stock: float, year: int, g: dict, access: float = 1.0, air: float = 1.0, forced: float = 0.0) -> dict:
    """One year of the Kerala stock in the Gulf. g: the `gulf` block of params/abroad.yaml."""
    F, opn = gulf_openings(year, float(g["foreign_share"]), float(g["foreign_stay_years"]))
    k = float(g["k0"]) * access * air * (1.0 + float(g["network"]) * stock / max(F, 1.0))
    dep = k * opn
    ret = stock / float(g["stay_years"])
    die = stock * float(g["death_rate"])
    forced = min(float(forced), max(0.0, stock + dep - ret - die))
    new = max(0.0, stock + dep - ret - die - forced)
    return {"stock": new, "departures": dep, "returns": ret + forced, "forced": forced, "deaths": die, "share": k, "foreign_jobs": F}


def old_year(stock: float, inflow_share: float, return_rate: float, access: float) -> dict:
    """A-K2-2: an old destination (Ceylon, Malaya-Singapore, Burma): returns at `return_rate`, replacement inflow x access."""
    ret = stock * return_rate
    dep = ret * inflow_share * access
    return {"stock": stock + dep - ret, "departures": dep, "returns": ret}


def const_year(stock: float, inflow: float, access: float, return_rate: float) -> dict:
    """A-K2-5: India, UK, North America, other: a constant inflow x access, returns at a rate."""
    dep = inflow * access
    ret = stock * return_rate
    return {"stock": stock + dep - ret, "departures": dep, "returns": ret}
