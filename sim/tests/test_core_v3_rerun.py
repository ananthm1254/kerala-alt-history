"""V3-74/75: general elections in v3 and the 1961 steer on the recommended path (cut 1960-12)."""
from kerala_sim.core_v3 import rerun_1961 as R
from kerala_sim.core_v3 import steer_v3
from kerala_sim.core_v3.tick import build, load_state


def test_no_election_without_a_steer():
    sim = build(state=load_state("1960-12"), seed=1961, politics=True, legislature=True)
    before = dict(sim.politics.pw.members)
    sim.run(2)
    assert "elections" not in sim.state.hist and sim.politics.pw.members == before


def _election(seed):
    sim, _ = R.make(True, seed=seed)
    sim.step(); sim.step()
    return sim, sim.state.hist["elections"][0]


def test_election_is_keyed_and_forms_a_government():
    a, ea = _election(1961)
    b, eb = _election(1961)
    assert ea["seats"] == eb["seats"] and ea["label"] == "1961-02"
    assert sum(ea["seats"].values()) == ea["house"] == 160
    g = ea["government"]
    assert g["parties"] and (g["seats"] >= 81 or g["hung"])
    house = a.legislature.leg.house
    assert {mb.seat for mb in house.members} == set(a.politics.pw.members)          # the House follows the new members
    assert house.pm                                                                  # a Prime Minister carried or chosen


def test_steer_mapping_recommended_path():
    sim, rows = R.make(True)
    by = {r["id"]: r for r in rows}
    assert by["tax-households-live-1961-07"]["status"] == "dropped"
    assert by["ration-mode-1961-01"]["status"] == "mapped" and sim.levers.at("ration.cost_recovery", "1961-01") == 1
    assert by["land-reforms-1961"]["status"] == "applied" and by["elections.1961"]["status"] == "applied"
    st = steer_v3.load(1961)
    n = len(st["directives"]) + len(st["shocks"]) + len(st["cabinet"]) + len(st["elections"])
    assert len({r["id"] for r in rows if r["kind"] in ("directive", "shock", "cabinet", "election")}) == n
