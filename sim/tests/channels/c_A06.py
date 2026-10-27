"""A06 agriculture -> demography: from 1952-01 the food-stress mortality factor (agriculture.mort_mult, A-AG-v2-8) multiplies demography's
base mortality. A higher factor raises the deaths of the month (T-0053 item 7). The factor is 1 below the stress threshold."""
import numpy as np

from kerala_sim.world import runner
from _common import after_step
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

MONTH = "1952-01"


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"

    def set_mort(w):
        w.state["agriculture"]["mort_mult"] = (np.ones((4, 101)) * 1.10).tolist()     # ten percent higher mortality, every division and age

    def perturb(world):
        after_step(world, "agriculture", set_mort)                       # after agriculture writes it, before demography reads it

    def measure(world):
        runner.step_month(world, Tick(1952, 1), canon_source=CanonSource())
        return {"demog_deaths": world.history["1952-01"]["indicators"]["demog_cdr_ann"]}

    return w, perturb, measure, {"demog_deaths": +1}
