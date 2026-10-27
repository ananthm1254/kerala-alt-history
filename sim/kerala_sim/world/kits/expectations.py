"""Adaptive expectations (T-0062 item 4; D10 M-2, A-EM1). One rule: expected <- expected + lam x (actual - expected).

lam is a monthly weight in (0, 1]: 1/12 means the expectation closes about 63% of a gap in a year. Households (consumption smoothing, A-EM1), firms (investment) and unions (the
T-0057 labour engine uses the price rise since the last settlement, which is the lam = 1 limit over the round) each hold one with their own parameter (params/expectations.yaml).
"""
from __future__ import annotations


def update(expected: float, actual: float, lam: float) -> float:
    """expected + lam x (actual - expected); lam outside (0, 1] is an error."""
    if not 0.0 < lam <= 1.0:
        raise ValueError(f"lam must be in (0, 1], got {lam}")
    return expected + lam * (actual - expected)


def path(start: float, actuals: list[float], lam: float) -> list[float]:
    """The expectation after each of `actuals`."""
    out, e = [], start
    for a in actuals:
        e = update(e, a, lam)
        out.append(e)
    return out


def smoothed_consumption(income: float, expected_income: float, base: float, weight: float = 0.3) -> float:
    """A-EM1 (D2 section 6.2): c = base + weight x (income - expected income): the monthly consumption moves 30% of the gap of income from its expected level."""
    return base + weight * (income - expected_income)
