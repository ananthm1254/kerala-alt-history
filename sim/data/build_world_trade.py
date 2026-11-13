"""CEPII TRADHIST bilateral trade -> ``world/trade_year.csv`` (exporter, importer, year, value, unit, source).

    python -I sim/data/build_world_trade.py

Input  ``raw/world/cepii_tradhist/TRADHIST_BITRADE_BITARIFF_{1,2,3}.xlsx`` (CEPII, Fouquin and Hugot 2016, "Two
Centuries of Bilateral Trade and Gravity Data: 1827-2014", CEPII WP 2016-14;
https://cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=32, downloaded 2026-11-13). Part 1 is 1827-1970, part 2
1971-2000, part 3 2001-2014. Licence: Etalab 2.0 (open licence, reuse allowed with attribution).
The 1.1 GB ``TRADHIST_v4.dta`` is not downloaded (over the 300 MB rule); the xlsx parts hold the same bilateral flows.
Columns: iso_o (exporter), iso_d (importer), year, FLOW (bilateral flow; blank where there is no observation),
SOURCE_TF (the source of the flow). Years before 1948 are dropped (the world record starts in 1950). For 2015 on only India's and Ceylon's exports
to 16 partners are added from ``processed/econ/imf_dots.csv`` (IMF data portal, free with attribution).
Unit: TRADHIST flows are in **current British pounds** (CEPII: "nominal values were all converted to the British pound
sterling"), not US$ and not millions. Checked by Claude at review (2026-11-13): India's summed exports, times the
dollar rate of the pound, are 1.05 to 1.22 times India's known US$ exports in 1956, 1960, 1970, 1980, 1985, 1990, 2000 and
2010 (importer-reported values run above exporter totals); read as US$ the ratio swings from 0.38 to 0.94 with the
exchange rate. The worker's 1985 check passed only because the pound was near 1.30 dollars that year. The IMF rows
after 2014 are in current US$: the `unit` column tells the two apart, and a reader must convert before joining them.
Output is above 10 MB, so it is git-ignored and rebuilt by this script.
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
# D17 housekeeping: the raw downloads and the two large tables live outside OneDrive (KSIM_WORLD_DATA; sim/data/SOURCES.md)
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
RAW = WDATA / "raw" / "world" / "cepii_tradhist"
OUT = WDATA / "world" / "trade_year.csv"
FIRST_YEAR = 1948


def _imf_after_tradhist(last: int) -> pd.DataFrame:
    """IND and LKA exports (FOB, US$) to the 16 partners of ``processed/econ/imf_dots.csv`` for the years after TRADHIST.
    The rest of the world's bilateral trade after 2014 is not in the record (IMF full matrix not fetched)."""
    p = next((q for q in (HERE / "processed" / "econ" / "imf_dots.csv", WDATA / "processed" / "econ" / "imf_dots.csv") if q.exists()), HERE / "processed" / "econ" / "imf_dots.csv")
    cols = ["exporter", "importer", "year", "value", "unit", "source"]
    if not p.exists():
        return pd.DataFrame(columns=cols)
    i = pd.read_csv(p)
    i = i[i.month.isna() & i.series.str.startswith("exports_fob_to_") & (i.year > last)]
    i = i.assign(importer=i.series.str.replace("exports_fob_to_", "", regex=False)).rename(columns={"region": "exporter"})
    i = i[i.importer != "WORLD"]
    i["unit"] = "current US$"
    i["source"] = "IMF IMTS (exports FOB)"
    return i[cols]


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
    d["unit"] = "current GBP"
    d["year"] = d["year"].astype(int)
    d = d[["exporter", "importer", "year", "value", "unit", "source"]]
    d = pd.concat([d, _imf_after_tradhist(int(d.year.max()))], ignore_index=True).sort_values(["year", "exporter", "importer"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(d)} rows, {d.exporter.nunique()} exporters, {d.year.min()}-{d.year.max()}")


if __name__ == "__main__":
    main()
