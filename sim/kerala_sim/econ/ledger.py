"""Policy ledger (sim/BUILD-PLAN.md P2-5): approved fiscal decisions as data, applied to E1's fiscal state.

A-LG1: a ledger amount is the approved budget-document amount for its year (Rs lakh), applied after fiscal.step in
    that year; the debt takes the difference (everything the state spends is borrowed or taxed; nothing is hidden).
A-LG2: after its first year a ledger head follows E1's normal spending rule (nominal GDP growth ^ spend_eps, default
    1.0), like every other head.
A-LG3 (Claude, review): when the ledger acts in a year, next year's government-consumption share of GDP is
    taken after the ledger (E1 otherwise rescales consumption heads back to production's pre-ledger share), and a
    renamed head keeps its place in econ_fiscal.yaml non_consumption. In its first year an added consumption amount is
    booked in the national accounts as other transfers (production has already fixed that year's G); from the next
    year it is government consumption.
A-LG4 (Claude, review): drop_head in year t removes the head from the state at the end of year t-1 (no debt effect),
    so year t's budget and consumption share are without it. A drop cannot be in the first simulated year.
A-LG5: an added revenue amount carries forward with the head's buoyancy.
A-LG6 (Claude, 2026-10-22): a ledger cut to a consumption head below its grown value leaves the heads under the G
    production fixed; that year's G is the heads and private consumption takes the difference (econ/pipeline.py).
Sovereign mode only; the real mode's spending comes from data shares and ignores the ledger.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from ..paths import SIM
from kerala_sim import yamlcache

KINDS = ("set_head", "add_to_head", "drop_head", "add_to_revenue", "set_capital")
PATH = SIM / "params" / "policy_ledger.yaml"
ANNUAL_PLAN_HEAD = "public capital outlay"      # D21 F3: the Annual Plan replaces the placeholder line of this name (econ_fiscal capital.ratio_of_gdp)


@dataclass(frozen=True)
class Entry:
    id: str
    year: int
    kind: str
    head: str
    lakh: float = 0.0
    rename_to: str | None = None
    title: str = ""
    source: str = ""


def load(path: Path | None = None) -> list[Entry]:
    """Read the YAML (utf-8). Raise ValueError if a kind is not in KINDS, an id repeats, or set/add has no lakh."""
    p = Path(path) if path is not None else PATH
    raw = yamlcache.load(p) or {}
    items = raw.get("entries", [])
    seen_ids: set[str] = set()
    entries: list[Entry] = []

    for item in items:
        eid = item.get("id")
        if not eid or eid in seen_ids:
            raise ValueError(f"duplicate or missing id: {eid}")
        seen_ids.add(eid)

        kind = item.get("kind")
        if kind not in KINDS:
            raise ValueError(f"invalid kind: {kind} in entry {eid}")

        if kind in ("set_head", "add_to_head", "add_to_revenue", "set_capital"):
            if "lakh" not in item or item["lakh"] is None:
                raise ValueError(f"entry {eid} has kind '{kind}' but no lakh specified")

        entry = Entry(
            id=eid,
            year=int(item["year"]),
            kind=kind,
            head=item["head"],
            lakh=float(item.get("lakh", 0.0)),
            rename_to=item.get("rename_to"),
            title=item.get("title", ""),
            source=item.get("source", ""),
        )
        entries.append(entry)

    return entries


def entries_for(entries: list[Entry], year: int) -> list[Entry]:
    """The entries with entry.year == year, in file order."""
    return [e for e in entries if e.year == year]


def apply(fs, year: int, entries: list[Entry]) -> list[dict]:
    """Apply this year's entries to fs (a fiscal.FiscalState) in place. For each entry, in order:
    set_head:    old = fs.spend.get(head, zeros); fs.spend[head] = np.full(fs.debt.shape, lakh / 100); delta = new - old
    add_to_head: old = fs.spend[head] (KeyError -> ValueError naming the entry); new = old + lakh / 100;
                 if rename_to: del fs.spend[head]; fs.spend[rename_to] = new; else fs.spend[head] = new; delta = lakh/100
    drop_head:   old = fs.spend.pop(head) (missing -> ValueError); delta = -old
    set_capital: fs.capital_items[head] = lakh / 100 (replacing any line of that name); fs.capital follows; delta = new - old
    After all entries: fs.debt = fs.debt + total delta; fs.gap = (fs.rev_spend + fs.capital - fs.revenue) / fs.revenue.
    Return [{"id", "kind", "head", "delta_lakh": float(delta[0] * 100)}] in order. No entries -> [] and fs untouched.
    """
    if not entries:
        return []

    total_delta = np.zeros_like(fs.debt)
    notes = []

    for e in entries:
        if e.kind == "set_head":
            old = fs.spend.get(e.head, np.zeros_like(fs.debt))
            new = np.full(fs.debt.shape, e.lakh / 100.0)
            fs.spend[e.head] = new
            delta = new - old
        elif e.kind == "add_to_head":
            if e.head not in fs.spend:
                raise ValueError(f"entry {e.id}: head '{e.head}' not in fs.spend")
            old = fs.spend[e.head]
            delta = np.full(fs.debt.shape, e.lakh / 100.0)
            new = old + delta
            if e.rename_to:
                del fs.spend[e.head]
                fs.spend[e.rename_to] = new
            else:
                fs.spend[e.head] = new
        elif e.kind == "drop_head":
            if e.head not in fs.spend:
                raise ValueError(f"entry {e.id}: head '{e.head}' not in fs.spend")
            old = fs.spend.pop(e.head)
            delta = -old
        elif e.kind == "set_capital":                      # D21 F3 (A-PF-P1): the Annual Plan sets a capital line (replacing it if present)
            old = fs.capital_items.get(e.head, np.zeros_like(fs.debt))
            new = np.full(fs.debt.shape, e.lakh / 100.0)
            fs.capital_items[e.head] = new
            fs.capital = fs.capital - old + new
            delta = new - old
            if e.head == ANNUAL_PLAN_HEAD:
                fs.notes["annual_plan"] = True                 # the investment register then takes this line as net of the Development Fund
        elif e.kind == "add_to_revenue":
            if e.head not in fs.head:
                raise ValueError(f"entry {e.id}: head '{e.head}' not in fs.head")
            delta_val = np.full(fs.debt.shape, e.lakh / 100.0)
            fs.head[e.head] = fs.head[e.head] + delta_val
            delta = -delta_val
        else:
            raise ValueError(f"unsupported entry kind: {e.kind}")

        total_delta = total_delta + delta
        delta_lakh = float(e.lakh) if e.kind == "add_to_revenue" else float(np.asarray(delta)[0] * 100.0)
        notes.append({
            "id": e.id,
            "kind": e.kind,
            "head": e.head,
            "delta_lakh": delta_lakh,
        })

    fs.debt = fs.debt + total_delta
    fs.gap = (fs.rev_spend + fs.capital - fs.revenue) / fs.revenue

    return notes


def drop_before_year(fs, entries: list[Entry]) -> list[dict]:
    """A-LG4: remove each drop_head entry's head from fs.spend (missing -> ValueError); the debt is not changed.
    Returns notes like apply() with delta_lakh = 0.0 and "dropped_lakh" = the head's last value."""
    notes = []
    for e in entries:
        if e.kind != "drop_head":
            raise ValueError(f"{e.id}: drop_before_year takes drop_head entries only")
        if e.head not in fs.spend:
            raise ValueError(f"{e.id}: head {e.head!r} is not in the fiscal state")
        old = fs.spend.pop(e.head)
        notes.append({"id": e.id, "kind": e.kind, "head": e.head, "delta_lakh": 0.0,
                      "dropped_lakh": float(np.asarray(old)[0] * 100)})
    if entries:
        fs.gap = (fs.rev_spend + fs.capital - fs.revenue) / fs.revenue
    return notes
