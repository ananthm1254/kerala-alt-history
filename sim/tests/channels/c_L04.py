"""L04 hazards (a strike fires) -> hazards: the police-firing hazard (hazard key `firing`) multiplier is x2 that month (A-HZ3)."""
import dataclasses
import math

from kerala_sim.world.kits.hazard import multipliers
from _common import step, world_before

MONTH = "1951-06"
EXPECT_RATIO = {"firing_mult": 2.0}


def build(tmp_path):
    w = world_before(MONTH)
    hz = w.by_key["hazards"]
    hz.init(w, None)
    spec = hz.cat.hazards["strike"]
    hz.cat.hazards["strike"] = dataclasses.replace(spec, base=0.0)          # baseline: no strike, strike_now False

    def perturb(world):
        # a strike fires this month (probability capped at certainty)
        hz.cat.hazards["strike"] = dataclasses.replace(spec, base=1e6)

    def measure(world):
        rec = step(world, MONTH)
        d = {x["hazard"]: x for x in rec["draws"] if x.get("kind") == "hazard"}
        hz = world.by_key["hazards"]
        mult = math.prod(multipliers(hz.cat.hazards["firing"], hz.ctx, 1951, 6).values())
        return {"firing_mult": mult, "strike_fired": float(d["strike"]["fired"])}

    return w, perturb, measure, {"firing_mult": +1, "strike_fired": +1}
