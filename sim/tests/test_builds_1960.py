"""Functional tests for the builds before 1960 (collab/BUILDS-BEFORE-1960.md, skill year-builds): each lever, pin or halt form must reach
the World, not only validate. One shared run (1960-01..1960-07 from the approved end-1959 World, about a minute) carries every directive;
each test reads the channels it recorded."""
import copy

import pytest

from conftest import shared_once

START = "world-1959-01_1959-12-steer-s1959/world_approved"
END = "1960-07"

# every build's directive goes here; a test names the one it checks
DIRECTIVES = [
    # A2: the ration offset switched off from July, so June shows the offset and July the bare repricing
    {"id": "T-A2-off", "set_param": "food.ration.offset_anchor", "value": 0.0, "from": "1960-07", "reason": "test A2 off arm"},
]

CHANNELS = ("agriculture.ration",)


def _compute():
    from kerala_sim import paths
    from kerala_sim.world import steer as S
    from kerala_sim.world.runner import run, CanonSource
    from kerala_sim.world.contract import labels
    st = S.validate({"year": 1960, "seeds": {"canon": 1960}, "start_from": str(paths.RUNS / START), "reseed": True,
                     "clear_halt": True, "autonomy": {"autonomous": True}, "directives": copy.deepcopy(DIRECTIVES)})
    w = S.load_world(st)
    w.steer = st
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = False
    out = {}
    for lbl in labels("1960-01", END):
        run(w, lbl, lbl, canon_source=CanonSource())
        rec = {}
        for c in CHANNELS:
            try:
                rec[c] = copy.deepcopy(w.get(c, "test"))
            except Exception:
                rec[c] = None
        out[lbl] = rec
    return out


@pytest.fixture(scope="module")
def run1960():
    return shared_once("builds_1960_run", _compute)


@pytest.mark.xdist_group("builds1960")
def test_a2_ration_cut_acts_as_offset_to_repricing(run1960):
    """A2 (A-RT9c): from 1960-01 the issue price is the January cost-recovery price plus (lever 18.32 - anchor 20.32) = -Rs 2 a maund;
    with the anchor at 0 (July) the bare repricing returns."""
    from kerala_sim.world.kits import ration as rt
    from kerala_sim.world.engines.agriculture import landed_cost_lakh_per_tonne, rt_cfg
    jan_cost = rt.start_issue_price(landed_cost_lakh_per_tonne("1960-01") * 1e5, rt_cfg())
    for lbl in ("1960-01", "1960-06"):
        r = run1960[lbl]["agriculture.ration"]
        assert r["issue_price"] == pytest.approx(jan_cost - 2.0, abs=0.01)
        assert r["subsidy_lakh"] > 0
    assert run1960["1960-07"]["agriculture.ration"]["issue_price"] == pytest.approx(jan_cost, abs=0.01)
