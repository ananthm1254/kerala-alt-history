"""T-0125 step 7 (P1 b): family planning lowers fertility from the year after protection, less among Christians and Muslims."""
import numpy as np

from kerala_sim.world.kits import family_planning as fp

GP = np.array([14.2e6, 4.6e6, 3.0e6])          # hindu, christian, muslim (about 1957)


def test_nothing_before_the_programme_or_in_its_first_year():
    for y in (1950, 1956, 1957):
        f, rep = fp.factors(y, GP)
        assert np.allclose(f, 1.0)
        assert rep["births_averted"] == 0.0


def test_effect_grows_and_stays_in_the_approved_range():
    shares = [fp.factors(y, GP)[1]["share"] for y in range(1958, 1964)]
    assert all(b > a for a, b in zip(shares, shares[1:]))
    cbr = float(fp.cfg()["cbr_ref_per_1000"])
    fall_1962 = cbr * fp.factors(1962, GP)[1]["share"]
    assert 1.0 <= fall_1962 <= 3.5                    # P1 (b): about 1-3 births per 1,000 by 1962


def test_uptake_order_and_cap():
    f, _ = fp.factors(1962, GP)
    hindu, christian, muslim = f
    assert hindu < muslim < christian < 1.0             # Catholic opposition: the smallest cut among Christians
    assert f.min() >= 1.0 - float(fp.cfg()["max_reduction"])


def test_cost_from_the_board_month():
    assert fp.cost_lakh("1957-07") == 0.0
    assert fp.cost_lakh("1957-08") > 0.0
