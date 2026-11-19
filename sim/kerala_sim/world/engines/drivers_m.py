"""The month's exogenous drivers as World state (P2-3). Runs in every mode (real-world facts are the same in canon and
alternate months); emits no events, draws or indicators, so approved months stay identical. A-DR1..3."""
from __future__ import annotations

from .. import drivers
from ..contract import BaseEngine, Result, Tick


def world_price(world, tick: Tick) -> dict | None:
    """SL03: {drivers price key: real x (1 + worldmarkets' lagged delta)} for links.k8.price_goods where Kerala's decade share is over the
    line (data/world/kerala_export_shares.csv); None while the switch is off."""
    from .. import links as _lk
    kp = _lk.par(world, tick.label).get("k8") or {}
    if tick.year < int(float((kp.get("world_price") or {}).get("live_from", 9999))):
        return None
    wm = (getattr(world, "lag", {}) or {}).get("worldmarkets.month") or {}
    delta = wm.get("price_delta") or {}
    if not delta:
        return None
    import pandas as pd
    from . import worldmarkets as _wm
    over = {(r.good, r.period): bool(r.over_line) for r in pd.read_csv(_wm.SHARES).itertuples()}
    real = drivers.month(tick.label)["prices"]
    out = {}
    for g, key in (kp.get("price_goods") or {}).items():
        if g in delta and key in real and over.get((_wm.FAO_NAME.get(g, g), _wm.period_of(tick.year)), False):
            out[key] = float(real[key]) * (1.0 + float(delta[g]))
    return out or None


class Drivers(BaseEngine):
    key = "drivers"
    cadence = frozenset({"M"})
    writes = ("drivers.month",)
    reads = ("~worldmarkets.month",)                    # D41 SL03: in the lag for the world price link

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        d = drivers.month(tick.label)
        wp = world_price(world, tick)
        if wp:                                             # D41 SL03 (A-SL-3): growers see the world price Kerala's shipments move, while links.k8.world_price is live
            d = {**d, "prices_real": dict(d["prices"]), "prices": {**d["prices"], **wp}, "overrides": list(d["overrides"]) + ["A-SL-3"]}
        world.put("drivers.month", d, self.key)
        return Result(assumptions=["A-DR1", "A-DR2", "A-DR3"] + d["overrides"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return self.step(world, tick, [], None)
