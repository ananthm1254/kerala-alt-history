"""Domain 3a: the House follows politics_core after an election; the wrapped government agent proposes bills and executive actions."""
import pytest

from kerala_sim.core_v3.tick import build


def seats_by_party(members):
    out = {}
    for mb in members:
        out[mb.party] = out.get(mb.party, 0) + 1
    return out


def test_house_resyncs_after_a_forced_election():
    sim = build(politics=True, legislature=True)
    sim.run(3)
    pw = sim.politics.pw
    pw.run_election(1962, sim.rng("election"))                      # a forced general election
    pol = {}
    for v in pw.members.values():
        pol[v["party"]] = pol.get(v["party"], 0) + 1
    sim.step()                                                      # the next month: the House is rebuilt from politics_core's members
    assert sim.legislature.house_syncs >= 1
    house = {mb.seat: (mb.pid, mb.party) for mb in sim.legislature.leg.house.members}
    assert house == {sd: (v["pid"], v.get("party")) for sd, v in pw.members.items()}
    assert seats_by_party(sim.legislature.leg.house.members) == {k: v for k, v in pol.items() if v}


@pytest.fixture(scope="module")
def gov_run():
    sim = build(politics=True, legislature=True, government=True)
    h = sim.run(30)
    return sim, h


def test_agent_proposes_a_bill_within_a_year(gov_run):
    sim, _ = gov_run
    bills = [p for p in sim.government.proposed if p["label"] < "1963-01"]
    assert bills and sim.state.hist["leg_status"]


def test_agent_executive_actions_reach_levers(gov_run):
    sim, _ = gov_run
    assert sim.government.adopted
    rec = [r for r in sim.legislature.register if r["by"].startswith("policy:")]
    assert rec and any(f["state"] == "applied" for r in rec for f in r["effects"])


def test_government_determinism():
    a = build(politics=True, legislature=True, government=True).run(14)
    b = build(politics=True, legislature=True, government=True).run(14)
    assert [r["gdp"] for r in a] == [r["gdp"] for r in b] and [r["cpi"] for r in a] == [r["cpi"] for r in b]
