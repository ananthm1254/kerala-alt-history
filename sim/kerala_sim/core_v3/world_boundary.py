"""world_boundary: weather (rain -> rice crop indices), world commodity prices, the peg. Gemini part 5 (stochastic economy):
mode 0 (canon, sim.shocks False): recorded rain of the year, world prices at their cutover levels, no shocks;
mode 1 (ensemble): the climate epoch block bootstrap (a whole weather year drawn from 1901-60, keyed per year) and an AR(1) log deviation of the five
world prices (correlated innovations, |u| <= 3 sigma, ln P = u - sigma^2/2). Every draw comes from a keyed SeedSequence (seed, year, channel+month)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import kits

PRICE_CHANNELS = ("rubber", "pepper", "tea", "cashew", "coconut_oil")
# V3-87: the recorded world prices (World Bank Pink Sheet, sim/data/manual/world_prices_1960_1980.csv) of the channels that have a series; pepper has no data
# at the cutover (1965-70 only) and cashew none, so they are held at the cutover level
RECORDED = {"rubber": "rubber_rss1", "tea": "tea_auction", "coconut_oil": "coconut_oil"}
PRICES_CSV = Path(__file__).resolve().parents[2] / "data" / "manual" / "world_prices_1960_1980.csv"


def recorded_index(cut_year: int, cut_label: str, n_months: int = 480) -> dict:
    """Monthly price relative to the cut year's mean for each recorded channel, from the cut month on: gaps are interpolated linearly, and the
    last recorded value is held after the series ends. Returns {channel: array of n_months, n = months since the cut}."""
    df = pd.read_csv(PRICES_CSV, usecols=["series", "period", "value"])
    y0, m0 = int(cut_label[:4]), int(cut_label[5:7])
    out = {}
    for ch, ser in RECORDED.items():
        d = df[(df.series == ser) & (df.period.str.len() == 7)]                 # monthly rows only
        ym = d.period.str[:4].astype(int) * 12 + d.period.str[5:7].astype(int) - 1
        base = float(d.value[d.period.str[:4].astype(int) == cut_year].mean())
        grid = y0 * 12 + m0 - 1 + np.arange(n_months)
        o = np.argsort(ym.values)
        out[ch] = np.interp(grid, ym.values[o], d.value.values[o]) / base
    return out
# the world-price channel that drives each export group (weights are the cutover export lines of econ_m.exports)
GROUP_CHANNELS = {
    "plantations": {"rubber": "rubber", "tea": "tea", "pepper": "pepper", "coffee": "pepper", "cardamom": "pepper"},
    "coconut_coir": {"coconut_oil": "coconut_oil", "copra": "coconut_oil", "coir": None},
    "cashew": {"cashew": "cashew"},
}


class WorldBoundary:
    name = "world_boundary"

    def calibrate(self, sim) -> None:
        cal, lines = sim.state.cal, sim.state.marks["export_lines"]
        W = {}
        for g, mp in GROUP_CHANNELS.items():
            tot = sum(lines.get(k, 0.0) for k in mp)
            W[g] = np.array([sum(lines.get(k, 0.0) for k, ch in mp.items() if ch == c) / max(tot, 1e-9) for c in PRICE_CHANNELS])
        cal["export_channel_w"] = W
        kits.rain_arrays()                                  # load the rain table once (pandas stays out of the monthly loop)
        cy = sim.cut_year                                    # V3-73: the cut year's crops are the neutral reference
        cal["weather_year"] = {cy: cy}
        cal["rice_idx"] = {cy: {"virippu": 1.0, "mundakan": 1.0, "puncha": 1.0}}      # V3-9: the 1961 crops are neutral (legacy December utilisation = the plain profile)
        cal["price_u"] = np.zeros(len(PRICE_CHANNELS))
        cal["world_price"] = np.ones(len(PRICE_CHANNELS))
        cal["border"] = {"plantations": 1.0, "coconut_coir": 1.0, "cashew": 1.0}
        cal["import_world_idx"] = 1.0
        cal["rec_idx"] = recorded_index(sim.cut_year, sim.cut)           # V3-87

    def weather_year(self, sim, y: int) -> int:
        cal = sim.state.cal
        if y not in cal["weather_year"]:
            y0, arr, _ = kits.rain_arrays()
            if sim.shocks:
                rng = sim.rng("climate", f"{y}-01")
                wy = int(rng.integers(1901, 1961))
            else:
                wy = y if (y0 <= y < y0 + arr.shape[0]) else 1901 + (y % 60)
            cal["weather_year"][y] = wy
        return cal["weather_year"][y]

    def step(self, sim) -> None:
        s, cal, lab = sim.state, sim.state.cal, sim.state.label
        y, mo = int(lab[:4]), int(lab[5:7])
        if y not in cal["rice_idx"]:
            cal["rice_idx"][y] = kits.crop_indices(self.weather_year(sim, y), self.weather_year(sim, y - 1))
        idx_cur = cal["rice_idx"][y]
        idx_prev = cal["rice_idx"].get(y - 1, idx_cur)
        crop_idx = np.array([idx_cur["virippu"], idx_prev["mundakan"] if mo <= 2 else idx_cur["mundakan"], idx_cur["puncha"]])
        sim.m["rice_profile_m"] = float(kits.rice_profile(crop_idx)[mo - 1])
        sim.m["rain_ratio"] = float(kits.rain_arrays()[1][cal["weather_year"][y] - kits.rain_arrays()[0], mo - 1] / kits.rain_arrays()[2][mo - 1])
        # ---- world commodity prices (relative to the cutover)
        if sim.shocks:
            rho = np.array(sim.L("shock.rho")); sig = np.array(sim.L("shock.sigma"))
            R = np.full((5, 5), float(sim.L("shock.corr"))) + (1 - float(sim.L("shock.corr"))) * np.eye(5)
            R[PRICE_CHANNELS.index("coconut_oil"), PRICE_CHANNELS.index("rubber")] = R[PRICE_CHANNELS.index("rubber"), PRICE_CHANNELS.index("coconut_oil")] = float(sim.L("shock.corr_coconut_rubber"))
            R[PRICE_CHANNELS.index("tea"), :] = np.where(np.arange(5) == PRICE_CHANNELS.index("tea"), 1.0, float(sim.L("shock.corr_tea")))
            R[:, PRICE_CHANNELS.index("tea")] = R[PRICE_CHANNELS.index("tea"), :]
            Sigma = np.outer(sig, sig) * R
            w, v = np.linalg.eigh(Sigma)
            chol = v * np.sqrt(np.maximum(w, 0.0))
            eps = chol @ sim.rng("worldprice").standard_normal(5)
            u = np.clip(rho * cal["price_u"] + eps, -3 * sig, 3 * sig)
            cal["price_u"] = u
            wp = np.exp(u - 0.5 * sig ** 2)
        else:
            wp = np.ones(5)
        if float(sim.L("world.recorded_prices")) > 0:                       # V3-87: the recorded path; the ensemble draws are deviations around it
            nn = sim.n_month()
            rec = np.array([float(cal["rec_idx"][c][min(nn, len(cal["rec_idx"][c]) - 1)]) if c in cal["rec_idx"] else 1.0 for c in PRICE_CHANNELS])
            wp = wp * rec
        cal["world_price"] = wp
        E = float(sim.L("fx.border_mult")) * float(sim.state.hist.get("dev_mult", 1.0))      # KRs price of foreign currency, 1.0 at the cutover peg; 1.30 = a 30% devaluation; V3-86: x the unattended rule's steps
        sim.m["E"] = E
        sim.m["border"] = {g: (float(w @ wp) + (1.0 - float(w.sum()))) * E for g, w in cal["export_channel_w"].items()}
        # world prices of imported goods: the recorded post-1961 path is not loaded (V3-10): a lever for their annual drift
        n = sim.n_month()                                   # months since the cut (V3-73; was (y - 1962) * 12 + mo)
        cal["import_world_idx"] = (1.0 + float(sim.L("world.import_inflation"))) ** (n / 12.0)
        wi = float(sim.L("india.import_share"))                                              # V3-201: rupee-priced imports from India move with the rupee's value in KRs
        cal["import_world_idx"] *= 1.0 - wi + wi * float(sim.L("india.rupee"))
        sim.m["import_world"] = cal["import_world_idx"]
