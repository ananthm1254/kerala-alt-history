"""Kickoff of 1950 (the year proposal, part 2): previews for the user before the 1950 month run.

Unlike 1949, the months themselves are run by the World (sim/kerala_sim/world): the approved canon 1947-08..1949-12 is
imported, and 1950 is simulated with the part 1 settings (timeline/1950/_year.md, approved 2026-10-22). This script
1. projects 1950 demography with the legacy engine from the approved 1 January 1950 population, adding the malaria
   programme's first-year effect (A-M50a);
2. writes the ME 1126 budget preview from the econ engine (E1) plus the policy ledger, and prices the Korean boom's
   effect on Kerala's export duties from the real price series (A-M50b; E1 itself still holds pre-1960 world prices at
   their 1960 level, BUILD-PLAN P2-3 part 2);
3. runs the World over many seeds to February 1951 (autonomous, so the election is run and nothing halts) and
   summarises approval, prices, rice, hazards, the K7 draws, the electoral chapter's timing and the election.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1950.py --preview [--mc 40]
Output: runs/kickoff-1950-preview-s1950/. Assumptions A-M50* (sim/ENGINES.md). Nothing here is canon.
"""
from __future__ import annotations

import copy
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

from kerala_sim import params, paths, shocks as shk
from kerala_sim import periodkit as pk
from kerala_sim.engines import climate, demography
from kerala_sim.econ import feeds, ledger
from kerala_sim.monthly import economy_m as eco
from kerala_sim.paths import RUNS
from kerala_sim.runlog import Run
from kerala_sim.world import drivers, labels, runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines import politics as P

SEED = 1950
PRE = RUNS / "kickoff-1949-preview-s1949"
# A-M50a: malaria control (approved H1, from July 1949) cuts the death rate by 1.0-1.5 per 1,000 by 1951 (A-L6); in
# 1950, its first full year, half of the mid value: 0.625 per 1,000, everywhere (the programme sprays the hill taluks
# of every division; weak)
MALARIA_CDR_CUT_1950 = 0.5 * 1.25 / 1000
# A-M50b: the share of "customs, excise and stamps" that is export duty on Kerala's staple exports (tea, pepper, coir,
# cashew, rubber). Weak: no breakdown of Kerala's customs in hand (research item). Range.
EXPORT_DUTY_SHARE = (0.30, 0.50)
# Real Travancore-Cochin export composition 1950-51 (research/real-1949-1955-korea-boom.md [W]); the duty-weighted
# price index uses the series the drivers expose, and holds coir and cashew (no monthly series) at 1.0 (weak)
EXPORT_WEIGHTS = {"tea": 0.32, "pepper": 0.28, "coir": 0.20, "cashew": 0.11, "rubber": 0.01, "minerals": 0.04}


def demography_1950(out: dict) -> dict:
    dp = params.demography()
    pre = json.load(open(PRE / "kickoff.json", encoding="utf-8"))
    divs = {k: demography.Division(k, dict(v)) for k, v in pre["demography"]["jan1950_groups"].items()}
    pop0 = sum(d.total for d in divs.values())
    cl = climate.series([1949, 1950], np.random.default_rng(SEED))
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))
    base = [x for x in shk.load(["real"]) if x["id"] != "famine-1876-78"] + pk.food_shocks(1950, anom, can)
    res = {}
    for name, extra in (("without_malaria", []), ("with_malaria", [None])):
        dv = copy.deepcopy(divs)
        shocks = list(base)
        if extra:
            # deaths_mult = 1 - cut / CDR, using the 1949 kickoff's CDR
            m = 1 - MALARIA_CDR_CUT_1950 / (pre["demography"]["cdr"] / 1000)
            shocks.append({"id": "malaria-1950", "years": [1950], "engine": "demography", "target": "deaths_mult",
                           "op": "mult", "value": m, "kind": "sim"})
        df = demography.project(dv, range(1950, 1951), dp, shocks, phi_path={d: (lambda yy: 1.0) for d in dv})
        flows = df.to_dict("records")
        births = sum(f.get("births", 0) for f in flows); deaths = sum(f.get("deaths", 0) for f in flows)
        res[name] = {"jan1951": {k: d.total for k, d in dv.items()}, "total_jan1951": sum(d.total for d in dv.values()),
                     "cbr": births / pop0 * 1000, "cdr": deaths / pop0 * 1000,
                     "jan1951_groups": {k: d.pop for k, d in dv.items()}}
    out["demography"] = {"jan1950_total": pop0, **res,
                         "deaths_averted": res["without_malaria"]["cdr"] / 1000 * pop0 - res["with_malaria"]["cdr"] / 1000 * pop0}
    return out["demography"]


def society_1950(out: dict) -> dict:
    """The legacy society engine for 1950 (literacy, community grievances, agitations), from the 1949 kickoff's
    1 January 1950 state, with the 1947 policy paths held as in the 1948 and 1949 kickoffs (A-L*), on the 1950
    demography (with malaria)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import y1947_1948 as K                  # noqa: E402  (1948 kickoff helpers, A-K*)
    from kerala_sim.engines import economy
    sp = params.society()
    soc = json.load(open(PRE / "society.json", encoding="utf-8"))
    st = copy.deepcopy(soc["state_jan1950"])
    g = out["demography"]["with_malaria"]["jan1951_groups"]
    policy = {}
    for d in g:
        mis = K.OLD.interp(K.OLD.MISSIONS[d], 1947)
        pscale = K.OLD.cpi_s(1948) / economy.cpi_rel_smooth(1817, K.OLD.CPI_WINDOW)
        econ = {s: K.OLD.interp(K.OLD.ECON_INDEX[s], 1947) + (K.OLD.ECON_GAINS if s == "avarna" else 0.0) for s in K.OLD.ECON_INDEX}
        policy[d] = {"abolish": [], "econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.13,
                     "print_reach": K.OLD.interp(K.OLD.PRINT, 1947) * (K.OLD.interp(K.OLD.PRINT_CANARA, 1947) if d == "canara" else 1.0),
                     "state_rs": K.OLD.interp(K.OLD.BUDGET, 1947) * pscale * sum(g[d].values()), "open": {"avarna": 1.0, "bonded": 1.0},
                     "girls": 1.0, "w_mult": {"muslim": 1.8} if d == "malabar" else {}}
    rows, sev = pk.society_year(sp, st, 1950, g, policy, np.random.default_rng(SEED * 10 + 7))
    pop = sum(sum(v.values()) for v in g.values())
    lit = sum(r["lit_total"] * sum(g[r["division"]].values()) for r in rows) / pop
    out["society"] = {"rows_1950": rows, "agitations": sev, "state_jan1951": st, "adult_literacy": lit}
    return out["society"]


def _mean_price(name: str, start: str, end: str) -> float:
    return float(np.mean([drivers.price(name, lb)[0] for lb in labels(start, end)]))


def budget_1126(out: dict) -> dict:
    m = feeds.run_canon(1950, seed=1949, ledger=ledger.load())
    b = feeds.budget_document(m, 1950)
    # price relatives, ME 1126 (Aug 1950 - Jul 1951) against ME 1125 (Aug 1949 - Jul 1950)
    rel = {n: _mean_price(n, "1950-08", "1951-07") / _mean_price(n, "1949-08", "1950-07") for n in ("tea", "pepper", "rubber", "coconut_oil")}
    idx_w = {"tea": rel["tea"], "pepper": rel["pepper"], "rubber": rel["rubber"], "coir": 1.0, "cashew": 1.0, "minerals": 1.0}
    idx = sum(EXPORT_WEIGHTS[k] * idx_w[k] for k in EXPORT_WEIGHTS) / sum(EXPORT_WEIGHTS.values())
    cust = b.revenue["customs, excise and stamps"]
    gain = [cust * s * (idx - 1) for s in EXPORT_DUTY_SHARE]
    out["budget"] = {"label": b.label, "revenue": b.revenue, "expenditure": b.expenditure, "capital": b.capital,
                     "revenue_total": b.revenue_total, "expenditure_total": b.expenditure_total,
                     "capital_total": b.capital_total, "surplus_revenue_account": b.surplus_revenue_account,
                     "overall": b.overall, "ledger_notes": m.ledger_notes,
                     "boom": {"price_relatives": rel, "duty_weighted_index": idx, "export_duty_share": EXPORT_DUTY_SHARE,
                              "gain_lakh": gain, "note": "coir and cashew held at 1.0 (no monthly series); diagnostic only "
                              "since T-0023: E1 prices the boom itself (A-DR4), so this is not added to the budget"}}
    return out["budget"]


def ensemble(out: dict, n: int, tmp: Path) -> dict:
    a = yaml.safe_load((paths.SIM / "params" / "world_adapters.yaml").read_text(encoding="utf-8"))
    a["politics"]["autonomous"] = True
    pa = tmp / "adapters_autonomous.yaml"; pa.write_text(yaml.safe_dump(a), encoding="utf-8")
    P.Politics.ADAPTERS_PATH = pa
    saved = dict(eco.WPI_ANCHORS)
    canon = CanonSource()
    rows = []
    for s in range(SEED, SEED + n):
        eco.WPI_ANCHORS.clear(); eco.WPI_ANCHORS.update(saved)
        w = runner.make_world(seed=s)
        runner.run(w, "1947-08", "1951-02", canon_source=canon)
        h = w.history
        y50 = labels("1950-01", "1950-12")
        con = w.state.get("legislature", {}).get("constitution", {})
        el = [p for p in h["1951-02"]["proposals"] if p.get("kind") in ("general_election", "electoral_design_needed")]
        rows.append({
            "seed": s,
            "approval_1950_12": h["1950-12"]["indicators"].get("govt_approval_pct"),
            "approval_min_1950": min(h[l]["indicators"].get("govt_approval_pct", 99) for l in y50),
            "cpi_yoy_1950_12": h["1950-12"]["indicators"].get("cpi_yoy"),
            "rice_imports_1950_t": sum(h[l]["indicators"].get("rice_imports_t", 0) for l in y50),
            "stock_months_min": min(h[l]["indicators"].get("rice_stock_months", 99) for l in y50),
            "hazards": [e["hazard"] for l in y50 for e in h[l]["events"] if e.get("engine") == "hazards"],
            "hazard_proposals": [p["kind"] for l in y50 for p in h[l]["proposals"] if p.get("engine") == "hazards"],
            "k7": {d["id"]: d["outcome"] for l in y50 for d in h[l]["draws"] if d.get("kind") == "negotiation" and not d.get("void")},
            "politics_proposals": [p.get("kind") for l in y50 for p in h[l]["proposals"] if p.get("engine") == "politics"],
            "legislature_proposals": [p.get("kind") for l in y50 for p in h[l]["proposals"] if p.get("engine") == "legislature"],
            "electoral": {k: con.get(k) for k in ("electoral_system", "electoral_source", "electoral_label")},
            "election": el[0] if el else None,
            # batch 6 engines (T-0021 demography and society, T-0022 sport/people/flows, T-0024 commodities)
            "population_m_1951_01": h["1951-01"]["indicators"].get("population_m"),
            "cdr_1950": h["1950-01"]["indicators"].get("cdr"),
            "adult_literacy_1951_01": h["1951-01"]["indicators"].get("adult_literacy"),
            "windfall_duty_lakh": sum(h[l]["indicators"].get("windfall_duty_lakh", 0) for l in labels("1950-08", "1951-02")),
            "fund_lakh_1951_02": h["1951-02"]["indicators"].get("stabilisation_fund_lakh"),
            "sport_events": [e.get("text") for l in y50 for e in h[l]["events"] if e.get("engine") == "sport"],
            "people_proposals": [p.get("kind") for l in y50 for p in h[l]["proposals"] if p.get("engine") == "people"],
            "flows_events": len([e for l in y50 for e in h[l]["events"] if e.get("engine") == "flows"]),
        })
        print(s, rows[-1]["approval_1950_12"], len(rows[-1]["hazards"]), rows[-1]["electoral"].get("electoral_label"),
              (rows[-1]["election"] or {}).get("kind"), flush=True)
    eco.WPI_ANCHORS.clear(); eco.WPI_ANCHORS.update(saved)
    P.Politics.ADAPTERS_PATH = None

    def q(v):
        v = [x for x in v if x is not None]
        return {"p10": float(np.percentile(v, 10)), "median": float(np.median(v)), "p90": float(np.percentile(v, 90))} if v else None
    hz = Counter(k for r in rows for k in set(r["hazards"]))
    seats = [r["election"]["result"]["seats"] for r in rows if r["election"] and r["election"].get("kind") == "general_election"]
    gov = Counter("+".join(r["election"]["result"]["government"]["parties"]) + (" (hung)" if r["election"]["result"]["government"].get("hung") else "")
                  for r in rows if r["election"] and r["election"].get("kind") == "general_election")
    chapter_by_dec = sum(1 for r in rows if (r["electoral"].get("electoral_label") or "9999") <= "1950-12")
    out["ensemble"] = {
        "n": n, "approval_1950_12": q([r["approval_1950_12"] for r in rows]),
        "approval_min_1950": q([r["approval_min_1950"] for r in rows]),
        "cpi_yoy_1950_12": q([r["cpi_yoy_1950_12"] for r in rows]),
        "rice_imports_1950_t": q([r["rice_imports_1950_t"] for r in rows]),
        "stock_months_min": q([r["stock_months_min"] for r in rows]),
        "hazard_years_with": {k: v / n for k, v in hz.most_common()},
        "hazard_events_per_year": q([len(r["hazards"]) for r in rows]),
        "crown_proposal_share": sum(1 for r in rows if r["hazard_proposals"]) / n,
        "politics_proposals": Counter(k for r in rows for k in set(r["politics_proposals"])),
        "legislature_proposals": Counter(k for r in rows for k in set(r["legislature_proposals"])),
        "electoral_chapter_by_dec_1950": chapter_by_dec / n,
        "electoral_options": Counter(r["electoral"].get("electoral_system") for r in rows),
        "election_kinds": Counter((r["election"] or {}).get("kind") for r in rows),
        "seats_ksc": q([s.get("kerala_state_congress") for s in seats]),
        "seats_cpk": q([s.get("communist_party") for s in seats]),
        "seats_lists": q([s.get("community_lists") for s in seats]),
        "governments": dict(gov),
        "k7_outcomes": {k: dict(Counter(r["k7"].get(k) for r in rows if k in r["k7"])) for k in sorted({k for r in rows for k in r["k7"]})},
        "population_m_1951_01": q([r["population_m_1951_01"] for r in rows]),
        "adult_literacy_1951_01": q([r["adult_literacy_1951_01"] for r in rows]),
        "windfall_duty_lakh_to_1951_02": q([r["windfall_duty_lakh"] for r in rows]),
        "fund_lakh_1951_02": q([r["fund_lakh_1951_02"] for r in rows]),
        "people_proposal_share": sum(1 for r in rows if r["people_proposals"]) / n,
        "league_winners": dict(Counter(next((x for x in r["sport_events"] if "League" in (x or "")), None) for r in rows)),
        "rows": rows,
    }
    return out["ensemble"]


def preview(n: int, tag: str = "preview"):
    out: dict = {}
    with Run(engine="kickoff", period="1950", seed=SEED, tag=tag, overwrite=True,
             inputs={"canon": "month-1947-1948-s1948, month-1949-s1949", "part1": "timeline/1950/_year.md (approved 2026-10-22)",
                     "assumptions": ["A-M50a", "A-M50b"], "mc": n},
             summary="1950 kickoff: demography with malaria, ME 1126 with the ledger and the boom, World ensemble to Feb 1951") as r:
        d = demography_1950(out)
        print("demography", round(d["jan1950_total"] / 1e6, 3), "->", round(d["with_malaria"]["total_jan1951"] / 1e6, 3),
              "cbr", round(d["with_malaria"]["cbr"], 1), "cdr", round(d["with_malaria"]["cdr"], 1), flush=True)
        s = society_1950(out)
        print("society: adult literacy", round(s["adult_literacy"], 4), flush=True)
        b = budget_1126(out)
        print("budget", b["label"], round(b["revenue_total"]), round(b["expenditure_total"]), "boom idx",
              round(b["boom"]["duty_weighted_index"], 3), [round(x) for x in b["boom"]["gain_lakh"]], flush=True)
        ensemble(out, n, r.dir)
        r.save_json("kickoff", json.loads(json.dumps(out, default=lambda o: dict(o) if isinstance(o, Counter) else str(o))))
    print("written", r.dir)


def annual_only():
    """Recompute the annual parts (demography, society, budget) into an existing kickoff run, keeping its ensemble."""
    p = RUNS / "kickoff-1950-preview-s1950" / "kickoff.json"
    out = json.loads(p.read_text(encoding="utf-8"))
    demography_1950(out)
    s = society_1950(out)
    budget_1126(out)
    print("society: adult literacy", round(s["adult_literacy"], 4), "agitations", s["agitations"])
    p.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    if "--annual" in sys.argv:
        annual_only()
    elif "--preview" in sys.argv:
        n = int(sys.argv[sys.argv.index("--mc") + 1]) if "--mc" in sys.argv else 40
        preview(n, sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else "preview")
    else:
        print("use --preview [--mc N]")
