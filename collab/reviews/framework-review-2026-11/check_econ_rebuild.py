"""Check for finding R1 of collab/reviews/framework-review-2026-11.md (read-only: writes nothing, changes no run).

The annual econ model is not saved with the World (EconAnnual.load sets model = None). At the first January after a
load it is rebuilt by re-running from 1948. The population, participation and literacy that the World's demography
supplied in earlier years (model.ext_labour, T-0051 item 7) live only on the model object, so the rebuild runs those
years on econ's own path. This script measures what that does:

  approved   econ.year as saved in each year's world_approved (what the pages state);
  rebuilt    the same year as the next January rebuilds it (the base that next year's growth is measured from);
  replayed   the same rebuild with every past year's demography inputs put back (a consistent history).

Usage (from sim/):  PYTHONPATH=. python ../collab/reviews/framework-review-2026-11/check_econ_rebuild.py
"""
from __future__ import annotations

import copy

from kerala_sim import paths
from kerala_sim.econ import pipeline
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import econ as econ_mod
from kerala_sim.world.runner import make_world
from kerala_sim.world.state import World

YEARS = (1952, 1953, 1954, 1955)
FIELDS = ("gdp_crore", "real_growth_pct", "poverty_pct", "unemployment_pct")
_new = econ_mod.Model.new


def load(y: int) -> World:
    w0 = make_world(seed=y)
    w = World.load(paths.RUNS / f"world-{y}-01_{y}-12-steer-s{y}" / "world_approved", w0.engines, w0.modes)
    w.engines, w.owner = w0.engines, w0.owner
    return w


def rebuild(last: int, labour: dict):
    """The econ model as January of `last` + 1 builds it from the approved World of `last` (econ_plan's own call), with the
    given past years' demography inputs put back on the fresh model ({} = as the code does today)."""
    w = load(last)
    e = w.by_key["econ"]

    def patched(*a, **k):
        m = _new(*a, **k)
        m.ext_labour.update(labour)
        return m

    econ_mod.Model.new = patched
    try:
        w.tick = Tick(last + 1, 1)
        w.snapshot_lag()
        e.make_plan(w, last + 1, lag=True, publish=False)
    finally:
        econ_mod.Model.new = _new
    return pipeline.annual(e.states).set_index("year")


def main() -> None:
    approved, labour = {}, {}
    for y in YEARS:
        st = load(y).state["econ"]
        approved[y] = copy.deepcopy(st["year"])
        lab = st["check"]["labour"]                       # the inputs the year was planned with
        labour[lab["year"]] = {"pop": lab["pop_thousand"], "wpr": lab["wpr_pct"], "literacy": lab["literacy"]}
        print(f"{y}: demography supplied pop {lab['pop_thousand']:.0f} k (econ's own path {lab['own_pop_thousand']:.0f} k), "
              f"literacy {lab['literacy']:.4f} (own {lab['own_literacy']:.4f})")
    today = rebuild(YEARS[-1], {})
    consistent = rebuild(YEARS[-1], labour)
    print("\nyear  field              approved   rebuilt(today)   replayed(consistent)")
    for y in YEARS:
        for f in FIELDS:
            print(f"{y}  {f:17s} {approved[y][f]:10.3f} {float(today.loc[y, f]):12.3f} {float(consistent.loc[y, f]):16.3f}")


if __name__ == "__main__":
    main()
