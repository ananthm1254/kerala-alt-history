"""The first monthly batch: 15 August 1947 - 31 December 1948 (sim/MONTHLY.md; one approval unit, user 2026-10-20).

Modes
  --preview   the year kickoff for the 1947-48 proposal: the annual engines for 1948 (demography, society, macro) carried
              on from the approved end-1947 states, a fiscal preview under the defence options, membership odds (K7 v0),
              the Communist line draw, and the politics engine in branches (Monte Carlo). Writes one logged run,
              ``kickoff-1948-preview-s1948``. Nothing here is canon until the user approves the proposal.
  --canon     (after approval) the canon annual runs and the monthly engines. Not built yet.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1947_1948.py --preview
New assumptions A-K* (registered in sim/ENGINES.md). Real anchors: research/real/1947.md, research/real/1948.md.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim import params, shocks as shk
from kerala_sim import periodkit as pk
from kerala_sim.engines import climate, demography, economy, macro
from kerala_sim.paths import RUNS
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.runlog import Run

SEED = 1948
DIVS = ("travancore", "cochin", "malabar", "canara")
PRIOR = "1938-1947"
SIM = Path(__file__).resolve().parents[1]

_spec = importlib.util.spec_from_file_location("y1888_1947", SIM / "periods" / "y1888_1947.py")
OLD = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(OLD)   # the 1888-1947 policy paths

# ============================================================================================ assumptions (A-K*)
M_1948 = None              # A-K1: the modernisation intensity stays at its realised 1947 value until planning is decided
TOT_1948 = 1.0             # A-K2: export terms of trade neutral in 1948 (the trade engine, W1, replaces this)
CPI_PASS = 0.8             # A-K4: Kerala's consumer prices move 0.8 x India's wholesale index (rationing, own procurement)
FOOD_1948 = None           # A-K5: food-price shock for politics from the failed 1947 north-east monsoon (computed below)
INDEPENDENCE_BOUNCE = 0.05  # A-K6: approval of the government +5 points in the year of sovereignty (weak; cf. new states)
UNION = 0.35               # A-K7: organised share of modern workers (back-fill fitted labour index 0.30, rising)
# A-K8: new sovereign costs (Rs lakh a year, 1948 prices): foreign service (4 missions: Delhi, London, Colombo,
# Washington), UN/IOC/agency dues and the Reserve Bank's start-up. Weak: sized on Ceylon's 1948 scale (no figure in hand)
SOVEREIGN_COSTS = {"foreign_service": 12.0, "memberships_and_dues": 3.0, "reserve_bank_startup": 5.0}
# A-K9: defence options (share of GDP) and cost per serving man (Rs a year): India spent about Rs 157 crore on defence in
# 1948-49 (Nehru, Dec 1949) for an army of roughly 0.4 M (prior knowledge, weak) -> about Rs 3,900 a man all-in;
# a reservist costs a tenth of a regular (Swiss/Swedish militia pattern, assumption)
DEFENCE = {"A_gendarmerie": {"gdp": 0.005, "note": "Nair Brigade and coast guard; no reserve"},
           "B_irish": {"gdp": 0.010, "note": "Irish scale: a small army, coast guard, a militia reserve"},
           "C_swiss_swedish": {"gdp": 0.020, "note": "Swiss/Swedish armed neutrality: conscript militia, navy, air wing"}}
COST_PER_REGULAR = 3900.0
RESERVIST_COST = 0.1
RESERVE_RATIO = {"A_gendarmerie": 0.0, "B_irish": 1.0, "C_swiss_swedish": 4.0}


def wpi_ea(period: str) -> float:
    """India's Economic Adviser index (Aug 1939 = 100): real anchors, linear between them (A-K3: after July 1948 the
    index eases to 376 by December under reimposed controls; an assumption until the RBI series is in hand)."""
    a = pd.read_csv(SIM / "data/manual/india_wpi_ea1939_1947_1948.csv")
    pts = {r.period: r.wpi_ea1939 for r in a.itertuples()}
    pts["1948-12"] = 376.0
    t = lambda p: int(p[:4]) * 12 + int(p[5:]) - 1
    xs = sorted(pts, key=t)
    return float(np.interp(t(period), [t(x) for x in xs], [pts[x] for x in xs]))


def ond_ratio(year: int) -> float:
    """Kerala's October-December rain against its 1901-1946 mean (real IMD)."""
    r = pd.read_csv(SIM / "data/raw/imd_subdivision_rainfall_1901-2015.csv")
    k = r[r.SUBDIVISION == "KERALA"].set_index("YEAR")["Oct-Dec"]
    return float(k.loc[year] / k.loc[1901:1946].mean())


# ============================================================================================ kickoff: annual engines
def rebuild_macro(mp: macro.MacroParams) -> macro.MacroState:
    """The 1888-1947 run did not save its macro state; rebuild it exactly from the run tables (stocks are
    deterministic given the logged rows) and advance it past 1947."""
    m0 = pd.read_csv(RUNS / "macro-1888-1897-s1888/macro.csv").iloc[0]
    m47 = pd.read_csv(RUNS / f"macro-{PRIOR}-s1938/macro.csv").set_index("year").loc[1947]
    st = macro.init_state(1888, float(m0["pop"]), float(m0["lit"]), 1.0, mp)
    for y in range(1888, 1947):                    # India's capital per head: depends only on India's data
        pI0, pI1 = macro.india_pop(y), macro.india_pop(y + 1)
        st.k_I = ((1 - mp.delta) * st.k_I * pI0 + mp.s_india * macro.india_gdppc(y) * pI0) / pI1
    st.year = 1947
    st.lnA = float(m47.lnA)
    st.K_K = float(m47.k_rel) * st.k_I * float(m47["pop"])
    chk = macro.step(copy.deepcopy(st), mp, float(m47["pop"]), float(m47.lit), float(m47.M), float(m47.E),
                     float(m47.invest_share) - mp.s_trad, float(m47.tot))
    assert abs(chk["R"] - m47.R) < 1e-6, (chk["R"], m47.R)
    macro.step(st, mp, float(m47["pop"]), float(m47.lit), float(m47.M), float(m47.E),
               float(m47.invest_share) - mp.s_trad, float(m47.tot))
    return st, m47


def kickoff_1948(out: dict):
    sp, dp, mp = params.society(), params.demography(), macro.MacroParams()
    start = json.load(open(RUNS / f"demog-{PRIOR}-s1938/jan1948_groups.json"))
    divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
    st = pk.load_state(RUNS / f"soc-{PRIOR}-s1938/state_jan1948.json")
    cl = climate.series([1947, 1948], np.random.default_rng(SEED))          # real years (world fate)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))
    # demography: PHI at its cap (1947 canon), the 1948 monsoon's food shock (none above the threshold), no migration yet
    shocks = [x for x in shk.load(["real"]) if x["id"] != "famine-1876-78"] + pk.food_shocks(1948, anom, can)
    df = demography.project(divs, range(1948, 1949), dp, shocks, phi_path={d: (lambda yy: 1.0) for d in divs})
    g = df.set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
    # society: the 1947 policy paths held for 1948 (school budget, girls, print), as in the 1888-1947 script
    policy = {}
    for d in g:
        mis = OLD.interp(OLD.MISSIONS[d], 1947)
        pscale = OLD.cpi_s(1948) / economy.cpi_rel_smooth(1817, OLD.CPI_WINDOW)
        econ = {s: OLD.interp(OLD.ECON_INDEX[s], 1947) + (OLD.ECON_GAINS if s == "avarna" else 0.0) for s in OLD.ECON_INDEX}
        policy[d] = {"abolish": [], "econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.13,
                     "print_reach": OLD.interp(OLD.PRINT, 1947) * (OLD.interp(OLD.PRINT_CANARA, 1947) if d == "canara" else 1.0),
                     "state_rs": OLD.interp(OLD.BUDGET, 1947) * pscale * sum(g[d].values()), "open": {"avarna": 1.0, "bonded": 1.0},
                     "girls": 1.0, "w_mult": {"muslim": 1.8} if d == "malabar" else {}}
    rows, sev = pk.society_year(sp, st, 1948, g, policy, np.random.default_rng(SEED * 10 + 7))
    pop = sum(sum(v.values()) for v in g.values())
    lit = sum(r["lit_total"] * sum(g[r["division"]].values()) for r in rows) / pop
    # macro
    mst, m47 = rebuild_macro(mp)
    M = float(m47.M) if M_1948 is None else M_1948
    E = min(1.0, 38.5 * 1e6 / (pop * 5.0))
    mr = macro.step(mst, mp, pop, lit, M, E, float(m47.invest_share) - mp.s_trad, TOT_1948)
    ni_I = macro.nominal_ni_per_head_india(1948, mp)
    mr.update({"pop": pop, "lit": lit, "M": M, "E": E, "gdp_nom_rs": mr["R"] * ni_I * pop, "ni_head_rs": mr["R"] * ni_I,
               "ni_head_india_rs": ni_I, "growth_real_per_head": mr["gdppc_K"] / float(m47.gdppc_K) - 1,
               "growth_real_total": mr["gdppc_K"] * pop / (float(m47.gdppc_K) * float(m47["pop"])) - 1})
    out["demography"] = {"jan1949": {k: d.total for k, d in divs.items()}, "flows_1948": df.to_dict("records"),
                         "jan1949_groups": {k: d.pop for k, d in divs.items()}}
    out["society"] = {"rows_1948": rows, "agitations": sev, "state_jan1949": st}
    out["macro"] = {"1947": m47.to_dict(), "1948": mr}
    out["climate"] = cl.to_dict("records")
    return mr, rows, pop


def fiscal_preview(mr: dict, out: dict):
    """The first sovereign budget, 1948: the 1947 revenue heads carried forward on nominal output (fiscal v2 rules),
    the Crown subsidy ended, the new sovereign costs, and each defence option."""
    f = pd.read_csv(RUNS / f"econ-{PRIOR}-s1938/fiscal.csv").set_index("year").loc[1947]
    g47, g48 = float(f.gdp_nom_rs), float(mr["gdp_nom_rs"])
    fisc = lambda y, g: g * OLD.cpi_s(y) / economy.cpi_rel(y)           # A-F6: taxes follow the 5-year price level
    ratio = fisc(1948, g48) / fisc(1947, g47)
    elastic = float(f.elastic_rs) * ratio ** OLD.BUOYANCY
    land = float(f.land_rs) * (1 + OLD.LAND_AREA_GROWTH)
    newtax = float(f.new_taxes_rs) * ratio
    soe = float(f.soe_profit_rs)
    revenue = land + elastic + newtax
    pr = OLD.cpi_s(1948) / OLD.cpi_s(1947)
    pop47 = float(pd.read_csv(RUNS / f"macro-{PRIOR}-s1938/macro.csv").iloc[-1]["pop"])
    ordinary = float(f.ordinary_rs) * pr * mr["pop"] / pop47
    schools = float(f.schools_rs) * pr
    inst = float(f.institutions_rs) * pr
    interest = float(f.interest_rs)
    works = 0.01 * revenue + 160000
    sov = sum(SOVEREIGN_COSTS.values()) * 1e5
    base = revenue + soe + OLD.PERIYAR_RENT - ordinary - schools - inst - works - interest - sov
    opts = {}
    for k, o in DEFENCE.items():
        cost = o["gdp"] * g48
        rr = RESERVE_RATIO[k]
        regulars = cost / (COST_PER_REGULAR * pr * (1 + rr * RESERVIST_COST))
        opts[k] = {"cost_rs_lakh": cost / 1e5, "share_of_revenue": cost / revenue, "regulars": regulars,
                   "reservists": regulars * rr, "surplus_after_rs_lakh": (base - cost) / 1e5, "note": o["note"]}
    out["fiscal"] = {"revenue_rs_lakh": revenue / 1e5, "land": land / 1e5, "elastic": elastic / 1e5, "new_taxes": newtax / 1e5,
                     "soe_profit": soe / 1e5, "ordinary": ordinary / 1e5, "schools": schools / 1e5, "institutions": inst / 1e5,
                     "interest": interest / 1e5, "works": works / 1e5, "sovereign_costs": sov / 1e5,
                     "subsidy_ended_rs_lakh": OLD.SUB_FIXED / 1e5, "surplus_before_defence_rs_lakh": base / 1e5,
                     "reserve_end_1947_rs_lakh": float(f.reserve_rs) / 1e5, "debt_end_1947_rs_lakh": float(f.debt_rs) / 1e5,
                     "gdp_nom_1948_rs_crore": g48 / 1e7, "price_rise": pr - 1, "defence": opts}
    return out["fiscal"]


# ============================================================================================ K7 v0: memberships
# Each body: P(admitted or recognised by the date) = base rate among comparable new states x modifiers (all logged).
# Real analogues 1945-49 (research/real/1947.md, 1948.md): UN — Pakistan and Yemen admitted Sep 1947, Burma Apr 1948
# (no bases, neutral), Ceylon vetoed by the USSR (British bases, "not truly independent"), Nepal 1949 vetoed; IOC —
# Burma, Ceylon and Pakistan competed at London 1948; FIFA — India and Pakistan 1948, Ceylon 1952.
MEMBERSHIPS = {
    "un": {"by": "1948-12", "base": 0.5, "mods": {"no foreign bases (armed neutrality)": 1.3, "a monarchy that was a British protectorate (Soviet objection risk)": 0.75,
                                                  "India sponsors (Treaty of Friendship)": 1.2, "no diplomatic relations with the USSR yet": 0.8},
           "else": "the 1955 package admission (as Ceylon, Nepal, Ireland)"},
    "ioc": {"by": "1948-07", "base": 0.75, "mods": {"NOC formed by Jan 1948 (needs a decision now)": 1.0, "late entry into London's lists": 0.85},
            "else": "recognised later in 1948; first Games Helsinki 1952"},
    "fifa": {"by": "1948-12", "base": 0.7, "mods": {"a national federation exists (Travancore football association, assumed)": 1.0},
             "else": "1949-50"},
    "who": {"by": "1948-12", "base": 0.85, "mods": {"WHO admits non-UN states by a simple majority of the Assembly": 1.0}, "else": "1949"},
    "imf": {"by": "1948-12", "base": 0.5, "mods": {"pegged to the rupee; India's support": 1.0, "small quota, slow processing": 0.8},
            "else": "1949-50 (Ceylon joined Aug 1950)"},
    "gatt": {"by": "1948-12", "base": 0.3, "mods": {"accession needs a negotiated schedule": 0.8}, "else": "Annecy round 1949"},
    "commonwealth": {"by": "1948-12", "base": 0.0, "mods": {"before April 1949 members owed common allegiance to the Crown; Kerala has its own monarch": 0.0},
                     "else": "only after the London Declaration (April 1949) and a formula for a separate monarchy (as Malaya, 1957)"},
}


def memberships(rng) -> dict:
    out = {}
    for k, m in MEMBERSHIPS.items():
        p = m["base"]
        for v in m["mods"].values():
            p *= v
        p = float(min(0.95, p))
        out[k] = {"p": p, "draw": float(rng.random()), "by": m["by"], "mods": m["mods"], "else": m["else"]}
        out[k]["success_if_applied"] = out[k]["draw"] < p
    return out


# ============================================================================================ the Communist line
# A-K10: which line the Communist Party of Kerala takes after the Cominform (Sep 1947) and the Calcutta Thesis (Mar 1948).
# Analogues among Asian communist parties in 1948: insurrection — India (CPI), Burma, Malaya, Indonesia (Madiun),
# Philippines; no insurrection — Ceylon (legal, parliamentary), Japan (until 1950). A legal party with 13 seats in a
# working democracy is closest to Ceylon and Japan, but the CPK's base (Malabar tenants, coir and cashew workers) is the
# real Kerala communists' base, which did take the 1948 line. Weights: parliamentary 0.35, mass-agitation 0.40
# (strikes and land campaigns, no arms), insurrection 0.25.
CPK_LINES = {"parliamentary": 0.35, "agitation": 0.40, "insurrection": 0.25}


def cpk_line(rng) -> dict:
    ks = list(CPK_LINES); w = np.array([CPK_LINES[k] for k in ks])
    r = float(rng.random()); i = int(np.searchsorted(np.cumsum(w), r))
    return {"weights": CPK_LINES, "draw": r, "line": ks[i]}


# ============================================================================================ politics branches
def pol_inputs(y: int, macro_out: dict, food48: float) -> dict:
    m47 = macro_out["1947"]
    if y == 1947:
        m46 = pd.read_csv(RUNS / f"macro-{PRIOR}-s1938/macro.csv").set_index("year").loc[1946]
        growth = float(m47["gdppc_K"] / m46["gdppc_K"] - 1)
        infl = economy.cpi(1947) / economy.cpi(1946) - 1
        food = 0.0
    else:
        growth = macro_out["1948"]["growth_real_per_head"]
        infl = CPI_PASS * (economy.cpi(1948) / economy.cpi(1947) - 1)
        food = food48
    return {"growth": growth, "inflation": infl, "food": food, "union": UNION, "lang_status": 0.7}


def shocks_for(branch: str) -> list:
    """Politics shocks for a branch. Canon (1947): minority-taluk languages (user, 2026-10-19); rationing in force since
    1942 (canon A-AI5); the independence bounce (A-K6). Branch options are 1948 proposals."""
    S = [{"id": "k-lang-1947", "years": [1947], "type": "policy", "policy": "minority_language_rights"},
         {"id": "k-ration-1947", "years": [1947], "type": "policy", "policy": "food_rationing"},
         {"id": "k-independence-1947", "years": [1947], "type": "event", "approval": INDEPENDENCE_BOUNCE}]
    if "tenancy" in branch:
        S.append({"id": "k-tenancy-1948", "years": [1948], "type": "policy", "policy": "land_tenure_fixity"})
    if "agitation" in branch or "insurrection" in branch:
        rad = 0.85 if "insurrection" in branch else 0.6
        S += [{"id": "k-cpk-land-1948", "years": [1948], "type": "movement_spawn", "issue": "land", "key": "land-1948",
               "name": "Karshaka Sangham land campaign", "divisions": ["malabar", "canara"], "seed_support": 0.05,
               "endorse": {"communist_party": 1.0}, "radicalism": rad},
              {"id": "k-cpk-wages-1948", "years": [1948], "type": "movement_spawn", "issue": "wages", "key": "wages-1948",
               "name": "Coir and cashew workers' campaign", "divisions": ["travancore", "cochin"], "seed_support": 0.04,
               "endorse": {"communist_party": 1.0}, "radicalism": rad},
              {"id": "k-cpk-left-1948", "years": [1948], "type": "reposition", "party": "communist_party", "pos": {"econ": 0.95, "crown": -0.8}}]
    if "repress" in branch:
        S += [{"id": "k-repress-1948a", "years": [1948], "type": "repress", "movement": "land-1948", "strength": 0.7},
              {"id": "k-repress-1948b", "years": [1948], "type": "repress", "movement": "wages-1948", "strength": 0.7}]
    if "decontrol" in branch:
        S.append({"id": "k-decontrol-1948", "years": [1948], "type": "policy_repeal", "policy": "food_rationing"})
    for s in S:
        s.update(engine="politics", kind="alternate", approved=True, reason=f"preview branch {branch}")
    return S


BRANCHES = ["base", "tenancy", "agitation+tenancy", "insurrection+tenancy", "insurrection+repress", "decontrol+tenancy"]


def politics_mc(macro_out: dict, food48: float, n: int, out: dict):
    base = PoliticalWorld.load(RUNS / "pol-1946-backfill-s1946")
    res = {}
    for br in BRANCHES:
        sh = shocks_for(br)
        stats = {"approval": [], "unrest": [], "intention": [], "kinds": {}, "movements": {}}
        for i in range(n):
            pw = base.copy()
            rng = np.random.default_rng(SEED * 1000 + i)
            for y in (1947, 1948):
                pw.step_year(y, pol_inputs(y, macro_out, food48), rng, sh, months=12)
            stats["approval"].append(pw.approval()); stats["unrest"].append(pw.unrest())
            stats["intention"].append(pw.intention())
            seen = set()
            for p in pw.proposals:
                key = p["kind"] + (":" + p["shock"].get("issue", "") if p["kind"] == "movement_spawn" else "")
                if key not in seen:
                    stats["kinds"][key] = stats["kinds"].get(key, 0) + 1; seen.add(key)
            for m in pw.movements:
                stats["movements"].setdefault(m.key, []).append((m.national(pw.E.W), m.radicalism))
            if i == 0:
                stats["canon_seed_proposals"] = [{k: p[k] for k in ("kind", "year", "p", "text")} for p in pw.proposals]
        res[br] = {"n": n, "approval_mean": float(np.mean(stats["approval"])), "approval_p05_p95": [float(np.percentile(stats["approval"], 5)), float(np.percentile(stats["approval"], 95))],
                   "unrest_mean": float(np.mean(stats["unrest"])),
                   "intention_mean": {k: float(np.mean([d.get(k, 0) for d in stats["intention"]])) for k in stats["intention"][0]},
                   "p_by_end_1948": {k: v / n for k, v in sorted(stats["kinds"].items())},
                   "movements": {k: {"support_mean": float(np.mean([a for a, _ in v])), "radicalism_mean": float(np.mean([b for _, b in v]))}
                                 for k, v in stats["movements"].items()},
                   "seed0_proposals": stats.get("canon_seed_proposals", [])}
        print(f"  {br}: approval {res[br]['approval_mean']:.0%}, unrest {res[br]['unrest_mean']:.3f}, p {res[br]['p_by_end_1948']}")
    out["politics"] = res


# ============================================================================================ main
def preview(n_mc: int):
    out = {}
    mr, rows, pop = kickoff_1948(out)
    fis = fiscal_preview(mr, out)
    rng = np.random.default_rng(SEED + 7)
    out["memberships"] = memberships(rng)
    out["cpk_line"] = cpk_line(np.random.default_rng(SEED + 11))
    ond = ond_ratio(1947)
    food48 = float(max(0.0, 0.35 * (1 - ond)))            # A-K5: Mundakan is about 35% of the rice year; output falls ~ rain shortfall
    out["food"] = {"ond_1947_ratio": ond, "mundakan_share": 0.35, "food_shock_1948": food48,
                   "wpi": {p: wpi_ea(p) for p in ("1947-08", "1947-12", "1948-03", "1948-07", "1948-12")}}
    print("macro 1948:", {k: round(v, 4) if isinstance(v, float) else v for k, v in mr.items() if k in ("R", "gdppc_K", "gdppc_I", "growth_real_per_head", "ni_head_rs", "lit")})
    print("fiscal:", {k: round(v, 1) for k, v in fis.items() if isinstance(v, float)})
    print("defence:", {k: {kk: round(vv, 2) if isinstance(vv, float) else vv for kk, vv in v.items()} for k, v in fis["defence"].items()})
    print("memberships:", {k: (round(v["p"], 2), v["success_if_applied"]) for k, v in out["memberships"].items()})
    print("cpk line:", out["cpk_line"]); print("food:", out["food"])
    politics_mc(out["macro"], food48, n_mc, out)
    with Run("kickoff", "1948", SEED, tag="preview", overwrite=True,
             inputs={"mode": "preview", "n_mc": n_mc, "assumptions": "A-K1..A-K10 (periods/y1947_1948.py)", "branches": BRANCHES,
                     "defence": DEFENCE, "memberships": MEMBERSHIPS, "cpk_lines": CPK_LINES}) as run:
        run.save_json("kickoff", {k: v for k, v in out.items() if k not in ("society",)})
        run.save_json("society", out["society"])
        r = out["macro"]["1948"]
        run.summary = (f"Preview for the 1947-48 proposal (not canon). 1948: population 1 Jan 1949 "
                       f"{sum(out['demography']['jan1949'].values()) / 1e6:.2f} M; R {r['R']:.3f}; adult literacy {r['lit']:.1%}; "
                       f"revenue Rs {fis['revenue_rs_lakh']:.0f} lakh; surplus before defence Rs {fis['surplus_before_defence_rs_lakh']:.0f} lakh; "
                       f"CPK line draw: {out['cpk_line']['line']}")
    print(run.summary)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        n = int(sys.argv[sys.argv.index("--mc") + 1]) if "--mc" in sys.argv else 100
        preview(n)
    else:
        print("use --preview [--mc N]  (--canon comes after the user approves the 1947-48 proposal)")
