from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .. import paths
from .contract import labels, parse_label
from .modes import Modes
from .registry import load_engines
from .runner import make_world, run, write_run
from .state import World
from . import order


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
    run(world, args.start, args.end)
    out_dir = write_run(
        world,
        period=f"{args.start}..{args.end}",
        tag=args.tag or "",
        log=not args.no_log,
    )
    print(f"Run completed: {out_dir}")


def cmd_rerun(args):
    shadow_keys = [k.strip() for k in args.shadow.split(",") if k.strip()]
    modes_yaml = paths.SIM / "params" / "world_modes.yaml"
    modes = Modes.from_yaml(modes_yaml).with_override(shadow_keys, str(args.year), "shadow")
    seed = args.seed if args.seed is not None else int(args.year)
    world = make_world(seed=seed, modes=modes)
    tag = f"shadow-{args.tag}" if args.tag else "shadow"
    start = f"{args.year}-01"
    end = f"{args.year}-12"
    run(world, start, end)
    out_dir = write_run(world, period=str(args.year), tag=tag, log=not args.no_log)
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
    p_rerun = sub.add_parser("rerun", help="Rerun a year with shadow engines")
    p_rerun.add_argument("year", type=int, help="Year to rerun")
    p_rerun.add_argument("--shadow", type=str, required=True, help="Comma-separated shadow engine keys")
    p_rerun.add_argument("--seed", type=int, default=None, help="Random seed (default: year)")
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
