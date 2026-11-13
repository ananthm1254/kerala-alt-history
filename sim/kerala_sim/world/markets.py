"""D17 W2: the commodity market model (design D17 4.4 (a)). Pure functions, no state, no draws.

One large supplier in a log-linear market. Kerala's shipments of a good change by `q` (a fraction, alternate over twin minus one). With `s` Kerala's share of
world exports, `eta` the world demand elasticity (a positive number: the size of the fall in quantity demanded for a 1% rise in price) and `eps` the supply
elasticity of the other producers, the world price moves by

    p = - s q / (eta + (1 - s) eps)                     (A-WD5, A-WD-M5)

Derivation: the market clears at  -eta p = s q + (1 - s) eps p  (Kerala's change in supply plus the others' response equals the change in demand), so
p (eta + (1-s) eps) = - s q. The elasticities each have a short-run and a long-run value; tree crops respond over years, so the value used after `k` years
of a lasting deviation moves linearly from the short-run to the long-run value over `ramp` years (A-WD-M6).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Good:
    name: str
    eta_sr: float
    eta_lr: float
    eps_sr: float
    eps_lr: float
    ramp: float            # years for the supply (and demand) response to go from short run to long run
    grade: str             # A sourced for the world market, B sourced for part of it or read in a summary, C analogue, W weak: a stated range
    note: str = ""


def blend(sr: float, lr: float, k: float, ramp: float) -> float:
    """The elasticity after `k` years of the deviation: linear from the short-run to the long-run value over `ramp` years."""
    if ramp <= 0:
        return lr
    f = min(1.0, max(0.0, k / ramp))
    return sr + (lr - sr) * f


def price_delta(s: float, q: float, eta: float, eps: float) -> float:
    """p = - s q / (eta + (1 - s) eps). `s` in [0, 1], `q` a fraction (0.1 = ten per cent more shipped). Returns a fraction."""
    if not 0.0 <= s <= 1.0:
        raise ValueError(f"share out of range: {s}")
    den = eta + (1.0 - s) * eps
    if den <= 0:
        raise ValueError("demand and supply elasticities must not both be zero")
    return -s * q / den


def good_price_delta(g: Good, s: float, q: float, k: float) -> float:
    """The price delta for a good after `k` years of the deviation (k = 0 is the short run)."""
    return price_delta(s, q, blend(g.eta_sr, g.eta_lr, k, g.ramp), blend(g.eps_sr, g.eps_lr, k, g.ramp))


def value_flows(s: float, q: float, eta: float, eps: float) -> dict:
    """Check V5 (adding up), as changes in value on a world market whose base value is 1. Kerala ships `s` of it. Returns the price delta, the change in
    what Kerala earns, in what the other producers earn, and in what the importers spend; the last equals the sum of the first two (the market clears)."""
    p = price_delta(s, q, eta, eps)
    kerala = s * ((1 + p) * (1 + q) - 1)
    others = (1 - s) * ((1 + p) * (1 + eps * p) - 1)
    imports = (1 + p) * (1 - eta * p) - 1
    return {"p": p, "kerala": kerala, "others": others, "imports": imports, "gap": imports - (kerala + others)}
