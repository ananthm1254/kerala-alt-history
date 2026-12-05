"""1963 builds, Python track (V3-340 and after): A9 the Rust Treasury on the June halt card, A13 year_annual, A11 the steer spend route, A15 drawn
medals, A16 Senate reapportionment, A4 and A3. Needs the approved 1962 pickle (`runs/v3-approved/1962-12/sim.pkl`, not committed)."""
import json
import pickle
import tempfile
from pathlib import Path

import pytest

import kerala_sim.core_v3.year as Y
from kerala_sim.core_v3 import budget_rs, econ_rs_core

APPROVED = Path(__file__).resolve().parents[1] / "runs" / "v3-approved" / "1962-12" / "sim.pkl"
needs = pytest.mark.skipif(not APPROVED.is_file(), reason="approved 1962 pickle not present")


def load():
    return pickle.loads(APPROVED.read_bytes())


@needs
def test_sync_levers_adds_new_switches_to_an_approved_table():
    sim = load()
    sim.levers.t.pop("year.halt.rs_budget", None)
    added = Y.sync_levers(sim)
    assert "year.halt.rs_budget" in added
    assert float(sim.levers.at("year.halt.rs_budget", "1963-06")) == 1.0 and float(sim.levers.at("year.halt.rs_budget", "1962-06")) == 0.0
    before = float(sim.L("econ_rs.mode"))
    assert Y.sync_levers(sim) == [] and float(sim.L("econ_rs.mode")) == before


@needs
def test_a9_budget_preview_reads_the_rust_treasury_and_leaves_the_sim_alone():
    sim = load()
    label = sim.state.label
    n_hist = len(sim.state.hist["fy_rs"])
    b = budget_rs.preview(sim, 12)
    assert sim.state.label == label and len(sim.state.hist["fy_rs"]) == n_hist          # the copy was stepped, not the sim
    assert econ_rs_core._write.__name__ == "_write"                                       # the wrapper is put back
    assert b["months"] == 12
    assert 3000 < b["revenue"] < 15000 and 5000 < b["spending"] < 20000                   # lakh, a year of the 1962-63 Treasury, never 0
    assert abs(sum(b["spending_heads"].values()) + b["spending_other"] - b["spending"]) < 1e-6
    assert abs(sum(b["revenue_heads"].values()) - b["revenue"]) < 1e-6
    assert abs(b["deficit"] - (b["spending"] - b["revenue"])) < 1e-6
    assert len(b["cover_path"]) == 12 and b["cover_min"] <= min(b["cover_path"]) + 1e-9
    assert b["plan_purchases"] > 0


@needs
def test_a9_halt_card_shows_the_draft_budget_not_zero():
    sim = load()
    Y.sync_levers(sim)
    sim.levers.set("year.halt.rs_budget", 1, sim.state.label)                              # the dated switch (1963-01) held from this month
    rec = sim.step()                                                                        # 1963-01
    with tempfile.TemporaryDirectory() as d:
        card = Y.halt_card(sim, rec, [("session", "the budget halt")], Path(d))
        txt = card.read_text(encoding="utf-8")
        assert "Draft budget" in txt and "Public wage bill" in txt and "Reserve cover over the 12 months" in txt
        assert "revenue 0;" not in txt
        j = json.loads((Path(d) / "halts" / f"{sim.state.label}-budget.json").read_text(encoding="utf-8"))
        assert j["revenue"] > 3000
    # switched off: the old v3 preview
    sim.levers.set("year.halt.rs_budget", 0, sim.state.label)
    with tempfile.TemporaryDirectory() as d:
        txt = Y.halt_card(sim, rec, [("session", "x")], Path(d)).read_text(encoding="utf-8")
        assert "Budget preview (the last six months" in txt
