"""World prices per good for the production layer (A-PD-37), real mode.

The World Bank Pink Sheet series in data/manual/world_prices_1948_1960.csv and world_prices_1960_1980.csv (US dollars)
are averaged by year, turned into rupees at India's official rate (WDI PA.NUS.FCRF) and indexed to the base year.
A good with a series gets consumer prices x (its price relative to consumer prices) ** passthrough: Indian export duties,
export quotas and import controls kept domestic prices from following world prices one for one (passthrough 0.5, C).
A good linked to another (copra, nuts and oilcake to coconut oil; tea leaf to made tea) takes that good's relative
price past its own data. Every other tradable keeps the consumer price index (A-PD-27). Outside a series' years the good's price moves with consumer prices from its last (or first) year, so
the relative price is held, not extrapolated. Years with no observation inside a series are interpolated.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..econ import inputs
from ..paths import MANUAL

# rice_export is left out: India controlled the rice trade (procurement, zonal bans, imports on government account),
# so the world rice price was never Kerala's price (A-PD-37)
SERIES_GOOD = {"rubber_rss1": "rubber_sheet", "tea_auction": "tea_made", "coffee": "coffee", "pepper_black": "pepper",
               "coconut_oil": "coconut_oil", "copra": "copra", "cashew_kernels": "cashew_kernel", "coir_yarn": "coir_yarn"}
# goods whose price follows another good's relative price along the chain (no series of their own past their data)
LINKS = {"copra": "coconut_oil", "coconut": "coconut_oil", "oilcake": "coconut_oil", "tea_leaf": "tea_made"}
MIN_YEARS = 5          # a series with fewer annual points is not used (cashew and coir 1950-55 are too thin)


LB, LONG_TON, SHORT_TON, CWT = 0.45359237, 1016.047, 907.18474, 50.80235      # kg


def gbp_usd(y: int) -> float:
    """Dollars per pound sterling: 4.03 to the devaluation of 18 September 1949, 2.80 to 18 November 1967, then 2.40 (1949 and 1967 blended by days)."""
    if y <= 1948:
        return 4.03
    if y == 1949:
        return (4.03 * 261 + 2.80 * 104) / 365
    if y <= 1966:
        return 2.80
    if y == 1967:
        return (2.80 * 322 + 2.40 * 43) / 365
    return 2.40


def official_rate() -> pd.Series:
    """India's official rupees per dollar by year (WDI PA.NUS.FCRF, from 1960). Before: 3.31 to the devaluation of 18 September 1949
    (1949 blended by days), then 4.76, the same peg as the 1960 value, to June 1966."""
    fx = inputs.series("PA.NUS.FCRF", "IND").copy()
    first = int(fx.index.min())
    for y in range(1948, first):
        fx[y] = 3.31 if y == 1948 else ((3.31 * 261 + 4.76 * 104) / 365 if y == 1949 else float(fx[first]))
    return fx.sort_index()


# unit -> dollars per kg, as a function of the value and year; units in this order are preferred when a year has several.
# Units with no clean conversion (Ceylon and Straits dollars and cents, pesos, baht, candy, maund) are not used.
UNITS = [
    ("USD per kg", lambda v, y: v),
    ("USD per metric ton", lambda v, y: v / 1000.0),
    ("US cents per lb", lambda v, y: v / 100.0 / LB),
    ("USD per lb", lambda v, y: v / LB),
    ("USD per short ton", lambda v, y: v / SHORT_TON),
    ("GBP per long ton", lambda v, y: v * gbp_usd(y) / LONG_TON),
    ("pence per lb", lambda v, y: v / 240.0 * gbp_usd(y) / LB),
    ("Rupees per 112 lb cwt", lambda v, y: v / float(official_rate()[y]) / CWT),
]


def annual_usd() -> pd.DataFrame:
    """Dollars per kg by series and year: each file's monthly or annual points averaged by year and unit, converted to dollars per kg,
    and the most preferred unit taken where a year has several (A-PD-37). A series with fewer than MIN_YEARS years is dropped."""
    d = pd.concat([pd.read_csv(MANUAL / f, dtype={"period": str}) for f in ("world_prices_1948_1960.csv", "world_prices_1960_1980.csv")])
    d["year"] = d.period.str[:4].astype(int)
    d["value"] = pd.to_numeric(d.value, errors="coerce")
    a = d.dropna(subset=["value"]).groupby(["series", "unit", "year"]).value.mean()
    out = {}
    for s in a.index.get_level_values(0).unique():
        col = {}
        for unit, f in reversed(UNITS):                    # the preferred unit is written last, so it wins
            if (s, unit) in a.index.droplevel(2):
                for y, v in a.loc[(s, unit)].items():
                    col[int(y)] = f(float(v), int(y))
        if len(col) >= MIN_YEARS:
            out[s] = pd.Series(col).sort_index()
    return pd.DataFrame(out)


# worldmarkets.year goods (D17 W2) -> prod goods: Kerala's own weight on the world price in the alternate history (A-PD-41)
WM_GOOD = {"pepper": "pepper", "cashew": "cashew_kernel", "coir": "coir_yarn", "tea": "tea_made", "copra": "copra", "cardamom": "cardamom"}


class Border:
    """Border price index by good, one year at a time (A-PD-37 real, A-PD-41 sovereign).

    For a good with a series: index = p_level x rel ** passthrough, where rel is the good's rupee world price relative to consumer prices,
    1 at the base year. The rupee price is the dollar price x India's official rate x the RBK peg (sovereign; the Kerala rupee is pegged to
    the Indian rupee, A-RB-2) x (1 + Kerala's own world price delta from worldmarkets, sovereign). Outside a series' years the relative
    price is held at its last (or first) year. Linked goods take their source's relative price past their own data."""

    def __init__(self, cat, base_year: int, passthrough: float = 0.5):
        self.cat, self.base_year, self.pt = cat, int(base_year), float(passthrough)
        usd = annual_usd()
        fx = official_rate()
        self.rs = {}
        for s, g in SERIES_GOOD.items():
            if s not in usd.columns or g not in cat.goods:
                continue
            v = usd[s].dropna()
            rs = pd.Series({y: v[y] * float(fx[y]) for y in v.index if y in fx.index}).sort_index()
            if len(rs) == 0 or self.base_year not in range(int(rs.index.min()), int(rs.index.max()) + 1):
                continue
            self.rs[g] = rs.reindex(range(int(rs.index.min()), int(rs.index.max()) + 1)).interpolate()

    def index(self, year: int, hist: dict, delta: dict | None = None) -> np.ndarray:
        """(G,) index for `year`. `hist` = {year: (cpi, peg)} for every year from the base to `year`; `delta` = {prod good: fraction}."""
        b, y = self.base_year, int(year)
        cpi_b, peg_b = hist[b]
        lvl = float(hist[y][0]) / float(cpi_b)
        out = np.full(self.cat.G, lvl)
        rels, hi_of = {}, {}
        for g, rs in self.rs.items():
            lo, hi = int(rs.index.min()), int(rs.index.max())
            hi_of[g] = hi
            yy = min(max(y, lo), hi)
            cpi_y, peg_y = hist.get(yy, hist[y])
            rel = (float(rs[yy]) * float(peg_y)) / (float(rs[b]) * float(peg_b)) / (float(cpi_y) / float(cpi_b))
            rel *= 1.0 + float((delta or {}).get(g, 0.0))
            r = rel ** self.pt
            out[self.cat.gi(g)] = lvl * r
            rels[g] = r
        for g, src in LINKS.items():
            if src in rels and g in self.cat.goods and y > hi_of.get(g, -1):
                out[self.cat.gi(g)] = lvl * rels[src]
        return out


def border_index(cat, base_year: int, years: range, cpi: pd.Series, passthrough: float = 0.5) -> dict:
    """{year: (G,) border price index, 1 at base_year}, real mode (peg 1, no delta). `cpi` is indexed by year (any base)."""
    bd = Border(cat, base_year, passthrough)
    hist = {int(y): (float(cpi[y]), 1.0) for y in cpi.index}
    return {y: bd.index(y, hist) for y in years}
