"""The 1952-55 headline figures as the replay rebuilds them (T-0104 step 1, A-EC-G8; user decision 2026-11-11: the approved
1953-55 figures are restated as "revised estimates published in 1956").

For each year 1952-55 it prints the approved `econ.year` headline figures (from that year's approved World) beside the figures
of the model rebuilt for the January 1956 plan from the approved 1955 World with the replay on (the demography inputs of every
past year put back), and writes both to sim/params/econ_revised_1952_1955.json. The approved Worlds are not changed.

Usage (from sim/, PYTHONPATH=.):  python ../tools/econ_revised_1952_1955.py [runs_root]
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from econ_replay_seed import YEARS, approved_world            # noqa: E402

from kerala_sim import paths                                   # noqa: E402
from kerala_sim.econ import feeds, pipeline                    # noqa: E402
from kerala_sim.world.contract import Tick                     # noqa: E402

FIELDS = ("gdp_crore", "real_growth_pct", "growth_per_head", "income_per_head_rs", "poverty_pct", "gini", "unemployment_pct")


def figures(year_row: dict, pol: dict, pop_thousand: float) -> dict:
    return {"gdp_crore": float(year_row["gdp_crore"]), "real_growth_pct": float(year_row["real_growth_pct"]),
            "growth_per_head": float(pol["growth"]), "income_per_head_rs": float(year_row["gdp_crore"]) * 1e7 / (pop_thousand * 1e3),
            "poverty_pct": float(year_row["poverty_pct"]), "gini": float(year_row["gini"]),
            "unemployment_pct": float(year_row["unemployment_pct"])}


def main(root: Path) -> None:
    approved, pops = {}, {}
    for y in YEARS:
        st = approved_world(root, y).state["econ"]
        pops[y] = st["check"]["labour"]["pop_thousand"]
        approved[y] = figures(st["year"], st["politics_inputs"], pops[y])
    w = approved_world(root, YEARS[-1])
    e = w.by_key["econ"]
    w.tick = Tick(YEARS[-1] + 1, 1)
    w.snapshot_lag()
    e.make_plan(w, YEARS[-1] + 1, lag=True, publish=False)
    ann = pipeline.annual(e.states).set_index("year")
    rebuilt = {y: figures(ann.loc[y].to_dict(), feeds.politics_inputs(e.states, y), pops[y]) for y in YEARS}
    out = {"note": "approved econ.year figures against the model rebuilt with the replay (A-EC-G8); growth_per_head is the politics input",
           "approved": {str(y): approved[y] for y in YEARS}, "rebuilt_with_replay": {str(y): rebuilt[y] for y in YEARS}}
    dst = paths.SIM / "params" / "econ_revised_1952_1955.json"
    dst.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{'year':5s}{'field':20s}{'approved':>12s}{'revised':>12s}")
    for y in YEARS:
        for f in FIELDS:
            print(f"{y:<5d}{f:20s}{approved[y][f]:12.4f}{rebuilt[y][f]:12.4f}")
    print(f"wrote {dst}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else paths.RUNS)
