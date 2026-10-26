"""M03 banking -> econ_m: from 1952-01 the credit index (loans over the unstressed credit-deposit rule) is a demand multiplier on the
sectors that live on working capital (T-0056 item 3, A-BK-5). A larger index (more credit) raises trade_transport_tourism's utilisation."""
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

    def more_credit(w):
        credit = dict(w.state["money"]["credit"])
        credit["credit_index"] = 1.2
        w.state["money"]["credit"] = credit

    def perturb(world):
        after_step(world, "money", more_credit)

    def measure(world):
        runner.step_month(world, Tick(1952, 3), canon_source=CanonSource())
        return {"trade_utilisation": world.state["econ_m"]["sector_month"]["sectors"]["trade_transport_tourism"]["utilisation"]}

    return w, perturb, measure, {"trade_utilisation": +1}
