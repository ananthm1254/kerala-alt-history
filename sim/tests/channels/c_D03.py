"""D03 commodities/drivers -> plantations: a higher rubber price in the month raises tapping intensity and the month's rubber output
(T-0060, A-PL-1). The price is the real world price the drivers publish; the response is the vintage model's intensity."""
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world import runner
from _common import after_step
from _plant import world_before_june, raise_price


def build(tmp_path):
    w = world_before_june()

    def perturb(world):
        after_step(world, "drivers", raise_price("rubber", 1.5))

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        o = world.state["plantations"]["output"]
        return {"rubber_tau": o["tau"]["rubber"], "rubber_tonnes": o["tonnes"]["rubber"]}

    return w, perturb, measure, {"rubber_tau": +1, "rubber_tonnes": +1}
