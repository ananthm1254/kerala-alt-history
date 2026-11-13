"""Commodity prices of the world record -> ``world/price_month.csv`` (good, market, year, month, value, unit, source).

    python -I sim/data/build_world_price_month.py

Needs ``processed/econ/pinksheet_monthly.csv`` (``build_econ_wb_pinksheet.py``) and the hand-entered
``manual/world_prices_1948_1960.csv`` (each row keeps its own source). Rows are not converted: a price keeps the
market, currency and unit it was published in. ``month`` is blank for annual rows (the 1948-60 manual series are
mostly annual). ``good`` is a slug (pepper, tea, rubber, coconut_oil, copra, cashew, coffee, coir, rice ...),
``market`` the place or grade ("Colombo", "RSS3", "world").
Sources: World Bank Commodity Price Data (Pink Sheet), 1960 on, CC BY 4.0; the manual file's own sources (UN Monthly
Bulletin of Statistics and others). Jacks's long commodity series is not included: its download needs a login (see
``world/COVERAGE.md``).
"""
from __future__ import annotations

import re
import os
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")      # D17 housekeeping (sim/data/SOURCES.md)
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
OUT = HERE / "world" / "price_month.csv"
MANUAL_GOOD = {"rubber_rss1": "rubber", "tea_auction": "tea", "pepper_black": "pepper", "cashew_kernels": "cashew",
               "coir_yarn": "coir", "rice_export": "rice", "coconut_oil": "coconut_oil", "copra": "copra",
               "coffee": "coffee"}


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def pink() -> pd.DataFrame:
    d = pd.read_csv(next(p for p in (HERE / "processed" / "econ" / "pinksheet_monthly.csv", WDATA / "processed" / "econ" / "pinksheet_monthly.csv") if p.exists()))
    names = d.series.str.replace(r"\s*\*+", "", regex=True).str.strip()
    parts = names.str.split(", ", n=1, expand=True)
    out = pd.DataFrame({
        "good": parts[0].map(_slug),
        "market": parts[1].fillna("world") if parts.shape[1] > 1 else "world",
        "year": d.year, "month": d.month, "value": d.value,
        "unit": d.unit.str.strip("()").str.replace("$", "US$", regex=False) + " (nominal)",
        "source": d.source})
    # the sheet gives "Natural gas index" etc. as an index; keep, the unit says so
    return out


def manual() -> pd.DataFrame:
    d = pd.read_csv(HERE / "manual" / "world_prices_1948_1960.csv")
    p = d.period.astype(str)
    out = pd.DataFrame({
        "good": d.series.map(MANUAL_GOOD), "market": d.market,
        "year": p.str[:4].astype(int), "month": pd.to_numeric(p.str.extract(r"-(\d\d)$")[0], errors="coerce"),
        "value": d.value, "unit": d.unit + " (" + d.currency + ")",
        "source": "manual world_prices_1948_1960: " + d.source.astype(str)})
    assert out.good.notna().all()
    return out


def main() -> None:
    d = pd.concat([manual(), pink()], ignore_index=True)
    d["month"] = d["month"].astype("Int64")
    d = d.sort_values(["good", "market", "year", "month", "source"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(d)} rows, {d.good.nunique()} goods, {d.year.min()}-{d.year.max()}")


if __name__ == "__main__":
    main()
