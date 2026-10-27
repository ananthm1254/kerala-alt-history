"""X02 disasters -> fiscal: relief and repair after a flood enter the next year's budget (T-0055 item 4). A repair entry (add_to_head "public works", Rs 5,000 lakh,
year 1953) is put in the disasters ledger in December 1952; the January plan of 1953 takes it and the head's spending rises."""
import numpy as np

from _dis import step, world_to


def build(tmp_path):
    w = world_to("1952-12")

    def perturb(world):
        eng = world.by_key["disasters"]
        eng.ledger.append({"id": "DS-test", "year": 1953, "kind": "add_to_head", "head": "public works", "lakh": 5000.0, "title": "test", "source": "test"})
        world.state["disasters"]["ledger"] = list(eng.ledger)

    def measure(world):
        step(world, 1953, 1)
        fs = world.by_key["econ"].model.last_plan.fs
        return {"public_works_spending": float(np.sum(fs.spend["public works"]))}

    return w, perturb, measure, {"public_works_spending": +1}
