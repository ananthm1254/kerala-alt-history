"""Agriculture v2 kit (T-0053 items 2, 3, 8): rice equivalence on 1901-46 rain, the crop table, the food balance and the need."""
import numpy as np
import pytest

from kerala_sim.monthly import economy_m as eco
from kerala_sim.world.kits import crops as ck


def _normal():
    return {m: eco.rain_normal(m) for m in range(1, 13)}


def test_rice_season_index_equals_legacy_on_1901_46_rain():
    # the season index is the legacy A-AG3 formula on the season's aggregate anomaly, so 1901-46 rain gives the same index
    worst = 0.0
    for season in ("virippu", "mundakan", "puncha"):
        key = ck.rice_season_key(season)
        for y in range(1902, 1947):          # Puncha reads the December before its harvest year
            rain = {m: float(eco.rain_table().loc[(y - 1 if (season == "puncha" and m == 12) else y), eco.MONTHS[m - 1]])
                    for m in range(1, 13)}
            legacy = eco.crop_outcome(season, y)["index"]
            worst = max(worst, abs(ck.season_index(key, rain, _normal()) - legacy))
    assert worst <= 1e-6


def test_stage_weights_sum_to_one():
    assert sum(ck.RICE_STAGE_WEIGHT.values()) == pytest.approx(1.0)


def test_stage_response_is_one_at_normal_rain_and_falls_in_drought():
    for crop in ("rice_virippu", "tapioca"):
        for st in ck.STAGES:
            assert ck.stage_response(crop, st, 1.0) == pytest.approx(1.0)
            assert ck.stage_response(crop, st, 0.5) < 1.0


def test_crop_table_has_the_eight_crops_with_positive_area():
    tab = ck.crop_table()
    assert set(tab) == {"rice", "pulses", "tapioca", "coconut", "arecanut", "cashew", "banana", "pepper"}
    assert all(v["area_ha"] > 0 and v["output_1955_56"] > 0 for v in tab.values())


def test_rice_stages_are_in_the_params_calendar():
    for season in ("virippu", "mundakan", "puncha"):
        st = ck.stages_of(ck.rice_season_key(season))
        assert st["harvest"] and st["flower"]


def test_food_balance_keeps_stock_non_negative_and_nets_the_handling_loss():
    r = ck.food_balance(month_stock_t=0.0, arrivals_t=100000.0, need_t=50000.0, tapioca_t=0.0)
    assert r["losses_t"] == pytest.approx(100000.0 * ck.HANDLING_LOSS)
    assert r["stock_t"] == pytest.approx(0.0 + 100000.0 - r["losses_t"] + r["imports_t"] - 50000.0)
    assert r["stock_t"] >= 0.0
    r2 = ck.food_balance(month_stock_t=0.0, arrivals_t=0.0, need_t=50000.0, tapioca_t=1e9, import_cap_t=0.0)
    assert r2["stock_t"] >= 0.0 and r2["clamped_t"] >= 0.0


def test_tapioca_substitutes_part_of_the_gap():
    base = ck.food_balance(month_stock_t=10000.0, arrivals_t=0.0, need_t=50000.0, tapioca_t=0.0, import_cap_t=1e9)
    sub = ck.food_balance(month_stock_t=10000.0, arrivals_t=0.0, need_t=50000.0, tapioca_t=1e9, import_cap_t=1e9)
    assert sub["tapioca_sub_t"] > 0.0
    assert sub["imports_t"] < base["imports_t"]


def test_need_by_age_weights_children_and_elderly():
    n = np.zeros(101)
    n[5] = 1000.0                        # a child
    n[30] = 1000.0                       # an adult
    n[70] = 1000.0                       # an elderly person
    got = ck.need_by_age(n)
    ae = ck.params()["adult_equivalent"]
    want = 1000.0 * (ae["child_0_14"] + ae["adult_15_59"] + ae["elderly_60_plus"]) * eco.RICE_NEED_PER_HEAD_T
    assert got == pytest.approx(want)
