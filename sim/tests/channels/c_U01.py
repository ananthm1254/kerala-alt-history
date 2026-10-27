"""U01 labour -> migration: urban jobs pull rural movers (T-0063, A-MG-3). A higher unemployment rate in labour.month, published in May, lowers the job chance and so the rural-to-town
moves migration makes in June (it reads labour one month on)."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from _plant import world_before_june


def build(tmp_path):
    w = world_before_june()

    def perturb(world):
        m = dict(world.state["labour"]["month"])
        m["unemployment_rate"] = m["unemployment_rate"] * 2.0
        world.state["labour"]["month"] = m

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        mm = world.state["migration"]["month"]
        return {"moved_rural_town": mm["moved"]["rural_to_town"], "job_chance_factor": mm["factor"]}

    return w, perturb, measure, {"moved_rural_town": -1, "job_chance_factor": -1}
