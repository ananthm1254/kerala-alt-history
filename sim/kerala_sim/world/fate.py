"""D17 W5: event fates. The `depends_on` grammar, its parser and validator, and the pure check of an event against `record + delta`.

Design D17 4.5. A real event in `sim/data/world/event.csv` carries a `depends_on` string. Empty or `none` means replay (A-WD8): the event
happens as recorded and nothing is checked. Otherwise the string is a conjunction of terms joined by ` & `:

    level(VAR OP THRESHOLD)          a level on a world variable: record + delta must satisfy the comparison (OP is < <= > >=)
    margin(VAR, REAL, UNIT)          a margin: VAR's delta is a change in the winner's lead; the event forks only if the lead falls by MORE than REAL
    person(NAME; OFFICE)             a named Kerala-born person holds the office (the persons channel of worlddelta lists who is absent)
    event(ID)                        another event happened as recorded (not forked)

THRESHOLD and REAL are a number or `gap:NAME`. A named gap is a number we do not hold; a term with a gap is reported as unevaluable and never forks.
A variable with no published delta is treated as no delta (A-WD-FT1). The record is never changed: a fork is a would-be fork with evidence.

Nothing here draws a random number or reads a clock. `evaluate_event` is a pure function of its arguments.
"""
from __future__ import annotations

import csv
import operator
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from .. import paths

EVENT_CSV = paths.DATA / "world" / "event.csv"
DEPENDS_CSV = paths.DATA / "world" / "event_depends.csv"

OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}
_NUM = r"-?\d+(?:\.\d+)?"
_VAL = rf"(?:{_NUM}|gap:\w+)"
_RE = {
    "level": re.compile(rf"^level\(\s*([a-z][\w.]*)\s*(<=|>=|<|>)\s*({_VAL})\s*\)$"),
    "margin": re.compile(rf"^margin\(\s*([a-z][\w.]*)\s*,\s*({_VAL})\s*,\s*(\w+)\s*\)$"),
    "person": re.compile(r"^person\(\s*([^;()]+?)\s*;\s*([^;()]+?)\s*\)$"),
    "event": re.compile(r"^event\(\s*([\w:.\-]+)\s*\)$"),
}


class GrammarError(ValueError):
    pass


@dataclass(frozen=True)
class Var:
    """A world variable a condition may name. `delta` comes from the world engines (a key of the deltas dict); `record` from the world record."""
    unit: str
    kind: str                 # "level" or "lead": which terms may use it
    chain: str                # the chain of causes from Kerala to this variable, for the evidence (D17 4.5, section 4.4)
    record_source: str        # where the record value lives (or why it is a gap)


# The registry. The deltas of all of these are named gaps today: nothing publishes them until D18 (India's reduced model and politics block) and W6 (Ceylon, Gulf).
VARS: dict[str, Var] = {
    "india.reserves_cover_weeks": Var("weeks", "level",
        "Kerala's exports and remittances stop going to India's account (twin minus alternate) -> India's current account -> India's reserves -> weeks of import cover",
        "World Bank WDI FI.RES.TOTL.CD (reserves incl. gold, US$) over NE.IMP.GNFS.CD (imports of goods and services, US$) / 52, from country_year (A-WD-FT5); 1960 on"),
    "india.election.lead_seats": Var("seats", "lead",
        "Kerala's trade and remittance deltas -> India's prices, output and budget -> the swing for the party in power -> its seats beyond the majority line",
        "Lok Sabha results (Election Commission of India; Wikipedia list, grade B); the delta needs D18's politics block (not built: a gap)"),
    "ceylon.election.lead_seats": Var("seats", "lead",
        "Kerala's tea and coir competition and its demand for Ceylon's rice and goods -> Ceylon's export earnings and prices -> the swing -> seats beyond the majority line",
        "Ceylon/Sri Lanka parliamentary results (Wikipedia list, grade B); the delta needs the Ceylon tier 1 model (W6, not built: a gap)"),
    "ceylon.presidential.lead_pct": Var("points", "lead",
        "as for ceylon.election.lead_seats, in points of the second-count vote",
        "Election Commission of Sri Lanka results (Wikipedia, grade B); the delta needs the Ceylon tier 1 model (W6, not built: a gap)"),
}


@dataclass(frozen=True)
class Term:
    kind: str                       # none, level, margin, person, event
    text: str
    var: str = ""
    op: str = ""
    value: float | None = None      # threshold (level) or real margin (margin); None when `gap` is set
    gap: str = ""
    unit: str = ""
    name: str = ""
    office: str = ""
    event_id: str = ""


def _val(s: str) -> tuple[float | None, str]:
    return (None, s[4:]) if s.startswith("gap:") else (float(s), "")


def parse_term(text: str) -> Term:
    t = text.strip()
    if t == "none":
        return Term("none", t)
    for kind, rx in _RE.items():
        m = rx.match(t)
        if not m:
            continue
        g = m.groups()
        if kind == "level":
            v, gap = _val(g[2])
            return Term("level", t, var=g[0], op=g[1], value=v, gap=gap)
        if kind == "margin":
            v, gap = _val(g[1])
            return Term("margin", t, var=g[0], value=v, gap=gap, unit=g[2])
        if kind == "person":
            return Term("person", t, name=g[0], office=g[1])
        return Term("event", t, event_id=g[0])
    raise GrammarError(f"cannot parse condition {text!r}")


def parse(depends_on: str) -> list[Term]:
    """The terms of a `depends_on` string; an empty string or `none` is no term (replay)."""
    s = (depends_on or "").strip()
    if s in ("", "none"):
        return []
    terms = [parse_term(p) for p in s.split(" & ")]
    if any(t.kind == "none" for t in terms):
        raise GrammarError("`none` cannot be combined with other terms")
    return terms


def load_events(path: Path | str | None = None) -> dict[str, dict]:
    with open(path or EVENT_CSV, newline="", encoding="utf-8") as fh:
        return {r["id"]: r for r in csv.DictReader(fh)}


def load_sources(path: Path | str | None = None) -> dict[str, dict]:
    p = Path(path or DEPENDS_CSV)
    if not p.is_file():
        return {}
    with open(p, newline="", encoding="utf-8") as fh:
        return {r["id"]: r for r in csv.DictReader(fh)}


def month_of(ev: dict) -> str:
    """The month an event falls due: the month of its start date (A-WD-FT3)."""
    return (ev.get("date") or "")[:7]


def validate(events: dict[str, dict], persons: list[dict] | None = None, sources: dict[str, dict] | None = None) -> list[str]:
    """Every problem with the `depends_on` column: grammar, variables, units, ids, order in time, cycles, persons, sources. Empty list means sound."""
    errs: list[str] = []
    graph: dict[str, set[str]] = {}
    for eid, ev in events.items():
        raw = ev.get("depends_on", "")
        try:
            terms = parse(raw)
        except GrammarError as e:
            errs.append(f"{eid}: {e}")
            continue
        for t in terms:
            if t.kind in ("level", "margin"):
                v = VARS.get(t.var)
                if v is None:
                    errs.append(f"{eid}: unknown variable {t.var}")
                    continue
                if (t.kind == "level") != (v.kind == "level"):
                    errs.append(f"{eid}: {t.var} is a {v.kind} variable, used in a {t.kind} term")
                if t.kind == "margin":
                    if t.unit != v.unit:
                        errs.append(f"{eid}: unit {t.unit} for {t.var}, which is in {v.unit}")
                    if t.value is not None and t.value <= 0:
                        errs.append(f"{eid}: a margin must be above zero, got {t.value}")
            elif t.kind == "event":
                o = events.get(t.event_id)
                if o is None:
                    errs.append(f"{eid}: depends on unknown event {t.event_id}")
                elif t.event_id == eid:
                    errs.append(f"{eid}: depends on itself")
                else:
                    graph.setdefault(eid, set()).add(t.event_id)
                    if month_of(o) > month_of(ev):
                        errs.append(f"{eid}: depends on {t.event_id}, which falls later")
            elif t.kind == "person" and persons is not None:
                if not any(p["name"] == t.name and t.office.lower() in p["office"].lower() for p in persons):
                    errs.append(f"{eid}: person {t.name} / {t.office} is not in twin_persons")
        if terms and sources is not None and not (sources.get(eid, {}).get("source") or "").strip():
            errs.append(f"{eid}: a condition with no source")
    for start in graph:                                   # cycles
        seen, stack = set(), [start]
        while stack:
            x = stack.pop()
            for y in graph.get(x, ()):
                if y == start:
                    errs.append(f"{start}: cycle through {x}")
                    stack.clear()
                    break
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
    if sources is not None:
        for eid in sources:
            if eid not in events:
                errs.append(f"{eid}: in the sources file but not in the event table")
            elif sources[eid]["depends_on"] != events[eid].get("depends_on", ""):
                errs.append(f"{eid}: event.csv and event_depends.csv disagree")
    return errs


def dependents(events: dict[str, dict], root: str) -> list[str]:
    """Events that depend on `root`, directly or through other events, in date order (the reopening set, G6)."""
    direct: dict[str, set[str]] = {}
    for eid, ev in events.items():
        try:
            for t in parse(ev.get("depends_on", "")):
                if t.kind == "event":
                    direct.setdefault(t.event_id, set()).add(eid)
        except GrammarError:
            continue
    out, stack, seen = [], [root], {root}
    while stack:
        for y in sorted(direct.get(stack.pop(), ())):
            if y not in seen:
                seen.add(y)
                out.append(y)
                stack.append(y)
    return sorted(out, key=lambda i: (events[i].get("date", ""), i))


@lru_cache(maxsize=1)
def _country_year() -> dict:
    """India's reserves (FI.RES.TOTL.CD, US$, includes gold) and imports of goods and services (NE.IMP.GNFS.CD) by year, from the world record's
    country_year table (WDI, built by build_world_country_year.py, kept outside the tree under paths.WORLD_DATA). Empty if the table is not there."""
    p = paths.WORLD_DATA / "world" / "country_year.csv"
    out: dict = {}
    if not p.is_file():
        return out
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["country"] == "IND" and r["series"] in ("FI.RES.TOTL.CD", "NE.IMP.GNFS.CD") and r["value"] != "":
                out[(r["series"], int(r["year"]))] = float(r["value"])
    return out


def records_for(year: int) -> dict:
    """The record values of the registry's level variables for a year; a variable with no figure is left out (a gap, never a zero).
    `india.reserves_cover_weeks` = the year's reserves over 1/52 of the year's imports of goods and services (A-WD-FT5, weak: a year-end stock over a yearly flow)."""
    cy = _country_year()
    out: dict = {}
    res, imp = cy.get(("FI.RES.TOTL.CD", year)), cy.get(("NE.IMP.GNFS.CD", year))
    if res is not None and imp:
        out["india.reserves_cover_weeks"] = res / (imp / 52.0)
    return out


@dataclass
class TermResult:
    term: Term
    status: str                     # holds, fails, gap, inconsistent
    detail: dict = field(default_factory=dict)


def evaluate_term(t: Term, deltas: dict, records: dict, absent_persons: set, forked: set) -> TermResult:
    """One term against `record + delta`. `deltas` and `records` map a variable to a number; a variable absent from `deltas` has no delta."""
    if t.kind == "level":
        v = VARS[t.var]
        d = {"var": t.var, "unit": v.unit, "op": t.op, "chain": v.chain}
        rec = records.get(t.var)
        if t.value is None:
            return TermResult(t, "gap", {**d, "gap": t.gap, "what": "threshold", "record": rec})
        if rec is None:
            return TermResult(t, "gap", {**d, "gap": f"record:{t.var}", "what": "record value", "record_source": v.record_source})
        delta = deltas.get(t.var)
        d.update(record=rec, delta=delta, threshold=t.value, delta_missing=delta is None)
        if not OPS[t.op](rec, t.value):
            return TermResult(t, "inconsistent", {**d, "what": "the record itself does not satisfy the condition"})
        if not delta:
            return TermResult(t, "holds", d)
        d["value"] = rec + delta
        return TermResult(t, "holds" if OPS[t.op](rec + delta, t.value) else "fails", d)
    if t.kind == "margin":
        v = VARS[t.var]
        d = {"var": t.var, "unit": t.unit, "chain": v.chain}
        if t.value is None:
            return TermResult(t, "gap", {**d, "gap": t.gap, "what": "real margin"})
        delta = deltas.get(t.var)
        d.update(real_margin=t.value, delta=delta, delta_missing=delta is None)
        if delta is None:
            return TermResult(t, "holds", d)
        return TermResult(t, "fails" if -delta > t.value else "holds", d)       # the rule: only a delta larger than the real margin forks (D17 4.5)
    if t.kind == "person":
        return TermResult(t, "fails" if t.name in absent_persons else "holds", {"person": t.name, "office": t.office})
    if t.kind == "event":
        return TermResult(t, "fails" if t.event_id in forked else "holds", {"event": t.event_id})
    return TermResult(t, "holds", {})


def evaluate_event(ev: dict, deltas: dict, records: dict, absent_persons: set | frozenset = frozenset(), forked: set | frozenset = frozenset()) -> dict:
    """The verdict on one event. status: replay (no condition), holds, fork (a term fails), gap (a term cannot be evaluated and none fails),
    inconsistent (the record itself fails a level term: a mistake in the condition, never a fork)."""
    terms = parse(ev.get("depends_on", ""))
    if not terms:
        return {"id": ev["id"], "status": "replay", "terms": []}
    rs = [evaluate_term(t, deltas, records, set(absent_persons), set(forked)) for t in terms]
    st = [r.status for r in rs]
    status = "fork" if "fails" in st else "inconsistent" if "inconsistent" in st else "gap" if "gap" in st else "holds"
    return {"id": ev["id"], "status": status,
            "terms": [{"term": r.term.text, "kind": r.term.kind, "status": r.status, **r.detail} for r in rs]}
