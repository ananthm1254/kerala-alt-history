"""Politics engine CLI. Run from ``sim/``:  ``../.venv/Scripts/python -m kerala_sim.politics <command> ...``

State: ``--state DIR`` (a saved PoliticalWorld); default = the folder named in ``runs/politics_current.txt``, else the
1946 back-fill. Branch work goes to ``runs/scratch/politics/<branch>/`` (git-ignored); ``--canon`` writes a logged run
and uses approved shocks only. Changes the engine proposes (geography edits, politics shocks) are written with
``approved: false``; they enter canon runs only after the user approves them (flip the flag).

  geo show --year Y | geo diff Y1 Y2 | geo validate [--year Y]
  geo add OP --year Y --args '{"taluk_id": ..}' --reason "..."      append an (unapproved) edit to changes.yaml
  geo delimit --year Y [--seats N] [--system fptp|mmp] [--tolerance 0.15]   draft a delimitation (proposal)
  sentiment show [--by community|class|division|language|seat]
  movement show | movement new ISSUE --year Y [--name ..] [--divisions a,b] [--endorse party] [--seed-support 0.03]
  movement endorse|concede|repress|end KEY --year Y [--party P] [--strength S]
  party new|split|merge|reposition|leader ... --year Y --args '{..}'  ;  front form|break ... --year Y --args '{..}'
  step --to Y[-MM] [--monthly] [--inputs file.yaml] [--branch NAME | --canon] [--include-proposed]
  whatif --to Y --options a.yaml b.yaml [--inputs file.yaml]         branches side by side (scratch only)
  forecast --year Y [--system fptp|pr|mmp2013|mmp2020|mmp2023] [--mc 1000]
  election --year Y [--system ...] [--canon | --branch NAME]  ;  byelection --seat NAME --year Y [--branch NAME]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ..paths import RUNS, SHOCKS
from .. import shocks as shk
from . import geography, report
from .params import DIVS, ISSUES
from .world import PoliticalWorld

CURRENT = RUNS / "politics_current.txt"
SCRATCH = RUNS / "scratch" / "politics"
PROPOSED = SHOCKS / "politics_proposed.yaml"
SYSTEMS = {"fptp": ("fptp", None), "pr": ("pr", None), "mmp2013": ("mmp", "germany_2013"),
           "mmp2020": ("mmp", "germany_2020"), "mmp2023": ("mmp", "germany_2023"), "mmp": ("mmp", "germany_2023")}


# ------------------------------------------------------------------------------------------------ helpers
def state_dir(arg: str | None) -> Path:
    if arg:
        return Path(arg)
    if CURRENT.exists():
        return RUNS / CURRENT.read_text(encoding="utf-8").strip()
    from .backfill import STATE_DIR
    return STATE_DIR


def politics_shocks(include_proposed: bool) -> list:
    out = [s for s in shk.load() if s.get("engine") == "politics"]
    if include_proposed:
        for s in out:
            s["approved"] = True
    return out


def write_shock(rec: dict) -> dict:
    """Append a politics shock to shocks/politics_proposed.yaml (approved: false)."""
    rec = {"engine": "politics", "kind": rec.pop("kind", "alternate"), "approved": False, **rec}
    have = yaml.safe_load(PROPOSED.read_text(encoding="utf-8")) if PROPOSED.exists() else []
    have = have or []
    ids = {s["id"] for s in shk.load()}
    base, n = rec["id"], 1
    while rec["id"] in ids:
        n += 1
        rec["id"] = f"{base}-{n}"
    have.append(rec)
    PROPOSED.write_text("# Politics shocks proposed by the engine or a session. Flip approved: true only after the "
                        "user approves.\n" + yaml.safe_dump(have, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(yaml.safe_dump([rec], sort_keys=False, allow_unicode=True))
    print(f"-> appended to {PROPOSED.relative_to(RUNS.parent)} (approved: false)")
    return rec


def load_inputs(path: str | None) -> dict:
    if not path:
        return {}
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def inputs_for(inp: dict, year: int) -> dict:
    d = dict(inp.get("default", {}))
    d.update(inp.get(year, inp.get(str(year), {})))
    return d


def parse_to(s: str) -> tuple[int, int]:
    if "-" in s:
        y, m = s.split("-")
        return int(y), int(m)
    return int(s), 12


def out_dir(args, pw_year) -> Path:
    name = getattr(args, "branch", None) or f"branch-{int(pw_year)}"
    return SCRATCH / name


def json_args(s: str | None) -> dict:
    return json.loads(s) if s else {}


# ------------------------------------------------------------------------------------------------ geo
def cmd_geo(a):
    if a.action == "show":
        m = geography.at(a.year, approved_only=not a.include_proposed)
        print(f"Map {a.year}: {len(m.taluks)} taluks, house {m.seats_total} (SC {m.reserved_sc}, ST {m.reserved_st}); "
              f"edits applied: {m.applied}")
        print(m.taluks.groupby("division").agg(taluks=("taluk", "count"), weight=("weight", "sum")).to_string())
        if a.verbose:
            print(m.taluks[["taluk_id", "taluk", "division", "district_2011", "weight"]].to_string())
    elif a.action == "diff":
        y1, y2 = a.years
        m1, m2 = geography.at(y1), geography.at(y2)
        t1, t2 = set(m1.taluks.taluk_id.astype(str)), set(m2.taluks.taluk_id.astype(str))
        print(f"taluks added: {sorted(t2 - t1)}; removed: {sorted(t1 - t2)}; house {m1.seats_total} -> {m2.seats_total}; "
              f"edits between: {[x for x in m2.applied if x not in m1.applied]}")
    elif a.action == "validate":
        m = geography.at(a.year or 2100, approved_only=not a.include_proposed)
        pw = PoliticalWorld.load(state_dir(a.state))
        probs = geography.validate(m, pw.E.seats if a.year is None else None)
        print("\n".join(probs) if probs else "valid")
    elif a.action == "add":
        ch = {"id": a.id or f"geo-{a.op}-{a.year}", "year": a.year, "op": a.op, **json_args(a.args),
              "kind": a.kind, "reason": a.reason or "", "approved": False}
        changes = geography.load_changes()
        changes.append(ch)
        trial = geography.at(a.year, approved_only=False, changes=changes)
        probs = geography.validate(trial)
        if probs:
            print("edit rejected:", probs)
            return
        geography.save_changes(changes)
        print(f"appended {ch['id']} (approved: false). Map {a.year} with it: {len(trial.taluks)} taluks.")
    elif a.action == "delimit":
        pw = PoliticalWorld.load(state_dir(a.state))
        m = geography.at(a.year, approved_only=not a.include_proposed)
        div_pop = json_args(a.pop) or pw.E.seats.groupby("division").population.sum().to_dict()
        share = 0.5 if a.system == "mmp" else 1.0
        from .params import interp
        seats = geography.delimit(m, div_pop, a.seats, seed=a.year, prev=pw.E.seats, constituency_share=share,
                                  urban_factor=interp(pw.P["urban_2011_to_year"], a.year))
        probs = geography.validate(m, seats, div_pop, a.tolerance)
        q = seats.population.mean()
        old = set(pw.E.seats.name)
        d = SCRATCH / "delimitations"
        d.mkdir(parents=True, exist_ok=True)
        f = d / f"seats_{a.year}_{len(seats)}_{a.system}.csv"
        seats.to_csv(f, index=False)
        print(f"{len(seats)} seats {seats.groupby('division').size().to_dict()}; quota deviation SD "
              f"{(seats.population / q - 1).std():.1%}, max {(seats.population / q - 1).abs().max():.1%}; names kept "
              f"{len(old & set(seats.name))}, new {sorted(set(seats.name) - old)[:12]}, gone {sorted(old - set(seats.name))[:12]}")
        print("problems:", probs or "none")
        print(f"seat table -> {f}")
        print("To propose it: geo add delimitation --year", a.year, f"--args '{{\"rules\": {{\"seats\": {len(seats)}}}}}'")


# ------------------------------------------------------------------------------------------------ sentiment
def cmd_sentiment(a):
    pw = PoliticalWorld.load(state_dir(a.state))
    print(f"State {int(pw.year)}; approval {pw.approval():.0%}; legitimacy {pw.legitimacy():.2f}; unrest {pw.unrest():.3f}")
    print(report.sentiment(pw, a.by))
    print("\nIntention:", {k: f"{v:.1%}" for k, v in pw.intention().items()})
    print("\n" + report.movements(pw))


# ------------------------------------------------------------------------------------------------ movements, parties
def cmd_movement(a):
    if a.action == "show":
        pw = PoliticalWorld.load(state_dir(a.state))
        print(report.movements(pw))
        return
    rec = {"id": f"pol-movement-{a.action}-{a.key}-{a.year}", "years": [a.year], "reason": a.reason or "",
           "kind": a.kind}
    if a.action == "new":
        if a.key not in ISSUES:
            sys.exit(f"issue must be one of {ISSUES}")
        rec.update({"type": "movement_spawn", "issue": a.key, "key": a.mkey or f"{a.key}-{a.year}",
                    "seed_support": a.seed_support})
        if a.name:
            rec["name"] = a.name
        if a.divisions:
            rec["divisions"] = a.divisions.split(",")
        if a.party:
            rec["endorse"] = {a.party: a.strength}
    elif a.action == "endorse":
        rec.update({"type": "movement_endorse", "movement": a.key, "party": a.party, "strength": a.strength})
    elif a.action == "concede":
        rec.update({"type": "concede", "movement": a.key, "relief": a.strength})
    elif a.action == "repress":
        rec.update({"type": "repress", "movement": a.key, "strength": a.strength})
    elif a.action == "end":
        rec.update({"type": "movement_end", "movement": a.key})
    rec.update(json_args(a.args))
    write_shock(rec)


def cmd_party(a, group: str):
    t = {"party": {"new": "party_found", "split": "party_split", "merge": "party_merge", "reposition": "reposition",
                   "leader": "leader_change", "dissolve": "party_dissolve"},
         "front": {"form": "front_form", "break": "front_break"}}[group][a.action]
    rec = {"id": f"pol-{t}-{a.year}", "years": [a.year], "type": t, "kind": a.kind, "reason": a.reason or "",
           **json_args(a.args)}
    write_shock(rec)


# ------------------------------------------------------------------------------------------------ step / whatif
def run_steps(pw, to_year: int, to_month: int, monthly: bool, inp: dict, sh: list, rng, elections: bool = False):
    sigs = []
    y = int(pw.year) + 1 if pw.year == int(pw.year) and pw.last_election == int(pw.year) else int(np.ceil(pw.year))
    while y <= to_year:
        months = (to_month if y == to_year else 12) if monthly else 1
        if monthly and months < 12:
            # partial final year: month by month (hazards scale with the step)
            for i in range(months):
                pw.step(1 / 12, {**inputs_for(inp, y), "events": [], "policy_effects": list(pw.policies_in_force)},
                        rng, auto=True)
            pw.year = y + months / 12
            sigs.append(pw.signals(y))
        else:
            sigs.append(pw.step_year(y, inputs_for(inp, y), rng, sh, months=12 if monthly else 1))
        if elections and (pw.due(y) or pw.early_due):
            pw.run_election(y, rng, mc=200)
        y += 1
    return sigs


def cmd_step(a):
    pw = PoliticalWorld.load(state_dir(a.state))
    ty, tm = parse_to(a.to)
    sh = politics_shocks(a.include_proposed and not a.canon)
    rng = np.random.default_rng(a.seed or ty)
    start = pw.year
    sigs = run_steps(pw, ty, tm, a.monthly, load_inputs(a.inputs), sh, rng, a.elections)
    rows = [{"year": s["year"], "approval": s["approval"], "legitimacy": s["legitimacy"], "unrest": s["unrest"],
             "agenda": ",".join(s["agenda"]), **{f"int_{k[:8]}": v for k, v in s["intention"].items()}} for s in sigs]
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    new_props = [p for p in pw.proposals if p["year"] > int(start)]
    if new_props:
        print("\nProposals (not applied; approve to make canon):")
        for p in new_props:
            print(f"  [{p['year']}] p={p['p']:.2f} {p['kind']}: {p['text']}")
    if a.canon:
        from ..runlog import Run
        with Run(engine="pol", period=f"{int(start)}-{ty}", seed=a.seed or ty,
                 inputs={"from": str(state_dir(a.state)), "inputs": a.inputs}, shocks=[s["id"] for s in sh]) as run:
            pw.save(run.dir)
            run.save_json("signals", sigs)
            run.summary = f"Politics step {int(start)} -> {a.to}. Approval {pw.approval():.0%}."
        CURRENT.write_text(run.run_id, encoding="utf-8")
        print(f"saved canon state -> {run.dir}")
    else:
        d = out_dir(a, ty)
        pw.save(d)
        (d / "signals.json").write_text(json.dumps(sigs, indent=1, default=float), encoding="utf-8")
        print(f"branch state -> {d}")


def cmd_whatif(a):
    base = PoliticalWorld.load(state_dir(a.state))
    ty, tm = parse_to(a.to)
    inp = load_inputs(a.inputs)
    sh0 = politics_shocks(False)
    rows = []
    for opt in [None] + list(a.options):
        pw = base.copy()
        extra = []
        if opt:
            extra = yaml.safe_load(Path(opt).read_text(encoding="utf-8")) or []
            for s in extra:
                s.setdefault("engine", "politics")
                s["approved"] = True
        rng = np.random.default_rng(a.seed or ty)
        run_steps(pw, ty, tm, a.monthly, inp, sh0 + extra, rng)
        fc = pw.run_election(ty, np.random.default_rng(1), mc=a.mc, apply=False)
        r = {"branch": Path(opt).stem if opt else "baseline", "approval": pw.approval(), "unrest": pw.unrest(),
             "legitimacy": pw.legitimacy()}
        for m in pw.movements:
            r[f"{m.key} sup/rad"] = f"{m.national(pw.E.W):.1%}/{m.radicalism:.2f}"
        for k, v in fc["parties"].items():
            r[f"{pw.party(k).short} seats"] = f"{v['seats_mc']['mean']:.0f} ({v['seats_mc']['p05']}-{v['seats_mc']['p95']})"
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))


# ------------------------------------------------------------------------------------------------ elections
def cmd_election(a, forecast: bool = False):
    pw = PoliticalWorld.load(state_dir(a.state))
    system, rule = SYSTEMS[a.system]
    rng = np.random.default_rng(a.seed or a.year)
    res = pw.run_election(a.year, rng, system=system, rule=rule, mc=a.mc, apply=not forecast)
    print(report.results(res))
    print("\n" + report.by_division(res))
    print("\n" + report.by_community(res, pw))
    if forecast:
        return
    if getattr(a, "canon", False):
        from ..runlog import Run
        with Run(engine="elec", period=str(a.year), seed=a.seed or a.year, inputs={"from": str(state_dir(a.state)),
                 "system": a.system}) as run:
            run.save_table("seats", res["seats_table"])
            run.save_json("result", {k: v for k, v in res.items() if not k.startswith("_") and k != "seats_table"})
            pw.save(run.dir)
            run.summary = report.results(res)
        print(f"saved -> {run.dir}")
    else:
        d = out_dir(a, a.year)
        pw.save(d)
        res["seats_table"].to_csv(d / f"seats_{a.year}.csv", index=False)
        print(f"branch -> {d}")
    if pw.proposals and pw.proposals[-1]["year"] == a.year:
        print("Proposal:", pw.proposals[-1]["text"])


def cmd_byelection(a):
    pw = PoliticalWorld.load(state_dir(a.state))
    out = pw.byelection(a.seat, a.year, np.random.default_rng(a.seed or a.year))
    print(out)
    d = out_dir(a, a.year)
    pw.save(d)
    print(f"branch -> {d}")


# ------------------------------------------------------------------------------------------------ main
def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="python -m kerala_sim.politics", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--state")
    p.add_argument("--seed", type=int)
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("geo")
    g.add_argument("action", choices=["show", "diff", "validate", "add", "delimit"])
    g.add_argument("op", nargs="?")
    g.add_argument("--year", type=int)
    g.add_argument("--years", type=int, nargs=2)
    g.add_argument("--args")
    g.add_argument("--id")
    g.add_argument("--kind", default="alternate")
    g.add_argument("--reason")
    g.add_argument("--seats", type=int)
    g.add_argument("--system", default="fptp", choices=["fptp", "mmp"])
    g.add_argument("--tolerance", type=float, default=0.15)
    g.add_argument("--pop")
    g.add_argument("--include-proposed", action="store_true")
    g.add_argument("--verbose", action="store_true")

    s = sub.add_parser("sentiment")
    s.add_argument("action", choices=["show"])
    s.add_argument("--by", default="community", choices=["community", "class", "division", "language", "seat"])

    m = sub.add_parser("movement")
    m.add_argument("action", choices=["show", "new", "endorse", "concede", "repress", "end"])
    m.add_argument("key", nargs="?")
    m.add_argument("--year", type=int)
    m.add_argument("--name")
    m.add_argument("--mkey")
    m.add_argument("--divisions")
    m.add_argument("--party")
    m.add_argument("--strength", type=float, default=0.6)
    m.add_argument("--seed-support", type=float, default=0.03)
    m.add_argument("--args")
    m.add_argument("--kind", default="alternate")
    m.add_argument("--reason")

    for grp, acts in (("party", ["new", "split", "merge", "reposition", "leader", "dissolve"]), ("front", ["form", "break"])):
        q = sub.add_parser(grp)
        q.add_argument("action", choices=acts)
        q.add_argument("--year", type=int, required=True)
        q.add_argument("--args", required=True)
        q.add_argument("--kind", default="alternate")
        q.add_argument("--reason")

    st = sub.add_parser("step")
    st.add_argument("--to", required=True)
    st.add_argument("--monthly", action="store_true")
    st.add_argument("--inputs")
    st.add_argument("--branch")
    st.add_argument("--canon", action="store_true")
    st.add_argument("--include-proposed", action="store_true")
    st.add_argument("--elections", action="store_true")

    w = sub.add_parser("whatif")
    w.add_argument("--to", required=True)
    w.add_argument("--options", nargs="+", required=True)
    w.add_argument("--inputs")
    w.add_argument("--monthly", action="store_true")
    w.add_argument("--mc", type=int, default=300)

    for name in ("forecast", "election"):
        e = sub.add_parser(name)
        e.add_argument("--year", type=int, required=True)
        e.add_argument("--system", default="fptp", choices=list(SYSTEMS))
        e.add_argument("--mc", type=int, default=1000 if name == "forecast" else 500)
        e.add_argument("--branch")
        if name == "election":
            e.add_argument("--canon", action="store_true")

    b = sub.add_parser("byelection")
    b.add_argument("--seat", required=True)
    b.add_argument("--year", type=int, required=True)
    b.add_argument("--branch")

    a = p.parse_args(argv)
    for k in ("state", "seed"):
        if not hasattr(a, k):
            setattr(a, k, None)
    if a.cmd == "geo":
        cmd_geo(a)
    elif a.cmd == "sentiment":
        cmd_sentiment(a)
    elif a.cmd == "movement":
        cmd_movement(a)
    elif a.cmd in ("party", "front"):
        cmd_party(a, a.cmd)
    elif a.cmd == "step":
        cmd_step(a)
    elif a.cmd == "whatif":
        cmd_whatif(a)
    elif a.cmd == "forecast":
        cmd_election(a, forecast=True)
    elif a.cmd == "election":
        cmd_election(a)
    elif a.cmd == "byelection":
        cmd_byelection(a)


if __name__ == "__main__":
    main()
