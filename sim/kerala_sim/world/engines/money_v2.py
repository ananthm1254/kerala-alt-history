"""Money v2 (T-0056, D11 R2): the price block both money engines share, and the shadow twin `money_v2`.

`price_month` is the month's basket price (item 4): sector prices from the drivers, the rice premium and econ_m's demand multipliers
(`econ.monthly.sector_prices`), the CPI by quintile from the plan's budget shares (`econ.monthly.cpi_relative`). It is relative to a base
month: the handover (Dec 1951) for the main engine, the twin's first month for the twin.

The twin (1950-51, shadow, conditioned; econ has no plan in the import years): each month it prices the basket from the base and solves a
wedge so that its CPI equals the canon CPI of the legacy engine (`A-CC-money-<label>`, the conditioned offset of D7 section 3). The wedge is
the share of the canon move the basket does not explain. A wedge outside conditioning.yaml's bounds is a clash record, used and never clipped.
At 1952-01 the main engine takes the twin's base prices (or builds the same base from the legacy state when the twin never ran: the approved
end-1951 World). The twin writes no channel.
"""
from __future__ import annotations

import numpy as np
import yaml

from ... import paths
from ...econ import monthly
from ...econ.state import SECTORS
from .. import drivers
from ..canon import CanonSource
from ..contract import BaseEngine, Result, Tick
from .labour import canon_cpi
from kerala_sim import yamlcache


def conditioning_bounds() -> tuple[float, float]:
    cond = yamlcache.load((paths.SIM / "params" / "conditioning.yaml")) or {}
    lo, hi = (cond.get("money") or {}).get("bounds", cond.get("default_bounds", [0.75, 1.25]))
    return float(lo), float(hi)


def demand_vector(world, reader: str) -> np.ndarray:
    """econ_m's `demand` multiplier by sector of the month before (`~econ_m.sector_month`); 1.0 where there is none."""
    out = np.ones(len(SECTORS))
    try:
        got = world.get("~econ_m.sector_month", reader)
    except KeyError:
        return out
    for j, s in enumerate(SECTORS):
        row = (got.get("sectors") or {}).get(s) or {}
        out[j] = float(row.get("demand", 1.0))
    return out


def now_point(world, reader: str, label: str, inr_per_krs: float, peg: float = 1.0) -> dict:
    """The drivers' month as the price block reads it (the World's `drivers.month`, the function's value when the path is not there): WPI in
    Kerala rupees (A-MO6), INR/USD and the border prices. `peg` (A-TD-3b, trade link `fx_prices`): the RBK's peg factor (1.0 = par, 1.1 =
    the Kerala rupee 10% cheaper), applied to both the India-priced WPI and the rupee price of the dollar, so a devaluation raises home
    prices of what is bought from India and abroad. 1.0 leaves every price as before."""
    try:
        m = world.get("drivers.month", reader)
    except KeyError:
        m = drivers.month(label)
    g = float(peg)
    return {"wpi": float(m["wpi_india"]) * g / float(inr_per_krs), "inr_usd": float(m["inr_usd"]) * g, "prices": dict(m["prices"])}


def cost_push(world, reader: str, label: str, view) -> np.ndarray | None:
    """T-0057 (L02, A-LB-10): P_s x gap_s ^ (omega x beta_s) for the non-traded sectors with an organised wage, gap_s = labour's sector wage index over the CPI
    since the handover (`~labour.month`). None before push_from or when labour has not published (the twin's CPI is canon's before 1952)."""
    from .labour import config as labour_config
    cp = labour_config()["cost_push"]
    if label < cp["push_from"]:
        return None
    try:
        gap = (world.get("~labour.month", reader) or {}).get("real_wage_gap")
    except KeyError:
        return None
    if not gap:
        return None
    out = np.ones(len(SECTORS))
    for j, s in enumerate(SECTORS):
        if s in cp["sectors"] and s in gap:
            out[j] = float(gap[s]) ** (float(cp["omega"]) * float(view.cal.beta[j]))
    return out


def india_dom(label: str, now: dict, base: dict, cfg: dict) -> float | None:
    """A-EC-P2 (T-0121, with A-EC-P1): from the year India's deflator moves with the RBI wholesale index (econ_pipeline.yaml
    sovereign.india_prices.from), India's price change after the switch reaches the consumer basket at `dom_passthrough_after`
    (1.0) instead of A-BK-6b's 0.27: dom = (WPI at switch / WPI at handover)^0.27 x (WPI now / WPI at switch)^after. None before the switch
    (the caller's own A-BK-6b rule, so every month to then is as approved)."""
    after = cfg.get("dom_passthrough_after")
    if not after:
        return None
    pp = yamlcache.load((paths.SIM / "params" / "econ_pipeline.yaml")) or {}
    y0 = int(((pp.get("sovereign") or {}).get("india_prices") or {}).get("from", 9999))
    if int(label[:4]) < y0:
        return None
    m = drivers.month(f"{y0 - 1}-12")
    w_sw = float(m["wpi_india"])                                  # Kerala rupee at par with the rupee to the switch (A-MO6)
    lam = float(cfg["dom_passthrough"]["value"])
    return (w_sw / float(base["wpi"])) ** lam * (float(now["wpi"]) / w_sw) ** float(after["value"])


def price_month(world, reader: str, tick: Tick, base: dict, premium: float, inr_per_krs: float, view=None, peg: float = 1.0) -> dict | None:
    """One month's basket prices relative to `base` ({"wpi", "inr_usd", "prices", "premium"}). None if the year has no plan."""
    view = view if view is not None else world.by_key["econ"].plan_view(world, tick.year, replan=True)
    if view is None:
        return None
    cfg = monthly.money_config()
    now = now_point(world, reader, tick.label, inr_per_krs, peg)
    premium_rel = (1.0 + float(premium)) / (1.0 + float(base["premium"]))
    demand = demand_vector(world, reader)
    P = monthly.sector_prices(view.par, view.cal.nt, now, base, premium_rel, demand, cfg, push=cost_push(world, reader, tick.label, view),
                              dom=india_dom(tick.label, now, base, cfg))
    head, q = monthly.cpi_relative(P, view.cal, view.par)
    return {"P": P, "head": head, "quintile": q, "now": now, "demand": demand, "premium_rel": premium_rel}


class MoneyV2(BaseEngine):
    """The shadow twin: 1950-51, conditioned to the canon CPI; off outside."""
    key = "money_v2"
    cadence = frozenset({"M"})
    phase = "market"
    after = ("money",)
    reads = ("money.month", "agriculture.food", "drivers.month", "~econ_m.sector_month", "~labour.month")
    writes = ()

    def __init__(self) -> None:
        self.base: dict | None = None
        self.cpi0: float | None = None
        self.wedges: dict[str, float] = {}
        self.clashes: list[dict] = []
        self.last: dict | None = None
        self.stepped = False
        self.canon = None                              # a CanonSource, read lazily (the approved CPI series)
        self._view = None                              # the last plan seen: econ plans in the public phase, after this engine, in January

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        view = world.by_key["econ"].plan_view(world, tick.year, replan=False) or self._view
        if view is None:                               # January 1950: no plan exists before econ's own step; the twin starts in February
            return Result()
        self._view = view
        self.stepped = True
        legacy = world.get("money.month", self.key)
        food = world.get("agriculture.food", self.key)
        premium = float(food["open_market_premium"])
        # T-0065 item 7: the target is the approved series (canon's CPI, the one the end-1951 World carries), not the fresh replay's legacy CPI, which
        # differs from it where the legacy engine has not loaded the drivers' anchors (T-0056 finding 2). Fallback: the legacy value, if the month is not covered.
        if self.canon is None:
            self.canon = CanonSource()
        approved = canon_cpi(self.canon, tick.label)
        canon_cpi_now = float(approved) if approved is not None else float(legacy["cpi_kerala"])
        if self.base is None:
            m = drivers.month(tick.label)
            self.base = {"wpi": float(m["wpi_india"]), "inr_usd": float(m["inr_usd"]), "prices": dict(m["prices"]), "premium": premium}
            self.cpi0 = canon_cpi_now
        out = price_month(world, self.key, tick, self.base, premium, 1.0, view=view)
        if out is None:
            return Result()
        raw = self.cpi0 * out["head"]
        wedge = canon_cpi_now / raw
        lo, hi = conditioning_bounds()
        if not (lo <= wedge <= hi):
            self.clashes.append({"label": tick.label, "wedge": wedge, "bounds": [lo, hi], "used": True})
        self.wedges[tick.label] = wedge
        self.last = {"label": tick.label, "cpi": raw * wedge, "raw": raw, "wedge": wedge}
        return Result(assumptions=["A-BK-6", "A-BK-6b"] if tick.month == 1 else [])

    def export_state(self) -> dict:
        """What the main engine takes at 1952-01: the last wedge, for its record. The main engine builds its own base (the handover month's
        drivers, the legacy engine's premium and canon CPI), the same on a World the twin never ran on."""
        if not self.stepped or self.last is None:
            return {}
        return {"last_label": self.last["label"], "last_wedge": self.last["wedge"], "clashes": len(self.clashes)}

    def import_v2_state(self, state: dict) -> None:
        pass
