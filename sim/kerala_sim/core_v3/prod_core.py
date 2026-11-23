"""prod_core (growth step): wraps the legacy production kernel (kerala_sim.prod.kernel, the World's prod engine) as a library.
The World's own engine state at 1961-12 (establishments by technique, the frozen twin, the base year, the real index) is cached from the
approved World (core_v3_out/prod_1961.pkl) and not edited. Each December this core builds the kernel's yearly inputs from the v3 state
(real output growth, investment share, workers, sector value-added and employment shares, the wage level, the price level), runs
kernel.step once, and turns the kernel's real value added by sector into a monthly capacity growth rate for the next year:
  g_s = va_real_s(Y) / va_real_s(Y-1);  prod_gm_s = g_s^(1/12) - 1.
market_trade applies it to the supply-led sectors' capacity (lever prod.cap_pull is the blend with the investment/ICOR rule, V3-39).
For 1962 the rate is the kernel's own 1961 growth (known at the cutover). Annual cadence: the kernel steps a year at a time."""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
from .cuts import DEFAULT, cache

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "prod_1961.pkl"


def load_prod(cut: str = DEFAULT):
    """V3-73: keyed by the cut; va_1961/va_1960/wage1961/y1961 are the values of the cut year and the year before (names kept for the old cache)."""
    path = cache("prod", cut, CACHE, year_only=True)
    cy = cut[:4]
    if not path.is_file():
        from .cuts import world as world_at
        w = world_at(cut)
        p = w.by_key["prod"]
        yrs = p.years
        lab = w.get("labour.month", "v3")
        sw = lab["sector_wage_index"]
        va = lambda y: np.array([yrs[y]["year"]["sectors"][s]["va_real_lakh"] for s in p.cat.sectors]) if hasattr(p.cat, "sectors") else None
        from ..prod.catalog import SECTORS
        v = lambda y: np.array([yrs[y]["year"]["sectors"][s]["va_real_lakh"] for s in SECTORS], float)
        d = {"st": p.st, "twin": p.twin, "base": p.base, "real_index": float(p.real_index), "va_1961": v(cy), "va_1960": v(str(int(cy) - 1)),
             "wage1961": float(np.mean([sw[k] / p.base["_wage"][k] for k in sw if k in p.base["_wage"] and p.base["_wage"][k]])),
             "y1961": {k: x for k, x in w.get("econ.year", "v3").items() if not isinstance(x, (dict, list))}}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(d, protocol=4))
    return pickle.loads(path.read_bytes())


class ProdCore:
    name = "prod_core"

    def calibrate(self, sim) -> None:
        from ..prod import catalog
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        self.d = load_prod(sim.cut)
        self.par = catalog.load_params()
        self.cat = catalog.load(self.par)
        self.st, self.twin = self.d["st"], self.d["twin"]
        self.real_idx = self.d["real_index"]
        self.q_prev = None
        g = self.d["va_1961"] / np.maximum(self.d["va_1960"], 1e-9)
        h["prod_gm"] = np.where(cal["q0"] > 0, g ** (1.0 / 12.0) - 1.0, 0.0)
        h["prod_idx"] = [self.real_idx]
        self._y = {"q": 0.0, "I": 0.0, "out_s": np.zeros(13), "L": np.zeros(13), "gdp": 0.0, "spend": 0.0, "cpi": 0.0, "n": 0, "E": 0.0}
        self.q0_year = None
        self.cpi_ref = cal["cpi_ref"]

    def step(self, sim) -> None:
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        y = self._y
        q = np.asarray(m["q"], float)
        qs = h.get("q_ema")                                                         # V3-49: 12-month EMA of real output (the kernel is driven by the trend, not the month)
        qt = float(q.sum()) - (float(q[0]) if float(sim.L("prod.trend_ex_rice")) > 0 else 0.0)        # V3-59: the growth trend may leave out the weather-driven rice crop
        h["q_ema"] = qt if qs is None else qs + (qt - qs) / 12.0
        y["q"] += float(q.sum()); y["I"] += float(m.get("I_real", 0.0)); y["out_s"] += np.asarray(m["out"], float)
        y["L"] += np.asarray(m["L_s"], float); y["gdp"] += float(m["gdp"]); y["cpi"] += float(m["cpi"]); y["E"] += float(s.cells.employed.sum()); y["n"] += 1
        fy = h.get("fy") or []
        if s.label[5:7] != "12":
            return
        from ..prod import kernel
        from ..world.engines.prod import world_inputs
        q_year = y["q"]
        actual = (q_year / self.q_prev_raw - 1.0) if getattr(self, "q_prev_raw", None) else None     # v3's own annual real growth, for the record (none for 1962: no v3 base year)
        self.q_prev_raw = q_year
        if self.q_prev is None:                                                      # V3-49: the first year has no v3 base: the kernel is fed the legacy 1961 trend
            g_real = float(self.d["y1961"]["real_growth_pct"]) / 100.0
        else:
            g_real = float(np.clip(h["q_ema"] / self.q_prev - 1.0, -0.05, 0.08))
        self.q_prev = h["q_ema"]
        h.setdefault("real_growth_actual", []).append(actual)
        self.real_idx *= 1.0 + g_real
        n = y["n"]
        base_y = self.d["y1961"]
        yy = dict(base_y)
        yy.update({"year": int(s.label[:4]), "gdp_crore": y["gdp"] / 100.0, "real_growth_pct": 100.0 * g_real, "workers_k": y["E"] / n / 1e3,
                   "investment_share": y["I"] / max(q_year, 1e-9), "_real_index": self.real_idx,
                   "cpi": float(base_y["cpi"]) * (y["cpi"] / n) / self.cpi_ref})
        tot = max(float(y["out_s"].sum()), 1e-9)
        totL = max(float(y["L"].sum()), 1e-9)
        from ..prod.catalog import SECTORS
        for i, sc in enumerate(SECTORS):
            yy[f"va_{sc}"] = 100.0 * float(y["out_s"][i]) / tot
            yy[f"emp_{sc}"] = 100.0 * float(y["L"][i]) / totL
        spend = float(sum(x[1] for x in fy[-12:])) if fy else 0.0
        yy["rev_spend_gdp_pct"] = 100.0 * spend / max(y["gdp"], 1e-9) if spend else float(base_y.get("rev_spend_gdp_pct", 6.0))
        inp = world_inputs(yy, self.d["base"], None, None, None, "sovereign", self.par)
        inp["wage_index"] = self.d["wage1961"] * float(h.get("wi", 1.0))
        inp["p_border"] = float(inp["econ_sector"]["p_level"])
        self.st, out = kernel.step(self.st, self.cat, self.par, inp)
        self.twin, _ = kernel.step(self.twin, self.cat, self.par, {**inp, "frozen": True})
        if "displaced_ds" in out:                                                    # V3-247: the kernel's displaced workers (thousands, by division) and the year's mean workers, read by households' January mobility
            h["prod_disp"] = {"year": int(s.label[:4]), "div_k": np.asarray(out["displaced_ds"], float).sum(axis=1), "workers": float(y["E"] / max(n, 1))}
        va = np.asarray(out["va_real_s"], float)
        prev = self.d["va_1961"] if "va_cur" not in h else h["va_cur"]
        g = np.where(prev > 0, va / np.maximum(prev, 1e-9), 1.0)
        h["va_cur"] = va
        h["prod_gm"] = np.where(cal["q0"] > 0, np.clip(g, 0.8, 1.25) ** (1.0 / 12.0) - 1.0, 0.0)
        h["prod_g_year"] = {str(s.label[:4]): g.tolist()}
        h["prod_idx"].append(self.real_idx)
        m["prod_year"] = {"g": g, "real_growth": g_real, "actual": actual}
        self._y = {"q": 0.0, "I": 0.0, "out_s": np.zeros(13), "L": np.zeros(13), "gdp": 0.0, "spend": 0.0, "cpi": 0.0, "n": 0, "E": 0.0}
