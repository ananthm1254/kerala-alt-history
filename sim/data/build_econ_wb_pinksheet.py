"""World Bank Commodity Price Data (the Pink Sheet) -> tidy CSVs.

    .venv/Scripts/python.exe -I sim/data/build_econ_wb_pinksheet.py

Input  ``raw/econ/wb_pinksheet/CMO-Historical-Data-Monthly.xlsx`` (sheet "Monthly Prices", nominal US$,
1960M01-2026M09, updated 2 Oct 2026) and ``CMO-Historical-Data-Annual.xlsx`` (sheets "Annual Prices (Nominal)"
and "Annual Prices (Real)", 2010 US$), from https://www.worldbank.org/en/research/commodity-markets
(thedocs.worldbank.org/.../74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/). Licence CC BY 4.0.
Outputs ``processed/econ/pinksheet_monthly.csv`` (series, region=WLD, year, month, value, unit, source) and
``processed/econ/pinksheet_annual.csv`` (series incl. "(real 2010$)" suffix for the real sheet).
Note: no pepper or copra series exist in the current Pink Sheet; coconut oil, tea (Colombo, Kolkata),
rubber (RSS3, TSR20), rice, fish meal, shrimp, crude oil, gold etc. are present.
"""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "wb_pinksheet"
OUTDIR = HERE / "processed" / "econ"
SRC = "WB Pink Sheet 2026-10-02"  # CMO Historical Data, accessed 2026-10-21


def _num(v):
    if isinstance(v, (int, float)):
        return float(v)
    return None


def _read(path: Path, sheet: str):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)[sheet]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    # header row: the row whose 2nd cell starts with "Crude oil"
    h = next(i for i, r in enumerate(rows) if r[1] and str(r[1]).startswith("Crude oil"))
    names = [str(x).strip() if x else None for x in rows[h]]
    units = [str(x).strip() if x else "" for x in rows[h + 1]]
    return rows[h + 2:], names, units


def monthly() -> pd.DataFrame:
    data, names, units = _read(RAW / "CMO-Historical-Data-Monthly.xlsx", "Monthly Prices")
    out = []
    for r in data:
        if not r[0] or "M" not in str(r[0]):
            continue
        y, m = str(r[0]).split("M")
        for j in range(1, len(names)):
            if names[j] and _num(r[j]) is not None:
                out.append((names[j], "WLD", int(y), int(m), _num(r[j]), units[j], SRC))
    return pd.DataFrame(out, columns=["series", "region", "year", "month", "value", "unit", "source"])


def annual() -> pd.DataFrame:
    out = []
    for sheet, suffix in [("Annual Prices (Nominal)", ""), ("Annual Prices (Real)", " (real 2010$)")]:
        data, names, units = _read(RAW / "CMO-Historical-Data-Annual.xlsx", sheet)
        for r in data:
            if not isinstance(r[0], (int, float)) and not (r[0] and str(r[0]).isdigit()):
                continue
            for j in range(1, len(names)):
                if names[j] and _num(r[j]) is not None:
                    out.append((names[j] + suffix, "WLD", int(r[0]), _num(r[j]), units[j], SRC))
    return pd.DataFrame(out, columns=["series", "region", "year", "value", "unit", "source"])


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    m = monthly()
    m.to_csv(OUTDIR / "pinksheet_monthly.csv", index=False)
    a = annual()
    a.to_csv(OUTDIR / "pinksheet_annual.csv", index=False)
    print(f"pinksheet_monthly.csv: {len(m)} rows, {m.series.nunique()} series, {m.year.min()}-{m.year.max()}")
    print(f"pinksheet_annual.csv: {len(a)} rows, {a.series.nunique()} series, {a.year.min()}-{a.year.max()}")


if __name__ == "__main__":
    main()
