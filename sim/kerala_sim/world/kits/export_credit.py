"""Export-linked credit (T-0112 step 4, C1; params/export_credit.yaml). Pure functions.

From `from` the RBK refinances bank loans taken against export orders at a concessional rate, by rule. For a sector s with export share x_s:

    take-up_s   = min(1, take-up(t) * x_s / ref_export_share)         take-up(t): 0.30 for 12 months, then linear to 0.60 at month 36
    demand_s    = financed_share * take-up_s * (monthly exports_s) * loan_months      the refinance outstanding, Rs lakh
    scale       = min(1, ceiling / sum demand_s)                       the ceiling on the RBK's refinance binds every sector alike
    cost cut_s  = gap_cut * (lending rate - bank rate) * financed_share * take-up_s * scale * x_s     taken off the credit rate in the firm's hurdle

The cut is a cost-of-finance subsidy on the financed share of the export orders; the firms engine's own response (investment, entry) carries it to exports.
"""
from __future__ import annotations

from functools import lru_cache

import yaml

from ... import paths
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "export_credit.yaml"


@lru_cache(maxsize=1)
def cfg() -> dict:
    return dict(yamlcache.load(PATH))


def months_since(label: str, start: str) -> int:
    return (int(label[:4]) - int(start[:4])) * 12 + int(label[5:7]) - int(start[5:7])


def takeup(label: str, c: dict | None = None) -> float:
    """The eligible firms' take-up in the month: 0 before `from`, then the first-year rate, rising to the final rate."""
    c = c or cfg()
    if label < c["from"]:
        return 0.0
    k = months_since(label, c["from"])
    a, b = float(c["takeup_first"]), float(c["takeup_final"])
    f0, f1 = int(c["takeup_flat_months"]), int(c["takeup_ramp_end_months"])
    if k < f0:
        return a
    return a + (b - a) * min(1.0, (k - f0) / max(f1 - f0, 1))


def ceiling(label: str, row_annual_lakh: float, c: dict | None = None) -> float:
    """The ceiling on the RBK's refinance outstanding, Rs lakh: ceiling_share x the previous year's rest-of-world exports, at phase_first_share for the first months."""
    c = c or cfg()
    phase = float(c["phase_first_share"]) if months_since(label, c["from"]) < int(c["phase_first_months"]) else 1.0
    return float(c["ceiling_share"]) * float(row_annual_lakh) * phase


def compute(label: str, lending_rate: float, bank_rate: float, export_share: dict, exports_lakh: dict, row_annual_lakh: float = 0.0, c: dict | None = None) -> dict:
    """{active, by_sector: {s: cost cut on the credit rate}, takeup: {s}, financed_fraction: {s}, outstanding_lakh, demand_lakh, scale, ceiling_lakh, exports_financed_lakh}.
    ``export_share`` {sector: x_s}; ``exports_lakh`` {sector: the sector's exports in the month, Rs lakh}; ``row_annual_lakh`` the previous year's rest-of-world exports."""
    c = c or cfg()
    if label < c["from"]:
        return {"active": False, "by_sector": {}, "takeup": {}, "financed_fraction": {}, "outstanding_lakh": 0.0, "demand_lakh": 0.0, "scale": 1.0, "ceiling_lakh": 0.0, "exports_financed_lakh": 0.0}
    t = takeup(label, c)
    take = {s: min(1.0, t * float(x) / float(c["ref_export_share"])) for s, x in export_share.items()}
    fs, lm = float(c["financed_share"]), float(c["loan_months"])
    demand = {s: fs * take[s] * float(exports_lakh.get(s, 0.0)) * lm for s in take}
    total = sum(demand.values())
    cap = ceiling(label, row_annual_lakh, c)
    scale = min(1.0, cap / total) if total > 0 else 1.0
    gap = max(0.0, float(lending_rate) - float(bank_rate)) * float(c["gap_cut"])
    frac = {s: fs * take[s] * scale for s in take}
    return {"active": True, "by_sector": {s: gap * frac[s] * float(export_share[s]) for s in take}, "takeup": take, "financed_fraction": frac,
            "outstanding_lakh": total * scale, "demand_lakh": total, "scale": scale, "ceiling_lakh": cap,
            "exports_financed_lakh": sum(frac[s] * float(exports_lakh.get(s, 0.0)) for s in take)}
