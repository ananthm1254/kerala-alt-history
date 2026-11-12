"""News into politics (sim/params/politics_news.yaml): fired hazards and dated news as politics event dicts with a
duration. A-PO-N1..3 (see the YAML)."""
from __future__ import annotations

import copy
from pathlib import Path
import yaml

from .. import paths
from ..politics.params import ISSUES, COMMUNITIES, CLASSES, DIVS

PATH = paths.SIM / "params" / "politics_news.yaml"
EVENT_KEYS = ("grievance", "approval", "salience", "target")


def _validate_spec(spec: dict, is_dated: bool = False) -> None:
    if is_dated:
        if not spec.get("label"):
            raise ValueError("Dated entry without label")
    months = spec.get("months")
    if not isinstance(months, int) or months < 1:
        raise ValueError(f"'months' must be an integer >= 1, got {months}")

    if "grievance" in spec:
        griev = spec["grievance"]
        if not isinstance(griev, dict):
            raise ValueError("'grievance' must be a dict")
        for iss in griev:
            if iss not in ISSUES:
                raise ValueError(f"Unknown issue: '{iss}'")

    if "target" in spec:
        target = spec["target"]
        if not isinstance(target, dict):
            raise ValueError("'target' must be a dict")
        for k, v in target.items():
            if k == "community":
                allowed = COMMUNITIES
            elif k == "class":
                allowed = CLASSES
            elif k == "division":
                allowed = DIVS
            elif k == "language":
                allowed = ("malayalam", "other")
            elif k == "age":                       # T-0089 item 2 (A-PO-C5): cells carry no age; a weight by the young share
                allowed = ("young", "old")
            elif k == "kannada":                   # 1956 E2 (user: Kannada speakers only): a weight by Canara's Kannada share of the other-language cell (A-RG19)
                if not isinstance(v, bool):
                    raise ValueError(f"Target 'kannada' must be true or false, got {v!r}")
                continue
            elif k == "literate":                  # weight by the cell's literacy (true) or its complement (false)
                if not isinstance(v, bool):
                    raise ValueError(f"Target 'literate' must be true or false, got {v!r}")
                continue
            else:
                raise ValueError(f"Unknown target key: '{k}'")

            vals = v if isinstance(v, (list, tuple)) else [v]
            for val in vals:
                if val not in allowed:
                    raise ValueError(f"Unknown target value for '{k}': '{val}'")


def load(path: Path | None = None) -> dict:
    """Read and validate (utf-8). ValueError on: an unknown issue (politics.params.ISSUES), an unknown target key or
    value (COMMUNITIES, CLASSES, DIVS, ("malayalam", "other")), months < 1, a dated entry without label."""
    p = Path(path) if path is not None else PATH
    raw = p.read_text(encoding="utf-8")
    cfg = yaml.safe_load(raw) or {}

    for _, spec in cfg.get("hazards", {}).items():
        _validate_spec(spec, is_dated=False)

    for item in cfg.get("dated", []):
        _validate_spec(item, is_dated=True)

    return cfg


def event_of(spec: dict) -> dict:
    """The politics event dict: {k: spec[k] for k in EVENT_KEYS if k in spec} (copy the nested dicts)."""
    ev = {}
    for k in EVENT_KEYS:
        if k in spec:
            v = spec[k]
            ev[k] = copy.deepcopy(v) if isinstance(v, (dict, list)) else v
    return ev


def from_hazards(outcomes: dict, cfg: dict, label: str) -> list[dict]:
    """For each hazard key in `outcomes` (in its order) that has a mapping in cfg["hazards"]:
    {"source": f"hazard:{key}:{label}", "event": event_of(mapping), "left": mapping["months"]}. `label` is the month
    the hazard fired."""
    items = []
    hazards_cfg = cfg.get("hazards", {})
    for key in outcomes:
        if key in hazards_cfg:
            mapping = hazards_cfg[key]
            items.append({
                "source": f"hazard:{key}:{label}",
                "event": event_of(mapping),
                "left": mapping["months"],
            })
    return items


def dated_for(label: str, cfg: dict) -> list[dict]:
    """The same shape for every cfg["dated"] entry whose label == label (source f"dated:{label}:{i}")."""
    items = []
    for i, entry in enumerate(cfg.get("dated", [])):
        if entry.get("label") == label:
            items.append({
                "source": f"dated:{label}:{i}",
                "event": event_of(entry),
                "left": entry["months"],
            })
    return items
