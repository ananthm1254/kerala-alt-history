"""Period 1858-1867: the Queen's Proclamation (1858) and the adoption sanads; the last dress struggles (the Channar riots
of 1858-59 and Velayudha Panicker's protests in our history); Uthram Thirunal's death (1860) and Ayilyam Thirunal with
Dewan T. Madhava Rao (monopolies and petty taxes abolished, the PWD, debt cleared 1863); the Pattom (1865) and
Jenmi-Kudiyan (1867) proclamations; the Madras Railway in Malabar (1861) and a Kerala line; the coir industry (1859);
the University's first graduates; the Text Book Committee (1867).

Run from sim/:  PYTHONPATH=. python3 periods/y1858_1867.py [--canon]
Assumptions are A-AA* (register in sim/ENGINES.md). Real anchors in research/real-1858-1872.md.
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

SEED = 1858
YEARS = list(range(1858, 1868))
PRIOR = "1848-1857"
START = f"runs/demog-{PRIOR}-s1848/jan1858_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1848/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1848/state_jan1858.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1848/fiscal.csv"
PRIOR_ENG = f"runs/econ-{PRIOR}-s1848/english.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-abolish-1850-accommodate-s1850/grievance.csv"
PRIOR_UNREST = f"runs/unrest-1838-1847-s1839/outbreaks.json"       # the tenure multiplier drawn in 1838
_e = yaml.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
ORD_SHARE = float(_e["ordinary_costs_share"])
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
u = pk.u
P_MIL = params.military()

# A-AA1: dress and roads (user decides; recommended 'free-dress-roads').
#  'real': the 1859 proclamation only lets Nadar women cover the breast unlike the Nair style; here jacket-for-all
#          (1829) already goes further, so nothing changes (dress weight stays 0.25)
#  'free-dress-roads': all dress and ornament restrictions end (1859); public roads open to every caste (1865), temple
#          roads excepted (road_bans weight x0.5); acute savarna blows 0.4 (1859) and 0.4 (1865)
#  'temple-roads': as above, and temple roads too (1865; road_bans removed); acute 0.4 and 0.9, temple trustees 0.5
DRESS = {"real": {"dress": None, "roads": None, "road_w": 1.0, "acute": (0.0, 0.0), "trustees": 0.0},
         "free-dress-roads": {"dress": 1859, "roads": 1865, "road_w": 0.5, "acute": (0.4, 0.4), "trustees": 0.0},
         "temple-roads": {"dress": 1859, "roads": 1865, "road_w": 0.0, "acute": (0.4, 0.9), "trustees": 0.5}}
DRESS_CHOICE = "free-dress-roads"
# A-AA2: land (user decides; recommended 'all-divisions').
#  'travancore': as in our history, Pattom (1865, state tenants become owners) and Jenmi-Kudiyan (1867, fixed dues,
#          no arbitrary eviction) in the Travancore division only
#  'all-divisions': Pattom on state land in every division (1865); Jenmi-Kudiyan in Travancore and Cochin and a Malabar
#          and Canara tenancy regulation (1867: kanam renewal fees fixed, compensation for improvements, eviction only by
#          decree) -> Mappila tenure multiplier x0.75 from 1868; jenmi blow 0.6, Nair landholders 0.3
#  'occupancy': full occupancy rights to every tenant (1867) -> x0.5; jenmi blow 1.2, Nair landholders 0.6
LAND = {"travancore": {"tenure": 1.0, "jenmi": 0.25, "nair": 0.15, "econ": 0.02},
        "all-divisions": {"tenure": 0.75, "jenmi": 0.6, "nair": 0.3, "econ": 0.04},
        "occupancy": {"tenure": 0.5, "jenmi": 1.2, "nair": 0.6, "econ": 0.06}}
LAND_CHOICE = "all-divisions"
# A-AA3: Madhava Rao's fiscal reforms (real, 1860-65): monopolies (pepper 1861, tobacco), petty taxes and cesses
# abolished, salaries raised. Fiscal effect = the measured real 'Madhava Rao step' (bt_fiscal: rho x0.965 from 1865);
# trade freed -> avarna mobility +0.02 from 1862
REFORM_STEP = params.load("fiscal")["reform_step_1865"]
# A-AA3b (review fix): the reforms' cost side: salaries raised by more than half, taken as ordinary costs rising from
# 71.8% to 74% of revenue from 1861 (salaries assumed about a twentieth of ordinary costs before)
ORD_SHARE_1861 = 0.74
# A-AA4: the railway (user decides; recommended 'kerala-line').
#  'madras-only': the Madras Railway runs to Beypore (1861) through Malabar; Kerala gives the land
#  'kerala-line': also a Kerala State Railway from the Madras line at Pattambi to Thrissur and Ernakulam (about 65
#      miles, broad gauge), built 1863-67 for about Rs 1 crore (Rs 20 lakh a year; A-AA4b: Rs 1.5 lakh a mile, an
#      unsourced estimate); it opens in 1868; its revenue effect (+3% in Cochin and Travancore from 1869) and upkeep
#      (Rs 2 lakh a year) are modelled from the 1868 period on; receipts are assumed to cover working expenses
RAIL = {"madras-only": {"rs": 0, "years": ()}, "kerala-line": {"rs": 2000000, "years": tuple(range(1863, 1868))}}
RAIL_CHOICE = "kerala-line"
# A-AA5: schools: Rs 0.07 -> 0.10 a head; grant-in-aid to mission and private schools from 1863 (mission places
# x1.3); avarna places 0.95 -> 1.0, slave castes 0.5 -> 0.8; girls 0.45 -> 0.55; Text Book Committee (1867)
BUDGET = {1858: 0.070, 1867: 0.100}
OPEN = {"avarna": (0.95, 1.0), "bonded": (0.50, 0.80)}
GIRLS = (0.45, 0.55)
SCHOOLS_HURT = 0.10      # the 1858-67 expansion (earlier programmes enter REFORMS)
GRANT_IN_AID = 1863
MISSIONS = {"travancore": {1857: 0.42, 1867: 0.46}, "cochin": {1857: 0.22, 1867: 0.26},
            "malabar": {1857: 0.10, 1867: 0.13}, "canara": {1857: 0.14, 1867: 0.18}}           # A-AA6
PRINT = {1857: 0.30, 1862: 0.34, 1867: 0.40}   # A-AA7: Paschima Tharaka (1865), the textbooks (1867), Gundert's grammar (1859)
PRINT_DIV = {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 0.05}
ECON_INDEX = {"avarna": {1857: 0.23, 1867: 0.28}, "bonded": {1857: 0.09, 1867: 0.11}}   # A-AA8: coir (1859), coffee
# A-Z8: matriculation pool = state English schools (real terms, 1837 prices) + mission English schools at half that
# number. A-AA5b: Madhava Rao's taluk English schools (real: a fee-paying system of English and vernacular schools)
# here from 1862, Rs 40,000 a year; mission share rises to 0.7 with grant-in-aid (1863)
ENGLISH_SCHOOL_RS = 3600 + 20000
TALUK_ENGLISH = (1862, 40000)
PUPIL_COST_1837 = 40.0
AVARNA_OF_LOW = 0.76
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
PHI_BOOST = {1837: 0.02, 1865: 0.02}         # A-AA9: vaccination department (1865, real), Travancore
# A-S11: Uthram Thirunal to Aug 1860; Ayilyam Thirunal (b. 1832) with Madhava Rao, reforming and respected (0.9)
LEGIT = {**{y: 1.0 for y in range(1858, 1861)}, **{y: 0.9 for y in range(1861, 1868)}}
DISTURBANCE_BELOW = 0.03
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}
OUTBREAK_TROOPS = (60, 200)
# A-Z9 standing hurt: reforms to 1837, 1838-47, 1848-57 (emancipation blow 0.8 to jenmis and 0.48 to Nair landholders,
# which superseded the 1843 free-womb blow; the Ernad court 0.5; the 1848-57 schools expansion 0.10)
REFORMS = pk.REFORMS_TO_1837 + [("savarna_conservatives", 0.15, 1839), ("savarna_conservatives", 0.15, 1838),
                                ("jenmis", 0.8, 1851), ("nair_chiefs", 0.48, 1851), ("jenmis", 0.5, 1851),
                                ("savarna_conservatives", 0.10, 1848)]
INST = {"english_school": (1834, 3600), "college": (1836, 15000), "press": (1834, 15000), "observatory": (1836, 20000),
        "hospital": (1836, 15000), "survey": (1832, 25000), "normal_school": (1841, 8000), "district_english": (1843, 20000),
        "museum": (1855, 10000), "university": (1857, 25000), "calicut_college": (1855, 15000),
        "mangalore_college": (1857, 12000), "ernad_court": (1850, 20000), "mappila_schools": (1852, 25000),
        "girls_school": (1864, 6000), "textbooks": (1867, 10000), "vaccination": (1865, 15000), "taluk_english": TALUK_ENGLISH}
EMANCIPATION = {"year": 1850, "bonds": 3000000.0, "plots": 100000.0}      # A-Z1b, paid to 1859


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
    dr, land, rail = DRESS[DRESS_CHOICE], LAND[LAND_CHOICE], RAIL[RAIL_CHOICE]
    rng_soc = np.random.default_rng(18677)
    with Run("clim", "1858-1867", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    up = unrest.fit()
    tm0 = json.load(open(PRIOR_UNREST))["tenure_mult"]
    with Run("unrest", "1858-1867", 1859, tag=LAND_CHOICE, inputs={"tenure_mult": tm0, "ernad_court": 0.7, "land": land,
                                                                  "era_rates": {f"{a}-{b}": r for (a, b), r in up.rates.items()}}) as run:
        outbreaks = []
        for y in YEARS:
            tm = tm0 * 0.7 * (land["tenure"] if y >= 1868 else 1.0)
            for ev in unrest.year_outbreaks(up, y, run.rng, tm):
                ev["troops"] = int(u(run.rng, OUTBREAK_TROOPS))
                outbreaks.append(ev)
        run.save_json("outbreaks", {"tenure_mult": tm0, "events": outbreaks})
        run.summary = (f"rate {unrest.era_rate(up, 1860) * tm0 * 0.7:.2f}/yr (British-era {unrest.era_rate(up, 1860):.2f}); "
                       f"outbreaks: " + (", ".join(f"{e['year']} ({e['participants']} men, {e['victims_killed']} killed)" for e in outbreaks) or "none"))
        print(run.summary)

    sp = params.society()
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    with Run("pol", "1858-1867", 1860, tag=f"{DRESS_CHOICE}-{LAND_CHOICE}", inputs={
            "dress": dr, "land": land, "rail": RAIL_CHOICE, "legit": LEGIT}) as run:
        rows, events = [], []
        for y in YEARS:
            reforms = list(REFORMS)
            if dr["dress"]:
                reforms.append(("savarna_conservatives", dr["acute"][0], dr["dress"] + 1))
            if dr["roads"]:
                reforms += [("savarna_conservatives", dr["acute"][1], dr["roads"] + 1), ("temple_trustees", dr["trustees"], dr["roads"] + 1)]
            reforms += [("jenmis", land["jenmi"], 1868), ("nair_chiefs", land["nair"], 1868)]
            hurt = {"malabar_nobles": 0.35, "canara_chiefs": 0.2, "mappila_tenants": 0.05, "jenmis": 0.2}
            for g, h in pk.standing_hurt(reforms, y).items():
                hurt[g] = hurt.get(g, 0.0) + h
            hurt["savarna_conservatives"] += SCHOOLS_HURT
            acute = {}

            def blow(g, h):
                hurt[g] = hurt.get(g, 0.0) + h; acute[g] = acute.get(g, 0.0) + h
            if y == dr["dress"]:
                blow("savarna_conservatives", dr["acute"][0])
            if y == dr["roads"]:
                blow("savarna_conservatives", dr["acute"][1])
                if dr["trustees"]:
                    blow("temple_trustees", dr["trustees"])
            if y == 1867:                                   # Jenmi-Kudiyan / tenancy: Namboodiri and Nair jenmis
                blow("jenmis", land["jenmi"]); blow("nair_chiefs", land["nair"])   # (Pattom, 1865, costs only the fisc)
            G = society.grievance_step(sp, G, hurt)
            hz = {}
            for g, v in sorted(G.items()):
                h = society.revolt_hazard(sp, v, LEGIT[y], acute.get(g, 0.0))
                hz[g] = h
                if run.rng.random() < h:
                    ev = {"year": y, "group": g, "hazard": h}
                    if h < DISTURBANCE_BELOW:
                        ev["kind"] = "disturbance"
                    else:
                        ev.update(kind="rising", **fight(run.rng, RISING))
                    events.append(ev)
            rows.append({"year": y, **{f"G_{g}": v for g, v in G.items()}, **{f"h_{g}": v for g, v in hz.items()}})
        pol = pd.DataFrame(rows)
        run.save_table("grievance", pol); run.save_json("events", events)
        run.summary = "events: " + (", ".join(f"{e['year']} {e['group']} {e['kind']} (h={e['hazard']:.3f})"
                                              + (f" {'rebels win' if e.get('rebels_win') else 'suppressed'}" if e['kind'] == 'rising' else "")
                                              for e in events) or "none")
        print(run.summary)
        print("peak hazards (with acute blows):", {g: (round(pol[f"h_{g}"].max(), 3), int(pol.year[pol[f"h_{g}"].idxmax()])) for g in G})

    shocks = shk.load(["real"])
    start = json.load(open(START))
    with Run("demog", "1858-1867", SEED, shocks=[s["id"] for s in shocks], inputs={"start": START, "phi_slope": PHI_SLOPE,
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
        run.save_json("jan1868", {k: d.total for k, d in divs.items()})
        run.save_json("jan1868_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1868: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    prev = pd.read_csv(PRIOR_ECON)
    arrears, reserve = float(prev.arrears_rs.iloc[-1]), float(prev.reserve_rs.iloc[-1])
    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": {}, "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    m1825 = economy.capacity_path(1792, [1825], 0.45, 10)[1825]
    for y in YEARS:
        cap["malabar"][y] = 1 - (1 - m1825) * 0.5 ** ((y - 1825) / 5)
    fshocks = [{"id": "madhava-rao-step", "years": {"from": 1865, "to": 1867}, "engine": "fiscal", "target": "rho_mult",
                "value": REFORM_STEP}]
    rows = []
    revs = list(prev.total_rs)
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y])); rk = min(1.0, economy.rice_output_index(can[y]))
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), shocks=fshocks, cpi_window=CPI_WINDOW) * ri}
        for k in ("cochin", "malabar"):
            rev[k] = economy.revenue(pops.loc[y, k], y, params.fiscal(), cap=cap[k][y], shocks=fshocks, cpi_window=CPI_WINDOW) * ri
        rev["canara"] = economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap["canara"][y], shocks=fshocks, cpi_window=CPI_WINDOW) * rk
        total = sum(rev.values())
        pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
        schools = interp(BUDGET, y) * pscale * sum(pops.loc[y, k] for k in rev)
        inst = sum(rs for (sy, rs) in INST.values() if y >= sy)
        k = y - EMANCIPATION["year"]
        if 0 <= k < 10:
            inst += EMANCIPATION["bonds"] / 10 + 0.05 * EMANCIPATION["bonds"] * (10 - k) / 10 + EMANCIPATION["plots"]
        if y >= GRANT_IN_AID:
            inst += 0.15 * schools                               # grants to mission and private schools (A-AA5)
        railway = rail["rs"] if y in rail["years"] else 0.0
        if y >= TALUK_ENGLISH[0]:          # review fix: the taluk schools' cost is set in 1837 prices, like the pupil count
            inst += TALUK_ENGLISH[1] * (economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1837, CPI_WINDOW) - 1)
        works = 0.01 * total + 160000 + inst
        ords = ORD_SHARE_1861 if y >= 1861 else ORD_SHARE
        available = total - ords * total - schools - works - railway
        paid = min(SUB_FIXED + arrears, max(available, 0.0) + reserve); arrears = SUB_FIXED + arrears - paid   # the reserve pays first
        surplus = available - paid
        revs.append(total)
        reserve, works_extra = pk.capped_reserve(reserve, surplus, revs)
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": SUB_FIXED,
                     "schools_rs": schools, "institutions_rs": inst, "railway_rs": railway, "arrears_rs": arrears,
                     "surplus_rs": surplus, "public_works_rs": works_extra, "reserve_rs": reserve})
    fr = pd.DataFrame(rows)
    eng = []
    pipeline = {int(r.year) + 4: r.matriculates * 0.25 for r in pd.read_csv(PRIOR_ENG).itertuples()}
    for y in YEARS:
        state = (ENGLISH_SCHOOL_RS + (TALUK_ENGLISH[1] if y >= TALUK_ENGLISH[0] else 0)) / PUPIL_COST_1837
        pupils = state * (1 + (0.7 if y >= GRANT_IN_AID else 0.5))
        matric = pupils / 6 * 0.4
        pipeline[y + 4] = matric * 0.25
        eng.append({"year": y, "english_pupils": pupils, "matriculates": matric, "graduates": pipeline.get(y, 0.0)})
    with Run("econ", "1858-1867", SEED, inputs={"rail": rail, "land": LAND_CHOICE, "budget": BUDGET, "reform_step": REFORM_STEP,
                                                "reserve_rule": "A-Y9", "english": "A-Z8"}) as run:
        run.save_table("fiscal", fr)
        run.save_table("english", pd.DataFrame(eng))
        run.summary = (f"revenue 1858 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1867 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"schools 1867 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; institutions Rs {fr.institutions_rs.iloc[-1]/1e5:.2f} lakh; "
                       f"railway Rs {fr.railway_rs.sum()/1e5:.0f} lakh; works from the reserve Rs {fr.public_works_rs.sum()/1e5:.0f} lakh; "
                       f"reserve end-1867 Rs {reserve/1e5:.0f} lakh; graduates 1858-67 {sum(e['graduates'] for e in eng):.0f}")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(1).to_string())

    st = pk.load_state(PRIOR_SOC)
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        t = (y - 1858) / 9
        op_av = OPEN["avarna"][0] + t * (OPEN["avarna"][1] - OPEN["avarna"][0])
        op_bd = OPEN["bonded"][0] + t * (OPEN["bonded"][1] - OPEN["bonded"][0])
        for d in st["in_force"]:
            pa = st["partial"].setdefault(d, {})
            pa["school_exclusion"] = 1 - (AVARNA_OF_LOW * op_av + (1 - AVARNA_OF_LOW) * op_bd)
            if dr["roads"] and y >= dr["roads"]:
                pa["road_bans"] = dr["road_w"]
        policy = {}
        for d in g:
            ab = []
            if y == dr["dress"]:
                ab.append("dress_codes")
            if dr["roads"] and y == dr["roads"] and dr["road_w"] == 0.0:
                ab.append("road_bans")
            mis = interp(MISSIONS[d], y)
            gia = 1.3 if y >= GRANT_IN_AID else 1.0          # review fix: grant-in-aid adds school places, not presence
            pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
            econ = {s: interp(ECON_INDEX[s], y) for s in ECON_INDEX}
            if y >= 1862:
                econ["avarna"] += 0.02                                    # A-AA3: monopolies abolished, trade freed
            if y >= 1865:
                econ["avarna"] += land["econ"]                            # A-AA2: Pattom / tenancy
            w_mult = {"muslim": 1.8} if d == "malabar" else {}
            policy[d] = {"abolish": ab, "econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1 * gia,
                         "print_reach": interp(PRINT, y) * PRINT_DIV[d], "state_rs": interp(BUDGET, y) * pscale * sum(g[d].values()),
                         "open": {"avarna": op_av, "bonded": op_bd}, "girls": GIRLS[0] + t * (GIRLS[1] - GIRLS[0]), "w_mult": w_mult}
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        for d in st["partial"]:                       # drop partial weights of disabilities no longer in force
            st["partial"][d] = {k: v for k, v in st["partial"][d].items() if k in st["in_force"][d]}
        srows += r; sev += e
    sdf = pd.DataFrame(srows)
    with Run("soc", "1858-1867", SEED, inputs={"rng_seed": 18677, "dress": DRESS_CHOICE, "land": LAND_CHOICE, "budget": BUDGET,
                                               "open": OPEN, "girls": GIRLS, "missions": MISSIONS, "print": PRINT, "econ": ECON_INDEX}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1868.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1867 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; avarna men (Trav) {last.loc['travancore', 'lit_m_avarna']:.1%}; bonded men {last.loc['travancore', 'lit_m_bonded']:.1%}; "
                       f"Muslim men (Malabar) {last.loc['malabar', 'lit_m_muslim']:.1%}; "
                       f"disabilities {last.disabilities.round(2).to_dict()}; salience {last.salience.round(2).to_dict()}; "
                       f"identity {last.identity.round(3).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
