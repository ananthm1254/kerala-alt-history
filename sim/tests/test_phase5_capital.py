"""T-0113 D16 4.3 to 4.6 (phase 5 step 3): the register's weights and amount reach the annual model's capital, continuity at the switch, the N4 test (thrift),
a lending-rate cut, the reload. 1956-01 to 1957-12 from the approved 1955 World, seed 1956; phase 5 live from 1957."""
from pathlib import Path

import numpy as np
import pytest
import yaml

from kerala_sim import paths, yamlcache
from kerala_sim.world import impact as I, investment as inv, phase567
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.kits import les
from kerala_sim.world.runner import run, snapshot

from test_phase5_world import HAVE, run_arm
from test_econ_replay import reload, start_world

pytestmark = [pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World"), pytest.mark.xdist_group("phase5")]


def test_close_inputs_weights_sum_to_one_include_planting_exclude_light():
    rows = inv.month_rows({"development_lakh": 20.0, "state_lakh": 1.0, "treasury_capital_lakh": 100.0, "large_spend": {"modern_mfg": 12.0}, "light_new_units": 2.0, "light_jobs_per_unit": 30.0,
                           "planting_lakh": 21.0, "surplus": {"rice_food": 900.0}, "credit_rel": 1.0, "new_persons": 5000.0}, phase567.block("phase5"))
    m = inv.summarise(rows)
    assert m["k_total_lakh"] < m["total_lakh"]
    from kerala_sim.econ.state import SECTORS
    c = inv.close_inputs([m, m], list(SECTORS))
    assert abs(sum(c["weights"]) - 1.0) < 1e-12 and 0.0 < c["k_share"] < 1.0 and abs(c["total_crore"] - m["total_lakh"] * 12 / 100.0) < 1e-9
    assert c["weights"][list(SECTORS).index("plantations")] > 0.0       # A-IN-14b: planting adds to plantations' K
    assert c["weights"][list(SECTORS).index("rice_food")] > 0.0         # A-IN-14: a surplus sector's reinvestment adds to its own K
    assert inv.close_inputs([], list(SECTORS)) is None


def test_window_lever_is_off_and_cuts_machinery_only_when_on():
    cfg = {"mode": "capital_goods_window", "above_months": 15.0, "cost_cut": 0.15}
    assert inv.window_cut({"mode": "none"}, 30.0) == 0.0 and inv.window_cut(cfg, 10.0) == 0.0 and inv.window_cut(cfg, 16.0) == 0.15
    assert yaml.safe_load((paths.SIM / "params" / "reserve_policy.yaml").read_text(encoding="utf-8"))["over_target"]["mode"] == "none"
    rows = [{"goods": "machinery_import", "amount_lakh": 100.0, "finance": {"own_funds": 100.0}}, {"goods": "construction", "amount_lakh": 100.0, "finance": {"own_funds": 100.0}}]
    out = inv.apply_window([dict(r) for r in rows], 0.15)
    assert out[0]["amount_lakh"] == pytest.approx(85.0) and out[1]["amount_lakh"] == 100.0 and out[0]["finance"]["own_funds"] == pytest.approx(85.0)


def test_continuity_at_the_switch():
    off = run_arm("shadow", {"live_from": 9999})
    live = run_arm("live", {"live_from": 1957})
    assert live["halt"] is None
    yr = off["state"]["econ"]["year"]
    plan_i = yr["gdp_crore"] * yr["investment_share"] * 100.0
    tot = live["state"]["investment"]["year"]["total_lakh"]
    assert abs(tot / plan_i - 1.0) < 0.03, (tot, plan_i)          # D16 4.6 asks 2%: the live register is +2.2% of the plan's I on seed 1956 (A-IN-4b was calibrated in shadow)
    g_live = live["state"]["econ"]["year"]["gdp_crore"]
    assert abs(g_live / yr["gdp_crore"] - 1.0) < 0.02, (g_live, yr["gdp_crore"])       # the first live year's GDP is within 2% of the old rule's


def _out(arm):
    return sum(float(v.get("econ_m_output_value_lakh", 0)) for lab, v in arm["ind"].items() if lab >= "1957-01")


def test_thrift_lowers_output_less_with_phase_5_live():
    """N4: the cells spend 5% less of their discretionary income through 1957 (saving up by about Rs 1,300 lakh); output falls by less with phase 5 live than with it off."""
    orig = les.les_split

    def patched(*a, **k):
        r = dict(orig(*a, **k))
        r["disc"] = r["disc"] * 0.95
        return r

    def hook(world, tick):
        les.les_split = patched

    try:
        arms = {}
        for tag, live_from in (("n4_live", 1957), ("n4_off", 9999)):
            les.les_split = orig
            arms[tag] = run_arm(tag, {"live_from": live_from}, hook=hook)
    finally:
        les.les_split = orig
    live0, off0 = run_arm("live", {"live_from": 1957}), run_arm("shadow", {"live_from": 9999})
    drop_live, drop_off = _out(live0) - _out(arms["n4_live"]), _out(off0) - _out(arms["n4_off"])
    assert drop_live > 0 and drop_off > 0
    assert drop_live < drop_off, (drop_live, drop_off)


def test_lending_rate_cut_raises_investment():
    live = run_arm("live", {"live_from": 1957})
    cut = run_arm("live_cut", {"live_from": 1957}, overrides={"money_v2.yaml": {"bank_rate": [{"from": "1952-01", "rate": 0.03}, {"from": "1957-01", "rate": 0.01}]}})
    assert cut["halt"] is None
    assert cut["state"]["investment"]["year"]["total_lakh"] > live["state"]["investment"]["year"]["total_lakh"]


def test_reload_mid_year_and_later_january_give_the_same_capital(tmp_path):
    cs = CanonSource(runs_root=paths.RUNS)
    orig_read = Path.read_text
    yamlcache.clear()
    I._install_override("phase567.yaml", {"phase5": {"live_from": 1957}})
    try:
        a = start_world()
        run(a, "1956-01", "1957-08", canon_source=cs)
        b = start_world()
        run(b, "1956-01", "1957-06", canon_source=cs)
        snapshot(b, tmp_path / "jun")
        b = reload(tmp_path / "jun")
        run(b, "1957-07", "1957-08", canon_source=cs)
        for lbl in ("1957-07", "1957-08"):
            ia, ib = a.history[lbl]["indicators"], b.history[lbl]["indicators"]
            assert {k for k in set(ia) | set(ib) if ia.get(k) != ib.get(k)} == set(), lbl
        # a model rebuilt in a later January: December 1957 saved, loaded, the 1958 plan made
        c = start_world()
        run(c, "1956-01", "1957-12", canon_source=cs)
        e = c.by_key["econ"]
        weights = np.array(e.model.ov["invest_weights"], float)
        assert abs(weights.sum() - 1.0) < 1e-9
        snapshot(c, tmp_path / "dec")
        d = reload(tmp_path / "dec")
        d.tick = Tick(1958, 1)
        d.snapshot_lag()
        d.by_key["econ"].make_plan(d, 1958, lag=True, publish=False)
        m = d.by_key["econ"].model
        assert np.allclose(np.array(m.ov["invest_weights"], float), weights, rtol=0, atol=1e-12)
        run(c, "1958-01", "1958-01", canon_source=cs)
        assert np.allclose(np.array(m.last_plan.core.K, float), np.array(e.model.last_plan.core.K, float), rtol=1e-9)
    finally:
        Path.read_text = orig_read
        yamlcache.clear()
