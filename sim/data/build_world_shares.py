"""India's share of world exports of Kerala's export goods -> ``world/export_shares.csv`` (D17 5% rule, W0 measurement).

    python -I sim/data/build_world_shares.py

Input  ``raw/world/faostat_trade/Trade_CropsLivestock_E_All_Data.zip`` (FAOSTAT detailed trade, crops and livestock
products, bulk file from https://bulks-faostat.fao.org/production/, downloaded 2026-11-13; licence CC BY 4.0 per
https://www.fao.org/contact-us/terms/db-terms-of-use/en/). Export quantity (tonnes) and export value (1,000 US$) as
reported by each country, 1961 on. World = the sum over countries (area codes below 5000; FAO aggregates dropped).
Mirror trade is not used: a country that does not report is absent from the world total, so shares are upper bounds.
Goods (FAO items): pepper 687 (Pepper (Piper spp.), raw); cardamom 702 (nutmeg, mace and cardamoms, one FAO item: an
upper bound for cardamom alone); cashew 217 (in shell) and 230 (shelled) kept apart; coir 813 (coir, raw; yarn and
mats are not in this file); tea 667; natural rubber 1900 (all forms); coconut oil 252; copra 251.
Output columns: good, item, period (decade), element (quantity or value), world, india, share, years (years in the
period with an India figure), unit, source. A decade's world and India figures are averages of the years in which India
reports; the share is their ratio.
"""
from __future__ import annotations

import zipfile
import os
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
# D17 housekeeping: the raw downloads and the two large tables live outside OneDrive (KSIM_WORLD_DATA; sim/data/SOURCES.md)
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
RAW = WDATA / "raw" / "world" / "faostat_trade" / "Trade_CropsLivestock_E_All_Data.zip"
OUT = HERE / "world" / "export_shares.csv"
ITEMS = {687: "pepper", 702: "cardamom (with nutmeg and mace)", 217: "cashew in shell", 230: "cashew shelled",
         813: "coir (raw)", 667: "tea", 1900: "natural rubber", 252: "coconut oil", 251: "copra"}
ELEMENTS = {5910: ("quantity", "tonnes"), 5922: ("value", "1,000 US$")}
INDIA = 100
PERIODS = [(1961, 1969, "1961-69"), (1970, 1979, "1970s"), (1980, 1989, "1980s"), (1990, 1999, "1990s"),
           (2000, 2009, "2000s"), (2010, 2019, "2010s"), (2020, 2024, "2020-24")]


def main() -> None:
    z = zipfile.ZipFile(RAW)
    name = "Trade_CropsLivestock_E_All_Data_NOFLAG.csv"
    parts = []
    for ch in pd.read_csv(z.open(name), encoding="latin1", chunksize=200_000):
        ch = ch[ch["Item Code"].isin(ITEMS) & ch["Element Code"].isin(ELEMENTS) & (ch["Area Code"] < 5000)]
        if len(ch):
            parts.append(ch)
    d = pd.concat(parts)
    ycols = [c for c in d.columns if c.startswith("Y") and c[1:].isdigit()]
    long = d.melt(id_vars=["Area Code", "Item Code", "Element Code"], value_vars=ycols, var_name="y", value_name="v")
    long["year"] = long.y.str[1:].astype(int)
    long = long.dropna(subset=["v"])
    rows = []
    for (item, el), g in long.groupby(["Item Code", "Element Code"]):
        world = g.groupby("year").v.sum()
        ind = g[g["Area Code"] == INDIA].set_index("year").v
        for a, b, label in PERIODS:
            yrs = [y for y in range(a, b + 1) if y in ind.index and y in world.index]
            if not yrs:
                continue
            w, i = world[yrs].mean(), ind[yrs].mean()
            rows.append(dict(good=ITEMS[item], item=int(item), period=label, element=ELEMENTS[el][0], world=w, india=i,
                             share=(i / w if w else float("nan")), years=len(yrs), unit=ELEMENTS[el][1],
                             source="FAOSTAT TCL bulk file (crops and livestock trade), CC BY 4.0"))
    out = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(out)} rows")
    print(out[out.element == "value"].pivot(index="good", columns="period", values="share").round(3).to_string())


if __name__ == "__main__":
    main()
