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


def test_deposits_first_then_market_then_wm_then_unfunded():
    r = D.waterfall_deposits(500, gov_deposits_lakh=400, cover_months=8, revenue_lakh=1000, spending_lakh=1200, market_capacity_lakh=150, wm_outstanding_lakh=0)
    # buffer 100: 300 from deposits, 150 market, 50 ways and means (cap 100), nothing unfunded
    assert (r["deposits"], r["market"], r["ways_and_means"], r["unfunded"]) == (300, 150, 50, 0)
    low = D.waterfall_deposits(500, 400, 5.9, 1000, 1200, 150, 90)       # cover below six months: no deposit draw; the advance already uses 90 of its 100 cap
    assert (low["deposits"], low["market"], low["ways_and_means"], low["monetised"], low["unfunded"]) == (0, 150, 10, 340, 0)   # A-DF7: the RBK prints the rest


def test_remainder_is_printed_by_the_rbk():
    """A-DF7 (user, 2026-11-01): what market loans and ways and means leave, the RBK takes as ad hoc treasury bills; nothing stays unfunded."""
    from kerala_sim.world.kits import deficit as dk
    w = dk.waterfall_deposits(1000.0, -50.0, 5.0, 2000.0, 2500.0, 300.0, 150.0)
    assert w["market"] == 300.0 and w["ways_and_means"] == 50.0 and w["monetised"] == 650.0 and w["unfunded"] == 0.0
    w = dk.waterfall_deposits(1000.0, -50.0, 5.0, 2000.0, 2500.0, 300.0, 150.0, {"print_remainder": False})
    assert w["monetised"] == 0.0 and w["unfunded"] == 650.0


def test_printed_money_leaks_with_a_half_life():
    """A-DF8: 80% of new RBK credit joins the excess money stock, which leaks into imports with a six-month half-life."""
    from kerala_sim.world.kits import deficit as dk
    leak, ex = dk.monetary_leak(0.0, 100.0)
    assert abs(leak + ex - 80.0) < 1e-9 and abs(leak - 80.0 * (1 - 0.5 ** (1 / 6))) < 1e-9
    for _ in range(6):
        ex = dk.monetary_leak(ex, 0.0)[1]
    assert abs(ex - 80.0 * 0.5 ** (7 / 6)) < 1e-6
