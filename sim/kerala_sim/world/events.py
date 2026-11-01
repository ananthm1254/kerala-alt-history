from __future__ import annotations

from pathlib import Path
import yaml

from .. import paths
from .errors import EventError

REQUIRED = ("id", "kind", "date", "source")


def me_date(ev: dict, lang: str = "en") -> str | None:
    """The event's date in the Malayalam Era ("9 Kanni 1127"; lang="ml": "1127 കന്നി 9"), from its Gregorian
    ``date`` {"y","m","day"}. Event records keep only the Gregorian date, so approved runs replay unchanged (T-0080);
    pages and reports call this to print both."""
    import datetime as _dt
    from .. import me_calendar
    d = ev.get("date") or {}
    try:
        return me_calendar.to_me(_dt.date(int(d["y"]), int(d["m"]), int(d.get("day") or 1))).format(lang)
    except (KeyError, TypeError, ValueError):
        return None

_TAXONOMY_CACHE: dict | None = None
_COUNTERS: dict[str, int] = {}
_CURRENT_LABEL: str = ""
_MADE_IDS: set[str] = set()     # ids made by make_event in the current month (bus validation, T-0050 item 1)


def load_taxonomy(path=None) -> dict:
    global _TAXONOMY_CACHE
    if path is not None:
        p = Path(path)
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    if _TAXONOMY_CACHE is None:
        p = paths.SIM / "params" / "events.yaml"
        _TAXONOMY_CACHE = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return _TAXONOMY_CACHE


def reset_counters(label: str) -> None:
    global _CURRENT_LABEL, _COUNTERS
    _CURRENT_LABEL = label
    _COUNTERS.clear()
    _MADE_IDS.clear()


def is_made(ev) -> bool:
    """True if `ev` is a dict that make_event returned in the current month (the runner's bus check)."""
    return isinstance(ev, dict) and ev.get("id") in _MADE_IDS


def make_event(kind: str, source: str, tick, day: int = 1, **fields) -> dict:
    """A new event dict with id f"ev-{tick.label}-{source}-{n:04d}" (n counts per source per month, kept in a
    module-level counter reset by reset_counters(label)), date {"y","m","day"}, taxonomy defaults for section and
    importance unless given, and every other field passed through. EventError if kind is unknown or a size key in
    the taxonomy is missing from fields.get("size", {})."""
    tax = load_taxonomy()
    if kind not in tax:
        raise EventError(f"Unknown event kind: '{kind}'")
    kind_meta = tax[kind]

    size = fields.get("size", {})
    if not isinstance(size, dict):
        raise EventError(f"Event size must be a dict, got {type(size)}")
    for sk in kind_meta.get("size_keys", []):
        if sk not in size:
            raise EventError(f"Event kind '{kind}' missing required size key '{sk}' in size dict")

    global _COUNTERS
    n = _COUNTERS.get(source, 0) + 1
    _COUNTERS[source] = n

    section = fields.pop("section", kind_meta.get("section"))
    importance = fields.pop("importance", kind_meta.get("importance"))

    ev_id = f"ev-{tick.label}-{source}-{n:04d}"
    _MADE_IDS.add(ev_id)
    return {
        "id": ev_id,
        "kind": kind,
        "date": {"y": tick.year, "m": tick.month, "day": day},
        "source": source,
        "section": section,
        "importance": importance,
        **fields,
    }
