"""Legislature parameters: every value lives in ``sim/params/legislature.yaml`` with its A-LG id and basis
(``RESEARCH.md``). The house sizes and the term come from ``state/registries/offices.yaml`` (read only).
"""
from __future__ import annotations

import copy
from functools import lru_cache

import yaml

from ..paths import REGISTRIES, SIM

AXES = ("econ", "social", "identity", "crown", "india", "bloc")
PARAMS_FILE = SIM / "params" / "legislature.yaml"
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


@lru_cache(maxsize=1)
def _frozen() -> dict:
    doc = yaml.safe_load(PARAMS_FILE.read_text(encoding="utf-8")) or {}
    p = dict(doc.get("values", {}))
    reg = REGISTRIES / "offices.yaml"
    p["assembly_seats"], p["term_years"], p["last_general_election"] = 160, 5, "1946-02"
    if reg.exists():
        leg = (yaml.safe_load(reg.read_text(encoding="utf-8")) or {}).get("legislature") or {}
        a, c = leg.get("assembly") or {}, leg.get("state_council") or {}
        p["assembly_seats"] = int(a.get("seats", 160))
        p["term_years"] = int(a.get("term_years", 5))
        p["last_general_election"] = str(a.get("last_general_election", "1946-02"))
        if c.get("seats"):
            p["state_council"]["seats"] = int(c["seats"])
    return p


def load(overrides: dict | None = None) -> dict:
    """A fresh copy of the parameters, with ``overrides`` (from approved ``params`` shocks) merged on top."""
    p = copy.deepcopy(_frozen())
    for k, v in (overrides or {}).items():
        if isinstance(v, dict) and isinstance(p.get(k), dict):
            p[k] = {**p[k], **v}
        else:
            p[k] = v
    return p


def interp(table: dict, year: float) -> float:
    t = sorted((float(k), float(v)) for k, v in table.items())
    if year <= t[0][0]:
        return t[0][1]
    for (a, va), (b, vb) in zip(t, t[1:]):
        if a <= year <= b:
            return va + (vb - va) * (year - a) / (b - a)
    return t[-1][1]
