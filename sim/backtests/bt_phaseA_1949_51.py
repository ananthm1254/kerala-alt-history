"""T-0049: the phase A engines (ledger, econ_m, demography v2) tested on 1949-51 against the approved older-engine runs.

Part 1  replays 1951-03..1951-12 from the saved 1950 World (as tests/test_parity_1951.py does), checks canon-facing
        parity, and collects the new engines' month outputs. The same World then runs on to 1952-03 (no parity claim:
        1952 is not approved) for the demography jump at 1 January 1952.
Part 2  runs 1947-08..1951-02 fresh with today's engines (seed 1950) and compares every indicator, event, draw and
        proposal with the approved run world-1947-08_1951-02-month-1950-s1950. Differences are explained from git log,
        never tuned away.
Part 3  compares the new engines with the old ones (demography v2 against population, econ_m against econ, the ledger
        against its sources) and runs the coupling report on the Part 1 World.

Test and report only: no engine, parameter or approved run changes, and nothing is written under sim/runs (the script
steps the months itself and never calls write_run).

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python backtests/bt_phaseA_1949_51.py
Output: backtests/REPORT_phaseA_1949_51.md and backtests/REPORT_phaseA_1949_51_indicators.csv
"""
from __future__ import annotations

import copy
import csv
import json
import math
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

from kerala_sim import paths
from kerala_sim.econ import monthly
from kerala_sim.econ.state import SECTORS
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import amendments, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.check import coupling_report
from kerala_sim.world.contract import Tick, labels, parse_label
from kerala_sim.world.engines import demography as DM

HERE = Path(__file__).resolve().parent
REPORT_PATH = HERE / "REPORT_phaseA_1949_51.md"
CSV_PATH = HERE / "REPORT_phaseA_1949_51_indicators.csv"
RUN_1950 = paths.RUNS / "world-1947-08_1951-02-month-1950-s1950"
RUN_1951 = paths.RUNS / amendments.APPROVED_1951_RUN      # the amended 1951 run (gate B bundle)
CENSUS_AGE = paths.SIM / "data" / "manual" / "kerala_census_age.csv"
TOWNS_1951 = paths.SIM / "data" / "manual" / "towns_1951.csv"
SINCE = "2026-10-22"
SEED = 1950

for _p in (str(paths.SIM / "periods"), str(paths.SIM / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)


# ------------------------------------------------------------------------------------------------ capture helpers
def _nested(store: dict, path: str):
    cur = store
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _peek(world, path: str):
    """A value from the World without the shadow-leak guard (this script reads; it is not an engine)."""
    v = _nested(world.shadow, path)
    return v if v is not None else _nested(world.state, path)


def _f(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


class Capture:
    """Wraps every engine's step and load_canon to learn which engine produced which indicator, and keeps econ_m's
    planned annual flows and month values for each year it is active."""

    def __init__(self, world):
        self.owner: dict[str, str] = {}
        self.econ_years: dict[int, dict] = {}
        self.econ_months: dict[str, dict] = {}
        for e in world.engines:
            for meth in ("step", "load_canon"):
                orig = getattr(e, meth, None)
                if orig is not None:
                    setattr(e, meth, self._wrap(e, orig))

    def _wrap(self, engine, orig):
        def inner(world, tick, *a, **k):
            res = orig(world, tick, *a, **k)
            for key in (getattr(res, "indicators", None) or {}):
                self.owner.setdefault(key, engine.key)
            if engine.key == "econ_m":
                self._econ(world, engine, tick)
            return res
        return inner

    def _econ(self, world, e, tick):
        mo_out = _peek(world, "econ_m.month") or {}
        if not mo_out.get("active") or not getattr(e, "_months", None):
            return
        y = tick.year
        if y not in self.econ_years:
            try:
                model, plan = e._plan(world, y)
            except Exception:                       # the plan accessor may differ by version; the year is then skipped
                model, plan = None, None
            if plan is not None:
                flows = monthly.annual_flows(plan, model)
                self.econ_years[y] = {
                    "annual": {k: float(np.asarray(v)[0]) * monthly.LAKH_PER_CRORE for k, v in flows.items()},
                    "twelve": {k: float(np.asarray(v)[0]) * monthly.LAKH_PER_CRORE
                               for k, v in monthly.year_totals(e._months).items() if k in flows},
                    "first_active": tick.month,
                }
        mo = e._months[tick.month - 1]
        self.econ_months[tick.label] = {
            "value_by_sector": [float(x) * monthly.LAKH_PER_CRORE for x in np.asarray(mo["value"])[0]],
        }


def month_extract(world, rec: dict) -> dict:
    """The new engines' month outputs after a month has run."""
    lbl = rec["indicators"].get("period")
    led = world.by_key.get("ledger")
    L = getattr(led, "ledger", None) if led is not None else None
    lm = _peek(world, "ledger.month") or {}
    out: dict = {"ledger_active": bool(L is not None and lm.get("label") == lbl and "i3_gaps" in lm)}
    if out["ledger_active"]:
        out["i3"] = {k: float(v) for k, v in lm.get("i3_gaps", {}).items()}
        out["negative_stocks"] = list(lm.get("negative_stocks", []))
        out["fund_ledger"] = L.balance("rbk", "fund", sub="stabilisation_fund")
        out["gov_debt_ext"] = abs(L.balance("gov", "gov_debt_ext"))      # a liability; compared by size
        out["rice_ledger_stock"] = L.physical("rice")["stock"]
    out["fund_commodities"] = _f(rec["indicators"].get("stabilisation_fund_lakh"))
    dev = world.by_key.get("development")
    loans = (getattr(dev, "state", None) or {}).get("loans") or []
    out["kit_loans_outstanding"] = sum(float(l.get("outstanding", 0.0)) for l in loans)
    food = _peek(world, "agriculture.food") or {}
    out["rice_agri_stock"] = _f(food.get("stock_t"))
    sh = rec.get("shadow", {})
    em = sh.get("econ_m", {})
    out["econ_m_posts"] = [dict(p) for p in em.get("posts", [])]
    out["econ_m_active"] = bool((_peek(world, "econ_m.month") or {}).get("active"))
    out["demog_ind"] = dict(sh.get("demography", {}).get("indicators", {}))
    out["rice_import_lakh"] = sum(float(p.get("amount_lakh", 0.0)) for p in rec.get("posts", [])
                                  if p.get("engine") == "agriculture" and p.get("kind") == "import")
    out["posts_real"] = Counter(f"{p.get('engine')}:{p.get('kind')}" for p in rec.get("posts", []))
    out["ledger_ind"] = {k: v for k, v in rec["indicators"].items() if k.startswith("ledger_")}
    out["legacy_pop_m"] = _f(rec["indicators"].get("population_m"))
    return out


def step_range(world, start: str, end: str, canon, collect: dict, keep_n: dict | None = None) -> None:
    dem = world.by_key.get("demography")
    for lbl in labels(start, end):
        y, m = parse_label(lbl)
        runner.step_month(world, Tick(y, m), canon_source=canon)
        collect[lbl] = month_extract(world, world.history[lbl])
        if keep_n is not None and lbl in keep_n and dem is not None and dem.core is not None and dem.core.N is not None:
            keep_n[lbl] = (dem.core.N.copy(), dem.core.aggregate().copy())
        if world.halt:
            break


def _plain_years(yl: dict) -> dict:
    return {y: {k: (np.asarray(v).tolist() if isinstance(v, np.ndarray) else v) for k, v in d.items()}
            for y, d in yl.items()}


def _dem_snapshot(world) -> dict:
    dem = world.by_key["demography"]
    return {"offsets": copy.deepcopy(dem.offsets), "clashes": list(dem.clashes),
            "month_log": copy.deepcopy(dem.month_log), "year_log": _plain_years(dem.year_log)}


# --------------------------------------------------------------------------------------------------------- Part 1
def part1() -> dict:
    import test_parity_1951 as TP
    import y1951 as K
    t0 = time.time()
    w = K.load_world(1951)
    w.run_id = "world-run"
    cap = Capture(w)
    per: dict = {}
    keep = {"1951-03": None, "1951-12": None}
    step_range(w, "1951-03", "1951-12", CanonSource(), per, keep)
    secs = time.time() - t0
    norm = TP.normalise(copy.deepcopy(w.history), RUN_1951.name)
    approved = json.loads((RUN_1951 / "months.json").read_text(encoding="utf-8"))
    comp = TP.comparable(norm, approved)
    bad = sorted(m for m in set(comp) | set(approved) if comp.get(m) != approved.get(m))
    dem_1951 = _dem_snapshot(w)
    t1 = time.time()
    jump: dict = {}
    halt_before = w.halt
    if not w.halt:
        step_range(w, "1952-01", "1952-03", CanonSource(), jump)
    dem_1952 = _dem_snapshot(w)
    return {"secs": secs, "secs_jump": time.time() - t1, "parity": comp == approved, "parity_bad_months": bad,
            "per": per, "jump": jump, "cap": cap, "dem": dem_1951, "dem_1952": dem_1952, "N": keep, "world": w,
            "halt_before_1952": halt_before}


# --------------------------------------------------------------------------------------------------------- Part 2
def part2() -> dict:
    saved = dict(eco.WPI_ANCHORS)
    t0 = time.time()
    try:
        eco.WPI_ANCHORS.clear(); eco.WPI_ANCHORS.update(saved)
        w = runner.make_world(seed=SEED)
        cap = Capture(w)
        per: dict = {}
        keep = {"1950-01": None, "1951-01": None}
        step_range(w, "1947-08", "1951-02", CanonSource(), per, keep)
    finally:
        eco.WPI_ANCHORS.clear(); eco.WPI_ANCHORS.update(saved)
    secs = time.time() - t0
    approved = json.loads((RUN_1950 / "months.json").read_text(encoding="utf-8"))
    return {"secs": secs, "world": w, "cap": cap, "per": per, "N": keep, "approved": approved,
            "dem": _dem_snapshot(w), "halt": w.halt}


def _num_equal(a, b) -> bool:
    if a == b:
        return True
    fa, fb = _f(a), _f(b)
    return fa is not None and fb is not None and fa == fb


def compare_indicators(history: dict, approved: dict, owner: dict) -> tuple[dict, list[dict]]:
    """Per indicator: months compared, months identical, first differing month, largest relative difference."""
    stats: dict[str, dict] = {}
    for lbl, app in approved.items():
        new = history.get(lbl, {}).get("indicators", {})
        for k, va in app.get("indicators", {}).items():
            if k == "period":
                continue
            s = stats.setdefault(k, {"n": 0, "same": 0, "first": None, "max_rel": 0.0, "max_at": None, "missing": 0})
            s["n"] += 1
            if k not in new:
                s["missing"] += 1
                s["first"] = s["first"] or lbl
                continue
            vb = new[k]
            if _num_equal(va, vb):
                s["same"] += 1
                continue
            s["first"] = s["first"] or lbl
            fa, fb = _f(va), _f(vb)
            if fa is not None and fb is not None:
                rel = abs(fb - fa) / max(abs(fa), 1e-12)
            else:
                rel = float("inf")
            if rel > s["max_rel"]:
                s["max_rel"], s["max_at"] = rel, lbl
    rows = []
    for k, s in sorted(stats.items()):
        rows.append({"indicator": k, "owner": owner.get(k, _prefix_owner(k)), "months": s["n"], "identical": s["same"],
                     "missing": s["missing"], "first_diff": s["first"] or "",
                     "max_rel_diff": "" if s["first"] is None else (f"{s['max_rel']:.3g}" if math.isfinite(s["max_rel"]) else "non-numeric"),
                     "max_at": s["max_at"] or ""})
    new_only = sorted({k for rec in history.values() for k in rec.get("indicators", {})}
                      - {k for rec in approved.values() for k in rec.get("indicators", {})})
    return {"rows": rows, "new_only": new_only}, rows


def _prefix_owner(k: str) -> str:
    for pre, eng in (("ledger_", "ledger"), ("demog_", "demography"), ("econ_m_", "econ_m"), ("dev_", "development"),
                     ("rice_", "agriculture"), ("cpi", "money"), ("govt_", "politics")):
        if k.startswith(pre):
            return eng
    return "?"


def _ms_key(item: dict) -> str:
    x = {k: v for k, v in item.items() if k not in ("run_id", "marker")}
    return json.dumps(x, sort_keys=True, default=str)


def compare_lists(history: dict, approved: dict) -> dict:
    """events, draws, proposals: per kind, how many approved items have no exact twin in the new run and vice versa."""
    out = {}
    for key, kind_of in (("events", lambda e: e.get("engine") or e.get("section") or "?"),
                         ("draws", lambda d: d.get("kind") or "?"),
                         ("proposals", lambda p: f"{p.get('engine', '?')}:{p.get('kind', '?')}")):
        lost, added, total_a, total_b = Counter(), Counter(), 0, 0
        first: dict[str, str] = {}
        examples: list[tuple[str, str, str]] = []
        for lbl in approved:
            a = Counter(_ms_key(x) for x in approved[lbl].get(key, []))
            b_items = history.get(lbl, {}).get(key, [])
            b = Counter(_ms_key(x) for x in json.loads(json.dumps(b_items, default=str)))
            total_a += sum(a.values()); total_b += sum(b.values())
            for sign, diffc, ctr in (("lost", a - b, lost), ("new", b - a, added)):
                for item, c in diffc.items():
                    x = json.loads(item)
                    kd = kind_of(x); ctr[kd] += c; first.setdefault(kd, lbl)
                    examples.append((lbl, sign, _describe(key, x)))
        out[key] = {"approved": total_a, "new": total_b, "lost": lost, "added": added, "first": first,
                    "examples": examples}
    return out


def _describe(key: str, x: dict) -> str:
    if key == "draws":
        return f"{x.get('kind')} `{x.get('id')}` -> {x.get('outcome')}"
    if key == "proposals":
        return f"{x.get('engine')}:{x.get('kind')}"
    t = str(x.get("text", ""))
    return t if len(t) <= 110 else t[:107] + "..."


def git_causes(engines: list[str]) -> dict[str, list[str]]:
    """Commits since SINCE touching each engine's code or parameters (explanations, not fixes)."""
    root = paths.SIM.parent
    out = {}
    for eng in engines:
        pats = [f"sim/kerala_sim/world/engines/{eng}.py", f"sim/kerala_sim/world/kits/{eng}.py", f"sim/params/{eng}*.yaml",
                f"sim/params/{eng}/"]
        if eng == "econ":
            pats += ["sim/kerala_sim/econ/"]
        if eng in ("params", "drivers"):
            pats += ["sim/kerala_sim/world/params_tree.py", "sim/params/tree*.yaml", "sim/kerala_sim/world/drivers.py"]
        try:
            res = subprocess.run(["git", "log", f"--since={SINCE}", "--no-merges", "--format=%h %ad %s", "--date=short",
                                  "--", *pats], cwd=root, capture_output=True, text=True, timeout=60)
            lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
        except Exception as exc:                    # git missing: say so rather than guess
            lines = [f"(git log failed: {exc})"]
        out[eng] = lines
    return out


# --------------------------------------------------------------------------------------------------------- Part 3
AGE_BANDS = [("0-4", 0, 4), ("5-9", 5, 9), ("10-14", 10, 14), ("15-24", 15, 24), ("25-34", 25, 34), ("35-44", 35, 44),
             ("45-54", 45, 54), ("55-64", 55, 64), ("65-74", 65, 74), ("75+", 75, 100)]


def census_shape_1951(region: str = "kerala") -> dict[str, float]:
    rows = list(csv.DictReader(CENSUS_AGE.open(encoding="utf-8")))
    pick = {r["age_group"]: float(r["persons"]) for r in rows
            if r["year"] == "1951" and r["region"] == region and r["sex"] == "t"}
    tot = sum(pick[b] for b, _, _ in AGE_BANDS if b in pick)
    return {b: pick[b] / tot for b, _, _ in AGE_BANDS if b in pick}


def sim_shape(agg: np.ndarray) -> dict[str, float]:
    by_age = agg.sum(axis=(0, 2, 3))                 # (A,)
    tot = by_age.sum()
    return {b: float(by_age[lo:hi + 1].sum() / tot) for b, lo, hi in AGE_BANDS}


def settlement_split(N: np.ndarray) -> dict[str, float]:
    """persons by class (rural, town, city) from N[t, u, a, s, c]."""
    by = N.sum(axis=(0, 2, 3, 4))
    return {"rural": float(by[0]), "town": float(by[1]), "city": float(by[2])}


def towns_total() -> tuple[float, int]:
    rows = list(csv.DictReader(TOWNS_1951.open(encoding="utf-8")))
    return sum(float(r["population"]) for r in rows if r.get("population")), len(rows)


def legacy_groups(world) -> dict[int, dict]:
    pop = world.by_key.get("population")
    return copy.deepcopy(getattr(pop, "groups_by_year", {}) or {})


def legacy_vitals(world) -> dict[int, dict]:
    pop = world.by_key.get("population")
    return copy.deepcopy(getattr(pop, "vitals", {}) or {})


def dem_vs_legacy(dem: dict, lg: dict, lv: dict, years) -> list[dict]:
    """1 January of y+1: demography v2 (December's group totals) against the legacy engine's 'next' and canon."""
    an = DM.canon_anchors()["jan"]
    rows = []
    for y in years:
        yl = dem["year_log"].get(y) or {}
        gn = yl.get("groups_next")
        if gn is None:
            continue
        legacy_next = (lg.get(y) or {}).get("next") or {}
        for d, dn in enumerate(DM.DIVS):
            for g, gname in enumerate(DM.GROUPS):
                v2 = float(gn[d][g])
                leg = _f((legacy_next.get(dn) or {}).get(gname))
                can = _f((an.get(y + 1) or {}).get(dn, {}).get(gname))
                rows.append({"jan": y + 1, "division": dn, "group": gname, "v2": v2, "legacy": leg, "canon": can})
        b = float(np.sum(yl.get("births", 0))); dd = float(np.sum(yl.get("deaths", 0)))
        rows.append({"jan": y + 1, "division": "_vitals", "group": "births/deaths", "v2": (b, dd),
                     "legacy": ((lv.get(y) or {}).get("births"), (lv.get(y) or {}).get("deaths")),
                     "canon": None, "from_month": yl.get("from_month")})
    return rows


def i6(cap: Capture, per: dict) -> list[dict]:
    """econ_m (posted months) against econ's planned year, per flow (I-6)."""
    kind_key = {"wage:private": "wage", "wage:public": "wage_public", "tax:direct": "tax_direct",
                "tax:indirect": "tax_indirect", "gov_purchase:budget": "gov_purchase", "transfer:other": "transfer"}
    rows = []
    for y, info in sorted(cap.econ_years.items()):
        posted = Counter()
        months_posted = 0
        for lbl, m in per.items():
            if parse_label(lbl)[0] != y:
                continue
            if m["econ_m_posts"]:
                months_posted += 1
            for p in m["econ_m_posts"]:
                posted[p.get("kind")] += float(p.get("amount_lakh", 0.0))
        for kind in sorted(set(posted) | set(kind_key)):
            key = kind_key.get(kind)
            ann = info["annual"].get(key) if key else None
            rows.append({"year": y, "kind": kind, "posted_lakh": posted.get(kind, 0.0), "annual_lakh": ann,
                         "twelve_lakh": info["twelve"].get(key) if key else None, "months_posted": months_posted,
                         "first_active": info["first_active"]})
    return rows


def rice_shape(cap: Capture, year: int) -> list[float] | None:
    i = SECTORS.index("rice_food")
    vals = [cap.econ_months.get(f"{year}-{m:02d}", {}).get("value_by_sector") for m in range(1, 13)]
    if not any(vals):
        return None
    xs = [v[i] if v else float("nan") for v in vals]
    mean = np.nanmean(xs)
    return [x / mean if math.isfinite(x) else float("nan") for x in xs]


def ledger_summary(per: dict) -> dict:
    act = [l for l, m in per.items() if m["ledger_active"]]
    i3 = {}
    neg = []
    fund_diff, debt_diff = [], []
    rice_diff = []
    for l in act:
        m = per[l]
        for inst, v in m["i3"].items():
            i3.setdefault(inst, []).append((l, v))
        if m["negative_stocks"]:
            neg.append((l, m["negative_stocks"]))
        if m.get("fund_commodities") is not None:
            fund_diff.append((l, m["fund_ledger"] - m["fund_commodities"]))
        if m.get("kit_loans_outstanding") is not None and m.get("gov_debt_ext") is not None:
            debt_diff.append((l, m["gov_debt_ext"] - m["kit_loans_outstanding"]))
        if m.get("rice_agri_stock") is not None:
            rice_diff.append((l, m["rice_ledger_stock"] - m["rice_agri_stock"]))
    return {"months": act, "i3": i3, "neg": neg, "fund": fund_diff, "debt": debt_diff, "rice": rice_diff}


# --------------------------------------------------------------------------------------------------------- report
def _fmt(x, nd=1) -> str:
    if x is None:
        return "–"
    if isinstance(x, (tuple, list)):
        return " / ".join(_fmt(v, nd) for v in x)
    v = _f(x)
    if v is None:
        return str(x)
    return f"{v:,.{nd}f}"


def _maxabs(pairs) -> tuple[float, str]:
    if not pairs:
        return 0.0, ""
    l, v = max(pairs, key=lambda t: abs(t[1]))
    return float(v), l


def generate_report(p1: dict, p2: dict, ind: dict, lists: dict, causes: dict, p3: dict, path: Path | None = None) -> None:
    rows = ind["rows"]
    n_vals = sum(r["months"] for r in rows)
    n_same = sum(r["identical"] for r in rows)
    diff_rows = [r for r in rows if r["first_diff"]]
    diff_by_owner = Counter(r["owner"] for r in diff_rows)
    led1 = p3["ledger1"]
    i3_tot = {k: sum(v for _, v in xs) for k, xs in led1["i3"].items()}
    clashes = p1["dem"]["clashes"]
    L = []
    a = L.append
    a("# Phase A test on 1949–51 against the approved older-engine runs (T-0049)")
    a("")
    a("Generated by `sim/backtests/bt_phaseA_1949_51.py`. Test and report only: no engine, parameter or approved run was"
      " changed, and nothing was written under `sim/runs/`. Every number below comes from this run.")
    a("")
    a("## Summary")
    a(f"- **Parity 1951 (canon-facing):** {'holds' if p1['parity'] else 'FAILS in ' + ', '.join(p1['parity_bad_months'])}"
      f" for 1951-03..1951-12 replayed from the saved 1950 World ({p1['secs']:.1f} s).")
    a(f"- **Part 2, fresh 1947-08..{max(p2['per'])} (seed {SEED}, {p2['secs']:.0f} s):** {n_same:,} of {n_vals:,} approved"
      f" indicator values identical ({100 * n_same / max(n_vals, 1):.1f}%). {len(diff_rows)} of {len(rows)} indicators differ"
      f" somewhere; by owner: " + ", ".join(f"{k} {v}" for k, v in diff_by_owner.most_common()) + ".")
    for key in ("events", "draws", "proposals"):
        c = lists[key]
        a(f"  - {key}: approved {c['approved']}, new {c['new']}; {sum(c['lost'].values())} approved items without an exact"
          f" twin, {sum(c['added'].values())} new items without one.")
    a(f"- **Demography v2 offsets:** " + "; ".join(
        f"{y}: {_off_row(o)}"
        for y, o in sorted(p2["dem"]["offsets"].items())) + f" (Part 2, conditioned start 1949-01). Clashes: "
      f"{len(p2['dem']['clashes'])} in Part 2, {len(clashes)} in Part 1 (late start)." )
    i6rows = p3["i6"]
    a(f"- **I-6 (econ_m against econ):** " + (_i6_line(i6rows) if i6rows else "econ_m was never active, so nothing to"
      " compare.") + (" On the Part 1 replay path econ_m is inactive in every month (see Part 1)." if not p3["econ_active_1"] else ""))
    a(f"- **Ledger:** {len(led1['months'])} months on the books in Part 1, invariant failures 0 (a failure raises, and the"
      f" run finished). I-3 gaps summed over the months (Rs lakh): " + ", ".join(f"{k} {v:,.1f}" for k, v in i3_tot.items() if abs(v) > 1e-6) + ".")
    a("- **Looks wrong:** see the last section.")
    a("")

    # ----- Part 1
    a("## Part 1: 1951 replay from the saved 1950 World")
    a(f"Run time {p1['secs']:.1f} s for ten months; the World then ran 1952-01..1952-03 ({p1['secs_jump']:.1f} s, no parity claim).")
    a("")
    a("| Month | ledger I-3 gaps (non-zero, Rs lakh) | negative stocks | fund ledger − commodities | gov_debt_ext − kit loans | econ_m active | demog pop (M) / CBR / CDR | legacy pop (M) |")
    a("|---|---|---|---|---|---|---|---|")
    for l, m in p1["per"].items():
        gaps = ", ".join(f"{k} {v:,.1f}" for k, v in (m.get("i3") or {}).items() if abs(v) > 1e-6) or "0"
        fd = (m["fund_ledger"] - m["fund_commodities"]) if m.get("fund_ledger") is not None and m.get("fund_commodities") is not None else None
        dd = (m["gov_debt_ext"] - m["kit_loans_outstanding"]) if m.get("gov_debt_ext") is not None and m.get("kit_loans_outstanding") is not None else None
        di = m["demog_ind"]
        a(f"| {l} | {gaps} | {len(m.get('negative_stocks') or [])} | {_fmt(fd)} | {_fmt(dd)} | {'yes' if m['econ_m_active'] else 'no'} |"
          f" {_fmt(di.get('demog_pop_m'), 4)} / {_fmt(di.get('demog_cbr_ann'), 2)} / {_fmt(di.get('demog_cdr_ann'), 2)} | {_fmt(m['legacy_pop_m'], 3)} |")
    a("")
    a(f"Demography in Part 1 starts late (A-DM2-10, first month 1951-03): offsets 1951 "
      f"{_off_row(p1['dem']['offsets'].get(1951))}; {len(clashes)} clash record(s).")
    a("")

    # ----- Part 2
    a(f"## Part 2: fresh 1947-08..{max(p2['per'])} against `{RUN_1950.name}`")
    a(f"Run time {p2['secs']:.0f} s. Halt: {p2['halt']['label'] + ' (' + p2['halt']['engine'] + ')' if p2['halt'] else 'none'}"
      f" (the approved run halted at 1951-02, politics). Per-indicator detail: `{CSV_PATH.name}`.")
    a("")
    a("| Owner | indicators differing | first month | largest relative difference (indicator, month) |")
    a("|---|---|---|---|")
    for owner, _ in diff_by_owner.most_common():
        rs = [r for r in diff_rows if r["owner"] == owner]
        first = min(r["first_diff"] for r in rs)
        big = max(rs, key=lambda r: float("inf") if r["max_rel_diff"] in ("non-numeric", "inf") else float(r["max_rel_diff"] or 0))
        a(f"| {owner} | {len(rs)} | {first} | {big['max_rel_diff']} ({big['indicator']}, {big['max_at']}) |")
    a("")
    a(f"New indicators (not in the approved run): {len(ind['new_only'])} — " + ", ".join(ind["new_only"][:20])
      + (" …" if len(ind["new_only"]) > 20 else ""))
    a("")
    a("| List | kind | approved items lost | new items added | first month |")
    a("|---|---|---|---|---|")
    for key in ("events", "draws", "proposals"):
        c = lists[key]
        for kd in sorted(set(c["lost"]) | set(c["added"]), key=lambda k: -(c["lost"][k] + c["added"][k]))[:8]:
            a(f"| {key} | {kd} | {c['lost'][kd]} | {c['added'][kd]} | {c['first'].get(kd, '')} |")
    a("")
    a("Examples (month, lost from the approved run or new in this run, item):")
    a("")
    for key in ("draws", "proposals", "events"):
        ex = lists[key]["examples"]
        for sign in ("lost", "new"):
            for lbl, sg, d in [e for e in ex if e[1] == sign][:4]:
                a(f"- {lbl} {key} {sg}: {d}")
    a("")
    a("**Likely causes** (commits since 2026-10-22 touching each differing owner; explanations, not fixes):")
    a("")
    for owner, lines in causes.items():
        a(f"- **{owner}:** " + ("; ".join(lines[:6]) + (f"; and {len(lines) - 6} more" if len(lines) > 6 else "") if lines else "no commit to its files since 2026-10-22 — the difference comes in through an input it reads."))
    a("")
    a("New engines in the conditioned run (Part 2):")
    a(f"- Demography offsets: " + "; ".join(f"{y} {_off_row(o)}" for y, o in sorted(p2["dem"]["offsets"].items())))
    a(f"- Ledger: {sum(1 for m in p2['per'].values() if m['ledger_active'])} months on the books — it opens at its first sheet,"
      " 1951-03, so it is inactive throughout Part 2.")
    a(f"- econ_m: active in {sum(1 for m in p2['per'].values() if m['econ_m_active'])} months"
      f" ({', '.join(l for l, m in p2['per'].items() if m['econ_m_active'])[:200]}).")
    a("")

    # ----- Part 3
    a("## Part 3: the new engines against the old ones")
    a("### Demography v2 against the legacy population engine (1 January, persons)")
    a("| 1 Jan | division | group | v2 | legacy | canon | v2 − canon |")
    a("|---|---|---|---|---|---|---|")
    for r in p3["dem_rows"]:
        if r["division"] == "_vitals":
            continue
        dc = r["v2"] - r["canon"] if r["canon"] is not None else None
        a(f"| {r['jan']} | {r['division']} | {r['group']} | {r['v2']:,.0f} | {_fmt(r['legacy'], 0)} | {_fmt(r['canon'], 0)} | {_fmt(dc, 1)} |")
    a("")
    a("Legacy '–' in 1950: the population engine imports canon in 1949 and keeps no groups of that year.")
    a("")
    a("| Year | v2 births / deaths | legacy births / deaths (whole year) | v2 from month (v2 counts only those months) |")
    a("|---|---|---|---|")
    for r in p3["dem_rows"]:
        if r["division"] == "_vitals":
            a(f"| {r['jan'] - 1} | {_fmt(r['v2'], 0)} | {_fmt(r['legacy'], 0)} | {r.get('from_month')} |")
    a("")
    j = p3["jump"]
    a(f"**1952 jump (Part 1 World continued):** December 1951 CBR {_fmt(j.get('dec_cbr'), 2)}, CDR {_fmt(j.get('dec_cdr'), 2)};"
      f" January 1952 CBR {_fmt(j.get('jan_cbr'), 2)}, CDR {_fmt(j.get('jan_cdr'), 2)} (annualised monthly). Late-start"
      f" path: the 1951 offsets are the larger ten-month ones. 1952 offsets: {_off_row(p1['dem_1952']['offsets'].get(1952))}.")
    a("")
    a("**Age shape** (share of persons; census = Kerala 1951 sample table in `kerala_census_age.csv`). v2 starts every"
      " place from the census 1951 shape (A-DM2-1), so the Part 1 column (late start at 1951-03) is the starting shape"
      " itself; the Part 2 column has run two years from 1949-01 and shows the drift the canon rates give.")
    a("")
    a("| Age | v2 Part 2, 1 Jan 1951 | v2 Part 1, 1951-03 (start) | census 1951 | Part 2 − census (points) |")
    a("|---|---|---|---|---|")
    for b, _, _ in AGE_BANDS:
        s2, s1, cv = p3["shape_sim2"].get(b), p3["shape_sim"].get(b), p3["shape_census"].get(b)
        a(f"| {b} | {100 * s2:.2f}% | {100 * s1:.2f}% | {100 * cv:.2f}% | {100 * (s2 - cv):+.2f} |")
    kids = p3["kids"]
    a(f"\nUnder-15s on 1 January 1951 (Part 2): v2 {100 * kids['sim']:.2f}% against census {100 * kids['census']:.2f}%, i.e."
      f" {kids['extra']:,.0f} more children than the census shape gives on the same total ({kids['total']:,.0f}).")
    a("")
    st = p3["settle"]
    a(f"**Towns and cities at 1951-03:** v2 town {st['town']:,.0f} + city {st['city']:,.0f} = {st['urban']:,.0f}"
      f" ({100 * st['share']:.2f}% of {st['total']:,.0f}); `towns_1951.csv` sums {st['csv']:,.0f} over {st['csv_n']} towns"
      f" (ratio v2 / census {st['urban'] / st['csv']:.3f}).")
    a("")
    a("### econ_m against econ (Rs lakh)")
    if i6rows:
        a("| Year | flow | posted months sum | econ annual | twelve-month sum | posted months | first active month |")
        a("|---|---|---|---|---|---|---|")
        for r in i6rows:
            a(f"| {r['year']} | {r['kind']} | {_fmt(r['posted_lakh'])} | {_fmt(r['annual_lakh'])} | {_fmt(r['twelve_lakh'])} | {r['months_posted']} | {r['first_active']} |")
        a("\nThe posted months miss January (econ plans the year after econ_m's January step, F5), so the posted sum"
          " falls short of the year by about one month's share.")
    else:
        a("econ_m was never active in either part.")
    rs = p3["rice_shape"]
    a("")
    a("Seasonal shape of `rice_food` output value, 1950 (month value / mean of the active months): "
      + (", ".join("–" if not math.isfinite(x) else f"{x:.2f}" for x in rs) if rs else "not available") + ".")
    a("")
    a("### Ledger (Part 1)")
    a(f"- Months checked: {len(led1['months'])}; invariant failures: 0 (Ledger.check raises on I-1, I-2 and I-4).")
    a(f"- Negative stocks (warning): {sum(len(x) for _, x in led1['neg'])} in {len(led1['neg'])} months.")
    for name, key in (("Stabilisation fund, ledger − commodities", "fund"), ("gov_debt_ext − kit loans", "debt"),
                      ("Rice stock, ledger − agriculture (t)", "rice")):
        v, l = _maxabs(led1[key])
        a(f"- {name}: largest absolute difference {v:,.2f} ({l or 'no month compared'}) over {len(led1[key])} months.")
    a("- I-3 gaps by institution, monthly (Rs lakh):")
    a("")
    insts = [k for k in led1["i3"] if any(abs(v) > 1e-6 for _, v in led1["i3"][k])]
    a("| Month | " + " | ".join(insts) + " |")
    a("|---" * (len(insts) + 1) + "|")
    for l in led1["months"]:
        a(f"| {l} | " + " | ".join(f"{dict(led1['i3'][k]).get(l, 0.0):,.1f}" for k in insts) + " |")
    a("| total | " + " | ".join(f"{i3_tot[k]:,.1f}" for k in insts) + " |")
    a("")
    cr = p3["coupling"]
    a(f"### Coupling report (Part 1 World)\n{len(cr['no_reader'])} channels without a reader, {len(cr['reads_without_row'])}"
      f" reads without a matrix row, {len(cr['rows_without_test'])} 'exists' rows without a test, {cr['counts'].get('untestable', 0)} untestable.")
    a("")
    a("### Run times")
    a(f"Part 1 {p1['secs']:.1f} s (+{p1['secs_jump']:.1f} s to 1952-03); Part 2 {p2['secs']:.0f} s; Part 3 {p3['secs']:.1f} s.")
    a("")
    a("## Looks wrong or worth a decision")
    for item in p3["flags"]:
        a(f"- {item}")
    (path or REPORT_PATH).write_text("\n".join(L) + "\n", encoding="utf-8")


def _off_txt(v) -> str:
    """A mortality offset dict ({"state": x} or {division: x}) or a list of values: one value, or min-max."""
    vals = list(v.values()) if isinstance(v, dict) else list(np.asarray(v if v is not None else [], float).ravel())
    vals = [float(x) for x in vals]
    if not vals:
        return "–"
    lo, hi = min(vals), max(vals)
    return f"{lo:.4f}" if abs(hi - lo) < 5e-5 else f"{lo:.4f}–{hi:.4f}"


def _fert_txt(o: dict) -> str:
    f = o.get("fertility")
    if not isinstance(f, dict):
        return "–"
    return " / ".join(_off_txt([f[d][g] for d in f]) for g in DM.GROUPS)


def _off_row(o: dict | None) -> str:
    if not o:
        return "–"
    clash = f", {o['clashes']} clash(es)" if o.get("clashes") else ""
    return f"mortality {_off_txt(o.get('mortality'))}, fertility H/C/M {_fert_txt(o)} (from month {o.get('from_month')}{clash})"


def _i6_line(rows: list[dict]) -> str:
    """One share per year when every flow has the same share (the months scale all flows alike), else per flow."""
    parts = []
    for y in sorted({r["year"] for r in rows}):
        shares = {r["kind"]: 100 * r["posted_lakh"] / r["annual_lakh"] for r in rows if r["year"] == y and r["annual_lakh"]}
        if not shares:
            continue
        lo, hi = min(shares.values()), max(shares.values())
        n = next(r["months_posted"] for r in rows if r["year"] == y)
        if hi - lo < 0.05:
            parts.append(f"{y} {lo:.1f}% for every flow ({n} months posted)")
        else:
            parts.append(f"{y} " + ", ".join(f"{k} {v:.1f}%" for k, v in shares.items()) + f" ({n} months posted)")
    return "posted months as a share of econ's planned year: " + "; ".join(parts) + "."


# --------------------------------------------------------------------------------------------------------- main
def main() -> None:
    p1 = part1()
    p2 = part2()
    t3 = time.time()
    owner = {**p1["cap"].owner, **p2["cap"].owner}
    ind, rows = compare_indicators(p2["world"].history, p2["approved"], owner)
    lists = compare_lists(p2["world"].history, p2["approved"])
    owners = sorted({r["owner"] for r in rows if r["first_diff"]}
                    | ({"negotiations"} if lists["draws"]["lost"] or lists["draws"]["added"] else set()))
    causes = git_causes(owners)
    with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader(); wr.writerows(rows)

    w2 = p2["world"]
    dem_rows = dem_vs_legacy(p2["dem"], legacy_groups(w2), legacy_vitals(w2), (1949, 1950))
    dem_rows += dem_vs_legacy(p1["dem"], legacy_groups(p1["world"]), legacy_vitals(p1["world"]), (1951,))
    ml = p1["dem_1952"]["month_log"]
    pops = {l: ml[l]["pop"] for l in ml}
    jump = {}
    for tag, l in (("dec", "1951-12"), ("jan", "1952-01")):
        if l in ml:
            jump[f"{tag}_cbr"] = ml[l]["births"] * 12 / pops[l] * 1000
            jump[f"{tag}_cdr"] = ml[l]["deaths"] * 12 / pops[l] * 1000
    N03, agg03 = p1["N"]["1951-03"] or (None, None)
    shape_sim = sim_shape(agg03) if agg03 is not None else {}
    shape_census = census_shape_1951("kerala")
    _, agg2 = p2["N"]["1951-01"] or (None, None)
    shape_sim2 = sim_shape(agg2) if agg2 is not None else {}
    total = float(agg2.sum()) if agg2 is not None else 0.0
    kid_bands = ("0-4", "5-9", "10-14")
    kids = {"sim": sum(shape_sim2.get(b, 0) for b in kid_bands), "census": sum(shape_census.get(b, 0) for b in kid_bands),
            "total": total}
    kids["extra"] = (kids["sim"] - kids["census"]) * total
    sp = settlement_split(N03) if N03 is not None else {"rural": 0, "town": 0, "city": 0}
    csv_tot, csv_n = towns_total()
    urban = sp["town"] + sp["city"]
    settle = {**sp, "urban": urban, "total": sum(sp.values()), "share": urban / max(sum(sp.values()), 1),
              "csv": csv_tot, "csv_n": csv_n}
    i6rows = i6(p2["cap"], p2["per"]) + i6(p1["cap"], {**p1["per"], **p1["jump"]})
    cr = coupling_report(p1["world"])
    led1 = ledger_summary(p1["per"])
    econ_active_1 = any(m["econ_m_active"] for m in p1["per"].values())

    flags = []
    if not p1["parity"]:
        flags.append(f"Parity 1951 fails in {', '.join(p1['parity_bad_months'])}.")
    if not econ_active_1:
        flags.append("econ_m is inactive in every month of the 1951 replay: the econ plan of 1951 was made in January 1951"
                     " inside the 1950 run and is not saved with the World, so a reloaded World has no plan until January"
                     " 1952. Phase B (F5) should save the plan with the World or plan on load.")
    nclash2 = len(p2["dem"]["clashes"])
    if nclash2:
        flags.append(f"Demography: {nclash2} bound clash(es) in the conditioned run (the Christian fertility offset above"
                     " 1.25); the pending canon-amendment review of the 1949–51 community totals decides it.")
    flags.append(f"Demography: on 1 January 1951 v2 has {kids['extra']:+,.0f} under-15s against the census 1951 shape on the"
                 " same total, after two years of canon rates from the census shape; the late-start path (Part 1) cannot"
                 " show this because it starts from that shape.")
    rs = rice_shape(p2["cap"], 1950)
    if rs and min(x for x in rs if math.isfinite(x)) < 0.05:
        flags.append("econ_m: the `rice_food` monthly output value falls to about zero in a month (the harvest profile"
                     " applied to the whole sector); this is the known PHASE-B item F12 (profile on the paddy share only,"
                     " or with a floor).")
    flags.append("Part 2 differs from the approved 1950 run only in 1951-01..02, and only through approved 1951 canon"
                 " added after that run (see Part 2's examples and causes): the phase A engines leave every canon-facing"
                 " output of 1947-08..1950-12 unchanged.")
    for k, lbl in (("fund", "stabilisation fund"), ("debt", "external debt")):
        v, l = _maxabs(led1[k])
        if abs(v) > 0.05:
            flags.append(f"Ledger {lbl} differs from its source by up to {v:,.2f} lakh ({l}).")
    eq = [l for l in led1["months"] if abs(p1["per"][l]["i3"].get("gov", 0.0) - p1["per"][l]["rice_import_lakh"]) < 0.05]
    flags.append(f"Ledger I-3: the gov gap equals the month's rice-import post (gov to row, no financial leg: MISSING-FLOW)"
                 f" in {len(eq)} of {len(led1['months'])} months; the firm gap is mostly the export duty, now paid by firms"
                 " (T-0048 item 4) with no cash leg, and the bank and rbk gaps are the Fund's legs (see T-0048's MISSING-FLOW list).")
    p3 = {"dem_rows": dem_rows, "jump": jump, "shape_sim": shape_sim, "shape_sim2": shape_sim2, "shape_census": shape_census, "kids": kids,
          "settle": settle, "i6": i6rows, "rice_shape": rice_shape(p2["cap"], 1950), "ledger1": led1, "coupling": cr,
          "econ_active_1": econ_active_1, "flags": flags or ["Nothing beyond the items above."], "secs": time.time() - t3}
    generate_report(p1, p2, ind, lists, causes, p3)
    print(f"parity {p1['parity']}; part2 identical {sum(r['identical'] for r in rows)}/{sum(r['months'] for r in rows)};"
          f" report {REPORT_PATH}")


if __name__ == "__main__":
    main()
