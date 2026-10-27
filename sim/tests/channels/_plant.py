"""Shared set-up of the plantations channel tests (T-0060): the end-1951 World run to the month before 1952-06."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

MONTH = "1952-06"


def world_before_june():
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    runner.run(w, "1952-01", "1952-05", canon_source=CanonSource())
    return w


def raise_price(name: str, factor: float):
    def fn(w):
        d = dict(w.state["drivers"]["month"])
        pr = dict(d["prices"])
        pr[name] = pr[name] * factor
        d["prices"] = pr
        w.state["drivers"]["month"] = d
    return fn
