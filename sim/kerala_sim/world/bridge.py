"""The bridge from engine outcomes to typed bus items (T-0050 item 2, D7 section 3.2).

params/event_map.yaml maps each hazard key of params/hazards.yaml to a taxonomy kind (params/events.yaml) and its size
keys. hazard_bus turns the hazard outcomes of a month into bus items made with world.events.make_event. Bus items are
dispatched to handlers and logged; they are never added to a month's narrative `events` (D11, T-0050 item 1).
"""
from __future__ import annotations

from pathlib import Path

import yaml

from .. import paths
from .errors import EventError
from .events import make_event

EVENT_MAP = paths.SIM / "params" / "event_map.yaml"
_MAP_CACHE: dict | None = None


def load_event_map(path=None) -> dict:
    """The hazard key -> mapping dict of params/event_map.yaml (cached for the default path)."""
    global _MAP_CACHE
    if path is not None:
        return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if _MAP_CACHE is None:
        _MAP_CACHE = yaml.safe_load(EVENT_MAP.read_text(encoding="utf-8")) or {}
    return _MAP_CACHE


def unmapped_keys(hazard_keys, path=None) -> list[str]:
    """The keys of `hazard_keys` that have no entry in the event map (listed in the T-0050 report)."""
    emap = load_event_map(path)
    return [k for k in hazard_keys if k not in emap]


def _size_value(outcome: dict, src):
    """A size value from an outcome: a field name, None (unknown), or a list of fields summed (None if one is missing)."""
    if src is None:
        return None
    if isinstance(src, str):
        return outcome.get(src)
    total = 0
    for f in src:
        if outcome.get(f) is None:
            return None
        total += outcome[f]
    return total


def _entry(key: str, outcome: dict, emap: dict) -> dict | None:
    e = emap.get(key)
    if e is None:
        return None
    if "variants" in e:
        value = outcome.get(e["by"])
        variants = e["variants"]
        if value not in variants:
            raise EventError(f"hazard '{key}': outcome {e['by']}={value!r} has no entry in the event map")
        return {**e, **variants[value]}
    return e


def hazard_bus(outcomes: dict, tick, source: str = "hazards", path=None) -> list[dict]:
    """The bus items of a month's hazard outcomes ({key: outcome dict}), one per mapped key that fired, in the order of
    `outcomes`. Each item is made with make_event (kind, size, day, the kept fields and `hazard`)."""
    emap = load_event_map(path)
    items = []
    for key, outcome in (outcomes or {}).items():
        e = _entry(key, outcome, emap)
        if e is None:
            continue
        size = {sk: _size_value(outcome, src) for sk, src in (e.get("size") or {}).items()}
        fields = {f: outcome[f] for f in (e.get("keep") or []) if f in outcome}
        items.append(make_event(e["kind"], source, tick, day=outcome.get("day", 1), size=size, hazard=key, **fields))
    return items
