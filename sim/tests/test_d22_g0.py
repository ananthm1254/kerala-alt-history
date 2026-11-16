"""T-0133, D22 phase G0: the ledger extension (nbfi, ins, new instruments), sub-account sums (A-FS-1), the revaluation account
(A-FS-2), the four flow-of-funds matrices (A-FS-3) and the era gates (A-FS-4)."""
from __future__ import annotations

import copy

import pytest

from kerala_sim import paths
from kerala_sim.world import finance_era as FE
from kerala_sim.world.engines.finance import Finance
from kerala_sim.world.errors import InvariantError
from kerala_sim.world.ledger import DEFAULT_LIABILITIES, INSTITUTIONS, INSTRUMENTS, Ledger

TOL = 1e-6
W1958 = "world-1958-01_1958-12-steer-s1958/world_approved"
HAVE = (paths.RUNS / W1958).is_dir()


def post(kind, frm, to, amt, **kw):
    return {"kind": kind, "engine": "t", "frm": frm, "to": to, "amount_lakh": float(amt), **kw}


def synthetic() -> Ledger:
    led = Ledger(opening={
        "hh": {"main": {"deposits": 500.0, "currency": 50.0}},
        "bank": {"main": {"deposits": 600.0, "currency": 10.0, "loans": 200.0, "gov_debt_dom": 300.0}},
        "firm": {"main": {"loans": 200.0, "deposits": 100.0}},
        "rbk": {"main": {"currency": 60.0}},
        "gov": {"main": {"gov_debt_dom": 300.0}},
    })
    return led


# ---------------------------------------------------------------------------------------------- institutions and instruments
def test_new_institutions_and_instruments_exist_with_default_sides():
    for inst in ("nbfi", "ins"):
        assert inst in INSTITUTIONS
    for instr in ("small_savings", "chit", "ins_reserves", "debentures", "public_deposits", "refinance"):
        assert instr in INSTRUMENTS
    assert DEFAULT_LIABILITIES["small_savings"] == {"gov"}
    assert DEFAULT_LIABILITIES["chit"] == {"nbfi"}
    assert DEFAULT_LIABILITIES["ins_reserves"] == {"ins"}
    assert DEFAULT_LIABILITIES["debentures"] == {"firm", "se"}
    assert DEFAULT_LIABILITIES["public_deposits"] == {"firm", "nbfi"}
    assert DEFAULT_LIABILITIES["refinance"] == {"bank", "coop", "nbfi"}
    assert "nbfi" in DEFAULT_LIABILITIES["deposits"]
    led = Ledger(opening={"hh": {"main": {"small_savings": 40.0}}, "gov": {"main": {"small_savings": 40.0}}})
    assert led.side("gov", "main", "small_savings") == "liability" and led.side("hh", "main", "small_savings") == "asset"
    led.check("1959-01")
    # loans at nbfi / ins: an asset by default, a liability when the sub says so
    led = Ledger(opening=[{"institution": "nbfi", "instrument": "loans", "amount_lakh": 10.0},
                          {"institution": "firm", "instrument": "loans", "amount_lakh": 10.0},
                          {"institution": "ins", "sub": "borrower", "instrument": "loans", "amount_lakh": 5.0, "side": "liability"},
                          {"institution": "bank", "instrument": "loans", "amount_lakh": 5.0}])
    assert led.side("nbfi", "main", "loans") == "asset" and led.side("ins", "borrower", "loans") == "liability"
    led.check("1959-01")


def test_old_saved_ledger_loads_unchanged_and_new_institutions_stay_out_of_reports():
    led = synthetic()
    led.apply([post("wage:private", "firm", "hh", 5.0)], "1959-01")
    plain = led.to_plain()
    assert "revaluation" not in plain and "nonfin" not in plain          # an unused feature leaves the saved file as it was
    assert set(plain["balances"]) == {"hh", "firm", "se", "coop", "bank", "rbk", "gov", "row"}
    assert set(led.net_lending("1959-01")) == {"hh", "firm", "se", "coop", "bank", "rbk", "gov", "row"}
    assert set(led.i3_gaps("1959-01")) == set(led.net_lending("1959-01"))
    again = Ledger.from_plain(copy.deepcopy(plain))
    assert again.to_plain() == plain
    assert again.balance("hh", "deposits") == led.balance("hh", "deposits")
    again.check("1959-01")
    old = {k: v for k, v in plain.items() if k not in ("revaluation", "nonfin", "year_posts")}      # a file written before G0
    assert Ledger.from_plain(old).balance("bank", "loans") == 200.0


def test_new_institutions_report_once_they_hold_something():
    led = synthetic()
    led.apply([post("fin", "hh", "nbfi", 20.0, instrument="deposits", direction="increase"),
               post("fin", "hh", "nbfi", 20.0, instrument="deposits", direction="decrease")], "1959-01")
    assert "nbfi" in led.net_financial_assets()
    led.check("1959-01")


# ---------------------------------------------------------------------------------------------- A-FS-1
def test_sector_balance_is_the_sum_of_subs_and_moving_to_a_sub_changes_no_sector_total():
    led = synthetic()
    before = {(i, k): led.sector_balance(i, k) for i in INSTITUTIONS for k in INSTRUMENTS}
    assert led.sector_balance("hh", "deposits") == pytest.approx(500.0) == led.balance("hh", "deposits")
    # name an entity: move 120 of the firms' deposits from main to firm:acme and 40 from main to the bin
    led.apply([post("name", "firm", "firm", 120.0, instrument="deposits", sub={"frm_sub": "main", "to_sub": "acme"}),
               post("name", "firm", "firm", 40.0, instrument="deposits", sub={"frm_sub": "main", "to_sub": "bin:trade:small"})], "1959-01")
    assert led.subs("firm", "deposits") == ["acme", "bin:trade:small", "main"]
    assert led.balance("firm", "deposits", sub="acme") == 120.0 and led.balance("firm", "deposits", sub="main") == 100.0 - 160.0
    assert led.sector_balance("firm", "deposits") == pytest.approx(sum(led.balance("firm", "deposits", sub=s) for s in led.subs("firm")))
    after = {(i, k): led.sector_balance(i, k) for i in INSTITUTIONS for k in INSTRUMENTS}
    assert after == pytest.approx(before)
    led.check("1959-01")                                                   # I-1 to I-4 still hold
    assert led.net_lending("1959-01")["firm"] == 0.0


# ---------------------------------------------------------------------------------------------- A-FS-2
def test_revalue_with_counterpart_keeps_i2_leaves_net_lending_and_moves_net_worth():
    led = synthetic()
    led.apply([post("wage:private", "firm", "hh", 5.0)], "1959-01")
    led.check("1959-01")
    nl = led.net_lending("1959-01")
    nw0 = led.net_worth()
    gain = led.revalue("gov", "main", "gov_debt_dom", 350.0, "1959-01", counterpart=("hh", "main"))   # the bond's value moves +50
    assert gain == pytest.approx(-50.0)                                    # the issuer's liability rose: its net worth fell
    led.check("1959-01")                                                   # I-2 holds: both sides moved
    assert led.net_lending("1959-01") == nl                                # not a flow
    gaps = led.i3_gaps("1959-01")
    assert gaps["gov"] == 0.0 and gaps["hh"] == pytest.approx(-5.0) and gaps["firm"] == pytest.approx(5.0)   # the unlegged wage only; revaluation adds none
    nw1 = led.net_worth()
    assert nw1["gov"] == pytest.approx(nw0["gov"] - 50.0) and nw1["hh"] == pytest.approx(nw0["hh"] + 50.0)
    rec = led.revaluation("1959-01")
    assert rec["gov"]["gov_debt_dom"] == pytest.approx(-50.0) and rec["hh"]["gov_debt_dom"] == pytest.approx(50.0)
    assert sum(r.get("gov_debt_dom", 0.0) for r in rec.values()) == pytest.approx(0.0)
    # a holder-side revaluation: the asset falls, the liability follows
    led.revalue("hh", "main", "gov_debt_dom", 300.0, "1959-01", counterpart="gov:main")
    led.check("1959-01")
    # the gain survives a save and a load
    assert Ledger.from_plain(led.to_plain()).revaluation("1959-01") == led.revaluation("1959-01")


def test_revalue_financial_instrument_without_counterpart_raises():
    led = synthetic()
    with pytest.raises(ValueError):
        led.revalue("gov", "main", "gov_debt_dom", 350.0, "1959-01")
    assert led.balance("gov", "gov_debt_dom") == 300.0                     # nothing moved


def test_revalue_nonfinancial_asset():
    led = synthetic()
    led.set_nonfin("hh", "land", 1000.0)
    nw0 = led.net_worth()["hh"]
    assert led.revalue("hh", "main", "land", 1250.0, "1959-12") == pytest.approx(250.0)
    assert led.net_worth()["hh"] == pytest.approx(nw0 + 250.0)
    led.check("1959-12")
    assert led.net_lending("1959-12")["hh"] == 0.0


# ---------------------------------------------------------------------------------------------- A-FS-3: the matrices
def _closes(year: dict) -> None:
    bs, tr, rv = year["balance_sheet"], year["transactions"], year["revaluation"]
    for instr, s in bs["row_sums"].items():
        assert abs(s) < TOL, f"balance sheet row {instr}: {s}"
    for kind, s in {**tr["row_sums"]["current"], **tr["row_sums"]["capital"], **tr["row_sums"]["financial"]}.items():
        assert abs(s) < TOL, f"transactions row {kind}: {s}"
    for inst, g in tr["column_gap"].items():
        assert abs(g) < TOL, f"transactions column {inst}: gap {g}"
    for instr, s in rv["row_sums"].items():
        assert abs(s) < TOL, f"revaluation row {instr}: {s}"
    # each column of the flow of funds: saving - investment + capital transfers = net acquisition
    for inst, c in year["flow_of_funds"].items():
        assert abs(c["saving"] - c["investment"] + c["capital_transfers"] - c["net_acquisition_total"]) < TOL, inst
        assert abs(sum(c["net_acquisition"].values()) - c["net_acquisition_total"]) < TOL
    # net worth = net financial assets + non-financial assets, and the financial rows sum to the column
    for inst in bs["net_financial_assets"]:
        assert bs["net_worth"][inst] == pytest.approx(bs["net_financial_assets"][inst] + bs["nonfinancial_assets"][inst])


def _month(led: Ledger, label: str, posts: list[dict]) -> dict:
    led.apply(posts, label)
    led.check(label)
    return Finance.month_summary(led, label)


def test_matrices_close_on_a_synthetic_ledger_with_a_revaluation():
    led = synthetic()
    m1 = _month(led, "1959-11", [
        post("wage:private", "firm", "hh", 30.0), post("wage_leg", "firm", "hh", 30.0, instrument="deposits", direction="transfer"),
        post("bank_credit", "bank", "firm", 40.0, instrument="loans", direction="increase"),
        post("bank_credit", "bank", "firm", 40.0, instrument="deposits", direction="increase"),
    ])
    m2 = _month(led, "1959-12", [
        post("bond", "gov", "bank", 25.0, instrument="gov_debt_dom", direction="increase"),
        post("bond_cash", "bank", "gov", 25.0, instrument="deposits", direction="increase"),
        post("grant", "gov", "firm", 3.0, capital=True), post("grant_leg", "gov", "firm", 3.0, instrument="deposits", direction="transfer"),
    ])
    led.revalue("gov", "main", "gov_debt_dom", 350.0, "1959-12", counterpart=("bank", "main"))     # the bonds are worth 25 more... on a 325 base
    m2["reval"] = led.revaluation("1959-12")
    led.check("1959-12")
    year = Finance.year_matrices(led, [m1, m2], "1959-12")
    _closes(year)
    assert year["revaluation"]["financial"]["gov_debt_dom"]["gov"] == pytest.approx(-25.0)
    assert year["revaluation"]["financial"]["gov_debt_dom"]["bank"] == pytest.approx(25.0)
    assert year["flow_of_funds"]["hh"]["net_lending"] == pytest.approx(30.0)
    assert year["flow_of_funds"]["hh"]["net_acquisition"]["deposits"] == pytest.approx(30.0)
    assert year["balance_sheet"]["rows"]["gov_debt_dom"]["gov"] == pytest.approx(-350.0)
    assert year["balance_sheet"]["rows"]["gov_debt_dom"]["bank"] == pytest.approx(350.0)
    assert year["transactions"]["capital"]["grant"]["firm"] == pytest.approx(3.0)
    assert year["flow_of_funds"]["firm"]["capital_transfers"] == pytest.approx(3.0)


def test_a_missing_leg_shows_in_the_column_and_is_not_balanced():
    led = synthetic()
    m = _month(led, "1959-12", [post("wage:private", "firm", "hh", 30.0)])      # no deposit legs
    year = Finance.year_matrices(led, [m], "1959-12")
    gap = year["transactions"]["column_gap"]
    assert gap["hh"] == pytest.approx(30.0) and gap["firm"] == pytest.approx(-30.0)


@pytest.mark.skipif(not HAVE, reason="needs the approved 1958 World (sim/runs/world-1958-...)")
def test_1959_world_run_matrices_close_from_the_approved_1958_world():
    from kerala_sim.world.modes import Modes
    from kerala_sim.world.registry import load_engines
    from kerala_sim.world.runner import run
    from kerala_sim.world.state import World

    engines = [e for e in load_engines(paths.SIM / "params" / "engines.yaml") if e.key != "worldtrade"]    # the trade tables are not in every checkout
    assert any(e.key == "finance" for e in engines)
    modes = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
    w = World.load(paths.RUNS / W1958, engines=engines, modes=modes)
    run(w, "1959-01", "1959-12")
    assert not w.halt
    year = w.state["finance"]["year"]
    assert year["label"] == "1959-12" and len(year["months"]) == 12
    _closes(year)
    assert w.state["finance"]["month"]["active"] is True
    assert year["balance_sheet"]["rows"]["deposits"]["bank"] < 0.0           # the banks' deposits are a liability (negative)
    assert abs(year["transactions"]["net_lending"]["gov"]) > 0.0


# ---------------------------------------------------------------------------------------------- A-FS-4: the gates
def test_gate_is_closed_before_earliest_open_after_and_honours_requires():
    assert not FE.gate_open("rule_banking_companies_act", "1948-12", {"rbk_exists": 1})      # Ceylon "1949" (a bare year = January) is earlier than India 1949-03
    assert FE.gate_open("rule_banking_companies_act", "1949-01", {"rbk_exists": 1})
    assert not FE.gate_open("rule_banking_companies_act", "1950-01")                          # requires fails: rbk_exists missing
    assert not FE.gate_open("rule_banking_companies_act", "1950-01", {"rbk_exists": 0})
    assert FE.gate_open("rule_banking_companies_act", "1950-01", {"rbk_exists": 1})
    # earliest is the earlier of India and Ceylon: deposit insurance has India 1961-12 only
    assert FE.earliest("rule_deposit_insurance") == (1961, 12)
    assert FE.earliest("rule_variable_reserve_requirement") == (1951, 1)                     # Ceylon 1951-01 before India 1962-09
    assert not FE.gate_open("rule_deposit_insurance", "1961-11", {"rbk_exists": 1})
    assert FE.gate_open("rule_deposit_insurance", "1961-12", {"rbk_exists": 1})
    # `earliest: start` and canon dates
    assert FE.gate_open("rbk", "1947-08") and FE.gate_open("chit", "1947-08")
    assert FE.earliest("rule_capital_issues_control") == (1947, 8)


def test_every_item_is_well_formed_and_dates_parse():
    items = FE.items()
    assert len(items) >= 50
    for item_id, it in items.items():
        assert it["kind"] in FE.KINDS and set(it["band"]) == {"india", "ceylon", "world"}, item_id
        FE.earliest(item_id)
        for d in (it["band"]["india"], it["band"]["ceylon"], it.get("canon")):
            assert d is None or FE._ym(d) is not None, (item_id, d)
        FE.gate_open(item_id, "1960-01", {})                                                  # requires parses
    for need in ("rbk", "stock_exchange_first", "stock_exchange_second", "kidc", "plantation_finance_corp", "coir_export_board"):
        assert need in items


def test_early_opening_is_capped_flagged_and_canon_counts_when_before_earliest():
    base = {"rbk_exists": 1}
    assert FE.opened_early("1958-12", base) == []
    grant = {"rule_deposit_insurance": {"from": "1955-01", "years": 7}}
    ctx = {**base, "grants": grant}
    assert FE.lead_years("rule_deposit_insurance", "1958-12", ctx) == pytest.approx(5.0)       # capped at max_lead_years (5)
    assert FE.gate_open("rule_deposit_insurance", "1956-12", ctx) and not FE.gate_open("rule_deposit_insurance", "1956-11", ctx)
    assert [r["id"] for r in FE.opened_early("1958-12", ctx)] == ["rule_deposit_insurance"]
    assert FE.lead_years("rule_deposit_insurance", "1956-06", ctx) == 0.0                      # not open yet that month
    ctx2 = {**base, "grants": grant, "max_lead_years": 2}
    assert FE.lead_years("rule_deposit_insurance", "1960-06", ctx2) == pytest.approx(2.0)
    assert FE.default_max_lead_years() == 5.0
    # canon before the band: the Foreign Investment Act 1958 is after its band (India 1948), so not early
    assert FE.lead_years("rule_foreign_investment_act", "1958-12") == 0.0


def test_lever_file_has_the_two_g0_levers():
    import yaml
    d = yaml.safe_load((paths.SIM / "policy" / "params" / "finance.yaml").read_text(encoding="utf-8"))
    assert {"finance.on", "finance.era.max_lead_years"} <= set(d)     # later phases add their own (D22 section 21)
    assert d["finance.on"]["default"] == 1 and d["finance.era.max_lead_years"]["default"] == 5
    for v in d.values():
        assert {"unit", "default", "by", "changes", "note"} <= set(v)
