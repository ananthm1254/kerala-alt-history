"""T-0125 step 1 (G1, A-DM-B1): from 1957 the native fertility is the A-CO11 calibration; the approved years keep the 1949-51 level."""
from __future__ import annotations

import numpy as np

from kerala_sim.world.engines.demography import Demography, load_conditioning


def _engine():
    e = Demography()
    e.core = type("C", (), {"cond": load_conditioning()["demography"]})()
    return e


def test_1957_on_is_unit_and_earlier_native_years_keep_the_canon_level():
    e = _engine()
    for y in (1957, 1958, 1962):
        assert np.allclose(e._native_level(y).fert, 1.0)
    for y in (1952, 1956):
        assert e._native_level(y).fert.mean() > 1.05


def test_status_quo_1957_birth_rate_is_inside_the_calibration_band():
    from pathlib import Path
    from kerala_sim import paths
    from kerala_sim.world import steer as S
    from kerala_sim.world.canon import CanonSource
    from kerala_sim.world.runner import run
    st = S.load(1957)
    w = S.load_world(st, 1957, runs_root=Path(paths.RUNS))
    run(w, S.first_label(w), "1957-01", canon_source=CanonSource(runs_root=Path(paths.RUNS)))
    cbr = w.history["1957-01"]["indicators"]["demog_cbr_ann"]
    assert 38.0 <= cbr <= 40.5
