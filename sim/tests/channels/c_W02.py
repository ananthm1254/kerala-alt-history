"""W02 power -> econ_m: load shedding cuts industrial utilisation (T-0058, A-EM-W02). A shortfall of 20% of the base load published in June cuts modern
manufacturing's output in July (econ_m reads development.power one month on) by shortfall x 0.9, and the plantations' by shortfall x 0.3."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from _common import after_step
from _plant import world_before_june


def build(tmp_path):
    w = world_before_june()

    def shortfall(world):
        p = dict(world.state["development"]["power"])
        p["shortfall"] = 0.20
        world.state["development"]["power"] = p

    def perturb(world):
        after_step(world, "development", shortfall)

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        runner.step_month(world, Tick(1952, 7), canon_source=CanonSource())          # econ_m reads development.power one month on
        sm = world.state["econ_m"]["sector_month"]["sectors"]
        return {"modern_mfg_value": sm["modern_mfg"]["value_lakh"], "rice_food_value": sm["rice_food"]["value_lakh"]}

    return w, perturb, measure, {"modern_mfg_value": -1, "rice_food_value": -1}
