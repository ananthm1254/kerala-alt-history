"""Milestone 9C: the ten-year (1962-71) neutral econ_rs.mode 2 run, annual means, with the D-171 alignment on (the default) and off,
and the economic levers left unmapped under econ_rs.strict 1.

Milestone 9D: the ablation of the 1964 fall and the stagnation, each variant the aligned run with one cause taken out:
  rain    : the 1964 weather year replaced by the 1901-60 year nearest the normal (rain and the crop indices)
  money   : bank.slr, bank.crr, rbk.bank_rate and credit.rate_ceiling held at their 1961-12 values (no 1963-65 tightening)
  labour  : the labour and payroll feeds off (econ_rs.feed.labour, econ_rs.feed.payroll 0: the engine's own labour market and payroll)
  prices  : recorded world prices off (world.recorded_prices 0) and remittances growing 5% a year in foreign currency (remit.growth 0.05)
  all     : the four together

    python tools/trace_mode2_10y.py [--years 10] [--variants on,off | ablate | on,rain,money,labour,prices,all] [--out PATH]
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))
PYMODULE = ROOT / "rust" / "kerala_econ" / "target" / "pymodule"
if PYMODULE.is_dir():
    sys.path.append(str(PYMODULE))
from kerala_sim.core_v3.levers import Levers  # noqa: E402
from kerala_sim.core_v3.tick import build  # noqa: E402


def _approval(a) -> float:
    if isinstance(a, dict):
        a = [v for v in a.values() if isinstance(v, (int, float))]
    try:
        return float(np.mean(a))
    except (TypeError, ValueError):
        return float("nan")


ABLATIONS = ("rain", "money", "labour", "prices")


def _freeze(lv, name: str, cut: str = "1961-12") -> None:
    """Drops a lever's dated changes after the cutover (it holds its 1961-12 value)."""
    if name in lv.t:
        lv.t[name]["changes"] = [c for c in lv.t[name].get("changes", []) if c["from"] <= cut]


def _normal_weather_year() -> int:
    from kerala_sim.core_v3 import kits
    y0, rain, normal = kits.rain_arrays()
    dev = np.abs(np.asarray(rain, float).sum(axis=1) / np.asarray(normal, float).sum() - 1.0)
    return int(y0 + int(np.argmin(dev)))


def run(align: int, years: int, strict: int = 1, ablate: tuple = ()) -> tuple[list, dict, float]:
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    lv.set("econ_rs.strict", strict, "1962-01")
    lv.set("econ_rs.align.on", align, "1962-01")
    if "money" in ablate:
        for k in ("bank.slr", "bank.crr", "rbk.bank_rate", "credit.rate_ceiling"):
            _freeze(lv, k)
    if "labour" in ablate:
        lv.set("econ_rs.feed.labour", 0, "1962-01")
        lv.set("econ_rs.feed.payroll", 0, "1962-01")
    if "prices" in ablate:
        _freeze(lv, "world.recorded_prices")
        lv.set("world.recorded_prices", 0, "1962-01")
        lv.set("remit.growth", 0.05, "1962-01")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    if "rain" in ablate:
        wb = sim.world
        wb.weather_year(sim, 1964)
        sim.state.cal["weather_year"][1964] = _normal_weather_year()
    t0 = time.perf_counter()
    rows = []
    for _ in range(12 * years):
        r = sim.step()
        rec = sim.m["econ_rs_rec"]
        rows.append({"label": r["label"], "real_gdp": float(rec["real_gdp"]), "cpi": float(rec["cpi"]), "unemp": float(r["unemployment"]),
                     "cover": float(r["cover"]), "poverty": float(r["poverty"]), "gov_nl": float(r["gov_nl"]), "approval": _approval(r.get("approval")),
                     "invest": float(rec["investment"]), "ledger": float(r["checks"]["RS-ledger"]), "hh3": float(r["checks"]["RS-HH-3"])})
    return rows, dict(sim.state.hist.get("econ_rs_unmapped", {})), time.perf_counter() - t0


def annual(rows: list) -> list:
    out = []
    for y in sorted({r["label"][:4] for r in rows}):
        seg = [r for r in rows if r["label"][:4] == y]
        out.append({"year": y, **{k: float(np.mean([r[k] for r in seg])) for k in ("real_gdp", "cpi", "unemp", "cover", "poverty", "gov_nl", "approval", "invest")},
                    "ledger": max(r["ledger"] for r in seg), "hh3": max(r["hh3"] for r in seg)})
    g0 = out[0]["real_gdp"]
    for a in out:
        a["gdp_idx"] = a["real_gdp"] / g0
    return out


def table(ann: list) -> list[str]:
    lines = ["| Year | Real GDP (yr 1 = 1) | CPI (1961-12 = 1) | Unemp | Cover (mo) | Poverty | gov_nl | Investment | Approval | max ledger | max HH-3 |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for a in ann:
        lines.append(f"| {a['year']} | {a['gdp_idx']:.3f} | {a['cpi']:.3f} | {a['unemp']:.1%} | {a['cover']:.1f} | {a['poverty']:.3f} | {a['gov_nl']:.0f} | "
                     f"{a['invest']:.0f} | {a['approval']:.3f} | {a['ledger']:.1e} | {a['hh3']:.1e} |")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", type=int, default=10)
    ap.add_argument("--variants", default="on,off")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    lines = []
    variants = ["on", *ABLATIONS, "all"] if a.variants == "ablate" else a.variants.split(",")
    summary = []
    for v in variants:
        ab = ABLATIONS if v == "all" else ((v,) if v in ABLATIONS else ())
        rows, unmapped, secs = run(0 if v == "off" else 1, a.years, ablate=ab)
        name = f"econ_rs.align.on = {0 if v == 'off' else 1}" + (f", without {v}" if ab else "")
        lines += [f"## {name} ({secs:.0f} s; econ_rs.strict 1, unmapped levers: {sorted(unmapped) or 'none'})", ""]
        ann = annual(rows)
        lines += table(ann) + [""]
        g = {x["year"]: x["real_gdp"] for x in ann}
        summary.append((v, g.get("1964", np.nan) / g.get("1963", np.nan) - 1.0, ann[-1]["gdp_idx"], ann[-1]["unemp"], ann[-1]["poverty"],
                        ann[-1]["invest"] / ann[0]["invest"]))
        print("\n".join(lines[-14:]), flush=True)
    lines += ["## Summary", "", "| Variant | 1964 real GDP growth | Real GDP, last year / 1962 | Unemp, last year | Poverty, last year | Investment, last / first |",
              "|---|---:|---:|---:|---:|---:|"]
    lines += [f"| {v} | {g64:+.1%} | {gi:.3f} | {u:.1%} | {pv:.3f} | {iv:.2f} |" for v, g64, gi, u, pv, iv in summary]
    print("\n".join(lines[-len(summary) - 3:]), flush=True)
    if a.out:
        Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
