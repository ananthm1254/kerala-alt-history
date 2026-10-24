"""UN Comtrade (public preview API) exports of Sri Lanka and India -> tidy CSV.

    .venv/Scripts/python.exe -I sim/data/build_econ_un_comtrade.py

Inputs ``raw/econ/un_comtrade/`` (https://comtradeapi.un.org/public/v1/preview/C/A/<classification>?..., keyless preview,
one year per call, max 500 rows; downloaded 2026-10-21; UN Comtrade terms of use apply):
  ``S1_AG3_r<reporter>_X_<year>.json`` SITC Rev.1, all 3-digit groups, exports to World. Coverage returned by the preview:
       Sri Lanka (144) 1962-1972, 1974-1994, 1999; India (699) 1975-1999. Other years come back empty (the preview does
       not serve converted SITC data for years reported in HS).
  ``HS_sel_r<reporter>_X_<year>.json`` HS, selected headings (TOTAL, tea 0902, rubber 4001, coconuts 0801, coconut oil 1513,
       pepper 0904, cardamom/nutmeg 0908, coffee 0901, fish and shellfish 0302/0303/0306/0307, coir 5305, carpets 5702,
       copra 1203, cashew 0802, crude and refined oil 2709/2710, diamonds 7102, garments 6109/6203/6204, bananas 0803,
       prepared fruit/nuts 2008, medicaments 3004, chips 8542, computers 8471), 1988-2024.
Output ``processed/econ/comtrade_exports.csv``: series (classification:code), region (LKA/IND), year, value (US$),
unit, source; plus net weight in kg where reported as separate series "<...>:netwgt_kg".
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "un_comtrade"
OUT = HERE / "processed" / "econ" / "comtrade_exports.csv"
REP = {144: "LKA", 699: "IND"}


def main() -> None:
    rows = []
    for f in sorted(RAW.glob("*.json*")):
        txt = f.read_text(encoding="utf-8") if f.suffix == ".json" else __import__("gzip").open(f, "rt").read()
        d = json.loads(txt)
        for r in d.get("data") or []:
            if r.get("partnerCode") != 0 or r.get("flowCode") != "X":
                continue
            if r.get("motCode") not in (0, None) or r.get("customsCode") not in ("C00", None) or r.get("partner2Code") not in (0, None):
                continue
            cls = r["classificationCode"]
            series = f"{cls}:{r['cmdCode']}"
            src = f"UN Comtrade preview {cls}"
            v = r.get("primaryValue")
            if v is not None:
                rows.append((series, REP.get(r["reporterCode"], r["reporterCode"]), r["refYear"], float(v), "US$", src))
            w = r.get("netWgt")
            if w:
                rows.append((series + ":netwgt_kg", REP.get(r["reporterCode"], r["reporterCode"]), r["refYear"], float(w), "kg", src))
    df = pd.DataFrame(rows, columns=["series", "region", "year", "value", "unit", "source"])
    df = df.drop_duplicates(["series", "region", "year"]).sort_values(["series", "region", "year"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows, {df.series.nunique()} series")
    print(df[df.series.isin(["S1:074", "H0:0902", "H1:0902", "H2:0902", "H3:0902", "H4:0902", "H5:0902", "H6:0902"])
             & (df.region == "LKA")].groupby("series").year.agg(["min", "max", "count"]))


if __name__ == "__main__":
    main()
