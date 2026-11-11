"""One-off calibration of params/imports_by_good.yaml `content` (T-0105 step 3, A-TR-3).

Runs 1956 from the approved 1955 World with the imports engine recording its drivers each month, then sets each good's content so that over the
year content x driver = target_share x the plan's non-rice imports (econ_m.month import_other_plan_lakh, summed). The year, not January: the
households' consumption by category follows the harvest calendar (other food 1,236 lakh in January, 964 in June), so a January calibration undershoots. Writes the contents into the yaml
(replacing the `content:` line) and prints them. Run from sim/ with PYTHONPATH=. and KSIM_RUNS pointing at a runs root holding the approved 1955 World.

Usage:  python ../tools/calibrate_imports.py <steering file>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from kerala_sim import paths
from kerala_sim.world import steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines import imports as I
from kerala_sim.world.runner import run


def main(steer_file: str) -> None:
    seen = {"drivers": {}, "plan": 0.0}
    orig = I.ImportsByGood.step

    def step(self, world, tick, due, rng):
        for k, v in self.drivers(world, tick).items():
            seen["drivers"][k] = seen["drivers"].get(k, 0.0) + v
        seen["plan"] += float(world.get("econ_m.month", self.key).get("import_other_plan_lakh", 0.0))
        return orig(self, world, tick, due, rng)

    I.ImportsByGood.step = step
    w = S.load_world(S.load_file(Path(steer_file)), 1956, runs_root=paths.RUNS)
    run(w, "1956-01", "1956-12", canon_source=CanonSource(runs_root=paths.RUNS))
    cfg = I.load_cfg()
    plan, drv = seen["plan"], seen["drivers"]
    assert abs(sum(g["target_share"] for g in cfg["goods"].values()) - 1.0) < 1e-9
    content = {g: round(spec["target_share"] * plan / sum(drv[d] for d in spec["driver"].split("+")), 6) for g, spec in cfg["goods"].items()}
    print("plan non-rice imports, 1956 (Rs lakh):", round(plan, 2))
    for g, c in content.items():
        print(f"  {g:15s} driver {cfg['goods'][g]['driver']:34s} {sum(drv[d] for d in cfg["goods"][g]["driver"].split("+")):10.1f}  content {c}")
    p = paths.SIM / "params" / "imports_by_good.yaml"
    txt = p.read_text(encoding="utf-8")
    new = "content: {" + ", ".join(f"{g}: {c}" for g, c in content.items()) + "}"
    p.write_text(re.sub(r"^content: .*$", new, txt, flags=re.M), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
