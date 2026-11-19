"""T-0056: money and banking v2. The RBK sheet (reserves owned by `rbk`, drift zero), the basket CPI, the credit book and its channels, the
failure hazard and the bus, notes, the twin's wedge to the canon CPI, the ledger housekeeping (versions row, treasury line)."""
from __future__ import annotations

import sys

import numpy as np
import pytest
import yaml
from kerala_sim.world.engines.labour import canon_cpi

from kerala_sim import paths
from kerala_sim.econ import monthly
from kerala_sim.econ.state import SECTORS
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import amendments, drivers, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick
from kerala_sim.world.events import make_event
from kerala_sim.world.rng import Streams
from kerala_sim.world.runner import APPROVED_END_1951, make_world
from kerala_sim.world.state import World

for _p in (str(paths.SIM / "backtests"), str(paths.SIM / "periods")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

J = {s: i for i, s in enumerate(SECTORS)}


@pytest.fixture(autouse=True, scope="module")
def _keep_the_wpi_anchors():
    """A fresh run calls Money.init, which loads the drivers' anchors into the module-level dict of the legacy engine; the parity tests expect canon's
    (T-0049's fresh_history saves and restores them the same way)."""
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)
ORIGINAL_CPI_DEC_1951 = 342.59121880161473       # the original approved run (WPI flat at 376), before the gate B amendment
CANON_CPI_DEC_1951 = amendments.money_month("1951-12")["cpi_kerala"]     # canon since A-CA-1 (the 1951 boom): 382.6686
DECLARED_OVERDRAFTS = {("gov", "deposits", "treasury"), ("rbk", "deposits", "gov_treasury"), ("firm", "deposits", "main"),
                       ("se", "deposits", "main"), ("bank", "reserves", "at_rbk"), ("rbk", "reserves", "bank_balances"),
                       ("rbk", "deposits", "fund_cash"), ("gov", "currency", "main"), ("firm", "currency", "main"),
                       ("se", "currency", "main")}


def _w1952(seed: int = 1952):
    w0 = make_world(seed=seed)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, seed
    w.streams, w.halt, w.run_id = Streams(seed), None, "world-run"
    return w, w0


def _step(w, m: int):
    return runner.step_month(w, Tick(1952, m), canon_source=CanonSource())


@pytest.fixture(scope="module")
def year1952():
    """The native 1952 year, month by month: the ledger's month record, the RBK sheet, money's month and credit channel."""
    w, _ = _w1952()
    rec = {}
    for m in range(1, 13):
        _step(w, m)
        rec[m] = {"ledger": w.state["ledger"]["month"], "sheet": w.state["rbk"]["sheet"], "money": w.state["money"]["month"],
                  "credit": w.state["money"]["credit"], "econ_m": w.state["econ_m"]["sector_month"]}
    return w, rec


# ------------------------------------------------------------------------------------------------------ item 1: the RBK sheet
def test_rbk_reserves_equal_the_ledgers_in_every_month(year1952):
    w, rec = year1952
    for m, r in rec.items():
        drift = r["ledger"]["owner_conflicts"]["owner_drift"]
        assert "rbk_reserves" not in drift and "rbk_notes" not in drift, f"month {m}: {drift}"
        assert set(drift) <= {"gov_debt_dom"}, f"month {m}: {drift}"          # econ's debt moves at its December close (A-LD1 timing, T-0052)
        assert r["sheet"]["active"] and r["sheet"]["label"] == f"1952-{m:02d}"
        assert r["ledger"]["indicators"]["ledger_rbk_reserves_lakh"] == pytest.approx(r["sheet"]["reserves_lakh"], abs=0.006)


def test_the_rbk_sheet_balances_and_shows_the_full_backing(year1952):
    """T-0065 item 2: securities are the balancing asset, so net is about 0 from January 1952, and reserves over notes (backing) is shown."""
    w, rec = year1952
    for m, r in rec.items():
        sh = r["sheet"]
        assert abs(sh["net_lakh"]) < 1e-3, f"month {m}: {sh['net_lakh']}"
        assert sh["securities_lakh"] == pytest.approx(sh["notes_lakh"] + sh["bank_balances_lakh"] + sh["gov_deposits_lakh"] + sh["fund_lakh"] - sh["reserves_lakh"], abs=1e-3)
    assert rec[1]["sheet"]["backing_pct"] == pytest.approx(100.0, abs=3.0)       # canon: the issue is 100% backed at par


def test_every_foreign_exchange_flow_is_in_the_reserves(year1952):
    # the reserves move by exactly the posted flows that cross the border: exports, remittances, aid and new external loans in; imports (rice and
    # other goods), external interest and loan repayments out. No other post touches them.
    w, rec = year1952
    prev = 4900.0
    seen = set()
    for m, r in rec.items():
        delta = 0.0
        for p in w.history[f"1952-{m:02d}"]["posts"]:
            if p.get("leg_of"):
                continue
            k, ext = p["kind"], p.get("instrument") == "gov_debt_ext"
            if k in ("export", "transfer:remittance", "aid_grant") or (k == "loan" and ext):
                delta += p["amount_lakh"]
                seen.add(k)
            elif k in ("import", "interest:external_debt") or (k == "repay" and ext):
                delta -= p["amount_lakh"]
                seen.add(k)
        cur = r["sheet"]["reserves_lakh"]
        assert cur - prev == pytest.approx(delta, abs=1e-4), f"month {m}: reserves moved {cur - prev:.4f}, flows {delta:.4f}"
        prev = cur
    assert {"export", "import", "transfer:remittance", "interest:external_debt"} <= seen


def test_the_rice_import_is_posted_and_is_not_counted_twice(year1952):
    # T-0053 regression found here: the v2 path of agriculture had dropped the rice import post; econ_m's non-rice import is the year's M less it
    w, _ = year1952
    for m in (1, 4, 7):
        posts = w.history[f"1952-{m:02d}"]["posts"]
        rice = [p for p in posts if p["kind"] == "import" and p["engine"] == "agriculture"]
        other = [p for p in posts if p["kind"] == "import" and p["engine"] == "econ_m"]
        assert len(rice) == 1 and len(other) == 1 and rice[0]["frm"] == "gov"
        assert rice[0]["amount_lakh"] + other[0]["amount_lakh"] == pytest.approx(622.1, abs=3.0)       # the plan's M / 12 (lakh)


def test_the_sheet_is_the_ledgers_books(year1952):
    w, rec = year1952
    L = w.by_key["ledger"].ledger
    s = rec[12]["sheet"]
    assert s["notes_lakh"] == pytest.approx(L.balance("rbk", "currency", sub="main"), abs=1e-6)
    assert s["bank_balances_lakh"] == pytest.approx(L.balance("rbk", "reserves", sub="bank_balances"), abs=1e-6)
    assert s["gov_deposits_lakh"] == pytest.approx(L.balance("rbk", "deposits", sub="gov_treasury"), abs=1e-6)
    assert w.state["money"]["month"]["rbk_notes_crore"] * 100.0 == pytest.approx(s["notes_lakh"], abs=1e-6)     # money owns the notes


def test_the_ledger_closes_with_banks_in_every_month(year1952):
    w, rec = year1952
    for m, r in rec.items():
        led = r["ledger"]
        assert all(abs(v) < 1e-6 for v in led["i3_gaps"].values()), f"month {m}: {led['i3_gaps']}"
        assert led["missing_legs"] == {} and led["negative_stocks"] == []
        assert {(o["institution"], o["instrument"], o["sub"]) for o in led["overdrafts"]} <= DECLARED_OVERDRAFTS
        assert not led["totals_failures"] or all(f.get("known") for f in led["totals_failures"])
    kinds = {p["kind"] for m in range(1, 13) for p in w.history[f"1952-{m:02d}"]["posts"] if p["engine"] == "money"}
    assert {"bank_credit", "interest:bank_loans", "interest:bank_deposits"} <= kinds
    assert {"currency", "repay"} & kinds


def test_reserve_cover_is_far_above_the_crisis_line(year1952):
    # M04: the cover is about 7.8 months in 1952 (reserves 4,900 lakh over imports of about 630 lakh a month): no proposal in the reference
    w, rec = year1952
    for r in rec.values():
        assert r["sheet"]["cover_months"] is None or r["sheet"]["cover_months"] > 1.5
    assert not [p for m in range(1, 13) for p in w.history[f"1952-{m:02d}"]["proposals"] if p.get("kind") == "reserve_crisis"]


def test_a_reserve_crisis_raises_a_proposal_once_per_spell():
    w, _ = _w1952()
    _step(w, 1)
    bal = w.by_key["ledger"].ledger._balances
    bal["rbk"]["main"]["reserves"] = 100.0
    bal["row"]["main"]["reserves"] = 100.0
    _step(w, 2)
    _step(w, 3)
    first = [p for p in w.history["1952-02"]["proposals"] if p["kind"] == "reserve_crisis"]
    again = [p for p in w.history["1952-03"]["proposals"] if p["kind"] == "reserve_crisis"]
    assert len(first) == 1 and first[0]["engine"] == "rbk" and again == []
    assert "user's to decide" in first[0]["text"]


def test_delta_after_is_apply(year1952):
    w, _ = year1952
    led = w.by_key["ledger"].ledger
    posts = [{"kind": "export", "frm": "row", "to": "firm", "amount_lakh": 100.0}, {"kind": "import", "frm": "firm", "to": "row", "amount_lakh": 30.0}]
    d = led.delta_after(posts, "rbk", "reserves", "main")
    assert d == pytest.approx(70.0)
    assert led.delta_after([], "rbk", "reserves", "main") == 0.0


# ------------------------------------------------------------------------------------------------------ item 4: prices
def test_cpi_is_in_the_india_envelope(year1952):
    # RBI [S]: WPI 434.6 (1951-52) to 380.6 (1952-53), the working-class CPI 104 to 104; the pass-through (A-BK-6b) is sized from those two years
    w, rec = year1952
    cpi = [rec[m]["money"]["cpi_kerala"] for m in range(1, 13)]
    assert 0.94 <= cpi[-1] / CANON_CPI_DEC_1951 <= 1.04
    assert all(0.93 <= c / CANON_CPI_DEC_1951 <= 1.05 for c in cpi)
    assert w.state["money"]["month"]["wpi_india"] == pytest.approx(drivers.month("1952-12")["wpi_india"])


def test_the_v2_cpi_has_no_january_spike_where_the_legacy_rule_has_one():
    # with India's real WPI loaded, 1951-12 -> 1952-01 is 433.1 -> 430.3 -> ... -> 377.5 (March); the legacy rule on canon's flat 376 base jumps 11%
    saved = dict(eco.WPI_ANCHORS)
    try:
        eco.WPI_ANCHORS.update(drivers.wpi_anchors())
        ms = eco.MoneyState(cpi=ORIGINAL_CPI_DEC_1951, wpi_prev=376.0, premium_prev=0.0, bank_rate=0.03, notes_kerala_crore=49.0, rbk_open=True)
        jan = eco.money_month(ms, 1952, 1, 0.0)["cpi_kerala"]
    finally:
        eco.WPI_ANCHORS.clear()
        eco.WPI_ANCHORS.update(saved)
    assert jan / ORIGINAL_CPI_DEC_1951 > 1.08
    w, _ = _w1952()
    _step(w, 1)
    assert abs(w.state["money"]["month"]["cpi_kerala"] / CANON_CPI_DEC_1951 - 1) < 0.02


def test_no_month_moves_the_cpi_by_more_than_four_percent(year1952):
    _, rec = year1952
    cpi = [CANON_CPI_DEC_1951] + [rec[m]["money"]["cpi_kerala"] for m in range(1, 13)]
    assert max(abs(b / a - 1) for a, b in zip(cpi, cpi[1:])) < 0.04


def test_cpi_by_quintile(year1952):
    _, rec = year1952
    q = rec[6]["money"]["cpi_quintile"]
    assert len(q) == 5 and all(x > 0 for x in q)
    assert rec[6]["money"]["cpi_kerala"] == pytest.approx(float(np.mean(q)), rel=0.03)
    assert set(rec[6]["money"]) >= {"wpi_india", "cpi_kerala", "bank_rate", "peg_inr_per_krs", "rbk_notes_crore", "rbk_reserves_crore"}      # the keys readers use


def test_price_block_is_one_at_the_base_and_non_tradables_follow_demand(year1952):
    w, _ = year1952
    view = w.by_key["econ"].plan_view(w, 1952)
    cfg = monthly.money_config()
    m = drivers.month("1951-12")
    base = {"wpi": m["wpi_india"], "inr_usd": m["inr_usd"], "prices": dict(m["prices"]), "premium": 0.0}
    ones = np.ones(len(SECTORS))
    P = monthly.sector_prices(view.par, view.cal.nt, base, base, 1.0, ones, cfg)
    assert np.allclose(P, 1.0)
    head, q = monthly.cpi_relative(P, view.cal, view.par)
    assert head == pytest.approx(1.0) and np.allclose(q, 1.0)
    d = ones.copy()
    d[J["trade_transport_tourism"]] = 0.9
    P2 = monthly.sector_prices(view.par, view.cal.nt, base, base, 1.0, d, cfg)
    assert P2[J["trade_transport_tourism"]] == pytest.approx(0.9 ** cfg["kappa"])             # 0.3 x ln(demand / capacity), monthly (A-EC20)
    assert np.delete(P2, J["trade_transport_tourism"]) == pytest.approx(np.delete(P, J["trade_transport_tourism"]))
    # the rice premium is the rice channel
    P3 = monthly.sector_prices(view.par, view.cal.nt, base, base, 1.05, ones, cfg)
    assert P3[J["rice_food"]] == pytest.approx(1.05) and P3[J["coconut_coir"]] == pytest.approx(1.0)


def test_world_priced_sectors_follow_the_border_not_only_india(year1952):
    w, _ = year1952
    view = w.by_key["econ"].plan_view(w, 1952)
    cfg = monthly.money_config()
    b = drivers.month("1951-12")
    n = drivers.month("1952-12")
    base = {"wpi": b["wpi_india"], "inr_usd": b["inr_usd"], "prices": dict(b["prices"]), "premium": 0.0}
    now = {"wpi": b["wpi_india"], "inr_usd": b["inr_usd"], "prices": dict(n["prices"])}      # India flat, the border moves
    P = monthly.sector_prices(view.par, view.cal.nt, now, base, 1.0, np.ones(len(SECTORS)), cfg)
    from kerala_sim.econ import prices as pr
    x = pr.world_exposure(view.par)["plantations"]
    ratio = lambda k: n["prices"][k] / b["prices"][k]
    border = 0.45 * ratio("rubber") + 0.35 * ratio("tea") + 0.20 * ratio("coffee")                # econ_production.yaml price_source weights
    assert border < 0.9                                     # rubber 140 -> 84 cents, tea 1.74 -> 2.06, coffee about flat
    assert P[J["plantations"]] == pytest.approx((1 - x) + x * border)      # A-EC50, phi = 1 (sovereign), India flat
    assert P[J["plantations"]] < 0.98
    assert P[J["rice_food"]] == pytest.approx(1.0)


# ------------------------------------------------------------------------------------------------------ item 3: the credit channels
def test_credit_channels_are_written_each_month(year1952):
    _, rec = year1952
    c = rec[1]["credit"]
    assert c["user_cost_lag3"] == pytest.approx(0.055) and c["lending_rate"] == pytest.approx(0.055)       # 3% bank rate + 2.5% spread
    assert c["credit_index"] == pytest.approx(1.0, abs=0.01)                                                # loans start on the rule
    assert c["small_open"] <= 136 and c["bank_loans_lakh"] == pytest.approx(2643.24, rel=0.01)
    assert all(rec[m]["credit"]["label"] == f"1952-{m:02d}" for m in range(1, 13))


def test_econ_m_applies_the_three_credit_inputs(year1952):
    w, rec = year1952
    applied = w.state["econ_m"]["inputs_applied"]["applied"]
    assert {"user_cost", "credit_supply", "india_growth"} <= set(applied)
    assert set(applied["user_cost"]) == {"construction_utilities", "modern_mfg"}
    assert set(applied["credit_supply"]) == {"trade_transport_tourism", "modern_mfg", "construction_utilities"}
    assert set(applied["india_growth"]) == {"modern_mfg", "other_traditional", "trade_transport_tourism"}
    # the demand multiplier econ_m publishes is what money's non-tradable prices read
    assert rec[12]["econ_m"]["sectors"]["trade_transport_tourism"]["demand"] == pytest.approx(
        applied["credit_supply"]["trade_transport_tourism"] * applied["india_growth"]["trade_transport_tourism"]
        * applied.get("io_trade_transport_tourism", {}).get("trade_transport_tourism", 1.0), abs=3e-6)     # three factors each rounded to 6 places can differ by 2e-6 (T-0078 run: was 1e-6); T-0062: and the IO demand of its users


def test_the_user_cost_is_lagged_three_months_and_follows_the_bank_rate():
    w, _ = _w1952()
    eng = w.by_key["money"]
    cfg = yaml.safe_load((paths.SIM / "params" / "money_v2.yaml").read_text(encoding="utf-8"))
    cfg["bank_rate"].append({"from": "1952-03", "rate": 0.04})
    import kerala_sim.econ.monthly as mm
    orig = mm.money_config
    mm.money_config = lambda path=None: cfg
    try:
        for m in range(1, 7):
            _step(w, m)
    finally:
        mm.money_config = orig
    ucc = eng.v2["ucc"]
    assert ucc[:5] == pytest.approx([0.055] * 5)            # the three opening values and January, February: still 3%
    assert ucc[5:] == pytest.approx([0.065] * 4)            # March on: 4% + 2.5%
    credit = w.state["money"]["credit"]
    assert credit["lending_rate"] == pytest.approx(0.065) and credit["user_cost_lag3"] == pytest.approx(0.065)     # June reads March's rate


def test_india_growth_factor_is_the_data_trend_ratio(year1952):
    # WD01: g = NI(1952-01) / NI(1951-01) - 1 on the fiscal-year points; g_ref = the 1950-10 to 1958-10 trend; RBI [S] rows 8,850 / 9,100 / 9,460 / 11,690
    _, rec = year1952
    ni_jan52 = 9100 + 3 / 12 * (9460 - 9100)
    ni_jan51 = 8850 + 3 / 12 * (9100 - 8850)
    g = ni_jan52 / ni_jan51 - 1
    g_ref = (11690 / 8850) ** (12 / 96) - 1
    assert rec[1]["credit"]["india_growth_factor"] == pytest.approx((1 + g) / (1 + g_ref), rel=1e-9)
    assert 0.98 < rec[1]["credit"]["india_growth_factor"] < 1.02


# ------------------------------------------------------------------------------------------------------ item 2: failures and the bus
def test_the_failure_hazard_draws_each_month_and_its_bus_items_are_valid(year1952):
    w, _ = year1952
    n_fail = 0
    for m in range(1, 13):
        rec = w.history[f"1952-{m:02d}"]
        d = [x for x in rec["draws"] if x.get("kind") == "bank_failure"]
        assert len(d) == 1 and d[0]["n_open"] <= 136
        n_fail += d[0]["n_fail"]
        bus = [b for b in rec.get("bus", []) if b["source"] == "money" and b["kind"] == "bank_failed"]
        assert len(bus) == d[0]["n_fail"]
        for b in bus:
            assert b["size"]["liabilities_lakh"] > 0
        assert rec["indicators"]["bank_failures"] >= d[0]["n_fail"]
    assert 0 <= n_fail <= 20                                  # about 4 expected; the stream is fixed by the seed
    assert w.state["money"]["credit"]["small_open"] == 136 - w.state["money"]["credit"]["failed_total"]


def test_the_catalogue_bank_hazard_stops_at_1951_12_so_a_bk2_alone_fails_banks(year1952):
    """T-0065 item 3: one source of failures from 1952."""
    from kerala_sim.world.kits.hazard import load_catalogue
    assert load_catalogue().hazards["bank"].native_until == "1951-12"
    w, _ = year1952
    for m in range(1, 13):
        assert all(d.get("hazard") != "bank" for d in w.history[f"1952-{m:02d}"]["draws"])


def test_the_failure_hazard_has_the_annual_rate_in_a_long_run():
    from kerala_sim.world.kits import banking as bk
    cfg = bk.load()
    rng = np.random.default_rng(7)
    p = bk.failure_prob_month(cfg, cfg["small_banks"]["capital_ratio_ref"]["value"])
    n = sum(int(rng.binomial(136, p)) for _ in range(12 * 200))
    assert n / 200 == pytest.approx(136 * cfg["small_banks"]["failure_rate_year"]["value"], rel=0.1)


def test_a_bus_bank_failure_from_elsewhere_reaches_the_book_and_the_ledger_closes():
    w, _ = _w1952()
    _step(w, 1)
    eng = w.by_key["money"]
    ev = make_event("bank_failed", "hazards", Tick(1952, 2), day=10, size={"liabilities_lakh": 200.0})
    assert eng.handle(w, Tick(1952, 2), ev, None).posts == []
    mine = make_event("bank_failed", "money", Tick(1952, 2), day=11, size={"liabilities_lakh": 999.0})
    eng.handle(w, Tick(1952, 2), mine, None)                                  # its own item comes back through the bus: ignored
    assert eng.pending == [["failed", 200.0]]
    _step(w, 2)
    posts = [p for p in w.history["1952-02"]["posts"] if p["engine"] == "money" and p["kind"] == "bank_failure_loss"]
    amounts = sorted(p["amount_lakh"] for p in posts if p.get("instrument") == "deposits")
    assert amounts and amounts[0] >= 0.3 * 200.0 - 1e-9
    assert w.state["money"]["credit"]["panic"] > 0.0
    assert w.state["money"]["credit"]["failed_total"] >= 1
    assert all(abs(v) < 1e-6 for v in w.state["ledger"]["month"]["i3_gaps"].values())
    assert eng.pending == []


def test_a_bus_bank_run_takes_notes_out_for_a_month():
    w, _ = _w1952()
    _step(w, 1)
    eng = w.by_key["money"]
    ev = make_event("bank_run", "hazards", Tick(1952, 2), day=10, size={"deposits_withdrawn_lakh": None})       # the hazards' size is unknown
    eng.handle(w, Tick(1952, 2), ev, None)
    _step(w, 2)
    cpi2 = w.state["money"]["month"]["cpi_kerala"]
    v = eng.v2
    assert v["run_out_crore"] > 0.0
    assert w.state["money"]["month"]["rbk_notes_crore"] == pytest.approx(v["notes0"] * (cpi2 / v["cpi0"]) + v["run_out_crore"], rel=1e-9)
    _step(w, 3)
    own = sum(b["size"]["deposits_withdrawn_lakh"] for b in w.history["1952-03"].get("bus", []) if b["kind"] == "bank_run" and b["source"] == "money")
    assert eng.v2["run_out_crore"] == pytest.approx(own / 100.0, abs=1e-4)              # (the item rounds its size to 0.01 lakh) the cash comes back; only a run of its own month is out
    assert all(abs(x) < 1e-6 for x in w.state["ledger"]["month"]["i3_gaps"].values())


def test_the_legacy_path_ignores_the_bus_items():
    w, _ = _w1952()
    eng = w.by_key["money"]
    ev = make_event("bank_failed", "hazards", Tick(1951, 12), day=10, size={"liabilities_lakh": 200.0})
    assert eng.handle(w, Tick(1951, 12), ev, None).posts == [] and eng.pending == []


# ------------------------------------------------------------------------------------------------------ item 3: notes
def test_notes_follow_prices(year1952):
    w, rec = year1952
    v = w.by_key["money"].v2
    for m in (1, 6, 12):
        want = v["notes0"] * (rec[m]["money"]["cpi_kerala"] / v["cpi0"])
        got = rec[m]["money"]["rbk_notes_crore"]
        assert got == pytest.approx(want, rel=1e-9) or got > want        # a run's cash adds to the notes for a month
    assert v["notes0"] == 49.0


# ------------------------------------------------------------------------------------------------------ item 7: housekeeping
def test_strict_from_is_a_versions_row_now():
    from kerala_sim.world.engines import ledger as led
    w, _ = _w1952()
    assert not hasattr(led, "STRICT_FROM")
    assert w.v2("ledger", "1952-01") and not w.v2("ledger", "1951-12")
    assert w.v2("money", "1952-01") and not w.v2("money", "1951-12")


def test_the_opening_sheets_have_the_treasury_money_line():
    sheets = yaml.safe_load((paths.SIM / "params" / "ledger_opening.yaml").read_text(encoding="utf-8"))["opening"]
    for date in ("1951-03", "1952-01"):
        rows = {(e["institution"], e["sub"], e["instrument"]): e for e in sheets[date]["entries"]}
        gov = rows[("gov", "treasury", "deposits")]
        rbk = rows[("rbk", "gov_treasury", "deposits")]
        assert gov["amount_lakh"] == rbk["amount_lakh"] == 574.16
        assert "A-BK-10" in gov["assumption"] and "VERIFY: R-B-X part 2" in gov["assumption"]


# ------------------------------------------------------------------------------------------------------ item 8: the twin
@pytest.fixture(scope="module")
def replay():
    import bt_phaseA_1949_51 as B
    w = runner.make_world(seed=B.SEED)
    B.step_range(w, "1947-08", "1951-02", CanonSource(), {})
    return w


def test_the_conditioned_twin_reproduces_the_canon_cpi(replay):
    twin = replay.by_key["money_v2"]
    assert twin.clashes == [] and len(twin.wedges) == 13                      # 1950-02 .. 1951-02
    last = twin.last
    approved = canon_cpi(CanonSource(), "1951-02")                            # T-0065 item 7: the target is the approved series, not the replay's legacy CPI
    assert last["cpi"] == pytest.approx(approved, rel=1e-9)                   # raw x wedge = the canon CPI
    assert last["raw"] * last["wedge"] == pytest.approx(approved, rel=1e-9)
    assert approved == pytest.approx(replay.state["money"]["month"]["cpi_kerala"], rel=0.05)      # the legacy replay is near it, not necessarily on it
    assert all(0.9 <= x <= 1.1 for x in twin.wedges.values())
    assert twin.wedges["1950-02"] == pytest.approx(1.0)                       # the base month
    assert twin.export_state()["last_label"] == "1951-02"


def test_the_twin_is_off_outside_1950_51():
    w, _ = _w1952()
    assert w.mode_of("money_v2", 1949) == "off" and w.mode_of("money_v2", 1952) == "off"
    assert w.mode_of("money_v2", 1950) == "shadow" and w.conditioned("money_v2", 1950)
    assert w.mode_of("rbk", 1951) == "off" and w.mode_of("rbk", 1952) == "native"


# ------------------------------------------------------------------------------------------------------ resumability
def test_a_run_split_by_a_save_equals_the_unbroken_run(tmp_path):
    w, _ = _w1952()
    runner.run(w, "1952-01", "1952-12", canon_source=CanonSource())
    ref = {m: w.history[f"1952-{m:02d}"] for m in range(7, 13)}
    w1, w0 = _w1952()
    runner.run(w1, "1952-01", "1952-06", canon_source=CanonSource())
    w1.save(tmp_path / "w")
    w2 = World.load(tmp_path / "w", w0.engines, w0.modes)
    w2.run_id = "world-run"
    w2.streams = Streams.from_plain(w1.streams.to_plain())                    # the runner saves the streams beside the World (runner.snapshot)
    runner.run(w2, "1952-07", "1952-12", canon_source=CanonSource())
    for m in range(7, 13):
        a, b = ref[m], w2.history[f"1952-{m:02d}"]
        for k in ("cpi_1939_100", "wpi_india_1939_100", "rbk_notes_crore", "bank_loans_lakh", "bank_credit_index", "bank_failures", "cpi_q1_1939_100"):
            assert b["indicators"][k] == a["indicators"][k], f"{m} {k}"
        assert [d for d in b["draws"] if d.get("kind") == "bank_failure"] == [d for d in a["draws"] if d.get("kind") == "bank_failure"]
        assert [p for p in b["posts"] if p["engine"] == "money"] == [p for p in a["posts"] if p["engine"] == "money"]


def test_a_fresh_run_to_1952_and_the_loaded_approved_world_hand_over_the_same_cpi(replay):
    """T-0065 item 7: the twin is conditioned on the approved series, so the CPI that money v2 takes at 1952-01 is canon's end-1951 value on both paths."""
    import copy
    w = replay
    import bt_phaseA_1949_51 as B
    B.step_range(w, "1951-03", "1951-12", CanonSource(), {})
    runner.step_month(w, Tick(1952, 1), canon_source=CanonSource())
    fresh = w.state["money"]
    wl, _ = _w1952()
    _step(wl, 1)
    loaded = wl.state["money"]
    fv, lv = w.by_key["money"].v2, wl.by_key["money"].v2
    assert fv["cpi0"] == pytest.approx(CANON_CPI_DEC_1951, rel=1e-9)
    assert fv["cpi0"] == pytest.approx(lv["cpi0"], rel=1e-12)
    # January itself still differs a little: the fresh run carries its own open-market premium and plan into the month (measured: 337.9 against 344.1,
    # 1.8%); the base the month starts from is the same
    assert fresh["month"]["cpi_kerala"] == pytest.approx(loaded["month"]["cpi_kerala"], rel=0.03)


def test_d42_o06_deposit_scale_is_the_ledgers_from_1959_only():
    """A-D42-O06: from deposits_ledger_scale.from (1959) failures, runs, panic, deposit interest and money.credit's deposits are on the ledger's
    hh + firm deposits; before it (the approved years) on the engine's own base D. Checked on a 1952 month with the date moved to 1952."""
    cfg0 = yaml.safe_load((paths.SIM / "params" / "money_v2.yaml").read_text(encoding="utf-8"))
    assert int(cfg0["deposits_ledger_scale"]["from"]) == 1959
    import kerala_sim.econ.monthly as mm
    orig = mm.money_config
    out = {}
    for frm in (9999, 1952):
        cfg = dict(cfg0, deposits_ledger_scale={"from": frm})
        mm.money_config = lambda path=None, c=cfg: c
        try:
            w, _ = _w1952()
            eng = w.by_key["money"]
            seen, lb = {}, eng._ledger_bal
            def spy(world, inst, instrument, sub="main", lb=lb, seen=seen):
                x = lb(world, inst, instrument, sub)
                seen.setdefault((inst, instrument), x)               # the balance at the start of the step
                return x
            eng._ledger_bal = spy
            _step(w, 1)
            led = seen.get(("hh", "deposits"), 0.0) + seen.get(("firm", "deposits"), 0.0)
        finally:
            mm.money_config = orig
        c = w.state["money"]["credit"]
        out[frm] = (float(c["bank_deposits_lakh"]), led - float(c.get("deposit_loss_lakh", 0.0)), float(eng.v2["dep"]))
    assert out[1952][0] == pytest.approx(out[1952][1])          # the ledger's figure, less this month's failure loss
    assert out[9999][0] == pytest.approx(out[9999][2])          # the engine's own D (as approved)
    assert abs(out[1952][0] - out[9999][0]) > 1.0
    assert out[1952][2] == pytest.approx(out[9999][2])           # D itself moves as before
