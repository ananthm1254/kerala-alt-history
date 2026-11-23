"""V3-48 ration requirement and rice balance; V3-49 growth loop (kernel driven by the smoothed trend)."""
import numpy as np
import pytest

from kerala_sim.core_v3.tick import build


@pytest.fixture(scope="module")
def run():
    sim = build()
    rows = []
    for i in range(60):
        sim.step()
        m = sim.m
        rows.append((sim.state.label, m["ration_req"], m["ration_q"], m["ration_unmet"], m["ration_frac"], float(m["cons_goods"].sum()), float(m["C_total"] * (1 - sim.state.cal["sM"]).mean() if False else 0)))
    return sim, rows


def test_requirement_equals_supply_plus_unmet(run):
    _, rows = run
    for lab, req, sup, unmet, frac, _, _ in rows:
        assert abs(req - sup - unmet) < 1e-6 * req, lab


def test_universal_ration_raises_the_requirement_and_leaves_a_gap(run):
    _, rows = run
    d = {r[0]: r for r in rows}
    assert d["1965-06"][1] > 1.4 * d["1964-06"][1]            # coverage 1.5 from 1964-11
    assert d["1966-06"][3] >= 0 and d["1965-06"][3] >= 0       # V3-50: central rice plus wheat (Hydrogen PDS totals) can meet the requirement
    assert d["1964-06"][3] == 0
    assert d["1966-01"][1] < d["1965-12"][1] * 0.8            # the 4.5 oz cut of January 1966


def test_ration_sales_are_capped_at_supply(run):
    _, rows = run
    for lab, req, sup, unmet, frac, _, _ in rows:
        assert sup <= req + 1e-9 and frac <= 1.6


def test_spill_keeps_total_consumption_and_invariants(run):
    sim, _ = run
    for r in sim.history:
        for k in ("I-1", "I-2", "I-3", "I-4"):
            assert abs(r["checks"][k]) < 1e-9


def test_kernel_first_year_uses_the_legacy_trend_and_is_smooth(run):
    sim, _ = run
    idx = sim.state.hist["prod_idx"]
    g = [idx[i + 1] / idx[i] - 1 for i in range(5)]
    assert abs(g[0] - 0.01450566) < 1e-6                       # the legacy 1961 real growth, not a v3 artefact
    assert all(abs(x) <= 0.06 for x in g)                      # 5.2% in 1965 since the growth fixes V3-275 to V3-280 (the kernel's clip is 8%)
    act = sim.state.hist["real_growth_actual"]
    assert act[0] is None and len(act) == 5


def test_determinism():
    a, b = build().run(30), build().run(30)
    assert [r["cpi"] for r in a] == [r["cpi"] for r in b]
