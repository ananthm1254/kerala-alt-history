"""C03 climate -> disasters: extreme rain raises flood damage by taluk (T-0055 item 1, A-DS-1). July 1952 is an ordinary month (no flood). The perturbation
sets every division's rain at 2.3 times normal after climate publishes it; the disasters engine then draws a flood with deaths and paddy loss."""
from _dis import step, wetter_july, world_to


def build(tmp_path):
    w = world_to("1952-06")

    def perturb(world):
        wetter_july(world)

    def measure(world):
        step(world, 1952, 7)
        fl = world.state["disasters"]["month"]["flood"]
        return {"flood_deaths": float(fl["deaths"]) if fl else 0.0, "flood_rice_loss_ha": float(fl["rice_loss_ha"]) if fl else 0.0}

    return w, perturb, measure, {"flood_deaths": +1, "flood_rice_loss_ha": +1}
