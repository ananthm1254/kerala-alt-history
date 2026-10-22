from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from kerala_sim import paths
from kerala_sim.econ import feeds, ledger
from kerala_sim.paths import SIM
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource

CANON = paths.SIM / "runs" / "month-1949-s1949" / "budget_1125.json"

_m_1949_no = None
_m_1949_empty = None
_m_1949_ledger = None
_m_1950_no = None
_m_1950_ledger = None


@pytest.fixture(scope="module", autouse=True)
def _setup_runs():
    global _m_1949_no, _m_1949_empty, _m_1949_ledger, _m_1950_no, _m_1950_ledger
    _m_1949_no = feeds.run_canon(1949, seed=1949)
    _m_1949_empty = feeds.run_canon(1949, seed=1949, ledger=[])
    _m_1949_ledger = feeds.run_canon(1949, seed=1949, ledger=ledger.load())
    _m_1950_no = feeds.run_canon(1950, seed=1949)
    _m_1950_ledger = feeds.run_canon(1950, seed=1949, ledger=ledger.load())


def test_load():
    entries = [e for e in ledger.load() if e.year == 1949]   # later years' entries are added as years are approved
    assert len(entries) == 4
    assert [e.id for e in entries] == ["PL-1949-01", "PL-1949-02", "PL-1949-03", "PL-1949-04"]
    assert [e.kind for e in entries] == ["set_head", "add_to_head", "set_head", "set_head"]


def test_load_1950():
    # timeline/1950/_year.md part 2 (approved 2026-10-22): the carry-over, four new heads, two one-off drops in 1952
    ids = {e.id: e for e in ledger.load()}
    assert ids["PL-1950-01"].kind == "add_to_revenue" and ids["PL-1950-01"].lakh == 128.0
    assert sum(ids[f"PL-1950-0{i}"].lakh for i in range(2, 6)) == 16.0
    assert [ids[i].kind for i in ("PL-1952-01", "PL-1952-02")] == ["drop_head", "drop_head"]


def test_load_rejects_bad_kind(tmp_path: Path):
    p = tmp_path / "bad_kind.yaml"
    p.write_text("entries:\n  - id: X\n    year: 1949\n    kind: bogus\n    head: h\n    lakh: 1.0\n", encoding="utf-8")
    with pytest.raises(ValueError):
        ledger.load(p)


def test_load_rejects_duplicate_id(tmp_path: Path):
    p = tmp_path / "dup_id.yaml"
    p.write_text(
        "entries:\n"
        "  - id: DUP\n    year: 1949\n    kind: set_head\n    head: h1\n    lakh: 1.0\n"
        "  - id: DUP\n    year: 1949\n    kind: set_head\n    head: h2\n    lakh: 2.0\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        ledger.load(p)


def test_no_ledger_unchanged():
    b_none = feeds.budget_document(_m_1949_no, 1949)
    b_empty = feeds.budget_document(_m_1949_empty, 1949)
    assert b_none.expenditure == b_empty.expenditure
    assert b_none.revenue == b_empty.revenue
    assert b_none.capital == b_empty.capital
    assert abs(b_none.expenditure_total - b_empty.expenditure_total) < 1e-6
    assert abs(b_none.revenue_total - b_empty.revenue_total) < 1e-6
    assert abs(b_none.capital_total - b_empty.capital_total) < 1e-6

    canon = json.loads(CANON.read_text(encoding="utf-8"))
    adds_sum = sum(canon["adds_to_e1"].values())
    assert abs(b_none.expenditure_total - (canon["expenditure_total"] - adds_sum)) < 1e-6


def test_1949_budget_parity():
    b = feeds.budget_document(_m_1949_ledger, 1949)
    canon = json.loads(CANON.read_text(encoding="utf-8"))

    assert set(b.expenditure.keys()) == set(canon["expenditure"].keys())
    for k in canon["expenditure"]:
        assert abs(b.expenditure[k] - canon["expenditure"][k]) < 1e-6

    assert set(b.revenue.keys()) == set(canon["revenue"].keys())
    for k in canon["revenue"]:
        assert abs(b.revenue[k] - canon["revenue"][k]) < 1e-6

    assert set(b.capital.keys()) == set(canon["capital"].keys())
    for k in canon["capital"]:
        assert abs(b.capital[k] - canon["capital"][k]) < 1e-6

    assert abs(b.revenue_total - canon["revenue_total"]) < 1e-6
    assert abs(b.expenditure_total - canon["expenditure_total"]) < 1e-6
    assert abs(b.capital_total - canon["capital_total"]) < 1e-6


def test_notes():
    notes = _m_1949_ledger.ledger_notes[1949]
    assert len(notes) == 4
    assert [n["id"] for n in notes] == ["PL-1949-01", "PL-1949-02", "PL-1949-03", "PL-1949-04"]
    canon = json.loads(CANON.read_text(encoding="utf-8"))
    assert abs(notes[0]["delta_lakh"] - canon["adds_to_e1"]["the Kerala Defence Force"]) < 1e-6
    assert abs(notes[1]["delta_lakh"] - 9.0) < 1e-6


def test_debt_carries():
    canon = json.loads(CANON.read_text(encoding="utf-8"))
    diff = float(_m_1949_ledger.fs.debt[0] - _m_1949_no.fs.debt[0])
    expected = sum(canon["adds_to_e1"].values()) / 100.0
    assert abs(diff - expected) < 1e-9


def test_1950_carries_forward():
    b50 = feeds.budget_document(_m_1950_ledger, 1950)
    assert "the Constituent Assembly" in b50.expenditure
    assert "malaria control (new)" in b50.expenditure
    assert "foreign service, dues, Reserve Bank (8 missions)" in b50.expenditure
    assert b50.expenditure["the Kerala Defence Force"] > 290.0

    b50_no = feeds.budget_document(_m_1950_no, 1950)
    assert abs(b50.expenditure["the Kerala Defence Force"] - b50_no.expenditure["the Kerala Defence Force"]) > 1e-6


def test_drop_head(tmp_path: Path):
    orig = (SIM / "params" / "policy_ledger.yaml").read_text(encoding="utf-8")
    extra = (
        "\n  - id: PL-1950-drop\n"
        "    year: 1950\n"
        "    kind: drop_head\n"
        "    head: \"the Constituent Assembly\"\n"
    )
    p = tmp_path / "ledger_drop.yaml"
    p.write_text(orig + extra, encoding="utf-8")
    entries = ledger.load(p)
    m = feeds.run_canon(1950, seed=1949, ledger=entries)
    b = feeds.budget_document(m, 1950)
    assert "the Constituent Assembly" not in b.expenditure


def test_add_missing_head_raises():
    fs = copy.deepcopy(_m_1949_no.fs)
    entry = ledger.Entry(id="ERR-01", year=1949, kind="add_to_head", head="no_such_head", lakh=10.0)
    with pytest.raises(ValueError):
        ledger.apply(fs, 1949, [entry])


def test_world_econ_check():
    w = runner.make_world(seed=1950, only=["canon", "econ"])
    runner.run(w, "1949-12", "1950-01", canon_source=CanonSource())
    check = w.state["econ"]["check"]
    canon = json.loads(CANON.read_text(encoding="utf-8"))
    assert abs(check["econ_expenditure_total"] - canon["expenditure_total"]) < 1e-6
    assert abs(check["econ_revenue_total"] - canon["revenue_total"]) < 1e-6
