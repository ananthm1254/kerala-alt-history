"""Energy Institute Statistical Review of World Energy 2026 (consolidated workbook) -> tidy CSV.

    .venv/Scripts/python.exe -I sim/data/build_econ_energy_institute.py

Input  ``raw/econ/energy_institute/EI-Stats-Review-ALL-data.xlsx`` (data to 2025), from
https://www.energyinst.org/statistical-review/resources-and-data-downloads
(https://www.energyinst.org/__data/assets/file/0008/1827620/EI-Stats-Review-ALL-data.xlsx), downloaded 2026-10-21.
Free to use with attribution ("Energy Institute Statistical Review of World Energy 2026").
Output ``processed/econ/energy_institute.csv``: series, region, year, value, unit, source.
Sheets taken: crude oil prices since 1861 (money of the day and constant 2025 $), spot crude prices,
oil production (kb/d), oil consumption (kb/d), oil proved reserves history, gas production (bcm),
electricity generation (TWh), primary energy (EJ). Country rows and regional totals are both kept.
"""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "energy_institute" / "EI-Stats-Review-ALL-data.xlsx"
OUT = HERE / "processed" / "econ" / "energy_institute.csv"
SRC = "EI SR2026"  # Energy Institute Statistical Review of World Energy 2026, accessed 2026-10-21

COUNTRY_SHEETS = {
    "Oil Production - barrels": "oil_production_kbd",
    "Oil Consumption - barrels": "oil_consumption_kbd",
    "Oil - Proved reserves history": "oil_proved_reserves_bn_bbl",
    "Gas Production - Bcm": "gas_production_bcm",
    "Electricity Generation - TWh": "electricity_generation_twh",
    "Total Energy Supply (TES) -EJ": "total_energy_supply_ej",
}


def _isyear(v) -> bool:
    return isinstance(v, (int, float)) and 1800 <= v <= 2100 and float(v).is_integer()


def country_sheet(ws, series: str):
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    h = next(i for i, r in enumerate(rows) if sum(_isyear(x) for x in r[1:]) >= 5)
    unit = str(rows[h][0]).strip() if rows[h][0] else ""
    cols = [(j, int(v)) for j, v in enumerate(rows[h]) if j > 0 and _isyear(v)]
    out = []
    for r in rows[h + 1:]:
        name = r[0]
        if not name or not isinstance(name, str):
            continue
        name = name.strip()
        if name.startswith(("Source", "Note", "*", "^", "#", "♦")) or len(name) > 60:
            continue
        for j, y in cols:
            v = r[j] if j < len(r) else None
            if isinstance(v, (int, float)):
                out.append((series, name, y, float(v), unit, SRC))
    return out


def crude_since_1861(ws):
    out = []
    for r in ws.iter_rows(values_only=True):
        if _isyear(r[0]):
            if isinstance(r[1], (int, float)):
                out.append(("crude_oil_price_money_of_day", "WLD", int(r[0]), float(r[1]), "US$/bbl", SRC))
            if isinstance(r[2], (int, float)):
                out.append(("crude_oil_price_2025usd", "WLD", int(r[0]), float(r[2]), "US$ 2025/bbl", SRC))
    return out


def spot(ws):
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    names = ["Dubai", "Brent", "Nigerian Forcados", "West Texas Intermediate"]
    out = []
    for r in rows:
        if _isyear(r[0]):
            for j, n in enumerate(names, start=1):
                if isinstance(r[j], (int, float)):
                    out.append((f"spot_crude_{n}", "WLD", int(r[0]), float(r[j]), "US$/bbl", SRC))
    return out


def main() -> None:
    wb = openpyxl.load_workbook(RAW, read_only=True, data_only=True)
    rows = crude_since_1861(wb["Oil crude prices since 1861"]) + spot(wb["Spot crude prices"])
    for sheet, series in COUNTRY_SHEETS.items():
        rows += country_sheet(wb[sheet], series)
    df = pd.DataFrame(rows, columns=["series", "region", "year", "value", "unit", "source"])
    df = df.drop_duplicates(["series", "region", "year"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows")
    print(df.groupby("series").agg(n=("value", "size"), y0=("year", "min"), y1=("year", "max")))


if __name__ == "__main__":
    main()
