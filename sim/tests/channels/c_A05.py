"""A05 agriculture.food -> politics: food stress raises the prices grievance (read from the engine's PoliticalWorld).
The saved 1951 World has the food_rationing policy in force (prices grievance -0.15 for everyone, clipped at 0), so a
shortfall of +0.1 (exposure 0.4 for owners, 0.3 for business) stays below the offset for those two classes and their
grievance does not move (sign 0); the four classes with higher exposure move up."""
from kerala_sim.politics.params import CLASSES
from _common import after_step, step, world_before

MONTH = "1951-06"
WITHOUT_AMENDMENTS = True      # 1951-06 is an amended canon month (A-CA-1): the test needs the engines' own prices
UNMOVED = ("owner", "business")


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        def bump(wd):
            wd.state["agriculture"]["food"]["shortfall"] += 0.1          # food shortfall +0.1
        after_step(world, "agriculture", bump)

    def measure(world):
        step(world, MONTH)
        pw = world.by_key["politics"].pw
        return dict(pw.mean_by(pw.griev["prices"], "class"))

    return w, perturb, measure, {c: (0 if c in UNMOVED else +1) for c in CLASSES}
