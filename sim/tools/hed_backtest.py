"""Backtest of the health and education cores (collab/core-v3/HEALTH-EDUCATION.md): run N months from a cut (both on by default), print the yearly path
against Hydrogen round 8 (1A vital rates, 2A literacy, 2B enrolment and teachers, 1C beds and PHCs). the real 1961-71 drivers (family planning outlay, campaign efforts, the 1969 fee abolition) are the default dated levers (V3-206);
`--flat` holds them at the 1961 levels to separate driver error from mechanism error.
Usage (from sim/, PYTHONPATH=.): python tools/hed_backtest.py [months] [cut] [--flat] [--off]"""
import sys

import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state

REAL = {1962: (93, 36.9, 16.1), 1965: (74, 37.1, 12.2), 1970: (58, 31.6, 9.2), 1971: (58, 31.1, 9.0), 1975: (54, 28.0, 8.4)}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    months = int(args[0]) if args else 120
    cut = args[1] if len(args) > 1 else "1961-12"
    lv = Levers.load()
    if "--off" in sys.argv:                                                      # both cores are on by default (user, 2026-11-22)
        lv.set("health.on", 0, cut)
        lv.set("education.on", 0, cut)
    if "--real" in sys.argv:                                                     # V3-206: the real paths are now the default levers, so --real changes nothing
        print("--real is a no-op: the real family-planning and campaign paths are the default levers (V3-206); use --flat for the 1961 levels")
    if "--flat" in sys.argv:                                                     # the 1961 levels (the driver-against-mechanism split)
        for k in ("health.fp_index", "health.campaign"):
            lv.t[k]["changes"] = []
    sim = build(levers=lv, state=load_state(cut), cut=cut) if cut != "1961-12" else build(levers=lv, state=load_state())
    rows = []
    for i in range(months):
        r = sim.step()
        if r["label"][5:7] == "12":
            h, e = sim.m["health"], sim.m["education"]
            rows.append((r["label"][:4], h["imr"], h["cbr"], h["cdr"], h["e0_m"], h["e0_f"], e["lit5"], e["lit5_f"], e["lit7"], e["ger"]["lp"]["f"], e["ger"]["up"]["f"], e["ger"]["hs"]["f"],
                         sum(e["teachers"].values()) / sim.education.scale, h["beds"] / sim.health.scale, h["phc"] / sim.health.scale, h["water"], e["u"]["q2"], r["gdp"]))
    print("year  IMR  CBR  CDR  e0m  e0f  lit5 lit5f lit7 GERlp GERup GERhs T(k,real) beds PHC water u_q2 gdp")
    for x in rows:
        print(x[0], " ".join(f"{v:.1f}" if abs(v) >= 10 else f"{v:.3f}" for v in x[1:]))
    chk = max(abs(v) for rec in sim.history for k, v in rec["checks"].items() if isinstance(v, float) and k != "negative")
    print("worst ledger check", chk)


if __name__ == "__main__":
    main()
