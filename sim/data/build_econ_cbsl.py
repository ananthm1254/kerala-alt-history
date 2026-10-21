"""Central Bank of Sri Lanka statistical tables (Excel) -> tidy CSV.

    .venv/Scripts/python.exe -I sim/data/build_econ_cbsl.py

Inputs (https://www.cbsl.gov.lk/en/statistics/statistical-tables/external-sector, downloaded 2026-10-21):
  ``raw/econ/cbsl/table2.01_20250211_e.xls``   Exports - annual, by category (tea, rubber, coconut, spices, garments...),
                                              US$ million and Rs million, 2007-2025 (the page says "1990 to latest" but the
                                              file holds 2007-2025)
  ``raw/econ/cbsl/table2.03_20260211_e.xls``   Imports - annual, same layout (not processed yet)
  ``raw/econ/cbsl/table2.14.2_20260930_e.xlsx`` Workers' remittances, monthly, US$ million, 2009-
Output ``processed/econ/cbsl.csv``: series, region=LKA, year, month (blank = annual), value, unit, source.
Long-run Sri Lankan series (1950-) are only in the PDF "Economic and Social Statistics of Sri Lanka" and the CBSL
Annual Reports; for 1950/1960 onwards use WDI, IMF (ER, CPI from 2010, IMTS from 1948), PWT and Maddison instead.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "cbsl"
OUT = HERE / "processed" / "econ" / "cbsl.csv"
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], start=1)}


def exports() -> list:
    out = []
    for sheet, unit in [("2.01 In USD 2007-2025", "US$ million"), ("2.01 In Rupees 2007-2025", "Rs million")]:
        x = pd.read_excel(RAW / "table2.01_20250211_e.xls", sheet_name=sheet, header=None)
        h = next(i for i in range(len(x)) if str(x.iat[i, 0]).strip() == "Category")
        years = {j: int(float(v)) for j, v in x.iloc[h].items() if j > 0 and pd.notna(v) and str(v).replace(".0", "").isdigit()}
        parent = ""
        for i in range(h + 1, len(x)):
            name = x.iat[i, 0]
            if pd.isna(name):
                continue
            name = " ".join(str(name).split())
            if name[:2].rstrip(".").isdigit() or name.lower().startswith("total"):
                parent = name
                label = name
            else:
                label = f"{parent} > {name}"
            for j, y in years.items():
                v = pd.to_numeric(x.iat[i, j], errors="coerce")
                if pd.notna(v):
                    out.append((f"exports:{label}", "LKA", y, None, float(v), unit, "CBSL table 2.01 (2025-02-11)"))
    return out


def remittances() -> list:
    x = pd.read_excel(RAW / "table2.14.2_20260930_e.xlsx", header=None)
    h = next(i for i in range(len(x)) if pd.to_numeric(x.iloc[i, 2:], errors="coerce").between(2000, 2100).sum() >= 3)
    years = {j: int(float(v)) for j, v in x.iloc[h].items() if pd.notna(pd.to_numeric(v, errors="coerce"))}
    out = []
    for i in range(h + 1, len(x)):
        lab = str(x.iat[i, 1]).strip()
        m = MONTHS.get(lab)
        if m is None and not lab.lower().startswith("total"):
            continue
        for j, y in years.items():
            v = pd.to_numeric(x.iat[i, j], errors="coerce")
            if pd.notna(v):
                out.append(("workers_remittances", "LKA", y, m, float(v), "US$ million",
                            "CBSL table 2.14.2 (2026-09-30)"))
    return out


def main() -> None:
    df = pd.DataFrame(exports() + remittances(), columns=["series", "region", "year", "month", "value", "unit", "source"])
    df["month"] = df["month"].astype("Int64")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows, {df.series.nunique()} series, {df.year.min()}-{df.year.max()}")
    print(df[df.series.str.contains("Tea") & (df.unit == "US$ million")].tail(3).to_string())
    print(df[(df.series == "workers_remittances") & df.month.isna()].tail(3).to_string())


if __name__ == "__main__":
    main()
