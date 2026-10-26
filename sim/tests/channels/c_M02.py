"""M02 money -> econ_m: from 1952-01 the lending rate (bank rate plus spread, held three months in money.credit.user_cost_lag3) is a demand
multiplier on the investment-intensive sectors (T-0056 item 3, A-BK-4). A dearer credit lowers construction_utilities' utilisation."""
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

    def dearer(w):
        credit = dict(w.state["money"]["credit"])
        credit["user_cost_lag3"] = 0.08                         # against 0.055 at the handover
        w.state["money"]["credit"] = credit

    def perturb(world):
        after_step(world, "money", dearer)                      # after money writes the channel, before econ_m reads it

    def measure(world):
        runner.step_month(world, Tick(1952, 3), canon_source=CanonSource())
        return {"construction_utilisation": world.state["econ_m"]["sector_month"]["sectors"]["construction_utilities"]["utilisation"]}

    return w, perturb, measure, {"construction_utilisation": -1}
