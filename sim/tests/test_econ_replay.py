"""T-0104 step 1: the econ replay store (A-EC-G8, framework review R1) and the cross-year reload.

Needs the approved 1955 World in the runs root and the scratch 1956 steering file (NOT CANON); skipped without them."""
import json
from pathlib import Path

import pytest

from kerala_sim import paths
from kerala_sim.econ import pipeline
from kerala_sim.world import steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import econ as econ_mod
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import make_world, run, snapshot
from kerala_sim.world.state import World

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
pytestmark = pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World and the scratch 1956 steering file")


def start_world() -> World:
    return S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)


def reload(folder: Path) -> World:
    w0 = make_world(seed=1956)
    w = World.load(folder, w0.engines, w0.modes)
    w.engines, w.owner = w0.engines, w0.owner
    w.streams = Streams.from_plain(json.loads((folder / "streams.json").read_text(encoding="utf-8")))
    w.steer = S.load_file(STEER)
    return w


def rebuilt_states(w: World, year: int):
    e = w.by_key["econ"]
    w.tick = Tick(year + 1, 1)
    w.snapshot_lag()
    e.make_plan(w, year + 1, lag=True, publish=False)
    return pipeline.annual(e.states).set_index("year")


def test_1955_rebuild_is_the_stored_revised_estimate():
    """The January 1956 rebuild of 1955: the replay puts back the inputs 1955 was planned with. It cannot equal the saved 540.90 (the saved
    figure was itself planned from a past rebuilt on econ's own path, the R1 fault); it equals the revised estimate, and is within 0.1 percent."""
    w0 = make_world(seed=1955)
    w = World.load(paths.RUNS / W1955, w0.engines, w0.modes)
    w.engines, w.owner = w0.engines, w0.owner
    saved = float(w.state["econ"]["year"]["gdp_crore"])
    ann = rebuilt_states(w, 1955)
    rev = json.loads((paths.SIM / "params" / "econ_revised_1952_1955.json").read_text(encoding="utf-8"))["rebuilt_with_replay"]
    assert float(ann.loc[1955, "gdp_crore"]) == pytest.approx(rev["1955"]["gdp_crore"], rel=1e-9)
    assert float(ann.loc[1955, "gdp_crore"]) == pytest.approx(saved, rel=1e-3)


@pytest.fixture(scope="module")
def lived(tmp_path_factory):
    """One 1956 run shared by the cross-year, debt and interest tests (each used to run its own 1956-01..12): the January checks, the December
    state and snapshot, and the 1957-01 debt are captured as the run goes; the tests only read them."""
    cs = CanonSource(runs_root=paths.RUNS)
    w = start_world()
    e, led = w.by_key["econ"], w.by_key["ledger"]
    out = {}
    run(w, "1956-01", "1956-01", canon_source=cs)
    out["replay_debt_1956"] = e.replay_debt[1956]
    out["jan_interest_planned"] = float(e.model.last_plan.fs.interest[0])
    run(w, "1956-02", "1956-12", canon_source=cs)
    out["halt"] = w.halt
    out["lived_gdp"] = float(w.state["econ"]["year"]["gdp_crore"])
    out["lived_growth"] = float(w.state["econ"]["year"]["real_growth_pct"])
    out["end_1956_debt"] = abs(float(led.ledger.balance("gov", "gov_debt_dom", sub="main")))
    out["posted_interest"] = sum(p["amount_lakh"] for r in w.history.values() for p in r["posts"]
                                 if p["kind"].startswith("interest:") and p["frm"] == "gov" and "instrument" not in p)
    out["dec"] = tmp = tmp_path_factory.mktemp("dec_1956") / "dec"
    snapshot(w, tmp)
    run(w, "1957-01", "1957-01", canon_source=cs)
    out["replay_debt_1957"] = e.replay_debt[1957]
    return out


@pytest.mark.xdist_group("econ_replay_1956")
def test_cross_year_reload_equals_the_lived_year(lived, monkeypatch):
    """Run 1956 through, save in December, load, make the 1957 plan: the rebuilt 1956 is the 1956 the run lived (1e-6); with the replay
    switched off it is not."""
    assert lived["halt"] is None
    ann = rebuilt_states(reload(lived["dec"]), 1956)
    assert float(ann.loc[1956, "gdp_crore"]) == pytest.approx(lived["lived_gdp"], rel=1e-6)
    assert float(ann.loc[1956, "real_growth_pct"]) == pytest.approx(lived["lived_growth"], rel=1e-6)
    real = econ_mod._load_adapters
    monkeypatch.setattr(econ_mod, "_load_adapters", lambda: {**real(), "econ": {**real()["econ"], "replay_plan_from": 9999}})
    off = rebuilt_states(reload(lived["dec"]), 1956)
    assert abs(float(off.loc[1956, "gdp_crore"]) - lived["lived_gdp"]) / lived["lived_gdp"] > 1e-6


def test_save_and_load_every_month_changes_nothing(tmp_path):
    """Framework review R2.2: January to April 1956 straight through against a save and load after every month: every indicator of every
    month identical, and econ's plan and budget. (Found missing before T-0104 step 4b: development's recapitalisation marker, labour's
    late units and its re-made plan after a load.)"""
    cs = CanonSource(runs_root=paths.RUNS)
    a = start_world()
    run(a, "1956-01", "1956-04", canon_source=cs)
    b = start_world()
    run(b, "1956-01", "1956-01", canon_source=cs)
    hist = {"1956-01": b.history["1956-01"]}
    for m in (2, 3, 4):
        snapshot(b, tmp_path / f"m{m}")
        b = reload(tmp_path / f"m{m}")
        run(b, f"1956-{m:02d}", f"1956-{m:02d}", canon_source=cs)
        hist[f"1956-{m:02d}"] = b.history[f"1956-{m:02d}"]
    for lbl, rec in hist.items():
        ia, ib = a.history[lbl]["indicators"], rec["indicators"]
        assert {k for k in set(ia) | set(ib) if ia.get(k) != ib.get(k)} == set(), lbl
    assert a.state["econ"]["budget"] == b.state["econ"]["budget"]


@pytest.mark.xdist_group("econ_replay_1956")
def test_debt_follows_the_ledger_from_1956(lived):
    """A-FL-5: econ plans 1956 with the ledger's end-1955 domestic debt (not its own 958 lakh), and 1957 with the ledger's end-1956 debt."""
    assert lived["replay_debt_1956"] * 100 > 2000            # the ledger's 2,418 lakh, not econ's 958
    assert lived["jan_interest_planned"] > 0.5               # interest follows the debt it is paid on
    assert lived["replay_debt_1957"] * 100 == pytest.approx(lived["end_1956_debt"], rel=1e-9)


@pytest.mark.xdist_group("econ_replay_1956")
def test_budget_interest_is_the_governments_service(lived):
    """A-FL-5b: the 1956 budget's interest line is the government's planned debt service; it is within 5 percent of the interest posted in 1956."""
    assert lived["jan_interest_planned"] * 100.0 == pytest.approx(lived["posted_interest"], rel=0.05)
