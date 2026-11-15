"""Hypothetical recount: how far the 1951 seat map has drifted from the people, and what a fresh delimitation on a given
population would do (an analysis; nothing here changes canon or the World).

Scenarios (taluk population vectors, 76 taluks of data/politics/geography/taluks_base.csv):
  sim:YYYY        the World's demography.N at 1 January of YYYY+1 (the approved or steering run's world state), all ages
  real:1951|1961  the real Census taluk populations (research/real/census-taluks-1951-1961.csv), as *shares inside each
                  division*, scaled to the World's division totals of `--scale-to` (default: the sim year given, else 1957)
  csv:PATH        any CSV with taluk_id,pop

For each scenario it reports
  1. Malapportionment of the sitting 160 seats: each seat's people = F @ taluk pop (F from politics/rolls.pieces),
     deviation from the quota, the worst seats, by division and district.
  2. A fresh delimitation (geography.delimit, Sainte-Lague to (division, district) units, the cake-cut inside units),
     twice: divisions free, and divisions held at their present seats.
  3. Taluk -> seats: seats (fractional, people-weighted) per taluk now and after, and the gainers and losers.

Usage:  python tools/recount.py sim:1956 real:1951 real:1961 [--out ../research/recount] [--md]
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kerala_sim import paths                                  # noqa: E402
from kerala_sim.politics import geography, rolls              # noqa: E402
from kerala_sim.world import crosswalk                        # noqa: E402

DISTRICT = {569: "Udupi", 575: "Dakshina Kannada", 588: "Kasaragod", 589: "Kannur", 590: "Wayanad", 591: "Kozhikode",
            592: "Malappuram", 593: "Palakkad", 594: "Thrissur", 595: "Ernakulam", 596: "Idukki", 597: "Kottayam",
            598: "Alappuzha", 599: "Pathanamthitta", 600: "Kollam", 601: "Thiruvananthapuram", 628: "Shenkottai",
            629: "Kanyakumari"}
REAL_CSV = ROOT.parent / "research" / "real" / "census-taluks-1951-1961.csv"


def approved_world(year: int) -> Path:
    for p in sorted(paths.RUNS.glob(f"world-{year}-01_{year}-12-steer-s{year}")):
        w = p / "world_approved"
        return w if w.is_dir() else p / "world"
    raise FileNotFoundError(f"no steering run for {year}")


def load_seats(world: Path) -> pd.DataFrame:
    s = pd.read_csv(world / "politics" / "seats.csv", dtype={"taluks": str}, keep_default_na=False)
    for c in s.columns:
        if c not in ("name", "division", "taluks", "taluk_main", "other_language", "reserved"):
            s[c] = pd.to_numeric(s[c])
    return s


def sim_taluk_pop(world: Path, tids: list[str]) -> np.ndarray:
    N = np.load(world / "demography" / "demography_N.npz")["N"]
    slots = {int(k): v for k, v in crosswalk.taluk_slots(1949).items()}
    tot = N.sum(axis=(1, 2, 3, 4))
    return np.array([tot[slots[int(t)]] for t in tids])


def scaled_real(year: str, m: geography.Map, div_tot: dict) -> np.ndarray:
    r = pd.read_csv(REAL_CSV, dtype={"taluk_id": str}).set_index("taluk_id")
    t = m.taluks.reset_index(drop=True)
    p = np.array([float(r.loc[str(k), f"pop{year}"]) for k in t.taluk_id])
    out = np.zeros_like(p)
    for d in t.division.unique():
        mk = (t.division == d).to_numpy()
        out[mk] = p[mk] / p[mk].sum() * div_tot[d]
    return out


def delimit_on(m: geography.Map, tpop: np.ndarray, year: int, div_seats: dict | None) -> pd.DataFrame:
    mm = copy.deepcopy(m)
    t = mm.taluks.reset_index(drop=True)
    div_pop = {}
    for d in t.division.unique():
        mk = (t.division == d).to_numpy()
        div_pop[d] = float(tpop[mk].sum())
        t.loc[mk, "weight"] = tpop[mk] / tpop[mk].sum()
    mm.taluks = t
    return geography.delimit(mm, div_pop, seed=year, div_seats=div_seats,
                             urban_factor=float(np.interp(year, [1947, 1961], [0.30, 0.35])))


def seats_per_taluk(seats: pd.DataFrame, m: geography.Map) -> tuple[np.ndarray, list[str]]:
    F, tids, resid = rolls.pieces(seats, m)
    assert resid < 1e-6, resid
    # seat s holds F[s,t] of taluk t's people; seat s's share of itself drawn from t = F[s,t]*pop_t / seatpop_s
    pop_t = np.array([seats.groupby("division").population.sum()[d] * w for d, w in zip(m.taluks.division, m.taluks.weight)])
    contrib = F * pop_t[None, :]
    frac = contrib / contrib.sum(axis=1, keepdims=True)              # (S, T): share of seat s's people in taluk t
    return frac.sum(axis=0), tids                                      # fractional seats per taluk


def analyse(label: str, tpop: np.ndarray, seats: pd.DataFrame, m: geography.Map, year: int) -> dict:
    t = m.taluks.reset_index(drop=True)
    F, tids, _ = rolls.pieces(seats, m)
    seat_pop = F @ tpop
    q = seat_pop.sum() / len(seats)
    dev = seat_pop / q - 1
    now_spt, _ = seats_per_taluk(seats, m)
    free = delimit_on(m, tpop, year, None)
    held = delimit_on(m, tpop, year, seats.division.value_counts().to_dict())
    free_spt, _ = seats_per_taluk(free, delimit_map(m, tpop))
    tal = pd.DataFrame({"taluk_id": tids, "taluk": t.taluk, "district": [DISTRICT[int(x)] for x in t.district_2011],
                        "division": t.division, "pop": tpop.round(), "seats_now": now_spt.round(2),
                        "seats_fair": (tpop / q).round(2), "seats_redrawn": free_spt.round(2)})
    tal["change"] = (tal.seats_redrawn - tal.seats_now).round(2)
    by = lambda col: tal.groupby(col)[["pop", "seats_now", "seats_fair", "seats_redrawn"]].sum().round(2)
    st = pd.DataFrame({"seat": seats.name, "division": seats.division, "pop": seat_pop.round(), "dev": dev.round(3)})
    return {"label": label, "year": year, "quota": q, "total": float(tpop.sum()),
            "dev_abs_mean": float(np.abs(dev).mean()), "over_25": int((np.abs(dev) > 0.25).sum()),
            "over_10": int((np.abs(dev) > 0.10).sum()),
            "worst": st.reindex(st.dev.abs().sort_values(ascending=False).index).head(12),
            "divisions": by("division"), "districts": by("district"), "taluks": tal,
            "div_free": free.division.value_counts().to_dict(), "div_held": held.division.value_counts().to_dict(),
            "free": free, "held": held}


def delimit_map(m: geography.Map, tpop: np.ndarray) -> geography.Map:
    mm = copy.deepcopy(m)
    t = mm.taluks.reset_index(drop=True)
    for d in t.division.unique():
        mk = (t.division == d).to_numpy()
        t.loc[mk, "weight"] = tpop[mk] / tpop[mk].sum()
    mm.taluks = t
    return mm


def _tbl(df: pd.DataFrame, index: bool = True) -> str:
    d = df.reset_index() if index else df
    fmt = lambda v: f"{v:,.0f}" if isinstance(v, (float, np.floating)) and abs(v) >= 1000 else str(v)
    rows = ["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * len(d.columns)]
    rows += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in d.itertuples(index=False)]
    return "\n".join(rows)


def to_md(r: dict) -> str:
    L = [f"## {r['label']}", "",
         f"People {r['total'] / 1e6:.2f} M; quota {r['quota']:,.0f} a seat. Sitting seats: mean deviation {r['dev_abs_mean']:.1%}, "
         f"{r['over_10']} seats beyond ±10%, {r['over_25']} beyond ±25%.", "",
         f"Fresh delimitation, divisions free: {r['div_free']}; held: {r['div_held']}.", "",
         "### By division", "", _tbl(r["divisions"]), "", "### By district", "", _tbl(r["districts"]), "",
         "### Worst-apportioned sitting seats", "", _tbl(r["worst"], False), "",
         "### Taluks: biggest changes on a redraw (divisions free)", "",
         _tbl(r["taluks"].reindex(r["taluks"].change.abs().sort_values(ascending=False).index).head(20), False), ""]
    return "\n".join(L)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios", nargs="+")
    ap.add_argument("--seats-from", type=int, default=1956, help="the World whose sitting seat map is analysed")
    ap.add_argument("--scale-to", type=int, default=1956, help="real scenarios: World year whose division totals they take")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    world = approved_world(a.seats_from)
    seats = load_seats(world)
    m = geography.at(a.seats_from)
    tids = [str(x) for x in m.taluks.taluk_id]
    scale_pop = sim_taluk_pop(approved_world(a.scale_to), tids)
    div_tot = pd.Series(scale_pop).groupby(m.taluks.division.reset_index(drop=True)).sum().to_dict()
    out = []
    for sc in a.scenarios:
        kind, _, arg = sc.partition(":")
        if kind == "sim":
            y = int(arg)
            tp, label, yr = sim_taluk_pop(approved_world(y), tids), f"Simulated population, 1 January {y + 1}", y + 1
        elif kind == "real":
            tp = scaled_real(arg, m, div_tot)
            label, yr = f"Real {arg} Census taluk shares on the World's division totals of 1 January {a.scale_to + 1}", int(arg)
        else:
            c = pd.read_csv(arg, dtype={"taluk_id": str}).set_index("taluk_id")
            tp, label, yr = np.array([float(c.loc[t, "pop"]) for t in tids]), f"Population from {arg}", a.scale_to + 1
        out.append(analyse(label, tp, seats, m, yr))
    md = "\n\n".join(to_md(r) for r in out)
    if a.out:
        o = Path(a.out)
        o.mkdir(parents=True, exist_ok=True)
        for r in out:
            tag = r["label"].split(",")[0].replace(" ", "_").lower()[:40]
            r["taluks"].to_csv(o / f"taluks_{r['year']}_{tag}.csv", index=False)
            r["free"].to_csv(o / f"seats_free_{r['year']}_{tag}.csv", index=False)
        (o / "recount.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
