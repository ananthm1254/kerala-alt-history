"""IMF data portal (SDMX 2.1 API) extracts -> tidy CSVs.

    .venv/Scripts/python.exe -I sim/data/build_econ_imf.py

Inputs (https://api.imf.org/external/sdmx/2.1/data/..., CSV, downloaded 2026-10-21; IMF data are free to use
with attribution, see the LICENSE field of each row):
  ``raw/econ/imf/er.csv.gz``   dataflow IMF.STA:ER (exchange rates, ex-IFS), IND LKA GBR MYS MUS SAU ARE KWT OMN QAT BHR,
                               XDC_USD (and the USD_XDC reciprocal, not processed), period average (PA_RT) and end of period (EOP_RT), annual + monthly, 1948-
  ``raw/econ/imf/cpi.csv.gz``  dataflow IMF.STA:CPI, headline (_T) index and y/y %, IND LKA GBR USA MYS SAU ARE, A + M
  ``raw/econ/imf/imts.csv.gz`` dataflow IMF.STA:IMTS (the former Direction of Trade Statistics), IND and LKA exports FOB and
                               imports CIF in US$, to the world (G001) and 16 partners, annual 1948-2025
Outputs ``processed/econ/imf_er.csv``, ``imf_cpi.csv``, ``imf_dots.csv`` (series, region, year, month, value, unit, source;
month is empty for annual rows).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "imf"
OUTDIR = HERE / "processed" / "econ"
SRC = "IMF {flow}"  # IMF data portal SDMX 2.1 API, accessed 2026-10-21


def _period(df: pd.DataFrame) -> pd.DataFrame:
    p = df["TIME_PERIOD"].astype(str)
    df["year"] = p.str[:4].astype(int)
    df["month"] = pd.to_numeric(p.str.extract(r"-M(\d\d)")[0], errors="coerce").astype("Int64")
    return df


def er() -> pd.DataFrame:
    d = pd.read_csv(RAW / "er.csv.gz", usecols=range(8), low_memory=False).dropna(subset=["OBS_VALUE"])
    d = d[d.INDICATOR == "XDC_USD"]  # the USD_XDC reciprocal is in raw/ only
    d = _period(d)
    d["series"] = "exchange_rate_" + d.INDICATOR + "_" + d.TYPE_OF_TRANSFORMATION
    d["unit"] = d.INDICATOR.map({"XDC_USD": "national currency per US$", "USD_XDC": "US$ per national currency"})
    d["value"] = d.OBS_VALUE
    d["region"] = d.COUNTRY
    d["source"] = SRC.format(flow="IMF.STA:ER")
    return d


def cpi() -> pd.DataFrame:
    d = pd.read_csv(RAW / "cpi.csv.gz", usecols=range(9), low_memory=False).dropna(subset=["OBS_VALUE"])
    d = _period(d)
    d["series"] = "cpi_" + d.TYPE_OF_TRANSFORMATION
    d["unit"] = d.TYPE_OF_TRANSFORMATION.map({"IX": "index (national reference period)",
                                              "YOY_PCH_PA_PT": "percent change y/y"})
    d["value"] = d.OBS_VALUE
    d["region"] = d.COUNTRY
    d["source"] = SRC.format(flow="IMF.STA:CPI")
    return d


def dots() -> pd.DataFrame:
    d = pd.read_csv(RAW / "imts.csv.gz", usecols=range(9), low_memory=False).dropna(subset=["OBS_VALUE"])
    d = _period(d)
    d["value"] = d.OBS_VALUE  # already in US$; SCALE (=6) only says the series is published in millions
    d["series"] = d.INDICATOR.map({"XG_FOB_USD": "exports_fob", "MG_CIF_USD": "imports_cif"}) + "_to_" + \
        d.COUNTERPART_COUNTRY.replace({"G001": "WORLD"})
    d["unit"] = "US$"
    d["region"] = d.COUNTRY
    d["source"] = SRC.format(flow="IMF.STA:IMTS")
    return d


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    cols = ["series", "region", "year", "month", "value", "unit", "source"]
    for name, fn in [("imf_er.csv", er), ("imf_cpi.csv", cpi), ("imf_dots.csv", dots)]:
        df = fn()[cols].sort_values(["series", "region", "year", "month"])
        df.to_csv(OUTDIR / name, index=False)
        print(f"{name}: {len(df)} rows, {df.series.nunique()} series, {df.region.nunique()} regions, "
              f"{df.year.min()}-{df.year.max()}")


if __name__ == "__main__":
    main()
