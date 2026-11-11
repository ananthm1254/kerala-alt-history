"""T-0105 step 1 (A-TR-1): exports by commodity and partner, one source."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.econ.state import COMMODITIES
from kerala_sim.world import drivers, steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.econ_m import EconMonthly
from kerala_sim.world.runner import run

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"


class FakeWorld:
    def __init__(self, prices, out=None, index=1.0):
        self.d = {"drivers.month": {"prices": prices}}
        if out is not None:
            self.d["plantations.output"] = out
            self.d["plantations.index"] = {"plantations": index}

    def get(self, path, who=None):
        if path not in self.d:
            raise KeyError(path)
        return self.d[path]


def ref_prices(year):
    return {k: float(np.mean([drivers.month(f"{year}-{m:02d}")["prices"][k] for m in range(1, 13)])) for k in ("rubber", "tea", "coffee", "pepper", "coconut_oil")}


def test_factors_are_one_at_the_plans_price_and_follow_a_price_rise():
    e = EconMonthly()
    ref = ref_prices(1956)
    f, _ = e._export_factor(FakeWorld(dict(ref)), Tick(1956, 3))
    assert np.allclose(f, 1.0)
    up = dict(ref, rubber=ref["rubber"] * 1.10)
    f, d = e._export_factor(FakeWorld(up), Tick(1956, 3))
    assert f[COMMODITIES.index("rubber")] == pytest.approx(1.10)
    assert all(f[i] == pytest.approx(1.0) for i, g in enumerate(COMMODITIES) if g != "rubber")


def test_volume_factor_divides_out_the_sector_index():
    e = EconMonthly()
    ref = ref_prices(1956)
    out = {"tonnes": {"rubber": 1100.0, "tea": 1000.0, "coffee": 100.0}, "base_tonnes": {"rubber": 1000.0, "tea": 1000.0, "coffee": 100.0}}
    f, _ = e._export_factor(FakeWorld(dict(ref), out, index=1.05), Tick(1956, 3))
    assert f[COMMODITIES.index("rubber")] == pytest.approx(1.10 / 1.05)
    assert f[COMMODITIES.index("tea")] == pytest.approx(1.0 / 1.05)


def test_no_factor_before_1956():
    assert EconMonthly()._export_factor(FakeWorld(ref_prices(1955)), Tick(1955, 3)) == (None, None)


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World")
def test_posts_by_good_and_partner_and_published_total():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    run(w, "1956-01", "1956-02", canon_source=CanonSource(runs_root=paths.RUNS))
    posts = [p for p in w.history["1956-02"]["posts"] if p["kind"] == "export"]
    assert posts and all(p.get("good") in COMMODITIES and p.get("partner") for p in posts)
    t = w.get("econ_m.exports", "econ")
    assert sum(p["amount_lakh"] for p in posts) == pytest.approx(t["total_lakh"], rel=1e-6)
    com = w.get("commodities.month", "econ")["export_value_lakh"]
    assert com["rubber"] == pytest.approx(w.history["1956-02"]["posts"] and t["lines"]["rubber"]["lakh"], rel=0.15)     # last month's line at this month's price


def test_partner_rows_follow_the_port_tables_from_1956():
    from kerala_sim.econ import external
    cal = external.calibrate("sovereign")
    p55, p56 = external.partners_for(cal, 1955), external.partners_for(cal, 1956)
    i = {g: COMMODITIES.index(g) for g in ("coconut_oil", "copra", "pepper", "coconut_other", "rubber")}
    assert p56[i["coconut_oil"]][0] >= 0.95 and p56[i["copra"]][0] >= 0.95 and p56[i["coconut_other"]][0] >= 0.95
    assert p56[i["pepper"]][0] == pytest.approx(0.33)
    assert p55[i["coconut_oil"]][0] == pytest.approx(0.70) and p55[i["pepper"]][0] == pytest.approx(0.20)       # 1955 unchanged


def test_rice_import_split_from_1956():
    from kerala_sim.world.engines.agriculture import rice_import_posts
    old = rice_import_posts("1955-06", 100.0)
    assert old == [{"kind": "import", "frm": "gov", "to": "row", "amount_lakh": 100.0}]
    new = rice_import_posts("1956-06", 100.0)
    assert sum(p["amount_lakh"] for p in new) == pytest.approx(100.0)
    assert {(p["frm"], p["partner"]) for p in new} == {("gov", "rest_of_world"), ("firm", "india")}
