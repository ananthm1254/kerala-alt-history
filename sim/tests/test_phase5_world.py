"""T-0113 D16 phase 5 in the World (1956-01 to 1957-12 from the approved 1955 World, seed 1956): the shadow proof (the register computed in shadow changes no number), and the live
month (accounts close within the named residual, ledger invariants hold, nothing is left without a leg, households' invariants hold)."""
import math
from pathlib import Path

import pytest

from kerala_sim import paths, yamlcache
from kerala_sim.world import impact as I, runner as R, steer as S
from kerala_sim.world.canon import CanonSource

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
HAVE = (paths.RUNS / W1955).is_dir() and STEER.is_file()
pytestmark = [pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World and the scratch 1956 steering file")]

_cache: dict = {}


def _run_arm(tag: str, patch: dict, last: str = "1957-12", hook=None, overrides: dict | None = None) -> dict:
    if tag in _cache:
        return _cache[tag]
    orig_read = Path.read_text
    yamlcache.clear()
    I._install_override("phase567.yaml", {"phase5": patch})
    for fname, ov in (overrides or {}).items():
        I._install_override(fname, ov)
    try:
        st = S.load_file(STEER)
        st["start_from"] = str(paths.RUNS / W1955)
        w = S.load_world(st, 1956, runs_root=paths.RUNS)
        out = {"ind": {}, "legs": {}}
        orig_step = R.step_month

        def step(world, tick, *a, **k):
            if hook is not None:
                hook(world, tick)
            rec = orig_step(world, tick, *a, **k)
            out["ind"][tick.label] = dict(rec["indicators"])
            out.setdefault("credit", {})[tick.label] = dict(world.state.get("money", {}).get("credit") or {})
            out.setdefault("inv", {})[tick.label] = dict(world.state.get("investment", {}).get("month") or {})
            out["legs"][tick.label] = dict((world.state.get("ledger") or {}).get("month", {}).get("missing_legs") or {})
            return rec

        R.step_month = step
        try:
            R.run(w, S.first_label(w), last, canon_source=CanonSource(runs_root=paths.RUNS))
        finally:
            R.step_month = orig_step
        st_ = w.state                                              # only what the tests read: the whole state of eight arms in one worker was a memory error under -n auto
        out["state"] = {"econ": {"year": st_["econ"]["year"]}, "investment": st_.get("investment"), "accounts": st_.get("accounts"), "money": {"credit": (st_.get("money") or {}).get("credit")}}
        out["halt"] = w.halt
    finally:
        Path.read_text = orig_read
        yamlcache.clear()
    _cache[tag] = out
    return out


def run_arm(tag: str, *a, **k) -> dict:
    """Each arm is computed once per session by whichever xdist worker asks first (conftest.shared_once); the arms run in parallel on different workers."""
    from conftest import shared_once
    return shared_once(f"phase5:{tag}", lambda: _run_arm(tag, *a, **k))


def _same(a, b):
    if isinstance(a, float) and isinstance(b, float):
        return (math.isnan(a) and math.isnan(b)) or a == b
    return a == b


def test_shadow_changes_no_number():
    off = run_arm("off", {"shadow_from": 9999, "live_from": 9999})
    sh = run_arm("shadow", {"live_from": 9999})
    assert off["halt"] is None and sh["halt"] is None
    bad = [(lab, k) for lab, ind in off["ind"].items() for k, v in ind.items() if not k.startswith("inv_") and not _same(v, sh["ind"][lab].get(k))]
    assert not bad, bad[:10]
    assert sh["state"]["econ"]["year"]["gdp_crore"] == off["state"]["econ"]["year"]["gdp_crore"]
    assert "inv_total_lakh" in sh["ind"]["1957-06"] and "inv_total_lakh" not in sh["ind"]["1956-06"]


def test_live_accounts_close_and_invariants_hold():
    live = run_arm("live", {"live_from": 1957})
    assert live["halt"] is None                                      # the ledger's I-2 and the households' HH-1..3 raise inside the run
    assert all(not v for v in live["legs"].values()), {k: v for k, v in live["legs"].items() if v}
    for lab in ("1957-03", "1957-09"):
        pass
    acc = live["state"]["accounts"]["year"]
    e = acc["expenditure"]
    assert e["investment"] > 0.0 and abs(e["not_posted"]) < 0.03 * e["output"]          # spending equals output within the named residual (stock changes), here 3% of output
    assert "private investment is not posted (D15 phase 5)" not in acc["gaps"]
    sh = run_arm("shadow", {"live_from": 9999})
    assert sh["state"]["accounts"]["year"]["expenditure"]["investment"] == 0.0           # shadow: the books do not move
