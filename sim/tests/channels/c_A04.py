"""A04 agriculture -> labour: harvest months raise agricultural labour demand and rural wages (T-0057, A-LB-6). A larger labour demand in June raises
the tightness and the agricultural wage index labour publishes in July (labour reads agriculture's demand one month on)."""
import numpy as np

from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from _common import after_step
from _plant import world_before_june


def build(tmp_path):
    w = world_before_june()

    def scale(world):
        ld = dict(world.state["agriculture"]["labour_demand"])
        ld["person_days_by_taluk"] = (np.asarray(ld["person_days_by_taluk"], float) * 3.0).tolist()
        world.state["agriculture"]["labour_demand"] = ld

    def perturb(world):
        after_step(world, "agriculture", scale)

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        runner.step_month(world, Tick(1952, 7), canon_source=CanonSource())
        m = world.state["labour"]["month"]
        return {"agri_tightness": m["agri_tightness"], "agri_wage_index": m["agri_wage_index"]}

    return w, perturb, measure, {"agri_tightness": +1, "agri_wage_index": +1}
