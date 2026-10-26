"""X01 disasters -> econ: a flood's damage destroys capital (T-0055 item 2, A-DS-11). A loss of Rs 5,000 lakh is put in the capital record in December 1952;
econ takes it from its capital stock K at the December close, so K is smaller."""
from _dis import step, world_to


def build(tmp_path):
    w = world_to("1952-11")

    def perturb(world):
        loss = {"id": "DS-test", "year": 1952, "by_div": {"travancore": 5000.0},
                "split": {"rice_food": 0.35, "construction_utilities": 0.35, "trade_transport_tourism": 0.15, "other_traditional": 0.15}}
        world.by_key["disasters"].capital.append(loss)
        world.state["disasters"]["capital"] = list(world.by_key["disasters"].capital)

    def measure(world):
        step(world, 1952, 12)
        return {"capital_stock_crore": float(world.by_key["econ"].model.core.K.sum())}

    return w, perturb, measure, {"capital_stock_crore": -1}
