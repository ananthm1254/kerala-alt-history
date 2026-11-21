"""B6 (2026-11-21): the look-ahead. A halted steering run carried, in memory, to a later month for the halt card (the July budget on a June
card, the order paper of the next session), with no write into the runs folder.

It loads the halted run's pause (the World before the halted month, as `resume` does), gives it the steering file as edited for the card
(or the halted run's own), runs it **autonomously** (no stop, no floor halt, no draw halt: the engines' own choices) to `to`, and returns,
for each month, the drafts a halt card needs: the government's budget, the Annual Plan and its financing, the recapitalisation, the ration,
the next session's order paper (when the House sits) and the headline indicators. Nothing is archived, written or approved: the pause stays
where it is and a later `world resume` is unaffected. Draws after the halt point follow the run's own streams, so the look-ahead is one
possible future, not the canon one (the user's answers at the halt change it).
"""
from __future__ import annotations

import copy
import json
import pickle
from pathlib import Path

from .. import paths
from . import steer as S
from .contract import labels

CHANNELS = ("government.budget", "government.plan", "government.recap", "agriculture.ration", "agriculture.food", "econ.budget")
GOV_ATTRS = ("financing", "credits", "plan_credit_draw")
INDICATORS = ("cpi_yoy", "approval", "unemployment_rate", "poverty_rate", "rice_stock_months", "reserve_cover_months", "gdp_real_growth")


def _plain(x):
    return json.loads(json.dumps(x, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))


def lookahead(year: int, to: str, steer: dict | None = None, run_dir: Path | None = None) -> dict:
    """{"from", "to", "run", "halt", "months": {label: {channels..., "gov": {...}, "order_paper": [...] | None, "indicators": {...}}}}."""
    base = S.load(year) if steer is None else steer
    st = S.validate(copy.deepcopy(base))
    run_dir = Path(run_dir) if run_dir is not None else paths.RUNS / S.run_id_for(st)
    pause = run_dir / "pause.pkl"
    if not pause.is_file():
        raise S.SteerError(f"lookahead: {run_dir.name} has no pause (it did not halt): nothing to look ahead from")
    with open(pause, "rb") as f:
        saved = pickle.load(f)
    w, label = saved["world"], saved["label"]
    if to < label:
        raise S.SteerError(f"lookahead: {to} is before the halt month {label}")
    halt = json.loads((run_dir / "world" / "world.json").read_text(encoding="utf-8")).get("halt") or {}
    st = copy.deepcopy(st)
    st["autonomy"] = {**(st.get("autonomy") or {}), "autonomous": True}
    st["autonomy"].pop("stop_at", None)
    w.steer = st
    S.apply_pins(w, S.pins_of(st))
    w.halt = None
    w.run_id = "world-lookahead"
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = False
    from .runner import run, CanonSource
    out = {"from": label, "to": to, "run": run_dir.name, "halt": halt, "months": {}}
    for lbl in labels(label, to):
        run(w, lbl, lbl, canon_source=CanonSource())
        rec = {}
        for c in CHANNELS:
            try:
                rec[c] = _plain(w.get(c, "lookahead"))
            except Exception:
                rec[c] = None
        rec["gov"] = {a: _plain(getattr(gov, a, None)) for a in GOV_ATTRS} if gov is not None else {}
        leg = getattr(w.by_key.get("legislature"), "leg", None)
        rec["order_paper"] = None
        if leg is not None:                          # the bills before the House at the month's end (a session may have closed inside it)
            from ..legislature.floor import order_paper
            sid = (getattr(leg, "session", None) or {}).get("id") or "between sessions"
            try:
                rec["order_paper"] = _plain(order_paper(leg, sid))
            except Exception as e:
                rec["order_paper"] = None
                rec["order_paper_error"] = repr(e)
        ind = (w.history.get(lbl) or {}).get("indicators") or {}
        rec["indicators"] = {k: ind.get(k) for k in INDICATORS if k in ind}
        rec["events"] = [e.get("text") for e in ((w.history.get(lbl) or {}).get("events") or []) if e.get("importance") == "high"][:12]
        out["months"][lbl] = rec
        if w.halt:                                   # an engine that halts even in autonomy (a bug or a canon gate): stop and say so
            out["stopped"] = w.halt
            break
    return out


def summary_md(res: dict) -> str:
    """A short text for the halt card: the budget, the Plan and its financing, and the order paper in the last month of the look-ahead."""
    lines = [f"Look-ahead of {res['run']} from the halt month {res['from']} to {res['to']} (autonomous; not canon)."]
    for lbl, r in res["months"].items():
        b = r.get("government.budget") or {}
        if b.get("label") == lbl or (b and lbl.endswith("-07")):
            lines.append(f"- {lbl} budget: revenue {b.get('revenue_lakh')} lakh (measures {b.get('tax_measures_lakh', 0)}), spending "
                         f"{b.get('spending_lakh')}, deficit {b.get('deficit_lakh')}")
        p = r.get("government.plan") or {}
        if p and p.get("label") == lbl:
            lines.append(f"- {lbl} Annual Plan: {json.dumps({k: p[k] for k in list(p)[:8]}, default=str)[:400]}")
        fin = (r.get("gov") or {}).get("financing")
        if fin and lbl == res["to"]:
            lines.append(f"- financing in force: {json.dumps(fin, default=str)[:400]}")
        if r.get("indicators") and lbl == res["to"]:
            lines.append(f"- indicators {lbl}: {r['indicators']}")
    last = res["months"].get(res["to"]) or {}
    if last.get("order_paper"):
        lines.append(f"- order paper ({len(last['order_paper'])} bills): " + "; ".join(
            f"{x['title']} ({x['next']}{', paper' if x.get('paper') else ''})" for x in last["order_paper"][:15]))
    if res.get("stopped"):
        lines.append(f"- STOPPED at {res['stopped'].get('label')}: {res['stopped'].get('reason')}")
    return "\n".join(lines)
