"""D01 drivers.month -> commodities.month: the world rubber price sets the rubber export price (rel to the base)."""
from _common import after_step, step, world_before

MONTH = "1951-06"


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        def bump(wd):
            wd.state["drivers"]["month"]["prices"]["rubber"] *= 1.2          # rubber price +20%
        after_step(world, "drivers", bump)

    def measure(world):
        step(world, MONTH)
        out = world.state["commodities"]["month"]
        return {"rubber_rel": out["rel"]["rubber"], "rubber_export_value_lakh": out["export_value_lakh"]["rubber"]}

    return w, perturb, measure, {"rubber_rel": +1, "rubber_export_value_lakh": +1}
