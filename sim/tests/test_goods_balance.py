"""T-0105 step 4: the commodity balances live in the monthly accounts."""
import pytest

from kerala_sim import paths
from kerala_sim.world import balances, steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.runner import run

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"


def test_live_goods_from_synthetic_posts():
    posts = [{"kind": "export", "good": "rubber", "partner": "india", "amount_lakh": 90.0},
             {"kind": "export", "good": "rubber", "partner": "rest_of_world", "amount_lakh": 10.0},
             {"kind": "import", "good": "cloth", "partner": "india", "amount_lakh": 40.0},
             {"kind": "import", "good": "rice", "partner": "india", "amount_lakh": 30.0},
             {"kind": "import", "frm": "firm", "to": "row", "amount_lakh": 5.0}]            # no good: ignored
    food = {"harvest_t": 100.0, "losses_t": 5.0, "imports_t": 10.0, "consumption_t": 90.0, "clamped_t": 0.0, "stock_t": 15.0}
    r = balances.live_goods(posts, {"agriculture.food": food, "plantations.output": {"tonnes": {"rubber": 1800.0}}})
    g = r["goods"]
    assert g["rubber"]["exports"] == 100.0 and g["rubber"]["output_t"] == 1800.0 and not g["rubber"]["complete"]
    assert g["cloth"]["imports"] == 40.0 and g["cloth"]["home_use"] == 40.0 and g["cloth"]["complete"]
    assert g["rice"]["complete"] and g["rice"]["tonnes"]["imports"] == 10.0
    assert r["by_partner"]["exports"] == {"india": 90.0, "rest_of_world": 10.0}
    assert r["by_partner"]["imports"] == {"india": 70.0}


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World")
def test_accounts_publish_the_payments_by_good_and_partner():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    run(w, "1956-01", "1956-02", canon_source=CanonSource(runs_root=paths.RUNS))
    ext = w.get("accounts.month", "econ")["external"]
    assert abs(sum(ext["exports_by_good"].values()) - ext["exports"]) < 1e-6
    assert abs(sum(ext["imports_by_partner"].values()) - ext["imports"]) < 1e-6 + 0.01 * ext["imports"]       # the monetary leak has no good
    assert "cloth" in ext["imports_by_good"] and "rubber" in ext["exports_by_good"]
    gb = w.get("accounts.month", "econ")["goods_balance"]
    assert gb["cloth"]["complete"] and gb["rice"]["complete"] and not gb["rubber"]["complete"]
