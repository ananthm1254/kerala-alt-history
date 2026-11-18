"""Shocks: the only way narrative enters a simulation.

A shock is a YAML record in ``sim/shocks/*.yaml``::

    - id: famine-1791
      years: [1791, 1792]
      engine: demography            # or climate / economy / fiscal / military / any
      target: deaths_mult           # parameter or variable the engine understands
      value: 1.6                    # multiplicative unless op: add
      op: mult
      divisions: [malabar, canara]  # optional; default all
      kind: real                    # real | alternate | policy
      reason: "Doji bara famine (Madras Presidency); Wikipedia famine timeline"
      approved: true                # alternate/policy shocks need user approval for canon runs
      months: [7, 8]                # optional (from 1947): only these months of the listed years

Engines call ``apply(value, shocks, engine, target, year, division)``; monthly engines also pass ``month=``.
A shock with ``months`` applies only in those months when an engine passes ``month``; an annual engine (no
``month``) sees it for the whole year, so give it a pro-rated value or keep it out of annual targets.

Politics shocks (``engine: politics``) carry a ``type`` instead of a target and value (event, scandal, policy,
movement_spawn, concede, repress, party_found, party_split, front_form, election, system, ...). They are applied by
``politics.world.PoliticalWorld.apply_shock``; the list and fields are in ``kerala_sim/politics/README.md``.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from .paths import SHOCKS
from kerala_sim import yamlcache


def load(names: list[str] | None = None, directory: Path = SHOCKS) -> list[dict]:
    out: list[dict] = []
    for f in sorted(directory.glob("*.yaml")):
        if names and f.stem not in names:
            continue
        out.extend(yamlcache.load(f) or [])
    ids = [s["id"] for s in out]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise ValueError(f"duplicate shock ids: {dup}")
    return out


def active(shocks: list[dict], engine: str, target: str, year: int, division: str | None = None,
           month: int | None = None):
    for s in shocks:
        if s.get("engine") not in (engine, "any") or s.get("target") != target:
            continue
        if year not in _years(s):
            continue
        if month is not None and s.get("months") and month not in s["months"]:
            continue
        divs = s.get("divisions")
        if division is not None and divs and division not in divs:
            continue
        yield s


def apply(value: float, shocks: list[dict], engine: str, target: str, year: int,
          division: str | None = None, month: int | None = None) -> float:
    for s in active(shocks, engine, target, year, division, month):
        if s.get("op", "mult") == "add":
            value += s["value"]
        else:
            value *= s["value"]
    return value


def _years(s: dict) -> range | list:
    y = s["years"]
    if isinstance(y, dict):
        return range(y["from"], y["to"] + 1)
    return y
