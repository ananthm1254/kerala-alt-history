"""ILOSTAT (SDMX API) extracts -> tidy CSV.

    .venv/Scripts/python.exe -I sim/data/build_econ_ilostat.py

Inputs ``raw/econ/ilostat/DF_*.csv.gz``: https://sdmx.ilo.org/rest/data/ILO,<dataflow>,1.0/<areas>....?format=csv,
downloaded 2026-10-21, for IND LKA SAU ARE KWT OMN QAT BHR MYS MUS SGP. Licence CC BY 4.0.
  DF_UNE_2EAP_SEX_AGE_RT  unemployment rate, ILO modelled estimates (1991-)
  DF_EAP_2WAP_SEX_AGE_RT  labour force participation rate, ILO modelled estimates
  DF_EMP_2EMP_SEX_ECO_NB  employment by economic activity, ILO modelled estimates (thousands)
  DF_UNE_DEAP_SEX_AGE_RT  unemployment rate from national surveys (India: NSS/PLFS; Sri Lanka: LFS; Gulf LFS)
Output ``processed/econ/ilostat.csv``: series, region, year, value, unit, source. Kept: SEX_T (both sexes) and the
standard age band (AGE_YTHADULT_YGE15 or AGE_AGGREGATE_TOTAL); all economic-activity breakdowns are kept for employment.
Rows from national surveys keep the survey name in ``source``.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "ilostat"
OUT = HERE / "processed" / "econ" / "ilostat.csv"


def main() -> None:
    parts = []
    for f in sorted(RAW.glob("DF_*.csv.gz")):
        d = pd.read_csv(f, low_memory=False).dropna(subset=["OBS_VALUE"])
        d = d[d.get("SEX", "SEX_T") == "SEX_T"] if "SEX" in d else d
        if "AGE" in d:
            d = d[d.AGE.isin(["AGE_YTHADULT_YGE15", "AGE_AGGREGATE_TOTAL"])]
        if "FREQ" in d:
            d = d[d.FREQ == "A"]
        series = d.MEASURE.astype(str)
        if "ECO" in d:
            series = series + ":" + d.ECO.astype(str)
        if "AGE" in d:
            series = series + ":" + d.AGE.astype(str)
        src = "ILOSTAT " + f.name.split(".")[0]  # SDMX API, accessed 2026-10-21
        if "SOURCE" in d:
            src = src + " | " + d.SOURCE.fillna("").astype(str)
        unit = d.UNIT_MEASURE.astype(str) + ("" if "UNIT_MULT" not in d else " x10^" + d.UNIT_MULT.astype(str))
        parts.append(pd.DataFrame({"series": series, "region": d.REF_AREA, "year": d.TIME_PERIOD.astype(str).str[:4].astype(int),
                                   "value": d.OBS_VALUE.astype(float), "unit": unit, "source": src}))
    df = pd.concat(parts, ignore_index=True).sort_values(["series", "region", "year"])
    # several national surveys can report the same year; keep all but mark duplicates by source
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows, {df.series.nunique()} series, {df.region.nunique()} regions, "
          f"{df.year.min()}-{df.year.max()}")
    print(df[df.series.str.startswith("UNE_DEAP") & (df.region == "IND")].tail(5).to_string())


if __name__ == "__main__":
    main()
