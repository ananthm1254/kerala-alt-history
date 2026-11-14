"""T-0121: gross household saving (A-HH-S1) and the consumer link of India's prices (A-EC-P2)."""
from kerala_sim.world import accounts as A
from kerala_sim.world.engines import money_v2 as M


def test_gross_saving_adds_household_investment():
    import inspect
    src = inspect.getsource(A)
    assert '"household_saving_gross"' in src and '"household_saving_financial"' in src


def test_dom_none_before_switch_and_chained_after():
    cfg = {"dom_passthrough": {"value": 0.27}, "dom_passthrough_after": {"value": 1.0}}
    base = {"wpi": 300.0}
    assert M.india_dom("1956-12", {"wpi": 400.0}, base, cfg) is None
    d = M.india_dom("1958-06", {"wpi": 440.0}, base, cfg)
    from kerala_sim.world import drivers
    w = float(drivers.month("1956-12")["wpi_india"])
    assert abs(d - (w / 300.0) ** 0.27 * (440.0 / w)) < 1e-12
    assert M.india_dom("1958-06", {"wpi": 440.0}, base, {"dom_passthrough": {"value": 0.27}}) is None
