"""O03 hazards.outcomes (firing) -> politics: a firing raises grievance the next month (politics reads it lagged)."""
import numpy as np

from _common import step, world_before

MONTH = "1951-06"


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        # the previous month's outcomes, which politics reads through ~hazards.outcomes at the start of MONTH
        world.state["hazards"]["outcomes"] = {"firing": {"deaths": 3, "injured": 9}}

    def measure(world):
        step(world, MONTH)
        pw = world.by_key["politics"].pw
        total = sum(float(np.average(g, weights=pw.E.W)) for g in pw.griev.values())
        return {"mean_grievance": total}

    return w, perturb, measure, {"mean_grievance": +1}
