"""F01 fiscal -> capacity: ordinary spending builds capacity (T-0058, A-FC-1). A larger education head in the month raises the units of teachers in the pipeline
(they arrive after the build lag, so the pipeline is the month's measure)."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from _plant import world_before_june


def build(tmp_path):
    w = world_before_june()

    def raise_head(world):
        b = dict(world.state["econ"]["budget"])
        heads = dict(b["heads"])
        heads["schools and the university"] = heads["schools and the university"] * 1.5
        b["heads"] = heads
        world.state["econ"]["budget"] = b

    def perturb(world):
        raise_head(world)                       # econ steps once a year (January): the published budget stays in World.state through June

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        st = world.state["capacity"]["stocks"]
        return {"teachers_in_pipeline": st["pipeline"]["teachers"], "beds_in_pipeline": st["pipeline"]["beds"]}

    return w, perturb, measure, {"teachers_in_pipeline": +1, "beds_in_pipeline": 0}
