"""Backtest of engines/macro.py (2026-10-19): the real-world path.

With real Travancore + Cochin + Malabar population growth, a real-like literacy path (Travancore/Cochin census
literacy, Malabar lower), no modernisation programme (M = 0), no electrification and 1% modern investment, R should
stay near 1: Kerala's income per head was close to India's average in the early 1950s (prior knowledge, weak).
Writes figures to stdout; no parameters are fitted (all are literature values, A-MA*)."""
import numpy as np

from kerala_sim import data
from kerala_sim.engines import macro

p = macro.MacroParams()
# real literacy, both sexes, Kerala-wide weighted (Travancore 1921 38.0/17.3 [S]; 1941 ~47% [P]; Malabar lower) [P]
LIT = {1888: 0.12, 1901: 0.14, 1911: 0.17, 1921: 0.24, 1931: 0.27, 1941: 0.40, 1947: 0.44}
units = ("travancore", "cochin", "malabar")
pops = {y: sum(data.interpolate_census(u, [y])[0] for u in units) for y in range(1888, 1948)}
st = macro.init_state(1888, pops[1888], LIT[1888], 1.0, p)
rows = []
for y in range(1888, 1948):
    lit = float(np.interp(y, list(LIT), list(LIT.values())))
    rows.append(macro.step(st, p, pops[y], lit, 0.0, 0.0, 0.005, macro.export_tot(y)))
for r in rows:
    if r["year"] % 5 == 0 or r["year"] in (1888, 1931, 1947):
        print(f"{r['year']}: R {r['R']:.3f}  k_rel {r['k_rel']:.3f}  school {r['school_term']:+.3f}  land {r['land']:+.3f}  tot {r['tot_term']:+.3f}")
