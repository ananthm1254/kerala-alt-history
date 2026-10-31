"""Deficit financing waterfall (T-0078 item 3, 1952 proposal E1 (a), approved).

A planned deficit is paid in this order: (1) the reserve, down to a floor of `floor_months` months of imports; (2) rupee market loans, a debt
stock at the bank rate plus a spread; (3) Reserve Bank ways and means, capped by law at `wm_cap_share` of the year's revenue, which adds to
the money supply. Any remainder beyond the cap is returned as `unfunded` (the treasury overdraft the ledger declares).
Pure functions; the government engine calls `waterfall`, the ledger posts the legs. All numbers are Claude's (weak): A-DF1..A-DF4 in sim/ENGINES.md.
"""
from __future__ import annotations

DEFAULTS = {"floor_months": 6.0, "spread": 0.01, "wm_cap_share": 0.10, "wm_rate": 0.035}


def waterfall(deficit_lakh: float, reserves_lakh: float, monthly_imports_lakh: float, revenue_lakh: float, market_capacity_lakh: float | None = None,
              cfg: dict | None = None) -> dict:
    """Split ``deficit_lakh`` (Rs lakh) over the three sources. ``market_capacity_lakh`` (optional) bounds what the market lends in the year."""
    c = {**DEFAULTS, **(cfg or {})}
    d = max(0.0, float(deficit_lakh))
    floor = c["floor_months"] * max(0.0, float(monthly_imports_lakh))
    from_reserve = min(d, max(0.0, float(reserves_lakh) - floor))
    rest = d - from_reserve
    cap_mkt = float("inf") if market_capacity_lakh is None else max(0.0, float(market_capacity_lakh))
    wm_cap = c["wm_cap_share"] * max(0.0, float(revenue_lakh))
    # the market takes what it can; ways and means takes the rest up to its legal cap
    market = min(rest, cap_mkt)
    wm = min(rest - market, wm_cap)
    return {"reserve": round(from_reserve, 6), "market": round(market, 6), "ways_and_means": round(wm, 6),
            "unfunded": round(rest - market - wm, 6), "floor_lakh": round(floor, 6), "wm_cap_lakh": round(wm_cap, 6)}


def loan_rate(bank_rate: float, cfg: dict | None = None) -> float:
    """Rate on a new rupee market loan: the bank rate plus the spread (A-DF2)."""
    return float(bank_rate) + {**DEFAULTS, **(cfg or {})}["spread"]


def service_lakh(stock_lakh: float, rate: float) -> float:
    """A year's interest on the market-loan stock, charged in later budgets."""
    return max(0.0, float(stock_lakh)) * float(rate)
