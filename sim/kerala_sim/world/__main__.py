from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .. import paths
from .canon import CanonSource
from .check import check, coupling_report, coupling_report_md, load_rules, report_md as check_report_md
from .contract import labels, parse_label
from .diff import diff, report_md as diff_report_md
from .modes import Modes
from .registry import load_engines
from .runner import make_world, reference_dir, rollback, run, run_reference, run_steer, write_run
from .state import World
from . import order
from . import steer as steer_mod


def parse_span(s: str) -> tuple[str, str]:
    s = s.strip()
    if ".." in s:
        start, end = s.split("..", 1)
        start, end = start.strip(), end.strip()
        if len(start) == 4 and start.isdigit():
            start = f"{start}-01"
        if len(end) == 4 and end.isdigit():
            end = f"{end}-12"
    elif len(s) == 4 and s.isdigit():
        start = f"{s}-01"
        end = f"{s}-12"
    else:
        start = s
        end = s

    if start < "1947-08":
        start = "1947-08"
    return start, end


def cmd_list(args):
    engines_yaml = paths.SIM / "params" / "engines.yaml"
    engines = load_engines(engines_yaml, include_disabled=False)
    if not engines:
        print("no enabled engines")
        sys.exit(0)
    for e in engines:
        cad = sorted(e.cadence)
        print(f"{e.key}: cadence={cad}, answers={e.answers()}, writes={e.writes}")
    sorted_eng = order.sort(engines)
    print("Run order: " + ", ".join(e.key for e in sorted_eng))


def cmd_run(args):
    if args.end is None:
        # run <YYYY>: the steering run of that year (seed = steer seeds.canon)
        if not (len(args.start) == 4 and args.start.isdigit()):
            raise SystemExit("run: give an end month (run START END --seed N), or a year for the steering run (run YYYY)")
        if args.seed is not None or args.from_run or args.engines or args.tag:
            raise SystemExit("run YYYY takes no --seed, --from, --engines or --tag: the steering file sets them")
        steer = steer_mod.load(int(args.start))
        world, out_dir = run_steer(steer, snapshots=not args.no_snapshots, log=not args.no_log)
        if world.halt:
            print(f"HALT at {world.halt['label']} ({world.halt['engine']}): {world.halt['reason']}")
        print(f"Run completed: {out_dir}")
        return
    if args.seed is None:
        raise SystemExit("run START END needs --seed")
    only = [k.strip() for k in args.engines.split(",") if k.strip()] if args.engines else None
    if getattr(args, "from_run", None):
        world_dir = paths.RUNS / args.from_run / "world"
        engines = load_engines(paths.SIM / "params" / "engines.yaml", only=only)
        modes = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
        world = World.load(world_dir, engines=engines, modes=modes)
    else:
        world = make_world(seed=args.seed, only=only)

    y1, _ = parse_label(args.start)
    y2, _ = parse_label(args.end)
    needs_import = any(
        world.mode_of(e.key, y) == "import"
        for y in range(y1, y2 + 1)
        for e in world.engines
    )
    canon = CanonSource() if needs_import else None
    run(world, args.start, args.end, canon_source=canon)
    out_dir = write_run(
        world,
        period=f"{args.start}_{args.end}",
        tag=args.tag or "",
        log=not args.no_log,
    )
    if world.halt:
        print(f"HALT at {world.halt['label']} ({world.halt['engine']}): {world.halt['reason']}")
    print(f"Run completed: {out_dir}")


def cmd_rerun(args):
    start, end = parse_span(args.span)
    first_year, _ = parse_label(start)
    last_year, _ = parse_label(end)
    shadow_keys = [k.strip() for k in args.shadow.split(",") if k.strip()] if args.shadow else []
    modes_yaml = paths.SIM / "params" / "world_modes.yaml"
    modes = Modes.from_yaml(modes_yaml)
    if shadow_keys:
        override_years = f"{first_year}-{last_year}"
        modes = modes.with_override(shadow_keys, override_years, "shadow")
    seed = args.seed if args.seed is not None else last_year
    world = make_world(seed=seed, modes=modes)

    tag = "rerun"
    if shadow_keys:
        tag += "-shadow"
    if args.tag:
        tag += f"-{args.tag}"

    canon = CanonSource()
    run(world, start, end, canon_source=canon)
    out_dir = write_run(world, period=f"{start}_{end}", tag=tag, log=not args.no_log)
    if world.halt:
        print(f"HALT at {world.halt['label']} ({world.halt['engine']}): {world.halt['reason']}")
    print(f"Rerun completed: {out_dir}")


CANON_PREFIXES = ("month-", "leg-", "kickoff-", "pol-")


def safe_out(folder: Path, name: str) -> Path:
    """Where a report about ``folder`` goes: never inside an approved canon run (read-only); those reports go to
    sim/runs/scratch/ (git-ignored) instead."""
    if folder.name.startswith(CANON_PREFIXES):
        scratch = paths.RUNS / "scratch"
        scratch.mkdir(parents=True, exist_ok=True)
        return scratch / f"{folder.name}_{name}"
    return folder / name


def cmd_diff(args):
    if args.ref is not None:
        # `diff --ref YEAR <run>`: the run against the reference of YEAR (T-0050 item 6)
        target = args.b if args.b is not None else args.a
        if target is None or (args.b is not None and args.a is not None):
            raise SystemExit("diff --ref YEAR takes one run")
        folder_a = reference_dir(args.ref)
        if not folder_a.exists():
            raise SystemExit(f"no reference run {folder_a}; make it with: python -m kerala_sim.world ref {args.ref}")
        args.a, args.b = str(folder_a), target
    if args.a is None or args.b is None:
        raise SystemExit("diff needs two runs (or --ref YEAR and one run)")
    folder_a = Path(args.a)
    if not folder_a.exists():
        folder_a = paths.RUNS / args.a
    folder_b = Path(args.b)
    if not folder_b.exists():
        folder_b = paths.RUNS / args.b

    a_name = folder_a.name
    b_name = folder_b.name
    d = diff(folder_a, folder_b, tol=args.tol, shadow=args.shadow)
    md = diff_report_md(d, a_name, b_name)

    if args.out:
        out_file = Path(args.out)
    elif args.shadow:
        out_file = safe_out(folder_b, f"diff_{a_name}_shadow_{args.shadow}.md")
    else:
        out_file = safe_out(folder_b, f"diff_{a_name}.md")

    out_file.write_text(md, encoding="utf-8")
    print(
        f"diff {a_name} -> {b_name}: {len(d['only_a'])} only-a, {len(d['only_b'])} only-b, "
        f"{len(d['indicators'])} indicators, {len(d['events_added'])} events added, "
        f"{len(d['events_removed'])} removed, {len(d['draws_changed'])} draws"
    )


def cmd_impact(args):
    from . import impact as I
    first, last = args.months
    override = [I.parse_override(o) for o in args.override] if args.override else None
    if args.ref:
        raise SystemExit("impact --ref is not built; use --override")
    res = I.impact(Path(args.from_world), first, last, args.seeds, Path(args.steer), override=override, procs=args.procs)
    txt = I.report(res, title="; ".join(args.override) if args.override else "no change")
    print(txt)
    if args.out:
        Path(args.out).write_text(txt, encoding="utf-8")


def cmd_coupling(args, folder: Path):
    """check --coupling: the interaction matrix against the engines of a saved World (a folder holding world.json, or
    a run folder with world_approved / world inside)."""
    world_dir = next((d for d in (folder, folder / "world_approved", folder / "world") if (d / "world.json").is_file()), None)
    if world_dir is None:
        raise SystemExit(f"no saved World (world.json) in {folder}")
    w0 = make_world(seed=0)
    world = World.load(world_dir, w0.engines, w0.modes)
    rep = coupling_report(world)
    run_dir = world_dir.parent if world_dir.name in ("world", "world_approved") else world_dir
    md = coupling_report_md(rep, run_dir.name)
    out_file = Path(args.out) if args.out else safe_out(run_dir, "coupling.md")
    out_file.write_text(md, encoding="utf-8")
    print(
        f"coupling {run_dir.name}: {len(rep['no_reader'])} channels without a reader, "
        f"{len(rep['reads_without_row'])} reads without a row, {len(rep['rows_without_test'])} exists rows without a test, "
        f"{rep['counts']['untestable']} untestable -> {out_file}"
    )


def cmd_ref(args):
    if args.year != 1952:
        raise SystemExit("ref: only 1952 has a phase B reference (it starts from the approved end-1951 World)")
    out_dir = run_reference(args.year, end=args.through, out=Path(args.out) if args.out else None, log=not args.no_log)
    print(f"Reference run completed: {out_dir}")


def cmd_check(args):
    folder = Path(args.run)
    if not folder.exists():
        folder = paths.RUNS / args.run
    if args.coupling:
        return cmd_coupling(args, folder)

    rules = load_rules(Path(args.rules)) if args.rules else None
    findings = check(folder, rules=rules)
    for sub in (folder, folder / "world_approved", folder / "world"):        # the entity registry rules (T-0106), if the run has one
        if (sub / "entities").is_dir():
            from .entities import Registry, check_registry
            findings += check_registry(Registry.load(sub))
            break
    md = check_report_md(findings, folder.name)

    if args.out:
        out_file = Path(args.out)
    else:
        out_file = safe_out(folder, "check.md")

    out_file.write_text(md, encoding="utf-8")
    if (folder / "months.json").is_file():                 # the mechanical run review (T-0107): review.md beside check.md
        from .review import review as run_review
        rmd, rc = run_review(folder, rules=rules)
        review_file = out_file.with_name(out_file.name.replace("check.md", "review.md") if out_file.name.endswith("check.md") else "review.md")
        review_file.write_text(rmd, encoding="utf-8")
        print("review: " + ", ".join(f"{k} {v}" for k, v in rc.items()))

    n_errors = sum(1 for f in findings if f.get("severity") == "error")
    n_warnings = sum(1 for f in findings if f.get("severity") == "warn")
    print(f"check {folder.name}: {n_errors} errors, {n_warnings} warnings")
    if n_errors > 0:
        sys.exit(1)


def cmd_targets(args):
    from . import targets as targets_mod
    folder = Path(args.run)
    if not folder.exists():
        folder = paths.RUNS / args.run
    state, months, year = targets_mod.load_run(folder)
    print(targets_mod.table(targets_mod.measures(state, months), year))


def cmd_approve(args):
    steer = steer_mod.load(args.year)
    dst = steer_mod.approve(steer, run_id=args.run, write=args.write)
    print(f"approved: {dst}")


def cmd_kickoff(args):
    from .ensemble import kickoff
    kickoff(args.year, mc=args.mc, end=args.end, procs=args.procs, log=not args.no_log)


def cmd_propose(args):
    from .propose import propose
    text = propose(args.year, write=args.write)
    if not args.write:
        print(text)


def cmd_rollback(args):
    steer = steer_mod.load(int(args.label[:4]))
    world, out_dir = rollback(steer, args.label, args.run, args.with_directive,
                              snapshots=not args.no_snapshots, log=not args.no_log)
    if world.halt:
        print(f"HALT at {world.halt['label']} ({world.halt['engine']}): {world.halt['reason']}")
    print(f"Rollback completed: {out_dir}")


def cmd_resume(args):
    from .runner import resume_steer
    steer = steer_mod.load(int(args.year))
    world, out_dir, src = resume_steer(steer, run_dir=(paths.RUNS / args.run) if args.run else None,
                                       snapshots=not args.no_snapshots, log=not args.no_log)
    print(f"Resumed from the halt (halted run archived as {src.name})")
    if world.halt:
        print(f"HALT at {world.halt['label']} ({world.halt['engine']}): {world.halt['reason']}")
    print(f"Run completed: {out_dir}")


def cmd_lookahead(args):
    """B6: carry a halted steering run, in memory and autonomously, to a later month; print the card's summary, write the JSON to --out."""
    from .lookahead import lookahead, summary_md
    res = lookahead(int(args.year), args.to, run_dir=(paths.RUNS / args.run) if args.run else None)
    if args.out:
        Path(args.out).write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(summary_md(res))


def cmd_catalogue(args):
    from .catalogue import Catalogue
    cat = Catalogue.load()
    if args.action == "check":
        errs = cat.validate()
        for e in errs:
            print(e)
        sys.exit(1 if errs else 0)
    label = args.at
    inf = cat.in_force(label)
    avail = set(cat.available(label, inf))
    for e in cat.entries:
        i = e["id"]
        status = "in_force" if i in inf else ("available" if i in avail else "-")
        if args.available and status != "available":
            continue
        print(f"{i}	{e.get('kind')}	{e.get('origin')}	{status}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m kerala_sim.world", description="World runner CLI")
    sub = parser.add_subparsers(dest="subcommand", required=True)

    # list
    sub.add_parser("list", help="Print engines and run order")

    p_cat = sub.add_parser("catalogue", help="The policy catalogue: check, or list --at YYYY-MM [--available]")
    p_cat.add_argument("action", choices=["check", "list"])
    p_cat.add_argument("--at", default="1952-01")
    p_cat.add_argument("--available", action="store_true")

    # run
    p_run = sub.add_parser("run", help="Run a month range (run START END --seed N), or a year's steering run (run YYYY)")
    p_run.add_argument("start", help="Start month (YYYY-MM), or a year for the steering run")
    p_run.add_argument("end", nargs="?", default=None, help="End month (YYYY-MM); omitted for the steering run")
    p_run.add_argument("--seed", type=int, default=None, help="Random seed (month range runs only)")
    p_run.add_argument("--no-snapshots", action="store_true", help="Steering run: no monthly snapshots")
    p_run.add_argument("--tag", type=str, default="", help="Run tag")
    p_run.add_argument("--engines", type=str, default=None, help="Comma-separated engine keys")
    p_run.add_argument("--from", dest="from_run", type=str, default=None, help="Resume from run id")
    p_run.add_argument("--no-log", action="store_true", help="Do not write to LOG.md")

    # rerun
    p_rerun = sub.add_parser("rerun", help="Rerun a span with optional shadow engines")
    p_rerun.add_argument("span", type=str, help="Span to rerun (e.g. 1949 or 1947-08..1948-12)")
    p_rerun.add_argument("--shadow", type=str, default="", help="Comma-separated shadow engine keys")
    p_rerun.add_argument("--seed", type=int, default=None, help="Random seed (default: last year of span)")
    p_rerun.add_argument("--tag", type=str, default="", help="Run tag")
    p_rerun.add_argument("--no-log", action="store_true", help="Do not write to LOG.md")

    # diff
    p_imp = sub.add_parser("impact", help="What a params override does to the headline indicators: N seeds from a saved World, baseline against changed")
    p_imp.add_argument("--from", dest="from_world", required=True, help="Saved World folder to start from")
    p_imp.add_argument("--months", nargs=2, required=True, metavar=("FIRST", "LAST"))
    p_imp.add_argument("--seeds", type=int, default=5)
    p_imp.add_argument("--steer", required=True, help="Steering file (a scratch one for years without a canon file)")
    p_imp.add_argument("--override", action="append", default=None, help="<params file>=<yaml snippet or file>, repeatable; omitted: no change")
    p_imp.add_argument("--ref", default=None, help="not built")
    p_imp.add_argument("--procs", type=int, default=None)
    p_imp.add_argument("--out", default=None)

    p_diff = sub.add_parser("diff", help="Diff two runs, or a run against a reference (--ref YEAR)")
    p_diff.add_argument("a", nargs="?", help="Run A id or path (with --ref: the run)")
    p_diff.add_argument("b", nargs="?", help="Run B id or path")
    p_diff.add_argument("--ref", type=int, default=None, help="Reference year: diff the run against sim/runs/_ref/phaseB-YEAR")
    p_diff.add_argument("--tol", type=float, default=1e-9, help="Indicator tolerance")
    p_diff.add_argument("--shadow", type=str, default=None, help="Shadow engine key")
    p_diff.add_argument("--out", type=str, default=None, help="Output path for the diff report")

    # ref
    p_ref = sub.add_parser("ref", help="Phase B reference run of a year (native, status quo): sim/runs/_ref/phaseB-YEAR")
    p_ref.add_argument("year", type=int, help="Year (1952)")
    p_ref.add_argument("--through", type=str, default=None, help="Last month (YYYY-MM; default: December)")
    p_ref.add_argument("--out", type=str, default=None, help="Output folder (default: sim/runs/_ref/phaseB-YEAR)")
    p_ref.add_argument("--no-log", action="store_true", help="Do not write to LOG.md")

    # rollback
    p_roll = sub.add_parser("rollback", help="Re-run a steering run from the month before a directive's month")
    p_roll.add_argument("label", type=str, help="Month to roll back to (YYYY-MM); the snapshot of the month before")
    p_roll.add_argument("--run", type=str, required=True, help="The steering run to roll back (run id)")
    p_roll.add_argument("--with", dest="with_directive", type=str, required=True,
                        help="Directive id in the year's steering file")
    p_roll.add_argument("--no-snapshots", action="store_true", help="Rollback run: no monthly snapshots")
    p_roll.add_argument("--no-log", action="store_true", help="Do not write to LOG.md")

    p_res = sub.add_parser("resume", help="Carry on a halted steering run from its halt with the edited steering file (A-RS-1)")
    p_res.add_argument("year", type=str, help="The steering year (steer/YYYY.yaml)")
    p_res.add_argument("--run", type=str, default=None, help="The halted run id (default: the year's steering run)")
    p_res.add_argument("--no-snapshots", action="store_true", help="No monthly snapshots")
    p_res.add_argument("--no-log", action="store_true", help="Do not write to LOG.md")

    p_look = sub.add_parser("lookahead", help="B6: a halted steering run carried in memory (autonomous, not canon) to a later month for the halt card")
    p_look.add_argument("year", type=str, help="The steering year (steer/YYYY.yaml, as edited for the card)")
    p_look.add_argument("--to", type=str, required=True, help="The last month to run (YYYY-MM)")
    p_look.add_argument("--run", type=str, default=None, help="The halted run id (default: the year's steering run)")
    p_look.add_argument("--out", type=str, default=None, help="Write the full result as JSON here (a scratch path)")

    # kickoff
    p_kick = sub.add_parser("kickoff", help="Ensemble of the year from its steering file (N seeds in parallel)")
    p_kick.add_argument("year", type=int, help="Year (steer/<year>.yaml)")
    p_kick.add_argument("--mc", type=int, default=None, help="Number of seeds (default: steer seeds.ensemble)")
    p_kick.add_argument("--end", type=str, default=None, help="Last month (YYYY-MM; default: December)")
    p_kick.add_argument("--procs", type=int, default=None, help="Processes (default: cpu_count - 1)")
    p_kick.add_argument("--no-log", action="store_true", help="Do not write to LOG.md")

    # propose
    p_prop = sub.add_parser("propose", help="The generated year proposal from the year's kickoff")
    p_prop.add_argument("year", type=int, help="Year (steer/<year>.yaml)")
    p_prop.add_argument("--write", action="store_true", help="Write the section into timeline/<year>/_year.md")

    # approve
    p_approve = sub.add_parser("approve", help="Approve a steering run: world_approved/ with the year's decisions")
    p_approve.add_argument("year", type=int, help="Year (steer/<year>.yaml)")
    p_approve.add_argument("--run", type=str, default=None, help="Run id (default: the year's steering run)")
    p_approve.add_argument("--write", action="store_true", help="Also write the canon_runs.yaml row and world_modes.yaml rule")

    # check
    p_check = sub.add_parser("check", help="Run consistency checks on a run")
    p_check.add_argument("run", help="Run id or path")
    p_check.add_argument("--rules", type=str, default=None, help="Path to checks.yaml")
    p_check.add_argument("--coupling", action="store_true", help="Compare the interaction matrix with the engines of a saved World")
    p_check.add_argument("--out", type=str, default=None, help="Output path for check.md")

    p_tg = sub.add_parser("targets", help="Print the sim beside each band of params/targets_1950s.yaml for a run (D16 phase 7 A)")
    p_tg.add_argument("run", help="Run id or path")

    args = parser.parse_args(argv)
    if args.subcommand == "list":
        cmd_list(args)
    elif args.subcommand == "catalogue":
        cmd_catalogue(args)
    elif args.subcommand == "run":
        cmd_run(args)
    elif args.subcommand == "rerun":
        cmd_rerun(args)
    elif args.subcommand == "diff":
        cmd_diff(args)
    elif args.subcommand == "impact":
        cmd_impact(args)
    elif args.subcommand == "check":
        cmd_check(args)
    elif args.subcommand == "targets":
        cmd_targets(args)
    elif args.subcommand == "approve":
        cmd_approve(args)
    elif args.subcommand == "kickoff":
        cmd_kickoff(args)
    elif args.subcommand == "propose":
        cmd_propose(args)
    elif args.subcommand == "rollback":
        cmd_rollback(args)
    elif args.subcommand == "resume":
        cmd_resume(args)
    elif args.subcommand == "lookahead":
        cmd_lookahead(args)
    elif args.subcommand == "ref":
        cmd_ref(args)


if __name__ == "__main__":
    main()
