from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from kerala_sim.econ import feeds, fiscal, ledger, pipeline, world_link


def test_ratio_1948_is_one():
    for name in world_link.SERIES:
        assert world_link.ratio(name, 1948) == pytest.approx(1.0, rel=1e-12)


def test_rubber_boom():
    for y in range(1949, 1954):
        print(f"Rubber RSS3 {y}: {world_link.ratio('Rubber, RSS3', y):.4f}")
    assert world_link.ratio("Rubber, RSS3", 1951) > 2.0


def test_coconut_link():
    for y in range(1948, 1960):
        val = world_link.annual("Coconut oil", y)
        print(f"Coconut oil {y}: {val:.4f}")
        assert np.isfinite(val)


def test_shrimps_unchanged():
    assert world_link.ratio("Shrimps, Mexican", 1951) == 1.0


def test_1948_1949_unchanged(monkeypatch):
    m_on = feeds.run_canon(1949, seed=1949)
    b_on = feeds.budget_document(m_on, 1949)
    df_on = pipeline.annual(m_on.states)

    orig_load_params = pipeline.load_params

    def load_params_off():
        p = orig_load_params()
        p["sovereign"]["real_world_prices_from"] = None
        return p

    monkeypatch.setattr(pipeline, "load_params", load_params_off)
    m_off = feeds.run_canon(1949, seed=1949)
    b_off = feeds.budget_document(m_off, 1949)
    df_off = pipeline.annual(m_off.states)

    assert b_on.revenue_total == pytest.approx(b_off.revenue_total, rel=1e-12)
    assert b_on.expenditure_total == pytest.approx(b_off.expenditure_total, rel=1e-12)
    assert b_on.capital_total == pytest.approx(b_off.capital_total, rel=1e-12)
    assert b_on.overall == pytest.approx(b_off.overall, rel=1e-12)
    for k in b_on.revenue:
        assert b_on.revenue[k] == pytest.approx(b_off.revenue[k], rel=1e-12)
    for k in b_on.expenditure:
        assert b_on.expenditure[k] == pytest.approx(b_off.expenditure[k], rel=1e-12)
    pd.testing.assert_frame_equal(df_on, df_off)


def test_real_mode_unchanged(monkeypatch):
    m_on = pipeline.run("real", 1960, 1965, seed=1)
    df_on = pipeline.annual(m_on.states)

    orig_load_params = pipeline.load_params

    def load_params_off():
        p = orig_load_params()
        p["sovereign"]["real_world_prices_from"] = None
        return p

    monkeypatch.setattr(pipeline, "load_params", load_params_off)
    m_off = pipeline.run("real", 1960, 1965, seed=1)
    df_off = pipeline.annual(m_off.states)

    pd.testing.assert_frame_equal(df_on, df_off)


def test_1950_customs_higher(monkeypatch):
    m50_on = feeds.run_canon(1950, seed=1949)
    b50_on = feeds.budget_document(m50_on, 1950)
    c50_on = b50_on.revenue["customs, excise and stamps"]

    m51_on = feeds.run_canon(1951, seed=1949)
    b51_on = feeds.budget_document(m51_on, 1951)
    c51_on = b51_on.revenue["customs, excise and stamps"]

    orig_load_params = pipeline.load_params

    def load_params_off():
        p = orig_load_params()
        p["sovereign"]["real_world_prices_from"] = None
        return p

    monkeypatch.setattr(pipeline, "load_params", load_params_off)
    m50_off = feeds.run_canon(1950, seed=1949)
    b50_off = feeds.budget_document(m50_off, 1950)
    c50_off = b50_off.revenue["customs, excise and stamps"]

    m51_off = feeds.run_canon(1951, seed=1949)
    b51_off = feeds.budget_document(m51_off, 1951)
    c51_off = b51_off.revenue["customs, excise and stamps"]

    print(f"1950 customs: on={c50_on:.4f}, off={c50_off:.4f}")
    print(f"1951 customs: on={c51_on:.4f}, off={c51_off:.4f}")

    assert c50_on > c50_off
    assert c51_on > c51_off


def test_add_to_revenue(tmp_path: Path):
    p = tmp_path / "ledger.yaml"
    p.write_text(
        "entries:\n"
        "  - id: PL-REV-1950\n"
        "    year: 1950\n"
        "    kind: add_to_revenue\n"
        "    head: customs, excise and stamps\n"
        "    lakh: 100.0\n"
        "    title: 1950 extra customs\n"
        "    source: test\n",
        encoding="utf-8",
    )
    entries = ledger.load(p)

    m50_no = feeds.run_canon(1950, seed=1949, ledger=[])
    b50_no = feeds.budget_document(m50_no, 1950)
    c50_no = b50_no.revenue["customs, excise and stamps"]
    debt50_no = float(m50_no.fs.debt[0])

    m50_rev = feeds.run_canon(1950, seed=1949, ledger=entries)
    b50_rev = feeds.budget_document(m50_rev, 1950)
    c50_rev = b50_rev.revenue["customs, excise and stamps"]
    debt50_rev = float(m50_rev.fs.debt[0])

    assert c50_rev - c50_no == pytest.approx(100.0, abs=1e-6)
    assert debt50_no - debt50_rev == pytest.approx(1.0, abs=1e-6)

    m51_no = feeds.run_canon(1951, seed=1949, ledger=[])
    b51_no = feeds.budget_document(m51_no, 1951)
    c51_no = b51_no.revenue["customs, excise and stamps"]

    m51_rev = feeds.run_canon(1951, seed=1949, ledger=entries)
    b51_rev = feeds.budget_document(m51_rev, 1951)
    c51_rev = b51_rev.revenue["customs, excise and stamps"]

    assert c51_rev > c51_no


def test_add_to_revenue_bad_head():
    entry = ledger.Entry(id="BAD-1", year=1950, kind="add_to_revenue", head="unknown_revenue_head", lakh=100.0)
    cal, fs = fiscal.calibrate_sovereign()
    with pytest.raises(ValueError, match="not in fs.head"):
        ledger.apply(fs, 1950, [entry])
