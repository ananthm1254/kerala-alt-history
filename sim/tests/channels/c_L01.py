"""L01 labour -> econ_m: a strike's persons x days cut the sector's output (T-0051 item 4, A-EM4; the row's test is T-0055 item 5). A strike of 20,000
coir workers for 20 days is put on the queue in March 1952; the month's output value falls."""
from _dis import output_crore, queue_item, step, world_to


def build(tmp_path):
    w = world_to("1952-02")

    def perturb(world):
        queue_item(world, "strike", 1952, 3, size={"persons": 20000, "days": 20}, sector="coir (Alappuzha)")

    def measure(world):
        step(world, 1952, 3)
        return {"output_value_crore": output_crore(world)}

    return w, perturb, measure, {"output_value_crore": -1}
