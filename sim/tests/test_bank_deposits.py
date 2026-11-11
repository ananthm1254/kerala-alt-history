"""T-0104 step 4 (A-BK-9b): from 1956 the bank deposit base moves by the ledger's monthly change in household and firm deposits."""
import pytest

from kerala_sim import paths
from kerala_sim.world import steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.runner import step_month

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.ROOT / "collab" / "scratch" / "T-0104" / "steer-1956.yaml"


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World and the scratch steering file")
def test_deposits_follow_the_posted_flows():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    cs = CanonSource(runs_root=paths.RUNS)
    led = w.by_key["ledger"]
    dep, ledger_dep, fails = {}, {}, {}
    for m in range(1, 7):
        step_month(w, Tick(1956, m), canon_source=cs)
        lbl = f"1956-{m:02d}"
        dep[m] = float(w.state["money"]["credit"]["bank_deposits_lakh"])
        ledger_dep[m] = led.ledger.balance("hh", "deposits", sub="main") + led.ledger.balance("firm", "deposits", sub="main")
        fails[m] = w.history[lbl]["indicators"].get("bank_failures", 0)
    checked = 0
    for m in range(3, 7):                       # month m reads the ledger as closed at m-1; its first reading (January) moves by 0
        if fails[m] or fails.get(m - 1):
            continue
        assert dep[m] - dep[m - 1] == pytest.approx(ledger_dep[m - 1] - ledger_dep[m - 2], abs=1e-6)
        checked += 1
    assert checked >= 2
