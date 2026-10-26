"""U11 demography -> disasters: the people a flood affects by place class come from the cohort array (T-0055 item 7). Half of the rural people of every taluk
are moved into the city class (a flood of 2.3 times the normal rain is forced in July 1952 in both worlds); the persons affected in cities rise."""
from _dis import step, wetter_july, world_to


def build(tmp_path):
    w = world_to("1952-06")
    wetter_july(w)

    def perturb(world):
        N = world.by_key["demography"].core.N
        N[:, 2] += N[:, 0] * 0.5
        N[:, 0] *= 0.5
        world.put("demography.N", N.copy(), "demography")

    def measure(world):
        step(world, 1952, 7)
        by_class = world.state["disasters"]["month"]["flood"]["by_class"]
        return {"city_persons_affected": float(by_class["city"]), "rural_persons_affected": float(by_class["rural"])}

    return w, perturb, measure, {"city_persons_affected": +1, "rural_persons_affected": -1}
