"""Run the World from the approved 1958 World (or another saved World) over a span, with engines removed or levers set,
for shadow and live checks (D22 section 19, D23 section 4, D24 section 7).

    python tools/shadow_check.py 1959-01 1960-12 TAG [--drop prod,finance] [--from RUN] [--set lever=value@YYYY-MM ...] [--parliament FILE]

Writes runs/scratch/world-<span>-<TAG> (ignored by git: non-canon checks). Compare two with `python -m kerala_sim.world diff A B --tol 0`.
`worldtrade` is dropped by default when its tables are absent (cloud checkout).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kerala_sim import paths  # noqa: E402
from kerala_sim.world.modes import Modes  # noqa: E402
from kerala_sim.world.registry import load_engines  # noqa: E402
from kerala_sim.world.runner import run, write_run  # noqa: E402
from kerala_sim.world.state import World  # noqa: E402

APPROVED = "world-1958-01_1958-12-steer-s1958"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("start")
    ap.add_argument("end")
    ap.add_argument("tag")
    ap.add_argument("--drop", default="")
    ap.add_argument("--from", dest="from_run", default=APPROVED)
    ap.add_argument("--set", action="append", default=[], help="lever=value@YYYY-MM (dated param change)")
    ap.add_argument("--autonomous", action="store_true",
                    help="non-canon: no halt for decisions canon has not made (a due general election is skipped); for checks past 1960")
    ap.add_argument("--parliament", default=None, help="a YAML file holding a steering `parliament` block (D29)")
    a = ap.parse_args(argv)
    drop = {k.strip() for k in a.drop.split(",") if k.strip()}
    if not (paths.SIM / "data" / "world" / "trade_year.csv").is_file():
        drop.add("worldtrade")
    src = paths.RUNS / a.from_run
    wdir = src / "world_approved" if (src / "world_approved").is_dir() else src / "world"
    all_eng = load_engines(paths.SIM / "params" / "engines.yaml")
    engines = [e for e in all_eng if e.key not in drop]
    modes = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
    world = World.load(wdir, engines=engines, modes=modes)
    if a.set:                                    # as steering `set_param` directives, applied by the params engine in their month
        dirs = []
        for i, s in enumerate(a.set):
            k, rest = s.split("=", 1)
            v, at = rest.split("@")
            dirs.append({"id": f"shadow_check_{i}", "set_param": k, "value": float(v), "from": at})
        st = dict(getattr(world, "steer", None) or {})
        st["directives"] = list(st.get("directives") or []) + dirs
        world.steer = st
    if a.parliament:
        import yaml
        from kerala_sim.legislature.floor import validate as fv
        blk = yaml.safe_load(Path(a.parliament).read_text(encoding="utf-8"))
        blk = blk.get("parliament", blk)
        errs = fv(blk)
        if errs:
            raise SystemExit("; ".join(errs))
        st = dict(getattr(world, "steer", None) or {})
        st["parliament"] = blk
        world.steer = st
    if a.autonomous:
        st = dict(getattr(world, "steer", None) or {})
        st["autonomy"] = dict(st.get("autonomy") or {}, autonomous=True)
        world.steer = st
    run(world, a.start, a.end, canon_source=None)
    out = write_run(world, period=f"{a.start}_{a.end}", tag=a.tag, log=False,
                    folder=paths.RUNS / "scratch" / f"world-{a.start}_{a.end}-{a.tag}")
    if world.halt:
        print(f"HALT at {world.halt['label']} ({world.halt['engine']}): {world.halt['reason']}")
    print(out)


if __name__ == "__main__":
    main()
