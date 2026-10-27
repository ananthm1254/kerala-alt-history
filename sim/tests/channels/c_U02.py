"""U02 migration -> demography: flows between places move people between rural, town and city classes (T-0063). A higher annual rural-to-town rate raises the urban share of
demography's array and leaves the total unchanged by the move (people are moved, not created)."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import migration as M
from _plant import world_before_june


def build(tmp_path):
    w = world_before_june()

    def perturb(world):
        cfg = M.config()
        world.by_key["migration"]._saved = dict(cfg["rates"])
        cfg["rates"]["rural_to_town"] = cfg["rates"]["rural_to_town"] * 20.0         # restored by the measure

    def measure(world):
        cfg = M.config()
        core = world.by_key["demography"].core
        try:
            runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        finally:
            saved = getattr(world.by_key["migration"], "_saved", None)
            if saved:
                cfg["rates"].update(saved)
        return {"urban_share": M.urban_shares(core.N)["urban"], "town_share": M.urban_shares(core.N)["town"]}

    return w, perturb, measure, {"urban_share": +1, "town_share": +1}
