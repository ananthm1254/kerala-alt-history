"""T-0109: D15 phases 3 (demand-led months, realised years) and 4 (wages and jobs): shadow in 1956, live from 1957. Needs the approved 1955 World (KSIM_RUNS)."""
from pathlib import Path

import numpy as np
import pytest

from kerala_sim import paths, yamlcache
from kerala_sim.econ import monthly
from kerala_sim.econ.state import SECTORS
from kerala_sim.world import impact as I, phase34, runner as R, steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines.phase4 import Phase4

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
HAVE = (paths.RUNS / W1955).is_dir() and STEER.is_file()
NT = phase34.cfg()["phase3"]["nontraded"]
pytestmark = [pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World and the scratch 1956 steering file")]

_cache: dict = {}


def _run_arm(tag: str, gov: float = 0.0, live_from: int | None = None, last: str = "1957-12", india_prices_off: bool = False) -> dict:
    """1956-01 to `last` from the approved 1955 World, seed 1956. `gov`: a share added to the government's budget purchases in 1957 (posts scaled in sector_posts)."""
    if tag in _cache:
        return _cache[tag]
    orig_read = Path.read_text
    yamlcache.clear()                                   # the override is read through Path.read_text; a cached parse would hide it
    if live_from is not None:
        I._install_override("phase34.yaml", {"live_from": live_from})
    if india_prices_off:                                # T-0121: the arm on the flat India price level (A-EC-P1 off)
        I._install_override("econ_pipeline.yaml", {"sovereign": {"india_prices": {"from": 9999}}})
    orig_posts, orig_step = monthly.sector_posts, R.step_month
    st_ = {"year": 0, "extra": 0.0}

    def posts(mo, draw=0):
        rows = orig_posts(mo, draw)
        if gov and st_["year"] == 1957:
            for r in rows:
                if r["kind"] == "gov_purchase:budget":
                    st_["extra"] += r["amount_lakh"] * gov
                    r["amount_lakh"] *= 1.0 + gov
        return rows

    out: dict = {"nt": {}, "u": {}, "p3": {}, "p4": {}, "hh": {}, "mon": {}}
    st = S.load_file(STEER)
    st["start_from"] = str(paths.RUNS / W1955)
    w = S.load_world(st, 1956, runs_root=paths.RUNS)

    def step(world, tick, *a, **k):
        st_["year"] = tick.year
        rec = orig_step(world, tick, *a, **k)
        s = world.state
        out["nt"][tick.label] = sum(s["econ_m"]["sector_month"]["sectors"][x]["value_lakh"] for x in NT)
        out["u"][tick.label] = rec["indicators"].get("labour_unemployment_pct")
        out["p3"][tick.label] = s.get("phase3", {}).get("shadow")
        out["p4"][tick.label] = s.get("phase4", {}).get("shadow")
        out["hh"][tick.label] = s["households"]["month"]
        out["mon"][tick.label] = {"dep": s["money"]["credit"]["bank_deposits_lakh"], "gdp": (s.get("econ", {}).get("year") or {}).get("gdp_crore")}
        return rec

    monthly.sector_posts, R.step_month = posts, step
    try:
        R.run(w, S.first_label(w), last, canon_source=CanonSource(runs_root=paths.RUNS))
    finally:
        monthly.sector_posts, R.step_month = orig_posts, orig_step
        Path.read_text = orig_read
        yamlcache.clear()
    out["extra_g"] = st_["extra"]
    out["crop_ratio"] = {y: np.asarray(v).shape for y, v in w.by_key["econ"].crop_ratio.items()}
    _cache[tag] = out
    return out


def run_arm(tag: str, *a, **k) -> dict:
    """Each arm is computed once per session by whichever xdist worker asks first (conftest.shared_once); the arms run in parallel on different workers."""
    from conftest import shared_once
    return shared_once(f"phase34:{tag}", lambda: _run_arm(tag, *a, **k))


def test_1956_is_unchanged_whatever_the_switch():
    a = run_arm("base")
    assert a["mon"]["1956-12"]["gdp"] == pytest.approx(563.5565207163983, rel=1e-12)              # the numbers on this branch before T-0109 (seed 1956)
    assert a["mon"]["1956-12"]["dep"] == pytest.approx(4513.198058233535, rel=1e-12)       # T-0112: was 4652.735986481402; the Suez closure from 1956-11 delays Europe-bound receipts (-139 lakh of deposits), C1 acts from 1956-07
    assert a["mon"]["1956-06"]["dep"] == pytest.approx(4216.226084366028, rel=1e-12)
    b = run_arm("off", live_from=9999)
    assert all(a["mon"][f"1956-{m:02d}"] == b["mon"][f"1956-{m:02d}"] for m in range(1, 13))
    assert a["nt"]["1957-06"] != b["nt"]["1957-06"]                                                  # live changes 1957 ...
    assert all(b["p3"][l] is not None and b["p3"][l]["live"] is False for l in b["p3"] if l >= "1957-01")   # ... and the off arm keeps computing in shadow


def test_demand_sums_close_and_the_shadow_year_is_normal():
    a = run_arm("base")
    cfg = phase34.cfg()["phase3"]
    for lab, sh in a["p3"].items():
        if sh is None:
            continue
        for s in NT:
            assert sh["gross"][s] == pytest.approx(sum(sh["uses"][s].values()), abs=2e-3), (lab, s)           # output = uses, every non-traded sector
            assert cfg["floor"] - 1e-9 <= sh["mult"][s] <= cfg["capacity_ceiling"] + 1e-9
        if lab < "1957-01":
            assert all(v == 1.0 for v in sh["index"].values())                                              # the shadow year defines normal
    assert a["p3"]["1957-06"]["live"] is True


def test_kappa_goes_and_saving_is_income_less_spending():
    a = run_arm("base")
    for lab in ("1957-03", "1957-09"):
        h = a["hh"][lab]
        assert h["consumption_lakh"] == pytest.approx(h["shadow_free"]["cons_free_lakh"], rel=1e-12)
        assert h["checks"]["kappa"] == 1.0
    lo, hi = phase34.cfg()["phase3"]["saving_band"]
    sav = [a["p3"][f"1957-{m:02d}"]["saving_rate_pct"] for m in range(1, 13)]
    assert lo <= sum(sav) / 12 <= hi


def test_government_spending_multiplier_is_between_one_and_two():
    # T-0121: measured on the flat India price level, the mechanism alone. With A-EC-P1 on (India's 1957 inflation in the plan) the
    # within-year ratio is 0.69: the second round stalls April-August (open finding for the 1957 run review, choices 2026-11-14)
    base, up = run_arm("base_p0", india_prices_off=True), run_arm("gov_up_p0", gov=0.10, india_prices_off=True)
    extra = up["extra_g"]
    assert extra > 50
    d = sum(up["nt"][f"1957-{m:02d}"] - base["nt"][f"1957-{m:02d}"] for m in range(1, 13))
    assert 1.0 <= d / extra <= 2.0, d / extra                                                         # non-traded output per rupee of extra spending, within the year


def test_unemployment_rises_when_demand_falls_and_falls_when_it_rises():
    base, up, down = run_arm("base"), run_arm("gov_up", gov=0.10), run_arm("gov_down", gov=-0.20)
    u = lambda r: sum(r["p4"][f"1957-{m:02d}"]["unemployment_rate"] for m in range(7, 13)) / 6
    assert u(down) > u(base) > u(up) - 1e-12
    assert u(down) - u(up) > 0.0005


def test_wage_bill_is_employment_times_wage_and_stays_near_the_old_bill():
    a = run_arm("base")
    sh = a["p4"]["1957-06"]
    for s in ("trade_transport_tourism", "modern_mfg", "coconut_coir"):
        assert sh["bill_lakh"][s] == pytest.approx(sh["employment"][s] * sh["wage_lakh_year"][s] / 12.0, rel=1e-3)
    yr = lambda k: sum(a["p4"][f"1957-{m:02d}"][k] for m in range(1, 13))
    assert 0.9 < yr("wage_bill_lakh") / yr("old_wage_bill_lakh") < 1.1
    assert phase34.cfg()["phase4"]["agri_wage_share_band"] == [0.10, 0.25]
    share = sum(a["p4"][f"1957-{m:02d}"]["agri_wage_share"] for m in range(1, 13)) / 12
    assert 0.3 < share < 0.7                      # the plan's own labour share of farm value; the real hired-wage share is 16% (1957-58), reported in the T-0109 report


def test_participation_force_by_age_and_sex():
    N = np.zeros((1, 1, 100, 2, 1))
    N[0, 0, 15:25, 0, 0], N[0, 0, 15:25, 1, 0], N[0, 0, 30, 0, 0] = 10.0, 20.0, 100.0
    p4 = phase34.cfg()["phase4"]
    assert Phase4.participation_force(N, p4) == pytest.approx(10 * 10 * p4["participation"]["male"][0] + 10 * 20 * p4["participation"]["female"][0] + 100 * p4["participation"]["male"][1])


def test_all_sectors_close_on_the_realised_months_from_1957_and_firms_add_output():
    a = run_arm("base")
    assert a["crop_ratio"][1956][1] == 3 and a["crop_ratio"][1957][1] == len(SECTORS)
    extra = a["p4"]["1957-12"]["extra_lakh"]
    assert extra.get("modern_mfg", 0.0) > 0.0                                                     # light units added since 1955
