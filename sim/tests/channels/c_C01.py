"""C01 climate -> agriculture: the rain of each division sets its rice season (T-0053 review, C01). From 1952-01 the season index reads
climate.month["by_div"] (the rain ratio published each month), so a wetter Travancore in August raises the August rice arrivals.
Measured on the harvest of August (virippu), whose growing months include August's rain."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World
from _common import after_step

MONTH = "1952-08"


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    runner.run(w, "1952-01", "1952-07", canon_source=CanonSource())

    def wetter_travancore(world):
        def bump(w):
            bd = w.state["climate"]["month"]["by_div"]
            bd["travancore"]["ratio"] = bd["travancore"]["ratio"] * 1.30     # thirty percent more rain in Travancore this month
        after_step(world, "climate", bump)                                  # after climate writes it, before agriculture reads it

    def measure(world):
        runner.step_month(world, Tick(1952, 8), canon_source=CanonSource())
        return {"rice_arrivals_t": world.state["agriculture"]["food"]["harvest_t"]}

    return w, wetter_travancore, measure, {"rice_arrivals_t": +1}
