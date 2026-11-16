"""D22 section 16 (A-FS-4): the era gates of the finance sector.

`params/finance_era.yaml` lists every institution, instrument, rule and technology with the real first dates (`band`), the first
month Kerala may have it (`earliest`: default the earlier of India and Ceylon), a `requires` condition in the catalogue `when`
language and the month canon adopted it (`canon`). This module answers three questions:

* `gate_open(item_id, label, ctx)`: may the item exist in month `label`? True from `earliest` (or from its canon month, or from a
  granted early opening) and only while `requires` holds over `ctx`. A name missing from `ctx` makes a condition false.
* `lead_years(item_id, label)`: how many years before `earliest` the item is open in that month (0 if not early).
* `opened_early(label, ctx)`: the items open before `earliest`, for the run review.

Early opening comes from canon (the item's `canon` month) or from a grant in `ctx["grants"]` = {item_id: {"from": "YYYY-MM", "years": n}}
(a proposal or catalogue item with a reason). A grant is capped at `finance.era.max_lead_years` (policy/params/finance.yaml, default 5;
`ctx["max_lead_years"]` overrides it). It reads no random draw and changes no state.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from .. import paths
from .catalogue import eval_when

ERA_PATH = paths.SIM / "params" / "finance_era.yaml"
LEVERS_PATH = paths.SIM / "policy" / "params" / "finance.yaml"
START = (1947, 8)                                  # world.contract.FIRST_LABEL
KINDS = ("institution", "instrument", "rule", "technology")


def _ym(text) -> tuple[int, int] | None:
    """'1949', '1949-03' or either followed by a tag ('1949-03 [S]') -> (year, month); a bare year is January; None if absent."""
    if text is None:
        return None
    m = re.match(r"\s*(\d{4})(?:-(\d{2}))?", str(text))
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 1)


def _label(ym: tuple[int, int]) -> str:
    return f"{ym[0]}-{ym[1]:02d}"


@lru_cache(maxsize=4)
def _load(path: str) -> dict[str, dict]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    items: dict[str, dict] = {}
    for it in data["items"]:
        if it["id"] in items:
            raise ValueError(f"finance_era: duplicate id {it['id']!r}")
        if it.get("kind") not in KINDS:
            raise ValueError(f"finance_era: {it['id']!r} has kind {it.get('kind')!r}")
        items[it["id"]] = it
    return items


def items(path: Path | None = None) -> dict[str, dict]:
    return _load(str(path or ERA_PATH))


def default_max_lead_years() -> float:
    d = yaml.safe_load(LEVERS_PATH.read_text(encoding="utf-8"))
    return float(d["finance.era.max_lead_years"]["default"])


def earliest(item_id: str, path: Path | None = None) -> tuple[int, int] | None:
    """The first month Kerala may have the item: its own `earliest` ("start" = the simulation's start), else the earlier of the
    India and Ceylon first dates. None when neither the entry nor the band gives one (no band found: it is open from the start)."""
    it = items(path)[item_id]
    if "earliest" in it and it["earliest"] is not None:
        return START if it["earliest"] == "start" else _ym(it["earliest"])
    dates = [d for d in (_ym(it.get("band", {}).get("india")), _ym(it.get("band", {}).get("ceylon"))) if d is not None]
    return min(dates) if dates else None


def band_missing(item_id: str, path: Path | None = None) -> bool:
    """True when the item has no `earliest` and no India or Ceylon date: nothing in the research bounds it."""
    return earliest(item_id, path) is None and items(path)[item_id].get("canon") is None


def _open_from(item_id: str, ctx: dict | None, path: Path | None) -> tuple[tuple[int, int], int]:
    """(first month the item is open, whole months it is open ahead of `earliest` at the most)."""
    ctx = ctx or {}
    it = items(path)[item_id]
    base = earliest(item_id, path) or START
    cands = [max(base, START)]
    canon = _ym(it.get("canon"))
    if canon is not None:
        cands.append(max(canon, START))
    grant = (ctx.get("grants") or {}).get(item_id)
    if grant:
        cap = float(ctx.get("max_lead_years", default_max_lead_years()))
        years = min(float(grant.get("years", 0)), cap)
        gm = _ym(grant.get("from")) or START
        idx = base[0] * 12 + base[1] - 1 - int(round(years * 12))
        shifted = (idx // 12, idx % 12 + 1)
        cands.append(max(shifted, gm, START))
    opens = min(cands)
    return opens, (base[0] * 12 + base[1]) - (opens[0] * 12 + opens[1])


def gate_open(item_id: str, label: str, ctx: dict | None = None, path: Path | None = None) -> bool:
    """May `item_id` exist in month `label` ("YYYY-MM")? False before it opens; after it, True only while `requires` holds."""
    it = items(path)[item_id]
    opens, _ = _open_from(item_id, ctx, path)
    if _ym(label) < opens:
        return False
    req = (it.get("requires") or "").strip()
    return eval_when(req, ctx) if req else True


def lead_years(item_id: str, label: str, ctx: dict | None = None, path: Path | None = None) -> float:
    """Years the item is open before its `earliest` in month `label`: 0 if it is not open yet or is not early."""
    opens, months_ahead = _open_from(item_id, ctx, path)
    if months_ahead <= 0 or _ym(label) < opens:
        return 0.0
    return months_ahead / 12.0


def opened_early(label: str, ctx: dict | None = None, path: Path | None = None) -> list[dict]:
    """The items open before their `earliest` in month `label`, for the run review: [{id, kind, opens, earliest, lead_years, canon}]."""
    out = []
    for item_id, it in items(path).items():
        ly = lead_years(item_id, label, ctx, path)
        if ly > 0:
            opens, _ = _open_from(item_id, ctx, path)
            out.append({"id": item_id, "kind": it["kind"], "opens": _label(opens), "earliest": _label(earliest(item_id, path) or START),
                        "lead_years": round(ly, 3), "canon": it.get("canon")})
    return sorted(out, key=lambda r: r["id"])
