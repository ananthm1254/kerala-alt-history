"""D15 phases 3 and 4 (T-0109): the switches and parameters of params/phase34.yaml. `shadow(year)`: the blocks compute and publish `*.shadow`;
`live(year)`: they also drive the economy (demand-led months, realised years, wages and jobs). live_from 9999 keeps both in shadow."""
from __future__ import annotations

from .. import paths, yamlcache


def cfg() -> dict:
    return yamlcache.load(paths.SIM / "params" / "phase34.yaml")


def shadow(year: int) -> bool:
    return int(year) >= int(cfg()["shadow_from"])


def live(year: int) -> bool:
    return int(year) >= int(cfg()["live_from"])


def live_from() -> int:
    return int(cfg()["live_from"])
