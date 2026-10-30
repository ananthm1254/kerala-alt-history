"""Capacity stocks built by ordinary spending (T-0058, F01). Pure functions, no World.

A stock S (teachers, beds, dispensaries, road miles) is fed by the head's real spending: units added per month = k x real spending of the month, arriving after a
build lag L months, less depreciation delta a year. k is not a free number: the opening stock is in steady state at the opening real spending, so k = delta x S0 / spend0
(units per Rs lakh a year). The unit cost then cancels: extra real spending adds extra units at the opening average cost (A-FC-2). The queue is pre-filled with the steady
inflow, so with spending at its opening level the stock does not move.
"""
from __future__ import annotations


def new_stock(s0: float, delta: float, lag: int, spend0: float | None = None) -> dict:
    """State of one head: stock, the queue of units in the pipeline (oldest first), opening spending. `spend0` is the status-quo spending (A-FC-5,
    params); None falls back to the first month's spending, which makes that month's own budget the steady state (T-0064: a steered first
    year was then undone the next year, so the engine passes the parameter)."""
    inflow = delta * s0 / 12.0
    return {"stock": float(s0), "queue": [inflow] * int(lag), "spend0": None if spend0 is None else float(spend0), "s0": float(s0),
            "delta": float(delta), "lag": int(lag)}


def step(st: dict, real_spend_lakh_year: float) -> dict:
    """One month at the real spending rate (Rs lakh a year, at the opening price level). Returns the month's {stock, added, arrived, lost}."""
    if st["spend0"] is None:
        st["spend0"] = max(float(real_spend_lakh_year), 1e-9)
    k = st["delta"] * st["s0"] / st["spend0"]                         # units per Rs lakh of annual spending
    added = k * float(real_spend_lakh_year) / 12.0
    st["queue"].append(added)
    arrived = st["queue"].pop(0) if st["lag"] > 0 else st["queue"].pop()
    lost = st["stock"] * st["delta"] / 12.0
    st["stock"] += arrived - lost
    return {"stock": st["stock"], "added": added, "arrived": arrived, "lost": lost}


def power_shortfall(supply_mw: float, base_load_mw: float) -> float:
    """A-EM-W02: the share of the base load that cannot be served, max(0, 1 - supply / load)."""
    if base_load_mw <= 0.0:
        return 0.0
    return max(0.0, 1.0 - supply_mw / base_load_mw)
