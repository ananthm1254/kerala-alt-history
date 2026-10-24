"""FAO FishStat global capture production -> tidy CSV (India, Sri Lanka and comparators).

    .venv/Scripts/python.exe -I sim/data/build_econ_fao_fishstat.py

Input  ``raw/econ/fao_fishstat/Capture_2025.1.0.zip`` (FAO Global Capture Production 1950-2023, release 2025.1.0,
https://www.fao.org/fishery/static/Data/Capture_2025.1.0.zip, downloaded 2026-10-21). Licence CC BY-NC-SA 3.0 IGO.
Output ``processed/econ/fishstat_capture.csv``: series, region, year, value, unit, source with
  * ``capture_total`` (all species, all areas; tonnes live weight; MEASURE Q_tlw only),
  * ``capture_marine`` (FAO marine fishing areas only, i.e. AREA.CODE >= 18 and not inland areas 1-7),
  * ``capture_isscaap:<group>`` by ISSCAAP group,
  * ``capture_species:<name>`` for the species that matter on the Kerala coast (Indian oil sardine,
    Indian mackerel, penaeid shrimps, tunas etc.).
India's numbers are national; there is no Kerala series in FishStat (see CMFRI for state landings).
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "fao_fishstat" / "Capture_2025.1.0.zip"
OUT = HERE / "processed" / "econ" / "fishstat_capture.csv"
SRC = "FAO FishStat cap 2025.1.0"  # accessed 2026-10-21
COUNTRIES = {356: "IND", 144: "LKA", 462: "MDV", 458: "MYS", 764: "THA", 360: "IDN", 50: "BGD", 586: "PAK",
             704: "VNM", 608: "PHL", 512: "OMN"}
SPECIES = {"IOS": "Indian oil sardine", "RAG": "Indian mackerel", "RAX": "Indian mackerels NEI",
           "PEN": "Penaeus shrimps NEI", "SKJ": "Skipjack tuna", "YFT": "Yellowfin tuna", "KAW": "Kawakawa",
           "BOM": "Bombay-duck", "RIB": "Largehead hairtail", "SIX": "Sardinellas NEI", "SQC": "Common squids NEI",
           "THN": "Threadfin breams NEI"}


def main() -> None:
    z = zipfile.ZipFile(RAW)
    q = pd.read_csv(z.open("Capture_Quantity.csv"))
    q = q[q["COUNTRY.UN_CODE"].isin(COUNTRIES) & (q["MEASURE"] == "Q_tlw")].copy()
    q["region"] = q["COUNTRY.UN_CODE"].map(COUNTRIES)
    sp = pd.read_csv(z.open("CL_FI_SPECIES_GROUPS.csv"), usecols=["3A_Code", "Name_En", "ISSCAAP_Group_En"])
    q = q.merge(sp, left_on="SPECIES.ALPHA_3_CODE", right_on="3A_Code", how="left")
    marine = q["AREA.CODE"] >= 18  # FAO major fishing areas 1-7 are inland waters
    parts = [
        q.groupby(["region", "PERIOD"]).VALUE.sum().rename("value").reset_index().assign(series="capture_total"),
        q[marine].groupby(["region", "PERIOD"]).VALUE.sum().rename("value").reset_index().assign(series="capture_marine"),
    ]
    g = q.groupby(["ISSCAAP_Group_En", "region", "PERIOD"]).VALUE.sum().rename("value").reset_index()
    g["series"] = "capture_isscaap:" + g["ISSCAAP_Group_En"]
    parts.append(g.drop(columns="ISSCAAP_Group_En"))
    s = q[q["SPECIES.ALPHA_3_CODE"].isin(SPECIES)]
    s = s.groupby(["SPECIES.ALPHA_3_CODE", "region", "PERIOD"]).VALUE.sum().rename("value").reset_index()
    s["series"] = "capture_species:" + s["SPECIES.ALPHA_3_CODE"].map(SPECIES)
    parts.append(s.drop(columns="SPECIES.ALPHA_3_CODE"))
    df = pd.concat(parts, ignore_index=True).rename(columns={"PERIOD": "year"})
    df["unit"] = "tonnes live weight"
    df["source"] = SRC
    df = df[["series", "region", "year", "value", "unit", "source"]].sort_values(["series", "region", "year"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows, {df.series.nunique()} series, {df.year.min()}-{df.year.max()}")
    t = df[(df.series == "capture_species:Indian oil sardine") & (df.region == "IND")]
    print("IND oil sardine first/last:", t.head(2).values.tolist(), t.tail(2).values.tolist())


if __name__ == "__main__":
    main()
