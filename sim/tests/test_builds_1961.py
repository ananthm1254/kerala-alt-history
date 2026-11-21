"""Functional tests for the builds before 1961 (collab/BUILDS-BEFORE-1961.md, skill year-builds): each lever must reach the World.
One shared run (1961-01..1961-07 from the approved end-1960 World) with the February 1961 election; the test lifts the CPK's utility
constant in January so the election changes the government (A2, A3), and reads the channels each month."""
import copy

import pytest

from conftest import shared_once

START = "world-1960-01_1960-12-steer-s1960/world_approved"
END = "1961-07"
ELECTIONS = {"1961": {"month": "1961-02", "system": "constitution", "cutoff": "1960-12", "mmp_rule": None}}
CPK_LIFT = 1.5          # test only: added to the CPK's utility constant from January, so that the CPK wins outright


def _compute():
    from kerala_sim import paths
    from kerala_sim.world import steer as S
    from kerala_sim.world.runner import run, CanonSource
    from kerala_sim.world.contract import labels
    st = S.validate({"year": 1961, "seeds": {"canon": 1961}, "start_from": str(paths.RUNS / START), "reseed": True,
                     "clear_halt": True, "autonomy": {"autonomous": True}, "directives": [], "elections": copy.deepcopy(ELECTIONS)})
    w = S.load_world(st)
    w.steer = st
    gov = w.by_key.get("government")
    gov.stop_on_fork = False
    pw = w.by_key["politics"].pw
    next(p for p in pw.parties if p.key == "communist_party").alpha += CPK_LIFT
    out = {}
    for lbl in labels("1961-01", END):
        run(w, lbl, lbl, canon_source=CanonSource())
        h = w.by_key["legislature"].leg.house
        rec = {"gov": list(pw.gov.get("parties", [])), "house_gov": list(h.gov), "pm": h.pm,
               "ministers": [(m.name, m.party, m.minister) for m in h.members if m.minister],
               "intention": dict(pw.intention()), "approval": float(pw.approval()),
               "elections": [dict(x) for x in pw.history if x.get("kind") == "election"][-1:],
               "changes": [dict(x) for x in pw.history if x.get("kind") == "change_of_government"],
               "endorse_leanings": bool(getattr(pw, "endorse_leanings", False)),
               "core_pid": float((getattr(pw, "covert", None) or {}).get("core_pid", 0.0) or 0.0),
               "ledger_rows": copy.deepcopy(list(gov.ledger_rows))}
        leg = w.by_key["legislature"].leg
        rec["ordinances"] = [dict(o) for o in leg.ordinances if o["iso"] >= "1961"]
        rec["ord_bills"] = {o["bill"]: {"status": leg.bills[o["bill"]].status, "passed_iso": leg.bills[o["bill"]].passed_iso,
                                        "act_no": leg.bills[o["bill"]].act_no} for o in rec["ordinances"] if o["bill"] in leg.bills}
        for c in ("government.local_grant", "government.budget", "agriculture.ration"):
            try:
                rec[c] = copy.deepcopy(w.get(c, "test"))
            except Exception:
                rec[c] = None
        out[lbl] = rec
    return out


@pytest.fixture(scope="module")
def run1961():
    return shared_once("builds_1961_run", _compute)


GRANT = "Grants to village panchayats (land revenue share, new)"


@pytest.mark.xdist_group("builds1961")
def test_a1_grant_paid_from_april_and_booked(run1961):
    """A1 (A-LBD-23b): nothing before April 1961; from April a monthly transfer of a twelfth of 10% of land revenue, a supplementary
    head for April-June in the year in force, and the July budget's head for the coming year."""
    assert run1961["1961-03"]["government.local_grant"] in (None, {}) or run1961["1961-03"]["government.local_grant"].get("label") != "1961-03"
    apr = run1961["1961-04"]["government.local_grant"]
    assert apr["label"] == "1961-04" and apr["share"] == pytest.approx(0.1)
    assert apr["month_lakh"] == pytest.approx(apr["annual_lakh"] / 12.0, rel=1e-3) and apr["annual_lakh"] > 0
    supp = [r for r in run1961["1961-04"]["ledger_rows"] if r["head"] == GRANT and r["id"].endswith("supp")]
    assert len(supp) == 1 and supp[0]["year"] == 1961 and supp[0]["lakh"] == pytest.approx(apr["annual_lakh"] * 3 / 12, rel=1e-3)
    jul = run1961["1961-07"]
    rows = [r for r in jul["ledger_rows"] if r["head"] == GRANT]
    assert rows and rows[0]["year"] == 1962 and rows[0]["kind"] == "set_head"
    assert jul["government.budget"]["local_grant"]["annual_lakh"] == pytest.approx(rows[0]["lakh"])
    assert jul["government.local_grant"]["paid_to_date_lakh"] > 3 * apr["month_lakh"]


@pytest.mark.xdist_group("builds1961")
def test_a4_a5_levers_reach_politics(run1961):
    """A4 (A-PC-E1) and A5 (A-J2k): both switches are on in the January 1961 politics world."""
    assert run1961["1961-01"]["endorse_leanings"] is True
    assert run1961["1961-01"]["core_pid"] == pytest.approx(0.4)


@pytest.mark.xdist_group("builds1961")
def test_a2_new_ministry_after_a_change_of_government(run1961):
    """A2 (A-PO-F1): after a CPK win no minister of the old government stays; the Prime Minister is a CPK member; the appointment rule
    fills portfolios only from the governing parties."""
    feb = run1961["1961-02"]
    assert "communist_party" in feb["gov"] and "kerala_state_congress" not in feb["gov"]
    for lbl in ("1961-02", "1961-03", "1961-05"):
        r = run1961[lbl]
        assert r["ministers"], lbl
        assert all(p in r["house_gov"] for _, p, _ in r["ministers"]), (lbl, r["ministers"])
        pm = [n for n, _, port in r["ministers"] if port.startswith("Prime Minister")]
        assert pm == [r["pm"]], (lbl, pm, r["pm"])
    assert len(run1961["1961-05"]["ministers"]) >= 4             # the rule fills the cabinet over the following months


@pytest.mark.xdist_group("builds1961")
def test_a3_intention_after_the_poll_tracks_the_vote(run1961):
    """A3 (A-PO-F2): the approval stock resets for the new government, so the month after the poll the winner's intention is within
    8 points of its vote (the old rule charged the outgoing ministry's approval to its successor: a 20-point swing)."""
    feb = run1961["1961-02"]
    assert feb["changes"] and feb["changes"][-1]["to"] == sorted(feb["gov"])
    assert run1961["1961-02"]["approval"] == pytest.approx(0.55, abs=0.05)
    vote = feb["elections"][-1]["shares"]
    mar = run1961["1961-03"]["intention"]
    for k in ("communist_party", "kerala_state_congress"):
        assert abs(mar[k] - vote[k]) < 0.08, (k, mar[k], vote[k])


@pytest.mark.xdist_group("builds1961")
def test_c20_ordinances_have_their_own_bills_and_replacements(run1961):
    """C20 (A-LG-O5): no 1961 ordinance takes a bill passed before it; a replaced ordinance names the Act, assented after it."""
    r = run1961[END]
    for o in r["ordinances"]:
        b = r["ord_bills"].get(o["bill"])
        assert b is not None, o
        assert not (b["status"] == "act" and str(b["passed_iso"]) < o["iso"]), (o, b)
        if o["status"] == "replaced":
            assert o.get("replaced_by") == b["act_no"] and o["replaced_iso"] >= o["iso"]


def test_c20_routine_ordinance_skips_a_settled_title():
    """C20: the year's used titles include every bill of the year (a pinned Act too) from the rule's date, not before."""
    from types import SimpleNamespace
    from kerala_sim.legislature.engine import Legislature
    leg = Legislature.__new__(Legislature)
    leg.used_titles, leg.P = {}, {"ordinance_life_from": "1961-01"}
    leg.bills = {"k": SimpleNamespace(title="Kerala Land Tax (Second Amendment) Bill, 1961", routine=False, status="act")}
    assert "Kerala Land Tax (Second Amendment)" in Legislature._used_titles(leg, 1961)
    leg.used_titles, leg.P = {}, {"ordinance_life_from": "9999-12"}
    assert "Kerala Land Tax (Second Amendment)" not in Legislature._used_titles(leg, 1961)


def test_c14_new_names_do_not_echo_registered_names():
    """C14 (A-PO-C2): from 1961 a generated person's name differs from every living registered name once the initials are dropped."""
    import numpy as np
    import pandas as pd
    from kerala_sim.politics import candidates as C
    assert C.name_core("K. O. Vasudevan Unnithan") == C.name_core("E. Vasudevan Unnithan") == "vasudevan unnithan"
    rng = np.random.default_rng(3)
    reg = pd.DataFrame([{"pid": "P00001", "name": "K. O. Vasudevan Unnithan", "status": "active"}])
    for _ in range(60):
        p = C.new_person(reg, rng, "savarna", "kerala_state_congress", 1961)
        assert C.name_core(p["name"]) not in {C.name_core(n) for n in reg.name}
        reg = pd.concat([reg, pd.DataFrame([{"pid": p["pid"], "name": p["name"], "status": "active"}])], ignore_index=True)


def test_c14_preview_summary_names_the_election_year():
    """C14: the ensemble summary's election key carries the election's year (the 1961 preview called it election_1956)."""
    import inspect
    from kerala_sim.world import gate_c
    src = inspect.getsource(gate_c)
    assert 'out["election_1956"]' not in src and "election_key" in src


def _first_live_run(price_first: bool):
    from kerala_sim import paths
    from kerala_sim.world import steer as S
    from kerala_sim.world.runner import run, CanonSource
    st = S.validate({"year": 1961, "seeds": {"canon": 1961}, "start_from": str(paths.RUNS / START), "reseed": True, "clear_halt": True,
                     "autonomy": {"autonomous": True}, "elections": copy.deepcopy(ELECTIONS),
                     "directives": [{"id": "T-C15-uplift", "set_param": "tax.ait.uplift_acres", "value": 10, "from": "1961-01", "reason": "test C15"}]
                     + ([] if price_first else [{"id": "T-C15-off", "set_param": "tax.links.price_first_month", "value": 0, "from": "1961-01", "reason": "test C15 off arm"}])})
    w = S.load_world(st)
    w.steer = st
    w.by_key["government"].stop_on_fork = False
    w.by_key["tax"].c = None                     # as if tax.links.budget went live this month: the engine fits compliance now
    run(w, "1961-01", "1961-01", canon_source=CanonSource())
    return [r for r in w.by_key["government"].tax_rows if r["id"] == "GT-tax-ait-1961-01"], w.shadow.get("tax", {}).get("year", {}).get("calibration")


def test_c15_a_lever_moving_in_the_links_first_month_is_priced():
    """C15 (A-TXE-13): in the month the budget link first goes live, a lever that moves that month posts its row (fitted on the old levers);
    with the switch off (the 1960 rule) the fit absorbs it and no row is posted."""
    on, cal = _first_live_run(True)
    assert len(on) == 1 and on[0]["lakh"] > 0 and on[0]["year"] == 1962
    assert cal and cal.get("priced_first_month") is True
    off, _ = _first_live_run(False)
    assert off == []


def test_a2_steer_cabinet_form_validates_and_reaches_the_house():
    """A2 (A-PO-F1): a steer `cabinet` entry is validated and seats the named member over the rule in its month."""
    from types import SimpleNamespace
    from kerala_sim.world import steer as S
    from kerala_sim.world.contract import Tick
    from kerala_sim.world.engines.legislature import LegislatureMonthly as LegEngine
    with pytest.raises(S.SteerError):
        S.validate({"year": 1961, "seeds": {"canon": 1961}, "cabinet": [{"id": "x", "portfolio": "Finance", "name": "A"}]})
    st = S.validate({"year": 1961, "seeds": {"canon": 1961}, "cabinet": [{"id": "c1", "from": "1961-03", "portfolio": "Finance", "name": "B. Member"}]})
    assert st["cabinet"][0]["name"] == "B. Member"
    m = lambda name, party, minister="": SimpleNamespace(name=name, party=party, minister=minister, seat="S", pid=name, dead=False, speaker=False)
    house = SimpleNamespace(members=[m("A. Member", "cpk", "Finance"), m("B. Member", "cpk")], gov=["cpk"], parties={"cpk": {"short": "CPK"}}, pm="")
    eng = LegEngine.__new__(LegEngine)
    eng.leg = SimpleNamespace(house=house, run_id="t", P={})
    world = SimpleNamespace(steer=st, by_key={}, param=lambda p, l: 1.0)
    eng._vacancies = lambda *a, **k: []
    eng._sync_house(world, Tick(1961, 3), None)
    assert [x.name for x in house.members if x.minister == "Finance"] == ["B. Member"]


@pytest.mark.xdist_group("builds1961")
def test_c17_budget_books_the_last_twelve_months(run1961):
    """C17 (A-RT8b): from 1961 the ration's monthly line carries the last twelve months' cost path, and the July budget books that, not
    12 x the month it reads."""
    jun, jul = run1961["1961-06"]["agriculture.ration"], run1961["1961-07"]["agriculture.ration"]
    assert "subsidy_12m_lakh" in jun and "subsidy_12m_lakh" in jul
    gross = run1961["1961-07"]["government.budget"]["ration"]["gross_subsidy_lakh"]
    assert gross in (pytest.approx(jun["subsidy_12m_lakh"], abs=0.01), pytest.approx(jul["subsidy_12m_lakh"], abs=0.01))
    assert gross != pytest.approx(12 * jun["subsidy_lakh"], rel=1e-3)


class _W:
    """A stub World: dated levers by path (a value, or a {label: value} map read as the last change at or before the label)."""
    def __init__(self, levers):
        self.levers = levers

    def param(self, path, label=None):
        v = self.levers.get(path)
        if isinstance(v, dict):
            ks = [k for k in sorted(v) if label is None or k <= label]
            return v[ks[-1]] if ks else None
        return v


def test_c17_default_repricing_is_the_old_january_rule():
    """A-RT9d: with no new lever set the issue price is the January cost-recovery price plus the offset (A-RT9b, A-RT9c), every month."""
    from kerala_sim.world.engines import agriculture as ag
    from kerala_sim.world.kits import ration as rt
    w = _W({"food.ration.issue_price": 18.32, "food.ration.offset_anchor": 20.32})
    jan = rt.start_issue_price(ag.landed_cost_lakh_per_tonne("1961-01") * 1e5, ag.rt_cfg()) - 2.0
    for m in ("1961-01", "1961-06", "1961-11"):
        assert ag.ration_issue_price(w, m) == pytest.approx(jan)


def test_c17_monthly_rupee_subsidy_holds_the_gap():
    """A-RT9d: re-set monthly with a set Rs 2 subsidy, the gap between cost and price is Rs 2 a maund in every month; quarterly, the
    price holds between re-sets; a share mode prices at cost x (1 - share)."""
    from kerala_sim.world.engines import agriculture as ag
    from kerala_sim.world.kits import ration as rt
    base = {"food.ration.issue_price": 18.32, "food.ration.offset_anchor": 20.32}
    w = _W({**base, "food.ration.reprice_months": 1, "food.ration.subsidy_mode": 1, "food.ration.subsidy_rs": 2.0})
    for m in ("1962-01", "1962-04", "1962-07"):
        cost = rt.economic_cost_rs_maund(ag.landed_cost_lakh_per_tonne(m) * 1e5, 0.0, ag.rt_cfg())
        assert cost - ag.ration_issue_price(w, m) == pytest.approx(2.0)
    wq = _W({**base, "food.ration.reprice_months": 3, "food.ration.subsidy_mode": 1, "food.ration.subsidy_rs": 2.0})
    assert ag.ration_issue_price(wq, "1962-05") == pytest.approx(ag.ration_issue_price(wq, "1962-04"))
    ws = _W({**base, "food.ration.reprice_months": 1, "food.ration.subsidy_mode": 2, "food.ration.subsidy_share": 0.1})
    cost = rt.economic_cost_rs_maund(ag.landed_cost_lakh_per_tonne("1962-07") * 1e5, 0.0, ag.rt_cfg())
    assert ag.ration_issue_price(ws, "1962-07") == pytest.approx(0.9 * cost)


def test_c17_trailing_line_sums_twelve_months():
    """A-RT8b: the trailing line is the twelve months' gaps at the month's quantity; under a monthly Rs 2 subsidy it is 12 x Rs 2 x the
    quantity in maunds."""
    from kerala_sim.world.engines import agriculture as ag
    from kerala_sim.world.kits import ration as rt
    w = _W({"food.ration.issue_price": 18.32, "food.ration.offset_anchor": 20.32, "food.ration.reprice_months": 1,
            "food.ration.subsidy_mode": 1, "food.ration.subsidy_rs": 2.0})
    out = ag.trailing_ration_lines(w, "1962-07", 10000.0, 0.0)
    assert out["subsidy_12m_lakh"] == pytest.approx(12 * 2.0 * 10000.0 * rt.MAUNDS_PER_TONNE / 1e5, rel=1e-4)
    assert out["margin_12m_lakh"] == pytest.approx(0.0)
