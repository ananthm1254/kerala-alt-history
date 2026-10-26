"""H02 health -> econ_m: an outbreak's cases cut the month's labour days (T-0055 item 5, A-EM6: cases x 7 sick days over the workers' days of the month).
An epidemic_outbreak item with 400,000 cases is put on the queue in March 1952; the month's output value falls."""
from _dis import output_crore, queue_item, step, world_to


def build(tmp_path):
    w = world_to("1952-02")

    def perturb(world):
        queue_item(world, "epidemic_outbreak", 1952, 3, size={"cases": 400000, "deaths": 200}, disease="cholera", division="cochin")

    def measure(world):
        step(world, 1952, 3)
        return {"output_value_crore": output_crore(world)}

    return w, perturb, measure, {"output_value_crore": -1}
