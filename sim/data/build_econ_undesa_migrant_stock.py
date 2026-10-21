"""UN DESA International Migrant Stock 2024 (destination x origin) -> tidy CSV.

    .venv/Scripts/python.exe -I sim/data/build_econ_undesa_migrant_stock.py

Input  ``raw/econ/undesa_migrant_stock/undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx``
(https://www.un.org/development/desa/pd/sites/www.un.org.development.desa.pd/files/undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx,
downloaded 2026-10-21; POP/DB/MIG/Stock/Rev.2024; CC BY 3.0 IGO). Mid-year stocks 1990, 1995, ..., 2020, 2024.
Output ``processed/econ/undesa_migrant_stock.csv``: series (migrant_stock_<sex>), region = destination, origin,
year, value (persons), unit, source. Kept: migrants born in India, Sri Lanka, Bangladesh, Pakistan, Nepal, Philippines,
Indonesia, Egypt and World, living in the six GCC states plus Malaysia, Singapore, UK, USA, Canada, Australia and World.
This is the best free proxy for the size of the South Asian labour diaspora in the Gulf (the Gulf demand driver).
"""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "undesa_migrant_stock" / "undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx"
OUT = HERE / "processed" / "econ" / "undesa_migrant_stock.csv"
SRC = "UN DESA IMS 2024"
DEST = {682: "SAU", 784: "ARE", 414: "KWT", 512: "OMN", 634: "QAT", 48: "BHR", 458: "MYS", 702: "SGP", 826: "GBR",
        840: "USA", 124: "CAN", 36: "AUS", 900: "WLD"}
ORIG = {356: "IND", 144: "LKA", 50: "BGD", 586: "PAK", 524: "NPL", 608: "PHL", 360: "IDN", 818: "EGY", 900: "WLD"}


def main() -> None:
    ws = openpyxl.load_workbook(RAW, read_only=True, data_only=True)["Table 1"]
    rows = list(ws.iter_rows(values_only=True))
    h = next(i for i, r in enumerate(rows) if r[0] == "Index")
    hdr = rows[h]
    yr_cols = [(j, v) for j, v in enumerate(hdr) if isinstance(v, int) and 1980 < v < 2100]
    # three blocks of 8 years: both sexes, males, females
    sexes = ["both", "male", "female"]
    out = []
    for r in rows[h + 1:]:
        if r[0] is None:
            continue
        d, o = r[4], r[6]
        if d not in DEST or o not in ORIG:
            continue
        for k, (j, y) in enumerate(yr_cols):
            v = r[j]
            if isinstance(v, (int, float)):
                out.append((f"migrant_stock_{sexes[k // 8]}", DEST[d], ORIG[o], y, float(v), "persons", SRC))
    df = pd.DataFrame(out, columns=["series", "region", "origin", "year", "value", "unit", "source"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows")
    print(df[(df.series == "migrant_stock_both") & (df.origin == "IND") & (df.region == "SAU")].to_string())


if __name__ == "__main__":
    main()
