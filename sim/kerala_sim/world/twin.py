"""D17 W1: the reader for the twin tables built by sim/data/build_twin_year.py (A-WD13).

The twin is the Kingdom's territory in the real world: Kerala state, Kanniyakumari, Shenkottai taluk, Dakshina Kannada, Udupi and Lakshadweep.
`Twin.month_view(year, month)` gives the twin's value of each quantity the Kerala engines publish, in the engines' units (Rs lakh a month,
persons), with the grade of the figure and the rule that made it. A fiscal-year figure (April to March) stands for its twelve months, each a
twelfth of the year (A-WD-S1, A-WD-S2); January to March belong to the fiscal year that began the April before.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

from .. import paths

TWIN_DIR = paths.PROCESSED / "twin"
EXPORT_GOODS = ("tea", "coffee", "fish")          # the goods with a twin export series (rule A-WD-X1); the rest are named gaps
CR_TO_LAKH = 100.0


@lru_cache(maxsize=2)
def _load(folder: str) -> tuple:
    d = Path(folder)
    year = pd.read_csv(d / "twin_year.csv", keep_default_na=False)
    terr = pd.read_csv(d / "twin_territory_year.csv", keep_default_na=False)
    pers = pd.read_csv(d / "twin_persons.csv", keep_default_na=False, dtype=str)
    yi = {(r.series, r.area, int(r.year)): (float(r.value), r.grade, r.rule) for r in year.itertuples(index=False)}
    ti = {(r.metric, int(r.year)): (float(r.value), r.grade, r.rule, r.basis) for r in terr.itertuples(index=False)}
    return yi, ti, pers.to_dict("records")


class Twin:
    def __init__(self, folder: Path | str | None = None) -> None:
        self.folder = str(folder or TWIN_DIR)
        self.year_idx, self.terr_idx, self.persons = _load(self.folder)

    def value(self, series: str, area: str, year: int):
        """(value, grade, rule) or None."""
        return self.year_idx.get((series, area, int(year)))

    def territory(self, metric: str, year: int):
        t = self.terr_idx.get((metric, int(year)))
        return None if t is None else t[:3]

    @staticmethod
    def fiscal_year(year: int, month: int) -> int:
        return year if month >= 4 else year - 1

    def persons_in_office(self, year: int, month: int) -> list[dict]:
        """Twin persons born in the territory (or at Udupi) whose term covers the month (last day); rows with no dates are not listed."""
        key = f"{year:04d}-{month:02d}-28"
        out = []
        for p in self.persons:
            if p.get("territory") not in ("yes", "udupi"):
                continue
            a, b = p.get("from", ""), p.get("to", "")
            if len(a) >= 7 and a[:10] <= key and (len(b) < 7 or b[:7] >= key[:7] or b == ""):
                out.append({"name": p["name"], "office": p["office"], "body": p["body"], "territory": p["territory"]})
        return out

    def deflator(self, fy: int) -> float:
        """India's GDP deflator (current over constant price GDP at market prices) divided by its 1956 value."""
        def r(y):
            c, k = self.value("gdp_mp_cur", "IN", y), self.value("gdp_mp_const", "IN", y)
            return c[0] / k[0]
        return r(fy) / r(1956)

    def month_view(self, year: int, month: int) -> dict:
        """{quantity: value} in sim units, {'grades': {quantity: (grade, rule)}}; a quantity the twin has no figure for is left out."""
        fy = self.fiscal_year(year, month)
        v: dict = {}
        g: dict = {}

        def put(name, tv, scale=1.0):
            if tv is not None:
                v[name] = tv[0] * scale
                g[name] = (tv[1], tv[2])

        put("population", self.territory("population", year))
        put("gsdp_lakh", self.territory("gsdp_cur_cr", fy), CR_TO_LAKH / 12.0)
        put("remittances_lakh", self.territory("remittances_cr", fy), CR_TO_LAKH / 12.0)
        put("emigrants_stock", self.territory("emigrants_stock", year))
        ex = {}
        for good in EXPORT_GOODS:
            tv = self.value(f"export_value_lakh_{good}", "KL", fy)
            if tv is not None:
                ex[good] = tv[0] / 12.0
                g[f"exports_lakh.{good}"] = (tv[1], tv[2])
        if ex:
            v["exports_lakh"] = ex
        v["deflator_1956"] = self.deflator(fy)       # India's GDP deflator, 1956 = 1 (A-WD-U2): the twin's rupees are nominal, the sim's may be at 1956 prices
        v["grades"] = g
        return v


# ------------------------------------------------------------------ D18 part A: India without Kerala (accounting, shadow; nothing reads it yet)
@lru_cache(maxsize=1)
def _india_rest() -> pd.DataFrame:
    return pd.read_csv(TWIN_DIR / "india_rest_year.csv")


def india_rest(series: str, year: int) -> dict | None:
    """India's record, the twin and the rest (India - twin) for one series and year, with unit, grade, rules and
    scope (sim/data/build_india_rest.py; A-IR-1 to A-IR-4), or None."""
    d = _india_rest()
    r = d[(d.series == series) & (d.year == int(year))]
    return None if r.empty else r.iloc[0].to_dict()
