"""M04 ledger -> money/government: from 1952-01 the RBK sheet puts the reserves over the last three months' imports; under 1.5 months it raises
a `reserve_crisis` proposal, never canon (T-0056 item 5, A-EC31 monthly). Cutting the reserves in the ledger raises the proposals of the month."""
from kerala_sim.world import runner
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

    def perturb(world):
        bal = world.by_key["ledger"].ledger._balances
        bal["rbk"]["main"]["reserves"] = 100.0                      # about a week of imports; the rest of the world's side moves with it (I-2)
        bal["row"]["main"]["reserves"] = 100.0

    def measure(world):
        rec = runner.step_month(world, Tick(1952, 3), canon_source=CanonSource())
        return {"reserve_crisis_proposals": float(sum(1 for p in world.history["1952-03"]["proposals"] if p.get("kind") == "reserve_crisis"))}

    return w, perturb, measure, {"reserve_crisis_proposals": +1}
