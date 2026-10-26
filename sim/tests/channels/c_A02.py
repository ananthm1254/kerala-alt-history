"""A02 agriculture -> econ_m: from 1952-01 the crop sectors' monthly output is agriculture's harvest value (T-0053 item 5, the
output_from form). A larger harvest value in the month raises that sector's month output in econ_m, one for one."""
from kerala_sim.world import runner
from _common import after_step
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

MONTH = "1952-08"


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"
    # run to the month before, so the harvest value of August is what the channel holds when econ_m reads it
    runner.run(w, "1952-01", "1952-07", canon_source=CanonSource())

    def scale_rice(w):
        val = dict(w.state["agriculture"]["value"])
        val["rice"] = val.get("rice", 0.0) * 1.10                        # ten percent more rice value this month
        w.state["agriculture"]["value"] = val

    def perturb(world):
        after_step(world, "agriculture", scale_rice)                     # after agriculture writes its value, before econ_m reads it

    def measure(world):
        runner.step_month(world, Tick(1952, 8), canon_source=CanonSource())
        return {"econ_m_rice_value_crore": world.state["econ_m"]["sector_month"]["sectors"]["rice_food"]["value_lakh"] / 100.0}

    return w, perturb, measure, {"econ_m_rice_value_crore": +1}
