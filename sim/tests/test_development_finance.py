from __future__ import annotations

import copy
import numpy as np
import pytest
import yaml

from kerala_sim.paths import SIM
from kerala_sim.world.contract import labels
from kerala_sim.world.engines.development import DEBT_HEAD, debt_entry, event_text
from kerala_sim.world.kits import development as devkit

FIXTURE_DEV = SIM / "tests" / "fixtures" / "development_test.yaml"
FIXTURE_FINANCE = SIM / "tests" / "fixtures" / "projects_finance_test.yaml"


def test_load_validates(tmp_path):
    # Shares sum to 1.0 -> ValueError naming project
    p1 = tmp_path / "proj1.yaml"
    p1.write_text(
        yaml.dump({
            "projects": [
                {
                    "id": "proj_sum_one",
                    "name": "Proj 1",
                    "account": "industry_jv",
                    "kind": "hydro",
                    "start": "1951-08",
                    "cost_lakh": 100,
                    "build_months": 12,
                    "finance": [
                        {"source": "world_bank", "kind": "loan", "share": 0.60},
                        {"source": "colombo_canada", "kind": "grant", "share": 0.40},
                    ],
                }
            ]
        }),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="proj_sum_one"):
        devkit.load(FIXTURE_DEV, p1)

    # Finance plus loan_fact -> ValueError naming project
    p2 = tmp_path / "proj2.yaml"
    p2.write_text(
        yaml.dump({
            "projects": [
                {
                    "id": "proj_fin_and_loan",
                    "name": "Proj 2",
                    "account": "industry_jv",
                    "kind": "hydro",
                    "start": "1951-08",
                    "cost_lakh": 100,
                    "build_months": 12,
                    "loan_fact": {"name": "wb", "ok": ["yes"], "refused": ["no"]},
                    "finance": [
                        {"source": "world_bank", "kind": "loan", "share": 0.50},
                    ],
                }
            ]
        }),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="proj_fin_and_loan"):
        devkit.load(FIXTURE_DEV, p2)

    # Unknown source -> ValueError naming project
    p3 = tmp_path / "proj3.yaml"
    p3.write_text(
        yaml.dump({
            "projects": [
                {
                    "id": "proj_bad_src",
                    "name": "Proj 3",
                    "account": "industry_jv",
                    "kind": "hydro",
                    "start": "1951-08",
                    "cost_lakh": 100,
                    "build_months": 12,
                    "finance": [
                        {"source": "unknown_bank", "kind": "loan", "share": 0.50},
                    ],
                }
            ]
        }),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="proj_bad_src"):
        devkit.load(FIXTURE_DEV, p3)


def test_both_secured():
    # facts {"wb": "yes", "cc": "yes"} at 1951-08: dam_x starts, fund_need == 48.0
    # (120 * 0.4), one loan with principal 48.0, two "finance secured" events,
    # external_secured_lakh == 72.0
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FINANCE)
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    st, out = devkit.month_step(
        cfg, st, "1951-08", 100.0, {"wb": "yes", "cc": "yes"}, None, None, rng
    )

    assert st["projects"]["dam_x"]["status"] == "building"
    assert abs(st["projects"]["dam_x"]["fund_need"] - 48.0) < 1e-9
    assert len(st["loans"]) == 1
    loan = st["loans"][0]
    assert loan["project"] == "dam_x"
    assert loan["source"] == "world_bank"
    assert abs(loan["principal"] - 48.0) < 1e-9
    assert abs(loan["outstanding"] - 48.0) < 1e-9
    assert loan["rate_pct"] == 4.0
    assert loan["maturity_years"] == 20
    assert loan["grace_years"] == 5
    assert loan["start_year"] == 1951

    fin_sec_events = [e for e in out["events"] if e["kind"] == "finance secured"]
    assert len(fin_sec_events) == 2
    sources = {e["source"] for e in fin_sec_events}
    assert sources == {"world_bank", "colombo_canada"}

    assert abs(out["external_secured_lakh"] - 72.0) < 1e-9


def test_one_refused():
    # facts {"wb": "yes", "cc": "no"}: fund_need == 72.0 (120 * 0.6); one loan
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FINANCE)
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)
    st, out = devkit.month_step(
        cfg, st, "1951-08", 100.0, {"wb": "yes", "cc": "no"}, None, None, rng
    )

    assert st["projects"]["dam_x"]["status"] == "building"
    assert abs(st["projects"]["dam_x"]["fund_need"] - 72.0) < 1e-9
    assert len(st["loans"]) == 1
    assert st["loans"][0]["source"] == "world_bank"
    assert abs(st["loans"][0]["principal"] - 48.0) < 1e-9

    ev_kinds = [e["kind"] for e in out["events"] if e.get("id") == "dam_x"]
    assert "finance secured" in ev_kinds
    assert "finance refused" in ev_kinds
    assert "start" in ev_kinds
    assert abs(out["external_secured_lakh"] - 48.0) < 1e-9


def test_pending_then_timeout():
    # facts {}: dam_x waits 6 months (one "waiting for finance" event per source),
    # month 7 both refused and it starts with fund_need 120.0 and no loan
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FINANCE)
    st = devkit.new_state(cfg)
    rng = np.random.default_rng(42)

    # 1951-08 is month 1
    # 6 months of waiting: 1951-08, 1951-09, 1951-10, 1951-11, 1951-12, 1952-01
    months = ["1951-08", "1951-09", "1951-10", "1951-11", "1951-12", "1952-01"]
    wait_events_total = []
    for lbl in months:
        st, out = devkit.month_step(cfg, st, lbl, 100.0, {}, None, None, rng)
        assert st["projects"]["dam_x"]["status"] == "planned"
        wait_evs = [
            e for e in out["events"] if e["kind"] == "waiting for finance" and e["id"] == "dam_x"
        ]
        wait_events_total.extend(wait_evs)

    # Exactly one "waiting for finance" event per source (emitted in 1951-08)
    assert len(wait_events_total) == 2
    sources = {e["source"] for e in wait_events_total}
    assert sources == {"world_bank", "colombo_canada"}

    # Month 7: 1952-02 -> timeout, both refused, dam_x starts with fund_need 120.0 and no loan
    st, out7 = devkit.month_step(cfg, st, "1952-02", 100.0, {}, None, None, rng)
    assert st["projects"]["dam_x"]["status"] == "building"
    assert abs(st["projects"]["dam_x"]["fund_need"] - 120.0) < 1e-9
    assert len(st["loans"]) == 0
    refused_evs = [
        e for e in out7["events"] if e["kind"] == "finance refused" and e["id"] == "dam_x"
    ]
    assert len(refused_evs) == 2
    assert abs(out7["external_secured_lakh"] - 0.0) < 1e-9


def test_old_path_unchanged():
    # school_y starts and runs exactly as the same project does under the T-0028 rules
    # (same fund_need, months, status per month as a run with dam_x removed)
    cfg_both = devkit.load(FIXTURE_DEV, FIXTURE_FINANCE)
    cfg_only_school = copy.deepcopy(cfg_both)
    cfg_only_school["projects"] = [p for p in cfg_both["projects"] if p["id"] == "school_y"]

    st_both = devkit.new_state(cfg_both)
    st_only = devkit.new_state(cfg_only_school)

    rng_both = np.random.default_rng(42)
    rng_only = np.random.default_rng(42)

    for lbl in labels("1951-08", "1952-08"):
        st_both, out_both = devkit.month_step(
            cfg_both, st_both, lbl, 50.0, {"wb": "yes", "cc": "yes"}, 2600.0, 2600.0, rng_both
        )
        st_only, out_only = devkit.month_step(
            cfg_only_school, st_only, lbl, 50.0, {}, 2600.0, 2600.0, rng_only
        )

        pst_both = st_both["projects"]["school_y"]
        pst_only = st_only["projects"]["school_y"]

        assert pst_both["status"] == pst_only["status"]
        assert pst_both["months_done"] == pst_only["months_done"]
        assert pst_both["months_total"] == pst_only["months_total"]
        assert abs((pst_both["cost_actual"] or 0.0) - (pst_only["cost_actual"] or 0.0)) < 1e-9
        assert abs((pst_both["fund_need"] or 0.0) - (pst_only["fund_need"] or 0.0)) < 1e-9
        assert abs(pst_both["fund_paid"] - pst_only["fund_paid"]) < 1e-9


def test_debt_service_schedule():
    # one loan principal 48, 4%, 20 years, grace 5, start 1951: 1951 nothing;
    # 1952 interest 1.92, repay 0; 1956 (age 5) repay 0; 1957 (age 6) repay 3.2 and
    # interest 1.92; 1958 interest on 44.8 = 1.792; after 1971 outstanding 0 (1e-9)
    state = {
        "loans": [
            {
                "project": "dam_x",
                "source": "world_bank",
                "principal": 48.0,
                "outstanding": 48.0,
                "rate_pct": 4.0,
                "maturity_years": 20,
                "grace_years": 5,
                "start_year": 1951,
            }
        ],
        "debt_paid": {},
    }

    # 1951: nothing
    st, svc = devkit.debt_service(state, 1951)
    assert abs(svc["total_lakh"] - 0.0) < 1e-9
    assert abs(svc["interest_lakh"] - 0.0) < 1e-9
    assert abs(svc["principal_lakh"] - 0.0) < 1e-9
    assert abs(st["loans"][0]["outstanding"] - 48.0) < 1e-9

    # 1952: interest 1.92, repay 0
    st, svc_1952 = devkit.debt_service(st, 1952)
    assert abs(svc_1952["interest_lakh"] - 1.92) < 1e-9
    assert abs(svc_1952["principal_lakh"] - 0.0) < 1e-9
    assert abs(svc_1952["total_lakh"] - 1.92) < 1e-9
    assert abs(st["loans"][0]["outstanding"] - 48.0) < 1e-9

    # 1953..1955: grace period
    for yr in range(1953, 1956):
        st, svc = devkit.debt_service(st, yr)
        assert abs(svc["interest_lakh"] - 1.92) < 1e-9
        assert abs(svc["principal_lakh"] - 0.0) < 1e-9
        assert abs(st["loans"][0]["outstanding"] - 48.0) < 1e-9

    # 1956 (age 5): repay 0
    st, svc_1956 = devkit.debt_service(st, 1956)
    assert abs(svc_1956["interest_lakh"] - 1.92) < 1e-9
    assert abs(svc_1956["principal_lakh"] - 0.0) < 1e-9
    assert abs(st["loans"][0]["outstanding"] - 48.0) < 1e-9

    # 1957 (age 6): repay 3.2 and interest 1.92
    st, svc_1957 = devkit.debt_service(st, 1957)
    assert abs(svc_1957["interest_lakh"] - 1.92) < 1e-9
    assert abs(svc_1957["principal_lakh"] - 3.2) < 1e-9
    assert abs(svc_1957["total_lakh"] - 5.12) < 1e-9
    assert abs(st["loans"][0]["outstanding"] - 44.8) < 1e-9

    # 1958: interest on 44.8 = 1.792
    st, svc_1958 = devkit.debt_service(st, 1958)
    assert abs(svc_1958["interest_lakh"] - 1.792) < 1e-9
    assert abs(svc_1958["principal_lakh"] - 3.2) < 1e-9
    assert abs(st["loans"][0]["outstanding"] - 41.6) < 1e-9

    # Run through 1971
    for yr in range(1959, 1972):
        st, svc = devkit.debt_service(st, yr)

    # After 1971: outstanding 0 (1e-9)
    assert abs(st["loans"][0]["outstanding"] - 0.0) < 1e-9


def test_debt_service_once():
    # calling debt_service twice for 1952 pays once
    state = {
        "loans": [
            {
                "project": "dam_x",
                "source": "world_bank",
                "principal": 48.0,
                "outstanding": 48.0,
                "rate_pct": 4.0,
                "maturity_years": 20,
                "grace_years": 5,
                "start_year": 1951,
            }
        ],
        "debt_paid": {},
    }
    st1, svc1 = devkit.debt_service(state, 1952)
    assert abs(svc1["interest_lakh"] - 1.92) < 1e-9
    assert len(svc1["by_loan"]) == 1
    assert abs(st1["loans"][0]["outstanding"] - 48.0) < 1e-9

    st2, svc2 = devkit.debt_service(st1, 1952)
    assert abs(svc2["interest_lakh"] - 1.92) < 1e-9
    assert svc2["by_loan"] == []
    assert abs(st2["loans"][0]["outstanding"] - 48.0) < 1e-9
    assert st2["debt_paid"] == st1["debt_paid"]


def test_old_state_loads():
    # a state from new_state with the "finance", "finance_wait", "loans" and
    # "debt_paid" keys deleted works in month_step and debt_service
    cfg = devkit.load(FIXTURE_DEV, FIXTURE_FINANCE)
    st = devkit.new_state(cfg)
    del st["loans"]
    del st["debt_paid"]
    for pst in st["projects"].values():
        if "finance" in pst:
            del pst["finance"]
        if "finance_wait" in pst:
            del pst["finance_wait"]

    rng = np.random.default_rng(42)
    st_next, out = devkit.month_step(
        cfg, st, "1951-08", 100.0, {"wb": "yes", "cc": "yes"}, None, None, rng
    )
    assert out["active"] is True
    assert "loans" in st_next
    assert "debt_paid" in st_next

    st_svc, svc = devkit.debt_service(st, 1952)
    assert svc["year"] == 1952
    assert "loans" in st_svc
    assert "debt_paid" in st_svc


def test_event_texts():
    # the three new texts for source "world_bank", share 0.4 and name "X"
    ev_sec = {"kind": "finance secured", "name": "X", "source": "world_bank", "share": 0.4}
    assert event_text(ev_sec) == "X: the World Bank agrees to provide 40% of the cost."

    ev_ref = {"kind": "finance refused", "name": "X", "source": "world_bank"}
    assert (
        event_text(ev_ref)
        == "X: the World Bank declines, and the Development Fund pays that share."
    )

    ev_wait = {"kind": "waiting for finance", "name": "X", "source": "world_bank"}
    assert event_text(ev_wait) == "X: waiting for the World Bank."


def test_debt_entry():
    # debt_entry(1953, 1.94) == the dict above with lakh 1.9
    res = debt_entry(1953, 1.94)
    expected = {
        "id": "DEV-1953-debt",
        "year": 1953,
        "kind": "set_head",
        "head": DEBT_HEAD,
        "lakh": 1.9,
        "rename_to": None,
        "title": "Interest and repayments on the Development Fund projects' external loans",
        "source": "timeline/1951/_year.md part 2 (external finance); world/engines/development.py",
    }
    assert res == expected


def test_resumed_event_after_a_stall():
    """C5 (A-DV-R1): a project that stalled gets a 'resumed' event when the account pays again (from resume_event_from, 1960-01 by default),
    so the pages never read 'finished' straight after 'stalls'."""
    for start, expect in (("1951-01", True), (None, False)):
        cfg = devkit.load(FIXTURE_DEV, FIXTURE_FINANCE)
        if start:
            cfg["resume_event_from"] = start
        st = devkit.new_state(cfg)
        rng = np.random.default_rng(42)
        st, _ = devkit.month_step(cfg, st, "1951-08", 100.0, {"wb": "yes", "cc": "yes"}, None, None, rng)
        acc = next(p["account"] for p in cfg["projects"] if p["id"] == "dam_x")
        st["accounts"][acc] = -1e6                                     # far below any overdraft floor: the project stalls
        st, out = devkit.month_step(cfg, st, "1951-09", 0.0, {"wb": "yes", "cc": "yes"}, None, None, rng)
        assert any(e["kind"] == "stalled" for e in out["events"])
        st["accounts"][acc] = 1e6
        st, out = devkit.month_step(cfg, st, "1951-10", 0.0, {"wb": "yes", "cc": "yes"}, None, None, rng)
        assert any(e["kind"] == "resumed" and e["id"] == "dam_x" for e in out["events"]) is expect
    assert event_text({"kind": "resumed", "name": "X"}) == "X: money is found and work resumes."
