"""T-0049 smoke test: a fast slice of backtests/bt_phaseA_1949_51.py.

Part 1 for 1951-03..1951-05 (ledger and demography), and a fresh run 1947-08..1950-03 for econ_m: on the replay path
econ_m is inactive (the 1951 plan is not saved with the World; see REPORT_phaseA_1949_51.md), so its posts are checked
where it is active."""
from __future__ import annotations

import math
import sys
import time

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource

BT = str(paths.SIM / "backtests")
if BT not in sys.path:
    sys.path.insert(0, BT)
import bt_phaseA_1949_51 as B  # noqa: E402


def test_phaseA_backtest_quick():
    import y1951 as K
    t0 = time.time()
    w = K.load_world(1951)
    w.run_id = "world-run"
    per: dict = {}
    B.step_range(w, "1951-03", "1951-05", CanonSource(), per)
    assert list(per) == ["1951-03", "1951-04", "1951-05"]
    for lbl, m in per.items():
        assert m["ledger_active"], lbl                      # Ledger.check raised nothing and the month is on the books
        assert all(math.isfinite(v) for v in m["i3"].values()), lbl
        assert m["negative_stocks"] == [], lbl
        d = m["demog_ind"]
        assert d and all(math.isfinite(float(v)) for v in d.values()), lbl
    N = w.by_key["demography"].core.N
    assert N is not None and math.isfinite(float(N.sum())) and float(N.min()) >= 0.0

    saved = dict(eco.WPI_ANCHORS)
    try:
        w2 = runner.make_world(seed=B.SEED)
        per2: dict = {}
        B.step_range(w2, "1947-08", "1950-03", CanonSource(), per2)
    finally:
        eco.WPI_ANCHORS.clear(); eco.WPI_ANCHORS.update(saved)
    posted = [l for l, m in per2.items() if m["econ_m_posts"]]
    assert len(posted) >= 2, posted
    assert time.time() - t0 < 60
