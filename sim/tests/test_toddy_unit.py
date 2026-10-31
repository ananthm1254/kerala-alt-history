from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.runner import step_month


def test_toddy_unit_opens_in_1952():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    for lbl in labels("1952-01", "1952-03"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    lab = w.by_key["labour"]
    assert "toddy" in lab.units and "toddy" in lab.cfg["units"]
    assert 0.0 < lab.cfg["units"]["toddy"]["share"] <= 1.0
    assert "toddy" in w.get("labour.month", "labour")["wage_index"]
