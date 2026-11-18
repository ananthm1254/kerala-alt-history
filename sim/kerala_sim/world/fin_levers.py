"""D22 levers (policy/params/finance.yaml): one reader for every finance engine.

`lever(world, path, label)` is the dated value from the params engine's tree when the World has one and the tree holds the path (so a
steering file's `set_param` or a catalogue instrument moves it), else the file's `default`. A path in neither raises: a lever an engine
reads must be declared in policy/params/finance.yaml.
"""
from __future__ import annotations

from functools import lru_cache

import yaml

from .. import paths
from kerala_sim import yamlcache

LEVERS_PATH = paths.SIM / "policy" / "params" / "finance.yaml"


@lru_cache(maxsize=1)
def defaults() -> dict:
    d = yamlcache.load(LEVERS_PATH) or {}
    return {k: v.get("default") for k, v in d.items() if isinstance(v, dict)}


def lever(world, path: str, label: str):
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    tree = getattr(eng, "tree", None)
    if tree is not None and tree.has(path):
        v = tree.value(path, label)
        if v is not None:
            return v
    d = defaults()
    if path not in d:
        raise KeyError(f"finance lever {path} is not declared in {LEVERS_PATH}")
    return d[path]
