"""W01 development (a hydro project completed) -> development.month power supply, inside one engine."""
from _common import step, world_before

MONTH = "1951-10"
PROJECT = "hydro_sengulam"


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        world.by_key["development"].state["projects"][PROJECT]["status"] = "open"          # completed

    def measure(world):
        step(world, MONTH)
        return {"supply_mw": world.state["development"]["month"]["power"]["supply_mw"]}

    return w, perturb, measure, {"supply_mw": +1}
