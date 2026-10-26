"""Helpers of the disasters channel tests (T-0055): the approved end-1951 World run to a 1952 month, a bus item put on the queue as hazards or the
disasters engine would, and the month's output."""
from __future__ import annotations

from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.events import make_event
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World


def world_to(last: str, seed: int = 1952):
    """The 1952 World run through month `last` ("1952-02" is the end of February); "1952-00" is the start of the year."""
    w0 = make_world(seed=seed)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, seed
    w.streams, w.halt, w.run_id = Streams(seed), None, "world-run"
    if int(last[5:7]) >= 1:
        runner.run(w, "1952-01", last, canon_source=CanonSource())
    return w


def step(world, y: int, m: int):
    return runner.step_month(world, Tick(y, m), canon_source=CanonSource())


def queue_item(world, kind: str, y: int, m: int, **fields) -> dict:
    """A bus item for the month's handlers (made with make_event, as the runner checks), put on the queue."""
    ev = make_event(kind, "test", Tick(y, m), **fields)
    world.queue.append(ev)
    return ev


def output_crore(world) -> float:
    v = world.state["econ_m"]["month"]["output_value_crore"]
    return float(sum(v.values()) if isinstance(v, dict) else v)


def wetter_july(world, ratio: float = 2.3) -> None:
    """After climate publishes the month, every division's rain ratio is `ratio` (a forced extreme-rain month)."""
    from _common import after_step

    def bump(w):
        for v in w.state["climate"]["month"]["by_div"].values():
            v["ratio"] = ratio
    after_step(world, "climate", bump)
