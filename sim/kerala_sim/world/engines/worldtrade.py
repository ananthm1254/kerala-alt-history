"""The world trade partners engine (D17 W3, design D17-world-deviation.md 4.4 (b) and 4.7): a yearly shadow calculation of exact hat algebra.

Phase `close`, after `worlddelta`. Shadow from 1957-01 (params/world_modes.yaml, its own switch; off before): nothing reads it, it posts nothing, it publishes no
indicator and so changes no Kerala indicator. No random draw. Parameters: params/world_trade.yaml; the solver: world/tradepartners.py; the 1956 base: world/tradebase.py.

Each December from 1957 it solves the hat-algebra system on the 1956 world matrix with India split into the twin (`KL`) and the rest of India (`INrest`):
  - Kerala's change in productivity A_KL = the alternate's gross product at 1956 prices over the twin's (the December month of `worlddelta.month`; A-WD-T6);
  - the Kerala-India border cost rises by `border_cost` in both directions (A-WD10); every other country's A and every other trade cost are unchanged.
It publishes `worldtrade.year`: the changes in income (w_hat) for Kerala, the rest of India and the five countries that move most, Kerala's exports and imports
and their partners, and the adding-up checks (V5). A missing input is a named gap, not a zero.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from .. import tradebase as TB, tradepartners as TP
from kerala_sim import yamlcache

CFG = paths.SIM / "params" / "world_trade.yaml"


def load_cfg() -> dict:
    return yamlcache.load(CFG)


def kerala_change(worlddelta_month: dict | None):
    """A_KL, the alternate's gross product at 1956 prices over the twin's, from the `worlddelta.month` record; None where either side is missing."""
    if not worlddelta_month:
        return None
    alt, tw = worlddelta_month.get("alt") or {}, worlddelta_month.get("twin") or {}
    a, t, z = alt.get("gsdp_lakh"), tw.get("gsdp_lakh"), tw.get("deflator_1956")
    if not a or not t or not z:
        return None
    return float(a) / (float(t) / float(z))


def run_year(split_base: TP.Base, a_kl: float, cfg: dict) -> dict:
    names = split_base.names
    n = len(names)
    kl, rest = names.index("KL"), names.index("INrest")
    A = np.ones(n)
    A[kl] = a_kl
    T = np.ones((n, n))
    T[kl, rest] = T[rest, kl] = 1.0 + float(cfg["border_cost"])
    sol = TP.solve(split_base, A_hat=A, tau_hat=T, theta=float(cfg["theta"]), deficit=cfg["deficit"])
    chk = TP.adding_up(split_base, sol, cfg["deficit"])
    X0, X1 = split_base.X, sol.X_new
    idx = [i for i in range(n) if i != kl]
    exp0, exp1 = X0[kl, idx].sum(), X1[kl, idx].sum()
    imp0, imp1 = X0[idx, kl].sum(), X1[idx, kl].sum()
    top = sorted(((abs(sol.w_hat[i] - 1.0), names[i], float(sol.w_hat[i] - 1.0)) for i in range(n) if i not in (kl,)), reverse=True)[:5]
    part = sorted(((float(X1[kl, j] - X0[kl, j]), names[j]) for j in idx), key=lambda x: -abs(x[0]))[:8]
    return {"A_KL": a_kl, "w_hat_KL": float(sol.w_hat[kl]), "w_hat_INrest": float(sol.w_hat[rest]), "real_KL": float(sol.real_hat[kl]), "real_INrest": float(sol.real_hat[rest]), "kerala_exports_change": float(exp1 / exp0 - 1.0),
            "kerala_imports_change": float(imp1 / imp0 - 1.0), "kerala_exports_usd_base": float(exp0), "kerala_partner_deltas_usd": {k: v for v, k in part},
            "top_income_changes": {nm: d for _, nm, d in top}, "income_change": {names[i]: float(sol.w_hat[i] - 1.0) for i in range(n)}, "iterations": sol.iterations, "residual": sol.residual, "adding_up": chk,
            "theta": float(cfg["theta"]), "border_cost": float(cfg["border_cost"])}


class WorldTrade(BaseEngine):
    key = "worldtrade"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("worlddelta",)
    reads = ("worlddelta.month",)
    writes = ("worldtrade.year",)
    posts = ()

    def __init__(self) -> None:
        self.cfg = load_cfg()
        self._base = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if tick.month != 12:
            return Result()
        try:
            wd = world.get("worlddelta.month", self.key)
        except KeyError:
            wd = None
        a_kl = kerala_change(wd)
        if a_kl is None:
            world.put("worldtrade.year", {"year": tick.year, "gap": "no alternate or twin gross product in worlddelta.month"}, self.key)
            return Result()
        if self._base is None:
            self._base = TB.split_base(int(self.cfg["base_year"]), float(self.cfg["import_intensity"]))
        out = run_year(self._base[1], a_kl, self.cfg)
        out["year"] = tick.year
        out["base_year"] = int(self.cfg["base_year"])
        world.put("worldtrade.year", out, self.key)
        return Result()

    def save(self, folder: Path) -> None:
        return None

    def load(self, folder: Path) -> None:
        return None
