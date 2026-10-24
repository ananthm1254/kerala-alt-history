"""N01 negotiations.resolved -> effects.facts: a K7 outcome with a fact effect shows in effects.facts."""
from _common import after_step, step, world_before

MONTH = "1951-06"
FACT = "channel_test_fact"


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        def resolve(wd):
            wd.state["negotiations"]["resolved"] = [{
                "key": "channel_test", "label": MONTH,
                "effects": [{"kind": "fact", "name": FACT, "value": "granted"}],
            }]
        after_step(world, "negotiations", resolve)

    def measure(world):
        step(world, MONTH)
        facts = world.state["effects"]["facts"]
        return {"fact_visible": 1.0 if facts.get(FACT) == "granted" else 0.0}

    return w, perturb, measure, {"fact_visible": +1}
