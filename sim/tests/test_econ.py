"""Economic engine tests (E0 framework). Run from sim/:  ../.venv/Scripts/python -m pytest tests/test_econ.py -q"""
import numpy as np
import pandas as pd
import pytest

from kerala_sim.econ import accounts
from kerala_sim.econ.__main__ import main
from kerala_sim.econ.state import FIELDS, Dims, EconState


# ------------------------------------------------------------------------------------------------ E0-1 state
def test_zero_state_shapes_and_roundtrip(tmp_path):
    s = EconState.zeros(1948, Dims(D=3), note="x")
    assert all(s[k].shape == Dims(D=3).shape(FIELDS[k][0]) and s[k].dtype == np.float64 for k in FIELDS)
    s["gva"] = np.random.default_rng(1).random(s["gva"].shape)
    p = s.save(tmp_path / "st")
    assert p.suffix == ".npz" and (tmp_path / "st.json").exists()
    t = EconState.load(tmp_path / "st")
    assert t.year == 1948 and t.dims == s.dims and t.meta == {"note": "x"}
    assert np.array_equal(t["gva"], s["gva"])


def test_setitem_checks_shape_and_name():
    s = EconState.zeros()
    with pytest.raises(ValueError):
        s["gva"] = np.zeros((1, 2, 3))
    with pytest.raises(KeyError):
        s["nonsense"] = 1.0


def test_zero_state_passes_invariants():
    accounts.check_all(EconState.zeros(), EconState.zeros())


def _balanced():
    s = EconState.zeros()
    sam = np.zeros((1, 6, 6))
    sam[0, 0, 1], sam[0, 1, 4], sam[0, 4, 0] = 10.0, 10.0, 10.0     # a closed circuit
    s["sam"] = sam
    return s


def test_sam_imbalance_raises():
    s = _balanced()
    accounts.check_sam(s)
    s["sam"][0, 2, 3] += 1.0
    with pytest.raises(accounts.InvariantError):
        accounts.check_sam(s)


def test_stock_flow_identity():
    prev, new = EconState.zeros(1947), EconState.zeros(1948)
    new["saving"][0, :2] = [5.0, 2.0]
    new["investment"][0, :2] = [1.0, 6.0]
    new["saving"][0, 5], new["investment"][0, 5] = 0.0, 0.0
    new["investment"][0, 5] = 0.0
    new["saving"][0, 5] = 0.0
    new["nfa"][0] = new["saving"][0] - new["investment"][0]
    new["nfa"][0, 5] -= new["nfa"][0].sum()           # the rest of the world takes the balance
    new["saving"][0, 5] = new["nfa"][0, 5]
    accounts.check_stocks(prev, new)
    new["nfa"][0, 0] += 0.5
    with pytest.raises(accounts.InvariantError):
        accounts.check_stocks(prev, new)


def test_regions_sum_to_national():
    s = EconState.zeros()
    s["gva"] = np.random.default_rng(2).random(s["gva"].shape) * 100
    s["gva_nat"] = s["gva"].sum(axis=1)
    accounts.check_regions(s)
    s["gva_nat"][0, 0] += 1.0
    with pytest.raises(accounts.InvariantError):
        accounts.check_regions(s)


def test_cli_run_zero_and_budget(capsys):
    assert main(["run", "--zero"]) == 0
    assert main(["budget", "--year", "1949"]) == 0               # built in E1-2
    assert "Kerala budget ME 1125" in capsys.readouterr().out
    assert main(["budget"]) == 2


# ------------------------------------------------------------------------------------------------ E0-2 inputs
from kerala_sim.econ import inputs  # noqa: E402


def test_digest_size_units_sources():
    assert inputs.DIGEST.stat().st_size < 2_000_000
    d = inputs.load()
    assert set(d.group.unique()) == set(inputs.GROUPS)
    assert d.unit.notna().all() and d.source.notna().all() and d.value.notna().all()


def test_digest_has_what_e1_needs():
    assert inputs.series("Rubber, RSS3", "WLD").loc[1980] > 0
    assert inputs.series("Coconut oil", "WLD").index.min() <= 1960
    assert inputs.series("Crude oil, average", "WLD").index.max() >= 2020
    assert inputs.series("crude_oil_price_money_of_day", "WLD").index.min() < 1900     # oil back to the 1860s
    assert inputs.series("ctfp", "USA").loc[1990] > 0 and inputs.series("hc", "IND").loc[2000] > 1
    assert inputs.series("wpi_1914_base", "IND").loc[1939] > 0
    assert len(inputs.series("nas:Gross Domestic Product|constant|2011-12|Back", "IND")) > 50
    assert inputs.series("state_income_const1960:Agriculture", "KERALA").index.min() == 1950
    assert any("gsva" in s for s in inputs.find("gsva"))
    assert "Thiruvananthapuram" in inputs.regions("gdva_const2011:1 Agriculture, forestry and fishing")
    assert len(inputs.find("emigrants")) >= 1 and len(inputs.find("installed_capacity")) >= 1
    assert inputs.series("UNE_2EAP_RT:AGE_YTHADULT_YGE15", "IND").iloc[-1] > 0
    assert inputs.series("workers_remittances", "LKA").size > 5
    assert inputs.unit_value("0904", "IND").median() > 100          # pepper, US$ per tonne


def test_inputs_errors_and_meta():
    unit, src = inputs.meta("Rubber, RSS3", "WLD")
    assert "kg" in unit and "Pink Sheet" in src
    with pytest.raises(KeyError):
        inputs.series("no such series")


# ------------------------------------------------------------------------------------------------ E0-3 regions
from kerala_sim.econ import regions  # noqa: E402
from kerala_sim.econ.state import SECTORS  # noqa: E402


def test_shares_sum_to_one_per_region_and_sector():
    m = regions.build(1948)
    for r in range(4):
        k = (m.taluks.region == r).to_numpy()
        assert np.allclose(m.share[k].sum(axis=0), 1.0)
    assert m.R == 5 and (m.taluks.region < 4).all()                 # islands off by default
    m1 = regions.build(1948, n=1)
    assert m1.names == ("Kerala",) and np.allclose(m1.share.sum(axis=0), 1.0)


def test_downscaling_adds_back_and_districts_sum():
    m = regions.build(1960)
    x = np.random.default_rng(3).random((5, len(SECTORS))) * 100
    x[4] = 0.0
    tv, dv = m.taluk_values(x), m.district_values(x)
    assert np.allclose(tv.sum().to_numpy(), x.sum(axis=0))
    assert np.allclose(dv.sum().to_numpy(), x.sum(axis=0))
    M = m.downscale_matrix()
    assert np.allclose(np.einsum("trs,rs->ts", M, x), tv.to_numpy())
    # a rich-in-fishing district gets more fish than its population share alone would give
    assert dv.loc["Ernakulam", "fisheries"] / dv["fisheries"].sum() > dv.loc["Ernakulam", "rice_food"] / dv["rice_food"].sum() / 2


def test_islands_flag_off_rejects_output_and_on_adds_region():
    x = np.ones((5, len(SECTORS)))
    with pytest.raises(ValueError):
        regions.build(1948).taluk_values(x)
    m = regions.build(1948, islands=True)
    assert np.allclose(m.taluk_values(x).sum().to_numpy(), x.sum(axis=0))
    ps = m.region_pop_share()
    assert abs(ps[4] - regions.ISLANDS_POP_SHARE) < 1e-9 and abs(ps.sum() - 1) < 1e-12
    assert regions.build(1948).region_pop_share()[4] == 0.0


def test_geography_change_log_moves_the_map():
    base = regions.build(1950)
    ch = [{"id": "t-1", "year": 1949, "op": "taluk_transfer", "taluk_id": 5650, "division": "malabar", "approved": True}]
    moved = regions.build(1950, changes=ch)                          # Chittur, Cochin -> Malabar
    assert regions.build(1948, changes=ch).taluks.set_index("taluk_id").region.loc[5650] == 1   # before the edit
    assert base.taluks.set_index("taluk_id").region.loc[5650] == 1
    assert moved.taluks.set_index("taluk_id").region.loc[5650] == 2
    assert moved.region_pop_share()[1] < base.region_pop_share()[1]
    x = np.ones((5, len(SECTORS))); x[4] = 0
    assert moved.district_values(x).loc["Palakkad", "modern_mfg"] != base.district_values(x).loc["Palakkad", "modern_mfg"]


# ------------------------------------------------------------------------------------------------ E0-4 legacy
import json as _json  # noqa: E402

from kerala_sim.econ import legacy  # noqa: E402
from kerala_sim.paths import RUNS  # noqa: E402

HAVE_RUN = (RUNS / legacy.CANON_RUN / "months.json").exists() and (RUNS / legacy.PREVIEW / "kickoff.json").exists()
needs_run = pytest.mark.skipif(not HAVE_RUN, reason="approved run month-1947-1948-s1948 not in runs/")


@needs_run
def test_legacy_reproduces_approved_run_exactly():
    res = legacy.run_1947_48()
    assert res.compare_with_run() == []                       # every climate/food/money float identical
    saved = pd.read_csv(RUNS / legacy.CANON_RUN / "indicators.csv").set_index("period")
    t = res.table().set_index("period")
    assert (t.cpi.round(1) == saved.cpi_1939_100).all()
    assert (t.rice_imports_t.round() == saved.rice_imports_t).all()
    assert (t.rbk_notes_crore.round(1) == saved.rbk_notes_crore).all()
    assert (t.rice_stock_months.round(2) == saved.rice_stock_months).all()


@needs_run
def test_legacy_matches_canon_numbers():
    res = legacy.run_1947_48()
    t = res.table().set_index("period")
    assert round(t.cpi.loc["1948-12"]) == 342 and round(t.cpi.max()) == 367 and t.cpi.idxmax() == "1948-07"
    assert round(t.rbk_notes_crore.loc["1948-12"], 1) == 19.6
    assert abs(res.year_total(1948, "imports_t") - 0.47e6) < 0.02e6
    assert "CPI" in res.summary()


@needs_run
def test_legacy_responds_to_its_input():
    """Not a replay of a file: a different population changes the answer."""
    base, big = legacy.run_1947_48(), legacy.run_1947_48(pop1=legacy.preview_population()[1] * 1.05)
    assert big.year_total(1948, "imports_t") > base.year_total(1948, "imports_t")
    assert big.compare_with_run() != []


# ------------------------------------------------------------------------------------------------ E0-5 1948 benchmark
def test_benchmark_1948_pinned_to_canon(tmp_path):
    from kerala_sim.econ import benchmark
    bm = benchmark.build()
    s, c = bm.state, bm.canon
    accounts.check_all(s)                                                     # SAM balances, regions add up
    assert abs(s["gva_nat"].sum() - 464.19) < 0.01                           # canon GDP (budget_1124, A-MA8b)
    assert abs(c["income_per_head"] - 284.6) < 0.1
    assert abs(s.meta["net_lending"]["government"] - 0.5693) < 1e-3          # ME 1124 overall surplus Rs 56.9 lakh
    assert abs(c["rice_imports_t"] / 1e6 - 0.472) < 0.001                    # canon 1948 rice imports
    assert abs(sum(c["modern_emp"].values()) - 547987) < 1                   # canon modern workers
    assert abs(s["population"].sum() * 1e3 - sum(c["pop"].values())) < 1     # canon population by division
    assert np.all(s["gva"][0, 4] == 0) and abs(s.meta["CA"]) < 1e-12          # islands off; CA placeholder
    assert abs(s["investment"].sum() - s.meta["I"]) < 1e-9 and abs(s["saving"].sum() - s["investment"].sum()) < 1e-9
    assert 0 < s.meta["hh_saving_rate"] < 0.15
    s.save(tmp_path / "bm")


def test_benchmark_shares_follow_params():
    from kerala_sim.econ import benchmark
    p = benchmark._p()
    sh = benchmark.sector_shares(p, benchmark.canon())
    assert abs(sh.sum() - 1) < 1e-12 and sh[-1] == 0                        # IT dormant in 1948
    cs = benchmark.crop_split(p)
    assert abs(sum(cs.values()) - 1) < 1e-12


# ---------------------------------------------------------------- E1-1 production and prices
def test_prices_helpers_close():
    from kerala_sim.econ import prices
    m = prices.quintile_means(0.6)
    assert abs(m.mean() - 1) < 1e-9 and np.all(np.diff(m) > 0)
    w = prices.budget_shares(np.array([0.5, 0.3, 0.2]), np.array([0.6, 1.0, 1.4]), np.array([1.0, 2.0]))
    assert np.allclose(w.sum(axis=-1), 1) and w[1, 0] < w[0, 0] and w[1, 2] > w[0, 2]
    pc, dem, cap, k = np.array([1.1, 0.9]), np.array([50.0, 20.0]), np.array([40.0, 25.0]), 0.3
    p, y = prices.nontraded(pc, dem, cap, k)
    assert np.allclose(p * y, dem) and np.allclose(p, pc * (y / cap) ** k)


def test_real_base_1960_matches_nsdp():
    from kerala_sim.econ import inputs, production
    par = production.load_params()
    cal, core = production.calibrate(1960, 2, par)
    assert abs(cal.va0.sum() - inputs.series("nsdp_current:Net State Domestic Product", "KERALA")[1960] / 100) < 1e-6
    assert abs(core.L[0].sum() - cal.base.pop * cal.base.wpr / 100) < 1e-6
    assert abs(cal.w0.sum() - 1) < 1e-12 and (cal.w0 >= 0).all()
    assert np.allclose(core.Ystar, core.Y)          # base output at capacity, every price 1


def test_real_run_1961_1990_completes():
    from kerala_sim.econ import accounts, production
    states, cal = production.run(1960, 1990, D=4, seed=3)
    assert sorted(states) == list(range(1960, 1991))
    for y, s in states.items():
        accounts.check_all(s)
        for k in ("gva", "price", "employment", "capital", "cpi", "rer_tn"):
            assert np.isfinite(s[k]).all(), (y, k)
        assert (s["price"] > 0).all() and (s["gva"] >= 0).all()
    s90 = states[1990]
    assert s90["gva_nat"].sum(1).min() > 5 * cal.va0.sum()            # nominal growth over 30 years
    assert 1.5 < (s90["output_real"][0, 0].sum() / cal.va0.sum()) < 4  # real growth, draw 0
    df = production.annual(states)
    assert len(df) == 31 and df.cpi.iloc[-1] > 3


def test_draw_zero_is_central_and_reproducible():
    from kerala_sim.econ import production
    a, _ = production.run(1960, 1970, D=1, seed=1)
    b, _ = production.run(1960, 1970, D=5, seed=2)
    assert np.allclose(a[1970]["gva_nat"][0], b[1970]["gva_nat"][0])
    assert not np.allclose(b[1970]["gva_nat"][1], b[1970]["gva_nat"][0])


def test_remittances_appreciate_the_real_exchange_rate():
    """Dutch disease: extra income spent at home raises non-traded prices relative to traded ones."""
    from kerala_sim.econ import production
    par = production.load_params()
    base, _ = production.run(1960, 1975, par=par)
    par2 = production.load_params()
    cal, core = production.calibrate(1960, 1, par2)
    par2["demand"]["remittances_gdp"] = 0.10
    rng = np.random.default_rng(0)
    for _ in range(15):
        core = production.step(core, cal, par2, rng)
    s = production.to_state(core, cal, par2)
    assert s["rer_tn"][0, 0] > base[1975]["rer_tn"][0, 0] * 1.02
