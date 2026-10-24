"""Penn World Table 10.01 -> tidy CSV.

    .venv/Scripts/python.exe -I sim/data/build_econ_pwt.py

Input  ``raw/econ/pwt/pwt1001.dta`` (Stata file, DataverseNL doi:10.34894/QT5BCC, datafile 354098,
https://dataverse.nl/api/access/datafile/354098, downloaded 2026-10-21). 183 countries, 1950-2019. Licence CC BY 4.0.
Feenstra, Inklaar and Timmer (2015), "The Next Generation of the Penn World Table", AER 105(10).
Output ``processed/econ/pwt.csv``: series, region, year, value, unit, source for the comparator set and
the variables the engine needs (output, capital, TFP, human capital, labour share, employment, hours, prices).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "pwt" / "pwt1001.dta"
OUT = HERE / "processed" / "econ" / "pwt.csv"

COUNTRIES = ["IND", "LKA", "MUS", "MYS", "SGP", "SAU", "ARE", "KWT", "OMN", "QAT", "BHR", "BGD", "PAK",
             "IDN", "THA", "PHL", "KOR", "CHN", "IRL", "GBR", "USA", "JPN", "TWN", "VNM", "NPL"]
VARS = {
    "rgdpe": "mil. 2017US$ (expenditure-side real GDP at chained PPPs)",
    "rgdpo": "mil. 2017US$ (output-side real GDP at chained PPPs)",
    "rgdpna": "mil. 2017US$ (real GDP at constant 2017 national prices)",
    "pop": "millions", "emp": "millions (persons engaged)", "avh": "hours per worker per year",
    "hc": "index (human capital, years of schooling and returns)",
    "cn": "mil. 2017US$ (capital stock at current PPPs)", "rnna": "mil. 2017US$ (capital stock at constant 2017 national prices)",
    "rkna": "index 2017=1 (capital services, constant national prices)",
    "ctfp": "index USA=1 (TFP level at current PPPs)", "rtfpna": "index 2017=1 (TFP at constant national prices)",
    "labsh": "share (labour income share in GDP)", "delta": "rate (average depreciation of capital stock)",
    "irr": "rate (real internal rate of return)", "xr": "national currency per US$ (exchange rate)",
    "pl_gdpo": "price level of CGDPo (PPP/XR), USA 2017=1", "csh_c": "share of household consumption at current PPPs",
    "csh_i": "share of gross capital formation at current PPPs", "csh_g": "share of government consumption at current PPPs",
    "csh_x": "share of merchandise exports at current PPPs", "csh_m": "share of merchandise imports at current PPPs",
}
SRC = "PWT 10.01"  # doi:10.34894/QT5BCC, accessed 2026-10-21


def main() -> None:
    d = pd.read_stata(RAW)
    d = d[d.countrycode.isin(COUNTRIES)]
    long = d.melt(id_vars=["countrycode", "year"], value_vars=list(VARS), var_name="series").dropna(subset=["value"])
    long = long.rename(columns={"countrycode": "region"})
    long["year"] = long["year"].astype(int)
    long["unit"] = long["series"].map(VARS)
    long["source"] = SRC
    long = long[["series", "region", "year", "value", "unit", "source"]].sort_values(["series", "region", "year"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    long.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(long)} rows, {long.region.nunique()} countries, {long.year.min()}-{long.year.max()}")


if __name__ == "__main__":
    main()
