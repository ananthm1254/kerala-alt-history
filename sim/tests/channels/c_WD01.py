"""WD01 drivers -> money: from 1952-01 India's wholesale index (drivers.month) moves the CPI through the basket (T-0056 items 4 and 6, A-BK-6,
A-BK-6b). A higher index raises the CPI of the month."""
from kerala_sim.world import runner
from _common import after_step
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    runner.run(w, "1952-01", "1952-02", canon_source=CanonSource())

    def dearer_india(w):
        m = dict(w.state["drivers"]["month"])
        m["wpi_india"] = m["wpi_india"] * 1.10
        w.state["drivers"]["month"] = m

    def perturb(world):
        after_step(world, "drivers", dearer_india)

    def measure(world):
        runner.step_month(world, Tick(1952, 3), canon_source=CanonSource())
        return {"cpi_kerala": world.state["money"]["month"]["cpi_kerala"]}

    return w, perturb, measure, {"cpi_kerala": +1}
