"""X03 disasters -> demography: the deaths of a flood or landslide come out of the taluks it names, by age (T-0055 item 3). A flood item with 100 deaths in
Vaikom is put on the queue in March 1952; the month's deaths rise and Vaikom's people fall."""
from _dis import queue_item, step, world_to


def build(tmp_path):
    w = world_to("1952-02")

    def perturb(world):
        queue_item(world, "flood", 1952, 3, size={"damage_lakh": 5.0, "deaths": 100.0}, taluks=["Vaikom"], deaths_by_taluk={"Vaikom": 100.0})

    def measure(world):
        step(world, 1952, 3)
        dm = world.by_key["demography"]
        slot = int(dm.core.geo.slot[dm.core.geo.by_name["Vaikom"]])
        return {"month_deaths": float(dm.month_log["1952-03"]["deaths"]), "vaikom_people": float(dm.core.N[slot].sum())}

    return w, perturb, measure, {"month_deaths": +1, "vaikom_people": -1}
