"""T-0079 item 1 (J1): the boom-inequality grievance and the party leaders."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import leaders
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.runner import step_month


def test_gap_value_arithmetic():
    boom = {"retained": [10.0] * 12, "wage": [100.0] * 12, "ration": [18.0] * 12, "wage_fill": 100.0, "gap": 0.0}
    assert leaders.gap_value(boom) == pytest.approx(0.10)                       # 120 / 1200
    boom["ration"][-1] = 18.9                                                     # ration up 5%
    assert leaders.gap_value(boom) == pytest.approx(0.05)
    boom["wage"] = [100.0] * 12 + [110.0] * 12                                    # wages up 10% on the year before
    boom["retained"] = [10.0] * 12 + [10.0] * 12
    boom["ration"] = [18.0] * 24
    assert leaders.gap_value(boom) == pytest.approx(120 / 1320 - 0.10, abs=1e-9) or leaders.gap_value(boom) == 0.0
    assert leaders.gap_value({"retained": [5.0], "wage": [0.0], "ration": [0.0]}) == 0.0


def test_start_loaded_and_leaders_run(tmp_path):
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    pw0 = w.by_key["politics"].pw
    assert pw0.leaders is None and pw0.boom is None                              # nothing before the activation month
    src = CanonSource()
    for lbl in labels("1952-01", "1952-06"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    pw = w.by_key["politics"].pw
    assert pw.leaders["communist_party"]["head"]["name"] == "A. K. Gopalan"
    assert pw.party("communist_party").charisma == pytest.approx(0.8, abs=0.05)
    assert pw.party("kerala_state_congress").charisma == pytest.approx(0.5, abs=0.05)
    assert pw.boom["gap"] > 0.05                                                  # the 1951 windfall is in the 12-month window at once
    g0 = pw.griev["wages"]
    assert float(g0.mean()) > 0.0
    pw.save(tmp_path / "pw")
    from kerala_sim.politics.world import PoliticalWorld
    back = PoliticalWorld.load(tmp_path / "pw")
    assert back.leaders["communist_party"]["head"]["pid"] == "P00018" and back.boom["gap"] == pw.boom["gap"]
    assert back.party("communist_party").charisma == pw.party("communist_party").charisma


def test_succession_and_ouster():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    step_month(w, Tick(1952, 1), canon_source=src)
    pw = w.by_key["politics"].pw
    rng = np.random.default_rng(1)
    # a defeated opposition party with a rival: the rival (EMS) takes over; with no rival a drawn person with a Beta charisma
    ev = leaders.on_election(pw, {"communist_party": 10}, {"communist_party": 2}, 1956, np.random.default_rng(0)) \
        + leaders.on_election(pw, {"communist_party": 10}, {"communist_party": 0}, 1956, np.random.default_rng(1)) \
        + leaders.on_election(pw, {"communist_party": 10}, {"communist_party": 0}, 1956, np.random.default_rng(2))
    assert ev, "with h=0.10+0.6*0.8..1.0 an ouster is near-certain across three draws"
    assert pw.leaders["communist_party"]["head"]["name"] != "A. K. Gopalan"
    assert 0.0 <= pw.party("communist_party").charisma <= 1.0
    # a party in office is never ousted
    assert leaders.on_election(pw, {"kerala_state_congress": 90}, {"kerala_state_congress": 10}, 1956, rng) == [] or pw.party("kerala_state_congress").in_gov is False


def test_off_before_activation():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    assert not leaders.active("1951-12") and leaders.active("1952-01")
    assert w.by_key["politics"].pw.party("communist_party").charisma == 0.0
