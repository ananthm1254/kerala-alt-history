"""Calendar: which registry items are due in a given month (sim/MONTHLY.md §1 and §5).

Items live in ``sim/calendar/*.yaml`` (one record per recurring item); real dated events in
``sim/calendar/real/<series>.csv``; Kerala's memberships and offices in ``state/registries/*.yaml``.

    from kerala_sim import calendar as cal
    for d in cal.due(1948, 7):
        print(d.section, d.title, d.when, d.eligibility)

Eligibility: an item with ``requires: [member:ioc]`` is ``ok`` when Kerala is a member, ``needs decision`` while the
membership is undecided or applied for, ``context only`` when Kerala is not a member but the item is marked
``context: true``, and hidden otherwise. An item is never due before the body exists (``exists_from``).
"""
from __future__ import annotations

import calendar as _pycal
import csv
import datetime as dt
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from kerala_sim import yamlcache

from .paths import CALENDAR, REGISTRIES

SECTIONS = ("headlines", "world", "politics", "crown", "foreign", "economy", "finance", "society", "culture", "sport",
            "science", "infrastructure", "law", "people", "indicators", "draws")
LAYERS = {"M": "heartbeat", "Q": "quarterly", "A": "annual", "S": "scheduled (real dates)", "D": "decennial/cyclic",
          "T": "triggered (hazard)", "L": "storyline"}
RULES = {"quarterly", "annual", "months", "every", "term", "real", "once", "hazard", "storyline"}
IMPORTANCE = {"high": 0, "medium": 1, "low": 2}
OK, DECIDE, CONTEXT, HIDDEN = "ok", "needs decision", "context only", "hidden"


@dataclass
class Due:
    """One item due in a month. ``when`` describes a real dated event or a term deadline."""
    item: dict
    when: str = ""
    eligibility: str = OK
    note: str = ""

    def __getattr__(self, k):            # id, title, section, layer, engine, importance, status, research, wiki
        try:
            return self.__dict__["item"].get(k, "")
        except KeyError:
            raise AttributeError(k)

    def line(self) -> str:
        bits = [f"[{self.item['layer']}] {self.item['title']}"]
        if self.when:
            bits.append(self.when)
        if self.eligibility != OK:
            bits.append(self.eligibility)
        if self.item.get("status") in ("proposed", "transplant"):
            bits.append(self.item["status"])
        if self.note:
            bits.append(self.note)
        return " | ".join(bits)


# --------------------------------------------------------------------------- loading
def load_items(directory: Path = CALENDAR) -> list[dict]:
    items: list[dict] = []
    for f in sorted(directory.glob("*.yaml")):
        for it in yamlcache.load(f) or []:
            it["_file"] = f.name
            items.append(it)
    _validate(items, directory)
    return items


def load_registries(directory: Path = REGISTRIES) -> dict:
    return {f.stem: yamlcache.load(f) or {} for f in sorted(directory.glob("*.yaml"))}


@lru_cache(maxsize=None)
def load_real(series: str, directory: Path = CALENDAR / "real") -> tuple[dict, ...]:
    rows = []
    with open(directory / f"{series}.csv", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            r["_start"], r["_end"] = _span(r["start"], r.get("end", ""))
            rows.append(r)
    return tuple(rows)


def _validate(items: list[dict], directory: Path) -> None:
    ids = [i.get("id") for i in items]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise ValueError(f"duplicate calendar ids: {sorted(dup)}")
    for it in items:
        where = f"{it.get('_file')}:{it.get('id')}"
        for k in ("id", "title", "section", "layer", "rule"):
            if k not in it:
                raise ValueError(f"{where}: missing {k}")
        if it["section"] not in SECTIONS:
            raise ValueError(f"{where}: unknown section {it['section']}")
        if it["layer"] not in LAYERS:
            raise ValueError(f"{where}: unknown layer {it['layer']}")
        rule = it["rule"]
        if rule != "monthly":
            kinds = [k for k in rule if k in RULES] if isinstance(rule, dict) else []
            extra = set(rule) - set(kinds) - ({"start", "month"} if kinds == ["every"] else set()) if kinds else set()
            if len(kinds) != 1 or extra:
                raise ValueError(f"{where}: bad rule {rule}")
            if "real" in rule and not (directory / "real" / f"{rule['real']}.csv").exists():
                raise ValueError(f"{where}: missing real/{rule['real']}.csv")


# --------------------------------------------------------------------------- dates
def _span(start: str, end: str) -> tuple[dt.date, dt.date]:
    s, e = _parse(start, first=True), _parse(end or start, first=False)
    return s, e


def _parse(v: str, first: bool) -> dt.date:
    v = v.strip()
    if len(v) == 7:                                     # YYYY-MM: the whole month
        y, m = int(v[:4]), int(v[5:])
        return dt.date(y, m, 1 if first else _pycal.monthrange(y, m)[1])
    return dt.date.fromisoformat(v)


def month_span(year: int, month: int) -> tuple[dt.date, dt.date]:
    return dt.date(year, month, 1), dt.date(year, month, _pycal.monthrange(year, month)[1])


def _ym(v) -> tuple[int, int]:
    """(year, month) of a registry date "YYYY", "YYYY-MM" or "YYYY-MM-DD"; a bare year counts as January."""
    v = str(v)
    return int(v[:4]), int(v[5:7]) if len(v) >= 7 else 1


def _fmt(r: dict) -> str:
    s, e = r["_start"], r["_end"]
    if len(r["start"].strip()) == 7:
        dates = f"{s:%b %Y} (month only)"
    elif s == e:
        dates = f"{s.day} {s:%b %Y}"
    elif s.year == e.year:
        dates = f"{s.day} {s:%b} – {e.day} {e:%b %Y}"
    else:
        dates = f"{s.day} {s:%b %Y} – {e.day} {e:%b %Y}"
    return f"{r['name']}, {r['host']}: {dates}"


# --------------------------------------------------------------------------- rules
def _get(regs: dict, path: str):
    node = regs.get("offices", {})
    for k in path.split("."):
        node = node[k]
    return node


def _rule_hits(item: dict, year: int, month: int, regs: dict) -> list[tuple[str, str]]:
    """(when, note) pairs if the rule fires in this month, else []."""
    rule = item["rule"]
    if rule == "monthly":
        return [("", "")]
    kind = next(k for k in rule if k in RULES)
    v = rule[kind]
    if kind == "quarterly":
        return [("", "")] if month in v else []
    if kind == "annual":
        return [("", "")] if month == v else []
    if kind == "months":
        return [("", "")] if month in v else []
    if kind == "every":                                 # {every: 10, start: 1951, month: 3}
        start, m = int(rule["start"]), int(rule.get("month", 1))
        return [("", "")] if year >= start and (year - start) % v == 0 and month == m else []
    if kind == "once":
        return [("", "")] if str(v)[:7] == f"{year}-{month:02d}" else []
    if kind == "hazard":
        return [("", "")] if v == "monthly" or (isinstance(v, list) and month in v) else []
    if kind == "storyline":
        hit = {"monthly": True, "quarterly": month in (3, 6, 9, 12), "annual": month == 1}[v]
        return [("", "")] if hit else []
    if kind == "term":
        node = _get(regs, v)
        last = str(node["last_general_election"])
        if node.get("general_elections"):                # dated list: the last election before the planned month
            past = [str(e) for e in node["general_elections"] if _ym(e) < (year, month)]
            if not past:
                return []
            last = max(past, key=_ym)
        due_y = int(last[:4]) + int(node["term_years"])
        status = " (term length proposed)" if node.get("term_status") == "proposed" else ""
        if len(last) >= 7:
            due_m = int(last[5:7])
            return [(f"term expires {due_y}-{due_m:02d}{status}", "")] if (year, month) == (due_y, due_m) else []
        return ([(f"term expires during {due_y}{status}", "month of the last election not fixed in canon: listed in January")]
                if (year, month) == (due_y, 1) else [])
    if kind == "real":
        a, b = month_span(year, month)
        return [(_fmt(r), r.get("notes", "")) for r in load_real(v) if r["_start"] <= b and r["_end"] >= a]
    raise ValueError(f"{item['id']}: unknown rule {kind}")


def _status(body: dict, year: int, month: int) -> str:
    """A body's status in a month: from its dated `history` [{from, status}] when it has one (undecided before the
    first entry), else its single `status`."""
    hist = body.get("history")
    if not hist:
        return body.get("status", "undecided")
    past = [h for h in hist if _ym(h["from"]) <= (year, month)]
    return max(past, key=lambda h: _ym(h["from"]))["status"] if past else "undecided"


def _eligibility(item: dict, year: int, regs: dict, month: int = 1) -> str | None:
    """OK, a 'needs decision …' or 'context only …' string, HIDDEN, or None when the body does not exist yet."""
    mem = regs.get("memberships", {})
    undecided, absent = [], []
    for req in item.get("requires", []):
        kind, key = req.split(":", 1)
        if kind != "member":
            raise ValueError(f"{item['id']}: unknown requirement {req}")
        if key not in mem:
            raise ValueError(f"{item['id']}: {key} not in state/registries/memberships.yaml")
        body = mem[key]
        if year < int(body.get("exists_from", 0)):
            return None
        st = _status(body, year, month)
        if st in ("undecided", "applied"):
            undecided.append(f"{key} ({st})")
        elif st != "member":
            absent.append(f"{key} ({st})")
    if absent:
        return f"{CONTEXT}: not a member of {', '.join(absent)}" if item.get("context") else HIDDEN
    if undecided:
        return f"{DECIDE}: {', '.join(undecided)}"
    return OK


# --------------------------------------------------------------------------- queries
def due(year: int, month: int, items: list[dict] | None = None, regs: dict | None = None,
        show_hidden: bool = False) -> list[Due]:
    items = load_items() if items is None else items
    regs = load_registries() if regs is None else regs
    out: list[Due] = []
    for it in items:
        if year < int(it.get("from", 0)) or year > int(it.get("until", 9999)):
            continue
        hits = _rule_hits(it, year, month, regs)
        if not hits:
            continue
        el = _eligibility(it, year, regs, month)
        if el is None or (el == HIDDEN and not show_hidden):
            continue
        out.extend(Due(it, when, el, note) for when, note in hits)
    out.sort(key=lambda d: (SECTIONS.index(d.item["section"]), IMPORTANCE.get(d.item.get("importance"), 3), d.item["id"]))
    return out


def year_schedule(year: int, items: list[dict] | None = None, regs: dict | None = None,
                  show_hidden: bool = False) -> dict[int, list[Due]]:
    items = load_items() if items is None else items
    regs = load_registries() if regs is None else regs
    return {m: due(year, m, items, regs, show_hidden) for m in range(1, 13)}


def by_section(dues: list[Due]) -> dict[str, list[Due]]:
    out: dict[str, list[Due]] = {}
    for d in dues:
        out.setdefault(d.item["section"], []).append(d)
    return out
