from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.runner import step_month


def test_force_directive_adopts_entry():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    forced = []
    for lbl in labels("1952-01", "1952-08"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
        for c in (w.state.get("government", {}).get("choices") or []):
            if c.get("by", "").startswith("directive:"):
                forced.append((lbl, c["id"], c["by"], c["pass"]))
    assert ("1952-08", "transport.state_road_transport_corporation", "directive:d2-transport-corporation", "executive") in forced
    assert "planning.kerala_planning_board" in w.by_key["government"].in_force and "trade.kerala_export_promotion_board" in w.by_key["government"].in_force   # adopted by choice or by the pins of J3 and J4
    gov = w.by_key["government"]
    assert "transport.state_road_transport_corporation" in gov.in_force
