"""Bilateral migrant stocks of the world record -> ``world/people_flows.csv``
(origin, destination, year, kind, value, source).

    python -I sim/data/build_world_people.py

Input  ``raw/econ/undesa_migrant_stock/undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx`` (UN DESA International
Migrant Stock 2024, Table 1, destination x origin, both sexes, mid-year 1990, 1995, ..., 2020, 2024; CC BY 3.0 IGO) and the
M49 -> ISO3 codes of ``raw/world/un_wpp/WPP2024_Demographic_Indicators_Medium.csv.gz``. Only country-to-country cells are
kept (regions and totals dropped). ``kind`` is ``stock`` (persons living abroad at mid-year); there are no flows yet.
The World Bank bilateral matrices for 1960-2000 (Ozden, Parsons, Schiff and Walmsley) are CC BY 4.0 but are served only
through an interactive DataBank query, with no file to download, so 1960-1985 is absent (``world/COVERAGE.md``).
``origin`` and ``destination`` are iso3; the reader maps them to a country code by year.
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
# D17 housekeeping: the raw downloads and the two large tables live outside OneDrive (KSIM_WORLD_DATA; sim/data/SOURCES.md)
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
RAW = HERE / "raw" / "econ" / "undesa_migrant_stock" / "undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx"
WPP = WDATA / "raw" / "world" / "un_wpp" / "WPP2024_Demographic_Indicators_Medium.csv.gz"
OUT = HERE / "world" / "people_flows.csv"
SRC = "UN DESA IMS 2024"


def main() -> None:
    raw = pd.read_excel(RAW, sheet_name="Table 1", header=None)
    h = raw.index[raw[0] == "Index"][0]
    hdr = raw.iloc[h].tolist()
    body = raw.iloc[h + 1:].dropna(subset=[0]).copy()
    yr_cols = [j for j, v in enumerate(hdr) if isinstance(v, (int, float)) and 1980 < v < 2100][:8]  # both sexes
    w = pd.read_csv(WPP, usecols=["LocID", "ISO3_code", "LocTypeName"], low_memory=False)
    m49 = dict(w[(w.LocTypeName == "Country/Area") & w.ISO3_code.notna()].drop_duplicates("LocID")[["LocID", "ISO3_code"]].values)
    body["dest"] = pd.to_numeric(body[4], errors="coerce").map(m49)
    body["orig"] = pd.to_numeric(body[6], errors="coerce").map(m49)
    body = body.dropna(subset=["dest", "orig"])
    parts = []
    for j in yr_cols:
        v = pd.to_numeric(body[j], errors="coerce")
        parts.append(pd.DataFrame({"origin": body.orig, "destination": body.dest, "year": int(hdr[j]), "kind": "stock",
                                   "value": v}).dropna(subset=["value"]))
    d = pd.concat(parts, ignore_index=True)
    d = d[d.origin != d.destination]
    d["source"] = SRC
    d = d.sort_values(["year", "origin", "destination"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(d)} rows, {d.origin.nunique()} origins, {d.destination.nunique()} destinations, "
          f"{sorted(d.year.unique())}")


if __name__ == "__main__":
    main()
