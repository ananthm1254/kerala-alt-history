"""V3-275 (Neon G5): extra aid as grant plus concessional credit, and the July tax step counting it as financing (aid.extra.on, fiscal.aid_in_gap.on)."""
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build

pytestmark = pytest.mark.xdist_group("aid_extra")


def lv(**kw):
    v = Levers.load()
    for k, val in kw.items():
        t = v.t[k.replace("__", ".")]
        t["changes"] = []
        t["value"] = val
    return v


def run(n, **kw):
    sim = build(seed=1962, levers=lv(**kw))
    rows = [sim.step() for _ in range(n)]
    return sim, rows


def test_no_extra_aid_no_trace():
    """With aid.scale at 1 the two switches change nothing (24 months, ==)."""
    _, a = run(24, aid__scale=1.0)
    _, b = run(24, aid__scale=1.0, aid__extra__on=0, fiscal__aid_in_gap__on=0)
    assert [(r["gdp"], r["cpi"], r["cover"]) for r in a] == [(r["gdp"], r["cpi"], r["cover"]) for r in b]


def test_extra_aid_is_grant_and_soft_credit():
    """Aid x2: 70% posted as a grant, the rest a tranche with 10 years' grace; less external debt and lower redemptions than with all-generic debt."""
    s1, r1 = run(36, aid__scale=2.0, plan__target_gdp=0.05)
    s0, r0 = run(36, aid__scale=2.0, plan__target_gdp=0.05, aid__extra__on=0)
    assert s1.m["aid_grant"] > 0.0
    aid_tr = [t for t in s1.state.hist["tr"] if t["kind"] == "aid"]
    assert len(aid_tr) == 36 and all(t["out"] == t["amt"] for t in aid_tr)            # inside the grace period nothing is repaid
    assert s1.m["red_ext_now"] < s0.m["red_ext_now"]                                    # less debt to redeem
    assert -s1.ledger.p("gov", "gov_debt_ext") < -s0.ledger.p("gov", "gov_debt_ext")


def test_aid_does_not_raise_the_july_tax_step():
    """With the gap counting external financing, aid x2 on a 5% Plan raises taxes less by 1964 than with the old gap."""
    s1, _ = run(31, aid__scale=2.0, plan__target_gdp=0.05)
    s0, _ = run(31, aid__scale=2.0, plan__target_gdp=0.05, fiscal__aid_in_gap__on=0)
    assert s1.state.hist["tax_mult"] < s0.state.hist["tax_mult"]
