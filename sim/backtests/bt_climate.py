"""Backtest: climate engine.

1. Stationarity finding (informational): single-year bootstrap from 1901-30 vs real 1931-58, and
   1901-58 vs real 1959-2015 (KS tests). Both reject -> the monsoon has multidecadal epochs, so the
   engine samples epochs (v1.1).
2. Epoch coverage (acceptance): leave-one-epoch-out. For each real epoch, build the engine from the
   OTHER three epochs, generate 2,000 synthetic 30-year blocks, and check the held-out epoch's
   30-year mean and s.d. fall inside the 2.5-97.5% envelope of synthetic blocks.
3. Conditioning: Kerala is drier in all-India drought years (conditional means reported).
4. 1924 check: the real flood year is flagged.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from kerala_sim.engines import climate


def _ks(t, rng, a, b, c, d):
    train, test = t.loc[a:b], t.loc[c:d]
    synth = train.kerala_anom.values[rng.integers(0, len(train), 10000)]
    return round(float(stats.ks_2samp(synth, test.kerala_anom.values).pvalue), 3)


def run(seed: int = 1924):
    t, drought, normal = climate.pools()
    rng = np.random.default_rng(seed)
    ks_early = _ks(t, rng, 1901, 1930, 1931, 1958)
    ks_late = _ks(t, rng, 1901, 1958, 1959, 2015)

    rows = []
    for held in climate.EPOCHS:
        others = [e for e in climate.EPOCHS if e != held]
        means, sds = [], []
        for _ in range(2000):
            e = others[rng.integers(len(others))]
            vals = t.loc[e[0]:e[1]].kerala_anom.values
            blk = vals[rng.integers(0, len(vals), 30)]
            means.append(blk.mean()); sds.append(blk.std())
        real = t.loc[held[0]:held[1]].kerala_anom
        lo_m, hi_m = np.percentile(means, [2.5, 97.5]); lo_s, hi_s = np.percentile(sds, [2.5, 97.5])
        rows.append({"held-out epoch": f"{held[0]}-{held[1]}", "real mean": real.mean(),
                     "envelope mean": f"[{lo_m:.3f}, {hi_m:.3f}]", "real sd": real.std(),
                     "envelope sd": f"[{lo_s:.3f}, {hi_s:.3f}]",
                     "covered": bool(lo_m <= real.mean() <= hi_m and lo_s <= real.std() <= hi_s)})
    cov = pd.DataFrame(rows).round(3)
    cond = pd.DataFrame({
        "pool": ["all-India drought years", "other years"],
        "n": [len(drought), len(normal)],
        "Kerala mean anomaly": [t.loc[drought].kerala_anom.mean(), t.loc[normal].kerala_anom.mean()],
        "Canara mean anomaly": [t.loc[drought].canara_anom.mean(), t.loc[normal].canara_anom.mean()],
    }).round(3)
    s = climate.series(range(1924, 1925), rng)
    n_cov = int(cov.covered.sum())
    verdict = "PASS" if n_cov >= 3 and bool(s.flood.iloc[0]) else "FAIL"
    return {"ks_early": ks_early, "ks_late": ks_late, "coverage": cov, "conditional": cond,
            "flood_1924": bool(s.flood.iloc[0]), "verdict": verdict,
            "criterion": "held-out epoch inside 95% envelope for >= 3 of 4 epochs; 1924 flagged"}


if __name__ == "__main__":
    o = run()
    print("KS single-year early", o["ks_early"], "late", o["ks_late"])
    print(o["coverage"].to_string()); print(o["conditional"].to_string())
    print("1924 flood flagged:", o["flood_1924"], o["verdict"])
