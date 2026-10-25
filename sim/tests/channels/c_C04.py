"""C04 climate.month -> health: a wetter month raises the next month's cholera transmission (T-0054; A-HE-1: beta x (rain ratio)^0.5, bounded).
Health reads last month's rain (lag 1), so the rain of July 1952 is raised by 30% and the measure is the cholera beta of August.
This row's state is the approved end-1951 World, run to the end of July."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

RAIN_FACTOR = 1.3


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    runner.run(w, "1952-01", "1952-06", canon_source=CanonSource())

    def perturb(world):
        clim = world.by_key["climate"]
        step = clim.step

        def wetter(world_, tick, due, rng):
            res = step(world_, tick, due, rng)
            if tick.label == "1952-07":
                cm = dict(world_.state["climate"]["month"])
                cm["ratio"] = cm["ratio"] * RAIN_FACTOR
                world_.state["climate"]["month"] = cm
            return res
        clim.step = wetter

    def measure(world):
        runner.run(world, "1952-07", "1952-08", canon_source=CanonSource())
        beta = world.state["health"]["month"]["transmission"]["cholera_beta"]
        return {"cholera_beta_malabar": beta["malabar"], "cholera_beta_travancore": beta["travancore"]}

    return w, perturb, measure, {"cholera_beta_malabar": +1, "cholera_beta_travancore": +1}
