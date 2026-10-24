"""World Bank WDI indicators -> tidy CSV (run from anywhere).

    .venv/Scripts/python.exe -I sim/data/build_econ_worldbank_wdi.py

Input  ``raw/econ/worldbank_wdi/<indicator>.json.gz``: WDI API v2 responses, one per indicator, for
IND LKA MUS MYS SGP SAU ARE KWT OMN QAT BHR BGD PAK IDN THA PHL KOR CHN IRL WLD LMC, 1960-2025
(https://api.worldbank.org/v2/country/<codes>/indicator/<id>?format=json&per_page=20000&date=1960:2025&source=2,
downloaded 2026-10-21; WDI last updated 2026-10-08). Licence CC BY 4.0.
Output ``processed/econ/wdi.csv``: series, region, year, value, unit, source (long format; nulls dropped).
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "worldbank_wdi"
OUT = HERE / "processed" / "econ" / "wdi.csv"


def main() -> None:
    rows = []
    for f in sorted(RAW.glob("*.json.gz")):
        payload = json.loads(gzip.open(f, "rt", encoding="utf-8").read())
        if len(payload) < 2 or payload[1] is None:
            print("empty:", f.name)
            continue
        for r in payload[1]:
            if r.get("value") is None:
                continue
            rows.append({
                "series": r["indicator"]["id"],
                "region": r["countryiso3code"] or r["country"]["id"],
                "year": int(r["date"]),
                "value": float(r["value"]),
                "unit": r["indicator"]["value"],
                "source": "WDI 2026-10-08",  # API source 2, accessed 2026-10-21
            })
    df = pd.DataFrame(rows).sort_values(["series", "region", "year"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows, {df.series.nunique()} series, {df.region.nunique()} regions, "
          f"years {df.year.min()}-{df.year.max()}")


if __name__ == "__main__":
    main()
