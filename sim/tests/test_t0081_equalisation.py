"""Tests for T-0081 Item 4: Food price-equalisation account (C2)."""
import pytest

from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.kits import deficit as dk
from kerala_sim.world.kits import ration as rt
from kerala_sim.world.runner import step_month


def test_equalisation_kit_step_logic():
    """Unit test for kits/ration.py and kits/deficit.py equalisation logic."""
    # 1. Falling world price / margin builds account
    net_sub, drawn, bal = rt.equalisation_step(balance=0.0, subsidy_lakh=0.0, margin_lakh=120.0)
    assert net_sub == 0.0
    assert drawn == 0.0
    assert bal == 120.0

    # 2. Further margin increases account
    net_sub, drawn, bal = rt.equalisation_step(balance=bal, subsidy_lakh=0.0, margin_lakh=80.0)
    assert net_sub == 0.0
    assert drawn == 0.0
    assert bal == 200.0

    # 3. Rising price draws down account before deficit (subsidy < balance)
    net_sub, drawn, bal = rt.equalisation_step(balance=bal, subsidy_lakh=75.0, margin_lakh=0.0)
    assert drawn == 75.0
    assert net_sub == 0.0
    assert bal == 125.0

    # 4. Rising price draws down account before deficit (subsidy > balance)
    net_sub, drawn, bal = rt.equalisation_step(balance=bal, subsidy_lakh=175.0, margin_lakh=0.0)
    assert drawn == 125.0
    assert net_sub == 50.0  # remainder enters budget deficit
    assert bal == 0.0

    # Also verify deficit.py helper
    rem, drn, b = dk.apply_equalisation_to_subsidy(100.0, 60.0)
    assert rem == 40.0
    assert drn == 60.0
    assert b == 0.0


def test_month_line_margin_and_subsidy():
    """month_line produces margin when cost < issue_price and subsidy when cost > issue_price."""
    # Cost > issue price (issue 15.0, import 600 -> cost ~ 23.5)
    line_sub = rt.month_line(100000.0, 0.45, True, 15.0, 600.0, 0.0)
    assert line_sub["subsidy_lakh"] > 0.0
    assert line_sub["margin_lakh"] == 0.0

    # Cost < issue price (issue 35.0, import 600 -> cost ~ 23.5)
    line_mar = rt.month_line(100000.0, 0.45, True, 35.0, 600.0, 0.0)
    assert line_mar["subsidy_lakh"] == 0.0
    assert line_mar["margin_lakh"] > 0.0


def test_agent_ration_cut_sees_account():
    """Cutting the issue price sees the account balance offset its fiscal loss."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    gov = w.by_key["government"]
    cut_ins = [{"param": "food.ration.issue_price", "delta": -1.0}]

    # Base cost without account balance
    gov.equalisation_account_lakh = 0.0
    base_gain = gov._ration_gain(w, cut_ins)
    assert base_gain < -100.0  # Around -182.45 lakh

    # Account balance of 50.0 offsets 50.0 lakh of fiscal loss
    gov.equalisation_account_lakh = 50.0
    gain_with_50 = gov._ration_gain(w, cut_ins)
    assert gain_with_50 == pytest.approx(base_gain + 50.0)

    # Large account balance covers the full cost, making net loss 0.0
    gov.equalisation_account_lakh = abs(base_gain) + 10.0
    gain_full = gov._ration_gain(w, cut_ins)
    assert gain_full == 0.0


def test_i3_holds_in_1953_1956_single_seed():
    """In a 1953-1956 run, I-3 ledger check holds every month and equalisation account updates."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    gov = w.by_key["government"]

    for lbl in labels("1953-01", "1956-12"):
        y = int(lbl[:4])
        m = int(lbl[5:])
        step_month(w, Tick(y, m), canon_source=src)
        if w.halt:
            if str(w.halt.get("reason", "")).startswith("general election held"):
                w.halt = None
            else:
                pytest.fail(f"Unexpected halt at {lbl}: {w.halt}")

        led = w.by_key["ledger"].ledger
        if led is not None:
            gaps = led.i3_gaps(lbl)
            bad = {k: v for k, v in gaps.items() if abs(v) > 1e-4}
            assert not bad, f"I-3 gap at {lbl}: {bad}"

    # Verify equalisation account was maintained as a valid non-negative float
    assert gov.equalisation_account_lakh >= 0.0
