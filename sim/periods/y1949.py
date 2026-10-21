"""The 1949 year kickoff (sim/MONTHLY.md §2): the annual engines for 1949 carried on from the approved end-1948 canon,
the ME 1125 budget preview, the Communist line draw for 1949, K7 v0 odds for the year's foreign questions, and the
politics engine in branches (Monte Carlo). Writes one logged run, ``kickoff-1949-preview-s1949``. Nothing here is
canon until the user approves the 1949 proposal.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1949.py --preview [--mc 200]
Starts from: kickoff-1948-preview-s1948 (demography and society at 1 Jan 1949, as approved), month-1947-1948-s1948
(the politics world at 31 Dec 1948, the ME 1124 budget). New assumptions A-L* (registered in sim/ENGINES.md).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim import params, shocks as shk
from kerala_sim import periodkit as pk
from kerala_sim.engines import climate, demography, economy, macro
from kerala_sim.monthly import kits
from kerala_sim.paths import RUNS
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.runlog import Run

sys.path.insert(0, str(Path(__file__).resolve().parent))
import y1947_1948 as K                      # noqa: E402  (1948 kickoff helpers, assumptions A-K*)

SEED = 1949
PRE = RUNS / "kickoff-1948-preview-s1948"
CANON = RUNS / "month-1947-1948-s1948"

# ============================================================================================ assumptions (A-L*)
# A-L1: India's wholesale index (Economic Adviser, Aug 1939 = 100) rises about 3% on the year in 1949 (controls
# reimposed late 1948; a rise after the September devaluation). Prior knowledge, weak: replace with the RBI series from
# research/real/1949.md (T-0003) before the canon run.
WPI_1949 = 0.03
NI_RESCALE = 255.0 / 160.869          # A-MA8b (D14, approved)
UNION = 0.37                          # A-L2: organised share of modern workers, +2 points after the 1948 wage campaigns
# A-L3: the Communist line in 1949. The Ranadive line held until mid-1950 in our history, and real Kerala communists
# moved towards arms in 1949-50 (Sooranad, December 1949; Edappally, February 1950). Here the CPK took the agitation
# line in 1948 inside a working democracy with a tenancy act and minimum wages in force. Weights: stays with agitation
# 0.55, hardens to insurrection 0.20, turns parliamentary early 0.25 (as the CPI did in 1951).
CPK_LINES_1949 = {"agitation": 0.55, "insurrection": 0.20, "parliamentary": 0.25}
# A-L4: the September 1949 devaluation (sterling and the Indian rupee 30.5% against the dollar). Following India keeps
# the 1:1 peg; dollar-market exports earn 1/0.695 = 1.44x as many rupees. Share of Kerala's customs, excise and stamps
# that are export duties on dollar-market goods (pepper, cashew, coir to the US): 0.15-0.25 (weak, no trade engine yet).
DEVAL = 0.305
DOLLAR_DUTY_SHARE = (0.15, 0.25)
# A-L5: one resident mission costs about Rs 3 lakh a year (A-K8: Rs 12 lakh for four)
MISSION_COST = 3.0
# A-L6: a malaria-control programme on Ceylon's 1946-47 model (DDT spraying in the hills, Wayanad and the high ranges).
# Cost about Rs 15 lakh a year (weak); effect a fall of 1.0-1.5 deaths per 1,000 by 1951, phased in (weak; Ceylon's
# fall of about 6 per 1,000 came where malaria was hyperendemic, which Kerala's coast is not).
MALARIA = {"cost_lakh": 15.0, "cdr_cut_by_1951": (1.0, 1.5)}


# ============================================================================================ annual engines
def kickoff_1949(out: dict) -> tuple[dict, float]:
    sp, dp, mp = params.society(), params.demography(), macro.MacroParams()
    pre = json.load(open(PRE / "kickoff.json"))
    soc = json.load(open(PRE / "society.json"))
    divs = {k: demography.Division(k, dict(v)) for k, v in pre["demography"]["jan1949_groups"].items()}
    cl = climate.series([1948, 1949], np.random.default_rng(SEED))
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))
    shocks = [x for x in shk.load(["real"]) if x["id"] != "famine-1876-78"] + pk.food_shocks(1949, anom, can)
    df = demography.project(divs, range(1949, 1950), dp, shocks, phi_path={d: (lambda yy: 1.0) for d in divs})
    g = df.set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
    # society: the 1947 policy paths held (as in the 1948 kickoff), prices at the 1948 level
    st = soc["state_jan1949"]
    policy = {}
    for d in g:
        mis = K.OLD.interp(K.OLD.MISSIONS[d], 1947)
        pscale = K.OLD.cpi_s(1948) / economy.cpi_rel_smooth(1817, K.OLD.CPI_WINDOW)
        econ = {s: K.OLD.interp(K.OLD.ECON_INDEX[s], 1947) + (K.OLD.ECON_GAINS if s == "avarna" else 0.0) for s in K.OLD.ECON_INDEX}
        policy[d] = {"abolish": [], "econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.13,
                     "print_reach": K.OLD.interp(K.OLD.PRINT, 1947) * (K.OLD.interp(K.OLD.PRINT_CANARA, 1947) if d == "canara" else 1.0),
                     "state_rs": K.OLD.interp(K.OLD.BUDGET, 1947) * pscale * sum(g[d].values()), "open": {"avarna": 1.0, "bonded": 1.0},
                     "girls": 1.0, "w_mult": {"muslim": 1.8} if d == "malabar" else {}}
    rows, sev = pk.society_year(sp, st, 1949, g, policy, np.random.default_rng(SEED * 10 + 7))
    pop = sum(sum(v.values()) for v in g.values())
    lit = sum(r["lit_total"] * sum(g[r["division"]].values()) for r in rows) / pop
    # macro: rebuild to 1947, replay the approved 1948 step exactly, then step 1949 (terms of trade neutral, A-K2)
    mst, m47 = K.rebuild_macro(mp)
    r48 = pre["macro"]["1948"]
    inv = float(m47.invest_share) - mp.s_trad
    chk = macro.step(mst, mp, r48["pop"], r48["lit"], r48["M"], r48["E"], inv, K.TOT_1948)
    assert abs(chk["R"] - r48["R"]) < 1e-9, (chk["R"], r48["R"])
    E = min(1.0, 38.5 * 1e6 / (pop * 5.0))
    mr = macro.step(mst, mp, pop, lit, r48["M"], E, inv, 1.0)
    ni_I = macro.nominal_ni_per_head_india(1949, mp)
    mr.update({"pop": pop, "lit": lit, "M": r48["M"], "E": E, "ni_head_rs_rescaled": mr["R"] * ni_I * NI_RESCALE,
               "gdp_nom_rs_rescaled": mr["R"] * ni_I * NI_RESCALE * pop,
               "growth_real_per_head": mr["gdppc_K"] / r48["gdppc_K"] - 1,
               "growth_real_total": mr["gdppc_K"] * pop / (r48["gdppc_K"] * r48["pop"]) - 1})
    flows = df.to_dict("records")
    births = sum(f.get("births", 0) for f in flows); deaths = sum(f.get("deaths", 0) for f in flows)
    out["demography"] = {"jan1950": {k: d.total for k, d in divs.items()}, "flows_1949": flows,
                         "jan1950_groups": {k: d.pop for k, d in divs.items()},
                         "cbr": births / pop * 1000 if births else None, "cdr": deaths / pop * 1000 if deaths else None}
    out["society"] = {"rows_1949": rows, "agitations": sev, "state_jan1950": st}
    out["macro"] = {"1948": r48, "1949": mr}
    ond = K.ond_ratio(1948)
    food = float(max(0.0, 0.35 * (1 - ond)))           # A-K5 as in 1948: the Mundakan crop after the 1948 north-east monsoon
    out["food"] = {"ond_1948_ratio": ond, "food_shock_1949": food}
    return mr, food


def fiscal_1125(mr: dict, out: dict) -> dict:
    """ME 1125 (Aug 1949 - Jul 1950) preview from the ME 1124 budget: heads move with nominal output; the devaluation
    adds rupees on dollar-market export duties (A-L4); defence reaches option B's full strength; options priced."""
    b = json.load(open(CANON / "budget_1124.json"))
    nom = (1 + mr["growth_real_total"]) * (1 + K.CPI_PASS * WPI_1949)
    rev = {k: v * nom for k, v in b["revenue"].items()}
    rev["Periyar lease"] = b["revenue"]["Periyar lease"]
    cust = rev["customs, excise and stamps"]
    deval_gain = [cust * s * (1 / (1 - DEVAL) - 1) * 10.5 / 12 for s in DOLLAR_DUTY_SHARE]
    ex = dict(b["expenditure"])
    price = 1 + K.CPI_PASS * WPI_1949
    for k in ("general administration and police", "institutions (health, research, KIRI)", "public works"):
        ex[k] *= price * (1 + mr["growth_real_total"] - mr["growth_real_per_head"])
    ex["schools and the university"] *= price * 1.05          # enrolment growth (A-L7, weak)
    ex["the Kerala Defence Force"] = 293.0 * price      # option B at full strength from Dec 1949 (canon DEF_FULL, 1948 prices)
    ex["Constituent Assembly"] = 6.0                            # A-L8: sittings, staff and printing (weak)
    rt, et = sum(rev.values()), sum(ex.values())
    cap = {"railway purchase (2nd of 10 instalments)": 50.0, "Alwaye thorium and rare-earths plant (2nd tranche)": 50.0}
    options = {"each new resident mission": MISSION_COST, "malaria-control programme": MALARIA["cost_lakh"]}
    out["fiscal"] = {"revenue": rev, "expenditure": ex, "capital": cap, "revenue_total": rt, "expenditure_total": et,
                     "surplus_revenue_account": rt - et, "overall": rt - et - sum(cap.values()),
                     "devaluation_gain_range": deval_gain, "options_cost_lakh": options, "nominal_factor": nom,
                     "gdp_crore_rescaled": mr["gdp_nom_rs_rescaled"] / 1e7}
    return out["fiscal"]


# ============================================================================================ K7 v0: the year's foreign questions
# Odds for outcomes that are not Kerala's choice. Each is base x logged modifiers, as in 1948 (K.memberships).
K7_1949 = {
    "commonwealth": {"q": "If Kerala applies after the London Declaration: admitted in 1949-50 with its own monarch",
                     "base": 0.6, "mods": {"London Declaration: the King as Head of the Commonwealth, members may be republics": 1.0,
                                           "no precedent yet for a member with its own monarch (Malaya 1957)": 0.7,
                                           "India, a member, sponsors": 1.2, "armed neutrality: no defence agreement with Britain": 0.9}},
    "who": {"q": "WHO admits Kerala at the 2nd World Health Assembly (Rome, June 1949)", "base": 0.85,
            "mods": {"a UN member since November 1948": 1.1}},
    "imf": {"q": "IMF and World Bank membership approved in 1949", "base": 0.5,
            "mods": {"a UN member": 1.1, "a currency pegged 1:1 to a member's (no separate par value needed)": 1.1}},
    "gatt": {"q": "GATT accession at the Annecy round (April-August 1949)", "base": 0.35,
             "mods": {"own tariff schedule ready (Treaty of Friendship terms)": 1.2, "small, late applicant": 0.85}},
    "fifa": {"q": "FIFA admits the Kerala Football Association at the 1950 congress", "base": 0.7, "mods": {}},
    "pakistan_mission": {"q": "If Kerala opens a mission in Karachi: India objects formally", "base": 0.25,
                         "mods": {"Kashmir war just ended in a ceasefire (1 Jan 1949)": 1.3,
                                  "the mission is a trade commission only": 0.4}},
}


def k7_odds(rng) -> dict:
    out = {}
    for k, m in K7_1949.items():
        p = m["base"]
        for v in m["mods"].values():
            p *= v
        p = float(min(0.95, p))
        r = float(rng.random())
        out[k] = {"q": m["q"], "p": p, "draw": r, "yes": r < p, "mods": m["mods"]}
    return out


def cpk_line_1949(rng) -> dict:
    return kits.negotiate(rng, "The CPK's line in 1949 (A-L3)", CPK_LINES_1949)


# ============================================================================================ politics branches
def pol_input(mr: dict, food: float) -> dict:
    return {"growth": mr["growth_real_per_head"], "inflation": K.CPI_PASS * WPI_1949, "food": food, "union": UNION,
            "lang_status": 0.7}


def shocks_for(branch: str) -> list:
    S = []
    if "insurrection" in branch:
        S += [{"id": "l-cpk-arms-1949", "years": [1949], "type": "movement_spawn", "issue": "land", "key": "arms-1949",
               "name": "Armed squads in the Karshaka Sangham", "divisions": ["malabar", "travancore"], "seed_support": 0.02,
               "endorse": {"communist_party": 1.0}, "radicalism": 0.9},
              {"id": "l-cpk-left-1949", "years": [1949], "type": "reposition", "party": "communist_party", "pos": {"econ": 0.98, "crown": -0.9}}]
    if "repress" in branch:
        S.append({"id": "l-repress-1949", "years": [1949], "type": "repress", "movement": "arms-1949", "strength": 0.8})
    if "parliamentary" in branch:
        S.append({"id": "l-cpk-parl-1949", "years": [1949], "type": "reposition", "party": "communist_party", "pos": {"econ": 0.8, "crown": -0.5}})
    for s in S:
        s.update(engine="politics", kind="alternate", approved=True, reason=f"preview branch {branch}")
    return S


BRANCHES = ["agitation", "parliamentary", "insurrection", "insurrection+repress"]


def politics_mc(mr: dict, food: float, n: int, out: dict):
    base = PoliticalWorld.load(CANON / "politics")
    res = {}
    for br in BRANCHES:
        sh = shocks_for(br)
        st = {"approval": [], "unrest": [], "intention": [], "kinds": {}}
        for i in range(n):
            pw = base.copy()
            rng = np.random.default_rng(SEED * 1000 + i)
            pw.step_year(1949, pol_input(mr, food), rng, sh, months=12)
            st["approval"].append(pw.approval()); st["unrest"].append(pw.unrest()); st["intention"].append(pw.intention())
            seen = set()
            for p in pw.proposals:
                key = p["kind"] + (":" + p["shock"].get("issue", "") if p["kind"] == "movement_spawn" else "")
                if key not in seen:
                    st["kinds"][key] = st["kinds"].get(key, 0) + 1; seen.add(key)
            if i == 0:
                st["seed0"] = [{k: p[k] for k in ("kind", "year", "p", "text")} for p in pw.proposals]
        res[br] = {"n": n, "approval_mean": float(np.mean(st["approval"])),
                   "approval_p05_p95": [float(np.percentile(st["approval"], 5)), float(np.percentile(st["approval"], 95))],
                   "unrest_mean": float(np.mean(st["unrest"])),
                   "intention_mean": {k: float(np.mean([d.get(k, 0) for d in st["intention"]])) for k in st["intention"][0]},
                   "p_by_end_1949": {k: v / n for k, v in sorted(st["kinds"].items())}, "seed0_proposals": st.get("seed0", [])}
        print(f"  {br}: approval {res[br]['approval_mean']:.0%} {res[br]['approval_p05_p95']}, unrest {res[br]['unrest_mean']:.3f}, "
              f"p {res[br]['p_by_end_1949']}")
    out["politics"] = res


# ============================================================================================ main
def preview(n_mc: int):
    out = {}
    mr, food = kickoff_1949(out)
    fis = fiscal_1125(mr, out)
    out["k7"] = k7_odds(np.random.default_rng(SEED + 7))
    out["cpk_line"] = cpk_line_1949(np.random.default_rng(SEED + 11))
    d = out["demography"]
    print("demography: jan1950", {k: round(v / 1e6, 3) for k, v in d["jan1950"].items()}, "total",
          round(sum(d["jan1950"].values()) / 1e6, 3), "cbr", d["cbr"], "cdr", d["cdr"])
    print("macro 1949:", {k: round(v, 4) if isinstance(v, float) else v for k, v in mr.items()
                          if k in ("R", "gdppc_K", "gdppc_I", "growth_real_per_head", "growth_real_total", "ni_head_rs_rescaled", "lit")})
    print("food:", out["food"])
    print("fiscal ME 1125:", {k: round(v, 1) for k, v in fis.items() if isinstance(v, float)}, "deval gain", [round(x, 1) for x in fis["devaluation_gain_range"]])
    print("expenditure:", {k: round(v, 1) for k, v in fis["expenditure"].items()})
    print("k7:", {k: (round(v["p"], 2), v["yes"]) for k, v in out["k7"].items()})
    print("cpk line 1949:", out["cpk_line"]["outcome"], round(out["cpk_line"]["draw"], 3))
    politics_mc(mr, food, n_mc, out)
    with Run("kickoff", "1949", SEED, tag="preview", overwrite=True,
             inputs={"mode": "preview", "n_mc": n_mc, "assumptions": "A-L1..A-L8 (periods/y1949.py)", "branches": BRANCHES,
                     "k7": K7_1949, "cpk_lines": CPK_LINES_1949, "wpi_1949": WPI_1949, "deval": DEVAL}) as run:
        run.save_json("kickoff", {k: v for k, v in out.items() if k != "society"})
        run.save_json("society", out["society"])
        run.summary = (f"Preview for the 1949 proposal (not canon). Population 1 Jan 1950 {sum(d['jan1950'].values()) / 1e6:.2f} M; "
                       f"R {mr['R']:.3f}; adult literacy {mr['lit']:.1%}; ME 1125 revenue Rs {fis['revenue_total']:.0f} lakh, "
                       f"revenue surplus Rs {fis['surplus_revenue_account']:.0f} lakh; CPK line draw: {out['cpk_line']['outcome']}")
    print(run.summary)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview(int(sys.argv[sys.argv.index("--mc") + 1]) if "--mc" in sys.argv else 100)
    else:
        print("use --preview [--mc N]  (--canon comes after the user approves the 1949 proposal)")
