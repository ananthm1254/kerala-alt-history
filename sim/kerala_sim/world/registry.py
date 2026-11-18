from __future__ import annotations

import importlib
from pathlib import Path
import yaml

from .contract import BaseEngine, PHASES
from .errors import OwnershipError, WorldError
from kerala_sim import yamlcache


def check_ownership(engines: list[BaseEngine]) -> dict[str, str]:
    """Return path -> engine key. Raise OwnershipError if a write path does not start with f\"{key}.\" or if a path
    (or a parent/child of it) is claimed by two engines. Example: \"a.x\" and \"b.x\" are fine; \"a.x\" claimed by both
    engines \"a\" and \"b\" is impossible by the prefix rule, so the real check is the prefix rule plus duplicate keys.
    Also raise WorldError on duplicate engine keys."""
    seen_keys: set[str] = set()
    path_to_engine: dict[str, str] = {}

    for e in engines:
        if e.key in seen_keys:
            raise WorldError(f"Duplicate engine key: '{e.key}'")
        seen_keys.add(e.key)

        for p in getattr(e, "writes", ()):
            if not p.startswith(f"{e.key}."):
                raise OwnershipError(
                    f"Write path '{p}' of engine '{e.key}' does not start with '{e.key}.'"
                )
            if p in path_to_engine:
                raise OwnershipError(
                    f"Duplicate write path '{p}' claimed by '{path_to_engine[p]}' and '{e.key}'"
                )
            for existing_path, existing_owner in path_to_engine.items():
                if existing_owner != e.key:
                    if p.startswith(existing_path + ".") or existing_path.startswith(p + "."):
                        raise OwnershipError(
                            f"Conflicting write paths: '{p}' (engine '{e.key}') and '{existing_path}' (engine '{existing_owner}')"
                        )
            path_to_engine[p] = e.key

    return path_to_engine


def load_engines(path: Path, only: list[str] | None = None, include_disabled: bool = False) -> list[BaseEngine]:
    """Read the YAML list; import `module`, take attribute `class`, instantiate with no arguments.
    Skip entries with enabled: false unless include_disabled or the key is in `only`.
    If `only` is given, return only those keys (in file order). Then call check_ownership(engines)."""
    raw = yamlcache.load(path) or []
    engines: list[BaseEngine] = []

    for entry in raw:
        key = entry["key"]
        enabled = entry.get("enabled", True)
        if only is not None:
            if key not in only:
                continue
        elif not enabled and not include_disabled:
            continue

        mod_name = entry["module"]
        cls_name = entry["class"]
        mod = importlib.import_module(mod_name)
        cls = getattr(mod, cls_name)
        eng: BaseEngine = cls()
        if "phase" in entry:
            phase_val = entry["phase"]
            if phase_val not in PHASES:
                raise WorldError(f"Engine '{key}' phase '{phase_val}' is not in PHASES: {PHASES}")
            if not getattr(eng, "phase", ""):
                eng.phase = phase_val
        engines.append(eng)

    check_ownership(engines)
    return engines
