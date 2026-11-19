"""Every lagged channel a link reads is declared (2026-11-19). A link reads `world.lag[path]` (the A-LK-0 pattern: `<engine>.read(world,
label, link, path)` or `getattr(world, "lag", {}).get(path)`); the World fills the lag store only for paths some engine declares as
`~path` in its `reads` (World.snapshot_lag). An undeclared path leaves the store empty and the link silently does nothing: that was
abroad.links.remittance (econ_m) and distribution.links.ration_qty (agriculture) until 2026-11-19."""
from __future__ import annotations

import importlib
import re
from pathlib import Path

import yaml

from kerala_sim import paths

PKG = paths.SIM / "kerala_sim"
PATTERNS = (
    re.compile(r'\.read\(world,[^,]+,\s*"(\w+)",\s*"([\w.]+)"\)'),
    re.compile(r'lag", \{\}\)\.get\("([\w.]+)"\)'),
    re.compile(r'\.lag\.get\("([\w.]+)"\)'),
    re.compile(r'\b(?:links|fl|fin_links|_lk|lk)\.read\(world, "~?([\w.]+)"'),   # links.read / fin_links.read: the path first
)


def _declared() -> set[str]:
    out: set[str] = set()
    for e in yaml.safe_load((paths.SIM / "params" / "engines.yaml").read_text(encoding="utf-8")):
        cls = getattr(importlib.import_module(e["module"]), e["class"])
        out |= {r[1:] for r in (getattr(cls, "reads", ()) or ()) if r.startswith("~")}
    return out


def _lag_reads() -> list[tuple[str, str]]:
    hits = []
    for p in PKG.rglob("*.py"):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for pat in PATTERNS:
                for m in pat.finditer(line):
                    hits.append((m.groups()[-1], f"{p.relative_to(paths.SIM)}:{i}"))
    return hits


def test_the_scan_finds_the_link_reads():
    found = {path for path, _ in _lag_reads()}
    assert {"abroad.month", "distribution.pds", "infra.power", "land.month", "prod.dist", "finance.rbk"} <= found


def test_every_lagged_link_read_is_declared():
    declared = _declared()
    missing = sorted({(path, where) for path, where in _lag_reads() if path not in declared})
    assert not missing, f"lagged reads no engine declares as ~path (the link would read nothing): {missing}"
