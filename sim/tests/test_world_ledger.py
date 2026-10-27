from __future__ import annotations

import copy
import random
import sys
from pathlib import Path

import pytest
import yaml

from kerala_sim import paths
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels, parse_label
from kerala_sim.world.engines.agriculture import landed_cost_lakh_per_tonne
from kerala_sim.world.errors import InvariantError
from kerala_sim.world.ledger import INSTITUTIONS, INSTRUMENTS, Ledger

PERIODS_DIR = str(paths.SIM / "periods")
if PERIODS_DIR not in sys.path:
    sys.path.insert(0, PERIODS_DIR)
import y1951 as K


def test_double_entry():
    # random posts: sum of net lending over institutions == 0
    ledger = Ledger(opening={})
    rng = random.Random(42)
    insts = list(INSTITUTIONS)
    posts = []
    for _ in range(50):
        frm, to = rng.sample(insts, 2)
        amt = round(rng.uniform(1.0, 1000.0), 2)
        posts.append({
            "kind": "gov_purchase",
            "frm": frm,
            "to": to,
            "amount_lakh": amt,
        })
    ledger.apply(posts, "1952-01")
    nl = ledger.net_lending("1952-01")
    assert sum(nl.values()) == pytest.approx(0.0, abs=1e-9)
    ledger.check("1952-01")


def test_instrument_balance():
    # deposits as asset of hh equal liability of bank after deposit posts
    ledger = Ledger(opening={})
    post = {
        "kind": "deposit",
        "frm": "hh",
        "to": "bank",
        "amount_lakh": 50.0,
        "instrument": "deposits",
    }
    ledger.apply([post], "1952-01")
    assert ledger.balance("hh", "deposits") == 50.0
    assert ledger.balance("bank", "deposits") == 50.0
    assert ledger.balance("hh", "deposits") == ledger.balance("bank", "deposits")
    ledger.check("1952-01")


def test_invariant_failure_raises():
    # a one-sided physical rice entry raises InvariantError naming the account
    ledger = Ledger(opening={})
    ledger.post_physical("rice", "1952-01", harvest=100.0, consumption=30.0, stock=200.0)
    with pytest.raises(InvariantError) as exc_info:
        ledger.check("1952-01")
    assert "rice" in str(exc_info.value)


def test_opening_balances():
    # ledger_opening.yaml loads; every line of every dated sheet has source or assumption; each sheet balances
    p = paths.SIM / "params" / "ledger_opening.yaml"
    assert p.is_file()
    raw = yaml.safe_load(p.read_text(encoding="utf-8"))["opening"]
    assert {"1951-03", "1952-01"} <= set(raw)
    for date, sheet in raw.items():
        assert len(sheet["entries"]) > 0
        for row in sheet["entries"]:
            assert "institution" in row
            assert "instrument" in row
            assert "amount_lakh" in row
            assert "source" in row or "assumption" in row
        for spec in sheet.get("physical", {}).values():
            assert "source" in spec or "assumption" in spec
        ledger = Ledger(opening=sheet["entries"])
        ledger.check(date)


def test_shadow_posts_not_applied():
    # an engine in shadow mode posting tax:x: the ledger's net lending is unchanged
    w = K.load_world(1951)
    # Set commodities and development engines to shadow mode for 1951 to avoid unlagged shadow leak
    w.modes.rules.insert(0, {"years": "1951", "engines": ["commodities", "development"], "mode": "shadow"})
    tick = Tick(1951, 3)
    rec = runner.step_month(w, tick, canon_source=CanonSource())

    # Commodities was in shadow mode: its posts are in shadow record, not record["posts"]
    assert "commodities" in rec["shadow"]
    shadow_posts = rec["shadow"]["commodities"]["posts"]
    assert any(p["kind"].startswith("tax:") for p in shadow_posts)
    assert not any(p.get("engine") == "commodities" for p in rec["posts"])

    # Net lending in ledger does not include commodities' tax:export_duty
    by = {e.key: e for e in w.engines}
    led = by["ledger"].ledger
    nl = led.net_lending(tick.label)
    # Duty was not applied to net lending (row net lending only reflects imports)
    assert nl["row"] == pytest.approx(rec["indicators"].get("rice_imports_t", 0.0) * landed_cost_lakh_per_tonne(tick.label), abs=1e-5)


def test_native_1951_closes():
    # the 1951 native replay (parity harness) with the ledger engine: check() passes
    # every month; fund balance equals commodities' own state each month
    w = K.load_world(1951)
    w.run_id = "world-run"
    runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
    all_months = labels("1951-03", "1951-12")
    for lbl in all_months:
        rec = w.history[lbl]
        ind = rec["indicators"]
        assert "ledger_fund_lakh" in ind
        assert "stabilisation_fund_lakh" in ind
        assert ind["ledger_fund_lakh"] == pytest.approx(ind["stabilisation_fund_lakh"], abs=0.1)
    # on the path the sheet was taken from, the sheet's rice stock holds (no override)
    assert {e.key: e for e in w.engines}["ledger"].opening_note == ""


class _StubWorld:
    """Just enough of World for one engine step: get() reads a dict, put() records."""

    def __init__(self, data: dict) -> None:
        self.data = data
        self.run_id = "stub"

    def get(self, path, key):
        return self.data[path]

    def put(self, path, value, key):
        self.data[path] = value


def _opening_for_fund(fund: float, notes: float) -> list[dict]:
    return [
        {"institution": "rbk", "sub": "stabilisation_fund", "instrument": "fund", "amount_lakh": fund, "side": "liability"},
        {"institution": "gov", "sub": "stabilisation_fund", "instrument": "fund", "amount_lakh": fund, "side": "asset"},
        {"institution": "rbk", "sub": "main", "instrument": "currency", "amount_lakh": notes, "side": "liability"},
        {"institution": "hh", "sub": "main", "instrument": "currency", "amount_lakh": notes, "side": "asset"},
    ]


def test_fund_release_larger_than_duty():
    # a month with a release larger than the duty: the gross flows keep the ledger fund equal to the engine's state
    from kerala_sim.world.engines.commodities import Commodities
    from kerala_sim.world.kits import commodity

    eng = Commodities()
    eng.init(None, Tick(1950, 8))
    cfg = eng.cfg
    base = {c: commodity.base_price(info["price"], cfg["base_year"]) for c, info in cfg["commodities"].items() if info["price"]}
    eng.state["fund"] = {c: 100.0 for c in base}
    eng.state["below_run"] = {c: cfg["release_after"] for c in base}
    start = sum(eng.state["fund"].values())
    ledger = Ledger(opening=_opening_for_fund(start, 0.0))
    # one commodity above its 1949 average (duty), the others well below (release)
    prices = {c: p * 0.6 for c, p in base.items()}
    first = next(iter(prices))
    prices[first] = base[first] * 1.2
    world = _StubWorld({"drivers.month": {"prices": prices}})
    res = eng.step(world, Tick(1950, 9), [], None)
    out = world.data["commodities.month"]
    assert out["release_total_lakh"] > out["duty_total_lakh"] > 0
    ledger.apply(res.posts, "1950-09")
    ledger.check("1950-09")
    assert ledger.balance("rbk", "fund", sub="stabilisation_fund") == pytest.approx(out["fund_total_lakh"], abs=1e-6)
    assert ledger.balance("gov", "fund", sub="stabilisation_fund") == pytest.approx(out["fund_total_lakh"], abs=1e-6)


def test_note_contraction_posted(monkeypatch):
    # a month where notes contract: the ledger currency balance follows the engine's own state down
    from kerala_sim.world.engines import money as money_mod

    eng = money_mod.Money()
    eng.ms.notes_kerala_crore = 50.0
    ledger = Ledger(opening=_opening_for_fund(0.0, 5000.0))

    def fake_month(ms, year, month, premium, inr_per_krs=1.0):
        ms.notes_kerala_crore = 48.5
        return {"rbk_notes_crore": 48.5, "cpi_kerala": 100.0, "wpi_india": 100.0, "rbk_reserves_crore": 48.5}

    monkeypatch.setattr(money_mod.eco, "money_month", fake_month)
    world = _StubWorld({"agriculture.food": {"open_market_premium": 0.0}, "drivers.month": {"inr_usd": 4.76}})
    res = eng.step(world, Tick(1952, 1), [], None)
    assert [p["direction"] for p in res.posts] == ["decrease"]
    ledger.apply(res.posts, "1952-01")
    ledger.check("1952-01")
    assert ledger.balance("rbk", "currency") == pytest.approx(4850.0)
    assert ledger.balance("hh", "currency") == pytest.approx(4850.0)


def test_i3_gap_reported_not_raised():
    # a current flow without its financial leg shows as an I-3 gap and does not raise; a matched pair has no gap
    ledger = Ledger(opening={})
    ledger.apply([{"kind": "tax:export_duty", "frm": "row", "to": "gov", "amount_lakh": 10.0}], "1952-01")
    ledger.check("1952-01")
    gaps = ledger.i3_gaps("1952-01")
    assert gaps["gov"] == pytest.approx(-10.0)
    assert gaps["row"] == pytest.approx(10.0)
    ledger.apply([
        {"kind": "interest", "frm": "gov", "to": "hh", "amount_lakh": 4.0},
        {"kind": "deposit", "frm": "hh", "to": "bank", "amount_lakh": 4.0, "instrument": "deposits"},
    ], "1952-02")
    gaps = ledger.i3_gaps("1952-02")
    assert gaps["hh"] == pytest.approx(0.0)
    assert gaps["gov"] == pytest.approx(4.0)
    assert sum(gaps.values()) == pytest.approx(0.0, abs=1e-9)


def test_debt_service_posts_decrease_external_debt():
    # December debt service: interest is a current flow gov -> row, principal lowers gov_debt_ext on both sides
    ledger = Ledger(opening=[
        {"institution": "gov", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": 100.0, "side": "liability"},
        {"institution": "row", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": 100.0, "side": "asset"},
    ])
    ledger.apply([
        {"kind": "interest:external_debt", "frm": "gov", "to": "row", "amount_lakh": 5.0},
        {"kind": "repay", "frm": "gov", "to": "row", "amount_lakh": 20.0, "instrument": "gov_debt_ext", "direction": "decrease"},
    ], "1953-12")
    ledger.check("1953-12")
    assert ledger.balance("gov", "gov_debt_ext") == pytest.approx(80.0)
    assert ledger.balance("row", "gov_debt_ext") == pytest.approx(80.0)
    assert ledger.net_lending("1953-12")["gov"] == pytest.approx(-5.0)


def test_external_debt_matches_kit_loans():
    # F1: from 1951-03 to 1953-12 (native replay path), ledger's gov_debt_ext equals sum of kit's loans[].outstanding every month
    w = K.load_world(1951)
    all_months = labels("1951-03", "1953-12")
    by = {e.key: e for e in w.engines}
    dev = by["development"]
    ledger_eng = by["ledger"]
    for lbl in all_months:
        y, m = parse_label(lbl)
        runner.step_month(w, Tick(y, m), canon_source=CanonSource())
        expected_debt = sum(float(l["outstanding"]) for l in dev.state.get("loans", []))
        assert ledger_eng.ledger.balance("gov", "gov_debt_ext") == pytest.approx(expected_debt, abs=1e-5)



def test_export_duty_paid_by_exporters():
    # F6: the windfall export duty is a current flow from firm (exporters) to gov, not from the rest of the world
    from kerala_sim.world.engines.commodities import Commodities
    from kerala_sim.world.kits import commodity

    eng = Commodities()
    eng.init(None, Tick(1950, 8))
    cfg = eng.cfg
    base = {c: commodity.base_price(info["price"], cfg["base_year"]) for c, info in cfg["commodities"].items() if info["price"]}
    eng.state["fund"] = {c: 100.0 for c in base}
    prices = {c: p for c, p in base.items()}
    first = next(iter(prices))
    prices[first] = base[first] * 1.2
    world = _StubWorld({"drivers.month": {"prices": prices}})
    res = eng.step(world, Tick(1950, 9), [], None)
    out = world.data["commodities.month"]
    duty_posts = [p for p in res.posts if p["kind"] == "tax:export_duty"]
    assert len(duty_posts) == 1
    assert duty_posts[0]["frm"] == "firm"
    assert duty_posts[0]["to"] == "gov"
    assert duty_posts[0]["amount_lakh"] == pytest.approx(out["duty_total_lakh"], abs=1e-9)
    assert out["duty_total_lakh"] > 0
    ledger = Ledger(opening=_opening_for_fund(sum(eng.state["fund"].values()), 0.0))
    ledger.apply(res.posts, "1950-09")
    ledger.check("1950-09")
    nl = ledger.net_lending("1950-09")
    assert nl["firm"] == pytest.approx(-out["duty_total_lakh"], abs=1e-6)
    assert nl["gov"] == pytest.approx(out["duty_total_lakh"], abs=1e-6)
    assert nl["row"] == pytest.approx(0.0, abs=1e-9)


def test_development_accounts_match_engine():
    # F7 / T-0048 item 5: from 1951-03 to 1953-12 (native replay path), the ledger's Development Fund accounts (gov deposits,
    # one sub-account each) equal development.month.accounts every month, and the private credit line's loans equal its
    # outstanding stock. Each month's check() passes on the way (I-1, I-2, I-4).
    w = K.load_world(1951)
    all_months = labels("1951-03", "1953-12")
    by = {e.key: e for e in w.engines}
    dev = by["development"]
    ledger_eng = by["ledger"]
    for lbl in all_months:
        y, m = parse_label(lbl)
        runner.step_month(w, Tick(y, m), canon_source=CanonSource())
        led = ledger_eng.ledger
        out = dev.history[lbl]
        accounts = out.get("accounts", {})
        for acc in ("edu_health", "industry_jv", "private_credit"):
            assert led.balance("gov", "deposits", sub=acc) == pytest.approx(float(accounts.get(acc, 0.0)), abs=1e-5), (lbl, acc)
        if out.get("active"):
            assert led.balance("gov", "loans", sub="private_credit") == pytest.approx(
                float(out["private"]["outstanding"]), abs=1e-5
            ), lbl


def test_fund_release_paid_to_households():
    # T-0048 item 5: a release is a current transfer from gov to households, on top of the fund leg that takes it from the Fund
    from kerala_sim.world.engines.commodities import Commodities
    from kerala_sim.world.kits import commodity

    eng = Commodities()
    eng.init(None, Tick(1950, 8))
    cfg = eng.cfg
    base = {c: commodity.base_price(info["price"], cfg["base_year"]) for c, info in cfg["commodities"].items() if info["price"]}
    eng.state["fund"] = {c: 100.0 for c in base}
    eng.state["below_run"] = {c: cfg["release_after"] for c in base}
    prices = {c: p * 0.6 for c, p in base.items()}
    world = _StubWorld({"drivers.month": {"prices": prices}})
    res = eng.step(world, Tick(1950, 9), [], None)
    out = world.data["commodities.month"]
    assert out["release_total_lakh"] > 0
    transfers = [p for p in res.posts if p["kind"] == "transfer:fund_release"]
    assert len(transfers) == 1
    assert (transfers[0]["frm"], transfers[0]["to"]) == ("gov", "hh")
    assert transfers[0]["amount_lakh"] == pytest.approx(out["release_total_lakh"], abs=1e-9)


def test_opening_sheet_dates_and_holder_labels():
    # F9 / T-0048 item 6: the 1951-03 sheet holds the end-1950 debt stock, not the end-1951 one; holder lines are assumptions
    # (not sources); equity is 4.67% of GDP, not 5%; the 1952-01 external debt cites the kit's loans stock
    p = paths.SIM / "params" / "ledger_opening.yaml"
    raw = yaml.safe_load(p.read_text(encoding="utf-8"))["opening"]

    def rows(date, instrument, institution=None, sub=None):
        return [
            r for r in raw[date]["entries"]
            if r["instrument"] == instrument
            and (institution is None or r["institution"] == institution)
            and (sub is None or r["sub"] == sub)
        ]

    debt_march = rows("1951-03", "gov_debt_dom", "gov")[0]
    assert debt_march["amount_lakh"] == pytest.approx(493.91, abs=0.01)
    assert "1950" in debt_march["source"]
    for date in ("1951-03", "1952-01"):
        assert "source" not in rows(date, "gov_debt_dom", "bank")[0]
        assert "assumption" in rows(date, "gov_debt_dom", "bank")[0]
        assert "assumption" in rows(date, "deposits", "hh", "main")[0]
        assert "assumption" in rows(date, "loans", "coop", "main")[0]
        assert "4.67%" in rows(date, "equity", "firm")[0]["assumption"]
        assert rows(date, "equity", "firm")[0]["amount_lakh"] / 53524.3 * 100 == pytest.approx(4.67, abs=0.01)
    ext = rows("1952-01", "gov_debt_ext", "row")[0]
    assert "debt_outstanding_lakh" in ext["source"]
    assert "external_secured_lakh" not in ext["source"]


def test_runner_rejects_bad_posts():
    # F10 / T-0048 item 7: the runner's post check rejects an unknown institution, an unknown instrument, and an amount
    # that is not finite or is below 0; a valid post passes
    from kerala_sim.world.contract import Result
    from kerala_sim.world.errors import PostError

    class _Eng:
        key = "probe"
        posts = ("loan", "fund", "gov_purchase")

    good = {"kind": "loan", "frm": "row", "to": "gov", "amount_lakh": 1.0, "instrument": "gov_debt_ext"}
    bad = [
        {"kind": "loan", "frm": "xx", "to": "gov", "amount_lakh": 1.0, "instrument": "gov_debt_ext"},
        {"kind": "loan", "frm": "row", "to": "yy", "amount_lakh": 1.0, "instrument": "gov_debt_ext"},
        {"kind": "loan", "frm": "row", "to": "gov", "amount_lakh": 1.0, "instrument": "bonds"},
        {"kind": "loan", "frm": "row", "to": "gov", "amount_lakh": float("nan"), "instrument": "gov_debt_ext"},
        {"kind": "loan", "frm": "row", "to": "gov", "amount_lakh": float("inf"), "instrument": "gov_debt_ext"},
        {"kind": "loan", "frm": "row", "to": "gov", "amount_lakh": -1.0, "instrument": "gov_debt_ext"},
        {"kind": "loan", "frm": "row", "to": "gov", "amount_lakh": "lots", "instrument": "gov_debt_ext"},
    ]
    for post in bad:
        record = {"posts": []}
        with pytest.raises(PostError):
            runner._check_and_record_posts(_Eng(), Result(posts=[copy.deepcopy(post)]), record)
        assert record["posts"] == []
    record = {"posts": []}
    runner._check_and_record_posts(_Eng(), Result(posts=[dict(good)]), record)
    assert len(record["posts"]) == 1


def test_ledger_check_raises_on_nonfinite_balance():
    # a NaN balance would pass I-1 and I-2 (abs(nan) > tol is False); check() raises on it
    ledger = Ledger(opening=[
        {"institution": "gov", "sub": "main", "instrument": "gov_debt_dom", "amount_lakh": float("nan"), "side": "liability"},
        {"institution": "bank", "sub": "main", "instrument": "gov_debt_dom", "amount_lakh": 1.0, "side": "asset"},
    ])
    with pytest.raises(InvariantError) as exc_info:
        ledger.check("1951-03")
    assert "non-finite" in str(exc_info.value)


def test_ledger_check_raises_on_unknown_names():
    # an unknown institution or instrument holds balances that the sums never see; check() raises on them
    ledger = Ledger(opening=[{"institution": "xx", "sub": "main", "instrument": "deposits", "amount_lakh": 5.0, "side": "asset"}])
    with pytest.raises(InvariantError):
        ledger.check("1951-03")
    ledger = Ledger(opening=[{"institution": "bank", "sub": "main", "instrument": "bonds", "amount_lakh": 5.0, "side": "liability"}])
    with pytest.raises(InvariantError):
        ledger.check("1951-03")


def test_ledger_lists_negative_stock_as_warning():
    # repaying more than is owed: the stocks go negative, I-1 and I-2 still hold, check() does not raise, and the
    # negative balances are listed for the month
    ledger = Ledger(opening=[
        {"institution": "gov", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": 10.0, "side": "liability"},
        {"institution": "row", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": 10.0, "side": "asset"},
    ])
    ledger.apply([{"kind": "repay", "frm": "gov", "to": "row", "amount_lakh": 15.0, "instrument": "gov_debt_ext", "direction": "decrease"}], "1953-12")
    ledger.check("1953-12")
    listed = {(r["institution"], r["instrument"]) for r in ledger.negative_stocks("1953-12")}
    assert listed == {("gov", "gov_debt_ext"), ("row", "gov_debt_ext")}
    ledger.apply([], "1954-01")
    ledger.check("1954-01")
    assert len(ledger.negative_stocks("1954-01")) == 2


def test_debt_service_interest_posted_in_due_year():
    # F11 / T-0048 item 8: the external interest for year Y is posted in December Y, the year it is due. The kit computes it
    # in December Y-1 (debt_service(state, Y)), and that is the amount the kit holds in debt_paid[Y]. Nothing is posted in
    # the December the kit computed it in.
    w = K.load_world(1951)
    by = {e.key: e for e in w.engines}
    dev = by["development"]
    posted: dict[str, list[float]] = {}
    for lbl in labels("1951-03", "1953-12"):
        y, m = parse_label(lbl)
        rec = runner.step_month(w, Tick(y, m), canon_source=CanonSource())
        interest = [p["amount_lakh"] for p in rec["posts"] if p["kind"] == "interest:external_debt"]
        if interest:
            posted[lbl] = interest
    assert "1951-12" not in posted
    for year in (1952, 1953):
        stored = dev.state["debt_paid"][str(year)]["interest_lakh"]
        expected = [stored] if stored > 0 else []
        assert posted.get(f"{year}-12", []) == pytest.approx(expected, abs=1e-9), year
    assert set(posted) == {f"{y}-12" for y in (1952, 1953) if dev.state["debt_paid"][str(y)]["interest_lakh"] > 0}


def test_i2_tolerance_is_relative_for_large_negative_sums():
    """T-0065 item 5: the 1978-02 halt. Both sums of 'deposits' were about -41,127 lakh and differed by 1e-9 (rounding, 2.6e-14 relative); the scale was
    max(assets, liabilities) of two negatives = 1.0, so the tolerance was absolute. The relative tolerance (1e-9) must hold; a real gap still raises."""
    big = 41127.2459308693
    ledger = Ledger(opening=[
        {"institution": "hh", "sub": "main", "instrument": "deposits", "amount_lakh": -big, "side": "asset"},
        {"institution": "bank", "sub": "main", "instrument": "deposits", "amount_lakh": -(big + 1.1e-9), "side": "liability"},
    ])
    ledger.check("1978-02")
    bad = Ledger(opening=[
        {"institution": "hh", "sub": "main", "instrument": "deposits", "amount_lakh": -big, "side": "asset"},
        {"institution": "bank", "sub": "main", "instrument": "deposits", "amount_lakh": -(big + 1.0), "side": "liability"},
    ])
    with pytest.raises(InvariantError):
        bad.check("1978-02")
