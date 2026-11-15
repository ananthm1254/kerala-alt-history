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


def annual_usd() -> pd.DataFrame:
    d = pd.concat([pd.read_csv(MANUAL / f, dtype={"period": str}) for f in ("world_prices_1948_1960.csv", "world_prices_1960_1980.csv")])
    d["year"] = d.period.str[:4].astype(int)
    d["value"] = pd.to_numeric(d.value, errors="coerce")
    t = d.groupby(["series", "year"]).value.mean().unstack(0)
    return t[[c for c in t.columns if t[c].notna().sum() >= MIN_YEARS]]


def border_index(cat, base_year: int, years: range, cpi: pd.Series, passthrough: float = 0.5) -> dict:
    """{year: (G,) border price index, 1 at base_year}: world price in rupees where a series exists, else consumer prices.
    `cpi` is indexed by year (any base)."""
    usd = annual_usd()
    fx = inputs.series("PA.NUS.FCRF", "IND")
    c = cpi / cpi[base_year]
    out = {y: np.full(cat.G, float(c[y])) for y in years}
    rels, hi_of = {}, {}
    for s, g in SERIES_GOOD.items():
        if s not in usd.columns or g not in cat.goods:
            continue
        v = usd[s].dropna()
        rs = pd.Series({y: v[y] * float(fx[y]) for y in v.index if y in fx.index}).sort_index()
        if base_year not in range(int(rs.index.min()), int(rs.index.max()) + 1):
            continue
        rs = rs.reindex(range(int(rs.index.min()), int(rs.index.max()) + 1)).interpolate()
        rel = rs / c.reindex(rs.index)                       # price relative to consumer prices
        rel = rel / rel[base_year]
        lo, hi = int(rel.index.min()), int(rel.index.max())
        hi_of[g] = hi
        j = cat.gi(g)
        for y in years:
            out[y][j] = float(c[y]) * float(rel[min(max(y, lo), hi)]) ** passthrough
        rels[g] = {y: out[y][j] / float(c[y]) for y in years}
    for g, src in LINKS.items():                           # a linked good takes its source's relative price where it has none
        if src in rels and g in cat.goods:
            j = cat.gi(g)
            have = rels.get(g)
            for y in years:
                if have is None or y > hi_of.get(g, -1):
                    out[y][j] = float(c[y]) * rels[src][y]
    return out
