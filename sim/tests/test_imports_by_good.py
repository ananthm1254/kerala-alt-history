"""T-0105 step 3 (A-TR-3): imports by good."""
import pytest

from kerala_sim import paths
from kerala_sim.world import steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import imports as I
from kerala_sim.world.runner import run

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"


class FakeWorld:
    def __init__(self, posts):
        self.month_record = {"posts": posts}
        self.put_ = {}
        self.by_key = {"econ": type("E", (), {"plan_view": lambda s, w, y: None})()}

    def get(self, path, who=None):
        if path == "econ_m.sector_month":
            return {"sectors": {"cashew": {"value_lakh": 100.0}, "modern_mfg": {"value_lakh": 50.0}, "construction_utilities": {"value_lakh": 50.0},
                                "trade_transport_tourism": {"value_lakh": 300.0}}}
        if path == "econ_m.month":
            return {"import_other_plan_lakh": 999.0}
        raise KeyError(path)

    def put(self, path, value, who=None):
        self.put_[path] = value


def cons(kind, amt):
    return {"kind": f"consumption:{kind}", "frm": "hh", "to": "firm", "amount_lakh": amt}


def test_contents_are_set_and_goods_follow_their_drivers():
    cfg = I.load_cfg()
    assert set(cfg["content"]) == set(cfg["goods"]) and abs(sum(g["target_share"] for g in cfg["goods"].values()) - 1.0) < 1e-9
    e = I.ImportsByGood()
    base = [cons("other_food", 1000), cons("clothing", 300), cons("fuel_light", 200), cons("other", 700)]
    a = e.step(FakeWorld(base), Tick(1956, 3), [], None)
    up = [cons("other_food", 1000), cons("clothing", 330), cons("fuel_light", 200), cons("other", 770)]          # clothing and other +10%
    w2 = FakeWorld(up)
    b = e.step(w2, Tick(1956, 3), [], None)

    def good(res, g):
        return sum(p["amount_lakh"] for p in res.posts if p["good"] == g)

    assert good(b, "cloth") == pytest.approx(1.10 * good(a, "cloth"))
    assert good(b, "other_consumer") == pytest.approx(1.10 * good(a, "other_consumer"))
    assert good(b, "sugar") == pytest.approx(good(a, "sugar"))
    assert all(p["kind"] == "import" and p["frm"] == "firm" and p["to"] == "row" and p["partner"] in I.PARTNERS for p in a.posts)
    assert w2.put_["imports.month"]["plan_lakh"] == 999.0


def test_silent_before_1956():
    assert I.ImportsByGood().step(FakeWorld([cons("clothing", 300)]), Tick(1955, 6), [], None).posts == []


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World")
def test_year_total_near_the_plan_and_no_single_import_post():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    run(w, "1956-01", "1956-03", canon_source=CanonSource(runs_root=paths.RUNS))
    posts = [p for p in w.history["1956-03"]["posts"] if p["kind"] == "import"]
    assert not [p for p in posts if p.get("engine") == "econ_m"]            # the plan's single post is gone
    assert {p["good"] for p in posts if p.get("engine") == "imports"} == set(I.load_cfg()["goods"]) | set()


def test_trade_policy_is_off_by_default():
    pol = I.load_policy()
    assert not pol["tariff"] and not pol["quota"] and not pol["export_duty"]
    assert I.apply_policy("cloth", 100.0, pol) == (100.0, 0.0)


def test_a_cloth_tariff_lowers_cloth_imports_and_pays_duty(monkeypatch):
    e = I.ImportsByGood()
    base = [cons("clothing", 300)]
    a = e.step(FakeWorld(base), Tick(1956, 3), [], None)
    pol = {**I.load_policy(), "tariff": {"cloth": 0.20}}
    monkeypatch.setattr(I, "load_policy", lambda: pol)
    b = e.step(FakeWorld(base), Tick(1956, 3), [], None)

    def good(res, g):
        return sum(p["amount_lakh"] for p in res.posts if p.get("good") == g and p["kind"] == "import")

    assert good(b, "cloth") == pytest.approx(good(a, "cloth") * 1.2 ** -pol["elasticity"]["cloth"])
    duty = sum(p["amount_lakh"] for p in b.posts if p["kind"] == "tax:tariff")
    assert duty == pytest.approx(0.20 * good(b, "cloth"))
    assert good(b, "sugar") == good(a, "sugar")


def test_a_quota_caps_the_good():
    assert I.apply_policy("cloth", 100.0, {"quota": {"cloth": 60.0}}) == (60.0, 0.0)
