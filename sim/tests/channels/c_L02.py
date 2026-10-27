"""L02 labour -> prices: wage settlements raise unit labour costs and non-traded prices (T-0057, A-LB-10). A real-wage gap of +10% in transport and public
services published in June raises the non-traded prices and the CPI money computes in July."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from _common import after_step
from _plant import world_before_june


def build(tmp_path):
    w = world_before_june()

    def raise_gap(world):
        m = dict(world.state["labour"]["month"])
        gap = dict(m["real_wage_gap"])
        for s in ("trade_transport_tourism", "public_admin_edu_health"):
            gap[s] = gap[s] * 1.10
        m["real_wage_gap"] = gap
        world.state["labour"]["month"] = m

    def perturb(world):
        after_step(world, "labour", raise_gap)

    def measure(world):
        runner.step_month(world, Tick(1952, 6), canon_source=CanonSource())
        runner.step_month(world, Tick(1952, 7), canon_source=CanonSource())
        return {"cpi_kerala": world.state["money"]["month"]["cpi_kerala"]}

    return w, perturb, measure, {"cpi_kerala": +1}
