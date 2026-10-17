"""Backtest/calibration of the society engine's literacy block on REAL Travancore (2026-10-17).

Targets (research/society-calibration.md): female 1875 ~0.5%; Ezhava (avarna) male ~3% (1875) and 12.1% (1891);
1901 male ~21%, female ~3.1%; 1921 male 38%, female 17.3%; savarna male 1901 ~45% (weak: Nairs and Brahmins
together; Namboothiri males were 66%).

The real schooling path is not known as a series, so it is entered as a stylised ASSUMPTION (A-S17, below): state
and mission school places per school-age child, girls' access, and caste openness of state schools, each moving
linearly between dated points taken from the real history (1817 rescript, 1860s vernacular schools, grant-in-aid
1866, 1890s code, Ezhava admission c. 1890s-1910s). The fit then finds T and the traditional schooling rates.
This is a WEAK calibration: about 8 targets, several of them [B]/[C] quality.

Run from sim/:  PYTHONPATH=. python3 backtests/bt_society.py   (writes params/society.yaml)
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import least_squares

from kerala_sim import params
from kerala_sim.engines import society as so

SHARES_1881 = {"savarna": 0.23, "avarna": 0.38, "bonded": 0.12, "christian": 0.21, "muslim": 0.06}   # A-S1 (1875/81)


def lin(points: list[tuple[int, float]]):
    xs, ys = zip(*points)
    return lambda y: float(np.interp(y, xs, ys))


# A-S17: the REAL schooling path (stylised)
REAL_PATH = {
    "state": lin([(1816, 0.0), (1817, 0.01), (1860, 0.04), (1890, 0.15), (1921, 0.40)]),
    "mission": lin([(1815, 0.0), (1820, 0.005), (1860, 0.04), (1890, 0.08), (1921, 0.12)]),
    "girls": lin([(1815, 0.0), (1820, 0.05), (1870, 0.15), (1900, 0.35), (1921, 0.75)]),
    "open": {"savarna": lin([(1700, 1.0), (2000, 1.0)]), "christian": lin([(1700, 1.0), (2000, 1.0)]),
             "muslim": lin([(1700, 0.8), (2000, 0.8)]),
             "avarna": lin([(1870, 0.0), (1895, 0.5), (1921, 1.0)]),
             "bonded": lin([(1900, 0.0), (1921, 0.5)])},
}
TARGETS = [  # (year, key, value, weight)
    (1875, "female", 0.005, 1.0), (1901, "male", 0.21, 1.0), (1901, "female", 0.031, 1.0),
    (1921, "male", 0.38, 1.0), (1921, "female", 0.173, 1.0),
    (1875, ("avarna", "m"), 0.03, 0.7), (1891, ("avarna", "m"), 0.121, 0.7), (1901, ("savarna", "m"), 0.45, 0.4),
]
FIT = ["T", "sav_m", "ava_m", "chr_m", "mus_m", "sav_f", "chr_f"]
X0 = [30, 0.35, 0.03, 0.15, 0.05, 0.02, 0.005]
LB = [25, 0.1, 0.0, 0.02, 0.0, 0.005, 0.0]   # T >= 25 (all-ages literacy turns over faster than adults, but not 18); savarna women >= 0.5% (review fix)
UB = [60, 0.7, 0.10, 0.4, 0.2, 0.08, 0.05]


def make(x) -> so.SocietyParams:
    p = so.SocietyParams()
    p.T = x[0]
    p.trad_m = {"savarna": x[1], "avarna": x[2], "bonded": 0.0, "christian": x[3], "muslim": x[4]}
    p.trad_f = {"savarna": x[5], "avarna": 0.0, "bonded": 0.0, "christian": x[6], "muslim": 0.0}
    return p


def simulate(p: so.SocietyParams, path=REAL_PATH, years=range(1757, 1922)) -> dict:
    lit = so.literacy_equilibrium(p)
    out = {}
    for y in years:
        e = so.enrolment(p, path["state"](y), path["mission"](y), {s: f(y) for s, f in path["open"].items()}, path["girls"](y))
        lit = so.literacy_step(p, lit, e)
        out[y + 1] = dict(lit)
    return out


def residuals(x):
    p = make(x)
    sim = simulate(p)
    r = []
    for y, k, v, wt in TARGETS:
        got = so.literacy_rates(sim[y], SHARES_1881)[k] if isinstance(k, str) else sim[y][k]
        r.append(wt * (got - v) / max(v, 0.02))
    return r


def main():
    fit = least_squares(residuals, X0, bounds=(LB, UB))
    p = make(fit.x)
    sim = simulate(p)
    print("fitted:", dict(zip(FIT, np.round(fit.x, 4))))
    for y, k, v, _ in TARGETS:
        got = so.literacy_rates(sim[y], SHARES_1881)[k] if isinstance(k, str) else sim[y][k]
        print(f"  {y} {k}: target {v:.3f}  model {got:.3f}")
    for y in (1800, 1837, 1875, 1901, 1921):
        r = so.literacy_rates(sim[y], SHARES_1881)
        print(f"  {y}: male {r['male']:.3f} female {r['female']:.3f}")
    params.save("society", {"T": fit.x[0], **{f"trad_m_{s}": v for s, v in p.trad_m.items()},
                            **{f"trad_f_{s}": v for s, v in p.trad_f.items()}},
                meta={"fitted": "2026-10-17", "by": "backtests/bt_society.py", "quality": "weak (8 targets, [B]/[C])",
                      "rms_rel_error": float(np.sqrt(np.mean(np.square(fit.fun))))})
    return fit


if __name__ == "__main__":
    main()
