"""The 1951 World month run (seed 1951): March to December 1951 from the saved World of the 1950 month run
(world-1947-08_1951-02-month-1950-s1950, which already holds January and February 1951 and the February election).

Settings: timeline/1951/_year.md parts 1-3 (approved 2026-10-22). Politics is not autonomous: anything that needs the
user halts the run. Output: runs/world-1951-03_1951-12-month-1951-s1951 (months.json, indicators, proposals, world/).

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1951_run.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import y1951 as K                        # noqa: E402  (load_world: the saved 1950 World, reseeded)
from kerala_sim.world import runner      # noqa: E402
from kerala_sim.world.canon import CanonSource   # noqa: E402

SEED = 1951

if __name__ == "__main__":
    w = K.load_world(SEED)
    w.run_id = "world-run"               # write_run stamps the real run id on events made during the run
    runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
    out = runner.write_run(w, period="1951-03_1951-12", tag="month-1951",
                           summary="1951 month run, March-December, from the 1950 month run's World (parts 1-3 approved)")
    if w.halt:
        print(f"HALT at {w.halt['label']} ({w.halt['engine']}): {w.halt['reason']}")
    print("written", out)
