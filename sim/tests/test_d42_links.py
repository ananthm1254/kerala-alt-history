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
    w = FakeWorld({"~money.month": {"cpi_kerala": 424.0, "cpi_year_mean": 405.5518558371869, "cpi_year_mean_of": 1958}})
    ey = {"cpi": 1.2, "year": 1958.0}
    assert PL.cpi(w, "x", 1958, ey) == 1.2 and PL.cpi_year(w, "x", 1958, ey) == 1.2
    assert PL.cpi_rel(w, "x", 1958, {}, 1.1) == pytest.approx(1.0)                # no econ cpi: base / base, as before
    assert PL.cpi(w, "x", 1959, ey) == pytest.approx(424.0 * k)
    assert PL.cpi_year(w, "x", 1959, ey) == pytest.approx(1.11930822197055)    # money's 1958 mean on econ's scale = econ's 1958 cpi
    assert PL.cpi_rel(w, "x", 1959, ey, 2.0) == pytest.approx(424.0 * k / 2.0)
    assert PL.cpi(FakeWorld({}), "x", 1959, ey) == 1.2                          # money not published: the old figure
    assert PL.cpi_year(w, "x", 1960, {"cpi": 1.2, "year": 1959.0}) == 1.2      # a mean of another year than econ.year's: not used


def test_o03_mean_last_year():
    h = list(range(1, 25))                                       # Jan Y-1 .. Dec Y (24 months), then this year's months
    assert PL.mean_last_year(h, 1) == pytest.approx(sum(range(13, 25)) / 12)    # January: the last twelve
    assert PL.mean_last_year(h + [100, 101], 3) == pytest.approx(sum(range(13, 25)) / 12)   # March: skips Jan and Feb
    assert PL.mean_last_year([1.0] * 5, 1) is None
    # December: this year's mean (eleven months in the history and December's), the year econ.year will describe next month
    assert PL.closed_year_mean(h + list(range(100, 111)), 1960, 12, 111.0) == (1960, pytest.approx(sum(range(100, 112)) / 12))
    assert PL.closed_year_mean(h + [100, 101], 1960, 3, 102.0) == (1959, pytest.approx(sum(range(13, 25)) / 12))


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


def test_o01_society_rows_on_demography_from_1959():
    """A-D42-O01: from world_adapters population.groups_from_demography (1959) society's division x community persons are demography's
    (1 January, from ~demography.N) carried a year by demography's natural increase; before, population.groups' own `next`."""
    import numpy as np
    from kerala_sim import paths
    from kerala_sim.world.engines import demography as dm, society as so
    assert dm.society_groups_from_demography() == 1959
    z = np.load(paths.RUNS / "world-1958-01_1958-12-steer-s1958" / "world_approved" / "arrays.npz", allow_pickle=True)
    N = z["nstate:demography|N"]
    dg = dm.division_groups(N)
    assert sum(sum(r.values()) for r in dg.values()) == pytest.approx(float(N.sum()))
    core = dm.DemographyCore()
    core.N = np.asarray(N, dtype=float)
    gt = core.group_totals()
    for i, d in enumerate(dm.DIVS):
        assert [dg[d][k] for k in dm.GROUPS] == pytest.approx(list(gt[i]))
    legacy = {d: {k: 1.0 for k in dm.GROUPS} for d in dm.DIVS}
    raw = {"jan": legacy, "next": legacy}
    vit = {"pop": 2.0e7, "births_ytd": 8.0e5, "deaths_ytd": 4.0e5, "months": 12}
    w = FakeWorld({"~demography.N": N, "~demography.vitals": vit})
    eng = so.Society()
    assert eng._groups_from_demography(w, 1958, raw, legacy) is legacy
    got = eng._groups_from_demography(w, 1959, raw, legacy)
    assert got["malabar"]["muslim"] == pytest.approx(dg["malabar"]["muslim"] * 1.02)
    assert eng._groups_from_demography(FakeWorld({}), 1959, raw, legacy) is legacy
    assert "~demography.N" in so.Society.reads and "~demography.vitals" in so.Society.reads


def test_o08_econ_closes_on_the_sheets_reserves_from_1959():
    """A-D42-O08: from world_adapters econ.reserves_close_from (1959) econ's closing reserves (and notes, the same step) and its external
    state are the RBK sheet's; before, its own figure. ledger's econ_reserves getter stays: it is the owner-conflict report (stock_owners)."""
    import types
    import numpy as np
    from kerala_sim.econ.state import EconState
    from kerala_sim.world.engines import econ as EC
    assert int(EC._load_adapters()["econ"]["reserves_close_from"]) == 1959
    eng = EC.EconAnnual.__new__(EC.EconAnnual)
    eng.key = "econ"
    w = FakeWorld({"~rbk.sheet": {"active": True, "reserves_lakh": 6934.0}})
    for y, want in ((1958, 72.13), (1959, 69.34)):
        s = EconState.zeros(y)
        s["reserves"] = np.full(s["reserves"].shape, 72.13)
        s["notes"] = np.full(s["notes"].shape, 75.0)
        eng.model = types.SimpleNamespace(_ex_last=types.SimpleNamespace(reserves=np.array([72.13]), notes=np.array([75.0])), ov={})
        eng._reserves_at_close(w, y, s)
        assert float(s["reserves"].mean()) == pytest.approx(want)
        assert float(s["notes"].mean()) == pytest.approx(75.0 + want - 72.13)
        assert float(eng.model._ex_last.reserves[0]) == pytest.approx(want)
