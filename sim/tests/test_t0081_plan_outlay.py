"""Tests for T-0081 Item 5: The plan's headline outlay (B4)."""
import pytest

from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.kits import plan as pk
from kerala_sim.world.runner import step_month


def test_plan_outlay_absent_before_1953_07():
    """outlay_lakh is absent on the plan object before 1953-07."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    gov = w.by_key["government"]

    for lbl in labels("1953-01", "1953-06"):
        y, m = int(lbl[:4]), int(lbl[5:])
        step_month(w, Tick(y, m), canon_source=src)

    assert gov.plan is not None
    assert "outlay_lakh" not in gov.plan
    assert "outlay_by_sector_lakh" not in gov.plan


def test_plan_outlay_present_from_1953_07():
    """outlay_lakh is present from 1953-07 and sums to the total."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    gov = w.by_key["government"]

    for lbl in labels("1953-01", "1953-07"):
        y, m = int(lbl[:4]), int(lbl[5:])
        step_month(w, Tick(y, m), canon_source=src)

    assert gov.plan is not None
    assert "outlay_lakh" in gov.plan
    assert gov.plan["outlay_lakh"] > 0.0
    assert "outlay_by_sector_lakh" in gov.plan

    by_sec = gov.plan["outlay_by_sector_lakh"]
    assert set(by_sec.keys()) == set(gov.plan["shares"].keys())
    assert sum(by_sec.values()) == pytest.approx(gov.plan["outlay_lakh"], abs=1e-2)

    # Check event emitted on bus
    events = [e for e in w.history["1953-07"].get("bus", []) if e.get("policy") == "plan:first"]
    assert len(events) >= 1
    ev = events[0]
    assert "headline public outlay Rs" in ev.get("text", "")
    assert f"Rs {gov.plan['outlay_lakh']} lakh" in ev.get("text", "")


def test_compute_outlay_pure_function():
    """Pure function in kits/plan.py computes 5-year public outlay and sector split."""
    heads = {
        "schools and the university": 400.0,
        "institutions (health, research, KIRI)": 100.0,
        "public works": 300.0,
        "food department (handling loss)": 200.0,
        "general administration and police": 1500.0,  # not in plan sector heads
    }
    shares = {"social": 0.40, "industry": 0.30, "works": 0.30}
    # Plan heads sum = 400 + 100 + 300 + 200 = 1000. Dev spending = 200. Base = 1200.
    # 5-year factor at 4% = 5.41632256 -> 1200 * 5.41632256 = 6499.59
    tot, split = pk.compute_outlay(heads, dev_spending_lakh=200.0, shares=shares)
    assert tot == pytest.approx(6499.59, abs=0.05)
    assert sum(split.values()) == pytest.approx(tot, abs=1e-5)
    assert split["social"] == pytest.approx(tot * 0.40, abs=0.05)
    assert split["industry"] == pytest.approx(tot * 0.30, abs=0.05)
    assert split["works"] == pytest.approx(tot * 0.30, abs=0.05)


def test_plan_outlay_recomputed_at_1956_review():
    """At 1956 review, outlay_lakh is recomputed and continues to sum to total."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    gov = w.by_key["government"]

    for lbl in labels("1953-01", "1956-07"):
        y, m = int(lbl[:4]), int(lbl[5:])
        step_month(w, Tick(y, m), canon_source=src)
        if w.halt:
            if str(w.halt.get("reason", "")).startswith("general election held"):
                w.halt = None
            else:
                pytest.fail(f"Unexpected halt at {lbl}: {w.halt}")

    assert gov.plan["reviewed"] == "1956-07"
    assert "outlay_lakh" in gov.plan
    assert "outlay_by_sector_lakh" in gov.plan
    by_sec = gov.plan["outlay_by_sector_lakh"]
    assert sum(by_sec.values()) == pytest.approx(gov.plan["outlay_lakh"], abs=1e-2)
