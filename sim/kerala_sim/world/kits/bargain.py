"""Wage bargaining by unit (T-0057, L01 L02 A04). Pure functions; no World.

A bargaining unit meets its employers in rounds. Demand d (what the union asks): the price rise since the last settlement, plus a share of the
profit signal, scaled by militancy. Offer o (what the employers can pay): a share of the price rise, scaled by the capacity to pay. The settlement is
the Nash split w = o + b (d - o), b the union's bargaining power. The bargain FAILS with probability p = 1 - (1 - p0) exp(-k m density gap / g0): a strike,
whose length grows with the gap and falls with the union's strike fund. All coefficients are weak (A-LB-1 to A-LB-8, params/labour.yaml).
"""
from __future__ import annotations

import math


def demand(p: dict, pi: float, cap: float, m: float) -> float:
    """A-LB-1: what the union asks."""
    return max(0.0, (pi + p["profit_share"] * max(0.0, cap - 1.0)) * (1.0 - p["mil_weight"] + p["mil_weight"] * m))


def offer(p: dict, pi: float, cap: float) -> float:
    """A-LB-2: what the employers offer: a share of the price rise, scaled by the capacity to pay (the sector's output over its recent mean)."""
    return max(0.0, pi * p["employer_passthrough"] * min(p["cap_hi"], max(p["cap_lo"], cap)))


def power(p: dict, density: float, m: float) -> float:
    """A-LB-3: the union's Nash weight."""
    return min(p["b_hi"], max(p["b_lo"], p["b0"] + p["b_density"] * density * m))


def p_fail(p: dict, d: float, o: float, density: float, m: float) -> float:
    """A-LB-4: the probability the round fails (a strike)."""
    gap = max(0.0, d - o)
    return 1.0 - (1.0 - p["p0"]) * math.exp(-p["k"] * m * density * gap / p["gap0"])


def strike_days(p: dict, d: float, o: float, density: float) -> float:
    """A-LB-5: the strike's length: more with a wider gap, less with a bigger fund (a fund of `density` x `fund_weeks` weeks)."""
    gap = max(0.0, d - o)
    days = p["days0"] * (1.0 + gap / p["gap0"]) / (1.0 + density * p["fund_weeks"])
    return min(p["days_max"], max(p["days_min"], days))


def settle(p: dict, d: float, o: float, b: float, struck: bool) -> float:
    """A-LB-3: the settled rise (a strike buys the union a little more bargaining weight)."""
    bb = min(p["b_hi"], b + (p["strike_bonus"] if struck else 0.0))
    return o + bb * max(0.0, d - o)


def agri_tightness(demand_now: float, demand_mean: float, supply_ratio: float) -> float:
    """A-LB-6 (A04): harvest labour demand over its recent mean, over the growth of the rural labour supply since the handover."""
    return (demand_now / max(demand_mean, 1e-9)) / max(supply_ratio, 1e-9)


def agri_wage_step(p: dict, w_prev: float, cpi_rel: float, tight: float) -> float:
    """A-LB-6: the agricultural wage index moves toward cpi_rel x tightness^eps by the adjustment share each month."""
    target = cpi_rel * tight ** p["agri_eps"]
    return w_prev + p["agri_adjust"] * (target - w_prev)


def unemployment_rate(labour_force_k: float, employed_k: float) -> float:
    """A-LB-7: open unemployment = the labour force not in work in the plan's sector allocation, as a share of the force."""
    if labour_force_k <= 0.0:
        return 0.0
    return min(1.0, max(0.0, 1.0 - employed_k / labour_force_k))
