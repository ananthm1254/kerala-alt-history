from __future__ import annotations

from pathlib import Path
import numpy as np
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import drivers, labels, runner
from kerala_sim.world.canon import CanonSource


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def test_table_kinds():
    tbl = drivers.table()
    wpi_52 = tbl[(tbl["series"] == "india_wpi") & (tbl["period"] == "1952-53")]
    assert not wpi_52.empty
    assert (wpi_52["kind"] == "fiscal").all()

    m_50 = tbl[tbl["period"] == "1950-04"]
    assert not m_50.empty
    assert (m_50["kind"] == "month").all()

    inr_48 = tbl[(tbl["series"] == "inr_usd") & (tbl["period"] == "1948")]
    assert not inr_48.empty
    assert (inr_48["kind"] == "year").all()


def test_points_unknown_raises():
    with pytest.raises(ValueError):
        drivers.points("no_such", "x")


def test_points_rubber():
    rub = drivers.points("rubber_rss1", "Straits cents per lb", "Singapore")
    assert rub["1950-08"] == 133.77
    # T-0025 added 1949-01..09 monthly; their 12-month mean with Oct-Dec is the annual 38.19, and a monthly value
    # replaces the annual one placed at July (A-DR2)
    assert rub["1949-07"] == 33.32
    assert abs(sum(rub[f"1949-{m:02d}"] for m in range(1, 13)) / 12 - 38.19) < 0.005
    # 1950 annual is 108.18, but monthly 1950-07 is 95.16
    assert rub["1950-07"] == 95.16
    assert rub["1950-07"] != 108.18


def test_wpi_canon_unchanged():
    yaml_anchors = yaml.safe_load((paths.SIM / "params" / "wpi_anchors.yaml").read_text(encoding="utf-8"))
    anchors = drivers.wpi_anchors()
    canon_part = {k: v for k, v in anchors.items() if k <= "1949-12"}
    assert canon_part == {k: float(v) for k, v in yaml_anchors.items() if k <= "1949-12"}


def test_wpi_real_points():
    anchors = drivers.wpi_anchors()
    assert anchors["1950-04"] == 391.3
    assert anchors["1951-04"] == 457.5
    assert anchors["1952-10"] == 380.6
    assert anchors["1953-10"] == 397.5
    assert anchors["1956-10"] == 414.0
    # No label "1950-10" from a fiscal row (monthly 1950-10 is 411.2)
    assert anchors["1950-10"] == 411.2
    # No label > "1949-12" and < "1950-04"
    in_between = [k for k in anchors if "1949-12" < k < "1950-04"]
    assert in_between == []


def test_wpi_rebase():
    ratio = drivers.rebase_ratio()
    assert ratio == 414.0 / 105.3
    anchors = drivers.wpi_anchors()
    assert abs(anchors["1957-10"] - 108.4 * ratio) < 1e-9
    assert abs(anchors["1958-04"] - 107.4 * ratio) < 1e-9


def test_wpi_path_1947_1949_identical():
    yaml_anchors = yaml.safe_load((paths.SIM / "params" / "wpi_anchors.yaml").read_text(encoding="utf-8"))
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(yaml_anchors)
    yaml_path = [eco.wpi_india(y, m) for y in range(1947, 1950) for m in range(1, 13)]

    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(drivers.wpi_anchors())
    new_path = [eco.wpi_india(y, m) for y in range(1947, 1950) for m in range(1, 13)]

    assert yaml_path == new_path


def test_fiscal_means():
    anchors = drivers.wpi_anchors()
    tbl = drivers.table()
    ratio = drivers.rebase_ratio()
    checks = [
        ("1952-53", 1952, "index 1939=100", 1.0),
        ("1953-54", 1953, "index 1939=100", 1.0),
        ("1956-57", 1956, "index 1939=100", 1.0),
        ("1957-58", 1957, "index 1952-53=100", ratio),
    ]
    for period, y1, unit, mult in checks:
        months = [f"{y1}-{m:02d}" for m in range(4, 13)] + [f"{y1+1}-{m:02d}" for m in range(1, 4)]
        mean_val = float(np.mean([drivers.interp(anchors, m) for m in months]))
        row_sub = tbl[(tbl["series"] == "india_wpi") & (tbl["period"] == period) & (tbl["unit"] == unit)]
        row_val = float(row_sub["value"].iloc[0]) * mult
        diff_pct = abs(mean_val - row_val) / row_val * 100
        print(f"Fiscal mean deviation for {period}: {diff_pct:.3f}% (mean={mean_val:.2f}, target={row_val:.2f})")
        assert diff_pct < 3.0


def test_inr_usd():
    assert drivers.inr_usd("1947-08") == 3.3085
    assert drivers.inr_usd("1949-08") == 3.3085
    assert drivers.inr_usd("1949-09") == 4.7619
    assert drivers.inr_usd("1955-06") == 4.7619


def test_price_and_flat_end():
    p_rub, _ = drivers.price("rubber", "1950-08")
    assert p_rub == 133.77

    pts_rub = drivers.points("rubber_rss1", "Straits cents per lb", "Singapore")
    last_rub_key = sorted(pts_rub.keys())[-1]
    p_last, _ = drivers.price("rubber", "1960-03")            # flat after the old series' last point, up to the splice
    assert p_last == pts_rub[last_rub_key]
    # A-DR6 (T-0126): from 1960-04 rubber follows the Pink Sheet, ratio-linked at 1960-03 (continuous), flat after 1980
    new = drivers.points("rubber_rss1", "USD per kg", "Singapore", ext=True)
    p_apr, _ = drivers.price("rubber", "1960-04")
    assert abs(p_apr - p_last / drivers.interp(new, "1960-03") * drivers.interp(new, "1960-04")) < 1e-9
    assert drivers.price("rubber", "1985-01")[0] == drivers.price("rubber", "1990-06")[0]


def test_extension_gate_and_chains():
    """A-DR6: the 1960-1980 files are read only from `extension.from` (1958-01): earlier months are unchanged; the WPI
    chains its 1961-62 and 1970-71 bases; the rupee steps to 7.50 in June 1966."""
    base = drivers.points("pepper_black", "Rupees per 112 lb cwt", "Cochin")
    assert drivers.price("pepper", "1957-12")[0] == drivers.interp(base, "1957-12")
    assert drivers.extension_from() == "1958-01"
    w = drivers.wpi_anchors()
    assert w["1962-04"] > w["1960-03"] and max(w) >= "1980-12"
    assert drivers.inr_usd("1966-05") == 4.7619 and drivers.inr_usd("1966-06") == 7.5
    g = drivers.chained_points("india_ni_constant", "Rs crore (1948-49 prices)",
                               [{"unit": "Rs crore (1999-2000 prices)", "overlap": "1958-59"}])
    assert g["1958-10"] == drivers.points("india_ni_constant", "Rs crore (1948-49 prices)")["1958-10"]
    assert g["1961-10"] > g["1958-10"]

    pts_tea = drivers.points("tea_auction", "Ceylon Rs per lb", "Colombo")
    p_tea, _ = drivers.price("tea", "1950-06")
    sorted_tea_keys = sorted(pts_tea.keys())
    prev_tea = [k for k in sorted_tea_keys if k <= "1950-06"][-1]
    next_tea = [k for k in sorted_tea_keys if k >= "1950-06"][0]
    assert pts_tea[prev_tea] <= p_tea <= pts_tea[next_tea] or pts_tea[next_tea] <= p_tea <= pts_tea[prev_tea]


def test_override(tmp_path):
    ovr_list = [{
        "id": "OV-T",
        "name": "rubber",
        "from": "1950-06",
        "to": "1950-12",
        "factor": 1.5,
        "reason": "Test shock",
        "assumption": "A-TEST",
    }]
    val, applied = drivers.price("rubber", "1950-08", ovr=ovr_list)
    assert abs(val - 1.5 * 133.77) < 1e-9
    assert applied == ["OV-T"]

    val_51, applied_51 = drivers.price("rubber", "1951-01", ovr=ovr_list)
    base_51, _ = drivers.price("rubber", "1951-01", ovr=[])
    assert abs(val_51 - base_51) < 1e-9
    assert applied_51 == []


def test_month_dict():
    m = drivers.month("1950-08")
    expected_keys = {"label", "wpi_india", "inr_usd", "prices", "units", "overrides"}
    assert set(m.keys()) == expected_keys
    assert len(m["prices"]) == 6
    assert len(m["units"]) == 6


def test_world_1950_prices():
    canon = CanonSource()
    w = runner.make_world(
        seed=1950,
        only=["canon", "drivers", "climate", "population", "agriculture", "money"],
    )
    runner.run(w, "1947-08", "1950-12", canon_source=canon)

    # (a) history indicators for 1947-08..1949-12 equal the canon records' exactly;
    for lbl in labels("1947-08", "1949-12"):
        c_month = canon.month(lbl)
        assert w.history[lbl]["indicators"] == c_month.record["indicators"]

    # (b) money.month wpi_india in the 1950-04 and 1950-12 history/state equals 391.3 and 412.6
    assert w.history["1950-04"]["indicators"]["wpi_india_1939_100"] == 391.3
    assert w.history["1950-12"]["indicators"]["wpi_india_1939_100"] == 412.6
    assert round(w.state["money"]["month"]["wpi_india"], 1) == 412.6

    # (c) usd_per_krs == 0.21 in every 1950 month;
    for lbl in labels("1950-01", "1950-12"):
        assert w.history[lbl]["indicators"]["usd_per_krs"] == 0.21

    # (d) cpi_yoy for 1950-12 > 0.02
    assert w.history["1950-12"]["indicators"]["cpi_yoy"] > 0.02
