from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .. import paths
from .canon import CanonSource
from .contract import labels, parse_label
from .modes import Modes
from .registry import load_engines
from .runner import make_world, run, write_run
from .state import World
from . import order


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
    print(f"Rerun completed: {out_dir}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m kerala_sim.world", description="World runner CLI")
    sub = parser.add_subparsers(dest="subcommand", required=True)

    # list
    sub.add_parser("list", help="Print engines and run order")

    # run
    p_run = sub.add_parser("run", help="Run simulation over a month range")
    p_run.add_argument("start", help="Start month (YYYY-MM)")
    p_run.add_argument("end", help="End month (YYYY-MM)")
    p_run.add_argument("--seed", type=int, required=True, help="Random seed")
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

    args = parser.parse_args(argv)
    if args.subcommand == "list":
        cmd_list(args)
    elif args.subcommand == "run":
        cmd_run(args)
    elif args.subcommand == "rerun":
        cmd_rerun(args)


if __name__ == "__main__":
    main()
