"""CEPII TRADHIST bilateral trade -> ``world/trade_year.csv`` (exporter, importer, year, value, unit, source).

    python -I sim/data/build_world_trade.py

Input  ``raw/world/cepii_tradhist/TRADHIST_BITRADE_BITARIFF_{1,2,3}.xlsx`` (CEPII, Fouquin and Hugot 2016, "Two
Centuries of Bilateral Trade and Gravity Data: 1827-2014", CEPII WP 2016-14;
https://cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=32, downloaded 2026-11-13). Part 1 is 1827-1970, part 2
1971-2000, part 3 2001-2014. Licence: Etalab 2.0 (open licence, reuse allowed with attribution).
The 1.1 GB ``TRADHIST_v4.dta`` is not downloaded (over the 300 MB rule); the xlsx parts hold the same bilateral flows.
Columns: iso_o (exporter), iso_d (importer), year, FLOW (bilateral flow; blank where there is no observation),
SOURCE_TF (the source of the flow). Years before 1948 are dropped (the world record starts in 1950).
Unit: current US$ (not millions): India's summed exports to the listed partners are 1.03 times the IMF figure to the
world in 1985 and 0.4-0.75 in other years, since not every partner is listed; the test file repeats the check.
Output is above 10 MB, so it is git-ignored and rebuilt by this script.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "world" / "cepii_tradhist"
OUT = HERE / "world" / "trade_year.csv"
FIRST_YEAR = 1948


def main() -> None:
    parts = []
    for n in (1, 2, 3):
        d = pd.read_excel(RAW / f"TRADHIST_BITRADE_BITARIFF_{n}.xlsx", usecols=["iso_o", "iso_d", "year", "FLOW", "SOURCE_TF"],
                          engine="openpyxl")
        d = d[(d.year >= FIRST_YEAR) & d.FLOW.notna()]
        parts.append(d)
        print("part", n, len(d), flush=True)
    d = pd.concat(parts, ignore_index=True)
    d = d.rename(columns={"iso_o": "exporter", "iso_d": "importer", "FLOW": "value", "SOURCE_TF": "source"})
    d["source"] = "CEPII TRADHIST (" + d["source"].fillna("").astype(str) + ")"
    d["unit"] = "current US$"
    d["year"] = d["year"].astype(int)
    d = d[["exporter", "importer", "year", "value", "unit", "source"]].sort_values(["year", "exporter", "importer"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(d)} rows, {d.exporter.nunique()} exporters, {d.year.min()}-{d.year.max()}")


if __name__ == "__main__":
    main()
