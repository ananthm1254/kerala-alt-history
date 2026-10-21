"""Economic engine input digest (packet E0-2): the only data file the engine reads.

    .venv/Scripts/python.exe -I sim/data/build_econ_inputs.py

Reads the big processed CSVs in ``processed/econ/`` (gitignored) and the hand-entered ``manual/econ_kerala_*.csv`` and
writes ``processed/econ_inputs.csv`` (< 2 MB, committed with ``git add -f``). Columns:
group, series, region, year, month, value, unit, source.  Every row keeps its unit and source.

E1 NEEDS (the explicit series list; one entry per group, filters are in the loaders below):
  world_prices   world prices of the 8 export commodities and the oil price: Pink Sheet (coconut oil, rubber RSS3, tea,
                 shrimp, fish meal, crude oil, rival oils, coffee), Energy Institute oil 1861-, FAOSTAT India producer
                 prices (pepper, cashew, coconuts, rubber, tea, rice, cassava), UN Comtrade India/Sri Lanka export
                 value and net weight for the commodity headings (unit values for pepper, cashew, copra, coir, fish)
  india_macro    India GDP and sector value added (MoSPI), wholesale prices (RBI, 1914- spliced by hand file), consumer
                 prices (IMF, MoSPI Kerala/India), INR/USD (RBI, IMF, WDI), WDI macro for India, Sri Lanka, Gulf, Malaysia
  frontier       PWT 10.01 TFP (ctfp, rtfpna), human capital, labour share, capital, GDP for the frontier and India
  kerala         state income 1950-97 and GSVA, district GDVA 2022-23, DES 1989 benchmarks
  migration      Kerala Migration Survey, UN DESA migrant stock (origin India), WDI remittances
  energy_tourism KSEB power system, Kerala tourist visits
  labour         ILOSTAT unemployment and employment by sector (India, Sri Lanka, Gulf), PLFS Kerala/India, WDI shares
  trade          IMF direction of trade for India and Sri Lanka
  srilanka       CBSL export, import and remittance tables
Known gaps (not fetched, listed in econ/STATUS.md): RBI bank rate series 1950- (HBIE table 40 not extracted; WDI lending
rate stands in from 1960); world prices before 1960 except oil; Kerala quarterly series; coir and copra world prices.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
P = HERE / "processed" / "econ"
M = HERE / "manual"
OUT = HERE / "processed" / "econ_inputs.csv"
COLS = ["group", "series", "region", "year", "month", "value", "unit", "source"]
GULF = ["SAU", "ARE", "KWT", "OMN", "QAT", "BHR"]
MACRO_REG = ["IND", "LKA", "MYS"] + GULF


WDI_KEEP = ["NY.GDP.MKTP.KD", "NY.GDP.MKTP.CD", "NY.GDP.PCAP.KD", "NY.GDP.DEFL.ZS", "FP.CPI.TOTL", "FP.CPI.TOTL.ZG",
            "PA.NUS.FCRF", "FR.INR.LEND", "BX.TRF.PWKR.CD.DT", "BM.TRF.PWKR.CD.DT", "SP.POP.TOTL", "NE.EXP.GNFS.ZS",
            "NE.IMP.GNFS.ZS", "NE.GDI.TOTL.ZS", "TX.VAL.MRCH.CD.WT", "TM.VAL.MRCH.CD.WT", "SL.UEM.TOTL.ZS",
            "NV.AGR.TOTL.ZS", "NV.IND.TOTL.ZS", "NV.SRV.TOTL.ZS", "EG.USE.ELEC.KH.PC", "ST.INT.ARVL", "ST.INT.RCPT.CD",
            "SM.POP.TOTL"]
FRONTIER = ["USA", "GBR", "JPN", "KOR", "SGP", "MYS", "IND", "LKA", "THA"]
WDI_GULF = ["NY.GDP.MKTP.CD", "SM.POP.TOTL"]


def rd(name: str) -> pd.DataFrame:
    return pd.read_csv(P / name, low_memory=False)


def annual(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly rows -> annual mean (the engine's core is annual; A-EC3). Rows without a month pass through."""
    m = df[df.month.notna()]
    if m.empty:
        return df
    keys = [c for c in ("series", "region", "year", "unit", "source") if c in df]
    a = m.groupby(keys, dropna=False, as_index=False).agg(value=("value", "mean"), n=("value", "size"))
    a = a[a.n >= 6].drop(columns="n")
    a["unit"] = a["unit"].astype(str) + " (annual mean of monthly)"
    return pd.concat([df[df.month.isna()].drop(columns="month"), a], ignore_index=True)


def out(df: pd.DataFrame, group: str, **over) -> pd.DataFrame:
    df = df.copy()
    for k, v in over.items():
        df[k] = v
    df["group"] = group
    for c in COLS:
        if c not in df:
            df[c] = pd.NA
    return df[COLS]


def world_prices() -> list:
    pk = rd("pinksheet_annual.csv")
    keep = ["Crude oil, average", "Crude oil, Brent", "Crude oil, Dubai", "Coconut oil", "Palm oil",
            "Rubber, RSS3", "Tea, avg 3 auctions", "Tea, Colombo", "Tea, Kolkata", "Coffee, Arabica",
            "Shrimps, Mexican", "Fish meal", "Rice, Thai 5%", "MUV Index (real 2010$)"]
    pk = pk[pk.series.isin(keep)]
    ei = rd("energy_institute.csv")
    ei = ei[ei.series.isin(["crude_oil_price_money_of_day", "crude_oil_price_2025usd", "spot_crude_Dubai"])
            & (ei.region == "WLD")]
    fp = rd("faostat_prices.csv")
    fp = fp[fp.region.isin(["IND", "LKA"]) & fp.series.str.contains("Pepper|Cashew|Coconuts|rubber|Tea|Rice|Cassava|Areca|Nutmeg")]
    ct = rd("comtrade_exports.csv")
    ct = ct[ct.region.isin(["IND", "LKA"]) & ct.series.str.startswith("H0:") &
            ct.series.str.split(":").str[1].isin(["0302", "0303", "0306", "0307", "0801", "0802", "0902", "4001", "1513",
                                                  "0904", "0908", "5305", "1203", "0901", "2709"])]
    return [out(d, "world_prices") for d in (pk, ei, fp, ct)]


def india_macro() -> list:
    na = rd("mospi_nas.csv")
    na = na[na.series.str.match(r"^(Gross Domestic Product|Gross Value Added(:[^:]+)?$|Gross Fixed Capital Formation$|"
                                r"Gross Saving$|Export of Goods and Services$|Import of Goods and Services$|"
                                r"Private Final Consumption Expenditure$|Government Final Consumption Expenditure$)")]
    na = na[((na.series_vintage == "Current") & (na.base_year == "2022-23")) |
            ((na.series == "Gross Domestic Product") & (na.price == "constant") & (na.base_year == "2011-12"))]
    na = na.assign(series="nas:" + na.series + "|" + na.price + "|" + na.base_year.astype(str) + "|" + na.series_vintage)
    na = na[["series", "region", "year", "value", "unit", "source"]]
    h26, h10 = rd("rbi_hbie.csv"), rd("rbi_hbie_2010ed.csv")
    wpi = pd.concat([h26[h26.series == "HBIE2026:T033"], h10[h10.series == "HBIE2010:T039"]])
    wpi = wpi.assign(series="wpi_annual:" + wpi.item.fillna("-") + "|" + wpi.base.fillna("-"), region="IND")
    fx = pd.concat([h26[h26.series == "HBIE2026:T132"], h10[h10.series == "HBIE2010:T146"]])
    fx = fx[fx.item.isin(["US Dollar", "Pound Sterling"])]
    fx = fx.assign(series="inr_per:" + fx.item, region="IND")
    cpi = rd("imf_cpi.csv")
    cpi = annual(cpi[cpi.region.isin(["IND", "LKA"]) & (cpi.series == "cpi_IX")])
    er = rd("imf_er.csv")
    er = annual(er[er.region.isin(["IND", "LKA"]) & (er.series == "exchange_rate_XDC_USD_PA_RT")])
    kc = rd("mospi_cpi.csv")
    kc = kc[(kc.sector == "Combined") & kc.series.str.contains("Overall|General")]
    kc = annual(kc.assign(series="mospi_" + kc.series, region=kc.region.str.upper().str.replace("ALL INDIA", "IND")))
    wdi = rd("wdi.csv")
    wdi = wdi[wdi.region.isin(MACRO_REG) & wdi.series.isin(WDI_KEEP)]
    wdi = wdi[wdi.region.isin(["IND", "LKA"]) | wdi.series.isin(WDI_GULF)]
    man = []
    w = pd.read_csv(M / "india_wpi_1914_1947.csv").rename(columns={"wpi_1914": "value"})
    man.append(w.assign(series="wpi_1914_base", region="IND", unit="index 1914=100",
                        source=w.source + " [quality " + w.quality + "]"))
    e = pd.read_csv(M / "india_wpi_ea1939_1947_1948.csv")
    e = e.assign(series="wpi_ea1939", region="IND", unit="index (Economic Adviser, Aug 1939=100)",
                 year=e.period.str[:4].astype(int), month=e.period.str[5:7].astype(int),
                 source=e.source + " [quality " + e.quality + "]").rename(columns={"wpi_ea1939": "value"})
    man.append(e)
    n = pd.read_csv(M / "india_national_income_1948_49.csv")
    man.append(n.assign(series="ni_per_head_1948_49", region="IND", year=1948, unit="Rs per head",
                        source=n.source).rename(columns={"ni_per_head_rs": "value"}))
    x = pd.read_csv(M / "india_export_prices_1927_1939.csv")
    for c in ("export_1914", "import_1914"):
        man.append(x.assign(series=f"india_{c}", region="IND", unit="index 1914=100", value=x[c],
                            source=x.source + " [quality " + x.quality + "]"))
    return [out(d, "india_macro") for d in (na, wpi, fx, cpi, er, kc, wdi, *man)]


def frontier() -> list:
    pw = rd("pwt.csv")
    a = pw[pw.series.isin(["ctfp", "rtfpna", "hc", "labsh"]) & pw.region.isin(FRONTIER)]
    b = pw[pw.series.isin(["rgdpna", "rnna", "pop", "emp", "xr", "csh_x"])
           & pw.region.isin(["IND", "LKA", "USA"])]
    return [out(d, "frontier") for d in (a, b)]


def kerala() -> list:
    f = {"kerala": ["econ_kerala_state_income_1950_1997", "econ_kerala_gsva_er2023", "econ_kerala_district_gdva_2022_23",
                    "econ_kerala_benchmarks_des1989"],
         "migration": ["econ_kerala_migration_survey"], "energy_tourism": ["econ_kerala_power_kseb", "econ_kerala_tourism"]}
    res = []
    for g, names in f.items():
        for n in names:
            d = pd.read_csv(M / f"{n}.csv")
            res.append(out(d, g))
    um = rd("undesa_migrant_stock.csv")
    um = um[um.origin == "IND"]
    um = um.assign(series=um.series + "_from_IND")
    res.append(out(um, "migration"))
    return res


def labour() -> list:
    il = rd("ilostat.csv")
    il = il[il.region.isin(["IND", "LKA"]) | il.series.str.contains("AGGREGATE|SECTOR|UNE|EAP")]
    il = il[~il.region.isin(["MUS", "SGP"])]
    il = il[~il.series.str.contains("ISIC4_[A-Z]|ECO_AGGREGATE_(?!TOTAL)|ECO_SECTOR_NAG")]
    pl = rd("mospi_plfs.csv")
    pl = pl[(pl.gender == "person") & (pl.sector == "rural + urban") & (pl.year_type == "Calendar Year") &
            pl.age_group.isin(["15 years and above", "All ages"])]
    pl = pl.assign(series="plfs:" + pl.series.str.split(" ").str[0] + "|" + pl.age_group.fillna("-") + "|" +
                   pl.weekly_status.fillna("-") + "|" + pl.breakdown.fillna("-").str.slice(0, 60))
    pl = pl.assign(region=pl.region.str.upper().str.replace("ALL INDIA", "IND"))
    return [out(il, "labour"), out(pl[["series", "region", "year", "value", "unit", "source"]], "labour")]


def trade_srilanka() -> list:
    dots = rd("imf_dots.csv")
    top = dots[dots.year >= 1990].groupby("series").value.sum().nlargest(16).index   # 12 partners each way
    dots = dots[dots.series.isin(top) | dots.series.str.contains("_to_(?:WLD|W00|GBR|USA)|_from_(?:WLD|W00)")]
    cbsl = rd("cbsl.csv")
    cbsl = cbsl[~cbsl.series.str.contains("Industrial exports >|Agricultural exports > (?:Minor|Other|Vegetables|Unmanu)")]
    return [out(dots, "trade"), out(cbsl, "srilanka")]


def build() -> pd.DataFrame:
    parts = world_prices() + india_macro() + frontier() + kerala() + labour() + trade_srilanka()
    df = pd.concat(parts, ignore_index=True)
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    df["month"] = pd.to_numeric(df["month"], errors="coerce").astype("Int64")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["series", "value", "year"])
    bad = df[df.unit.isna() | df.source.isna()]
    if len(bad):   # every row must keep unit and source
        df.loc[bad.index, "unit"] = df.loc[bad.index, "unit"].fillna("unspecified")
        df.loc[bad.index, "source"] = df.loc[bad.index, "source"].fillna("see series group")
    df["source"] = df["source"].astype(str).str.slice(0, 100)
    df["value"] = df["value"].map(lambda v: float(f"{v:.7g}"))
    return df.drop_duplicates(subset=["group", "series", "region", "year", "month", "value"]).reset_index(drop=True)


def main() -> None:
    df = build()
    df.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    mb = OUT.stat().st_size / 1e6
    print(f"{OUT.name}: {len(df)} rows, {df.series.nunique()} series, {mb:.2f} MB")
    print(df.groupby("group").agg(rows=("value", "size"), series=("series", "nunique")).to_string())
    assert mb < 2.0, "digest must stay under 2 MB"


if __name__ == "__main__":
    main()
