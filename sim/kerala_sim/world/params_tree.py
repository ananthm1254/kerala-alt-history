from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from .. import paths
from .errors import ParamError

PARAMS_DIR = paths.SIM / "policy" / "params"

_DATE_REGEX = re.compile(r"^\d{4}-\d{2}$")


@dataclass
class Change:
    start: str          # "YYYY-MM" (YAML key `from`)
    value: object
    by: str             # who set it: "canon:<id>", "k7:<menu>", "act:<id>", "directive:<id>", "budget:<year>"


@dataclass
class Param:
    path: str
    unit: str
    default: object
    changes: list       # list[Change], kept sorted by start
    note: str = ""


class ParamTree:
    def __init__(self, params: dict[str, Param]):
        self.params: dict[str, Param] = dict(params)

    @classmethod
    def load(cls, folder: Path | None = None) -> ParamTree:
        """Read every *.yaml in folder (default PARAMS_DIR), sorted by file name. Each file maps path ->
        {unit, default, changes: [{from, value, by}], note}. ParamError on a duplicate path across files, a missing
        `by` on a change, or a `from` that is not YYYY-MM."""
        folder = Path(folder) if folder is not None else PARAMS_DIR
        params: dict[str, Param] = {}
        if not folder.is_dir():
            return cls(params)

        for path_file in sorted(folder.glob("*.yaml"), key=lambda p: p.name):
            data = yaml.safe_load(path_file.read_text(encoding="utf-8")) or {}
            for path, pdata in data.items():
                if path in params:
                    raise ParamError(f"Duplicate param path across files: '{path}'")
                if not isinstance(pdata, dict):
                    continue

                unit = str(pdata.get("unit", ""))
                default = pdata.get("default")
                note = str(pdata.get("note", pdata.get("by", "")) or "")
                raw_changes = pdata.get("changes") or []

                changes: list[Change] = []
                for c in raw_changes:
                    start = c.get("from", c.get("start"))
                    if not isinstance(start, str) or not _DATE_REGEX.match(start):
                        raise ParamError(f"Invalid 'from' date '{start}' for param '{path}' (must be YYYY-MM)")
                    by = c.get("by")
                    if not by or not isinstance(by, str):
                        raise ParamError(f"Missing 'by' on change for param '{path}'")
                    changes.append(Change(start=start, value=c.get("value"), by=by))

                changes.sort(key=lambda c: c.start)
                params[path] = Param(path=path, unit=unit, default=default, changes=changes, note=note)

        return cls(params)

    def has(self, path: str) -> bool:
        return path in self.params

    def value(self, path: str, label: str):
        """The value of the latest change with start <= label (string comparison), else the default.
        ParamError if unknown."""
        if not self.has(path):
            raise ParamError(f"Unknown param path: '{path}'")
        p = self.params[path]
        applicable = [c for c in p.changes if c.start <= label]
        if applicable:
            return applicable[-1].value
        return p.default

    def subtree(self, prefix: str, label: str) -> dict:
        """{path[len(prefix):]: value(path, label)} for every path starting with prefix, in sorted order."""
        return {
            path[len(prefix):]: self.value(path, label)
            for path in sorted(self.params)
            if path.startswith(prefix)
        }

    def set(self, path: str, start: str, value, by: str) -> None:
        """Append a change. ParamError if path unknown, or if start < the start of the latest existing change
        (history is never rewritten). An equal start replaces nothing: it is added after (the later one wins)."""
        if not self.has(path):
            raise ParamError(f"Unknown param path: '{path}'")
        if not isinstance(start, str) or not _DATE_REGEX.match(start):
            raise ParamError(f"Invalid 'start' date '{start}' (must be YYYY-MM)")
        if not by or not isinstance(by, str):
            raise ParamError(f"Missing 'by' for param change '{path}'")

        p = self.params[path]
        if p.changes:
            latest_start = p.changes[-1].start
            if start < latest_start:
                raise ParamError(f"Cannot rewrite history: start {start} < latest existing change {latest_start}")

        p.changes.append(Change(start=start, value=value, by=by))

    def declare(self, path: str, unit: str = "", default=None, note: str = "") -> bool:
        """Add a param that does not exist yet (a catalogue entry's new_params, T-0069). Returns True if it was added;
        an existing path is left alone."""
        if self.has(path):
            return False
        self.params[path] = Param(path=path, unit=unit, default=default, changes=[], note=note)
        return True

    def as_fact_specs(self, prefix: str) -> dict:
        """The old hazards.yaml `facts` format: {name: {"default": d, "changes": [{"from": s, "value": v}, ...]}} for
        every path under prefix (name = path without prefix); `by` is dropped. Lets kits.hazard keep its API."""
        out = {}
        for path in sorted(self.params):
            if path.startswith(prefix):
                name = path[len(prefix):]
                p = self.params[path]
                d: dict[str, object] = {"default": p.default}
                if p.changes:
                    d["changes"] = [{"from": c.start, "value": c.value} for c in p.changes]
                out[name] = d
        return out

    def to_plain(self) -> dict:
        """JSON-safe, round-trips through from_plain."""
        out = {}
        for path in sorted(self.params):
            p = self.params[path]
            out[path] = {
                "unit": p.unit,
                "default": p.default,
                "changes": [
                    {"from": c.start, "value": c.value, "by": c.by}
                    for c in p.changes
                ],
                "note": p.note,
            }
        return out

    @classmethod
    def from_plain(cls, d: dict) -> ParamTree:
        params: dict[str, Param] = {}
        for path, pdata in d.items():
            changes = [
                Change(
                    start=c.get("from", c.get("start")),
                    value=c.get("value"),
                    by=c.get("by", ""),
                )
                for c in pdata.get("changes", [])
            ]
            changes.sort(key=lambda c: c.start)
            params[path] = Param(
                path=path,
                unit=str(pdata.get("unit", "")),
                default=pdata.get("default"),
                changes=changes,
                note=str(pdata.get("note", "")),
            )
        return cls(params)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ParamTree):
            return False
        return self.params == other.params
