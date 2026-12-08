"""The year-cycle adapter of core v3 (V3-1962-PLAN section 1; V3-264): the World CLI's verbs on v3.

    python -m kerala_sim.core_v3.year kickoff 1962 [--seeds 20]
    python -m kerala_sim.core_v3.year propose 1962
    python -m kerala_sim.core_v3.year run 1962 --stop-at 1962-12 [--seed 1962] [--path approved] [--force]
    python -m kerala_sim.core_v3.year resume RUN [--stop-at 1962-12]
    python -m kerala_sim.core_v3.year check RUN
    python -m kerala_sim.core_v3.year approve RUN
    python -m kerala_sim.core_v3.year lookahead 1962 --to 1962-09

A year starts from the approved state of the year before: `sim/runs/v3-approved/YYYY-12/sim.pkl` (the whole `Sim`, pickled; the cut kind `v3:YYYY-12` in cuts.py)
and, for 1962, from the approved 1961 World (the default cut 1961-12). The steer (`sim/steer/YYYY.yaml`, the main checkout, read only) is applied by steer_v3
on the path "approved"; every item is applied once (ids kept in `state.hist["steer_done"]`), so `resume` can reread the file the halt's answers were added to.
The run dir is the World's shape (`inputs.yaml`, `months.json`, `indicators.csv`, `summary.md`, `check.md`, `reports/`, `snapshots/YYYY-MM/sim.pkl`, plus `halts/`
and `state.json`). Run dirs are not committed (.gitignore `sim/runs/v3-[!a]*/`; the approved pickles likewise).

Halts (1.2 of the plan): the budget month (steer `parliament.halt_sessions`, default [budget]), the campaign month of an election, and the major draws: a hazard with
deaths above `year.halt.hazard_deaths`, a bank capital loss in one month above `year.halt.fail_lakh`, a ministry falling, a constitutional bill reaching a vote, the
cover rule's devaluation halt, and any core appending to `sim.m["halts"]` (the Food Security Corporation's debt ceiling, V3-266). A halt stops the run after that month,
writes `halts/YYYY-MM.md` and saves the pickle; `resume` steps on from the next month."""
from __future__ import annotations

import argparse
import contextlib
import csv
import datetime
import json
import pickle
import shutil
import sys
from pathlib import Path

import numpy as np

from . import budget_rs, cuts, econ_rs_core, steer_v3
from .tick import Sim, build, next_label

SIMDIR = Path(__file__).resolve().parents[2]
_PYMODULE = SIMDIR.parent / "rust" / "kerala_econ" / "target" / "pymodule"      # the unzipped Rust module (econ_rs.mode > 0 imports kerala_econ from here)
if _PYMODULE.is_dir() and str(_PYMODULE) not in sys.path:
    sys.path.append(str(_PYMODULE))
RUNS = SIMDIR / "runs"
FLAGS = dict(politics=True, legislature=True, government=True, land=True, society=True)
SESSION_MONTH = {"spring": "02", "budget": "06", "winter": "11"}
FIRST_WORLD_YEAR = 1962                                                  # the first year that starts from the approved World (the default cut 1961-12)


def _jsonable(o):
    if hasattr(o, "tolist"):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


# ---------------------------------------------------------------- starting states
def approved_dir(year: int) -> Path:
    return cuts.APPROVED / f"{year}-12"


def approved_path(year: int) -> Path:
    return cuts.v3_cut_path(f"v3:{year}-12")


def run_dir_name(year: int, seed: int) -> str:
    return f"v3-{year}-01_{year}-12-steer-s{seed}"


def load_steer(year: int) -> dict:
    p = steer_v3.STEER_DIR / f"{year}.yaml"
    if not p.is_file():                                                        # V3-328: a missing steer was silently empty
        if year >= FIRST_WORLD_YEAR:
            raise SystemExit(f"no steering file {p}")
        return {}
    return steer_v3.load(year) or {}


def carry_open_bills(sim: Sim, prev_steer: dict) -> list:
    """D1 (V3-264): the World's kernel already holds the pinned bills still open at the cut, but their effects live in the legislature core's `inline` table,
    which a World cut does not carry. Re-register the effects of every pinned bill of the previous year's steer that is open in the kernel."""
    leg, out = getattr(sim, "legislature", None), []
    if leg is None:
        return out
    for sh in prev_steer.get("shocks") or []:
        v = sh.get("value") or {}
        if v.get("type") != "pinned_bill":
            continue
        key = f"pinned-{sh['id']}"
        b = leg.leg.bills.get(key)
        if b is not None and b.status == "open" and key not in leg.inline:
            leg.inline[key] = {"id": sh["id"], "effects": list(v.get("effects") or []), "commence": v.get("commence"), "title": b.title}
            out.append(f"{sh['id']} (pass by {v.get('pass_by')}, commence {v.get('commence')})")
    return out


SYNC_CHANGES = ("health.recal_m", "health.recal_f")                              # E1: calibration changes dated after an approval that must reach its pickle


def settled_before(year: int) -> set:
    """(lever, 'YYYY-MM') of every set_param in the steers before `year`: decisions already taken, so B3 does not hold them."""
    out: set = set()
    for p in sorted(steer_v3.STEER_DIR.glob("[0-9][0-9][0-9][0-9].yaml")):
        if int(p.stem) >= year:
            continue
        for d in (steer_v3.load(int(p.stem)) or {}).get("directives") or []:
            if d.get("set_param") and d.get("from"):
                out.add((d["set_param"], str(d["from"])[:7]))
    return out


def held_warnings(sim: Sim, steer: dict, year: int) -> list:
    """B3: the held decisions dated in `year` that the year's steer does not confirm."""
    ok = {(d.get("set_param"), str(d.get("from"))[:7]) for d in steer.get("directives") or []}
    return [f"WARNING held (decision: user, not confirmed in steer {year}): {name} {m}: stays {now}, scheduled {new}"
            for m, name, now, new in sim.levers.hold_unconfirmed(settled_before(year))
            if m[:4] == str(year) and (name, m) not in ok]


def sync_levers(sim: Sim) -> list:
    """V3-340: an approved pickle carries the lever table of its day, so a lever added to core_v3.yaml later (a new build's switch) is missing from it and
    `sim.L(name)` fails. Add every lever the yaml has that the table lacks, with the yaml's value and dated changes; existing levers keep the pickle's values
    (the steer's `set_param` history is theirs). Returns the names added."""
    from .levers import Levers
    fresh = Levers.load()
    added = [k for k in fresh.t if k not in sim.levers.t]
    for k in added:
        sim.levers.t[k] = {**fresh.t[k], "changes": [dict(c) for c in fresh.t[k]["changes"]]}
    for k, v in fresh.t.items():
        if v.get("decision"):                                                      # B3: the tag reaches levers the pickle already had
            sim.levers.t[k]["decision"] = v["decision"]
    for k in SYNC_CHANGES:
        if k in sim.levers.t and k in fresh.t:
            t = sim.levers.t[k]
            have = {str(c["from"]) for c in t["changes"]}
            t["changes"] = sorted(t["changes"] + [dict(c) for c in fresh.t[k]["changes"] if str(c["from"]) not in have and str(c["from"]) > sim.state.label],
                                  key=lambda c: c["from"])
    if added:
        sim.levers._cache.clear()
    return added


def start_sim(year: int, seed: int | None = None, shocks: bool = False) -> tuple[Sim, list]:
    """The sim at 1 January `year`: the approved pickle of year-1, or the approved World cut for the first year."""
    seed = int(seed if seed is not None else year)
    p = approved_path(year - 1)
    if p.is_file():
        sim = build(seed=seed, shocks=shocks, cut=f"v3:{year - 1}-12")          # the cut kind v3:YYYY-12 (cuts.py): the approved Sim
        added = sync_levers(sim)                                                # V3-340: levers added to core_v3.yaml since the approval
        warn = held_warnings(sim, load_steer(year) if (steer_v3.STEER_DIR / f"{year}.yaml").is_file() else {}, year)   # B3
        return sim, [f"approved v3 state {year - 1}-12 ({p})"] + ([f"{len(added)} levers added to the pickled table since the approval"] if added else []) + warn
    if year != FIRST_WORLD_YEAR:
        raise SystemExit(f"no approved v3 state for {year - 1}-12 ({p}); approve {year - 1} first")
    sim = build(seed=seed, shocks=shocks, **FLAGS)
    sim.levers.set("econ_rs.mode", int(sim.L("year.econ_rs_mode")), f"{FIRST_WORLD_YEAR}-01")   # V3-326: the year cycle runs the Rust engine
    carried = carry_open_bills(sim, load_steer(year - 1))
    return sim, [f"approved World 1961-12 (cut), open pinned bills carried: {', '.join(carried) or 'none'}"]


def apply_steer(sim: Sim, steer: dict, path: str = "approved", year: int | None = None) -> list:
    """steer_v3.apply for the items not applied yet (idempotent, so resume can reread an extended steer)."""
    done = sim.state.hist.setdefault("steer_done", set())
    rows: list = []
    sub: dict = {"year": steer.get("year", year or 0)}
    ids: list = []
    for k in ("directives", "shocks"):
        items = [x for x in steer.get(k) or [] if x.get("id", "?") not in done]
        if items:
            sub[k] = items; ids += [x.get("id", "?") for x in items]
    sp = [x for x in steer.get("spend") or [] if f"spend:{x.get('id')}" not in done]                  # V3-342 (A11)
    if sp:
        sub["spend"] = sp; ids += [f"spend:{x.get('id')}" for x in sp]
    cab = [c for c in steer.get("cabinet") or [] if f"cab:{c.get('name')}:{c.get('from')}" not in done]
    if cab:
        sub["cabinet"] = cab; ids += [f"cab:{c.get('name')}:{c.get('from')}" for c in cab]
    el = {k: v for k, v in (steer.get("elections") or {}).items() if f"elections.{k}" not in done}
    if el:
        sub["elections"] = el; ids += [f"elections.{k}" for k in el]
    driver = getattr(getattr(sim, "politics", None), "elections", None)            # 1965 builds F5: a halt's pacts added to an election already read
    for k, e in (steer.get("elections") or {}).items():
        if driver is not None and f"elections.{k}" in done and str(k) in driver.entries:
            driver.entries[str(k)].update({x: e[x] for x in ("stand_down", "alliances", "fronts") if x in e})
    for x in steer.get("found_party") or []:                                       # 1965 builds F4
        if f"found_party:{x.get('id')}" not in done:
            from . import parties_v3
            parties_v3.schedule(sim, x)
            ids.append(f"found_party:{x.get('id')}")
            rows.append({"id": x.get("id"), "kind": "found_party", "status": "applied", "how": f"{x.get('name')} founded from {x.get('from')}"})
    from . import cluster_firms
    for k, fn, key in (("spawn_company", cluster_firms.schedule, "spawn_company"), ("set_location", cluster_firms.schedule_location, "set_location"),
                         ("unlock_recipe", cluster_firms.schedule_unlock, "unlock_recipe"),
                         *[(k2, (lambda sm, sp, k2=k2: cluster_firms.schedule_policy(sm, k2, sp)), k2) for k2 in cluster_firms.POLICY_ITEMS]):     # A17 (V3-401); A19, A23 (V3-421)
        for x in steer.get(k) or []:
            if f"{k}:{x.get('id')}" not in done:
                fn(sim, x[key]); ids.append(f"{k}:{x.get('id')}")
                rows.append({"id": x.get("id"), "kind": k, "status": "applied", "how": f"{k} scheduled from {x[key].get('from')}"})
    if len(sub) > 1:
        rows += steer_v3.apply(sim, sub, path=path, budget=False)
    done.update(ids)
    sim.state.hist.setdefault("steer_rows", []).extend(rows)
    return rows


# ---------------------------------------------------------------- the month's record
def post_rows(m: dict) -> list:
    return [{"kind": k, "frm": a, "to": b, "amount_lakh": round(float(v), 5), "engine": "core_v3"} for k, a, b, v in m["posts"]]


def indicators(sim: Sim, r: dict) -> dict:
    """The World's indicator names where v3 has the figure (the mapping table; columns with no v3 owner are left out, see summary.md)."""
    m, s = sim.m, sim.state
    pw = getattr(getattr(sim, "politics", None), "pw", None)
    ind = {"period": r["label"], "econ_m_output_value_lakh": r["gdp"], "cpi_1939_100": r["cpi"], "rbk_cover_months": r["cover"], "labour_unemployment_pct": 100.0 * r["unemployment"],
           "hh_poverty_pct": 100.0 * r["poverty"], "population_m": r["pop"] / 1e6, "ledger_rbk_reserves_lakh": r["reserves"], "ration_sales_lakh": r["ration_sales"],
           "ration_subsidy_lakh": r["ration_subsidy"], "ration_procurement_lakh": float(m.get("proc", 0.0) + m.get("M_gov", 0.0)), "export_total_lakh": r["X"], "imports_total_lakh": r["M"],
           "revenue_total_lakh": r["revenue"], "gov_deficit_lakh": float(m.get("gov_deficit", 0.0)),
           "bank_capital_lakh": float(m["bank_capital"]), "bank_loans_lakh": r["loans"], "bank_deposits_lakh": r["deposits"]}
    if "p" in m:                                                                   # v3's own economy (econ_rs.mode 0 or 1)
        ind["rice_price_p0"], ind["ration_price"] = float(m["p"][0]), float(m["P_r"])
    if r.get("approval") is not None:
        ind["govt_approval_pct"] = 100.0 * float(r["approval"])
    if pw is not None:
        for k, v in pw.intention().items():
            ind[f"intention_{k}"] = round(100.0 * float(v), 3)
    if m.get("literacy") is not None:
        ind["adult_literacy"] = float(m["literacy"])
    ind.update(m.get("ind_extra") or {})                                       # mode 2 (V3-290, V3-292): fsc_* and the ration's stock months
    return ind


@contextlib.contextmanager
def rs_capture():
    """V3-341 (A13): while a month steps, keep the Rust month's numeric outputs (and the banks' totals) in `sim.m["rs_out"]` for `month_json`. A read-only
    wrapper on `econ_rs_core._write`; the engine's own code is untouched."""
    orig = econ_rs_core._write

    def wrapped(s, eng, out):
        orig(s, eng, out)
        d = {k: float(v) for k, v in dict(out).items() if isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool)}
        banks = out.get("banks") or []
        d["banks"] = {k: float(sum(b.get(k, 0.0) for b in banks)) for k in sorted({k for b in banks for k, v in b.items() if isinstance(v, (int, float, np.floating))})}
        s.m["rs_out"] = d
    econ_rs_core._write = wrapped
    try:
        yield
    finally:
        econ_rs_core._write = orig


def _division_pop(sim: Sim) -> dict:
    """V3-344 (A16): persons by division (v3's cells) for the Senate's reapportionment and the pages."""
    p = np.asarray(sim.state.cells.persons, float)
    d = p.reshape(p.shape[0], -1).sum(1)
    return {k: float(d[i]) for i, k in enumerate(("travancore", "cochin", "malabar", "canara", "islands"))}


def vitals_json(sim: Sim) -> dict:
    """V3-341 (A13): what v3's own cores report that the year page needs (births, deaths, education, health, literacy, urban share, plantations, sport)."""
    m = sim.m
    ed, he = m.get("education") or {}, m.get("health") or {}
    keep = lambda d, ks: {k: d[k] for k in ks if k in d}
    cr = m.get("crop") or {}
    ur = m.get("urban") or {}
    return {"births": float(m.get("births", 0.0)), "deaths": float(m.get("deaths", 0.0)), "literacy": m.get("literacy"),
            "education": keep(ed, ("ger", "enrol", "teachers", "ptr", "lit5", "lit5_f", "lit5_m", "lit7", "lit7_f", "lit7_m")),
            "health": keep(he, ("imr", "cbr", "cdr", "e0_m", "e0_f", "mmr", "tfr", "beds", "phc", "doctors", "nurses", "beds_per_100k")),
            "urban_share": ur.get("share"), "plantations_t": cr.get("pl_tonnes"), "division_pop": _division_pop(sim), "sport_year": (m.get("sport") or {}).get("year_medals"), "sport_results": (m.get("sport") or {}).get("results")}


def month_json(sim: Sim, r: dict) -> dict:
    h = sim.state.hist
    ev = [{"date": f"{r['label']}", "section": "politics", "marker": "(S: v3)", "text": t} for t in (getattr(sim.legislature, "log", []) or []) if str(t).startswith(r["label"])]
    leg = getattr(getattr(sim, "legislature", None), "leg", None)                 # V3-327: the month's Acts from the kernel's register (they were missing)
    for a in (getattr(leg, "acts", None) or []):
        if isinstance(a, dict) and str(a.get("iso", "")).startswith(r["label"]):
            ev.append({"date": a["iso"], "section": "legislature", "marker": "(S: v3)", "importance": "low" if a.get("routine") else "high",
                       "text": f"{a['iso']}: assent to the {a['title']} (Act {a['no']} of {a['year']}; {a.get('kind', '')})"})
    out = {"events": ev, "indicators": indicators(sim, r), "posts": post_rows(sim.m), "checks": {k: float(v) for k, v in r["checks"].items() if isinstance(v, (int, float, np.floating))},
           "halts": [list(x) for x in sim.m.get("halts", [])], "vitals": vitals_json(sim)}
    if sim.m.get("rs_out") is not None:                                           # V3-341 (A13): the Rust month, for tools/year_annual.py
        out["rs"] = {"out": sim.m["rs_out"], "annual_rs": sim.m.get("annual_rs"), "credit": sim.m.get("credit"), "fiscal": sim.m.get("econ_rs_fiscal"),
                     "revenue_lines": sim.m.get("revenue_lines"), "fsc": sim.m.get("fsc"), "imports_total": sim.m.get("imports_total"),
                     "by_place": sim.m.get("rs_division_output"), "bank_rate_rs": sim.m.get("bank_rate_rs"),
                     "poverty_v2": sim.m.get("poverty_v2"), "poverty_legacy": sim.m.get("poverty_legacy")}
    return out


# ---------------------------------------------------------------- halts
def _seen(sim: Sim) -> dict:
    h = sim.state.hist
    if "year_seen" not in h:
        leg = sim.legislature.leg
        h["year_seen"] = {"gov": tuple(sorted(leg.house.gov)), "pm": leg.house.pm, "const": {k: (b.stage, b.status) for k, b in leg.bills.items() if b.kind == "constitutional"}, "bank_cap": float(sim.m.get("bank_capital", 0.0)) if sim.m else None}
    return h["year_seen"]


def prime_seen(sim: Sim) -> None:
    _seen(sim)


def detect_halts(sim: Sim, steer: dict) -> list:
    """The halts that fire after this month's step, as (kind, text)."""
    L, label, m = sim.L, sim.state.label, sim.m
    out: list = []
    seen = _seen(sim)
    if float(L("year.halt.on")) <= 0:
        return out
    sessions = (steer.get("parliament") or {}).get("halt_sessions") or ["budget"]
    for ses in sessions:
        mo = SESSION_MONTH.get(str(ses))
        if mo and label[5:7] == (mo if ses != "budget" else f"{int(L('year.halt.budget_month')):02d}"):
            out.append(("session", f"the {ses} halt: {'the July budget and the Annual Plan tranche, with the budget session order paper' if ses == 'budget' else 'the session order paper'}"))
    for y, e in (steer.get("elections") or {}).items():
        em = str(e.get("month") or "")
        if em:
            yy, mm = int(em[:4]), int(em[5:7]) - int(L("year.halt.campaign_lead"))
            while mm < 1:
                yy, mm = yy - 1, mm + 12
            first = sim.state.hist.get("year_first_month") or label
            if label == max(f"{yy:04d}-{mm:02d}", first):
                out.append(("campaign", f"the campaign month of the {y} election ({em}, system {e.get('system')}, cutoff {e.get('cutoff')})"))
    hz = m.get("hazard")
    if hz is not None:
        dths = float(np.sum(hz["deaths"]))
        if dths > float(L("year.halt.hazard_deaths")):
            out.append(("hazard", f"a hazard with {dths:,.0f} deaths (limit {float(L('year.halt.hazard_deaths')):,.0f}); losses Rs {float(np.sum(hz['loss_lakh'])):,.0f} lakh, {float(np.sum(hz['houses'])):,.0f} houses"))
    cap = float(m["bank_capital"])
    if seen.get("bank_cap") is not None and seen["bank_cap"] - cap > float(L("year.halt.fail_lakh")):
        out.append(("failure", f"bank capital fell Rs {seen['bank_cap'] - cap:,.0f} lakh in the month (limit Rs {float(L('year.halt.fail_lakh')):,.0f} lakh)"))
    seen["bank_cap"] = cap
    if m.get("halt"):
        out.append(("cover", f"the cover rule's halt: {m['halt']} (cover {m['cover']:.2f} months)"))
    if m.get("licence_squeeze"):                                                   # Milestone 7.5, econ_rs.mode 2
        lic = ", ".join(f"{x:.2f}" for x in m.get("licence", []))
        out.append(("licence", f"import licences squeezed (licences by class {lic}; cover {m['cover']:.2f} months)"))
    out += rust_halts(m)
    house = sim.legislature.leg.house
    gov = tuple(sorted(house.gov))
    if gov != seen["gov"] or house.pm != seen["pm"]:
        out.append(("ministry", f"the ministry changed: {', '.join(seen['gov'])} under {seen['pm']} -> {', '.join(gov)} under {house.pm}"))
        seen["gov"], seen["pm"] = gov, house.pm
    for k, b in sim.legislature.leg.bills.items():
        if b.kind != "constitutional":
            continue
        now, was = (b.stage, b.status), seen["const"].get(k)
        seen["const"][k] = now
        if was is not None and now != was and (b.status in ("act", "defeated") or b.stage in ("third", "passed", "council", "assent")):
            out.append(("constitutional", f"the constitutional bill {b.title} reached a vote: stage {now[0]}, status {now[1]}"))
    for kind, text in m.get("halts", []):
        out.append((kind, text))
    return out


def open_bills(sim: Sim) -> list:
    rows = []
    for k, b in sim.legislature.leg.bills.items():
        if b.status == "open" and b.stage != "agenda" and (b.canon_session or b.kind in ("constitutional", "government")):
            rows.append((k, b.title, b.kind, b.stage, b.canon_session or ""))
    return rows


def halt_card(sim: Sim, rec: dict, halts: list, run: Path) -> Path:
    s, m, L = sim.state, sim.m, sim.L
    fy = s.hist["fy"][-6:]
    house = sim.legislature.leg.house
    ob = open_bills(sim)
    lines = [f"# Halt card {s.label}", "", "## What fired"] + [f"- **{k}**: {t}" for k, t in halts]
    lines += ["", "## The month's figures", f"- GDP Rs {rec['gdp']:,.0f} lakh; CPI {rec['cpi']:.1f}; cover {rec['cover']:.2f} months; reserves Rs {rec['reserves']:,.0f} lakh",
              f"- unemployment {100 * rec['unemployment']:.1f}%; poverty {100 * rec['poverty']:.1f}%; approval {100 * float(rec.get('approval') or 0):.1f}%",
              (f"- ration price Rs {float(m['P_r']):.2f}; rice price index {float(m['p'][0]):.3f}; " if "P_r" in m and "p" in m else "- ration and rice prices: the Rust engine's (not in v3's month); ")      # econ_rs.mode 2 has no v3 price vector
              + f"ration sales Rs {rec['ration_sales']:,.0f} lakh; subsidy Rs {rec['ration_subsidy']:,.0f} lakh",
              f"- government: {', '.join(house.gov)} under {house.pm}; deficit this month Rs {float(m.get('gov_deficit', 0.0)):,.0f} lakh"]
    if any(k in ("session",) for k, _ in halts):
        rs = "year.halt.rs_budget" in sim.levers.t and float(L("year.halt.rs_budget")) > 0.0 and econ_rs_core.mode(sim) == 2     # V3-340 (A9)
        if rs:
            b = budget_rs.preview(sim, 12)
            (run / "halts").mkdir(parents=True, exist_ok=True)
            (run / "halts" / f"{s.label}-budget.json").write_text(json.dumps(b, default=_jsonable, indent=1), encoding="utf-8")
            lines += [""] + budget_rs.card_lines(b)
            lines += [f"- Plan scale {float(L('plan.scale')):.3f}; sales tax rate {float(L('tax.sales.rate')):.3f}"]
        else:
            rev, spd = sum(x[0] for x in fy), sum(x[1] for x in fy)
            lines += ["", "## Budget preview (the last six months, Rs lakh)", f"- revenue {rev:,.0f}; spending {spd:,.0f}; gap {spd - rev:,.0f}",
                      f"- Plan scale {float(L('plan.scale')):.3f}; sales tax rate {float(L('tax.sales.rate')):.3f}; budget.step_max {float(L('budget.step_max')):.3f}; cover {rec['cover']:.2f} months"]
    lines += ["", "## Open bills"] + ([f"- {t} ({kind}, stage {stage}{', canon session ' + cs if cs else ''}) [{k}]" for k, t, kind, stage, cs in ob] or ["- none"])
    lines += ["", "## For Claude's card", "Answers go into the steer file (`sim/steer/YYYY.yaml`: directives, shocks, cabinet, bills); then `python -m kerala_sim.core_v3.year resume <run>`."]
    p = run / "halts" / f"{s.label}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------- the run
# Milestone 9B: the Rust engine's halt flags (econ_rs.mode 2) beyond the cover crisis (m["halt"]) and the licence squeeze above.
RUST_HALTS = {"bank_stress": ("bank", "bank stress in the Rust engine: a bank was recapitalised or merged, or its capital ratio fell below the halt line"),
              "fiscal_monetisation": ("monetisation", "the Treasury's borrowing is being monetised beyond the warning share (Rust engine)"),
              "ext_debt_arrears": ("arrears", "external debt service is in arrears: the reserves could not pay it (Rust engine)"),
              # V3-367 (A19, D-228): the surplus advisory halt (rbk.cover_surplus_halt months, six months running; the lever is 0 = off before 1963-01)
              "cover_surplus": ("surplus", "reserve cover has stood at or above rbk.cover_surplus_halt for six months: choose a tariff cut (import.tariff_default down 5-10 points, or zero on intermediates and machinery), a faster Plan or private capex (plan.target_gdp_share up 1-2 points, credit.dfi.lakh_pa up) or an upper crawl band / revaluation (fx.peg_rate down 5%, fx.crawl_hi_cover); an inflation-against-exporters trade-off (Rust engine)")}


def rust_halts(m: dict) -> list:
    flags = m.get("rs_halt_flags") or {}
    return [(kind, f"{text} (cover {m['cover']:.2f} months)") for k, (kind, text) in RUST_HALTS.items() if flags.get(k)]


def save_snapshot(sim: Sim, run: Path) -> None:
    d = run / "snapshots" / sim.state.label
    d.mkdir(parents=True, exist_ok=True)
    (d / "sim.pkl").write_bytes(pickle.dumps(sim, protocol=4))


def write_run(run: Path, sim: Sim, months: dict, meta: dict) -> None:
    run.mkdir(parents=True, exist_ok=True)
    (run / "months.json").write_text(json.dumps(months, default=_jsonable, indent=1), encoding="utf-8")
    cols: list = []
    for v in months.values():
        for k in v["indicators"]:
            if k not in cols:
                cols.append(k)
    with open(run / "indicators.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for v in months.values():
            w.writerow(v["indicators"])
    (run / "state.json").write_text(json.dumps(meta, default=_jsonable, indent=1), encoding="utf-8")


def advance(run: Path, sim: Sim, months: dict, meta: dict, steer: dict, stop_at: str | None, halts_on: bool = True, snapshots: bool = True) -> dict:
    """Step month by month to `stop_at` (inclusive) or the first halt; writes the run dir and the month's pickle."""
    prime_seen(sim)
    sim.state.hist.setdefault("year_first_month", next_label(sim.state.label))
    year = int(meta["year"])
    last = f"{year}-12"
    stop_at = stop_at or last
    meta["halted"] = None
    while sim.state.label < min(stop_at, last):
        sim.m.pop("halts", None)
        with rs_capture():
            rec = sim.step()
        months[rec["label"]] = month_json(sim, rec)
        meta["last_month"] = rec["label"]
        halts = detect_halts(sim, steer) if halts_on else []
        if snapshots:
            save_snapshot(sim, run)
        if halts:
            card = halt_card(sim, rec, halts, run)
            meta["halted"] = {"label": rec["label"], "halts": halts, "card": str(card)}
            months[rec["label"]]["halts"] = [list(h) for h in halts]
            break
    write_run(run, sim, months, meta)
    write_inputs(run, sim, meta)
    write_summary(run, sim, months, meta)
    return meta


def backfill_months(run: Path) -> dict:
    """V3-341 (A13): the `rs` and `vitals` blocks of a run made before `month_json` carried them (the 1962 run), without writing into the run dir. Each month is
    stepped again from the previous month's snapshot (the start state for the first), with the steer re-applied as `resume` does, so the figures are the run's own
    (a fresh replay of the whole year is not: the halt answers went in at different points). Returns months.json's content with the blocks added; each month's
    GDP is checked against the run's (`backfill_check` holds the largest relative gap)."""
    meta = json.loads((run / "state.json").read_text(encoding="utf-8"))
    months = json.loads((run / "months.json").read_text(encoding="utf-8"))
    year, seed, path = int(meta["year"]), int(meta.get("seed", meta["year"])), meta.get("path", "approved")
    steer = load_steer(year)
    gap = 0.0
    prev = None
    for label in sorted(months):
        if prev is None:
            sim, _ = start_sim(year, seed, False)
        else:
            sim = pickle.loads((run / "snapshots" / prev / "sim.pkl").read_bytes())
            sync_levers(sim)                                                      # V3-412 (A25): a snapshot predates later reporting levers (econ_rs.milling_ratio, A6): month 1 had it, months 2-12 did not
        apply_steer(sim, steer, path, year)
        sim.m.pop("halts", None)
        with rs_capture():
            rec = sim.step()
        new = month_json(sim, rec)
        old_g = months[label]["indicators"].get("econ_m_output_value_lakh")
        if old_g:
            gap = max(gap, abs(new["indicators"]["econ_m_output_value_lakh"] / old_g - 1.0))
        for k in ("rs", "vitals"):
            if k in new:
                months[label][k] = new[k]
        prev = label
    months["_backfill_check"] = {"max_gdp_rel_gap": gap}
    return months


def write_inputs(run: Path, sim: Sim, meta: dict) -> None:
    import yaml
    d = {"run_id": run.name, "engine": "core_v3", "period": f"{meta['year']}-01_{meta['year']}-12", "seed": meta["seed"], "path": meta.get("path"), "date_run": datetime.date.today().isoformat(),
         "start": meta.get("start"), "stop_at": meta.get("stop_at"), "steer_rows": sim.state.hist.get("steer_rows", [])}
    (run / "inputs.yaml").write_text(yaml.safe_dump(json.loads(json.dumps(d, default=_jsonable)), sort_keys=False, allow_unicode=True), encoding="utf-8")


def write_summary(run: Path, sim: Sim, months: dict, meta: dict) -> None:
    first, last = min(months), max(months)
    a, b = months[first]["indicators"], months[last]["indicators"]
    lines = [f"# {run.name}", "", f"Core v3 steering run, {first} to {last}, seed {meta['seed']}, path {meta.get('path')}. Start: {meta.get('start')}.", ""]
    if meta.get("halted"):
        lines += [f"Halted after {meta['halted']['label']}: " + "; ".join(f"{k}" for k, _ in meta["halted"]["halts"]) + f" (card `halts/{meta['halted']['label']}.md`)", ""]
    lines += ["| Figure | first month | last month |", "|---|---|---|"]
    for k in ("econ_m_output_value_lakh", "cpi_1939_100", "rbk_cover_months", "ledger_rbk_reserves_lakh", "labour_unemployment_pct", "hh_poverty_pct", "govt_approval_pct", "ration_price", "rice_price_p0"):
        if k in a:
            lines.append(f"| {k} | {a[k]:,.3f} | {b[k]:,.3f} |")
    rows = sim.state.hist.get("steer_rows", [])
    lines += ["", f"Steer items: {len(rows)}; applied {sum(r['status'] == 'applied' for r in rows)}, mapped {sum(r['status'] == 'mapped' for r in rows)}, dropped {sum(r['status'] == 'dropped' for r in rows)}, not supported {sum(r['status'] == 'not supported' for r in rows)}.",
              "", "World columns with no v3 owner (left out of indicators.csv): acts_on_register, rain_mm, gov_* counters, foreign_rel_mean, w1e_*, pfc_drawn_lakh, nl_* (plantation tonnes), health_malaria_r_mean, plantation_index, disasters_*, cbr, cdr (reports in months.json only).",
              "The December pickle is `snapshots/YYYY-12/sim.pkl`; `approve` copies it to `sim/runs/v3-approved/`."]
    (run / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_run(year: int, stop_at: str | None, seed: int | None, path: str, force: bool, shocks: bool = False, halts_on: bool = True, name: str | None = None) -> Path:
    seed = int(seed if seed is not None else year)
    run = RUNS / (name or run_dir_name(year, seed))
    if run.exists():
        if not force:
            raise SystemExit(f"{run} exists; use resume, or --force to replace it")
        shutil.rmtree(run)
    sim, start = start_sim(year, seed, shocks)
    steer = load_steer(year)
    rows = apply_steer(sim, steer, path, year)
    for w in start:
        if w.startswith("WARNING"):
            print(w)
    meta = {"year": year, "seed": seed, "path": path, "start": start, "stop_at": stop_at, "halted": None}
    months: dict = {}
    advance(run, sim, months, meta, steer, stop_at, halts_on)
    report(run, meta)
    return run


def load_run(run: Path) -> tuple[Sim, dict, dict]:
    meta = json.loads((run / "state.json").read_text(encoding="utf-8"))
    months = json.loads((run / "months.json").read_text(encoding="utf-8"))
    sim = pickle.loads((run / "snapshots" / meta["last_month"] / "sim.pkl").read_bytes())
    return sim, months, meta


def cmd_resume(run: Path, stop_at: str | None) -> Path:
    sim, months, meta = load_run(run)
    steer = load_steer(int(meta["year"]))
    apply_steer(sim, steer, meta.get("path", "approved"), int(meta["year"]))
    meta["stop_at"] = stop_at or meta.get("stop_at")
    advance(run, sim, months, meta, steer, stop_at or meta.get("stop_at"))
    report(run, meta)
    return run


def report(run: Path, meta: dict) -> None:
    h = meta.get("halted")
    print(f"{run.name}: through {meta.get('last_month')}" + (f"; HALT {h['label']}: " + "; ".join(k for k, _ in h["halts"]) + f" -> {h['card']}" if h else ""))


# ---------------------------------------------------------------- check and approve
def cmd_check(run: Path) -> tuple[list, Path]:
    sim, months, meta = load_run(run)
    rows: list = []
    worst = {}
    for lab, v in months.items():
        for k, x in v["checks"].items():
            if k in ("negative",):
                continue
            worst[k] = max(worst.get(k, 0.0), abs(float(x)))
    # Milestone 9B (econ_rs.mode 2): the Rust engine's invariants: its 7x10 ledger rows and HH-3 (absolute, Rs lakh), the HH-3 rounding put
    # back over the run, and the class asset book.
    rs_tol = {"RS-ledger": 1e-9, "RS-HH-3": 1e-9, "RS-rounding": 1e-6, "RS-class": 1e-6}
    for k, x in sorted(worst.items()):
        tol = rs_tol.get(k, 1e-3 if k == "HH-3" else 1e-6)                   # HH-3 is an absolute gap in Rs lakh, the rest are relative
        rows.append(("error" if x > tol else "ok", f"ledger-{k}", "", f"worst absolute value {x:.3g} over the run (tolerance {tol:g})"))
    neg = [lab for lab, v in months.items() if v["checks"].get("negative")]
    rows.append(("error" if neg else "ok", "no-negative-stocks", ",".join(neg[:3]), "a stock went negative" if neg else "no negative stocks"))
    c = sim.state.cells
    bad = [n for n in ("cs",) if float(np.nanmin(getattr(c, n))) < -1e-9 or float(np.nanmax(getattr(c, n))) > 1 + 1e-9]
    rows.append(("error" if bad else "ok", "shares-in-0-1", "", "class shares leave [0, 1]" if bad else "class shares inside [0, 1]"))
    rows.append(("warn", "office-dead", "", "registry has no death dates; rule skipped"))
    for name, (lab, why) in sorted((sim.state.hist.get("econ_rs_unmapped") or {}).items()):
        rows.append(("warn", "econ-lever-unmapped", lab, f"{name}: {why} (econ_rs.mode 2; econ_rs_bridge.LEVER_MAP)"))
    rep = sim.state.hist.get("steer_rows", [])
    for r in rep:
        if r["status"] == "not supported":
            rows.append(("warn", "steer-unapplied", r["id"], r["how"][:160]))
    leg = sim.legislature
    for sp in leg.pending:
        rows.append(("warn", "bill-not-yet-introduced", str(sp.get("id")), f"pending introduction {sp.get('introduce')}"))
    out = run / "check.md"
    out.write_text(f"# Consistency checks: {run.name}\n\n| Severity | Rule ID | Label | Message |\n|---|---|---|---|\n" + "\n".join(f"| {a} | {b} | {c_} | {d} |" for a, b, c_, d in rows) + "\n", encoding="utf-8")
    return rows, out


def cmd_approve(run: Path) -> Path:
    meta = json.loads((run / "state.json").read_text(encoding="utf-8"))
    year = int(meta["year"])
    if meta.get("last_month") != f"{year}-12":
        raise SystemExit(f"{run.name} stops at {meta.get('last_month')}; approve needs the run through {year}-12")
    rows, _ = cmd_check(run)
    if any(r[0] == "error" for r in rows):
        raise SystemExit("check.md has errors; not approved")
    dst = approved_dir(year)
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(run / "snapshots" / f"{year}-12" / "sim.pkl", dst / "sim.pkl")
    months = json.loads((run / "months.json").read_text(encoding="utf-8"))
    ind = cuts.APPROVED / "indicators.csv"
    old = list(csv.DictReader(open(ind, encoding="utf-8"))) if ind.is_file() else []
    old = [r for r in old if not r["period"].startswith(f"{year}-")]
    new = [v["indicators"] for v in months.values()]
    cols = list(dict.fromkeys([k for r in old + new for k in r]))
    with open(ind, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader(); w.writerows(old + new)
    dec = months[f"{year}-12"]["indicators"]
    (dst / "approved.json").write_text(json.dumps({"run": run.name, "year": year, "seed": meta["seed"], "approved": datetime.date.today().isoformat(),
                                                   "december": {k: dec[k] for k in ("econ_m_output_value_lakh", "cpi_1939_100", "rbk_cover_months", "ledger_rbk_reserves_lakh")}}, indent=1), encoding="utf-8")
    print(f"approved {run.name} -> {dst}")
    return dst


# ---------------------------------------------------------------- ensembles
BANDS = ("econ_m_output_value_lakh", "cpi_1939_100", "rbk_cover_months", "ledger_rbk_reserves_lakh", "labour_unemployment_pct", "hh_poverty_pct", "govt_approval_pct")


def ensemble(year: int, n: int, steer: dict | None = None, to: str | None = None) -> dict:
    to = to or f"{year}-12"
    res: dict = {k: [] for k in BANDS}
    gdp_year: list = []
    seats: list = []
    for i in range(n):
        sim, _ = start_sim(year, 7000 + i, True)
        if steer:
            apply_steer(sim, steer, "approved", year)
        g = 0.0
        while sim.state.label < to:
            r = sim.step()
            g += r["gdp"]
        ind = indicators(sim, r)
        for k in BANDS:
            if k in ind:
                res[k].append(ind[k])
        gdp_year.append(g)
        for e in sim.state.hist.get("elections", []):
            if str(e.get("label", e.get("month", "")))[:4] == str(year) or True:
                seats.append(e.get("seats"))
    out = {"year": year, "to": to, "n": n, "bands": {k: {"p10": float(np.percentile(v, 10)), "p50": float(np.percentile(v, 50)), "p90": float(np.percentile(v, 90))} for k, v in res.items() if v},
           "gdp_sum_lakh": {"p10": float(np.percentile(gdp_year, 10)), "p50": float(np.percentile(gdp_year, 50)), "p90": float(np.percentile(gdp_year, 90))}, "seats": seats}
    return out


def cmd_kickoff(year: int, n: int, name: str = "kickoff", steer: dict | None = None, to: str | None = None) -> Path:
    for w in start_sim(year, 7000, True)[1]:
        if w.startswith("WARNING"):
            print(w)
    e = ensemble(year, n, steer, to)
    d = RUNS / f"v3-{name}-{year}-s{year}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "ensemble.json").write_text(json.dumps(e, indent=1, default=_jsonable), encoding="utf-8")
    lines = [f"# v3 {name} {year}: ensemble of {n} seeds (shocks on) to {e['to']}", "", "| Figure | p10 | median | p90 |", "|---|---|---|---|"]
    for k, v in e["bands"].items():
        lines.append(f"| {k} | {v['p10']:,.2f} | {v['p50']:,.2f} | {v['p90']:,.2f} |")
    g = e["gdp_sum_lakh"]
    lines.append(f"| GDP, sum of months to {e['to']} (Rs lakh) | {g['p10']:,.0f} | {g['p50']:,.0f} | {g['p90']:,.0f} |")
    if e["seats"]:
        lines += ["", f"Elections in the window: {len(e['seats'])} draws; first: {e['seats'][0]}"]
    (d / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return d


def cmd_propose(year: int, n: int) -> Path:
    steer = load_steer(year)
    run = cmd_run(year, f"{year}-06", year, "approved", True, name=f"v3-propose-{year}-run", halts_on=False)
    d = cmd_kickoff(year, n, "propose", steer, f"{year}-12")
    shutil.copy2(run / "summary.md", d / "plain_run_summary.md")
    return d


def main(argv: list | None = None) -> None:
    ap = argparse.ArgumentParser(prog="core_v3.year")
    sub = ap.add_subparsers(dest="verb", required=True)
    for v in ("kickoff", "propose"):
        p = sub.add_parser(v); p.add_argument("year", type=int); p.add_argument("--seeds", type=int, default=20)
    p = sub.add_parser("run"); p.add_argument("year", type=int); p.add_argument("--stop-at"); p.add_argument("--seed", type=int); p.add_argument("--path", default="approved"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("resume"); p.add_argument("run"); p.add_argument("--stop-at")
    for v in ("check", "approve"):
        p = sub.add_parser(v); p.add_argument("run")
    p = sub.add_parser("lookahead"); p.add_argument("year", type=int); p.add_argument("--to", required=True); p.add_argument("--seed", type=int)
    a = ap.parse_args(argv)
    runp = lambda s: Path(s) if Path(s).is_dir() else RUNS / s
    if a.verb == "kickoff":
        cmd_kickoff(a.year, a.seeds)
    elif a.verb == "propose":
        cmd_propose(a.year, a.seeds)
    elif a.verb == "run":
        cmd_run(a.year, a.stop_at, a.seed, a.path, a.force)
    elif a.verb == "resume":
        cmd_resume(runp(a.run), a.stop_at)
    elif a.verb == "check":
        rows, out = cmd_check(runp(a.run)); print(f"{out}: {sum(r[0] == 'error' for r in rows)} errors, {sum(r[0] == 'warn' for r in rows)} warnings")
    elif a.verb == "approve":
        cmd_approve(runp(a.run))
    elif a.verb == "lookahead":
        cmd_run(a.year, a.to, a.seed, "approved", True, halts_on=False, name=f"v3-lookahead-{a.year}-to-{a.to[5:]}")


if __name__ == "__main__":
    main()
