"""T-0044: one channel test per `exists` row of the interaction matrix (sim/design/interaction_matrix.csv).
Each module in tests/channels/ exposes build(tmp_path) -> (world, perturb, measure, expected_sign); see _common.py."""
from __future__ import annotations

import csv
import importlib
import sys

import pytest
import yaml

from kerala_sim import paths

CHANNELS = paths.SIM / "tests" / "channels"
if str(CHANNELS) not in sys.path:
    sys.path.insert(0, str(CHANNELS))

MATRIX = paths.SIM / "design" / "interaction_matrix.csv"
MAP = yaml.safe_load((paths.SIM / "params" / "matrix_map.yaml").read_text(encoding="utf-8"))
ROWS = sorted(r for r, spec in MAP["rows"].items() if "test" in spec)


def exists_rows() -> list[str]:
    with MATRIX.open(encoding="utf-8", newline="") as fh:
        return [r["id"] for r in csv.DictReader(fh) if r["today"].startswith("exists")]


def test_every_exists_row_has_a_test_or_untestable_line():
    for row in exists_rows():
        spec = MAP["rows"].get(row)
        assert spec is not None, f"{row}: not in matrix_map.yaml"
        if "test" in spec:
            assert (CHANNELS / f"{spec['test']}.py").is_file(), f"{row}: module {spec['test']} missing"
        else:
            assert spec.get("untestable"), f"{row}: neither a test nor an UNTESTABLE reason"


@pytest.mark.parametrize("row", ROWS)
def test_channel(row, tmp_path, monkeypatch):
    mod = importlib.import_module(MAP["rows"][row]["test"])
    if getattr(mod, "WITHOUT_AMENDMENTS", False):
        # a mechanism test set in an amended canon month (T-0064, A-CA-1 pins 1951-03..12 prices): run it on the engines' own prices
        from kerala_sim.world import amendments
        monkeypatch.setattr(amendments, "money_month", lambda label: None)
    w0, _, measure0, signs = mod.build(tmp_path)
    base = measure0(w0)
    w1, perturb, measure1, _ = mod.build(tmp_path)
    perturb(w1)
    moved = measure1(w1)
    assert set(base) == set(moved) == set(signs), f"{row}: measures differ"
    ratios = getattr(mod, "EXPECT_RATIO", {})
    for name, sign in signs.items():
        delta = moved[name] - base[name]
        if sign == 0:
            assert delta == 0, f"{row}.{name}: expected no move, base {base[name]!r} -> perturbed {moved[name]!r}"
            continue
        assert delta * sign > 0, f"{row}.{name}: expected sign {sign:+d}, base {base[name]!r} -> perturbed {moved[name]!r}"
        if name in ratios:
            assert moved[name] / base[name] == pytest.approx(ratios[name], rel=1e-6), (
                f"{row}.{name}: ratio {moved[name] / base[name]!r}, expected {ratios[name]}")


def test_coupling_report_covers_every_exists_row():
    from kerala_sim.world import runner
    from kerala_sim.world.check import coupling_report, coupling_report_md

    rep = coupling_report(runner.make_world(seed=0))
    assert rep["rows_without_test"] == []
    assert rep["counts"]["exists"] == 40          # C01, A02, A06 from T-0053; L03 became "missing (World)" after T-0044; H03 exists from T-0051; C04, H01 and D05 from T-0054; M02, M03, M04 and WD01 from T-0056; C03, H02, L01, O01, X01, X02, X03 and U11 from T-0055; D03, D04 and P01 from T-0060; A04 and L02 from T-0057; F01 and W02 from T-0058; U01 and U02 from T-0063
    assert set(rep["untestable"]) == set()
    assert rep["rows_without_writer"] == []
    assert "UNTESTABLE" in coupling_report_md(rep, "test")
