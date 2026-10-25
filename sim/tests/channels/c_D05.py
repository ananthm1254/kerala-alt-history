"""D05 development.health -> health: the Development Fund's health projects cut the other causes of death (T-0054; A-HE-3). Health reads last
month's CDR cut, so the cut published for February 1952 is raised by 1.0 per 1,000 and the measure is the mortality factor of March, at an
age with no malaria in it (age 30 in Travancore the factor is (1 - cut/17.8) x malaria, which sits at 1)."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

EXTRA_CUT = 1.0


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    runner.run(w, "1952-01", "1952-01", canon_source=CanonSource())

    def perturb(world):
        dev = world.by_key["development"]
        step = dev.step

        def more(world_, tick, due, rng):
            res = step(world_, tick, due, rng)
            if tick.label == "1952-02":
                h = dict(world_.state["development"]["health"])
                h["cdr_cut_per_1000"] = h["cdr_cut_per_1000"] + EXTRA_CUT
                world_.state["development"]["health"] = h
            return res
        dev.step = more

    def measure(world):
        runner.run(world, "1952-02", "1952-03", canon_source=CanonSource())
        mm = world.state["health"]["mort_mult"]
        return {"mort_mult_travancore_age30": float(mm[0, 30]), "mort_mult_malabar_age60": float(mm[2, 60])}

    return w, perturb, measure, {"mort_mult_travancore_age30": -1, "mort_mult_malabar_age60": -1}
