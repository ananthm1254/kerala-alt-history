"""D42 (sim/design/D42-cross-engine-links-audit.md section 6): the cross-engine links and one-owner fixes, each dated from 1959."""
import pytest

from kerala_sim.world import prices_link as PL


class FakeWorld:
    def __init__(self, chans: dict):
        self.chans = chans
        self.lag = {}

    def get(self, key, who):
        if key not in self.chans:
            raise KeyError(key)
        return self.chans[key]


def test_o03_money_cpi_from_1959_on_econs_scale():
    """A-D42-O03: before 1959 the readers' old expression (econ.year cpi); from 1959 money's CPI times the fixed 1958 chain factor."""
    assert int(PL.cfg()["from"]) == 1959
    k = PL.factor()
    assert k == pytest.approx(1.11930822197055 / 405.5518558371869)
    w = FakeWorld({"~money.month": {"cpi_kerala": 424.0, "cpi_mean_last_year": 405.5518558371869}})
    ey = {"cpi": 1.2}
    assert PL.cpi(w, "x", 1958, ey) == 1.2 and PL.cpi_year(w, "x", 1958, ey) == 1.2
    assert PL.cpi_rel(w, "x", 1958, {}, 1.1) == pytest.approx(1.0)                # no econ cpi: base / base, as before
    assert PL.cpi(w, "x", 1959, ey) == pytest.approx(424.0 * k)
    assert PL.cpi_year(w, "x", 1959, ey) == pytest.approx(1.11930822197055)    # money's 1958 mean on econ's scale = econ's 1958 cpi
    assert PL.cpi_rel(w, "x", 1959, ey, 2.0) == pytest.approx(424.0 * k / 2.0)
    assert PL.cpi(FakeWorld({}), "x", 1959, ey) == 1.2                          # money not published: the old figure


def test_o03_mean_last_year():
    h = list(range(1, 25))                                       # Jan Y-1 .. Dec Y (24 months), then this year's months
    assert PL.mean_last_year(h, 1) == pytest.approx(sum(range(13, 25)) / 12)    # January: the last twelve
    assert PL.mean_last_year(h + [100, 101], 3) == pytest.approx(sum(range(13, 25)) / 12)   # March: skips Jan and Feb
    assert PL.mean_last_year([1.0] * 5, 1) is None


def test_l01_remittance_scales_by_the_peg_from_1959():
    """A-D42-L01: rupee remittance per emigrant x the RBK's effective peg (higher after a devaluation), from abroad's peg_from (1959)."""
    from kerala_sim.world.engines import abroad as AB
    p = AB.base()
    assert int(p["peg_from"]) == 1959
    eng = AB.Abroad()
    w = FakeWorld({"~rbk_policy.policy": {"peg_rate": 1.1}})
    assert eng._peg(w, p, 1958) == 1.0
    assert eng._peg(w, p, 1959) == pytest.approx(1.1)
    assert eng._peg(FakeWorld({}), p, 1960) == 1.0
    assert "~rbk_policy.policy" in AB.Abroad.reads and "~money.month" in AB.Abroad.reads


def test_o04_justice_reads_labours_unemployment_from_1959():
    """A-D42-O04: justice's unemployment driver is labour's rate (per cent) from unemployment_from_labour (1959); econ.year's own before."""
    from kerala_sim.world.engines import justice as JU
    p = JU.par(None, "1959-01")
    assert int(p["unemployment_from_labour"]) == 1959
    eng = JU.Justice() if hasattr(JU, "Justice") else next(c for c in vars(JU).values() if isinstance(c, type) and getattr(c, "key", "") == "justice")()
    w = FakeWorld({"~labour.month": {"unemployment_rate": 0.0509}})
    ey = {"unemployment_pct": 7.67}
    assert eng._unemployment(w, p, 1958, ey) == 7.67
    assert eng._unemployment(w, p, 1959, ey) == pytest.approx(5.09)
    assert eng._unemployment(FakeWorld({}), p, 1959, ey) is None          # not published yet: the driver waits, as for the other sources
    assert "~labour.month" in type(eng).reads
