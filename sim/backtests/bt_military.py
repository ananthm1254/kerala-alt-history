"""Backtest: military engine on 17 real engagements, 1746-1803.

Leave-one-out: fit (q, F, beta) on 16 battles, predict the 17th. Compare Brier score with two
baselines: (a) always 0.5, (b) 'bigger army wins' (headcount only, logistic fitted the same way).
Acceptance: LOO Brier better than both baselines. With 17 noisy data points this engine is only a
transparent prior; that is stated, not hidden.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from kerala_sim import data
from kerala_sim.engines import military as mil


def _sides(r):
    return ({"regular": r.a_regular, "irregular": r.a_irregular, "european_led": bool(r.a_eur)},
            {"regular": r.b_regular, "irregular": r.b_irregular, "fortified": bool(r.b_fortified),
             "european_led": bool(r.b_eur)})


def _nll(x, df, headcount_only=False):
    q, F, Qe, beta = (1.0, 1.0, 1.0, x[0]) if headcount_only else x
    p = mil.MilParams(q=q, F=F, Qe=Qe, beta=beta)
    ll = 0
    for _, r in df.iterrows():
        pa = mil.p_win(*_sides(r), p)
        pa = min(max(pa, 1e-6), 1 - 1e-6)
        ll += r.a_won * np.log(pa) + (1 - r.a_won) * np.log(1 - pa)
    # weak prior keeps parameters sensible with 16 points (q~0.2, F~2, beta~1.5)
    if not headcount_only:
        ll -= ((np.log(q) - np.log(0.2)) ** 2 + (np.log(F) - np.log(2)) ** 2
               + (np.log(Qe) - np.log(2)) ** 2) / 2
    ll -= (np.log(beta) - np.log(1.5)) ** 2 / 2
    return -ll


def fit(df, headcount_only=False):
    if headcount_only:
        r = minimize(_nll, [1.0], args=(df, True), bounds=[(0.05, 10)])
        return mil.MilParams(q=1.0, F=1.0, beta=r.x[0])
    r = minimize(_nll, [0.2, 2.0, 2.0, 1.5], args=(df,),
                 bounds=[(0.01, 1.0), (1.0, 10.0), (1.0, 20.0), (0.05, 10)])
    return mil.MilParams(q=r.x[0], F=r.x[1], Qe=r.x[2], beta=r.x[3])


def _pa(r, p):
    return mil.p_win(*_sides(r), p)


def run():
    df = data.manual("battles")
    rows = []
    for i in range(len(df)):
        train = df.drop(index=i)
        r = df.iloc[i]
        pm, ph = fit(train), fit(train, headcount_only=True)
        rows.append({"battle": r.battle, "year": r.year, "a_won": r.a_won,
                     "p_model": _pa(r, pm), "p_headcount": _pa(r, ph)})
    t = pd.DataFrame(rows)
    brier = {"model (LOO)": float(((t.p_model - t.a_won) ** 2).mean()),
             "bigger army wins (LOO)": float(((t.p_headcount - t.a_won) ** 2).mean()),
             "coin flip": 0.25 if True else None}
    full = fit(df)
    verdict = "PASS" if brier["model (LOO)"] < min(brier["bigger army wins (LOO)"], 0.25) else "FAIL"
    return {"loo": t.round(3), "brier": {k: round(v, 3) for k, v in brier.items()},
            "params": {"q": round(full.q, 3), "F": round(full.F, 2), "Qe": round(full.Qe, 2),
                       "beta": round(full.beta, 2)},
            "verdict": verdict}


if __name__ == "__main__":
    o = run()
    print(o["loo"].to_string()); print(o["brier"]); print(o["params"], o["verdict"])
