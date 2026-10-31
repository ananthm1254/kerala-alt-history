from kerala_sim.world.kits import deficit as D


def test_order_reserve_then_market_then_wm():
    r = D.waterfall(500, reserves_lakh=2000, monthly_imports_lakh=300, revenue_lakh=4000, market_capacity_lakh=200)
    # floor 1800: only 200 of the reserve is free, then 200 from the market, then 100 from ways and means (cap 400)
    assert r["reserve"] == 200 and r["market"] == 200 and r["ways_and_means"] == 100 and r["unfunded"] == 0


def test_wm_cap_leaves_overdraft():
    r = D.waterfall(1000, 0, 300, 1000, market_capacity_lakh=0)
    assert r["ways_and_means"] == 100 and r["unfunded"] == 900


def test_rate():
    assert abs(D.loan_rate(0.035) - 0.045) < 1e-12
