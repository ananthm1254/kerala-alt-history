"""Mechanical run review (framework review T6, T-0107): `world check RUN` also writes review.md.

Items 1 to 5 are built; 6 to 8 wait for R4, X7 and X2. Findings only: nothing here edits a run or decides. Every section
says how many findings it has so that Claude reads the counts first. Thresholds and the `flat_ok` list live in
params/checks.yaml (rules of kind `jump` and `flat_ok`; `check()` ignores kinds it does not know).
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from .. import paths
from .check import load_rules

MAX_ROWS = 40
DEATH_WORDS = re.compile(r"\b(dies|died|death|funeral|passes away|passed away|obituary|mourn)\b", re.I)


def _months(run: Path) -> dict:
    return json.loads((run / "months.json").read_text(encoding="utf-8"))


def _world_dir(run: Path) -> Path | None:
    for sub in ("world_approved", "world"):
        if (run / sub / "world.json").is_file():
            return run / sub
    return None


def _prev_run(run: Path, year: int) -> Path | None:
    cands = sorted(p for p in run.parent.glob(f"world-{year - 1}-01_{year - 1}-12-steer-*") if (p / "months.json").is_file())
    return cands[-1] if cands else None


def _kickoff(run: Path, year: int) -> Path | None:
    cands = sorted(p for p in run.parent.glob(f"kickoff-{year}-s*") if (p / "ensemble.csv").is_file())
    return cands[0] if cands else None


def _num(v):
    if isinstance(v, bool) or v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# --- 1. the dead in later events
def dead_names(run: Path, months: dict) -> list[dict]:
    wd = _world_dir(run)
    dead: dict[str, tuple[str, str]] = {}           # name -> (death year or month, source)
    if wd is not None:
        p = wd / "politics" / "politicians.csv"
        if p.is_file():
            for r in csv.DictReader(p.open(encoding="utf-8", newline="")):
                m = re.match(r"died (\d{4})", r.get("status") or "")
                if m:
                    dead[r["name"]] = (m.group(1), "politicians.csv")
        pj = wd / "people" / "people.json"
        if pj.is_file():
            for d in json.loads(pj.read_text(encoding="utf-8")).get("dead", []):
                name = d if isinstance(d, str) else d.get("name")
                when = "" if isinstance(d, str) else str(d.get("date") or d.get("label") or "")
                if name:
                    dead[name] = (when[:7] or "0000", "people engine")
        ents = wd / "entities" / "person.jsonl"
        if ents.is_file():
            for line in ents.read_text(encoding="utf-8").splitlines():
                e = json.loads(line)
                if e.get("end") and e.get("end_reason") in ("death", None) and len(str(e["end"])) >= 4:
                    dead.setdefault(e["name"], (str(e["end"])[:7], "entity registry"))
    labels = sorted(months)
    out = []
    for name, (when, src) in sorted(dead.items()):
        pat = re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)")
        first_death = when if len(when) == 7 else None
        hits = []
        for lab in labels:
            for ev in months[lab].get("events", []) or []:
                text = ev.get("text", "")
                if not pat.search(text):
                    continue
                if len(when) == 4:                      # year only: a same-year death event fixes the month
                    if lab[:4] > when:
                        if not DEATH_WORDS.search(text):
                            hits.append((lab, text))
                    elif lab[:4] == when:
                        if first_death is None and DEATH_WORDS.search(text):
                            first_death = lab
                        elif first_death is not None and lab > first_death and not DEATH_WORDS.search(text):
                            hits.append((lab, text))
                elif lab > when and not DEATH_WORDS.search(text):
                    hits.append((lab, text))
        for lab, text in hits:
            out.append({"name": name, "died": when, "source": src, "label": lab, "text": text[:140]})
    return out


# --- 2. December to January
def year_jumps(months: dict, prev: Path | None, rules: list[dict]) -> tuple[list[dict], str]:
    if prev is None:
        return [], "no previous approved run found"
    pm = _months(prev)
    first, last = sorted(months)[0], sorted(pm)[-1]
    cfg = next((r for r in rules if r.get("kind") == "jump"), {})
    default, per = float(cfg.get("default", 0.5)), cfg.get("columns") or {}
    out = []
    a, b = pm[last].get("indicators") or {}, months[first].get("indicators") or {}
    for col, v in b.items():
        x, y = _num(a.get(col)), _num(v)
        if x is None or y is None or x == 0:
            continue
        rel = abs(y / x - 1.0)
        thr = float(per.get(col, default))
        if rel > thr:
            out.append({"column": col, "from": f"{last}: {x:g}", "to": f"{first}: {y:g}", "change": f"{rel:.0%}", "limit": f"{thr:.0%}"})
    return out, f"{prev.name} {last} against {first}"


# --- 3. flat columns
def _csv_cols(run: Path) -> dict[str, list[str]]:
    p = run / "indicators.csv"
    rows = list(csv.DictReader(p.open(encoding="utf-8", newline=""))) if p.is_file() else []
    return {c: [r[c] for r in rows] for c in (rows[0] if rows else [])}


def _same(a, b) -> bool:
    x, y = _num(a), _num(b)
    return (x == y) if x is not None and y is not None else (a == b)


def flat_columns(run: Path, rules: list[dict], prev: Path | None) -> dict:
    """Columns of indicators.csv (the run's own table) with one value all year. `annual_like`: blank in some months or different
    from the previous run's last month (published or changed once a year, so flat in a 12-month run by design); `monthly_flat`: the same as
    the previous December too (nothing moves it). Claude sorts the second list into `flat_ok`."""
    ok = set()
    for r in rules:
        if r.get("kind") == "flat_ok":
            ok.update(r.get("annual", []) or [])
            ok.update(r.get("flat", []) or [])
    cols = _csv_cols(run)
    pcols = _csv_cols(prev) if prev is not None else {}
    empty, annual, monthly = [], [], []
    for c, vals in cols.items():
        if c == "period":
            continue
        if all(v == "" for v in vals):
            empty.append(c)
        else:
            have = [v for v in vals if v != ""]
            if all(_same(have[0], v) for v in have):
                changed = c in pcols and pcols[c] and not _same(pcols[c][-1], have[0])
                (annual if len(have) < len(vals) or changed else monthly).append(c)
    return {"empty": [c for c in empty if c not in ok], "annual_like": [c for c in annual if c not in ok],
            "monthly_flat": [c for c in monthly if c not in ok], "total_columns": len(cols) - 1, "flat_ok_listed": len(ok)}


# --- 4. the kickoff ensemble band
def ensemble_band(run: Path, months: dict, year: int) -> tuple[list[dict], str]:
    k = _kickoff(run, year)
    if k is None:
        return [], f"no kickoff ensemble for {year} beside the run"
    import pandas as pd
    df = pd.read_csv(k / "ensemble.csv")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])
    q = df.groupby(["indicator", "month"])["value"].quantile([0.05, 0.95]).unstack()
    q.columns = ["lo", "hi"]
    nseeds = df["seed"].nunique()
    per: dict[str, list] = {}
    for lab, rec in months.items():
        for col, v in (rec.get("indicators") or {}).items():
            x = _num(v)
            if x is None or (col, lab) not in q.index:
                continue
            lo, hi = q.loc[(col, lab)]
            slack = max(1e-9, 0.005 * max(abs(lo), abs(hi)))      # the band of a near-deterministic indicator is a point
            if x < lo - slack or x > hi + slack:
                per.setdefault(col, []).append((lab, x, lo, hi))
    out = []
    for col, items in sorted(per.items()):
        lab, x, lo, hi = items[0]
        out.append({"column": col, "months_outside": len(items), "first": lab, "value": f"{x:g}", "band": f"{lo:g} to {hi:g}"})
    return out, f"{k.name}: {nseeds} seeds, 5th to 95th percentile by month"


# --- 5. menu outcomes with effects have their facts (A-NG6)
def menu_facts(run: Path) -> tuple[list[dict], str]:
    wd = _world_dir(run)
    if wd is None or not (wd / "negotiations" / "negotiations.json").is_file() or not (wd / "effects" / "effects.json").is_file():
        return [], "no saved World beside the run"
    from .effects import effects_of
    from .kits.negotiate import load
    outcomes = json.loads((wd / "negotiations" / "negotiations.json").read_text(encoding="utf-8")).get("outcomes", {})
    facts = json.loads((wd / "effects" / "effects.json").read_text(encoding="utf-8")).get("facts", {})
    menus = {}
    for f in sorted((paths.SIM / "params" / "negotiations").glob("*.yaml")):
        mf = load(f.stem)
        for m in (mf.menus if mf else []):
            menus.setdefault(m.key, m)
    out, checked, nomenu = [], 0, 0
    for key, oc in sorted(outcomes.items()):
        menu = menus.get(key)
        if menu is None:
            nomenu += 1
            continue
        for e in effects_of(menu, oc):
            if e.get("kind") == "fact":
                checked += 1
                if e["name"] not in facts:
                    out.append({"menu": key, "outcome": oc, "fact": e["name"]})
    return out, f"{checked} fact effects checked over {len(outcomes)} outcomes ({nomenu} without a menu file entry, e.g. templated)"


# --- the report
def _table(rows: list[dict]) -> list[str]:
    if not rows:
        return ["None.", ""]
    cols = list(rows[0])
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows[:MAX_ROWS]:
        lines.append("| " + " | ".join(str(r[c]).replace("|", "/") for c in cols) + " |")
    if len(rows) > MAX_ROWS:
        lines.append(f"| ... {len(rows) - MAX_ROWS} more | " + " | ".join("" for _ in cols[1:]) + " |")
    return lines + [""]


def review(run: Path, rules: list[dict] | None = None) -> tuple[str, dict]:
    run = Path(run)
    rules = load_rules() if rules is None else rules
    months = _months(run)
    labels = sorted(months)
    year = int(labels[0][:4])
    prev = _prev_run(run, year)
    counts: dict = {}
    md = [f"# Review findings: {run.name}", "",
          "Mechanical findings only (framework review T6). Claude reads them and does the judgement items; nothing here decides.", ""]

    d = dead_names(run, months)
    counts["dead_names"] = len(d)
    md += [f"## 1. Names of the dead in later events ({len(d)})", ""] + _table(d)

    j, note = year_jumps(months, prev, rules)
    counts["year_jumps"] = len(j)
    md += [f"## 2. December to January level jumps ({len(j)})", "", f"Against {note}. Limits: `jump` rule in params/checks.yaml.", ""] + _table(j)

    f = flat_columns(run, rules, prev)
    counts.update(flat_empty=len(f["empty"]), flat_annual_like=len(f["annual_like"]), flat_monthly=len(f["monthly_flat"]))
    md += [f"## 3. Constant or empty indicator columns (of {f['total_columns']}; {f['flat_ok_listed']} listed in flat_ok)", "",
           f"- empty all year: {len(f['empty'])} {f['empty']}",
           f"- constant, but different from the previous December (annual-looking): {len(f['annual_like'])} {f['annual_like']}",
           f"- constant and equal to the previous December (monthly and flat, Claude to sort): {len(f['monthly_flat'])} {f['monthly_flat']}", ""]

    b, note = ensemble_band(run, months, year)
    counts["outside_band"] = len(b)
    md += [f"## 4. Indicators outside the kickoff 5th to 95th band ({len(b)} columns)", "", note + ".", ""] + _table(b)

    m, note = menu_facts(run)
    counts["menu_facts_missing"] = len(m)
    md += [f"## 5. Menu outcomes whose fact is missing from effects.facts ({len(m)})", "", note + " (A-NG6).", ""] + _table(m)

    md += ["## 6. Fallbacks that fired", "", "Not built: waits for R4 (fallback log).", "",
           "## 7. Hidden items in public records", "", "Not built: waits for X7.", "",
           "## 8. Coupling counts", "", "Not built: waits for X2 (`world check --coupling` exists separately).", ""]
    from . import targets as targets_mod
    a = targets_mod.anchor_findings(run)
    counts["anchors_failing"] = len(a)
    md += [f"## 9. Anchors outside their band ({len(a)})", "",
           "Real Kerala figures in params/targets_1950s.yaml (D16 phase 7 A); `world targets RUN` prints the whole table. Guides are never findings.", ""] + _table(a)
    return "\n".join(md), counts
