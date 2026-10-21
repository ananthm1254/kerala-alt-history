"""MoSPI eSankhyiki API extracts (national accounts, PLFS, CPI) -> tidy CSVs.

    .venv/Scripts/python.exe -I sim/data/build_econ_mospi_api.py

Inputs (https://api.mospi.gov.in/api/..., JSON pages of 200 records, downloaded 2026-10-21; Government Open Data
Licence - India):
  ``raw/econ/mospi_api/nas/{Back,Current}_i<k>_p<n>.json.gz``  /api/nas/getNASData?series=..&frequency_code=1&indicator_code=k
      "Back" = the 2011-12-base back series (GDP, GVA by industry, consumption, capital formation, saving... from
      1950-51 for most aggregates, GVA by industry from 2004-05); "Current" = 2011-12 and 2022-23 base current series.
  ``raw/econ/mospi_api/plfs/i<k>_s<state>_<year>_p<n>.json.gz`` /api/plfs/getData (indicators 1 LFPR, 2 WPR, 3 UR,
      4 distribution of workers; state 14 = Kerala, 99 = All India; religion/social group/education = all;
      agricultural years 2017-18..2023-24 (July-June) and calendar years 2022-2025)
  ``raw/econ/mospi_api/cpi/s<state>_<year>_p<n>.json.gz`` /api/cpi/getCPIIndex?base_year=2012 (state 32 = Kerala,
      99 = All India; rural/urban/combined; groups and sub-groups; monthly 2011-2025)
Outputs ``processed/econ/mospi_nas.csv`` (series, region=IND, year=first year of the fiscal year, value, unit, source,
price = current/constant, base_year, series_vintage), ``mospi_plfs.csv`` (series, region, year_label, year, value,
unit, source + breakdown columns) and ``mospi_cpi.csv`` (series, region, year, month, value, unit, source, sector).
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "mospi_api"
OUTDIR = HERE / "processed" / "econ"
SRC = "MoSPI API {ep}"  # api.mospi.gov.in, accessed 2026-10-21
BREAKDOWN_KEYS = ["broad_industry_work", "broad_status_employment", "enterprise_size", "enterprise_type",
                  "industry_section", "nco_division", "nic_group"]  # PLFS indicator 4 (distribution of workers)
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], start=1)}


def _load(pattern: str) -> list[dict]:
    rows = []
    for f in sorted(RAW.glob(pattern)):
        rows += json.loads(gzip.open(f, "rt", encoding="utf-8").read()).get("data") or []
    return rows


def _fy(label: str) -> int:
    return int(str(label)[:4])


def nas() -> pd.DataFrame:
    out = []
    for vint in ["Back", "Current"]:
        for r in _load(f"nas/{vint}_i*_p*.json.gz"):
            name = r["indicator"]
            for k in ("industry", "subindustry", "institutional_sector"):
                if r.get(k):
                    name += ":" + r[k]
            if r.get("quarter"):
                continue
            for price in ("current_price", "constant_price"):
                v = r.get(price)
                if v in (None, "", "-"):
                    continue
                try:
                    v = float(str(v).replace(",", ""))
                except ValueError:
                    continue
                out.append({"series": name, "region": "IND", "year": _fy(r["year"]), "year_label": r["year"],
                            "price": price.replace("_price", ""), "value": v, "unit": r.get("unit"),
                            "base_year": r.get("base_year"), "series_vintage": vint, "revision": r.get("revision"),
                            "source": SRC.format(ep="nas")})
    df = pd.DataFrame(out).drop_duplicates(["series", "year_label", "price", "base_year", "series_vintage", "revision"])
    return df.sort_values(["series_vintage", "base_year", "series", "price", "year"])


def plfs() -> pd.DataFrame:
    out = []
    for r in _load("plfs/i*_s*_*_p*.json.gz"):
        try:
            v = float(r["value"])
        except (TypeError, ValueError):
            continue
        out.append({"series": r["indicator"], "region": "KERALA" if r["state"] == "Kerala" else r["state"],
                    "year_label": r["year"], "year": _fy(r["year"]), "year_type": r.get("year_type"),
                    "quarter": r.get("quarter"), "gender": r.get("gender"), "sector": r.get("sector"),
                    "age_group": r.get("AgeGroup"), "weekly_status": r.get("weekly_status"),
                    "breakdown": "|".join(f"{k}={r[k]}" for k in BREAKDOWN_KEYS
                                          if r.get(k) not in (None, "", "all", "All")),
                    "value": v, "unit": r.get("unit"), "source": SRC.format(ep="plfs")})
    df = pd.DataFrame(out)
    return df.drop_duplicates().sort_values(["series", "region", "year_label"])


def cpi() -> pd.DataFrame:
    out = []
    for r in _load("cpi/s*_*_p*.json.gz"):
        try:
            v = float(r["index"])
        except (TypeError, ValueError):
            continue
        name = "cpi_2012:" + r["group"] + (":" + r["subgroup"] if r.get("subgroup") else "")
        out.append({"series": name, "region": "KERALA" if r["state"] == "Kerala" else r["state"], "year": int(r["year"]),
                    "month": MONTHS.get(r["month"]), "sector": r["sector"], "value": v,
                    "inflation_yoy": pd.to_numeric(r.get("inflation"), errors="coerce"), "status": r.get("status"),
                    "unit": "index 2012=100", "source": SRC.format(ep="cpi")})
    return pd.DataFrame(out).drop_duplicates().sort_values(["series", "region", "sector", "year", "month"])


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for name, fn in [("mospi_nas.csv", nas), ("mospi_plfs.csv", plfs), ("mospi_cpi.csv", cpi)]:
        df = fn()
        df.to_csv(OUTDIR / name, index=False)
        print(f"{name}: {len(df)} rows, {df.series.nunique()} series, years {df.year.min()}-{df.year.max()}")


if __name__ == "__main__":
    main()
