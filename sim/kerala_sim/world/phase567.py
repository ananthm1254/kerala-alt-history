"""D16 phases 5 to 7 (T-0113): the switches and parameters of params/phase567.yaml, one block per phase ("phase5", "phase6a", "phase6b").
`shadow(block, year)`: the block computes and publishes; `live(block, year)`: it also drives the economy. live_from 9999 keeps a block in shadow for good."""
from __future__ import annotations

from .. import paths, yamlcache


def cfg() -> dict:
    return yamlcache.load(paths.SIM / "params" / "phase567.yaml")


def block(name: str) -> dict:
    return cfg().get(name) or {}


def shadow(name: str, year: int) -> bool:
    return int(year) >= int(block(name).get("shadow_from", 9999))


def live(name: str, year: int) -> bool:
    return int(year) >= int(block(name).get("live_from", 9999))
