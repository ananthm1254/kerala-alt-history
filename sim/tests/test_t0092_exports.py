"""T-0092: export coverage (A-EC-G6). Run from sim/:  ../.venv/Scripts/python.exe -m pytest tests/test_t0092_exports.py -q

The eight new lines are zero before model year 1956 (`active_from`), so the approved 1948-55 runs reproduce exactly;
from 1956 they export. The manufactures line carries the manufactured-export hook, off in the canon.
"""
import numpy as np
import pytest

from kerala_sim.econ import external, prices
from kerala_sim.econ.state import COMMODITIES, PARTNERS, SECTORS, Dims

# T-0092 Part B.1: the lines added for what exported nothing (appended after the original eight).
NEW = ("coffee", "cardamom", "spices_other", "coconut_other", "timber", "mineral_sands",
       "traditional_mfg", "manufactures")
OLD = COMMODITIES[:8]


@pytest.fixture(scope="module")
def cal():
    return external.calibrate("sovereign")


def va(d: int = 2) -> np.ndarray:
    """(D, S) sector value added, distinct per sector so a wrong index cannot pass."""
    return np.linspace(10.0, 260.0, d * len(SECTORS)).reshape(d, len(SECTORS))


def test_commodity_count_and_dims():
    assert tuple(COMMODITIES) == tuple(OLD) + tuple(NEW)       # original order kept: econ_m indexes by position
    assert Dims().C == len(COMMODITIES) == 16
    assert Dims(D=2).shape(("D", "C")) == (2, 16)
    assert len(PARTNERS) == 4


def test_every_commodity_has_a_row_and_partner_shares_sum_to_one(cal):
    par = external.load_params()
    rows = {**par["commodities"], **(par.get("extra_commodities") or {})}
    partners = {**par["partners"], **(par.get("partners_extra") or {})}
    assert set(rows) == set(COMMODITIES)
    assert set(partners) == set(COMMODITIES)
    for k in COMMODITIES:
        assert rows[k]["sector"] in SECTORS
        assert len(partners[k]) == len(PARTNERS)
    assert np.allclose(cal.partner.sum(axis=1), 1.0), "every commodity's partner shares must sum to 1"


def test_new_lines_are_zero_before_1956_and_export_from_1956(cal):
    v = va()
    idx = [COMMODITIES.index(k) for k in NEW]
    for year in range(1948, 1956):
        got = external.exports(cal, v, year)
        assert np.all(got[:, idx] == 0.0), year
    for year in (1956, 1957, 1960):
        got = external.exports(cal, v, year)
        assert np.all(got[:, idx] > 0.0), year


def test_before_1956_exports_are_identical_to_the_old_basket(cal):
    v = va()
    expected = v[:, cal.sector[:8]] * cal.share[:8]            # the pre-T-0092 formula, over the original eight rows
    for year in (1948, 1950, 1955):
        got = external.exports(cal, v, year)
        np.testing.assert_allclose(got[:, :8], expected, rtol=0.0, atol=0.0)
        assert np.all(got[:, 8:] == 0.0)


def test_default_year_is_the_calibration_year(cal):
    v = va()
    np.testing.assert_allclose(external.exports(cal, v), external.exports(cal, v, cal.year))
    assert cal.year == 1948 and np.all(external.exports(cal, v)[:, 8:] == 0.0)


def test_from_1956_the_new_lines_raise_total_exports(cal):
    v = va()
    before = external.exports(cal, v, 1955).sum(axis=1)
    after = external.exports(cal, v, 1956).sum(axis=1)
    np.testing.assert_array_less(before, after)


def test_manufactured_export_hook_is_off_and_can_be_raised(cal):
    v = va()
    base = external.exports(cal, v, 1960)
    j = COMMODITIES.index("manufactures")
    par = external.load_params()
    assert par["manufactured_export"] == {"multiplier": 1.0, "export_share_slope": 0.0}   # no policy on

    raised = external.load_params()
    raised["manufactured_export"] = {"multiplier": 2.0, "export_share_slope": 0.0}
    c2 = external.calibrate("sovereign", raised)
    got = external.exports(c2, v, 1960)
    np.testing.assert_allclose(got[:, j], base[:, j] * 2.0)
    mask = [i for i in range(len(COMMODITIES)) if i != j]
    np.testing.assert_allclose(got[:, mask], base[:, mask])   # the hook touches only the manufactures line

    ramp = external.load_params()
    ramp["manufactured_export"] = {"multiplier": 1.0, "export_share_slope": 0.1}
    c3 = external.calibrate("sovereign", ramp)
    np.testing.assert_allclose(external.exports(c3, v, 1956)[:, j], base[:, j])       # ramp starts at 0 in 1956
    assert np.all(external.exports(c3, v, 1960)[:, j] > base[:, j])


def test_sector_shares_of_the_covered_lines_do_not_overrun_a_sector():
    par = external.load_params()
    rows = {**par["commodities"], **(par.get("extra_commodities") or {})}
    total: dict = {}
    for r in rows.values():
        total[r["sector"]] = total.get(r["sector"], 0.0) + r["sector_share"]
    assert all(v <= 1.0 + 1e-12 for v in total.values()), total


def test_world_exposure_reads_only_the_old_rows():
    # A-EC50 (the 1948-55 price block) must not move: prices.world_exposure iterates `commodities` only.
    x = prices.world_exposure({})
    assert set(x) == {"plantations", "coconut_coir", "cashew", "fisheries"}
    assert x["plantations"] == pytest.approx(0.2885820895522388)
    assert x["coconut_coir"] == pytest.approx(0.27020833333333334)
    assert x["cashew"] == pytest.approx(0.765)
    assert x["fisheries"] == pytest.approx(0.06)


def test_rubber_late_share_from_1956_only():
    # A-EC-G6b: rubber's export share is 0.15 to 1955 and 0.95 from 1956, with its India-heavy partners
    from kerala_sim.econ import external as E
    from kerala_sim.econ.state import COMMODITIES
    cal = E.calibrate("sovereign")
    k = COMMODITIES.index("rubber")
    va = np.ones((1, len(SECTORS)))
    r55, r56 = E.exports(cal, va, 1955)[0, k], E.exports(cal, va, 1956)[0, k]
    assert r56 / r55 == pytest.approx((0.09 * 0.95) / (0.30 * 0.15))                  # A-TR-7 (T-0108): rubber's sector share 0.30 -> 0.09 from 1956
    assert E.partners_for(cal, 1955)[k, 0] == pytest.approx(0.85)
    assert E.partners_for(cal, 1956)[k, 0] == pytest.approx(0.95)
    moved = ("rubber", "coconut_oil", "copra", "pepper")                      # A-TR-2 (T-0105): the port tables move these partner rows from 1956
    others = [i for i, g in enumerate(COMMODITIES) if g not in moved]
    np.testing.assert_array_equal(E.partners_for(cal, 1956)[others], cal.partner[others])
    np.testing.assert_array_equal(E.partners_for(cal, 1955), cal.partner)


def test_cover_counts_non_india_imports_from_1956():
    # A-EC-G7: from 1956 reserve cover is measured against imports less exports to India (rupee trade at the peg)
    from kerala_sim.econ.pipeline import Model
    m = Model.new(mode="sovereign", seed=0)
    while m.core.year < 1955:
        m.advance()
    ex = m._ex_last                                       # 1955: total imports
    assert float(ex.cover_months[0]) == pytest.approx(float(ex.reserves[0]) / (float(ex.M[0]) / 12))
    m.advance()
    ex = m._ex_last                                       # 1956: imports less exports to India
    x_india = float(ex.exports_partner[0, PARTNERS.index("india")])
    assert float(ex.cover_months[0]) == pytest.approx(float(ex.reserves[0]) / ((float(ex.M[0]) - x_india) / 12))
