"""Small numeric kits shared by the v3 cores (no pandas in the monthly loop: tables are turned into arrays once)."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy.special import ndtr

from .state import GOODS, SECTORS

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
# the three rice crops (kerala_sim.monthly.economy_m.CROPS): share of the rice year, harvest months, rain months
CROPS = {"virippu": (0.40, (8, 9), (5, 6, 7, 8)), "mundakan": (0.45, (12, 1), (9, 10, 11)), "puncha": (0.15, (3, 4), (12, 1, 2))}
PADDY_SHARE = 779.0 / (779.0 + 242.0)          # econ_monthly.yaml A-EM2b: rice area over rice + tapioca area (crops_1961)


@lru_cache(maxsize=1)
def rain_arrays():
    """(first_year, rain[year-first, 12], normal[12]) from the IMD subdivision table, as plain arrays."""
    from kerala_sim.monthly import economy_m as eco
    t = eco.rain_table()
    arr = t[MONTHS].to_numpy(dtype=float)
    normal = t.loc[1901:1946, MONTHS].to_numpy(dtype=float).mean(axis=0)
    return int(t.index.min()), arr, normal


def crop_index(a: float, irrigated: bool = False) -> float:
    k = 0.5 if irrigated else 1.0
    return 1 + k * (0.45 * min(a, 0) + 0.05 * min(max(a, 0), 0.3) - 0.3 * max(a - 0.45, 0))


def crop_indices(weather_year: int, prev_weather_year: int) -> dict:
    """Output index of each rice crop of a year from that year's rain (puncha: December of the year before to February)."""
    y0, arr, normal = rain_arrays()
    out = {}
    for c, (_, _, rm) in CROPS.items():
        tot = nor = 0.0
        for mo in rm:
            yy = prev_weather_year if (c == "puncha" and mo == 12) else weather_year
            tot += arr[yy - y0, mo - 1]
            nor += normal[mo - 1]
        out[c] = crop_index(tot / nor - 1, c == "puncha")
    return out


@lru_cache(maxsize=1)
def rice_crop_weights() -> np.ndarray:
    """(3 crops, 12 months): each crop's circularly smoothed (3-month) harvest weight, times 12, so a flat profile is 1.0 in every month."""
    w = np.zeros((3, 12))
    for i, (c, (sh, hm, _)) in enumerate(CROPS.items()):
        for m in hm:
            w[i, m - 1] = sh / len(hm) * 12.0
    sm = (np.roll(w, 1, axis=1) + w + np.roll(w, -1, axis=1)) / 3.0
    return sm


def rice_profile(idx: np.ndarray | None = None) -> np.ndarray:
    """Rice sector seasonal profile by month (mean 1.0 without weather); idx = (3,) crop indices."""
    sm = rice_crop_weights()
    i = np.ones(3) if idx is None else np.asarray(idx, float)
    return (1.0 - PADDY_SHARE) + PADDY_SHARE * (sm * i[:, None]).sum(axis=0)


def ema(prev, new, w):
    return (1.0 - w) * prev + w * new


def lognorm_cdf(z, mean, sigma):
    """P(X < z) for a lognormal X with the given mean and log-sd sigma."""
    mu = np.log(np.maximum(mean, 1e-12)) - 0.5 * sigma ** 2
    return ndtr((np.log(np.maximum(z, 1e-12)) - mu) / sigma)


def goods_sector_matrix(g2s: dict) -> np.ndarray:
    """(6 goods, 13 sectors) allocation of consumer spending to sectors (rows sum to 1)."""
    M = np.zeros((len(GOODS), len(SECTORS)))
    for i, g in enumerate(GOODS):
        for s, w in g2s[g].items():
            M[i, SECTORS.index(s)] = w
    return M / M.sum(axis=1, keepdims=True)
