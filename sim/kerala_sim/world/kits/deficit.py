"""Deficit financing waterfall (T-0078 item 3, 1952 proposal E1 (a), approved).

A planned deficit is paid in this order: (1) the reserve, down to a floor of `floor_months` months of imports; (2) rupee market loans, a debt
stock at the bank rate plus a spread; (3) Reserve Bank ways and means, capped by law at `wm_cap_share` of the year's revenue, which adds to
the money supply. Any remainder beyond the cap is returned as `unfunded` (the treasury overdraft the ledger declares).
Pure functions; the government engine calls `waterfall`, the ledger posts the legs. All numbers are Claude's (weak): A-DF1..A-DF4 in sim/ENGINES.md.
"""
from __future__ import annotations

DEFAULTS = {"floor_months": 6.0, "spread": 0.01, "wm_cap_share": 0.10, "wm_rate": 0.035, "market_term_years": 10.0, "treasury_buffer_months": 1.0,
            "print_remainder": True, "adhoc_rate": 0.01, "leak_share": 0.8, "leak_half_life_months": 6.0}


def monetary_leak(excess_lakh: float, new_rbk_credit_lakh: float, cfg: dict | None = None) -> tuple[float, float]:
    """A-DF8 (Claude, the user's go-ahead 2026-11-01): the monetary approach to the balance of payments under the peg. New RBK credit to the
    government (ways and means and ad hoc bills; market loans create no money) adds `leak_share` of itself to an excess money stock, the part
    money demand does not absorb; the public spends the excess on imports with a half-life of `leak_half_life_months`, so the RBK's reserves
    fall by it. Returns (this month's leak, the excess left)."""
    c = {**DEFAULTS, **(cfg or {})}
    ex = max(0.0, float(excess_lakh)) + float(c["leak_share"]) * max(0.0, float(new_rbk_credit_lakh))
    leak = ex * (1.0 - 0.5 ** (1.0 / float(c["leak_half_life_months"])))
    return leak, ex - leak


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


def waterfall_deposits(deficit_lakh: float, gov_deposits_lakh: float, cover_months: float | None, revenue_lakh: float, spending_lakh: float,
                       market_capacity_lakh: float, wm_outstanding_lakh: float = 0.0, cfg: dict | None = None) -> dict:
    """Claude's reading of E1 (a) (T-0078 item 3, A-DF6): the reserves are the Reserve Bank's, so "the reserve first" is the government's own cash.
    (1) the treasury's deposits at the RBK, down to a working buffer, while the RBK's cover is at least `floor_months` (a monetary limit, not a
    claim on the reserves); (2) rupee market loans up to `market_capacity_lakh`; (3) RBK ways and means, the outstanding advance capped at
    `wm_cap_share` of revenue; (4) the rest: with `print_remainder` (the user's choice, 2026-11-01, A-DF7) the RBK takes ad hoc treasury bills
    for it (`monetised`, money creation, no cap), otherwise it stays `unfunded` (the declared overdraft)."""
    c = {**DEFAULTS, **(cfg or {})}
    d = max(0.0, float(deficit_lakh))
    open_ = cover_months is None or float(cover_months) >= c["floor_months"]
    buffer = c["treasury_buffer_months"] * max(0.0, float(spending_lakh)) / 12.0
    from_dep = min(d, max(0.0, float(gov_deposits_lakh) - buffer)) if open_ else 0.0
    rest = d - from_dep
    market = min(rest, max(0.0, float(market_capacity_lakh)))
    room = max(0.0, c["wm_cap_share"] * max(0.0, float(revenue_lakh)) - max(0.0, float(wm_outstanding_lakh)))
    wm = min(rest - market, room)
    left = max(0.0, rest - market - wm)
    printed = left if c["print_remainder"] else 0.0
    return {"deposits": round(from_dep, 6), "market": round(market, 6), "ways_and_means": round(wm, 6), "monetised": round(printed, 6),
            "unfunded": round(left - printed, 6),
            "buffer_lakh": round(buffer, 6), "wm_room_lakh": round(room, 6), "deposit_draw_open": bool(open_)}


def apply_equalisation_to_subsidy(subsidy_lakh: float, account_balance: float) -> tuple[float, float, float]:
    """T-0081 item 4 (C2): Pay subsidy from food price-equalisation account first.
    Returns (remaining_subsidy_lakh, drawn_lakh, new_account_balance)."""
    bal = max(0.0, float(account_balance))
    sub = max(0.0, float(subsidy_lakh))
    drawn = min(sub, bal)
    return round(sub - drawn, 6), round(drawn, 6), round(bal - drawn, 6)

