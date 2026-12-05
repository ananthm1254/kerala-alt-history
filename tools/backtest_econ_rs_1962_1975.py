"""Milestone 9C: the 1962-75 historical observer backtest of econ_rs.mode 2 (the Rust engine as Core v3's economy).

168 months, 1962-01 to 1975-12, neutral domestic policy (no steer; Core v3's own dated levers), politics, the legislature and
government on, on Core v3's historical boundary drivers: the IMD monsoon (world_boundary's weather year = the calendar year), the
recorded world prices (world.recorded_prices 1, mirrored to world.recorded_prices_on: Pink Sheet rubber, tea, coffee, coconut oil,
rice, and crude oil / refined fuels from sim/data/manual/world_oil_1960_1980.csv), the Food Zone and universal rationing of
1964-11 (ration.coverage 1.5, rice.allotment, ration.wheat_allot), the 4.25 oz cut of 1966-01, India's devaluation of 1966-06
(india.rupee 0.6347), aid (aid.scale) and the RBI-style monetary steps. Compared with collab/core-v3/BENCHMARKS-1955-1970.md.

    python tools/backtest_econ_rs_1962_1975.py [--out rust/kerala_econ/BACKTEST_1962_1975.md] [--months 168]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))
PYMODULE = ROOT / "rust" / "kerala_econ" / "target" / "pymodule"
if PYMODULE.is_dir():
    sys.path.append(str(PYMODULE))
from kerala_sim.core_v3 import econ_rs_core  # noqa: E402
from kerala_sim.core_v3.levers import Levers  # noqa: E402
from kerala_sim.core_v3.tick import build  # noqa: E402

# Benchmarks (collab/core-v3/BENCHMARKS-1955-1970.md; fiscal or agricultural years, July-June for CPI-AL, April-March otherwise).
CPI_AL = {"1964-65": 132.0, "1965-66": 150.0, "1966-67": 161.0, "1967-68": 172.0, "1969-70": 202.0}       # 1960-61 = 100
POVERTY = {"1963-64": 0.528, "1964-65": 0.607, "1965-66": 0.707}                         # Ahluwalia, rural
NSDP_PC_CONST = {"1960-61": 259.0, "1964-65": 290.68}                                                       # Rs, 1960-61 prices


def fy_mean(rows: list, key: str, fy: str, start_month: int = 4) -> float:
    y0 = int(fy[:4])
    sel = [r[key] for r in rows if (int(r["label"][:4]) == y0 and int(r["label"][5:7]) >= start_month)
           or (int(r["label"][:4]) == y0 + 1 and int(r["label"][5:7]) < start_month)]
    return float(np.mean(sel)) if len(sel) >= 6 else float("nan")


def run(months: int) -> tuple[list, dict, float]:
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    raw = []
    orig = econ_rs_core._write

    def keep(s, eng, out):
        raw.append(out)
        orig(s, eng, out)
    econ_rs_core._write = keep
    rows = []
    t0 = time.perf_counter()
    try:
        for _ in range(months):
            r = sim.step()
            o = raw[-1]
            cat = sim._econ_rs_cache.cat
            goods = list(cat["goods"])
            rice = goods.index("paddy_rice")
            oil = goods.index("crude_oil")
            fuel = goods.index("refined_fuels")
            pop = float(sim.state.cells.persons.sum())
            rows.append({
                "label": r["label"], "real_gdp": float(o["real_gdp"]), "nominal_gdp": float(o["nominal_gdp"]), "cpi": float(o["cpi"]),
                "rice_price": float(o["good_prices"][rice]), "oil_world": float(o["world_price"][oil]), "fuel_price": float(o["good_prices"][fuel]),
                "poverty": float(o["poverty_headcount"]), "unemp": float(o["unemp_total"]), "cover": float(o["reserve_cover_months"]),
                "fx": float(o["fx_rate"]), "gov_nl": float(o["fiscal_balance"]), "revenue": float(o["fiscal_revenue"]),
                "exports": float(o["export_value"]), "imports": float(o["import_value"]), "pop": pop, "rain": float(sim.m.get("rain_ratio") or 1.0),
                "bank_rate": float(o["bank_rate"]), "ledger": float(o["ledger_max_row_err"]), "hh3": float(o["hh_reconciliation_err"]),
                "rounding": float(o["cum_hh_rounding_adj"]), "halts": [k for k, v in o["halt_flags"].items() if v],
                "inkind": float(o.get("gov_inkind_paid", 0.0)),
            })
    finally:
        econ_rs_core._write = orig
    return rows, dict(sim.state.hist.get("econ_rs_unmapped", {})), time.perf_counter() - t0


def report(rows: list, unmapped: dict, secs: float) -> str:
    L = []
    years = sorted({r["label"][:4] for r in rows})
    ann = {}
    for y in years:
        seg = [r for r in rows if r["label"][:4] == y]
        ann[y] = {k: float(np.mean([r[k] for r in seg])) for k in ("real_gdp", "cpi", "rice_price", "oil_world", "fuel_price", "poverty", "unemp",
                                                                   "cover", "fx", "gov_nl", "revenue", "exports", "imports", "pop", "rain", "bank_rate")}
        ann[y]["halts"] = sorted({h for r in seg for h in r["halts"]})
        ann[y]["ledger"] = max(r["ledger"] for r in seg)
        ann[y]["hh3"] = max(r["hh3"] for r in seg)
    y0 = years[0]
    L += ["## 1. Annual means (econ_rs.mode 2, 1962-75, neutral policy, historical drivers)", "",
          f"Run: {len(rows)} months in {secs:.0f} s. Unmapped economic levers: {sorted(unmapped) or 'none'}. Worst month: RS-ledger "
          f"{max(r['ledger'] for r in rows):.1e}, RS-HH-3 {max(r['hh3'] for r in rows):.1e}, rounding put back {max(abs(r['rounding']) for r in rows):.1e}.", "",
          "| Year | Rain | Real GDP growth | Real GDP / head (1962 = 100) | CPI (1961-12 = 1) | CPI change | Rice price (1962 = 100) | Crude (world, 1972 = 100) | Fuel price (1962 = 100) | Poverty | Unemp | Cover (mo) | FX (1961 = 1) | Bank rate | gov_nl | Exports | Imports | Halts |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    prev = None
    for y in years:
        a = ann[y]
        pc = a["real_gdp"] / a["pop"] / (ann[y0]["real_gdp"] / ann[y0]["pop"]) * 100
        g = f"{a['real_gdp'] / prev['real_gdp'] - 1:+.1%}" if prev else "-"
        c = f"{a['cpi'] / prev['cpi'] - 1:+.1%}" if prev else "-"
        L.append(f"| {y} | {a['rain']:.2f} | {g} | {pc:.1f} | {a['cpi']:.3f} | {c} | {a['rice_price'] / ann[y0]['rice_price'] * 100:.0f} | "
                 f"{a['oil_world'] / ann.get('1972', ann[y0])['oil_world'] * 100:.0f} | {a['fuel_price'] / ann[y0]['fuel_price'] * 100:.0f} | {a['poverty']:.3f} | {a['unemp']:.1%} | {a['cover']:.1f} | "
                 f"{a['fx']:.3f} | {a['bank_rate']:.3f} | {a['gov_nl']:.0f} | {a['exports']:.0f} | {a['imports']:.0f} | {', '.join(a['halts']) or '-'} |")
        prev = a
    # Benchmarks.
    L += ["", "## 2. Against the record (collab/core-v3/BENCHMARKS-1955-1970.md)", "",
          "| Series | Record | Simulated | Note |", "|---|---|---|---|"]
    b = CPI_AL["1964-65"]
    for fy in ("1965-66", "1966-67", "1967-68", "1969-70"):
        rec = CPI_AL[fy] / b
        sim_ = fy_mean(rows, "cpi", fy, 7) / fy_mean(rows, "cpi", "1964-65", 7)
        L.append(f"| Kerala CPI-AL, {fy} over 1964-65 | {rec:.3f} | {sim_:.3f} | agricultural years (July-June) |")
    sim_ = fy_mean(rows, "cpi", "1964-65", 7) / float(np.mean([r["cpi"] for r in rows if r["label"] <= "1962-06"]))
    L.append(f"| Kerala CPI-AL, 1964-65 over 1960-61 | {132 / 100:.3f} | {sim_:.3f} (over the first half of 1962) | the record includes 1961-62 |")
    for fy, rec in POVERTY.items():
        L.append(f"| Rural poverty (Ahluwalia), {fy} | {rec:.1%} | {fy_mean(rows, 'poverty', fy):.1%} | the engine's headcount is all-Kerala, calibrated to v3's 1962-63 mean |")
    pc = lambda fy: fy_mean(rows, "real_gdp", fy) / fy_mean(rows, "pop", fy)
    L.append(f"| Real NSDP a head, 1964-65 over 1960-61 | {NSDP_PC_CONST['1964-65'] / NSDP_PC_CONST['1960-61']:.3f} | "
             f"{pc('1964-65') / (float(np.mean([r['real_gdp'] / r['pop'] for r in rows[:6]]))):.3f} (over the first half of 1962) | |")
    rp = lambda fy: fy_mean(rows, "rice_price", fy, 7)
    L.append(f"| Rice price, 1965-66 over 1962-63 | rise (Food Zone, failed 1965 crop: the CPI-AL food index) | {rp('1965-66') / rp('1962-63'):.3f} | |")
    L.append(f"| Reserve cover, 1965-66 (India) | 2.54 months (India, for shape) | {fy_mean(rows, 'cover', '1965-66'):.1f} months | Kerala's reserves are its own |")
    L.append(f"| CPI, 1974 over 1972 | India's 1973-74 double-digit inflation (no Kerala series in the repo) | {ann['1974']['cpi'] / ann['1972']['cpi']:.3f} | |" if "1974" in ann else "")
    L.append(f"| Import bill, 1974 over 1972 | oil shock | {ann['1974']['imports'] / ann['1972']['imports']:.3f} | |" if "1974" in ann else "")
    return "\n".join(x for x in L if x)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--months", type=int, default=168)
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--from-json", default=None, help="re-report a saved run (no unmapped list)")
    a = ap.parse_args()
    if a.from_json:
        rows, unmapped, secs = json.loads(Path(a.from_json).read_text()), {}, float("nan")
    else:
        rows, unmapped, secs = run(a.months)
    text = report(rows, unmapped, secs)
    print(text)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
