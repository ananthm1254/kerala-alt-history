"""The ration subsidy (T-0078 item 4, 1952 proposal E2 (a)): cost = max(0, source price - issue price) x rationed quantity.

Prices in Rs per maund, quantities in thousand maunds, cost in Rs lakh (1 lakh = 100 thousand, so Rs/maund x thousand maunds / 100).
The source price is the procurement price for the levied share and the import price for the rest (A-RT3, weak).
"""
from __future__ import annotations


def cost_lakh(issue_price: float, procurement_price: float, import_price: float, rationed_k_maunds: float, procured_share: float = 0.5) -> float:
    """The year's budget line for the ration, Rs lakh."""
    src = procured_share * float(procurement_price) + (1.0 - procured_share) * float(import_price)
    return max(0.0, src - float(issue_price)) * max(0.0, float(rationed_k_maunds)) / 100.0


# ---- T-0078 item 4 (E2): the monthly ration line from the engines' own series (A-RT4..A-RT6, weak)
MAUNDS_PER_TONNE = 26.8                  # 1 maund = 37.32 kg
DEFAULTS = {"handling_margin": 0.05, "procured_share": 0.30, "start_cost_share": 1.0, "start_premium": 0.03}


def economic_cost_rs_maund(import_rs_per_tonne: float, open_market_premium: float = 0.0, cfg: dict | None = None) -> float:
    """What a maund of ration rice costs the state, Rs: the import-parity price (the world rice series at the exchange rate, as the import post
    prices it), the procured share bought at the domestic price (parity x (1 + the open-market premium)), plus a handling margin."""
    c = {**DEFAULTS, **(cfg or {})}
    parity = float(import_rs_per_tonne) / MAUNDS_PER_TONNE
    w = float(c["procured_share"])
    return ((1.0 - w) * parity + w * parity * (1.0 + max(0.0, float(open_market_premium)))) * (1.0 + float(c["handling_margin"]))


def start_issue_price(import_rs_per_tonne_1951_12: float, cfg: dict | None = None) -> float:
    """The issue price at 1951-12: `start_cost_share` (100%: cost recovery, A-RT1) of that month's economic cost (A-RT1, weak, NEEDS-DATA)."""
    c = {**DEFAULTS, **(cfg or {})}
    return float(c["start_cost_share"]) * economic_cost_rs_maund(import_rs_per_tonne_1951_12, c["start_premium"], c)


def month_line(need_t: float, ration_share: float, rationing: bool, issue_price: float, import_rs_per_tonne: float, premium: float,
               cfg: dict | None = None) -> dict:
    """One month: the rationed quantity (ration_share x the month's need while rationing), its economic cost, and the subsidy
    (economic cost - issue price) x quantity, Rs lakh."""
    qty = float(ration_share) * float(need_t) if rationing else 0.0
    cost = economic_cost_rs_maund(import_rs_per_tonne, premium, cfg)
    sub = max(0.0, cost - float(issue_price)) * qty * MAUNDS_PER_TONNE / 1e5
    return {"quantity_t": round(qty, 3), "economic_cost_rs_maund": round(cost, 4), "issue_price": round(float(issue_price), 4), "subsidy_lakh": round(sub, 6)}
