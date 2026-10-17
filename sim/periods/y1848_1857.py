"""Period 1848-1857: Uthram Thirunal's reign; the end of agrestic slavery; the Mappila question in south Malabar
(in our history: Manjeri 1849, Kulathur 1851, Mattannur 1852, Fazl Thangal's deportation 1852, the 1854 Outrages
Act, Conolly's murder 1855); Wood's Despatch (1854) and a university (Madras 1857 in our history); the first
newspapers and Gundert's grammar; Vaikundar's death (1851); the price slump of 1848-55 and the rise from 1856; 1857.

Run from sim/:  PYTHONPATH=. python3 periods/y1848_1857.py [--canon]
Assumptions are A-Z* (register in sim/ENGINES.md). Real anchors in research/real-1838-1857.md.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
import yaml

from kerala_sim import params, shocks as shk
from kerala_sim import periodkit as pk
from kerala_sim.engines import climate, demography, economy, military, society, unrest
from kerala_sim.runlog import Run

SEED = 1848
YEARS = list(range(1848, 1858))
PRIOR = "1838-1847"
START = f"runs/demog-{PRIOR}-s1838/jan1848_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1838/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1838/state_jan1848.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1838/fiscal.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-grow-free-womb-tolerate-s1840/grievance.csv"
PRIOR_UNREST = f"runs/unrest-{PRIOR}-s1839/outbreaks.json"
_e = yaml.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
ORD_SHARE = float(_e["ordinary_costs_share"])
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
u = pk.u
P_MIL = params.military()

# A-Z1: the end of slavery (user decides; recommended 'abolish-1850'). Remaining 'slavery' weight after the year;
# jenmi grievance (acute that year, standing after); economic-mobility gain for the bonded strata
# The acute blow is larger the earlier abolition comes (more adults still bound under the 1843 free-womb law): 0.8 in
# 1850, 0.6 in 1855. Abolition supersedes the free-womb law, whose standing hurt stops from the abolition year.
# A-Z1b (review fix): compensation = ten-year bonds at Rs 5 a slave still bound (about 600,000 across the divisions,
# from the slave-caste shares; Travancore counted 164,864 slaves in 1836) = Rs 30 lakh, paid Rs 3 lakh a year with 5%
# interest on the balance; house-plots Rs 1 lakh a year for ten years. 'real-date' (1855) pays nothing, as in our history
SLAVERY = {
    "real-date": {"year": 1855, "acute": 0.6, "econ_gain": 0.02, "bonds": 0.0, "plots": 0.0},
    "abolish-1850": {"year": 1850, "acute": 0.8, "econ_gain": 0.05, "bonds": 3000000.0, "plots": 100000.0},
    "wait": {"year": None, "acute": 0.0, "econ_gain": 0.0, "bonds": 0.0, "plots": 0.0},
}
SLAVERY_CHOICE = "abolish-1850"
# A-Z2: a university (user decides; recommended 'kerala-1857')
UNIVERSITY = {
    "madras": {"year": None, "rs": 0, "colleges": {}},                     # affiliate to the University of Madras (1857)
    "kerala-1857": {"year": 1857, "rs": 25000, "colleges": {"calicut": (1855, 15000), "mangalore": (1857, 12000)}},
    "teaching-1852": {"year": 1852, "rs": 60000, "colleges": {"calicut": (1852, 20000), "mangalore": (1853, 15000)}},
}
UNIVERSITY_CHOICE = "kerala-1857"
# A-Z3: Mappila policy (user decides; recommended 'accommodate')
#  'repress' (the British line): an outrages act with collective fines (1854), Fazl Thangal deported (1852):
#      tenure multiplier unchanged; Mappila tenants' grievance acute 0.5 in 1852, +0.1 a year after
#  'accommodate': a rent and eviction court for Ernad and Valluvanad (1850) -> tenure multiplier x0.7 from 1851;
#      Mappila schools teaching Malayalam in Arabic script (1852) -> Muslim take-up of state places x1.8 in Malabar;
#      the Thangal kept as an adviser on the qazis; jenmis' grievance acute 0.5 in 1850, standing after (A-Z9)
MAPPILA = "accommodate"
# A-Z4: schools programme (continuing 'grow'): Rs a head (1817 prices), open shares, girls' access
BUDGET = {1848: 0.050, 1857: 0.070}
OPEN = {"avarna": (0.85, 0.95), "bonded": (0.25, 0.50)}
GIRLS = (0.36, 0.45)
SCHOOLS_HURT = 0.10      # the new expansion of 1848-57 (the 1838 programme enters REFORMS as a standing hurt)
MISSIONS = {"travancore": {1847: 0.38, 1857: 0.42}, "cochin": {1847: 0.18, 1857: 0.22},
            "malabar": {1847: 0.06, 1857: 0.10}, "canara": {1847: 0.10, 1857: 0.14}}           # A-Z5
PRINT = {1847: 0.20, 1848: 0.22, 1852: 0.25, 1857: 0.30}   # A-Z6: Jnananikshepam (1848), Paschimodayam, the gazette, Gundert
PRINT_DIV = {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 0.05}
ECON_INDEX = {"avarna": {1847: 0.19, 1857: 0.23}, "bonded": {1847: 0.03, 1857: 0.04}}   # A-Z7 (+ abolition gain)
# A-Z8: English schools and colleges -> matriculates and graduates (a bookkeeping model, not calibrated):
# English pupils = English spending / Rs 40 a pupil (1837 prices); 1/6 sit the matriculation each year from 1857
# and 40% pass; 25% of matriculates graduate 4 years on
# A-Z8 (review fix): the matriculation pool is the English schools only (the 1834 school and the four 1843 district
# schools, held in real terms) plus mission English schools at half the state's number; colleges take matriculates
ENGLISH_SCHOOL_RS = 3600 + 20000
MISSION_ENGLISH_SHARE = 0.5
PUPIL_COST_1837 = 40.0
RESERVE_RULE = "cap-works"
AVARNA_OF_LOW = 0.76
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
PHI_BOOST = {1837: 0.02}
# A-S11: Uthram Thirunal, an adult king, devout, less popular than his brother: 1.0 (1847 was 1.1 for Madras's cold
# recognition, settled by 1848). A-Z3b (review fix): keeping Sayyid Fazl brings Madras and the Resident down on the
# court in 1852-54 (legitimacy 1.05) under 'accommodate'
LEGIT = {y: 1.0 for y in YEARS}
# A-Z10: 1857 (user decides; recommended 'contingent'). 'quiet': stay quiet under the treaty; 'contingent': a Kerala
# contingent of about 2,000 garrisons Madras posts in 1857-58 to free Company troops (Rs 5 lakh)
MUTINY = "contingent"
DISTURBANCE_BELOW = 0.03
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}
OUTBREAK_TROOPS = (60, 200)
# A-Z9: standing hurt of reforms in force (0.3 x first blow, 15-year half-life): to 1837, plus 1838-47 (Vaikundar
# tolerated, the 'grow' schools programme, the Free Birth Proclamation's blow to jenmis and Nair landholders)
REFORMS = pk.REFORMS_TO_1837 + [("savarna_conservatives", 0.15, 1839), ("savarna_conservatives", 0.15, 1838),
                                ("jenmis", 0.5, 1844), ("nair_chiefs", 0.3, 1844)]
INST = {"english_school": (1834, 3600), "college": (1836, 15000), "press": (1834, 15000), "observatory": (1836, 20000),
        "hospital": (1836, 15000), "survey": (1832, 25000), "normal_school": (1841, 8000), "district_english": (1843, 20000),
        "museum": (1855, 10000)}                                   # (R) museum committee 1855, zoo 1857


def interp(path, y):
    xs = sorted(path); return float(np.interp(y, xs, [path[x] for x in xs]))


def phi(div, y):
    s, k = PHI_SLOPE[div]
    return max(0.0, (y - s) * k) + (sum(v for yy, v in PHI_BOOST.items() if y >= yy) if div == "travancore" else 0.0)


def fight(rng, cfg):
    reb = {k: u(rng, v) for k, v in cfg["rebels"].items()}
    co = {k: u(rng, v) for k, v in cfg["company"].items()}; co["irregular"] = 0.0
    r = military.resolve({**reb, "mods": 1.0}, {**co, "fortified": False}, P_MIL, rng, 0.5)
    return {"rebels_win": r["a_won"], "p_rebels": r["p_a"], "rebel_cas": r["casualties_a"], "company_cas": r["casualties_b"],
            "rebels": sum(reb.values()), "rebel_force": reb, "government_force": co}


def main(canon: bool):
    if not canon:
        print("use --canon"); return
    if MAPPILA == "accommodate":
        for y in (1852, 1853, 1854):
            LEGIT[y] = 1.05
    sl = SLAVERY[SLAVERY_CHOICE]
    uni = UNIVERSITY[UNIVERSITY_CHOICE]
    rng_soc = np.random.default_rng(18577)
    with Run("clim", "1848-1857", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    up = unrest.fit()
    tm0 = json.load(open(PRIOR_UNREST))["tenure_mult"]          # drawn once in 1838 and carried (A-Y4)
    with Run("unrest", "1848-1857", 1849, tag=MAPPILA, inputs={"tenure_mult": tm0, "mappila_policy": MAPPILA,
                                                               "era_rates": {f"{a}-{b}": r for (a, b), r in up.rates.items()}}) as run:
        outbreaks = []
        for y in YEARS:
            tm = tm0 * (0.7 if MAPPILA == "accommodate" and y >= 1851 else 1.0)
            for ev in unrest.year_outbreaks(up, y, run.rng, tm):
                ev["troops"] = int(u(run.rng, OUTBREAK_TROOPS))
                outbreaks.append(ev)
        run.save_json("outbreaks", {"tenure_mult": tm0, "events": outbreaks})
        run.summary = (f"tenure_mult {tm0:.2f} (x0.7 from 1851 if accommodate); British-era rate {unrest.era_rate(up, 1850):.2f}/yr; "
                       f"outbreaks: " + (", ".join(f"{e['year']} ({e['participants']} men, {e['victims_killed']} killed)" for e in outbreaks) or "none"))
        print(run.summary)

    sp = params.society()
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    with Run("pol", "1848-1857", 1850, tag=f"{SLAVERY_CHOICE}-{MAPPILA}", inputs={
            "slavery": sl, "mappila": MAPPILA, "university": UNIVERSITY_CHOICE, "legit": LEGIT}) as run:
        rows, events = [], []
        for y in YEARS:
            reforms = [r for r in REFORMS if not (sl["year"] and y >= sl["year"] and r[2] == 1844)]   # free-womb superseded
            reforms += ([("jenmis", sl["acute"], sl["year"] + 1), ("nair_chiefs", 0.6 * sl["acute"], sl["year"] + 1)]
                        if sl["year"] else [])
            if MAPPILA == "accommodate":
                reforms.append(("jenmis", 0.5, 1851))               # the Ernad rent and eviction court (1850)
            hurt = {"malabar_nobles": 0.35, "canara_chiefs": 0.2, "mappila_tenants": 0.1, "jenmis": 0.2}
            for g, h in pk.standing_hurt(reforms, y).items():
                hurt[g] = hurt.get(g, 0.0) + h
            hurt["savarna_conservatives"] += SCHOOLS_HURT
            acute = {}
            if sl["year"] and y == sl["year"]:
                hurt["jenmis"] += sl["acute"]; acute["jenmis"] = sl["acute"]
                hurt["nair_chiefs"] += 0.6 * sl["acute"]; acute["nair_chiefs"] = 0.6 * sl["acute"]
            if MAPPILA == "accommodate" and y == 1850:
                hurt["jenmis"] += 0.5; acute["jenmis"] = acute.get("jenmis", 0.0) + 0.5
            if MAPPILA == "accommodate" and y >= 1850:
                hurt["mappila_tenants"] = 0.05
            if MAPPILA == "repress":
                if y == 1852:
                    hurt["mappila_tenants"] += 0.5; acute["mappila_tenants"] = 0.5
                if y > 1852:
                    hurt["mappila_tenants"] += 0.1
            G = society.grievance_step(sp, G, hurt)
            for g, v in sorted(G.items()):
                h = society.revolt_hazard(sp, v, LEGIT[y], acute.get(g, 0.0))
                if run.rng.random() < h:
                    ev = {"year": y, "group": g, "hazard": h}
                    if h < DISTURBANCE_BELOW:
                        ev["kind"] = "disturbance"
                    else:
                        ev.update(kind="rising", **fight(run.rng, RISING))
                    events.append(ev)
            rows.append({"year": y, **{f"G_{g}": v for g, v in G.items()}})
        pol = pd.DataFrame(rows)
        run.save_table("grievance", pol); run.save_json("events", events)
        run.summary = "events: " + (", ".join(f"{e['year']} {e['group']} {e['kind']} (h={e['hazard']:.3f})"
                                              + (f" {'rebels win' if e.get('rebels_win') else 'suppressed'}" if e['kind'] == 'rising' else "")
                                              for e in events) or "none")
        print(run.summary)
        print("peak hazards:", {g: round(max(society.revolt_hazard(sp, r[f"G_{g}"], LEGIT[int(r['year'])]) for _, r in pol.iterrows()), 3)
                                for g in G})

    shocks = shk.load(["real"])
    start = json.load(open(START))
    with Run("demog", "1848-1857", SEED, shocks=[s["id"] for s in shocks], inputs={"start": START, "phi_slope": PHI_SLOPE,
                                                                                  "phi_boost": PHI_BOOST}) as run:
        dp = params.demography()
        divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
        rows = []
        pp = {d: (lambda y, d=d: phi(d, y)) for d in divs}
        dead = {}
        for e in events:
            if e.get("kind") == "rising":
                div = "canara" if e["group"] in ("canara_ryots", "canara_chiefs") else (
                    "malabar" if e["group"] in ("jenmis", "malabar_nobles", "mappila_tenants") else "travancore")
                dead[(e["year"], div)] = dead.get((e["year"], div), 0.0) + 0.45 * e["rebel_cas"]
        for e in outbreaks:
            dead[(e["year"], "malabar")] = dead.get((e["year"], "malabar"), 0.0) + (e["rebels_killed"] or 0) + (e["victims_killed"] or 0)
        for y in YEARS:
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + pk.food_shocks(y, anom, can), phi_path=pp))
            for (yy, k), n in sorted(dead.items()):
                if yy == y:
                    d = divs[k]; tot = d.total
                    for g in demography.GROUPS:
                        d.pop[g] -= n * d.pop[g] / tot
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1858", {k: d.total for k, d in divs.items()})
        run.save_json("jan1858_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1858: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    prev = pd.read_csv(PRIOR_ECON)
    arrears, reserve = float(prev.arrears_rs.iloc[-1]), float(prev.reserve_rs.iloc[-1])
    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": {}, "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    m1825 = economy.capacity_path(1792, [1825], 0.45, 10)[1825]
    for y in YEARS:
        cap["malabar"][y] = 1 - (1 - m1825) * 0.5 ** ((y - 1825) / 5)
    rows = []
    revs = list(prev.total_rs)
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y])); rk = min(1.0, economy.rice_output_index(can[y]))
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), cpi_window=CPI_WINDOW) * ri}
        for k in ("cochin", "malabar"):
            rev[k] = economy.revenue(pops.loc[y, k], y, params.fiscal(), cap=cap[k][y], cpi_window=CPI_WINDOW) * ri
        rev["canara"] = economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap["canara"][y], cpi_window=CPI_WINDOW) * rk
        total = sum(rev.values())
        pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
        schools = interp(BUDGET, y) * pscale * sum(pops.loc[y, k] for k in rev)
        inst = sum(rs for (sy, rs) in INST.values() if y >= sy)
        if uni["year"] and y >= uni["year"]:
            inst += uni["rs"]
        inst += sum(rs for (sy, rs) in uni["colleges"].values() if y >= sy)
        if MAPPILA == "accommodate":
            inst += (20000 if y >= 1850 else 0) + (25000 if y >= 1852 else 0)       # the Ernad court; Mappila schools
        if sl["year"] and sl["year"] <= y < sl["year"] + 10:
            k = y - sl["year"]
            inst += sl["bonds"] / 10 + 0.05 * sl["bonds"] * (10 - k) / 10 + sl["plots"]   # A-Z1b
        if MUTINY == "contingent" and y == 1857:
            inst += 500000
        works = 0.01 * total + 160000 + inst
        available = total - ORD_SHARE * total - schools - works
        paid = min(SUB_FIXED + arrears, max(available, 0.0) + reserve); arrears = SUB_FIXED + arrears - paid
        surplus = available - paid
        revs.append(total)
        reserve, works_extra = pk.capped_reserve(reserve, surplus, revs)   # A-Y9
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": SUB_FIXED,
                     "schools_rs": schools, "institutions_rs": inst, "arrears_rs": arrears, "surplus_rs": surplus,
                     "public_works_rs": works_extra, "reserve_rs": reserve})
    fr = pd.DataFrame(rows)
    # A-Z8: English schools, matriculates, graduates
    eng = []
    grads_pipeline = {}
    for y in YEARS:
        pscale37 = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1837, CPI_WINDOW)
        pupils = ENGLISH_SCHOOL_RS / PUPIL_COST_1837 * (1 + MISSION_ENGLISH_SHARE)      # real terms: the CPI cancels
        matric = pupils / 6 * 0.4 if (uni["year"] and y >= uni["year"]) or (not uni["year"] and y >= 1857) else 0.0
        grads_pipeline[y + 4] = matric * 0.25
        eng.append({"year": y, "english_pupils": pupils, "matriculates": matric, "graduates": grads_pipeline.get(y, 0.0)})
    with Run("econ", "1848-1857", SEED, inputs={"mutiny": MUTINY, "slavery": sl, "university": uni, "mappila": MAPPILA, "budget": BUDGET,
                                                "reserve_rule": RESERVE_RULE, "english": "A-Z8"}) as run:
        run.save_table("fiscal", fr)
        run.save_table("english", pd.DataFrame(eng))
        run.summary = (f"revenue 1848 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1857 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh (min {fr.total_rs.min()/1e5:.1f}); "
                       f"schools 1857 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; institutions Rs {fr.institutions_rs.iloc[-1]/1e5:.2f} lakh; "
                       f"public works from the reserve Rs {fr.public_works_rs.sum()/1e5:.0f} lakh; reserve end-1857 Rs {reserve/1e5:.0f} lakh; "
                       f"English pupils 1857 {eng[-1]['english_pupils']:.0f}, matriculates 1857 {eng[-1]['matriculates']:.0f}")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(2).to_string())

    st = pk.load_state(PRIOR_SOC)
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        t = (y - 1848) / 9
        op_av = OPEN["avarna"][0] + t * (OPEN["avarna"][1] - OPEN["avarna"][0])
        op_bd = OPEN["bonded"][0] + t * (OPEN["bonded"][1] - OPEN["bonded"][0])
        for d in st["in_force"]:
            pa = st["partial"].setdefault(d, {})
            pa["school_exclusion"] = 1 - (AVARNA_OF_LOW * op_av + (1 - AVARNA_OF_LOW) * op_bd)
            pa["slavery"] = 0.45 - 0.15 * min(1.0, (y - 1843) / 15)      # the 1843 free-womb law still working (A-Y2)
        policy = {}
        for d in g:
            if sl["year"] and y == sl["year"] and "slavery" in st["in_force"][d]:
                policy.setdefault(d, {})["abolish"] = ["slavery"]
            mis = interp(MISSIONS[d], y)
            pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
            econ = {s: interp(ECON_INDEX[s], y) for s in ECON_INDEX}
            if sl["year"] and y >= sl["year"]:
                econ["bonded"] += sl["econ_gain"]
            w_mult = {"muslim": 1.8} if (MAPPILA == "accommodate" and d == "malabar" and y >= 1852) else {}
            policy.setdefault(d, {}).update({
                "econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1,
                "print_reach": interp(PRINT, y) * PRINT_DIV[d], "state_rs": interp(BUDGET, y) * pscale * sum(g[d].values()),
                "open": {"avarna": op_av, "bonded": op_bd}, "girls": GIRLS[0] + t * (GIRLS[1] - GIRLS[0]), "w_mult": w_mult})
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        srows += r; sev += e
    sdf = pd.DataFrame(srows)
    with Run("soc", "1848-1857", SEED, inputs={"rng_seed": 18577, "slavery": SLAVERY_CHOICE, "mappila": MAPPILA, "budget": BUDGET,
                                               "open": OPEN, "girls": GIRLS, "missions": MISSIONS, "print": PRINT, "econ": ECON_INDEX}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1858.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1857 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; avarna men (Trav) {last.loc['travancore', 'lit_m_avarna']:.1%}; bonded men {last.loc['travancore', 'lit_m_bonded']:.1%}; "
                       f"Muslim men (Malabar) {last.loc['malabar', 'lit_m_muslim']:.1%}; "
                       f"disabilities {last.disabilities.round(2).to_dict()}; salience {last.salience.round(2).to_dict()}; "
                       f"identity {last.identity.round(3).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
