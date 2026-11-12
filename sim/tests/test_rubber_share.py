"""T-0108 step 1 (A-TR-7): rubber's share of the plantations sector from 1956, so its export value is near the real share of income."""
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.econ import prices
from kerala_sim.world import balances, steer as S
from kerala_sim.world import runner as R
from kerala_sim.world.canon import CanonSource

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"


def _par():
    return yaml.safe_load((paths.SIM / "params" / "econ_external.yaml").read_text(encoding="utf-8"))


def test_late_sector_share_leaves_1955_alone_and_cuts_rubber_from_1956():
    par = _par()
    late = par["late"]["rubber"]
    assert late["from"] == 1956 and 0.05 <= late["sector_share"] <= 0.15 < par["commodities"]["rubber"]["sector_share"]
    line = balances.load_spec()["_lines"]["rubber"]
    assert balances._weight(line, 1955) == pytest.approx(0.30 * 0.15)            # the approved years: sector_share 0.30, export_share 0.15
    assert balances._weight(line, 1956) == pytest.approx(late["sector_share"] * late["export_share"])
    assert prices.world_exposure(par, 1955) == prices.world_exposure(par)
    assert prices.world_exposure(par, 1956)["plantations"] != prices.world_exposure(par, 1955)["plantations"]


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World")
def test_1956_rubber_exports_are_a_real_share_of_gdp():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    rub, tot = [], []
    orig = R.step_month

    def step(world, tick, *a, **k):
        rec = orig(world, tick, *a, **k)
        ex = world.state["accounts"]["month"]["external"]
        rub.append(ex["exports_by_good"].get("rubber", 0.0))
        tot.append(ex["exports"])
        return rec

    R.step_month = step
    try:
        R.run(w, S.first_label(w), "1956-12", canon_source=CanonSource(runs_root=paths.RUNS))
    finally:
        R.step_month = orig
    gdp = float(w.state["econ"]["year"]["gdp_crore"]) * 100.0                      # lakh
    assert len(rub) == 12
    assert 1.2 <= sum(rub) / gdp * 100 <= 2.5                                      # real: about 1.8 per cent of state income
    assert sum(tot) / gdp * 100 > 15                                               # total exports: see the T-0108 report for the 22-30% band
