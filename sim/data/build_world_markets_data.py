"""D17 W2 step 1 and V4 inputs: Kerala's (the twin's) share of world exports by good and decade, the world export series, and the real shocks for V4.

    python -I sim/data/build_world_markets_data.py

Inputs: ``sim/data/world/export_shares.csv`` (India's share of world exports by value, FAOSTAT; build_world_shares.py), the twin tables
(``sim/data/processed/twin/twin_year.csv``) for Kerala's share of India, and the FAOSTAT trade zip (outside OneDrive, see sim/data/SOURCES.md) for the
yearly world series and the shocks.
Outputs (sim/data/world/): ``kerala_export_shares.csv`` (good x decade: India's world share, Kerala's share of India, Kerala's world share, over the 5% line),
``world_export_year.csv`` (good x year: world and India export quantity and value), ``v4_shocks.csv`` (the real shocks used by check V4).
Rules (A-WD-M1..M3 in sim/ENGINES.md): Kerala's share of India = the twin's share series where one exists (pepper, cardamom, rubber; coconut products by the
coconut output share; tea by the median of the twin's output ratio in the decade); cashew kernels 0.80 (Kerala's 1955 foreign shipments over India's 1956 estimate;
weak, lower bound 0.23 = Kerala's share of cashew area); coir 0.90 (weak). Coir yarn and mats are not in the FAOSTAT item, so before 2000 the world share of the
raw-fibre item is replaced by 0.50 (weak, A-WD-M3: India and Ceylon were the two exporters).
"""
from __future__ import annotations

import os
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "world"
TWIN = HERE / "processed" / "twin" / "twin_year.csv"
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
RAW = WDATA / "raw" / "world" / "faostat_trade" / "Trade_CropsLivestock_E_All_Data.zip"
ITEMS = {687: "pepper", 702: "cardamom (with nutmeg and mace)", 217: "cashew in shell", 230: "cashew shelled", 813: "coir (raw)", 667: "tea",
         1900: "natural rubber", 252: "coconut oil", 251: "copra"}
PERIODS = [(1961, 1969, "1961-69"), (1970, 1979, "1970s"), (1980, 1989, "1980s"), (1990, 1999, "1990s"), (2000, 2009, "2000s"), (2010, 2019, "2010s"), (2020, 2024, "2020-24")]
LINE = 0.05                                   # A-WD4


def twin_share(tw: pd.DataFrame, series: str, a: int, b: int, scale: float = 100.0) -> float:
    x = tw[(tw.series == series) & (tw.year >= a) & (tw.year <= b)].value
    return float(x.mean() / scale) if len(x) else float("nan")


def tea_share(tw: pd.DataFrame, a: int, b: int) -> float:
    k = tw[(tw.series == "tea_output_kl")].set_index("year").value
    i = tw[(tw.series == "tea_india_output_t")].set_index("year").value
    r = [(k[y] * 1000.0 / i[y]) for y in range(a, b + 1) if y in k.index and y in i.index and i[y] > 0]
    return float(np.median(r)) if r else float("nan")


def kerala_share_of_india(tw, good: str, a: int, b: int) -> float:
    if good == "pepper":
        return twin_share(tw, "pepper_kl_share_of_india_pct", a, b)
    if good.startswith("cardamom"):
        return twin_share(tw, "cardamom_kl_share_of_india_pct", a, b)
    if good == "cashew shelled":
        return 0.80
    if good == "cashew in shell":
        return 0.23
    if good == "coir (raw)":
        return 0.90
    if good == "tea":
        if a == 1961:                                      # 1961-69: the 1955 export ratio (33,410 t of 199,240 t, grade A) is nearer than the output ratio (A-WD-M1)
            return 0.168
        return min(1.0, tea_share(tw, a, b))
    if good == "natural rubber":
        return twin_share(tw, "rubber_kl_share_of_india_pct", max(a, 1956), b)
    if good in ("coconut oil", "copra"):
        return twin_share(tw, "coconut_kl_share_of_india_pct", max(a, 1956), b)
    return float("nan")


def main() -> None:
    sh = pd.read_csv(OUT / "export_shares.csv")
    sh = sh[sh.element == "value"]
    tw = pd.read_csv(TWIN, keep_default_na=False)
    tw["value"] = pd.to_numeric(tw["value"], errors="coerce")
    tw["year"] = pd.to_numeric(tw["year"], errors="coerce")
    tw = tw[tw.area.isin(["KL", "IN"])]
    rows = []
    for r in sh.itertuples():
        a, b = next((x, y) for x, y, l in PERIODS if l == r.period)
        ws = float(r.share)
        note = ""
        if r.good == "coir (raw)" and b < 2000:
            ws, note = 0.50, "world share of coir yarn and mats not in FAOSTAT: assumed 0.50 (A-WD-M3, weak)"
        ks = kerala_share_of_india(tw, r.good, a, b)
        rows.append(dict(good=r.good, period=r.period, india_world_share=round(ws, 5), kerala_share_of_india=round(ks, 4), kerala_world_share=round(ws * ks, 5),
                         over_line=bool(ws * ks >= LINE), note=note))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "kerala_export_shares.csv", index=False)
    print(out.pivot(index="good", columns="period", values="kerala_world_share")[[l for _, _, l in PERIODS]].round(3).to_string())
    print(out.groupby("good").over_line.any().to_string())

    z = zipfile.ZipFile(RAW)
    parts = []
    for ch in pd.read_csv(z.open("Trade_CropsLivestock_E_All_Data_NOFLAG.csv"), encoding="latin1", chunksize=200_000):
        ch = ch[ch["Item Code"].isin(ITEMS) & ch["Element Code"].isin([5910, 5922]) & (ch["Area Code"] < 5000)]
        if len(ch):
            parts.append(ch)
    d = pd.concat(parts)
    yc = [c for c in d.columns if c.startswith("Y") and c[1:].isdigit()]
    lg = d.melt(id_vars=["Area", "Area Code", "Item Code", "Element Code"], value_vars=yc, var_name="y", value_name="v").dropna(subset=["v"])
    lg["year"] = lg.y.str[1:].astype(int)
    lg["good"] = lg["Item Code"].map(ITEMS)
    lg["el"] = lg["Element Code"].map({5910: "qty", 5922: "val"})
    wy = lg.pivot_table(index=["good", "year"], columns="el", values="v", aggfunc="sum").reset_index().rename(columns={"qty": "world_qty_t", "val": "world_value_kusd"})
    iy = lg[lg["Area Code"] == 100].pivot_table(index=["good", "year"], columns="el", values="v", aggfunc="sum").reset_index().rename(columns={"qty": "india_qty_t", "val": "india_value_kusd"})
    wy = wy.merge(iy, on=["good", "year"], how="left")
    wy.to_csv(OUT / "world_export_year.csv", index=False)
    # V4 shocks: per good, the exporter (not India) whose export quantity moved most, as a share of the world total of the year before, in one year
    q = lg[lg.el == "qty"].pivot_table(index=["good", "Area", "year"], values="v", aggfunc="sum").reset_index()
    sk = []
    for g, gg in q.groupby("good"):
        w = gg.groupby("year").v.sum()
        gg = gg[gg.Area != "India"].sort_values(["Area", "year"]).copy()
        gg["prev"] = gg.groupby("Area").v.shift(1)
        gg["prev_year"] = gg.groupby("Area").year.shift(1)
        gg = gg[(gg.year - gg.prev_year == 1) & gg.year.between(1965, 2022)]
        gg["wprev"] = gg.year.map(lambda y: w.get(y - 1, np.nan))
        gg["dshare"] = (gg.v - gg.prev) / gg.wprev
        for sgn, name in ((1, "supply rise"), (-1, "supply fall")):
            c = gg.loc[(gg.dshare * sgn).idxmax()]
            sk.append(dict(good=g, kind=name, exporter=c.Area, year=int(c.year), exporter_qty_prev_t=float(c.prev), exporter_qty_t=float(c.v), world_qty_prev_t=float(c.wprev), dshare=float(c.dshare)))
    pd.DataFrame(sk).to_csv(OUT / "v4_shocks.csv", index=False)
    print(pd.DataFrame(sk).round(3).to_string())


if __name__ == "__main__":
    main()
