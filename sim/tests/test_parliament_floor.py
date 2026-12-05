"""D29 (P2 of D27): the user in the House (legislature/floor.py and the Legislature's floor hooks)."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.legislature.engine import Legislature
from kerala_sim.legislature.floor import Floor, validate
from kerala_sim.world.steer import SteerError
from kerala_sim.world import steer as S

STATE = paths.RUNS / "world-1958-01_1958-12-steer-s1958" / "world_approved" / "legislature" / "legislature_state.json"
pytestmark = pytest.mark.skipif(not STATE.is_file(), reason="approved 1958 World not present")

LEADER = {"as": "leader_of_house", "from": "1959-01"}


def _run(block=None, months=((1959, 2), (1959, 3)), autonomous=False, seed=7):
    leg = Legislature.load(STATE)
    rng = np.random.default_rng(seed)
    out = []
    for when in months:
        leg._floor = Floor(block, autonomous=autonomous) if block is not None else None
        r = leg.step(when, rng, [])
        out.append(r)
        if leg._floor_halt:
            break
    return leg, out


def _events(out):
    return [(e.get("iso"), e.get("text")) for r in out for e in r["events"]]


def _acc(**kw):
    return {"role": LEADER, "sessions": {"1959-spring": {"accepted": True, **kw}}}


@pytest.fixture(scope="module")
def base():
    return _run(None)


def test_no_block_and_no_role_replay(base):
    leg, out = _run({"sessions": {}})
    assert _events(out) == _events(base[1])
    assert leg.to_dict() == base[0].to_dict()


def test_session_halt_at_opening(base):
    leg, out = _run({"role": LEADER})
    h = leg._floor_halt
    assert h and h["kind"] == "session" and h["sid"] == "1959-spring"
    assert h["brief"]["office_holder"] and h["brief"]["order_paper"]
    assert leg.session["i"] == 0                          # the House has not sat
    assert "floor_log" not in leg.to_dict()


def test_accepted_session_replays_base(base):
    leg, out = _run(_acc())
    assert leg._floor_halt is None
    assert _events(out) == _events(base[1])


def test_halt_sessions_budget_only(base):
    """User 2026-11-22: halt only at the budget session; the spring session runs on exactly as if accepted."""
    leg, out = _run({"role": LEADER, "halt_sessions": ["budget"]})
    assert leg._floor_halt is None
    assert _events(out) == _events(base[1])
    fl = Floor({"role": LEADER, "halt_sessions": ["budget"]})
    assert fl.halts_at("1962-budget") and not fl.halts_at("1962-winter") and fl.halts_at("1962-special-4")
    assert validate({"role": LEADER, "halt_sessions": ["budget"]}) == [] and validate({"halt_sessions": ["june"]})


def test_autonomous_never_halts(base):
    leg, out = _run({"role": LEADER, "sessions": {"1959-spring": {"marks": [{"bill": "x", "stage": "third"}]}}}, autonomous=True)
    assert leg._floor_halt is None
    assert _events(out) == _events(base[1])


def _introduced(leg):
    """Government bills the session introduces (the routine bills are made at the opening, before any floor directive acts)."""
    return {k: b.introduced_iso for k, b in leg.bills.items() if b.is_gov() and b.introduced_iso and b.introduced_iso >= "1959-02"}


def test_order_puts_bill_first(base):
    intro = _introduced(base[0])
    assert len(intro) >= 2
    last = max(intro, key=lambda k: (intro[k], base[0].order.index(k)))
    leg, _ = _run(_acc(order=[last]))
    new = _introduced(leg)
    assert new[last] == min(new.values())


def test_defer_and_withdraw(base):
    intro = sorted(_introduced(base[0]))
    a, b = intro[0], intro[1]
    leg, out = _run(_acc(defer=[a], withdraw=[b]))
    assert leg.bills[a].status == "open" and not leg.bills[a].introduced_iso
    assert leg.bills[b].status == "withdrawn"
    assert any("withdrawn by the Leader of the House" in t for _, t in _events(out))


def test_mark_halts_then_decisions(base):
    k = sorted(_introduced(base[0]))[0]
    mark = {"marks": [{"bill": k, "stage": "introduce"}]}
    leg, _ = _run(_acc(**mark))
    h = leg._floor_halt
    assert h and h["kind"] == "mark" and h["bill"] == k and h["stage"] == "introduce"
    assert set(h["brief"]["seats_on_line"]) == {"aye", "no"}
    # proceed: the same history as no mark
    leg, out = _run(_acc(**mark, decisions={f"{k}:introduce": "proceed"}))
    assert leg._floor_halt is None and _events(out) == _events(base[1])
    assert leg.floor_log[0]["decision"] == "proceed"
    # withdraw
    leg, _ = _run(_acc(**mark, decisions={f"{k}:introduce": "withdraw"}))
    assert leg.bills[k].status == "withdrawn"
    # defer: not introduced this session
    leg, _ = _run(_acc(**mark, decisions={f"{k}:introduce": "defer"}))
    assert leg.bills[k].status == "open" and leg.bills[k].stage == "agenda"
    # concede
    c0 = base[0].bills[k].controversy
    leg, _ = _run(_acc(**mark, decisions={f"{k}:introduce": "concede"}))
    assert leg.bills[k].controversy == pytest.approx(max(0.0, c0 - 0.15))
    assert leg.bills[k].dilution >= 0.1 - 1e-9


def test_minister_reach(base):
    k = sorted(_introduced(base[0]))[0]
    sponsor = base[0].bills[k].sponsor
    other = next(m for m in base[0].house.members if m.minister and m.name != sponsor)
    blk = {"role": {"as": "minister", "portfolio": other.minister}, "sessions": {"1959-spring": {"accepted": True, "withdraw": [k]}}}
    leg, _ = _run(blk)
    assert leg.bills[k].status != "withdrawn"             # not this minister's bill
    own = next(m for m in base[0].house.members if m.name == sponsor and m.minister)
    blk["role"] = {"as": "minister", "portfolio": own.minister}
    leg, _ = _run(blk)
    assert leg.bills[k].status == "withdrawn"


def test_leader_adds_sittings(base):
    leg, out = _run(_acc(sittings_add=3))
    n0 = len(base[0].sessions[-1]["dates"]) if base[0].session is None else len(base[0].session["dates"])
    s = leg.sessions[-1] if leg.session is None else leg.session
    assert len(s["dates"]) > n0
    assert any("more day" in t for _, t in _events(out))


def test_speaker_admits_all_adjournments(base):
    blk = {"role": {"as": "speaker", "from": "1959-01"}, "sessions": {"1959-spring": {"accepted": True, "speaker": {"adjournment_admit": 1.0}}}}
    leg, _ = _run(blk)
    st = (leg.sessions[-1] if leg.session is None else leg.session)["stats"]
    assert st["adj_notices"] > 0 and st["adj_admitted"] == st["adj_notices"]


def test_casting_vote():
    leg = Legislature.load(STATE)
    leg.session = {"id": "1959-spring", "dates": ["1959-02-02"], "year": 1959}
    leg._floor = Floor({"role": {"as": "speaker", "from": "1959-01"}, "sessions": {"1959-spring": {"speaker": {"casting": "for"}}}})
    d = {"casting_vote": True, "carried": False}
    leg._floor_casting(d)
    assert d["carried"] and d["casting_for"]
    leg._floor = Floor({"role": {"as": "speaker", "from": "1959-01"}})
    d = {"casting_vote": True, "carried": False}
    leg._floor_casting(d)
    assert not d["carried"]


def test_sitting_halts():
    leg, _ = _run(_acc(halt="sittings"))
    assert leg._floor_halt["kind"] == "sitting" and leg._floor_halt["sitting"] == 1
    leg, _ = _run(_acc(halt="sittings", sittings={"1": {}, "2": {}}))
    assert leg._floor_halt["sitting"] == 3


def test_select_committee_forced(base):
    k = sorted(_introduced(base[0]))[0]
    leg, _ = _run(_acc(select_committee={k: True}))
    assert leg.bills[k].select_committee


def test_validate():
    assert validate({"role": LEADER, "sessions": {"1959-spring": {"accepted": True, "order": ["a"]}}}) == []
    assert validate({"role": {"as": "king"}})
    assert validate({"role": {"as": "minister"}})                       # no portfolio
    assert validate({"sessions": {"x": {"halt": "always"}}})
    assert validate({"sessions": {"x": {"marks": [{"bill": "a", "stage": "fourth"}]}}})
    assert validate({"sessions": {"x": {"decisions": {"a:third": "maybe"}}}})
    assert validate({"sessions": {"x": {"speaker": {"casting": "sideways"}}}})
    good = {"year": 1959, "seeds": {"canon": 1}, "parliament": {"role": LEADER}}
    assert S.validate(good)
    with pytest.raises(SteerError):
        S.validate({**good, "parliament": {"role": {"as": "king"}}})
