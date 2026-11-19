"""K3 finance links (sim/design/D30-finance-live.md): switches and parameters (params/finance_links.yaml), overridden by dated levers
`finance_links.*` (policy/params/finance_links.yaml). The D23 pattern (world/links.py): a reader asks `read(world, path, label, name)` and
gets the lagged finance channel only while its switch is live; at 9999 nothing is read and the World replays exactly.

    live(world, "F1", label) -> bool;  par(world, label) -> dict;  read(world, "finance.rbk", label, "F1") -> value | None
"""
from __future__ import annotations

from .. import paths, yamlcache
from .levers import overlay

FILE = paths.SIM / "params" / "finance_links.yaml"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "finance_links", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = (par(world, label).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, path: str, label: str, name: str):
    """The lagged value of `path` (a finance channel, published at last month's close) while link `name` is live, else None."""
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path.lstrip("~"))
