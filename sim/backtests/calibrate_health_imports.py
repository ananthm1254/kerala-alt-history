"""Calibration of the health engine's focus size and import rate to the hazards catalogue (T-0054 review, A-HE-1, A-HE-4).

Targets: the catalogue's epidemic outcome deaths are lognormal with median 250 and 90th percentile 1,200 (hazard_outcomes.py, floor 100); its
effective rate with no food stress is 0.5 x 0.6 (public health) x 0.8 (the H2 drive, A-M50f) x the monsoon (1.5 in June-August, mean 1.125) = 0.27 a year.
Method: the deaths of a focus are (almost) proportional to its size, so deaths = k(disease, division, month) x size with k from the SEIR kit at the
status-quo programmes; sizes are lognormal(M, sigma); the outbreaks are the foci with at least 100 deaths. M and sigma are set so the median and p90 of
those deaths are 250 and 1,200; the base import rate is set so that the outbreaks come at 0.27 a year.
Run: PYTHONPATH=. python backtests/calibrate_health_imports.py   (prints the values written into params/health.yaml)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

SIM = Path(__file__).resolve().parents[1]
if str(SIM) not in sys.path:
    sys.path.insert(0, str(SIM))

from kerala_sim.world.engines.health import DISEASES, DIVS, Health, policy_defaults   # noqa: E402

TARGET_MEDIAN, TARGET_P90, TARGET_RATE = 250.0, 1200.0, 0.27


def k_table(eng: Health, pop: float = 4000.0) -> dict:
    pd = policy_defaults()
    vacc = np.array([pd[f"health.vaccination_coverage.{d}"] for d in DIVS])
    return {(dis, d, m): eng.simulate_focus_deaths(dis, d, 1.0, m, vacc=vacc, pop=pop) / pop
            for dis in DISEASES for d in range(4) for m in range(1, 13)}


def weights(cfg: dict) -> tuple[list, np.ndarray]:
    dis = cfg["diseases"]
    keys, w = [], []
    for m in range(1, 13):
        wet = "wet" if m in cfg["diseases"]["cholera"]["season"]["wet_months"] else "dry"
        mon = dis["import_multipliers"]["monsoon"] if m in dis["import_multipliers"]["monsoon_months"] else 1.0
        for disease in DISEASES:
            for d, name in enumerate(DIVS):
                keys.append((disease, d, m))
                w.append(mon * dis["import_division_weights"][name] * dis["import_disease_weights"][wet][disease])
    w = np.array(w)
    return keys, w / w.sum()


def outbreak_quantiles(k, keys, w, median, sigma, n=400000, seed=1):
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(keys), size=n, p=w)
    kk = np.array([k[keys[i]] for i in idx])
    deaths = kk * median * np.exp(sigma * rng.standard_normal(n))
    big = deaths[deaths >= 100.0]
    return float(np.median(big)), float(np.quantile(big, 0.9)), len(big) / n


def calibrate(eng: Health | None = None) -> dict:
    eng = eng or Health()
    k = k_table(eng)
    keys, w = weights(eng.cfg)
    best = None
    for sigma in np.arange(0.8, 2.2, 0.05):
        lo, hi = 300.0, 60000.0
        for _ in range(40):                              # median of the outbreaks rises with the size median
            mid = np.sqrt(lo * hi)
            med, p90, frac = outbreak_quantiles(k, keys, w, mid, sigma, n=60000)
            lo, hi = (mid, hi) if med < TARGET_MEDIAN else (lo, mid)
        med, p90, frac = outbreak_quantiles(k, keys, w, mid, sigma, n=60000)
        err = abs(np.log(p90 / TARGET_P90))
        if best is None or err < best[0]:
            best = (err, float(mid), float(sigma), med, p90, frac)
    _, M, sigma, med, p90, frac = best
    med, p90, frac = outbreak_quantiles(k, keys, w, M, sigma)
    im = eng.cfg["diseases"]["import_multipliers"]
    mean_monsoon = (3 * im["monsoon"] + 9) / 12.0
    eff_mult = im["public_health"] * im["h2_drive"] * mean_monsoon
    base = TARGET_RATE / (eff_mult * frac)
    return {"median": M, "sigma": sigma, "outbreak_median": med, "outbreak_p90": p90, "fraction_big": frac, "import_events_per_year": base}


if __name__ == "__main__":
    print(calibrate())
