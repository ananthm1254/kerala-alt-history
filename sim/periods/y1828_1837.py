"""Period 1828-1837: Swathi Thirunal's majority (1829) and reign; the dress settlement (1829); the Swathi Thirunal
programme (English school, college, press, observatory, hospital, census, code); the schools push; the CMS-Syrian break
(1836); Vaikundar (1833); Canara's cash assessments and the Amara Sullia rising (1837); the first Mappila outbreak risk.

Run from sim/:  PYTHONPATH=. python3 periods/y1828_1837.py [--canon]
Assumptions are A-X* (register in sim/ENGINES.md). Real anchors in research/real-1818-1837.md.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
import yaml

from kerala_sim import params, shocks as shk
from kerala_sim import periodkit as pk
from kerala_sim.engines import climate, demography, economy, military, society
from kerala_sim.runlog import Run

SEED = 1828
YEARS = list(range(1828, 1838))
PRIOR = "1818-1827"
START = f"runs/demog-{PRIOR}-s1818/jan1828_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1818/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1818/state_jan1828.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1818/fiscal.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-grow-s1822/grievance.csv"
_e = yaml.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
ORD_SHARE = float(_e["ordinary_costs_share"])
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
u = pk.u
P_MIL = params.military()

# A-X1: the programme (user decides; recommended 'expanded')
PROGRAMMES = {
    "real": {"budget": {1828: 0.020, 1837: 0.020}, "college": None, "press": 1838, "english_school": 1834,
             "hurt": {"savarna_conservatives": 0.0, "temple_trustees": 0.0}, "rs": {},
             "open": {"avarna": (0.50, 0.50), "bonded": (0.0, 0.0)}, "girls": (0.18, 0.18),
             "print": {1827: 0.05, 1829: 0.07, 1837: 0.08}},
    "expanded": {"budget": {1828: 0.020, 1830: 0.022, 1837: 0.035}, "college": 1836, "press": 1834, "english_school": 1834,
                 "hurt": {"savarna_conservatives": 0.25, "temple_trustees": 0.1},
                 "rs": {"college": 15000, "press": 15000, "observatory": 20000, "hospital": 15000, "survey": 25000},
                 "open": {"avarna": (0.50, 0.70), "bonded": (0.0, 0.10)}, "girls": (0.18, 0.28),
                 "print": {1827: 0.05, 1829: 0.07, 1834: 0.09, 1837: 0.13}},
    "bold": {"budget": {1828: 0.025, 1837: 0.06}, "college": 1834, "press": 1832, "english_school": 1832,
             "hurt": {"savarna_conservatives": 0.8, "temple_trustees": 0.4, "jenmis": 0.6},
             "rs": {"college": 25000, "press": 20000, "observatory": 20000, "hospital": 30000, "survey": 40000},
                 "open": {"avarna": (0.6, 1.0), "bonded": (0.0, 0.4)}, "girls": (0.2, 0.4),
                 "print": {1827: 0.05, 1829: 0.07, 1832: 0.09, 1837: 0.16}},
}
PROGRAMME = "expanded"
OPEN = PROGRAMMES[PROGRAMME]["open"]       # review fix: tied to the programme (bonded = children of the state's own slaves, 1835)
GIRLS = PROGRAMMES[PROGRAMME]["girls"]
# A-X2: the dress settlement of 1829 (user decides; recommended 'jacket-for-all')
DRESS = {"real": 0.5, "jacket-for-all": 0.25, "full": 0.0}   # remaining weight of the dress-code disability
DRESS_CHOICE = "jacket-for-all"
DRESS_HURT = {"real": 0.1, "jacket-for-all": 0.35, "full": 0.8}   # acute grievance to savarna conservatives in 1829
# A-X3: Canara: cash assessments as prices fall 1831-33 (real: the koota assemblies 1830-32 and the 1837 rising were
# against the Company's cash demands). Grievance of Canara ryots 0.5/yr 1830-33 unless relief (recommended) halves it.
CANARA_RELIEF = True
# A-X4: the Amara Sullia rising (real, April 1837): Coorg and Sullia rebels, angry at the Company's 1834 annexation of
# Coorg and at cash revenue, may enter Kerala's Canara. P(it reaches Kerala) = 0.3 + 0.5 x min(1, Canara ryots' grievance)
SULLIA = {"rebels": {"regular": (0, 300), "irregular": (2000, 6000)},
          "company": {"regular_european": (500, 1200), "regular": (1000, 2500)}}
# A-X5: Mappila outbreak (E12): hazard from the 'mappila_tenants' grievance (society engine), fought if it occurs
# A-X6: missions (presence): LMS/CMS; Basel Mission at Mangalore from Oct 1834 and Calicut
MISSIONS = {"travancore": {1828: 0.25, 1837: 0.32}, "cochin": {1828: 0.10, 1837: 0.15},
            "malabar": {1828: 0.01, 1837: 0.01}, "canara": {1828: 0.01, 1834: 0.01, 1837: 0.06}}   # Basel at Tellicherry only 1839
PRINT = PROGRAMMES[PROGRAMME]["print"]     # A-X7: Malayalam NT 1829; state press 1834 (gazette, books)
PRINT_DIV = {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 0.05}   # Canara reads Tulu, Kannada, Konkani
# A-X10: the reserve rule (user decides; recommended 'cap-works'): reserve capped at one year's revenue; the excess goes
# to canals, roads and irrigation. 'idle' keeps everything; 'loan' lends the excess to the Company at 5%.
RESERVE_RULE = "cap-works"
PZ_MORT = {75: 0.10, 80: 0.15}        # review fix: age-specific yearly mortality (75-79, 80+), was 5% (A-W9b)
SULLIA_KERALA_SHARE = 0.5             # half of the Sullia rebels' dead were Coorg men, not Canara people

AVARNA_OF_LOW = 0.76
ECON_INDEX = {"avarna": 0.16, "bonded": 0.02}
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
PHI_BOOST = {1837: 0.02}                                     # A-X8: Trivandrum hospital (1836/37): +0.02 from 1837 (Travancore)
LEGIT = {1828: 1.25, 1829: 1.25, **{y: 0.8 for y in range(1830, 1838)}}  # A-S11: regency until April 1829 (the dress
                                                     # proclamation, commonly dated Feb 1829, falls under it); then a popular adult king
STANDING = 0.3
DISTURBANCE_BELOW = 0.03
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}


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
    prog = PROGRAMMES[PROGRAMME]
    rng_soc = np.random.default_rng(18377)
    with Run("clim", "1828-1837", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    # politics first (events can kill)
    sp = params.society()
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    with Run("pol", "1828-1837", 1830, tag=f"{PROGRAMME}-{DRESS_CHOICE}", inputs={
            "programme": prog, "dress": DRESS_CHOICE, "canara_relief": CANARA_RELIEF, "legit": LEGIT, "sullia": SULLIA}) as run:
        rows, events = [], []
        pz_alive = bool(pol0.get("pazhassi_alive", True))
        for y in YEARS:
            hurt = {"malabar_nobles": 0.35, "jenmis": 0.2 + STANDING * (0.3 + 0.4), "canara_chiefs": 0.2,
                    "temple_trustees": STANDING * (0.8 + 0.3), "nair_chiefs": STANDING * 0.2, "officials": STANDING * 0.2,
                    "savarna_conservatives": STANDING * (0.6 + 0.2 + 0.1), "mappila_tenants": 0.1}
            acute = {}
            if y >= 1830:
                for g, h in prog["hurt"].items():
                    hurt[g] = hurt.get(g, 0.0) + h
            if y == 1829:
                hurt["savarna_conservatives"] += DRESS_HURT[DRESS_CHOICE]; acute["savarna_conservatives"] = DRESS_HURT[DRESS_CHOICE]
            if 1830 <= y <= 1833:
                hurt["canara_ryots"] = 0.5 * (0.5 if CANARA_RELIEF else 1.0)
            if OPEN["bonded"][1] > 0 and y == 1835:          # children of the state's own slaves admitted (A-X9)
                hurt["savarna_conservatives"] += 0.4; acute["savarna_conservatives"] = acute.get("savarna_conservatives", 0) + 0.4
            if prog["college"] and y == prog["college"]:    # the college (Ezhava and Christian students alongside Brahmins)
                hurt["savarna_conservatives"] += 0.1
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
            if y == 1837:                                   # Amara Sullia (real April 1837 in Company territory)
                p_reach = 0.3 + 0.5 * min(1.0, G.get("canara_ryots", 0.0))
                reach = bool(run.rng.random() < p_reach)
                ev = {"year": 1837, "group": "amara_sullia", "p_reach": p_reach, "kind": "rising" if reach else "Coorg only"}
                if reach:
                    ev.update(**fight(run.rng, SULLIA))
                events.append(ev)
            age = y - 1753
            if pz_alive and run.rng.random() < (PZ_MORT[80] if age >= 80 else PZ_MORT[75]):
                pz_alive = False
                events.append({"year": y, "group": "pazhassi", "kind": "death",
                               "effect": "dies in old age; the Kottayam house's heir succeeds as karyakkar"})
            rows.append({"year": y, **{f"G_{g}": v for g, v in G.items()}, "pazhassi_alive": pz_alive})
        pol = pd.DataFrame(rows)
        run.save_table("grievance", pol); run.save_json("events", events)
        run.summary = "events: " + (", ".join(f"{e['year']} {e['group']} {e['kind']}" + (f" (h={e['hazard']:.3f})" if 'hazard' in e else (f" (P reach={e['p_reach']:.2f})" if 'p_reach' in e else ""))
                                              + (f" {'rebels win' if e.get('rebels_win') else 'suppressed'}" if e['kind'] == 'rising' else "")
                                              for e in events) or "none")
        print(run.summary)

    shocks = shk.load(["real"])
    start = json.load(open(START))
    with Run("demog", "1828-1837", SEED, shocks=[s["id"] for s in shocks], inputs={"start": START, "phi_slope": PHI_SLOPE,
                                                                                  "phi_boost": PHI_BOOST}) as run:
        dp = params.demography()
        divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
        rows = []
        pp = {d: (lambda y, d=d: phi(d, y)) for d in divs}
        dead = {}
        for e in events:
            if e.get("kind") == "rising":
                div = "canara" if e["group"] in ("canara_ryots", "canara_chiefs", "amara_sullia") else (
                    "malabar" if e["group"] in ("jenmis", "malabar_nobles", "mappila_tenants") else "travancore")
                dead[(e["year"], div)] = dead.get((e["year"], div), 0.0) + 0.45 * e["rebel_cas"] * (SULLIA_KERALA_SHARE if e["group"] == "amara_sullia" else 1.0)
        for y in YEARS:
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + pk.food_shocks(y, anom, can), phi_path=pp))
            for (yy, k), n in dead.items():
                if yy == y:
                    d = divs[k]; tot = d.total
                    for g in demography.GROUPS:
                        d.pop[g] -= n * d.pop[g] / tot
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1838", {k: d.total for k, d in divs.items()})
        run.save_json("jan1838_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1838: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": {}, "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    m1825 = economy.capacity_path(1792, [1825], 0.45, 10)[1825]
    for y in YEARS:
        cap["malabar"][y] = 1 - (1 - m1825) * 0.5 ** ((y - 1825) / 5)
    prev = pd.read_csv(PRIOR_ECON)
    arrears, reserve = float(prev.arrears_rs.iloc[-1]), float(prev.surplus_rs.sum())
    rows = []
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y])); rk = min(1.0, economy.rice_output_index(can[y]))
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), cpi_window=CPI_WINDOW) * ri}
        for k in ("cochin", "malabar"):
            rev[k] = economy.revenue(pops.loc[y, k], y, params.fiscal(), cap=cap[k][y], cpi_window=CPI_WINDOW) * ri
        rev["canara"] = economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap["canara"][y], cpi_window=CPI_WINDOW) * rk
        if CANARA_RELIEF and 1831 <= y <= 1833:
            rev["canara"] *= 0.9                               # A-X3: 10% remission in the price slump
        total = sum(rev.values())
        pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
        schools = interp(prog["budget"], y) * pscale * sum(pops.loc[y, k] for k in rev)
        inst = 0.0
        if prog["english_school"] and y >= prog["english_school"]:
            inst += 3600                                       # real: Roberts Rs 100 -> 300/month, 80 free pupils
        for item, rs in prog["rs"].items():
            start_y = {"college": prog["college"], "press": prog["press"], "observatory": 1836, "hospital": 1836, "survey": 1832}[item]
            if start_y and y >= start_y:
                inst += rs
        works = 0.01 * total + 160000 + inst
        available = total - ORD_SHARE * total - schools - works
        paid = min(SUB_FIXED + arrears, max(available, 0.0)); arrears = SUB_FIXED + arrears - paid
        surplus = available - paid
        works_extra = 0.0
        if RESERVE_RULE == "cap-works" and reserve + surplus > total:
            works_extra = reserve + surplus - total            # spent on canals, roads, irrigation
        reserve += surplus - works_extra
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": SUB_FIXED,
                     "schools_rs": schools, "institutions_rs": inst, "arrears_rs": arrears, "surplus_rs": surplus, "public_works_rs": works_extra,
                     "reserve_rs": reserve})
    fr = pd.DataFrame(rows)
    with Run("econ", "1828-1837", SEED, inputs={"programme": prog, "canara_relief": CANARA_RELIEF,
                                                "reserve_start": "sum of 1818-27 surpluses", "reserve_rule": RESERVE_RULE}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"revenue 1828 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1837 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"schools 1837 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; institutions Rs {fr.institutions_rs.iloc[-1]/1e5:.2f} lakh; "
                       f"public works from the reserve Rs {fr.public_works_rs.sum()/1e5:.0f} lakh; reserve end-1837 Rs {reserve/1e5:.0f} lakh")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(2).to_string())

    st = pk.load_state(PRIOR_SOC)
    st.setdefault("partial", {})
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        t = (y - 1828) / 9
        op_av = OPEN["avarna"][0] + t * (OPEN["avarna"][1] - OPEN["avarna"][0])
        op_bd = OPEN["bonded"][1] if y >= 1835 else 0.0
        for d in st["in_force"]:
            pa = st["partial"].setdefault(d, {})
            pa["school_exclusion"] = 1 - (AVARNA_OF_LOW * op_av + (1 - AVARNA_OF_LOW) * op_bd)
            if y >= 1829:
                pa["dress_codes"] = DRESS[DRESS_CHOICE]
        policy = {}
        for d in g:
            mis = interp(MISSIONS[d], y)
            pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
            policy[d] = {"econ": ECON_INDEX, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1,
                         "print_reach": interp(PRINT, y) * PRINT_DIV[d],
                         "state_rs": interp(prog["budget"], y) * pscale * sum(g[d].values()),
                         "open": {"avarna": op_av, "bonded": op_bd}, "girls": GIRLS[0] + t * (GIRLS[1] - GIRLS[0])}
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        srows += r; sev += e
    # real anchors (R): the Channar disturbances continue to 1829 (anchor logged in 1827); Ayya Vaikundar's movement
    # among the Nadars from 1833 (a religious, anti-caste movement, not an agitation in the engine's sense)
    sev += [{"year": 1833, "division": "travancore", "stratum": "avarna", "kind": "anchor (R): Ayya Vaikundar's movement begins"}]
    sdf = pd.DataFrame(srows)
    with Run("soc", "1828-1837", SEED, inputs={"rng_seed": 18377, "programme": PROGRAMME, "open": OPEN, "girls": GIRLS, "missions": MISSIONS,
                                               "print": PRINT, "dress": DRESS_CHOICE}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1838.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1837 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; avarna men (Trav) {last.loc['travancore', 'lit_m_avarna']:.1%}; disabilities {last.disabilities.round(2).to_dict()}; "
                       f"salience {last.salience.round(2).to_dict()}; identity {last.identity.round(3).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
