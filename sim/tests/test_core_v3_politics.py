"""Stage 3 checks: C18 (a ration price rise hurts labourer and worker approval more than business), C2 (poverty and unemployment have one writer each)."""
import csv
import re
from pathlib import Path

import numpy as np
import pytest

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build, load_state

PKG = Path(__file__).resolve().parents[1] / "kerala_sim" / "core_v3"
LEGACY_IND = Path("C:/Users/anant/kerala-alt-history/sim/runs/world-1961-01_1961-12-steer-s1961/indicators.csv")


@pytest.fixture(scope="module")
def state():
    return load_state()


@pytest.fixture(scope="module")
def runs(state):
    base = build(state=state, politics=True).run(8)
    lv = Levers.load()
    lv.set("ration.price", 21.3475 + 2.0, "1962-03")            # a ration price rise of Rs 2 a maund in March
    up = build(levers=lv, state=state, politics=True).run(8)
    return base, up


def test_c18_ration_price_rise_lowers_labourer_and_worker_approval_more_than_business(runs):
    base, up = runs
    for i in (3, 4):                                             # April and May: within three months of the rise
        d = (up[i]["approval_class"] - base[i]["approval_class"]) * 100.0
        labourer, worker, business, owner = d[2], d[3], d[5], d[0]
        assert labourer < business - 0.2 and worker < business - 0.2, (up[i]["label"], d)
        assert labourer < 0 and worker < 0
        assert up[i]["approval"] < base[i]["approval"]
    # no rise, no difference before March
    assert abs(up[0]["approval"] - base[0]["approval"]) < 1e-12 and abs(up[1]["approval"] - base[1]["approval"]) < 1e-12


def test_cutover_approval_matches_the_world(runs):
    base, _ = runs
    rows = list(csv.DictReader(open(LEGACY_IND, encoding="utf-8")))
    legacy = float([r for r in rows if r["period"] == "1961-12"][0]["govt_approval_pct"])
    assert abs(100 * base[0]["approval"] - legacy) < 3.0, (base[0]["approval"], legacy)


def test_c2_poverty_and_unemployment_have_one_writer_each():
    pat_pov = re.compile(r'm\["poverty"\]\s*=|\["poverty"\]\s*=[^=]')
    pat_un = re.compile(r'(m\["unemp_rate"\]\s*=[^=])|(c\.unemployed\s*=)|(c\.labour_force,\s*c\.employed,\s*c\.unemployed\s*=)|(\.unemployed\s*=[^=])')
    pov_w, un_w = [], []
    for f in PKG.glob("*.py"):
        txt = f.read_text(encoding="utf-8")
        if pat_pov.search(txt):
            pov_w.append(f.name)
        if pat_un.search(txt):
            un_w.append(f.name)
    # One writer per mode: households.py on v3's own economy (econ_rs.mode 0 and 1); econ_rs_core.py when the Rust engine owns the economy (mode 2, V3-287),
    # where households is among the cores `mode2_order` skips (ECON_STEPS), so no month has two writers.
    assert pov_w == ["econ_rs_core.py", "households.py"], pov_w
    assert un_w == ["econ_rs_core.py", "households.py"], un_w
    from kerala_sim.core_v3 import tick
    assert any(n.startswith("households.") for n in tick.ECON_STEPS), tick.ECON_STEPS
    # the politics core reads them only: it writes nothing named poverty or unemployment
    txt = (PKG / "politics_core.py").read_text(encoding="utf-8")
    assert "poverty" not in txt.replace("poverty_", "") or '["poverty"] =' not in txt
