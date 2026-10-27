"""T-0060: the vintage kit, the plantations engine, its calibration to the R-B-PL anchors, and the backtests (reported, with errors)."""
import dataclasses

import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.world.engines import plantations as P
from kerala_sim.world.kits import vintage as vt

CFG = P.config()
LABELS = P.month_labels("1949-01", "1966-03")


def path_of(crop, spec=None, a0=None, scale=None):
    cal = CFG["calibrated"][crop]
    sp = spec or P.spec_of(crop)
    rels = P.rel_series(crop, LABELS)
    return vt.run_path(sp, a0 or cal["a0_ha"], scale or cal["scale"], 1949, rels, LABELS)


def test_yield_curve_shape():
    sp = P.spec_of("rubber")
    assert vt.yield_kg_ha(sp, 6) == 0.0
    assert vt.yield_kg_ha(sp, 7) == pytest.approx(0.5 * sp.peak_kg_ha)
    assert vt.yield_kg_ha(sp, 12) == pytest.approx(sp.peak_kg_ha)
    assert vt.yield_kg_ha(sp, 40) == pytest.approx(sp.floor * sp.peak_kg_ha)


def test_initial_stock_total_and_replanting_conserves_area():
    sp = P.spec_of("rubber")
    a = vt.initial_area(sp, 50000.0, 1949)
    assert a.sum() == pytest.approx(50000.0)
    before = a.sum()
    got = vt.fell_old(sp, a, 1950, 100.0)
    vt.plant(a, 1950, got)
    assert a.sum() == pytest.approx(before)


@pytest.mark.parametrize("crop,area_label,area,fy,out", [
    ("rubber", "1956-03", 78457.0, 1955, 21680.0), ("tea", "1956-03", 33826.0, 1955, 26615.0), ("coffee", "1957-03", 18640.0, 1956, 4340.0)])
def test_calibration_reproduces_the_anchors(crop, area_label, area, fy, out):
    byl = {p["label"]: p for p in path_of(crop)}
    assert byl[area_label]["area_ha"] == pytest.approx(area, rel=0.005)
    got = sum(byl[l]["q_t"] for l in P.month_labels(f"{fy}-04", f"{fy + 1}-03"))
    assert got == pytest.approx(out, rel=0.005)


def test_rubber_backtest_1960_61_and_1965_66_within_order_of_size():
    """Independent of the calibration (the anchors are 1955-56). Errors are reported in collab/reports/T-0060.md."""
    byl = {p["label"]: p for p in path_of("rubber")}
    fy = lambda y: sum(byl[l]["q_t"] for l in P.month_labels(f"{y}-04", f"{y + 1}-03"))
    for got, want in ((byl["1961-03"]["area_ha"], 122628.0), (fy(1960), 23175.0), (byl["1966-03"]["area_ha"], 154878.0), (fy(1965), 46953.0)):
        assert abs(got / want - 1.0) < 0.25


def test_tea_kerala_1953_54_check():
    byl = {p["label"]: p for p in path_of("tea")}
    out = sum(byl[l]["q_t"] for l in P.month_labels("1953-04", "1954-03"))
    assert abs(out / 25700.0 - 1.0) < 0.10                       # Plantation Inquiry 1956, [S]
    assert abs(byl["1954-03"]["area_ha"] / 33696.0 - 1.0) < 0.05


def test_at_the_reference_price_the_index_is_one_and_stocks_agree():
    sp = P.spec_of("rubber")
    m = vt.CropModel.start(sp, 50000.0, 1.0, 1949)
    for lb in P.month_labels("1949-01", "1953-12"):
        r = m.step(int(lb[:4]), int(lb[5:7]), 1.0)
        assert r["q_t"] == pytest.approx(r["q0_t"], rel=1e-9)
    assert m.area.sum() == pytest.approx(m.base_area.sum(), rel=1e-9)


def test_price_response_signs_and_lags():
    sp = P.spec_of("rubber")
    hi = vt.CropModel.start(sp, 50000.0, 1.0, 1949)
    lo = vt.CropModel.start(sp, 50000.0, 1.0, 1949)
    qh, ql, area_h, area_l = [], [], [], []
    for lb in P.month_labels("1949-01", "1957-12"):
        y, m = int(lb[:4]), int(lb[5:7])
        a, b = hi.step(y, m, 2.0), lo.step(y, m, 1.0)
        qh.append(a["q_t"]); ql.append(b["q_t"]); area_h.append(a["area_ha"]); area_l.append(b["area_ha"])
    assert qh[0] > ql[0] * 1.05                       # intensity responds at once (about +10% on a doubling)
    assert area_h[5] == pytest.approx(area_l[5], rel=1e-9) or area_h[5] >= area_l[5]
    assert area_h[11] == pytest.approx(area_l[11], rel=1e-6)      # planting follows the price after 12 months: none yet in the first year
    assert area_h[40] > area_l[40]
    assert qh[-1] > ql[-1]                            # and the new vintages bear from year 7


def test_1950_51_spike_response_ranges():
    """The tapping response to the 1950-51 price spike over the elasticity range (R-B-PL has no Kerala output for 1949-52: no pass/fail bar)."""
    rels = P.rel_series("rubber", P.month_labels("1949-01", "1951-12"))
    out = {}
    for eps in (0.08, 0.15, 0.30):
        sp = dataclasses.replace(P.spec_of("rubber"), eps=eps)
        base = vt.run_path(sp, CFG['calibrated']['rubber']['a0_ha'], CFG['calibrated']['rubber']['scale'], 1949, {k: 1.0 for k in rels}, list(rels))
        run = vt.run_path(sp, CFG['calibrated']['rubber']['a0_ha'], CFG['calibrated']['rubber']['scale'], 1949, rels, list(rels))
        out[eps] = max(r["q_t"] / b["q_t"] for r, b in zip(run, base))
    assert 1.0 < out[0.08] < out[0.15] < out[0.30] <= 1.35


def test_engine_native_1952_outputs_and_replay_equals_a_continuous_run():
    import sys
    sys.path.insert(0, str(paths.SIM / "tests" / "channels"))
    from _plant import world_before_june
    w = world_before_june()
    eng = w.by_key["plantations"]
    labels = P.month_labels("1949-01", "1952-05")
    rels = {c: P.rel_series(c, labels) for c in P.CROPS}
    for c in P.CROPS:
        cal = CFG["calibrated"][c]
        path = vt.run_path(P.spec_of(c), cal["a0_ha"], cal["scale"], 1949, rels[c], labels)
        assert eng.models[c].area.sum() == pytest.approx(path[-1]["area_ha"], rel=1e-12)
    assert eng.last == "1952-05"
    assert w.state["plantations"]["index"]["plantations"] > 0.0
