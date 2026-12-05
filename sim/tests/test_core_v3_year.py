"""The year-cycle adapter (V3-264): halt-and-resume equals an uninterrupted run, the run dir, the halt card, D1 (the Land Reforms Bill carried), approve then the
next year loads from the v3:YYYY-12 cut, steer items applied once."""
import json
import pickle

import pytest

from kerala_sim.core_v3 import cuts, year


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("v3year")
    old = (year.RUNS, cuts.APPROVED)
    year.RUNS, cuts.APPROVED = tmp / "runs", tmp / "runs" / "v3-approved"
    try:
        halted = year.cmd_run(1962, "1962-12", 1962, "approved", True, name="halted")
        meta1 = json.loads((halted / "state.json").read_text(encoding="utf-8"))
        year.cmd_resume(halted, None)
        plain = year.cmd_run(1962, "1962-12", 1962, "approved", True, halts_on=False, name="plain")
        yield {"halted": halted, "plain": plain, "meta1": meta1, "tmp": tmp}
    finally:
        year.RUNS, cuts.APPROVED = old


def _dec(run):
    return json.loads((run / "months.json").read_text(encoding="utf-8"))["1962-12"]["indicators"]


def test_halts_at_the_june_budget_with_a_card(runs):
    m = runs["meta1"]
    assert m["halted"]["label"] == "1962-06" and m["halted"]["halts"][0][0] == "session"
    card = (runs["halted"] / "halts" / "1962-06.md").read_text(encoding="utf-8")
    assert "Halt card 1962-06" in card and "Budget preview" in card and "Open bills" in card
    assert (runs["halted"] / "snapshots" / "1962-06" / "sim.pkl").is_file()


def test_halt_and_resume_equals_uninterrupted(runs):
    a, b = _dec(runs["halted"]), _dec(runs["plain"])
    for k in ("econ_m_output_value_lakh", "cpi_1939_100", "rbk_cover_months", "ledger_rbk_reserves_lakh"):
        assert a[k] == b[k], k
    ma = json.loads((runs["halted"] / "months.json").read_text(encoding="utf-8"))
    mb = json.loads((runs["plain"] / "months.json").read_text(encoding="utf-8"))
    assert list(ma) == list(mb) and len(ma) == 12


def test_run_dir_shape(runs):
    r = runs["halted"]
    for f in ("inputs.yaml", "months.json", "indicators.csv", "summary.md", "state.json"):
        assert (r / f).is_file(), f
    m = json.loads((r / "months.json").read_text(encoding="utf-8"))["1962-03"]
    assert set(m) >= {"events", "indicators", "posts", "checks"}
    assert m["posts"] or "RS-ledger" in m["checks"]                   # mode 2 (V3-326): the money flows are the Rust ledger's, not v3 posts
    assert "cpi_1939_100" in m["indicators"]


def test_land_reforms_bill_carried_and_commences(runs):
    sim = pickle.loads((runs["halted"] / "snapshots" / "1962-12" / "sim.pkl").read_bytes())
    rec = [r for r in sim.legislature.register if r["id"] == "land-reforms-1961"]
    assert rec and all(f["due"] == "1962-04" and f["state"] == "applied" for f in rec[0]["effects"])
    assert sim.state.hist["leg_status"]["pinned-land-reforms-1961"] == "act"


def test_check_and_approve_then_next_year_loads(runs):
    rows, out = year.cmd_check(runs["halted"])
    assert not [r for r in rows if r[0] == "error"] and out.is_file()
    dst = year.cmd_approve(runs["halted"])
    assert (dst / "sim.pkl").is_file() and (dst / "approved.json").is_file() and (cuts.APPROVED / "indicators.csv").is_file()
    sim, start = year.start_sim(1963, 1963, False)
    assert sim.state.label == "1962-12" and "approved v3 state 1962-12" in start[0]
    assert cuts.is_v3_cut("v3:1962-12") and sim.cut == "1961-12"
    # the loaded state continues like the run did
    ref = pickle.loads((runs["halted"] / "snapshots" / "1962-12" / "sim.pkl").read_bytes())
    assert sim.step()["gdp"] == ref.step()["gdp"]


def test_steer_items_apply_once(runs):
    sim = pickle.loads((runs["halted"] / "snapshots" / "1962-12" / "sim.pkl").read_bytes())
    steer = {"year": 1962, "directives": [{"id": "t-1", "set_param": "plan.scale", "value": 1.1, "from": "1963-01"}]}
    r1, r2 = year.apply_steer(sim, steer, "approved", 1962), year.apply_steer(sim, steer, "approved", 1962)
    assert len(r1) == 1 and r2 == []
    assert sum(c["from"] == "1963-01" for c in sim.levers.t["plan.scale"]["changes"]) == 1
