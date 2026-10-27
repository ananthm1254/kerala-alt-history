"""L03 labour -> politics: unemployment raises the jobs grievance (T-0059, A-PO-L03; the T-0044 finding that econ's unemployment never reached it). A higher unemployment rate in
labour.month, published in May, raises the jobs grievance politics computes in June (politics reads it lagged)."""
import numpy as np

from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from _plant import world_before_june


def build(tmp_path):
    w = world_before_june()

    def perturb(world):
        m = dict(world.state["labour"]["month"])
        m["unemployment_rate"] = m["unemployment_rate"] * 1.5
        world.state["labour"]["month"] = m
        world.by_key["politics"]._u0 = world.by_key["politics"]._u0 if getattr(world.by_key["politics"], "_u0", None) else m["unemployment_rate"] / 1.5

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        pw = world.by_key["politics"].pw
        return {"jobs_grievance": float(np.average(pw.griev["jobs"], weights=pw.E.W))}

    return w, perturb, measure, {"jobs_grievance": +1}
