"""H01 health.mort_mult -> demography: a doubled malaria prevalence in a division raises its mortality factor at ages 0-4, and demography's
deaths there (T-0054, A-HE-5). The perturbation doubles the prevalence stock of Malabar at 1 March 1952; the measures are the factor at age 0
and the population aged 0-4 of Malabar after that month (fewer survive). This row's state is the approved end-1951 World, run to the end of February."""
import numpy as np

from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

MALABAR = 2


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    runner.run(w, "1952-01", "1952-02", canon_source=CanonSource())

    def perturb(world):
        eng = world.by_key["health"]
        eng.r = eng.r.copy()
        eng.r[MALABAR] *= 2.0

    def measure(world):
        runner.run(world, "1952-03", "1952-03", canon_source=CanonSource())
        core = world.by_key["demography"].core
        infants = core.aggregate()[MALABAR, 0:5].sum()
        return {"mort_mult_malabar_age0": float(world.state["health"]["mort_mult"][MALABAR, 0]),
                "population_0_4_malabar": float(infants)}

    return w, perturb, measure, {"mort_mult_malabar_age0": +1, "population_0_4_malabar": -1}
