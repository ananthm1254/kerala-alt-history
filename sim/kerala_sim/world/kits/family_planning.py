"""Family planning (T-0125 step 7; P1 (b), approved 2026-11-14). A pure function of the year and the population: no state of its own.

Couple-years of protection (CYP) in year y = clinics(y) x acceptors a clinic x CYP an acceptor + the sterilised couples still in the
reproductive ages (each new sterilisation adds one, the stock loses `sterilised_attrition_pa` a year). Protection in year y averts
`births_averted_per_cyp` births in year y + 1. The averted share of the reference births (population x `cbr_ref_per_1000`) is spread over
the communities by relative uptake, so the demography engine multiplies each group's fertility offset by (1 - its share) (A-FP1..A-FP8).
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import yaml

from ... import paths
from kerala_sim import yamlcache

GROUPS = ("hindu", "christian", "muslim")


@lru_cache(maxsize=1)
def cfg() -> dict:
    return yamlcache.load((paths.SIM / "params" / "family_planning.yaml")) or {}


def _by_year(table: dict, y: int) -> float:
    """The table's value for year y; before its first year 0, after its last year the last value (it holds)."""
    keys = sorted(int(k) for k in table)
    if not keys or y < keys[0]:
        return 0.0
    k = max(x for x in keys if x <= y)
    return float(table[k] if k in table else table[str(k)])


def protection(y: int, c: dict | None = None) -> dict:
    """Clinics, new acceptors, sterilised stock and CYP in year y."""
    c = c or cfg()
    y0 = int(c.get("from_year", 9999))
    if y < y0:
        return {"clinics": 0.0, "acceptors": 0.0, "sterilised": 0.0, "cyp": 0.0}
    stock = 0.0
    for t in range(y0, y + 1):
        stock = stock * (1.0 - float(c["sterilised_attrition_pa"])) + _by_year(c["sterilisations_by_year"], t)
    clinics = _by_year(c["clinics_by_year"], y)
    acc = clinics * float(c["clinic_acceptors_per_year"])
    cyp = acc * float(c["clinic_cyp_per_acceptor"]) + stock
    return {"clinics": clinics, "acceptors": acc + _by_year(c["sterilisations_by_year"], y), "sterilised": stock, "cyp": cyp}


def factors(y: int, group_pop: np.ndarray, c: dict | None = None) -> tuple[np.ndarray, dict]:
    """The (3,) fertility multipliers for (hindu, christian, muslim) in year y and a report. `group_pop` is (3,) or (4, 3) persons."""
    c = c or cfg()
    gp = np.asarray(group_pop, float)
    gp = gp.sum(axis=0) if gp.ndim == 2 else gp
    pop = float(gp.sum())
    prev = protection(y - 1, c)
    averted = float(c["births_averted_per_cyp"]) * prev["cyp"]
    ref = pop * float(c["cbr_ref_per_1000"]) / 1000.0
    if averted <= 0.0 or ref <= 0.0:
        return np.ones(3), {"births_averted": 0.0, "share": 0.0, **protection(y, c)}
    share = averted / ref
    u = np.array([float(c["uptake"][g]) for g in GROUPS])
    s = gp / pop
    r = np.minimum(share * u / float((u * s).sum()), float(c["max_reduction"]))
    return 1.0 - r, {"births_averted": averted, "share": share, **protection(y, c)}


def cost_lakh(label: str, c: dict | None = None) -> float:
    """The month's spending: a twelfth of the annual cost from the board's month."""
    c = c or cfg()
    return float(c["annual_cost_lakh"]) / 12.0 if label >= str(c.get("board_from", "9999-12")) else 0.0
