"""T-0079 items 3 and 4 (J3 the planning board and plan, J4 export promotion)."""
import pytest

from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.kits import export_promo as xp
from kerala_sim.world.kits import plan as pk
from kerala_sim.world.runner import step_month


def test_plan_draft_review_pull():
    sal = {"jobs": 0.1, "caste": 0.1, "language": 0.1, "wages": 0.1, "land": 0.1, "prices": 0.1}
    flat = pk.draft(sal)
    assert flat == pytest.approx({"social": 0.30, "industry": 0.30, "works": 0.40}, abs=1e-6)       # the Development Fund's 30/30/40 frame
    tilted = pk.draft({**sal, "land": 0.4, "prices": 0.4})
    assert tilted["works"] > 0.40 and abs(sum(tilted.values()) - 1) < 1e-5
    plan = {"shares": flat}
    heads = {"schools and the university": 100.0, "public works": 100.0, "institutions (health, research, KIRI)": 0.0}
    pr = pk.pull_priority({}, heads, plan)
    assert pr["public works"] > pr["schools and the university"] or pr["public works"] == pytest.approx(pr["schools and the university"], rel=0.5)
    assert pk.departure({"schools and the university": 30.0, "public works": 40.0}, plan) == pytest.approx(0.0, abs=1e-9)   # social 3/7, works 4/7 = plan renormalised
    assert pk.departure({"schools and the university": 100.0, "public works": 0.0}, plan) > 0.4
    assert pk.fulfilment(0.0) == 1.0 and pk.fulfilment(0.5) == 0.0
    rev = pk.review({"shares": flat}, {**sal, "land": 0.4, "prices": 0.4})
    assert flat["works"] < rev["works"] < tilted["works"]
    assert pk.approval_term(None) == 0.0 and pk.approval_term({"fulfilment": 1.0, "departure": 0.0}) > 0


def test_export_stock_builds_decays_and_saturates():
    s = 0.0
    for _ in range(36):
        s = xp.step(s, xp.monthly_spend())
    assert 0 < xp.effect(s) < 1
    m = xp.multipliers(s)
    assert m["mult"]["coconut_coir"] > m["mult"]["plantations"] > 1.0              # larger for processed goods
    assert m["premium"]["tea"] > 0
    s2 = s
    for _ in range(48):
        s2 = xp.step(s2, 0.0)
    assert s2 == pytest.approx(s / 2, rel=1e-6)                                    # the half-life
    assert xp.multipliers(0.0)["mult"]["cashew"] == 1.0


def test_boards_pinned_and_working_in_the_world():
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    gov = w.by_key["government"]
    for lbl in labels("1952-01", "1952-09"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    assert "planning.kerala_planning_board" in gov.in_force and "trade.kerala_export_promotion_board" in gov.in_force
    assert gov.plan is not None and gov.plan["drafted"] == "1952-07"                    # the first budget after the board
    assert abs(sum(gov.plan["shares"].values()) - 1.0) < 1e-6 and gov.plan["fulfilment"] is not None
    com = w.by_key["commodities"]
    assert com.promo_on and com.promo_stock > 0
    promo = w.get("commodities.export_promotion", "commodities")
    assert promo["spend_lakh"] == pytest.approx(20 / 12, abs=1e-3) and promo["mult"]["coconut_coir"] > 1.0
    dev = w.by_key["development"]
    assert dev.history["1952-09"]["spent_lakh"]["industry_jv"] >= 0
