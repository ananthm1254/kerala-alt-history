"""G03 politics.approval -> the government-fall hazard inside politics (government.fall_hazard, A-PO-G1)."""
import numpy as np

from kerala_sim.politics import government
from _common import step, world_before

MONTH = "1951-06"


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        pw = world.by_key["politics"].pw
        pw.G = np.clip(pw.G - 0.1, 0.0, 1.0)          # approval -0.1

    def measure(world):
        step(world, MONTH)
        pw = world.by_key["politics"].pw
        h = government.fall_hazard(pw.gov, pw.approval(), pw.unrest(), pw.parties, pw.P)
        return {"approval": pw.approval(), "fall_hazard": h}

    return w, perturb, measure, {"approval": -1, "fall_hazard": +1}
