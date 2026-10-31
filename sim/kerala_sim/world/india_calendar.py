"""The mirror calendar (D5 section 1.2; T-0068): real India's policy dates, `sim/data/india_policies.csv`.

A catalogue entry with `mirror: <row id>` opens on that row's date: `Catalogue.load` sets its `available.from`. Rows come
only from research already in the repo, and each names its source file.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

from .. import paths

INDIA_POLICIES = paths.DATA / "india_policies.csv"
_LABEL = re.compile(r"^\d{4}-\d{2}$")


def load(path: Path | None = None) -> dict[str, dict]:
    path = Path(path) if path is not None else INDIA_POLICIES
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as fh:
        return {r["id"]: r for r in csv.DictReader(fh)}


def check(rows: dict[str, dict], root: Path | None = None) -> list[str]:
    root = Path(root) if root is not None else paths.ROOT
    errs = []
    for i, r in rows.items():
        if not _LABEL.match(r.get("date", "")):
            errs.append(f"{i}: date '{r.get('date')}' is not YYYY-MM")
        if not r.get("source") or not (root / r["source"]).exists():
            errs.append(f"{i}: source '{r.get('source')}' does not exist")
    return errs
