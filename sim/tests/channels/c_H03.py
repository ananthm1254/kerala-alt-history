"""H03 demography (population by age) -> econ's labour supply: from 1952-01 econ's population, working-age share and literacy
come from demography (T-0051 item 7, A-EC43b). The January plan reads demography's December population, so a bigger
population raises econ's population and, through the labour force, the output econ_m spreads over the year.
This row's state is the approved end-1951 World, not the 1951 replay of _common.world_before."""
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

MONTH = "1952-01"


def build(tmp_path):
    w0 = make_world(seed=1952)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, 1952
    w.streams, w.halt, w.run_id = Streams(1952), None, "world-run"

    def perturb(world):
        dem = world.by_key["demography"]
        dem._setup_state(world, Tick(1952, 1))         # the January anchor, built where the plan will read it
        dem.core.N = dem.core.N * 1.10                 # ten percent more people at 1 January 1952

    def measure(world):
        runner.step_month(world, Tick(1952, 1), canon_source=CanonSource())
        lab = world.state["econ"]["check"]["labour"]
        return {"econ_pop_thousand": lab["pop_thousand"],
                "econ_m_output_value_crore": world.state["econ_m"]["month"]["output_value_crore"]}

    return w, perturb, measure, {"econ_pop_thousand": +1, "econ_m_output_value_crore": +1}
