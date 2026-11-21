"""Stage 1 check: round trip of the 1961-12 World into the v3 state (BRIEF section 2), tolerance 1e-6 relative."""
import numpy as np
import pytest

from kerala_sim.core_v3 import export
from kerala_sim.core_v3.ledger import LedgerV3
from kerala_sim.core_v3.state import INSTITUTIONS, INSTRUMENTS

REL = 1e-6


@pytest.fixture(scope="module")
def pair():
    w = export.load_world()
    return w, export.export_state(w)


def close(a, b, rel=REL):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.all(np.abs(a - b) <= rel * np.maximum(1.0, np.abs(b)))


def test_population(pair):
    w, s = pair
    assert close(s.pop.n.sum(), w.by_key["demography"].core.N.sum())
    assert close(s.cells.persons.sum(), w.state["households"]["month"]["persons"])


def test_cell_incomes_match_world_aggregates(pair):
    w, s = pair
    hm = w.state["households"]["month"]
    c = s.cells
    assert close(c.income.sum(), hm["income_lakh"])
    assert close(c.cons.sum(), hm["consumption_lakh"])
    assert close(c.income.sum(axis=(0, 1, 2)) * 1e5 / c.persons.sum(axis=(0, 1, 2)), hm["income_head_by_class"])
    div_p = c.persons.sum(axis=(1, 2, 3))
    keep = div_p > 0
    assert close((c.income.sum(axis=(1, 2, 3)) * 1e5 / np.where(keep, div_p, 1))[keep], np.array(hm["income_head_by_division"])[keep])
    assert close(c.income.sum(axis=(0, 1, 3)) * 1e5 / c.persons.sum(axis=(0, 1, 3)), hm["income_head_by_community"])
    assert close(c.deposits.sum(), w.by_key["households"].dep.sum())
    assert close(c.tax.sum(), hm["income_by_source_lakh"]["tax"])


def test_unemployment_and_labour(pair):
    w, s = pair
    c = s.cells
    assert close(c.unemployed.sum() / c.labour_force.sum(), w.state["labour"]["month"]["unemployment_rate"])
    assert np.all(c.unemployed >= -1e-9)


def test_sector_output_and_gdp(pair):
    w, s = pair
    sm = w.state["econ_m"]["sector_month"]["sectors"]
    assert close(s.sec.output.sum(), sum(v["value_lakh"] for v in sm.values()))
    assert close(s.sec.wage_bill.sum() + s.sec.surplus.sum(), s.sec.output.sum())
    assert close(sum(s.marks["output_series_1961"].values()), w.state["econ"]["year"]["gdp_crore"] * 100.0, 1e-4)


def test_ledger_balances_and_reserves(pair):
    w, s = pair
    sb = w.state["finance"]["month"]["sector_balances"]
    for instr, d in sb.items():
        for inst, v in d.items():
            assert close(s.ledger_pos[INSTITUTIONS.index(inst), INSTRUMENTS.index(instr)], v)
    lg = LedgerV3(s.ledger_pos)
    chk = lg.check("1961-12")
    assert chk["negative"] == []
    sheet = w.state["rbk"]["sheet"]
    assert close(lg.fx_reserves(), sheet["reserves_lakh"])
    assert close(lg.notes(), sheet["notes_lakh"])
    assert close(lg.fx_reserves() / np.mean(s.sc["imports_hist"][-3:]), sheet["cover_months"], 1e-4)


def test_prices(pair):
    w, s = pair
    assert close(s.sc["cpi"], w.state["money"]["month"]["cpi_kerala"])
    assert close(s.sc["bank_capital"], w.state["finance"]["banks"]["sums"]["capital"])
