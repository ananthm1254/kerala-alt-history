"""The ration subsidy (T-0078 item 4, 1952 proposal E2 (a)): cost = max(0, source price - issue price) x rationed quantity.

Prices in Rs per maund, quantities in thousand maunds, cost in Rs lakh (1 lakh = 100 thousand, so Rs/maund x thousand maunds / 100).
The source price is the procurement price for the levied share and the import price for the rest (A-RT3, weak).
"""
from __future__ import annotations


def cost_lakh(issue_price: float, procurement_price: float, import_price: float, rationed_k_maunds: float, procured_share: float = 0.5) -> float:
    """The year's budget line for the ration, Rs lakh."""
    src = procured_share * float(procurement_price) + (1.0 - procured_share) * float(import_price)
    return max(0.0, src - float(issue_price)) * max(0.0, float(rationed_k_maunds)) / 100.0
