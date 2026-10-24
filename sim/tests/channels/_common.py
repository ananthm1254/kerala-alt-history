"""Shared helpers for the channel tests (T-0044). Every module c_<id>.py exposes build(tmp_path) ->
(world, perturb, measure, expected_sign): `world` is the 1951 World stepped to the month before the stated one,
`perturb(world)` changes the `from` side, `measure(world)` steps the stated month and reads the `to` side as
{name: value}; `expected_sign` is {name: +1 or -1}. A module may also set EXPECT_RATIO = {name: ratio}."""
from __future__ import annotations

import sys

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels

PERIODS_DIR = str(paths.SIM / "periods")
if PERIODS_DIR not in sys.path:
    sys.path.insert(0, PERIODS_DIR)
import y1951 as K

START = "1951-03"


def step(world, label: str) -> dict:
    return runner.step_month(world, Tick(int(label[:4]), int(label[5:7])), canon_source=CanonSource())


def prev(label: str) -> str:
    y, m = int(label[:4]), int(label[5:7])
    return f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"


def world_before(label: str, seed: int = 1951):
    """The saved 1950 World (state at the end of 1951-02) stepped through the month before `label`."""
    w = K.load_world(seed)
    if label > START:
        for lbl in labels(START, prev(label)):
            step(w, lbl)
    return w


def after_step(world, key: str, fn) -> None:
    """Run fn(world) right after engine `key` steps (a test-side perturbation of what that engine just wrote)."""
    eng = world.by_key[key]
    original = eng.step

    def wrapped(w, tick, due, rng):
        result = original(w, tick, due, rng)
        fn(w)
        return result

    eng.step = wrapped
