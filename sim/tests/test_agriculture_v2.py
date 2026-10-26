"""Agriculture v2 (T-0053 items 4, 5, 8): the conditioned twin in 1949-51, the native path from 1952-01, the food balance and the
handover. The approved end-1951 World is the start (as in test_parity_1951); a native run of three months checks I-4 and the stock."""
import pytest

from kerala_sim.world import runner as R
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import agriculture_v2 as av2
from kerala_sim.world.state import World


@pytest.fixture(scope="module")
def approved():
    w0 = R.make_world(seed=1952)
    w = World.load(R.APPROVED_END_1951, w0.engines, w0.modes)
    w.engines = w0.engines
    w.owner = w0.owner
    return w


def test_twin_offsets_1949_51_are_within_bounds_and_logged(approved):
    tw = approved.by_key["agriculture_v2"]
    lo, hi = av2.load_conditioning_bounds()
    for y in (1949, 1950, 1951):
        approved.tick = Tick(y, 1)
        tw._solve_year(approved, y)
        mults = tw.mult[str(y)]
        assert set(mults) == {"virippu", "mundakan", "puncha"}
        assert all(lo <= m <= hi for m in mults.values())
    assert tw.clashes == []


def test_conditioned_twin_rice_equals_the_canon_harvest(approved):
    tw = approved.by_key["agriculture_v2"]
    canon = approved.state["agriculture"]["harvests"]
    for y in (1949, 1950, 1951):
        approved.tick = Tick(y, 1)
        tw._solve_year(approved, y)
        for season in ("virippu", "mundakan", "puncha"):
            want = canon[f"{season}-{y}"]["tonnes"]
            got = tw.tonnes_of(season, y)
            assert got == pytest.approx(want, rel=1e-9)


def test_native_1952_closes_the_rice_account_and_keeps_stock_non_negative(approved):
    from kerala_sim.world.rng import Streams
    w0 = R.make_world(seed=1952)
    w = World.load(R.APPROVED_END_1951, w0.engines, w0.modes)       # the engines the World is built on (as run_reference)
    w.owner, w.seed, w.halt, w.run_id = w0.owner, 1952, None, "world-run"
    w.streams = Streams(1952)
    R.run(w, "1952-01", "1952-03", canon_source=CanonSource())          # I-4 raises if the rice account does not close
    for lbl in ("1952-01", "1952-02", "1952-03"):
        food = w.history[lbl]["indicators"]
        assert food["rice_stock_months"] >= 0.0
    assert w.state["agriculture"]["stock_t"] >= 0.0


def test_handover_keeps_the_legacy_stock_when_the_twin_never_ran(approved):
    # DECISION (T-0053): the approved end-1951 World predates the twin, so the twin never ran; it hands over nothing and the
    # 1952-01 opening rice stock is canon's end-1951 value.
    eng = approved.by_key["agriculture"]
    canon_1951_12 = approved.state["agriculture"]["stock_t"]
    eng.import_v2_state({})
    assert eng.fs.stock_t == canon_1951_12
    assert approved.by_key["agriculture_v2"].export_state() == {}


def test_food_balance_identity_holds_with_losses_and_tapioca():
    fs = av2.FoodV2(stock_t=100000.0)
    rec = av2.month_balance(fs, 1952, 9, 80000.0, lambda s, y: 300000.0 if s == "virippu" else 0.0, tapioca_t=20000.0)
    prev = 100000.0
    cons = rec["consumption_t"]
    assert rec["stock_t"] == pytest.approx(prev + rec["harvest_t"] - rec["losses_t"] + rec["imports_t"] - cons - rec["clamped_t"])


def test_flood_loss_takes_a_share_of_the_month_arrivals():
    fs = av2.FoodV2(stock_t=1e6)
    base = av2.month_balance(av2.FoodV2(stock_t=1e6), 1952, 9, 80000.0, lambda s, y: 300000.0 if s == "virippu" else 0.0)
    hit = av2.month_balance(fs, 1952, 9, 80000.0, lambda s, y: 300000.0 if s == "virippu" else 0.0, arrival_loss=0.06)
    assert hit["harvest_t"] == pytest.approx(base["harvest_t"] * 0.94)


def test_flood_double_count_rule_and_drought_extra_come_from_the_yaml():
    from kerala_sim.world.engines.agriculture import av2_impacts
    imp = av2_impacts()
    assert imp["flood"]["rice_arrival_loss"] == pytest.approx(0.06)
    assert imp["flood"]["climate_flag_loss"] == pytest.approx(0.06)
    assert imp["drought"]["extra_arrival_loss_irrigation_failure"] == pytest.approx(0.10)
