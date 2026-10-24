"""D02 commodities (rubber above its base) -> commodities.month duty and fund totals, inside one engine."""
from _common import after_step, step, world_before

MONTH = "1951-06"


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        def bump(wd):
            wd.state["drivers"]["month"]["prices"]["rubber"] *= 1.2          # rubber price further above the base
        after_step(world, "drivers", bump)

    def measure(world):
        step(world, MONTH)
        out = world.state["commodities"]["month"]
        return {"duty_total_lakh": out["duty_total_lakh"], "fund_total_lakh": out["fund_total_lakh"],
                "rubber_duty_lakh": out["duty_lakh"]["rubber"]}

    return w, perturb, measure, {"duty_total_lakh": +1, "fund_total_lakh": +1, "rubber_duty_lakh": +1}
