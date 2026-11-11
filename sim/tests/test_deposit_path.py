"""T-0108 step 2 (A-FL-10): the treasury pays growers in notes, so the notes in issue and the deposits do not drift one way."""
import pytest

from kerala_sim import paths
from kerala_sim.world import runner as R, steer as S
from kerala_sim.world.canon import CanonSource
from test_ledger_legs import CASH, _ledger, _post

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"


def test_treasury_pays_growers_in_notes_from_1956_not_before():
    for label, issued in (("1956-03", True), ("1955-12", False)):
        led = _ledger()
        led.label_hint = label
        led.apply([_post("trade:ration_procurement", "gov", "firm", 100.0)], label)
        firm_notes = led.balance("firm", "currency")
        if issued:
            assert firm_notes == pytest.approx(100.0 * CASH)
            assert led.balance("rbk", "currency") == pytest.approx(300.0 + 100.0 * CASH)      # the RBK issues them
        else:
            assert firm_notes == pytest.approx(0.0)
            assert led.balance("rbk", "currency") == pytest.approx(300.0)


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World")
def test_1956_deposits_swing_and_notes_hold_up():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    dep, notes = [], []
    orig = R.step_month

    def step(world, tick, *a, **k):
        rec = orig(world, tick, *a, **k)
        dep.append(float(world.state["money"]["credit"]["bank_deposits_lakh"]))
        notes.append(float(world.state["rbk"]["sheet"]["notes_lakh"]))
        return rec

    R.step_month = step
    try:
        R.run(w, S.first_label(w), "1956-12", canon_source=CanonSource(runs_root=paths.RUNS))
    finally:
        R.step_month = orig
    assert len(dep) == 12 and min(dep) > 0
    mean = sum(dep) / 12
    assert (max(dep) - min(dep)) / mean < 0.15                       # the within-year swing (A-FL-10 removed the one-way drain into deposits)
    assert min(notes) > 0 and abs(notes[-1] / notes[0] - 1) < 0.20   # notes in issue were running down 24% a year
