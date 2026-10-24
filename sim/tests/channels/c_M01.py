"""M01 money.month CPI -> politics.approval: inflation lowers approval (sign only)."""
from _common import after_step, step, world_before

MONTH = "1951-06"


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        def bump(wd):
            wd.state["money"]["month"]["cpi_kerala"] *= 1.10          # CPI +10%
        after_step(world, "money", bump)

    def measure(world):
        step(world, MONTH)
        return {"approval": world.state["politics"]["approval"]}

    return w, perturb, measure, {"approval": -1}
