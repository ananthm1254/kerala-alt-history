"""Milestone 9C: the ten-year (1962-71) neutral econ_rs.mode 2 run, annual means, with the D-171 alignment on (the default) and off,
and the economic levers left unmapped under econ_rs.strict 1.

    python tools/trace_mode2_10y.py [--years 10] [--variants on,off] [--out PATH]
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


def run(align: int, years: int, strict: int = 1) -> tuple[list, dict, float]:
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    lv.set("econ_rs.strict", strict, "1962-01")
    lv.set("econ_rs.align.on", align, "1962-01")
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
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
    for v in a.variants.split(","):
        rows, unmapped, secs = run(1 if v == "on" else 0, a.years)
        lines += [f"## econ_rs.align.on = {1 if v == 'on' else 0} ({secs:.0f} s; econ_rs.strict 1, unmapped levers: {sorted(unmapped) or 'none'})", ""]
        lines += table(annual(rows)) + [""]
        print("\n".join(lines[-14:]), flush=True)
    if a.out:
        Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
