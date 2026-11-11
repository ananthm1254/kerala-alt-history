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
STEER = paths.ROOT / "collab" / "scratch" / "T-0104" / "steer-1956.yaml"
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


def test_cross_year_reload_equals_the_lived_year(tmp_path, monkeypatch):
    """Run 1956 through, save in December, load, make the 1957 plan: the rebuilt 1956 is the 1956 the run lived (1e-6); with the replay
    switched off it is not."""
    w = start_world()
    run(w, "1956-01", "1956-12", canon_source=CanonSource(runs_root=paths.RUNS))
    assert w.halt is None
    lived = float(w.state["econ"]["year"]["gdp_crore"])
    lived_growth = float(w.state["econ"]["year"]["real_growth_pct"])
    snapshot(w, tmp_path / "dec")
    ann = rebuilt_states(reload(tmp_path / "dec"), 1956)
    assert float(ann.loc[1956, "gdp_crore"]) == pytest.approx(lived, rel=1e-6)
    assert float(ann.loc[1956, "real_growth_pct"]) == pytest.approx(lived_growth, rel=1e-6)
    real = econ_mod._load_adapters
    monkeypatch.setattr(econ_mod, "_load_adapters", lambda: {**real(), "econ": {**real()["econ"], "replay_plan_from": 9999}})
    off = rebuilt_states(reload(tmp_path / "dec"), 1956)
    assert abs(float(off.loc[1956, "gdp_crore"]) - lived) / lived > 1e-6


# Found by this test, present before T-0104 (checked on the unchanged code): a save and load between January and February 1956 changes
# these five indicators, none of them econ's (development's industry joint-venture account and spending, labour's unemployment, and the
# two government net-lending lines that read them). Not fixed here; reported to Claude.
KNOWN_RELOAD_GAPS = {"labour_unemployment_pct", "dev_account_industry_jv_lakh", "dev_spent_lakh", "ledger_gov_net_lending_lakh", "acc_gov_net_lending_lakh"}


def test_save_and_load_between_months_changes_nothing_in_econ(tmp_path):
    """Jan-Feb 1956 straight through against a save and load between them: the same February but for the known non-econ gaps; econ's plan,
    budget and the price level are identical."""
    a = start_world()
    run(a, "1956-01", "1956-02", canon_source=CanonSource(runs_root=paths.RUNS))
    b = start_world()
    run(b, "1956-01", "1956-01", canon_source=CanonSource(runs_root=paths.RUNS))
    snapshot(b, tmp_path / "jan")
    b = reload(tmp_path / "jan")
    run(b, "1956-02", "1956-02", canon_source=CanonSource(runs_root=paths.RUNS))
    ia, ib = a.history["1956-02"]["indicators"], b.history["1956-02"]["indicators"]
    assert {k for k in ia if ia[k] != ib.get(k)} <= KNOWN_RELOAD_GAPS
    assert a.state["econ"]["budget"] == b.state["econ"]["budget"]
    assert ia["cpi_1939_100"] == ib["cpi_1939_100"]
    pa, pb = (x.by_key["econ"].plan_view(x, 1956, replan=True) for x in (a, b))
    assert float(pa.plan.Y.sum()) == float(pb.plan.Y.sum())


def test_debt_follows_the_ledger_from_1956():
    """A-FL-5: econ plans 1956 with the ledger's end-1955 domestic debt (not its own 958 lakh), and 1957 with the ledger's end-1956 debt."""
    w = start_world()
    e, led = w.by_key["econ"], w.by_key["ledger"]
    cs = CanonSource(runs_root=paths.RUNS)
    run(w, "1956-01", "1956-01", canon_source=cs)
    assert e.replay_debt[1956] * 100 > 2000                 # the ledger's 2,418 lakh, not econ's 958
    assert float(e.model.last_plan.fs.interest[0]) > 0.5     # interest follows the debt it is paid on
    run(w, "1956-02", "1956-12", canon_source=cs)
    end_1956 = abs(float(led.ledger.balance("gov", "gov_debt_dom", sub="main")))
    run(w, "1957-01", "1957-01", canon_source=cs)
    assert e.replay_debt[1957] * 100 == pytest.approx(end_1956, rel=1e-9)
