"""P01 plantations -> econ_m: estate output sets the plantation sector's month output (T-0060, the output_from form with mode index).
A larger price-induced quantity index raises the sector's value added one for one."""
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world import runner
from _common import after_step
from _plant import world_before_june

EXPECT_RATIO = {"plantations_value_crore": 1.10}


def build(tmp_path):
    w = world_before_june()

    def scale(world):
        world.state["plantations"]["index"] = {k: v * 1.10 for k, v in world.state["plantations"]["index"].items()}

    def perturb(world):
        after_step(world, "plantations", scale)

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        v = world.state["econ_m"]["sector_month"]["sectors"]["plantations"]["value_lakh"]
        return {"plantations_value_crore": v / 100.0}

    return w, perturb, measure, {"plantations_value_crore": +1}
