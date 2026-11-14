from __future__ import annotations

import copy
from pathlib import Path
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import fx, labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.money import Money


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


@pytest.fixture(scope="module")
def run():
    canon = CanonSource()
    w = runner.make_world(seed=1950)
    runner.run(w, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    return w


def test_load_and_validate(tmp_path):
    cfg = fx.load()
    assert cfg["par_from"] == "1950-08"
    assert cfg["par_usd"] == 0.21

    # Weights summing to 0.9 -> ValueError
    bad_cfg = copy.deepcopy(cfg)
    bad_cfg["basket"]["INR"] = 0.4
    bad_path = tmp_path / "bad_fx.yaml"
    bad_path.write_text(yaml.safe_dump(bad_cfg), encoding="utf-8")
    with pytest.raises(ValueError, match="Basket weights"):
        fx.load(bad_path)


def test_anchor_usd():
    cfg = fx.load()
    assert fx.anchor_usd(cfg, "INR", "1949-08") == 0.30225
    assert fx.anchor_usd(cfg, "INR", "1949-09") == 0.21
    assert fx.anchor_usd(cfg, "GBP", "1950-01") == 2.80


def test_basket_reset_math():
    old = {"INR": 0.21, "GBP": 2.80, "USD": 1.0}
    new = {"INR": 0.21 * 0.635, "GBP": 2.80, "USD": 1.0}
    weights = {"INR": 0.5, "GBP": 0.3, "USD": 0.2}

    new_par = fx.basket_reset(0.21, old, new, weights)
    expected = 0.21 * (0.635 ** 0.5)
    assert abs(new_par - expected) < 1e-12

    # all ratios 1 -> par unchanged
    assert abs(fx.basket_reset(0.21, old, old, weights) - 0.21) < 1e-12


def test_reserve_shares():
    cfg = fx.load()
    # start "1950-08", n 12: 1950-07 all INR; 1950-08 1/12 of the way; 1951-07 the basket
    s_07 = fx.reserve_shares(cfg, "1950-07", "1950-08")
    assert s_07 == {"INR": 1.0, "GBP": 0.0, "USD": 0.0}

    s_08 = fx.reserve_shares(cfg, "1950-08", "1950-08")
    assert s_08["INR"] == pytest.approx(1.0 - (1 / 12) * (1.0 - 0.5))
    assert s_08["GBP"] == pytest.approx((1 / 12) * 0.3)
    assert s_08["USD"] == pytest.approx((1 / 12) * 0.2)

    s_51 = fx.reserve_shares(cfg, "1951-07", "1950-08")
    assert s_51["INR"] == pytest.approx(0.5)
    assert s_51["GBP"] == pytest.approx(0.3)
    assert s_51["USD"] == pytest.approx(0.2)


def test_par_start_fact():
    cfg = fx.load()
    assert fx.par_start(cfg, {"krs_par_from": "1951-08"}) == "1951-08"
    assert fx.par_start(cfg) == "1950-08"
    assert fx.par_start(cfg, {}) == "1950-08"


def test_money_month_default():
    ms1 = eco.MoneyState(cpi=350.0, wpi_prev=390.0, premium_prev=0.05, rbk_open=True)
    ms2 = copy.deepcopy(ms1)

    res1 = eco.money_month(ms1, 1950, 1, 0.05)
    res2 = eco.money_month(ms2, 1950, 1, 0.05, inr_per_krs=1.0)

    assert res1 == res2
    assert ms1 == ms2


def test_world_1950(run):
    canon = CanonSource()
    # 1947-08..1949-12 history equals canon
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        hist = run.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]

    # from 1950-08 krs_par_usd_cents == 21.0, inr_per_krs == 1.0, usd_per_krs == 0.21
    for lbl in labels("1950-08", "1950-12"):
        ind = run.history[lbl]["indicators"]
        assert ind["krs_par_usd_cents"] == 21.0
        assert ind["inr_per_krs"] == 1.0
        assert ind["usd_per_krs"] == 0.21

    # INR share falls each month from 1950-08
    inr_shares = [
        run.history[lbl]["indicators"]["rbk_reserves_inr_share"]
        for lbl in labels("1950-08", "1950-12")
    ]
    for i in range(len(inr_shares) - 1):
        assert inr_shares[i] > inr_shares[i + 1]

    # before 1950-08 none of the new columns
    new_cols = {
        "krs_par_usd_cents",
        "rbk_reserves_inr_share",
        "rbk_reserves_gbp_share",
        "rbk_reserves_usd_share",
        "rbk_fx_valuation_crore",
    }
    for lbl in labels("1947-08", "1950-07"):
        ind = run.history[lbl]["indicators"]
        for col in new_cols:
            assert col not in ind


def test_basket_rule_event(tmp_path, monkeypatch):
    cfg = yaml.safe_load((paths.SIM / "params" / "fx.yaml").read_text(encoding="utf-8"))
    cfg["anchors"]["INR"].append(
        {"from": "1950-10", "usd": 0.13335, "source": "TEST ONLY: not a real event"}
    )
    cfg["anchors"]["INR"].sort(key=lambda e: str(e["from"]))   # real later anchors (1966-06, A-DR6) stay after it
    tmp_fx = tmp_path / "fx.yaml"
    tmp_fx.write_text(yaml.safe_dump(cfg), encoding="utf-8")

    monkeypatch.setattr(Money, "FX_PATH", tmp_fx)

    canon = CanonSource()
    w_event = runner.make_world(seed=1950)
    runner.run(w_event, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)

    # in 1950-10 krs_par_usd_cents == round(100 * 0.21 * (0.13335/0.21)**0.5, 3)
    ind_10 = w_event.history["1950-10"]["indicators"]
    expected_par_cents = round(100 * 0.21 * (0.13335 / 0.21) ** 0.5, 3)
    assert ind_10["krs_par_usd_cents"] == expected_par_cents

    # inr_per_krs > 1.2
    assert ind_10["inr_per_krs"] > 1.2

    # one parity event in 1950-10's events
    events_10 = [
        e for e in w_event.history["1950-10"]["events"]
        if "basket rule" in e.get("text", "")
    ]
    assert len(events_10) == 1
    assert events_10[0]["section"] == "economy"
    assert events_10[0]["marker"] == "S"
    assert events_10[0]["importance"] == "high"

    # cpi_1939_100 in 1950-12 is lower than in the run without the TEST anchor
    monkeypatch.setattr(Money, "FX_PATH", None)
    w_base = runner.make_world(seed=1950)
    runner.run(w_base, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    cpi_base_12 = w_base.history["1950-12"]["indicators"]["cpi_1939_100"]
    cpi_event_12 = w_event.history["1950-12"]["indicators"]["cpi_1939_100"]
    assert cpi_event_12 < cpi_base_12


def test_save_load(tmp_path):
    m = Money()
    m.par_usd = 0.21
    m.par_label = "1950-08"
    m.resets = [{"label": "1950-10", "old_par": 0.21, "new_par": 0.16734, "valuation_crore": 1.25}]

    m.save(tmp_path)

    m2 = Money()
    m2.load(tmp_path)

    assert m2.par_usd == 0.21
    assert m2.par_label == "1950-08"
    assert m2.resets == m.resets
