"""T-0116 (A-EC-P1): India's price ratio chained at 1956 from the RBI wholesale index; no step at 1960."""
from kerala_sim.econ.drivers import india_deflator_chained, india_price_ratio

CFG = {"chain_base": 1956, "fy1960_est_growth": 0.0215}


def test_chain_starts_at_one_and_rises():
    assert india_price_ratio(1956, CFG) == 1.0
    r = [india_price_ratio(y, CFG) for y in range(1956, 1961)]
    assert all(b > a for a, b in zip(r, r[1:]))
    assert abs(r[1] - (105.3 + 108.4) / (92.5 + 105.3)) < 1e-9


def test_no_step_at_1960():
    a = india_deflator_chained(1959, 1.48, CFG)
    b = india_deflator_chained(1960, 1.48, CFG)
    c = india_deflator_chained(1961, 1.48, CFG)
    assert a < b < c and c / b < 1.05
