"""D17 W3: the 1956 base matrix of world trade, with India split into the twin (Kerala's territory) and the rest of India.

Reads the world record (`worldrecord.trade`, `worldrecord.series`) and the twin tables. `trade_year` is in British pounds to 2014 and US dollars after, so every
value is converted to US dollars first (A-WD-T0). Income of a country (its sales) is its 1960 GDP in current US dollars (World Bank) carried back to the year by the
real growth of PWT's `rgdpna`; where that is missing, imports over 0.15 (A-WD-T2, estimate). Domestic sales are income less exports, floored at 10% of income.
The rules for the split of India are in tradepartners.split_country and sim/ENGINES.md (A-WD-T3..T5).
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from .. import worldrecord as WR
from .tradepartners import Base, GBP_USD_1949_67, check_split, split_country
from .twin import Twin

IMPORT_TO_INCOME = 0.15          # A-WD-T2: income = imports / 0.15 where no GDP is on record (a median-like ratio; estimate)
DOMESTIC_FLOOR = 0.10            # domestic sales are at least this share of income (entrepots re-export more than they produce)
ALIAS = {"WDEU": "DEU"}          # TRADHIST codes with another code in country_year (West Germany)


@lru_cache(maxsize=8)
def usd_per_gbp(year: int) -> float:
    try:
        s = WR.series("GBR", "exchange_rate_XDC_USD_PA_RT")
        if year in s.index and float(s[year]) > 0:
            return 1.0 / float(s[year])
    except Exception:
        pass
    return GBP_USD_1949_67


def to_usd(t: pd.DataFrame, year: int) -> pd.DataFrame:
    t = t.copy()
    f = np.where(t["unit"].str.contains("GBP"), usd_per_gbp(year), 1.0)
    t["usd"] = t["value"].astype(float) * f
    return t


@lru_cache(maxsize=2)
def _gdp(year: int) -> dict:
    """Income by country code in current US$: 1960 GDP carried to `year` by PWT real growth (no inflation between: weak, A-WD-T2)."""
    cy = WR.table("country_year")
    g60 = cy[(cy.series == "NY.GDP.MKTP.CD") & (cy.year == 1960)].set_index("country").value
    r = cy[cy.series == "rgdpna"].pivot_table(index="country", columns="year", values="value")
    out = {}
    for c, v in g60.items():
        if c in r.index and year in r.columns and 1960 in r.columns and r.loc[c, 1960] > 0 and not np.isnan(r.loc[c, year]):
            out[c] = float(v) * float(r.loc[c, year] / r.loc[c, 1960])
    return out


def base_matrix(year: int = 1956) -> Base:
    t = to_usd(WR.trade(year), year)
    t = t[(t.exporter != t.importer) & (t.usd > 0)]
    t = t.assign(exporter=t.exporter.replace(ALIAS), importer=t.importer.replace(ALIAS))
    names = sorted(set(t.exporter) | set(t.importer))
    ix = {n: i for i, n in enumerate(names)}
    n = len(names)
    X = np.zeros((n, n))
    for r in t.itertuples():
        X[ix[r.exporter], ix[r.importer]] += r.usd
    exp, imp = X.sum(axis=1), X.sum(axis=0)
    gdp = _gdp(year)
    Y0 = np.array([gdp.get(c, imp[ix[c]] / IMPORT_TO_INCOME) for c in names])
    n_est = sum(1 for c in names if c not in gdp)
    dom = np.maximum(Y0 - exp, DOMESTIC_FLOOR * np.maximum(Y0, exp))
    n_floor = int((Y0 - exp < DOMESTIC_FLOOR * np.maximum(Y0, exp)).sum())
    X[np.arange(n), np.arange(n)] = dom
    return Base(names, X, {"year": year, "countries": n, "income_estimated_from_imports": n_est, "domestic_floored": n_floor,
                           "usd_per_gbp": usd_per_gbp(year), "world_exports_usd": float(exp.sum())})


def kerala_inputs(base: Base, year: int = 1956, tw: Twin | None = None) -> dict:
    """The twin's numbers for the split (rules A-WD-T3..T5): income share, export share, import share, interstate sales, deficit ratio."""
    tw = tw or Twin()
    rs_per_usd = float(WR.series("IND", "exchange_rate_XDC_USD_PA_RT")[year]) if year in WR.series("IND", "exchange_rate_XDC_USD_PA_RT").index else 4.76
    y_share = tw.value("share_india_gdp_pct", "KL", year)[0] / 100.0
    # Kerala's foreign exports in 1955 (grade A, Rs lakh, summed over the goods) over India's exports of the year (record, in rupees)
    d = pd.read_csv(tw.folder + "/twin_year.csv", keep_default_na=False)
    kl = d[(d.area == "KL") & d.series.str.endswith("_kl_export_foreign_value_rslakh") & (d.year.astype(int) == 1955)]
    kl_rs_cr = float(kl.value.astype(float).sum()) / 100.0
    k = base.names.index("IND")
    india_exports_rs_cr = float(base.X[k].sum() - base.X[k, k]) * rs_per_usd / 1e7
    exp_share = min(1.0, kl_rs_cr / india_exports_rs_cr)
    inter = tw.value("kl_rest_of_india_exports_all_routes_est_rscr", "KL", 1955)[0] * 1e7 / rs_per_usd
    return {"y_share": y_share, "export_share": exp_share, "import_share": y_share, "interstate_ab": inter,
            "deficit_ratio": float(base.D[k] / base.Y[k]), "kl_foreign_exports_rs_crore": kl_rs_cr, "india_exports_rs_crore": india_exports_rs_cr,
            "rs_per_usd": rs_per_usd, "goods_series": int(len(kl))}


def split_base(year: int = 1956, import_intensity: float = 1.0):
    b = base_matrix(year)
    inp = kerala_inputs(b, year)
    s = split_country(b, "IND", ("KL", "INrest"), inp["y_share"], inp["export_share"], min(1.0, inp["import_share"] * import_intensity), inp["interstate_ab"], inp["deficit_ratio"])
    return b, s, inp, check_split(b, s, "IND", ("KL", "INrest"))
