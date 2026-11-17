"""D23 production links: switches and parameters (params/links.yaml), overridden by dated levers `links.*` (policy/params/links.yaml).

    live(world, "hh_income", tick)  -> bool        the link acts in this month
    par(world, tick)                -> dict        params/links.yaml with every `links.*` change in force applied
    sim_taluk_pop(world, year)      -> {taluk_id: persons} or None   (L2, A-PL-1)
"""
from __future__ import annotations

import numpy as np

from .. import paths, yamlcache
from .levers import overlay

FILE = paths.SIM / "params" / "links.yaml"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def _tree(world):
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    return getattr(eng, "tree", None)


def par(world, label: str) -> dict:
    p, _ = overlay(base(), _tree(world), "links", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = (par(world, label).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def sim_taluk_pop(world, year: int, key: str = "links") -> dict | None:
    """A-PL-1: persons by taluk id from the January demography array (all ages), via crosswalk.taluk_slots(year). None if absent."""
    from .crosswalk import taluk_slots
    from .errors import ShadowLeak
    try:
        N = world.get("~demography.N", key)
    except (KeyError, ShadowLeak):
        return None
    if N is None:
        return None
    N = np.asarray(N)
    per_slot = N.reshape(N.shape[0], -1).sum(axis=1)
    return {tid: float(per_slot[s]) for tid, s in taluk_slots(year).items() if s < len(per_slot) and per_slot[s] > 0}


def read(world, path: str, reader: str, label: str, name: str):
    """A-PL-0: the lagged value of `path` (a prod channel) for a reader whose link `name` is live at `label`, else None.
    The production engine runs in shadow mode (params/world_modes.yaml) and the World's guard stops native engines reading shadow
    channels; a live D23 switch is the deliberate, dated permission, so the lag table is read directly. Nothing is read while the
    switch is at 9999."""
    if not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path.lstrip("~"))
