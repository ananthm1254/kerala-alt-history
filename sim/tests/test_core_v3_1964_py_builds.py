"""1964 builds, Python track (V3-395 and after): A27 the engine flags and the user decides, A16b withdraw a pending bill, A12 sales tax, A15, A28 Act titles,
A26 literacy owner, A25 year_annual rice, A31 rice restated. Needs the approved 1963 pickle (`runs/v3-approved/1963-12/sim.pkl`, not committed)."""
import pickle
from pathlib import Path

import pytest

import kerala_sim.core_v3.year as Y
from kerala_sim.core_v3 import government_core as gc
from kerala_sim.core_v3 import steer_v3
from kerala_sim.world.events import make_event

APPROVED = Path(__file__).resolve().parents[1] / "runs" / "v3-approved" / "1963-12" / "sim.pkl"
needs = pytest.mark.skipif(not APPROVED.is_file(), reason="approved 1963 pickle not present")
CASHEW = "family.wage_floor_step.labour.min_wage.cashew.raise"
pytestmark = pytest.mark.xdist_group("econ_rs")


def load():
    sim = pickle.loads(APPROVED.read_bytes())
    Y.sync_levers(sim)
    return sim


def _tick(sim):
    from kerala_sim.world.contract import Tick
    return Tick(int(sim.state.label[:4]), int(sim.state.label[5:7]))


# ---------------------------------------------------------------- A27
def test_a27_lever_dated_off_before_1964():
    sim = load()
    assert float(sim.levers.at("gov.flag_only", "1963-12")) == 0.0 and float(sim.levers.at("gov.flag_only", "1964-01")) == 1.0


def _feed(sim, events, month="1964-02"):
    """Run the government core's step with the agent's executive pass replaced by `events` (policy_adopted / bill_introduced bus items)."""
    core = sim.government
    sim.state.label = month

    def fake_exec(w, tick, rng, res, choices, forks):
        for kind, pid in events:
            res.bus.append(make_event(kind, "government", tick, size={"clauses": 3, "budget_lakh": 0.0}, policy=pid, title=pid, controversy=0.2, urgency=0.5, priority=2,
                                      shift={}, earliest=month))
    core.gov._executive = fake_exec
    core.gov._legislative = lambda *a, **k: None
    core.step(sim)


@needs
def test_a27_flag_only_on_queues_effects_and_passes_routine_items():
    sim = load()
    n_reg, n_pend = len(sim.legislature.register), len(sim.legislature.pending)
    _feed(sim, [("policy_adopted", "family.wage_floor_step.labour.min_wage.coir.raise"), ("bill_introduced", "tax.general_sales_tax_act_1963"),
                ("policy_adopted", "constitution.citizenship_at_independence")])
    fl = gc.gov_flags(sim)
    assert {f["id"] for f in fl} == {"family.wage_floor_step.labour.min_wage.coir.raise", "tax.general_sales_tax_act_1963"}
    assert all(f["status"] == "open" and f["month"] == "1964-02" and f["reason"] for f in fl)
    assert {f["kind"] for f in fl} == {"executive", "bill"}
    assert len(sim.legislature.pending) == n_pend                                       # the flagged bill was not introduced
    assert [r["id"] for r in sim.legislature.register[n_reg:]] == ["constitution.citizenship_at_independence"]   # the routine paper item still passes
    assert gc.gov_flags(sim, month="1964-02") == fl and gc.gov_flags(sim, month="1964-03") == [] and gc.gov_flags(sim, year=1964, status="open") == fl


@needs
def test_a27_flag_only_off_keeps_the_old_auto_path():
    sim = load()
    sim.levers.set("gov.flag_only", 0, "1964-01")
    n_reg, n_pend = len(sim.legislature.register), len(sim.legislature.pending)
    _feed(sim, [("policy_adopted", "family.wage_floor_step.labour.min_wage.coir.raise"), ("bill_introduced", "tax.general_sales_tax_act_1963")])
    assert gc.gov_flags(sim) == []
    assert len(sim.legislature.pending) == n_pend + 1 and len(sim.legislature.register) == n_reg + 1


@needs
def test_a27_a_step_and_its_reversal_in_one_month_never_reach_the_list():
    sim = load()
    _feed(sim, [("policy_adopted", "family.tax_rate_step.tax.sales.rate.raise"), ("policy_adopted", "family.tax_rate_step.tax.sales.rate.cut"),
                ("policy_adopted", "family.wage_floor_step.labour.min_wage.coir.raise")])
    assert [f["id"] for f in gc.gov_flags(sim)] == ["family.wage_floor_step.labour.min_wage.coir.raise"]


@needs
def test_a27_adopt_flag_enacts_it_and_a_second_adoption_fails():
    sim = load()
    _feed(sim, [("policy_adopted", "family.wage_floor_step.labour.min_wage.coir.raise"), ("bill_introduced", "tax.general_sales_tax_act_1963")])
    n_reg, n_pend = len(sim.legislature.register), len(sim.legislature.pending)
    rows = steer_v3.apply(sim, {"directives": [{"id": "A1", "adopt_flag": "family.wage_floor_step.labour.min_wage.coir.raise"},
                                               {"id": "A2", "adopt_flag": "tax.general_sales_tax_act_1963"}, {"id": "A3", "adopt_flag": "nonesuch"}]})
    assert [r["status"] for r in rows] == ["applied", "applied", "not supported"]
    assert len(sim.legislature.register) == n_reg + 1 and len(sim.legislature.pending) == n_pend + 1
    assert {f["status"] for f in gc.gov_flags(sim)} == {"adopted"}


@needs
@pytest.mark.parametrize("flag", [True, False])
def test_a27_pmb_adoption_is_a_flag_and_the_bill_stays_introduced(flag, monkeypatch):
    import numpy as np
    from kerala_sim.legislature import engine as E
    monkeypatch.setattr(E.V, "party_line", lambda *a, **k: "aye")                        # the Government's line is aye, so the adoption draw decides
    sim = load()
    k = sim.legislature.leg
    k.P["pmb_pass"] = 0.05                                                                # r < 1: the draw always comes up
    k.v3_flag_pmb = flag
    before = {b.key for b in k.bills.values() if b.notes.startswith("private member's bill adopted")}
    rng = np.random.default_rng(5)
    for i in range(40):
        k._private_members(f"1964-02-{i % 27 + 1:02d}", 1964, rng)
    flags = k.__dict__.get("pmb_flags", [])
    taken = [b for b in k.bills.values() if b.notes.startswith("private member's bill adopted") and b.key not in before]
    if flag:
        assert flags and not taken
        assert all(k.bills[f["key"]].kind == "private" for f in flags)
        assert len({f["key"] for f in flags}) == len(flags)                               # each bill is flagged once
    else:
        assert taken and not flags


@needs
def test_a27_cancel_scheduled_cashew_rise_does_not_apply_in_1964():
    base, cut = load(), load()
    assert any(r["id"] == CASHEW and f["state"] == "scheduled" for r in base.legislature.register for f in r["effects"])     # the approved pickle holds it
    rows = steer_v3.apply(cut, {"directives": [{"id": "cashew-wage-dropped", "cancel_scheduled": CASHEW}]})
    assert rows[0]["status"] == "applied" and "cancelled" in rows[0]["how"]
    bad = steer_v3.apply(cut, {"directives": [{"id": "x", "cancel_scheduled": "nothing.here"}]})
    assert bad[0]["status"] == "not supported"
    for x in (base, cut):                                                                 # 1964-01 start of month: the due effect is carried out in the base, not in the cut
        x.state.label = "1964-01"
        x.legislature.apply_due(x)
    name = "labour.min_wage.cashew"
    eff = lambda x: [f["state"] for r in x.legislature.register if r["id"] == CASHEW for f in r["effects"]]
    assert all(st.startswith("cancelled") for st in eff(cut)) and not any(st == "scheduled" for st in eff(base))   # base: carried out or held (no Rust owner yet)
    if name in base.levers.t:                                                              # once a Rust owner exists the base rises 10% and the cut does not
        assert float(base.levers.at(name, "1964-01")) == pytest.approx(float(base.levers.at(name, "1963-12")) * 1.1)
    assert name not in cut.levers.t or float(cut.levers.at(name, "1964-01")) == pytest.approx(float(cut.levers.at(name, "1963-12")))


# ---------------------------------------------------------------- A16b
def _pending_gst(withdraw: bool):
    sim = load()
    sim.legislature.introduce({"id": "t-gst", "title": "General Sales Tax Transplant", "introduce": "1963-12", "pass_by": "1964-02", "commence": "1964-03",
                               "effects": [{"type": "set_param", "param": "tax.sales.rate", "value": 0.03}], "tags": ["tax"]})
    sim.legislature.apply_due(sim)                                                        # into the kernel
    assert "v3-t-gst" in sim.legislature.leg.bills
    rows = []
    if withdraw:
        rows = steer_v3.apply(sim, {"directives": [{"id": "w1", "withdraw_bill": "sales tax transplant"}, {"id": "w2", "withdraw_bill": "no such bill"},
                                                   {"id": "w3", "withdraw_bill": ""}]})
    for mo in ("1964-01", "1964-02", "1964-03", "1964-04"):                                # the legislature core's own month (the Rust engine is not needed)
        sim.state.label = mo
        sim.legislature.apply_due(sim)
        sim.legislature.step(sim)
    return sim, rows


@needs
def test_a16b_withdraw_bill_blocks_a_pending_bill_and_validates():
    ctl, _ = _pending_gst(False)                                                          # the control: left alone, the pinned bill becomes an Act
    assert ctl.legislature.leg.bills["v3-t-gst"].status == "act" and any(r["id"] == "t-gst" for r in ctl.legislature.register)
    sim, rows = _pending_gst(True)
    assert [r["status"] for r in rows] == ["applied", "not supported", "not supported"]
    assert sim.legislature.leg.bills["v3-t-gst"].status == "withdrawn"
    assert not any(a["bill"] == "v3-t-gst" for a in sim.legislature.leg.acts) and not any(r["id"] == "t-gst" for r in sim.legislature.register)


@needs
def test_a16b_withdraw_a_bill_not_yet_introduced():
    sim = load()
    sim.legislature.introduce({"id": "later-bill", "title": "Later Bill", "introduce": "1964-06", "tags": ["general"]})
    rows = steer_v3.apply(sim, {"directives": [{"id": "w", "withdraw_bill": "later-bill"}]})
    assert rows[0]["status"] == "applied" and not [s for s in sim.legislature.pending if s.get("id") == "later-bill"]


# ---------------------------------------------------------------- A12
@needs
def test_a12_the_undecided_sales_tax_rises_do_not_reach_1964():
    sim = load()
    t = sim.levers.t["tax.sales.rate"]
    assert float(sim.levers.at("tax.sales.rate", "1964-01")) == pytest.approx(0.065)       # the Finance Act 1963's rate, the last decided change
    assert not [c for c in t["changes"] if c["from"] >= "1964-01"]                         # nothing waits in the table: the 6% (1962-12, the agent's executive rate step) and
    assert [c["value"] for c in t["changes"] if c["from"] in ("1962-12", "1963-04")] == [pytest.approx(0.06), 0.05]   # the yaml's 7.5% (1963-04, V3-47) were overwritten in 1963


def _gst(on):
    sim = load()
    sim.levers.set("leg.tax.relative", on, "1964-01")
    sim.state.label = "1964-02"
    sim.legislature.enact_catalogue(sim, "tax.general_sales_tax_act_1963")
    sim.state.label = "1964-03"
    sim.legislature.apply_due(sim)
    return sim


@needs
def test_a12_transplant_tax_act_is_relative_to_the_law_in_force():
    on, off = _gst(1), _gst(0)
    cur = float(on.levers.at("tax.sales.rate", "1963-12"))
    assert cur == pytest.approx(0.065)
    assert float(on.levers.at("tax.sales.rate", "1964-03")) == pytest.approx(cur * 0.03 / 0.02)     # 2% -> 3% of the real law is x1.5 on the model's rate
    assert float(off.levers.at("tax.sales.rate", "1964-03")) == pytest.approx(0.03)                  # the old absolute transplant
    eff = on.legislature.register[-1]["effects"][0]
    assert eff["rel_base"] == 0.02 and eff["state"] == "applied" and "rel_base" not in off.legislature.register[-1]["effects"][0]


@needs
def test_a12_a_pinned_bill_keeps_its_own_number_with_the_switch_on():
    sim = load()
    sim.levers.set("leg.tax.relative", 1, "1964-01")
    sim.legislature.introduce({"id": "pin-gst", "title": "Pinned Sales Tax", "introduce": "1963-12", "pass_by": "1964-01", "commence": "1964-02",
                               "effects": [{"type": "set_param", "param": "tax.sales.rate", "value": 0.05}], "tags": ["tax"]})
    for mo in ("1964-01", "1964-02", "1964-03"):
        sim.state.label = mo
        sim.legislature.apply_due(sim)
        sim.legislature.step(sim)
    sim.state.label = "1964-04"
    sim.legislature.apply_due(sim)
    assert float(sim.levers.at("tax.sales.rate", "1964-04")) == pytest.approx(0.05)


# ---------------------------------------------------------------- A28
def test_a28_numbered_act_title_in_order_of_assent():
    from kerala_sim.legislature.bills import numbered_act_title as nat
    assert nat("Kerala Irrigation (Amendment) Bill, 1964", 1964, []) == "Kerala Irrigation (Amendment) Act 1964"
    assert nat("Kerala Irrigation (Third Amendment) Bill, 1964", 1964, []) == "Kerala Irrigation (Amendment) Act 1964"      # the draft ordinal is dropped: assent order rules
    prior = ["Kerala Irrigation (Amendment) Act 1964"]
    assert nat("Kerala Irrigation (Amendment) Bill, 1964", 1964, prior) == "Kerala Irrigation (Second Amendment) Act 1964"
    prior += ["Kerala Irrigation (Second Amendment) Act 1964"]
    assert nat("Kerala Irrigation (Second Amendment) Bill, 1964", 1964, prior) == "Kerala Irrigation (Third Amendment) Act 1964"
    assert nat("Kerala Finance Bill, 1964", 1964, ["Kerala Finance Act 1964"]) == "Kerala Finance (No. 2) Act 1964"
    assert nat("Kerala Finance Bill, 1964", 1964, ["Kerala Finance Act 1964", "Kerala Finance (No. 2) Act 1964"]) == "Kerala Finance (No. 3) Act 1964"
    assert nat("Kerala Buildings (Lease and Rent Control) (No. 2) Bill, 1964", 1964, []) == "Kerala Buildings (Lease and Rent Control) Act 1964"
    assert nat("Kerala Finance Bill, 1965", 1965, ["Kerala Finance Act 1964"]) == "Kerala Finance Act 1965"                  # another year: no number


def _assent_two(on):
    """The kernel's own budget Finance Bill and a pinned Finance Bill of the same year, both assented to."""
    sim = load()
    sim.state.label = "1964-02"
    sim.levers.set("leg.act_titles.on", on, "1964-01")
    sim.legislature.leg.v3_act_titles = bool(on)
    k = sim.legislature.leg
    import numpy as np
    from kerala_sim.legislature import bills as B
    for key in ("fin-a", "fin-b"):
        b = B.Bill(key=key, title="Kerala Finance Bill, 1964", kind="finance", tags=["tax"], priority=1, urgency=0.5, controversy=0.1, clauses=3)
        b.status, b.stage = "open", "assent"
        k.bills[key] = b
        k.order.append(key)
        k._assent(b, "1964-03-10", np.random.default_rng(1))
    return [k.bills[x].act_title for x in ("fin-a", "fin-b")]


@needs
def test_a28_two_finance_acts_never_share_a_title_and_the_off_path_is_the_old_title():
    assert _assent_two(1) == ["Kerala Finance Act 1964", "Kerala Finance (No. 2) Act 1964"]
    assert _assent_two(0) == ["Kerala Finance Act 1964", "Kerala Finance Act 1964"]


# ---------------------------------------------------------------- A26
def _lit_run(owner, campaign):
    sim = load()
    sim.levers.set("society.lit.edu_owner", owner, "1964-01")
    sim.state.label = "1964-01"
    sim.society.step(sim)                                                                  # January: the society year; the owner is anchored here
    sim.jan_lit = sim.m["literacy"]
    if campaign:                                                                           # a literacy campaign: the education core's stock above 15 gains 8 points of its level
        e = sim.education
        e.LIT[:, 3:] = e.LIT[:, 3:] + 0.08 * e.n_prev[:, 3:]
        e.LIT = e.LIT.clip(max=e.n_prev)
    sim.state.label = "1964-02"
    sim.society.step(sim)
    return sim


@needs
def test_a26_literacy_has_one_owner_from_1964():
    off0, off1 = _lit_run(0, False), _lit_run(0, True)
    on0, on1 = _lit_run(1, False), _lit_run(1, True)
    assert off0.m["literacy"] == off1.m["literacy"]                                       # off: the campaign does not show in the published figure
    assert on1.m["literacy"] > on0.m["literacy"] + 0.04                                    # on: it does
    assert on1.m["literacy"] - on0.m["literacy"] == pytest.approx(on1.education.adult15() - on0.education.adult15())
    prev = float(load().society.lit)
    assert on0.jan_lit == pytest.approx(prev, abs=1e-9)                                    # continuous at the switch: January reads the 1963 published level
    assert on1.society.pub == on1.m["literacy"] and on0.m["literacy_society"] == off0.m["literacy"]
    from kerala_sim.core_v3.education_core import adult_literacy
    assert adult_literacy(on1, 0.5) == on1.m["literacy"]                                   # the consumers read the same number
    assert adult_literacy(off1, 0.5) == pytest.approx(float(off1.society.lit) * float(off1.education.lit_ratio))


# ---------------------------------------------------------------- A25
RUN_1962 = Path(__file__).resolve().parents[1] / "runs" / "v3-1962-01_1962-12-steer-s1962"


@pytest.mark.skipif(not (RUN_1962 / "snapshots").is_dir(), reason="the approved 1962 run's snapshots are not present")
def test_a25_year_annual_reads_the_whole_1962_rice_harvest():
    import sys
    tools = str(Path(__file__).resolve().parents[2] / "tools")
    sys.path.insert(0, tools)
    try:
        import year_annual as ya
    finally:
        sys.path.remove(tools)
    data = ya.v3_months(RUN_1962, 1962)
    R = ya.rs_year(data, 1962)
    assert R["rice_t"] == pytest.approx(1.30e6, rel=0.01)                                # Rust paddy, as the approved 1962 page says (1.30 Mt)
    assert R["rice_milled_t"] == pytest.approx(0.87e6, rel=0.01)                         # x 0.67: about 0.87 Mt of rice, not the January alone (82,291 t)
    assert data["_backfill_check"]["max_gdp_rel_gap"] < 1e-9                             # the snapshots still replay the approved GDP exactly


# ---------------------------------------------------------------- batch 2: A22
@needs
def test_a22_senate_follows_the_1961_census_split_from_the_march_1965_renewal():
    sim = load()
    assert sim.L("leg.senate.census_split", "1964-12") == {} and sim.L("leg.senate.census_split", "1965-03")["malabar"] == 12
    sim.state.label = "1965-03"
    sim.legislature._senate_renewal(sim)
    ap = [x for x in sim.state.hist["senate_apportion"] if x.get("source") == "census_split"]
    assert ap and ap[-1]["target"] == {"travancore": 16, "cochin": 4, "malabar": 12, "canara": 3}
    seats = {}
    for m in sim.legislature.leg.senate["members"]:
        if m["division"] in ap[-1]["target"] and m["term_end"] > "1965-03":
            seats[m["division"]] = seats.get(m["division"], 0) + 1
    assert all(seats.get(d, 0) <= v for d, v in ap[-1]["target"].items())                 # nobody loses a sitting senator; the overhang waits
    off = load()
    off.levers.set("leg.senate.census_split", {}, "1965-01")
    off.state.label = "1965-03"
    off.legislature._senate_renewal(off)
    assert not [x for x in off.state.hist.get("senate_apportion", []) if x.get("source") == "census_split"]


def _hut(on):
    sim = load()
    sim.levers.set("land.hutment.on", on, "1965-01")
    for mo in ("1965-01", "1965-02", "1965-03"):
        sim.state.label = mo
        sim.land.step(sim)
    return sim


@needs
def test_a22_hutment_purchase_right_buys_plots_and_the_treasury_pays_its_half():
    off, on = _hut(0), _hut(1)
    assert off.state.hist.get("land_hutment_lakh", 0.0) == 0.0
    assert on.state.hist["land_hutment_lakh"] > 0.0
    k_off, k_on = off.land.st["kudi"][..., 0].sum(), on.land.st["kudi"][..., 0].sum()
    assert k_on < k_off * 0.99                                                             # the dwellers' class shrinks as they buy
    h = on.state.hist["land_hutment_lakh"]
    sim = on
    sim.state.label = "1965-04"
    sim.legislature.apply_due(sim)
    assert sim.state.hist["acts_spend"] >= h                                               # posted where the Acts' spending is


# ---------------------------------------------------------------- A34
def _election_1966(report):
    from kerala_sim.core_v3.elections_v3 import ElectionDriver
    sim = load()
    if report is not None:
        sim.levers.set("politics.delimit.report", report, "1964-01")
    sim.politics.set_elections({"1966": {"month": "1966-02", "system": "fptp", "cutoff": "1965-12"}})
    sim.state.label = "1966-02"
    sim.politics.elections.maybe_run(sim, sim.politics)
    return sim


@needs
def test_a34_the_1966_general_election_runs_on_the_160_seat_1961_census_map():
    import pandas as pd
    csv = Path(__file__).resolve().parents[1] / "data" / "politics" / "geography" / "seats_1961_census.csv"
    t = pd.read_csv(csv, dtype={"taluks": str}, keep_default_na=False)
    assert len(t) == 160 and t.groupby("division").size().to_dict() == {"canara": 14, "cochin": 19, "malabar": 53, "travancore": 74}
    sim = load()
    assert sim.L("politics.delimit.report", "1964-06") == {"1966": "1965-06"} and len(sim.politics.pw.E.seats) == 160
    sim = _election_1966(None)                                                              # the report is in (1965-06): the new map takes effect at the election
    assert len(sim.politics.pw.E.seats) == 160 and sim.politics.pw.E.seats.groupby("division").size().to_dict() == {"canara": 14, "cochin": 19, "malabar": 53, "travancore": 74}
    assert sim.politics.elections.results
    late = _election_1966({"1966": "1966-06"})                                              # the report is not in: the old map
    assert late.state.hist["delimit_log"][-1]["map"].startswith("old")
    assert late.politics.pw.E.seats.groupby("division").size().to_dict() == {"canara": 14, "cochin": 19, "malabar": 54, "travancore": 73}


# ---------------------------------------------------------------- A33 (V3-432)
def _strain_sim(label="1965-06", **hist):
    sim = load()
    sim.state.label = label
    sim.state.hist.update(hist)
    sim.state.hist.pop("strain", None)
    sim.m = {"posts": []}
    return sim


@needs
def test_a33_strain_rises_to_the_unaided_schools_deadline_and_fades():
    from kerala_sim.core_v3 import strain_core as S
    sim = load()
    leg = sim.legislature.leg
    risk = {}
    for lab in ("1964-01", "1965-06", "1966-06", "1969-06"):
        sim.state.label = lab
        risk[lab] = S.compute(sim, leg)["risk"]
    assert risk["1964-01"] < risk["1965-06"] < risk["1966-06"] and risk["1969-06"] < risk["1964-01"]
    sim.state.label = "1966-06"
    g = S.compute(sim, leg)["g"]
    assert g["church"] > g["landholders"] and g["nss"] > 0.4                  # the managements' grievance peaks with the June 1966 deadline


@needs
def test_a33_off_before_1964_and_with_the_switch_off():
    from kerala_sim.core_v3 import strain_core as S
    sim = _strain_sim("1963-12")
    leg = sim.legislature.leg
    S.apply(sim, leg)
    assert not leg.P.get("rebel_strain") and "strain" not in sim.state.hist and not sim.m.get("halts")
    sim = _strain_sim("1966-06", edu_agit=1.0)
    sim.levers.set("strain.on", 0, "1964-01")
    S.apply(sim, sim.legislature.leg)
    assert not sim.m.get("halts") and not sim.legislature.leg.P.get("rebel_strain")


@needs
def test_a33_a_strain_spike_raises_a_halt_once_and_rearms():
    from kerala_sim.core_v3 import strain_core as S
    sim = _strain_sim("1966-05", edu_agit=1.0)                                    # the aided managements' agitation at its peak
    leg = sim.legislature.leg
    S.apply(sim, leg)
    kinds = [k for k, _ in sim.m["halts"]]
    assert kinds == ["strain"] and "the engine does not act" not in sim.m["halts"][0][1] and "choose the Government's response" in sim.m["halts"][0][1]
    assert leg.P["rebel_strain"]["christian"] > 0.05 and leg.P["no_confidence"]["risk"] >= 0.6
    sim.m = {"posts": []}
    sim.state.label = "1966-06"
    S.apply(sim, leg)
    assert not [h for h in sim.m.get("halts", []) if h[0] == "strain"]             # not twice while above the line (split_risk is its own halt)
    sim.state.hist["edu_agit"] = 0.0
    sim.state.label = "1969-06"
    S.apply(sim, leg)
    assert sim.state.hist["strain"]["armed"] is True


@needs
def test_a33_strain_makes_government_backbenchers_revolt_and_raises_the_no_confidence_hazard():
    import numpy as np
    from kerala_sim.legislature import bills as B, votes as V
    sim = _strain_sim("1966-05", edu_agit=1.0)
    leg = sim.legislature.leg
    house = leg.house
    base = leg._nc_probability()
    bill = B.Bill(key="t", title="T Bill", kind="government", tags=["general"], shift={}, controversy=0.3)

    def rebels():
        n = 0
        for s in range(60):
            n += sum(1 for r in V.division(house, bill, leg.sq, leg.P, np.random.default_rng(s), "q", government_motion=True)["rebels"] if r["party"] in house.gov)
        return n
    r0 = rebels()
    from kerala_sim.core_v3 import strain_core as S
    S.apply(sim, leg)
    assert leg._nc_probability() > base * 1.5
    assert rebels() > r0 + 20


# ---------------------------------------------------------------- A32 (V3-433)
def _food_sim(label="1964-08"):
    sim = load()
    sim.state.label = label
    sim.state.hist.pop("food_agit", None)
    sim.m = {"posts": []}
    return sim


def _warm(sim, p=1.0, n=8):
    from kerala_sim.core_v3.strain_core import food_level
    for _ in range(n):
        sim.state.hist["rs_ration_cost_rel"] = p
        sim.m = {"posts": []}
        assert food_level(sim) == 0.0


@needs
def test_a32_a_rice_spike_raises_agitation_and_an_emergency_halt_then_rearms():
    from kerala_sim.core_v3.strain_core import food_level
    sim = _food_sim()
    _warm(sim)
    sim.state.hist["rs_ration_cost_rel"] = 1.4
    sim.m = {"posts": []}
    lvl = food_level(sim)
    assert lvl > 0.6 and [k for k, _ in sim.m["halts"]] == ["food"]
    sim.state.hist["rs_ration_cost_rel"] = 1.4
    sim.m = {"posts": []}
    assert food_level(sim) > 0.5 and not sim.m.get("halts")                      # one halt per episode
    for _ in range(14):
        sim.state.hist["rs_ration_cost_rel"] = 1.0
        sim.m = {"posts": []}
        food_level(sim)
    assert sim.state.hist["food_agit"]["armed"] is True and sim.state.hist["food_agit"]["level"] < 0.3


@needs
def test_a32_a_ration_cut_raises_agitation_and_the_hartal_core_adds_protest_days():
    from kerala_sim.core_v3.strain_core import food_level
    sim = _food_sim()
    _warm(sim)
    sim.m = {"posts": []}
    base_days = None
    sim.hartals.after(sim)
    base_days = sim.m["hartals"]["emits"][0]["days"] if sim.m["hartals"].get("emits") else sim.state.hist["hartals"]["days"]
    sim.state.hist["food_agit"]["level"] = 0.0
    sim.m = {"posts": [], "ration_frac": 0.6}
    sim.hartals.after(sim)
    assert sim.state.hist["food_agit"]["level"] >= 0.7
    cut_days = sim.m["hartals"]["emits"][0]["days"] if sim.m["hartals"].get("emits") else sim.state.hist["hartals"]["days"]
    assert cut_days > base_days * 1.5


@needs
def test_a32_off_before_1964():
    from kerala_sim.core_v3.strain_core import food_level
    sim = _food_sim("1963-12")
    sim.state.hist["rs_ration_cost_rel"] = 5.0
    sim.m = {"posts": [], "ration_frac": 0.2}
    assert food_level(sim) == 0.0 and "food_agit" not in sim.state.hist


# ---------------------------------------------------------------- A20 (V3-434)
def _edu(label, comp=None):
    sim = load()
    if comp is not None:
        sim.levers.set("education.comp_grant_lakh", comp, "1964-01")
    sim.state.label = label
    sim.m = {"posts": []}
    sim.education.step(sim)
    sim.education.after(sim)
    return sim


@needs
def test_a20_education_heads_are_posted_to_the_treasury_with_the_acts_spending():
    sim = _edu("1964-03")
    heads = sim.m["education"]["heads"]
    assert abs(heads["fee_compensation"] - 10.0) < 1e-9                                  # Rs 120 lakh a year
    assert heads["campaign"] > 0.0 and abs(sim.state.hist["edu_heads_lakh"] - heads["total"]) < 1e-9
    sim.legislature.apply_due(sim)
    with_heads = sim.state.hist["acts_spend"]
    sim.state.hist["edu_heads_lakh"] = 0.0
    sim.legislature.apply_due(sim)
    assert abs(with_heads - sim.state.hist["acts_spend"] - heads["total"]) < 1e-6        # the Treasury pays exactly the heads


@needs
def test_a20_off_before_1964_posts_nothing():
    sim = _edu("1963-11")
    assert "edu_heads_lakh" not in sim.state.hist and "heads" not in sim.m["education"]


@needs
def test_a20_unaided_schools_pass_into_aid_or_the_government_at_the_june_1966_deadline():
    before, after = _edu("1966-05"), _edu("1966-07")
    assert before.m["education"]["heads"]["unaided_conversion"] == 0.0 and not before.state.hist.get("edu_unaided")
    u = after.state.hist["edu_unaided"]
    assert after.m["education"]["heads"]["unaided_conversion"] > 0.0 and abs(u["aided"] + u["government"] - u["teachers"]) < 1e-6 and u["aided"] > u["government"]
    assert after.education.aided_share > before.education.aided_share


@needs
def test_a20_a_cut_fee_compensation_raises_the_managements_agitation_which_feeds_the_strain_risk():
    from kerala_sim.core_v3 import strain_core as S
    paid, cut = _edu("1966-03"), _edu("1966-03", comp=0.0)
    assert cut.state.hist["edu_agit"] > paid.state.hist["edu_agit"] + 0.4
    assert S.compute(cut, cut.legislature.leg)["risk"] > S.compute(paid, paid.legislature.leg)["risk"]


# ---------------------------------------------------------------- A21 (V3-435)
def _college(calicut, months=14, start=(1965, 4)):
    sim = load()
    sim.levers.set("education.calicut.on", calicut, "1965-06")
    y, mo = start
    for _ in range(months):
        sim.state.label = f"{y}-{mo:02d}"
        sim.m = {"posts": []}
        sim.education.step(sim)
        sim.education.after(sim)
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return sim


@needs
def test_a21_calicut_university_lifts_malabar_and_canara_college_seats_from_june_1965():
    on, off = _college(1), _college(0)
    d_on, d_off = on.m["education"]["college_div"], off.m["education"]["college_div"]
    for k in ("arts", "tech", "med"):
        assert d_on[k]["malabar"] > d_off[k]["malabar"] * 1.02 and d_on[k]["canara"] >= d_off[k]["canara"]
        assert abs(d_on[k]["travancore"] - d_off[k]["travancore"]) < 1e-9 * max(d_off[k]["travancore"], 1.0)
    assert on.education.col["arts"]["seats"] > off.education.col["arts"]["seats"]       # the aggregate follows the divisions
    assert abs(sum(d_off["arts"].values()) - off.education.col["arts"]["intake"] * off.education.col["arts"]["seats"]) < 1e-6


@needs
def test_a21_the_university_costs_the_treasury_from_june_1965_only():
    before = _college(1, months=2)                                                       # 1965-04, 05
    after = _college(1, months=3)                                                        # ... 06
    assert before.m["education"]["heads"]["university"] == 0.0
    assert abs(after.m["education"]["heads"]["university"] - (40.0 + 30.0) / 12.0) < 1e-9
    assert after.state.hist["edu_university"]["calicut"]["divisions"] == ["malabar", "canara"]


@needs
def test_a21_off_path_keeps_the_single_aggregate_index():
    sim = load()
    sim.levers.set("education.div_seats.on", 0, "1964-01")
    sim.state.label = "1965-07"
    sim.m = {"posts": []}
    sim.education.step(sim)
    assert "div" not in sim.education.col["arts"]


# ---------------------------------------------------------------- A13 (V3-436)
def _as_1964(sim):
    """These tests read the 1964 factors at later months: undo the 1965 builds' E1 ease (health.recal_m/f from 1965-01)."""
    for k in ("health.recal_m", "health.recal_f"):
        sim.levers.set(k, sim.levers.at(k, "1964-12"), "1965-01")
    return sim


def _e0_at(label, on=1):
    sim = _as_1964(load())
    sim.levers.set("health.recal_on", on, "1964-01")
    sim.state.label = label
    sim.m = {"posts": []}
    sim.health.rates(sim)
    return sim, sim.health._e0(sim)


@needs
def test_a13_1963_is_unchanged_and_life_expectancy_is_the_census_actuarys_in_full_from_1964_01_with_women_above_men():
    """V3-441 (user, 2026-12-07): the recalibration is a revised series, in full from 1964-01 (health.recal_ramp 1), not a phase-in to 1966."""
    assert _e0_at("1963-12", 1)[1] == _e0_at("1963-12", 0)[1]
    _, (f0, m0) = _e0_at("1964-01", 0)
    for lab in ("1964-01", "1964-06", "1966-12"):
        _, (f1, m1) = _e0_at(lab, 1)
        assert 59.0 <= m1 <= 63.0 and 59.0 <= f1 <= 63.0                  # the Census actuary's 1961-70: 60.6 men, 61.2 women
        assert f1 > m1 and abs(m1 - 60.6) < 1.5 and abs(f1 - 61.2) < 1.5, lab
        assert m1 > m0 + 4.0, lab


@needs
def test_a13_the_ramp_lever_still_phases_the_fall_in_when_set_above_one():
    def e0(label, ramp):
        sim = _as_1964(load())
        sim.levers.set("health.recal_on", 1, "1964-01")
        sim.levers.set("health.recal_ramp", ramp, "1964-01")
        sim.state.label = label
        sim.m = {"posts": []}
        sim.health.rates(sim)
        return sim.health._e0(sim)[1]
    e = [e0(lab, 36.0) for lab in ("1964-01", "1964-12", "1966-12")]
    assert e[0] < e[1] < e[2] and e[1] - e[0] < 3.0 and abs(e[2] - e0("1966-12", 1.0)) < 0.05


@needs
def test_a13_the_kernel_takes_a_sex_specific_factor_and_the_work_reader_divides_it_out():
    sim, _ = _e0_at("1966-12", 1)
    sf = sim.m["health_mort_sex"]
    assert sf.shape == (101, 2) and sf[0, 0] == 1.0 and sf[5, 0] < sf[5, 1] < 1.0       # infants untouched; women's factor lower than men's
    assert sim.health.level_ring[-1] < float(sim.levers.at("health.rebase_adu", "1966-12")) - 0.05      # level includes the recalibration
    sim0, _ = _e0_at("1966-12", 0)
    assert "health_mort_sex" not in sim0.m


# ---------------------------------------------------------------- A34 rest: the local polls (V3-438)
def _lp_sim(label):
    from kerala_sim.core_v3 import local_polls_v3 as LP
    sim = load()
    sim.state.hist.pop("local_polls", None)
    sim.state.label = label
    sim.m = {"posts": []}
    return sim, LP


@needs
def test_a34_local_polls_run_once_in_november_1965_with_two_new_corporations(monkeypatch):
    sim, LP = _lp_sim("1965-11")
    monkeypatch.setattr(LP, "_steer", lambda y: {})
    LP.step(sim, sim.politics)
    r = sim.state.hist["local_polls"]["1965"]
    assert r["held"] and r["bodies"] > 1300 and sum(r["councils"].values()) == r["bodies"] and 0.3 < r["turnout"] < 1.0
    assert set(r["corporations"]) == {"Kozhikode", "Cochin"} and "corporation" in r["polled_kinds"] and "municipality" in r["polled_kinds"]
    rows = r["corporation_rows"]
    assert len(rows) == 3 and all(40 <= v["wards"] <= 75 for v in rows.values())          # Trivandrum, Kozhikode, Cochin
    n = r["bodies"]
    sim.m = {"posts": []}
    LP.step(sim, sim.politics)
    assert sim.state.hist["local_polls"]["1965"]["bodies"] == n                              # once only


@needs
def test_a34_local_polls_campaign_halt_three_months_before_unless_the_steer_answers(monkeypatch):
    sim, LP = _lp_sim("1965-08")
    monkeypatch.setattr(LP, "_steer", lambda y: {})
    LP.step(sim, sim.politics)
    assert [k for k, _ in sim.m["halts"]] == ["local_campaign"] and "local_polls" not in sim.state.hist or not sim.state.hist["local_polls"]
    sim, LP = _lp_sim("1965-08")
    monkeypatch.setattr(LP, "_steer", lambda y: {"campaign": {"1965-local": {"accepted": True, "effort": {}}}})
    LP.step(sim, sim.politics)
    assert not sim.m.get("halts")
    sim, LP = _lp_sim("1965-07")
    monkeypatch.setattr(LP, "_steer", lambda y: {})
    LP.step(sim, sim.politics)
    assert not sim.m.get("halts")


@needs
def test_a34_local_polls_off_before_1965_and_with_the_switch_off(monkeypatch):
    for label, on in (("1960-11", 1), ("1965-11", 0)):
        sim, LP = _lp_sim(label)
        sim.levers.set("localpolls.on", on, "1965-01")
        monkeypatch.setattr(LP, "_steer", lambda y: {})
        LP.step(sim, sim.politics)
        assert "local_polls" not in sim.m and not sim.state.hist.get("local_polls")


@needs
def test_a34_local_polls_replay_exactly_per_seed(monkeypatch):
    out = []
    for _ in range(2):
        sim, LP = _lp_sim("1965-11")
        monkeypatch.setattr(LP, "_steer", lambda y: {})
        LP.step(sim, sim.politics)
        out.append(sim.state.hist["local_polls"]["1965"]["councils"])
    assert out[0] == out[1]
