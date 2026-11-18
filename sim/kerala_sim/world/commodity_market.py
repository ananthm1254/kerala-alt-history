"""D22 G7: commodity markets (D22 14). Pure: floats and dicts in, dicts out; the finance engine passes the live prices (the commodities
kit's, already damped by hedging), the carrying cost, the levers and a private rng.

Per commodity and month:
  storage (A-FS-K2): the stock S solving the competitive-storage complementarity
      E[p'](S) (1 - waste) / (1 + carry) - p(S) <= 0,  S >= 0,  with equality when S > 0,
  where p(S) = p_live x exp((S - S_prev) / (depth q)) and E[p'](S) = (1 + (1 - kappa)(p_live - 1)) x exp(-release x S / (depth q)),
  prices relative to the 12-month mean and q the monthly crop. The left side falls in S, so bisection finds the unique root;
  futures (A-FS-K3): open interest of hedgers and speculators, the basis, the top trader's share and a corner hazard; a ban closes it;
  schemes (A-FS-K4): a floor and ceiling defended from a stock and a fund; Salant's attack collapses a scheme whose stock is too low.
"""
from __future__ import annotations

import math
from pathlib import Path

import yaml

from .. import paths
from kerala_sim import yamlcache

PARAMS_PATH = paths.SIM / "params" / "finance" / "commodities.yaml"


def load_params(path: Path = PARAMS_PATH) -> dict:
    return yamlcache.load(Path(path))


def months_between(a: str, b: str) -> int:
    ya, ma = map(int, a.split("-"))
    yb, mb = map(int, b.split("-"))
    return (yb - ya) * 12 + (mb - ma)


def arbitrage_gap(S: float, S_prev: float, r_live: float, q: float, lev: dict, release: float) -> tuple[float, float, float]:
    """(gap, p(S), E p'(S)): gap = E p' (1 - w) / (1 + c) - p, all relative to the 12-month mean; c and w monthly."""
    d = lev["depth"] * q
    p = r_live * math.exp((S - S_prev) / d)
    ep = (1.0 + (1.0 - lev["kappa"]) * (r_live - 1.0)) * math.exp(-release * S / d)
    gap = ep * (1.0 - lev["waste"] / 12.0) / (1.0 + lev["carry"] / 12.0) - p
    return gap, p, ep


def storage(S_prev: float, r_live: float, q: float, lev: dict, par: dict) -> dict:
    """Competitive storage (A-FS-K2): the stock that leaves no profitable arbitrage, by bisection on [0, max_months x q]."""
    st = par["storage"]
    rel = float(st["release"])
    hi = float(st["max_months"]) * q
    g0, p0, e0 = arbitrage_gap(0.0, S_prev, r_live, q, lev, rel)
    if g0 <= 0:
        return {"stock": 0.0, "price": p0, "expected": e0, "gap": g0, "stockout": True}
    ghi, _, _ = arbitrage_gap(hi, S_prev, r_live, q, lev, rel)
    if ghi >= 0:
        S = hi
    else:
        lo = 0.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if arbitrage_gap(mid, S_prev, r_live, q, lev, rel)[0] > 0:
                lo = mid
            else:
                hi = mid
        S = 0.5 * (lo + hi)
    g, p, e = arbitrage_gap(S, S_prev, r_live, q, lev, rel)
    return {"stock": S, "price": p, "expected": e, "gap": g, "stockout": False}


def futures(good: dict, label: str, r: float, trend: float, stock_months: float, carry: float, top_prev: float, lev: dict, par: dict,
            eps: float, u: float, suspended: bool) -> dict:
    """Open interest (tonnes), basis and the corner draw (A-FS-K3)."""
    f = par["futures"]
    if lev.get("ban") or label < good["futures_from"] or suspended:
        return {"open": False, "oi_hedgers": 0.0, "oi_speculators": 0.0, "basis": None, "top": top_prev, "corner_hazard": 0.0,
                "corner": False, "banned": bool(lev.get("ban")), "suspended": suspended}
    ramp = min(1.0, max(0, months_between(good["futures_from"], label)) / float(f["ramp_months"]))
    oi = float(f["max_share"]) * ramp * good["crop_t"]
    conv = float(f["conv_yield"]) * math.exp(-stock_months)       # convenience yield falls as stocks rise (Kaldor-Working)
    basis = (carry - conv) / 12.0                                  # one month's carry less convenience, relative to spot
    h = float(f["hedge_share"]) * oi
    s = (1.0 - float(f["hedge_share"])) * oi * (1.0 + float(f["k_trend"]) * abs(trend) + float(f["k_basis"]) * abs(basis))
    top = float(f["top_mean"]) + float(f["top_rho"]) * (top_prev - float(f["top_mean"])) + float(f["top_sd"]) * eps
    top = min(0.9, max(0.02, top))
    haz = float(f["corner_base"]) * math.exp(float(f["corner_k"]) * max(0.0, top - 0.3)) * lev.get("corner_mult", 1.0)
    return {"open": True, "oi_hedgers": h, "oi_speculators": s, "basis": basis, "top": top, "corner_hazard": haz, "corner": u < haz,
            "banned": False, "suspended": False}


def new_scheme(lev: dict, q: float) -> dict:
    return {"status": "on", "stock": lev["stock_months"] * q, "fund": lev["fund"], "bought": 0.0, "sold": 0.0, "since": None}


def scheme_step(sc: dict, r: float, expected: float, q: float, value_per_t: float, lev: dict, par: dict) -> dict:
    """One month of a buffer-stock scheme (A-FS-K4). r and expected are relative to the scheme's base. Returns the event, if any."""
    if sc["status"] != "on":
        return {}
    d = lev["depth"] * q
    ceiling, floor = lev["ceiling"], lev["floor"]
    # Salant: an expected price above the ceiling and too little stock to hold it for attack_months -> the whole stock is bought now
    if expected > ceiling:
        excess = d * math.log(expected / ceiling)                   # tonnes a month needed to hold the ceiling
        if sc["stock"] < float(par["scheme"]["attack_months"]) * excess:
            sold = sc["stock"]
            sc["fund"] += sold * value_per_t * ceiling / 1e5
            sc["sold"] += sold
            sc["stock"], sc["status"] = 0.0, "collapsed"
            return {"kind": "salant_attack", "sold_t": sold, "expected": expected, "ceiling": ceiling}
    if r > ceiling:
        x = d * math.log(r / ceiling)
        x = min(x, sc["stock"])
        sc["stock"] -= x
        sc["sold"] += x
        sc["fund"] += x * value_per_t * ceiling / 1e5
        if sc["stock"] <= 1e-9:
            sc["status"] = "collapsed"
            return {"kind": "stock_exhausted"}
    elif r < floor:
        x = d * math.log(floor / r)
        cost = x * value_per_t * floor / 1e5
        if cost > sc["fund"]:
            x = sc["fund"] / (value_per_t * floor / 1e5)
            sc["stock"] += x
            sc["bought"] += x
            sc["fund"] = 0.0
            sc["status"] = "collapsed"
            return {"kind": "fund_exhausted"}
        sc["stock"] += x
        sc["bought"] += x
        sc["fund"] -= cost
    return {}


def defended_price(r: float, sc: dict | None, lev: dict) -> float:
    """The price a running scheme holds: clipped to [floor, ceiling]; a collapsed or absent scheme leaves the market price."""
    if not sc or sc.get("status") != "on":
        return r
    return min(max(r, lev["floor"]), lev["ceiling"])
