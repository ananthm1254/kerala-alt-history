"""O01 public_order -> econ_m: a hartal or riot stops a share of the month's labour days (T-0055 item 5, A-EM5: days x the place's share of the state's work).
A hartal of 3 days is put on the queue in March 1952; the month's output value falls."""
from _dis import output_crore, queue_item, step, world_to


def build(tmp_path):
    w = world_to("1952-02")

    def perturb(world):
        queue_item(world, "hartal", 1952, 3, size={"days": 3}, place="Alappuzha")

    def measure(world):
        step(world, 1952, 3)
        return {"output_value_crore": output_crore(world)}

    return w, perturb, measure, {"output_value_crore": -1}
