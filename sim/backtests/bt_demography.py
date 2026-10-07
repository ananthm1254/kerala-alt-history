"""Backtest: demography engine against real censuses (Travancore, Cochin, Malabar, South Canara).

Calibration window: census points up to 1921. Holdout: 1931 and 1941 (never seen by the fit).
Acceptance: holdout error within +/-5% of census totals for every unit (stated in ENGINES.md).
Religion parameters are fitted jointly on Travancore shares 1891-1921, tested on Travancore
1931-41 and out-of-sample on Malabar's Muslim share 1871 -> 1951.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from kerala_sim import data
from kerala_sim.engines import demography as dm

REAL_UNITS = {  # unit in census.csv -> (PHI in real history, start year)
    "travancore": (1.0, 1881),
    "cochin": (0.9, 1881),
    "malabar": (0.0, 1881),       # 1871 point includes Nilgiri-Wynad (transferred 1877)
    "south_canara": (0.0, 1871),
}
FIT_MAX = 1921
NAMES = ["cdr_pre", "T0", "D", "w", "e_famine", "e_flu", "k_flu", "f_christian", "f_muslim", "conv"]
X0 = [0.034, 1960, 25, 18, 0.01, 0.02, 0.5, 0.1, 0.1, 0.001]
LB = [0.025, 1900, 0, 5, 0.0, 0.0, 0.0, -0.3, -0.3, 0.0]
UB = [0.045, 2030, 80, 60, 0.06, 0.12, 1.0, 0.6, 0.6, 0.01]


def india_divide_1921() -> float:
    """Size of the 1921 'great divide' (Davis 1951) from ALL-INDIA data, not Kerala: the rise in
    India's annual growth rate between 1881-1911 and 1921-41 (Maddison 2023 population)."""
    m = data.processed("maddison")
    pop = m[m.countrycode == "IND"].set_index("year")["pop"]
    g_before = np.log(pop[1911] / pop[1881]) / 30
    g_after = np.log(pop[1941] / pop[1921]) / 20
    return float(g_after - g_before)


def real_shocks(e_famine: float, e_flu: float, k_flu: float = 0.0) -> list[dict]:
    """Real mortality shocks. Influenza excess mortality falls with the public-health index:
    excess_u = e_flu * (1 - k_flu * PHI_u) (same mechanism the engine assumes for normal mortality).
    The 1921 divide lowers mortality everywhere by an amount measured on all-India data."""
    out = [{"id": "famine-1876-78", "years": [1876, 1877], "engine": "demography",
            "target": "excess_mortality", "op": "add", "value": e_famine, "kind": "real"},
           {"id": "india-mortality-divide-1921", "years": {"from": 1921, "to": 1951}, "engine": "demography",
            "target": "excess_mortality", "op": "add", "value": -india_divide_1921(), "kind": "real"}]
    for unit, (phi, _) in REAL_UNITS.items():
        out.append({"id": f"influenza-1918-{unit}", "years": [1918], "engine": "demography",
                    "target": "excess_mortality", "op": "add", "divisions": [unit],
                    "value": e_flu * (1 - k_flu * phi), "kind": "real"})
    return out


def start_shares(unit: str, year: int) -> tuple:
    """Religious composition at the start year (sources in census.csv)."""
    c = data.manual("census")

    def sh(u, y):
        r = c[(c.unit == u) & (c.year == y)].iloc[0]
        return tuple(float(r[g]) / float(r.total) for g in ("hindu", "christian", "muslim"))
    if unit == "travancore":
        return sh("travancore", year)
    if unit == "cochin":
        return sh("cochin_shares", 1901)                 # 1901 shares used for 1881 (A-D5)
    if unit == "malabar":                                 # interpolate 1871 -> 1901
        a, b = np.array(sh("malabar", 1871)), np.array(sh("malabar_shares", 1901))
        return tuple(a + (b - a) * (year - 1871) / 30)
    return sh("south_canara_shares", 1951)               # A-D5


def params_from(x) -> tuple[dm.DemogParams, dict]:
    v = dict(zip(NAMES, x))
    p = dm.DemogParams(cdr_pre=v["cdr_pre"], T0=v["T0"], D=v["D"], w=v["w"],
                       f=(0.0, v["f_christian"], v["f_muslim"]), conv=v["conv"])
    return p, v


def simulate(p: dm.DemogParams, v: dict, until: int = 1951) -> pd.DataFrame:
    rows = []
    shocks = real_shocks(v["e_famine"], v["e_flu"], v["k_flu"])
    for unit, (phi, start) in REAL_UNITS.items():
        c = data.census(unit, "medium").set_index("year")
        tot = float(c.loc[start, "total"])
        q = p if unit in ("travancore", "cochin") else dm.DemogParams(**{**p.__dict__, "conv_units": ()})
        d = dm.Division(unit, {g: tot * s for g, s in zip(dm.GROUPS, start_shares(unit, start))}, phi)
        rows.append(dm.project({unit: d}, range(start, until + 1), q, shocks))
    return pd.concat(rows)


def residuals(x, fit_only=True):
    p, v = params_from(x)
    sim = simulate(p, v, until=1941)
    res = []
    for unit, (phi, start) in REAL_UNITS.items():
        c = data.census(unit, "medium")
        c = c[(c.year > start) & ((c.year <= FIT_MAX) if fit_only else True)]
        s = sim[sim.unit == unit].set_index("year")
        for _, r in c.iterrows():
            res.append(np.log(s.loc[int(r.year), "total"] / r.total))
    t = data.census("travancore", "high").set_index("year")
    s = sim[sim.unit == "travancore"].set_index("year")
    for y in [1891, 1901, 1911, 1921]:
        for g in ["christian", "muslim"]:
            res.append((s.loc[y, g] / s.loc[y, "total"] - t.loc[y, g] / t.loc[y, "total"]) * 2)
    return np.array(res)


def run():
    fit = least_squares(residuals, X0, bounds=(LB, UB))
    p, v = params_from(fit.x)
    sim = simulate(p, v)

    rows = []
    for unit, (phi, start) in REAL_UNITS.items():
        c = data.census(unit, "medium")
        s = sim[sim.unit == unit].set_index("year")["total"]
        for _, r in c[c.year > start].iterrows():
            y = int(r.year)
            rows.append({"unit": unit, "year": y, "census": int(r.total), "model": round(s.loc[y]),
                         "error_pct": round(100 * (s.loc[y] / r.total - 1), 2),
                         "set": "fit" if y <= FIT_MAX else "HOLDOUT"})
    tab = pd.DataFrame(rows)

    t = data.census("travancore", "high").set_index("year")
    tr = sim[sim.unit == "travancore"].set_index("year")
    rel = []
    for y in [1901, 1921, 1931, 1941]:
        for g in ["christian", "muslim"]:
            rel.append({"unit": "travancore", "year": y, "group": g,
                        "census_share": round(100 * t.loc[y, g] / t.loc[y, "total"], 2),
                        "model_share": round(100 * tr.loc[y, g] / tr.loc[y, "total"], 2),
                        "set": "fit" if y <= FIT_MAX else "HOLDOUT"})
    # Malabar Muslim share: start 1871 (real shares), run to 1951, compare to 1951 census
    m0 = data.census("malabar", "high").set_index("year").loc[1871]
    md = dm.Division("malabar", {"hindu": m0.hindu, "christian": m0.christian, "muslim": m0.muslim}, 0.0)
    q = dm.DemogParams(**{**p.__dict__, "conv_units": ()})
    mm = dm.project({"malabar": md}, range(1871, 1952), q,
                    real_shocks(v["e_famine"], v["e_flu"], v["k_flu"])).set_index("year")
    rel.append({"unit": "malabar", "year": 1951, "group": "muslim", "census_share": 33.49,
                "model_share": round(100 * mm.loc[1951, "muslim"] / mm.loc[1951, "total"], 2),
                "set": "OUT-OF-SAMPLE"})
    rel = pd.DataFrame(rel)

    params = {"cbr": p.cbr, "cdr_floor": p.cdr_floor, **{k: round(float(val), 5) for k, val in v.items()}}
    hold = tab[tab.set == "HOLDOUT"]
    verdict = "PASS" if (hold.error_pct.abs() <= 5).all() else "FAIL"
    return {"params": params, "totals": tab, "religion": rel, "verdict": verdict, "p": p, "v": v, "sim": sim,
            "fit_rmse_pct": round(100 * float(np.sqrt(np.mean(tab[tab.set == 'fit'].error_pct.pow(2) / 1e4))), 2),
            "holdout_mae_pct": round(float(hold.error_pct.abs().mean()), 2)}


if __name__ == "__main__":
    out = run()
    print(out["params"])
    print(out["totals"].to_string())
    print(out["religion"].to_string())
    print("verdict", out["verdict"], "fit rmse", out["fit_rmse_pct"], "holdout mae", out["holdout_mae_pct"])
