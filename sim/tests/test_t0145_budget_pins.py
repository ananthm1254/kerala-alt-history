"""T-0145 (A-J3p): the steering file's budget-head pins and the user's decision on a drawn Soviet offer, ported from branch
adv/1959-spending for the 1959 pilot (2026-11-20). T-0144's Plan release was not ported: the D21 Annual Plan does that job here."""
import pytest

from kerala_sim.world import steer as S


def test_budget_pins_are_validated():
    base = {"year": 1959, "status": "approved", "seeds": {"canon": 1, "ensemble": 2}}
    S.validate({**base, "budget": [{"id": "p1", "head": "schools and the university", "from": "1959-07", "add": 100}]})
    S.validate({**base, "budget": [{"id": "p2", "head": "public works", "from": "1959-07", "growth": 0.2, "note": "x"}]})
    for bad in ({"set": 1, "add": 2}, {}, {"set": "a"}, {"from": "1959-7"}, {"bogus": 1}):
        b = {"id": "p", "head": "public works", "from": "1959-07", "set": 5}
        if not bad.get("set") and "set" not in bad and bad != {"from": "1959-7"} and bad != {"bogus": 1}:
            b.pop("set")
        b.update(bad)
        with pytest.raises(S.SteerError):
            S.validate({**base, "budget": [b]})


def test_the_soviet_steer_entry_is_validated():
    base = {"year": 1959, "status": "approved", "seeds": {"canon": 1, "ensemble": 2}}     # stands alone: no year's steering file
    S.validate({**base, "soviet": [{"id": "x", "label": "1959-05", "decision": "signed", "credit_lakh": 248}]})
    for bad in ({"id": "x", "label": "1959-05", "decision": "maybe"}, {"id": "x", "label": "1959-05", "decision": "signed"}):
        d = dict(base); d["soviet"] = [bad]
        with pytest.raises(S.SteerError):
            S.validate(d)
