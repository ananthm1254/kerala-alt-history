"""Canon amendments to approved years (D7 §3.5; params/canon_amendments.yaml). The approved runs keep their files. The
engines that read canon apply these overrides, and the amended end-1951 World (`amended_world`) is the one 1952 starts from.

  money_month(label)     -> {"wpi_india", "cpi_kerala"} for an amended month, else None (A-CA-1)
  regroup(groups)        -> a copy of {division: {hindu, christian, muslim}} with Christians at the Hindu rate (A-CA-2)
  APPROVED_1951_RUN      -> the run id of the end-1951 World that later years continue
"""
from __future__ import annotations

import copy
import json
from functools import lru_cache

import yaml

from .. import paths
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "canon_amendments.yaml"
REAL_RUNS = paths.SIM / "runs"          # the approved runs are read-only canon inputs: never a test's temporary RUNS
ORIGINAL_1951_RUN = "world-1951-03_1951-12-month-1951-s1951"
KICKOFF_1949 = REAL_RUNS / "kickoff-1949-preview-s1949" / "kickoff.json"


@lru_cache(maxsize=1)
def load() -> dict:
    if not PATH.is_file():
        return {}
    return yamlcache.load(PATH) or {}


def _approved_run() -> str:
    """The amended World once it exists. Before it is built (the first run of y1951_amend.py), the original approved run."""
    am = load().get("amended_world")
    if am and (REAL_RUNS / am / "world_approved").is_dir():
        return am
    return ORIGINAL_1951_RUN


APPROVED_1951_RUN = _approved_run()


def money_month(label: str) -> dict | None:
    row = (load().get("money") or {}).get("months", {}).get(label)
    if row is None:
        return None
    return {"wpi_india": float(row["wpi_india"]), "cpi_kerala": float(row["cpi_kerala"])}


@lru_cache(maxsize=1)
def _ratio_1949() -> dict[str, float]:
    """Christians over Hindus by division at 1 January 1949 (the 1949 kickoff, canon's 1949 start)."""
    flows = json.loads(KICKOFF_1949.read_text(encoding="utf-8"))["demography"]["flows_1949"]
    return {r["unit"]: float(r["christian"]) / float(r["hindu"]) for r in flows}


def regroup(groups: dict) -> dict:
    """A-CA-2: in each division Christians = r x Hindus, with r the 1949 ratio and Hindus + Christians unchanged;
    Muslims untouched. Idempotent. Returns a copy; a division without the three groups is left as it is."""
    out = copy.deepcopy(groups)
    if not (load().get("demography") or {}).get("christians_at_hindu_rate_from"):
        return out
    ratio = _ratio_1949()
    for d, g in out.items():
        if d not in ratio or not all(k in g for k in ("hindu", "christian")):
            continue
        hc = float(g["hindu"]) + float(g["christian"])
        g["hindu"] = hc / (1.0 + ratio[d])
        g["christian"] = hc - g["hindu"]
    return out
