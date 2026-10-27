"""D04 commodities/drivers -> households: the export price sets farm incomes (T-0060, A-PL-7). A higher rubber price raises the rubber
growers' income (smallholders and medium holders) and the border value of the month's output."""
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
        fi = world.state["plantations"]["farm_income"]
        return {"rubber_small_lakh": fi["by_crop"]["rubber"]["small"], "smallholder_total_lakh": fi["smallholder_total_lakh"],
                "tea_small_lakh": fi["by_crop"]["tea"]["small"]}

    return w, perturb, measure, {"rubber_small_lakh": +1, "smallholder_total_lakh": +1, "tea_small_lakh": 0}
