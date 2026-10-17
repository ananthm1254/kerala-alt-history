"""Period 1868-1877: Ayilyam Thirunal's later reign; Madhava Rao's fall (1872) and Seshayya Sastri; the Kerala railway
opens (1868); the public service and forced labour (oozhiyam); a Legislative Council; the 1875 census; Kerala Varma's
internment (1875); Ravi Varma's first prizes (1873); the Varkala tunnels; the Great Famine (1876-78) in Canara and
Malabar; the cession of South-East Wynad (Gudalur) to the Crown (1877, user canon); the Kannan Devan hills lease (1877).

Run from sim/:  PYTHONPATH=. python3 periods/y1868_1877.py [--canon]
Assumptions are A-AB* (register in sim/ENGINES.md). Real anchors in research/real-1858-1872.md and real-1873-1887.md.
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

SEED = 1868
YEARS = list(range(1868, 1878))
PRIOR = "1858-1867"
START = f"runs/demog-{PRIOR}-s1858/jan1868_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1858/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1858/state_jan1868.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1858/fiscal.csv"
PRIOR_ENG = f"runs/econ-{PRIOR}-s1858/english.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-free-dress-roads-all-divisions-s1860/grievance.csv"
PRIOR_UNREST = "runs/unrest-1838-1847-s1839/outbreaks.json"       # the tenure multiplier drawn in 1838
_e = yaml.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
ORD_SHARE = float(_e["ordinary_costs_share"])
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
u = pk.u
P_MIL = params.military()
REFORM_STEP = params.load("fiscal")["reform_step_1865"]
ORD_SHARE_1861 = 0.74                      # A-AA3b

# A-AB1: the public service (user decides; recommended 'open-exam').
#  'real': posts stay closed to avarna (as in our history until the 1890s); 'open-exam': appointments by a public
#  examination open to every caste and religion, Malayalis preferred over outside Brahmins (1871): 'office_exclusion'
#  removed; blows savarna conservatives 0.5, officials 0.6 (1871)
SERVICE = "open-exam"
# A-AB2: forced labour (oozhiyam) (user decides; recommended 'abolish-1870'): the state's and the temples' claims on
# unpaid labour end, paid labour instead (Rs 3 lakh a year); 'forced_labour' removed; blows temple trustees 0.4,
# jenmis 0.2 (1870)
OOZHIYAM = "abolish-1870"
# A-AB3: a Legislative Council (user decides; recommended 'council-1875'): officials plus nominated non-officials of
# every community, to advise on laws and the budget (in our history Travancore's council came in 1888). Legitimacy
# x0.95 from 1876; officials' blow 0.2
COUNCIL = "council-1875"
# A-AB4: the Great Famine (1876-78) (user decides; recommended 'relief'). The real shock 'famine-1876-78' (excess
# mortality 2.3% a year in 1876-77) was fitted on South Canara; A-AB4b: it applies in full to Canara, at half to
# Malabar, not at all to Travancore and Cochin (not listed among the affected states). 'relief': relief works, a
# rice-export ban and tapioca promotion halve it (Rs 15 lakh a year 1876-77)
FAMINE = "relief"
FAMINE_SHARE = {"canara": 1.0, "malabar": 0.5, "travancore": 0.0, "cochin": 0.0}
# A-AB5: the cession of South-East Wynad (Gudalur) to the Crown on 31 March 1877 (user canon, premise; the real
# transfer from Malabar to the Nilgiris district). A-AB5b: it takes 0.8% of Malabar's people and revenue (unverified
# assumption: a thinly peopled plantation and forest tract)
CESSION = {"year": 1877, "share": 0.008, "rev_extra": 0.007}   # A-AB5c: the tract's coffee estates paid more than
# their headcount: Malabar revenue -0.7% more from 1877 (assumption)
# A-AB6: the Kerala railway opened in 1868: revenue +3% in Cochin and Travancore from 1869 (A-AA4); maintenance
# Rs 2 lakh a year
RAIL_GAIN = {"cochin": 0.03, "malabar": 0.01}   # A-AB6 (revised before it took effect): the line runs through Cochin
# and Malabar (Pattambi), not Travancore
BUDGET = {1868: 0.100, 1877: 0.130}       # A-AB7: schools
OPEN = {"avarna": (1.0, 1.0), "bonded": (0.80, 1.0)}
GIRLS = (0.55, 0.65)
SCHOOLS_HURT = 0.05      # the 1868-77 expansion (earlier programmes enter REFORMS)
MISSIONS = {"travancore": {1867: 0.46, 1877: 0.50}, "cochin": {1867: 0.26, 1877: 0.30},
            "malabar": {1867: 0.13, 1877: 0.16}, "canara": {1867: 0.18, 1877: 0.22}}           # A-AB8
PRINT = {1867: 0.40, 1872: 0.45, 1877: 0.50}   # A-AB9: textbooks, Gundert's dictionary (1871-72), papers
PRINT_DIV = {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 0.05}
ECON_INDEX = {"avarna": {1867: 0.28, 1877: 0.33}, "bonded": {1867: 0.11, 1877: 0.14}}   # A-AB10 (before D-gains)
ECON_GAINS = 0.02 + 0.04                   # A-AA3 trade (1862) + A-AA2 land (1865), carried
ENGLISH_SCHOOL_RS = 3600 + 20000
TALUK_ENGLISH = (1862, 40000)
PUPIL_COST_1837 = 40.0
GRANT_IN_AID = 1863
AVARNA_OF_LOW = 0.76
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
PHI_BOOST = {1837: 0.02, 1865: 0.02}
# A-S11: Ayilyam Thirunal with Madhava Rao 0.9; after the Dewan's fall (1872) 1.0; council x0.95 from 1876; the Kerala
# Varma affair (1875-77) x1.05
LEGIT = {**{y: 0.9 for y in range(1868, 1872)}, **{y: 1.0 for y in range(1872, 1875)}, **{y: 1.05 for y in range(1875, 1878)}}
DISTURBANCE_BELOW = 0.03
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}
OUTBREAK_TROOPS = (60, 200)
REFORMS = pk.REFORMS_TO_1837 + [("savarna_conservatives", 0.15, 1839), ("savarna_conservatives", 0.15, 1838),
                                ("jenmis", 0.8, 1851), ("nair_chiefs", 0.48, 1851), ("jenmis", 0.5, 1851),
                                ("savarna_conservatives", 0.10, 1848),
                                ("savarna_conservatives", 0.4, 1860), ("savarna_conservatives", 0.4, 1866),
                                ("jenmis", 0.6, 1868), ("nair_chiefs", 0.3, 1868), ("savarna_conservatives", 0.10, 1858)]
INST = {"english_school": (1834, 3600), "college": (1836, 15000), "press": (1834, 15000), "observatory": (1836, 20000),
        "hospital": (1836, 15000), "survey": (1832, 25000), "normal_school": (1841, 8000), "district_english": (1843, 20000),
        "museum": (1855, 10000), "university": (1857, 25000), "calicut_college": (1855, 15000),
        "mangalore_college": (1857, 12000), "ernad_court": (1850, 20000), "mappila_schools": (1852, 25000),
        "girls_school": (1864, 6000), "textbooks": (1867, 10000), "vaccination": (1865, 15000), "taluk_english": TALUK_ENGLISH,
        "railway_upkeep": (1869, 200000), "council": (1875, 20000),
        "ernakulam_high": (1868, 8000), "ernakulam_college": (1875, 15000), "law_class": (1875, 6000)}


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


def padj(y):
    """A-AB4c: Kerala's held famine prices relative to the real smoothed CPI."""
    return pk.cpi_rel_smooth_kerala(y, CPI_WINDOW) / economy.cpi_rel_smooth(y, CPI_WINDOW)


def main(canon: bool):
    if not canon:
        print("use --canon"); return
    legit = dict(LEGIT)
    if COUNCIL == "council-1875":
        for y in range(1876, 1878):
            legit[y] *= 0.95
    rng_soc = np.random.default_rng(18777)
    with Run("clim", "1868-1877", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    up = unrest.fit()
    tm0 = json.load(open(PRIOR_UNREST))["tenure_mult"]
    with Run("unrest", "1868-1877", 1869, inputs={"tenure_mult": tm0, "ernad_court": 0.7, "tenancy_1867": 0.75,
                                                 "era_rates": {f"{a}-{b}": r for (a, b), r in up.rates.items()}}) as run:
        outbreaks = []
        for y in YEARS:
            tm = tm0 * 0.7 * 0.75
            for ev in unrest.year_outbreaks(up, y, run.rng, tm):
                ev["troops"] = int(u(run.rng, OUTBREAK_TROOPS))
                outbreaks.append(ev)
        run.save_json("outbreaks", {"tenure_mult": tm0, "events": outbreaks})
        run.summary = (f"rate {unrest.era_rate(up, 1870) * tm0 * 0.525:.2f}/yr (British-era {unrest.era_rate(up, 1870):.2f}); "
                       f"outbreaks: " + (", ".join(f"{e['year']} ({e['participants']} men, {e['victims_killed']} killed)" for e in outbreaks) or "none"))
        print(run.summary)

    sp = params.society()
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    with Run("pol", "1868-1877", 1870, tag=f"{SERVICE}-{OOZHIYAM}-{COUNCIL}", inputs={
            "service": SERVICE, "oozhiyam": OOZHIYAM, "council": COUNCIL, "legit": legit}) as run:
        rows, events = [], []
        for y in YEARS:
            reforms = list(REFORMS)
            if SERVICE == "open-exam":
                reforms += [("savarna_conservatives", 0.5, 1872), ("officials", 0.6, 1872)]
            if OOZHIYAM == "abolish-1870":
                reforms += [("temple_trustees", 0.4, 1871), ("jenmis", 0.2, 1871)]
            if COUNCIL == "council-1875":
                reforms += [("officials", 0.2, 1876)]
            hurt = {"malabar_nobles": 0.35, "canara_chiefs": 0.2, "mappila_tenants": 0.03, "jenmis": 0.2}   # A-AB10: tenants 0.05 -> 0.03 (1867 law)
            for g, h in pk.standing_hurt(reforms, y).items():
                hurt[g] = hurt.get(g, 0.0) + h
            hurt["savarna_conservatives"] += SCHOOLS_HURT
            acute = {}

            def blow(g, h):
                hurt[g] = hurt.get(g, 0.0) + h; acute[g] = acute.get(g, 0.0) + h
            if SERVICE == "open-exam" and y == 1871:
                blow("savarna_conservatives", 0.5); blow("officials", 0.6)
            if OOZHIYAM == "abolish-1870" and y == 1870:
                blow("temple_trustees", 0.4); blow("jenmis", 0.2)
            if COUNCIL == "council-1875" and y == 1875:
                blow("officials", 0.2)
            G = society.grievance_step(sp, G, hurt)
            hz = {}
            for g, v in sorted(G.items()):
                h = society.revolt_hazard(sp, v, legit[y], acute.get(g, 0.0))
                hz[g] = h
                if run.rng.random() < h:
                    ev = {"year": y, "group": g, "hazard": h}
                    if g == "officials":                   # review fix: officials obstruct, they do not take up arms
                        ev["kind"] = "obstruction"
                    elif h < DISTURBANCE_BELOW:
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

    # A-AB4b: the real famine shock restricted by division; relief halves it
    shocks = [s for s in shk.load(["real"]) if s["id"] != "famine-1876-78"]
    fam = next(s for s in shk.load(["real"]) if s["id"] == "famine-1876-78")
    for d, share in FAMINE_SHARE.items():
        if share > 0:
            shocks.append({**fam, "id": f"famine-1876-78-{d}", "divisions": [d],
                           "value": fam["value"] * share * (0.5 if FAMINE == "relief" else 1.0)})
    start = json.load(open(START))
    with Run("demog", "1868-1877", SEED, shocks=[s["id"] for s in shocks], inputs={"start": START, "phi_slope": PHI_SLOPE,
                                                                                  "phi_boost": PHI_BOOST, "famine": FAMINE,
                                                                                  "cession": CESSION, "famine_share": FAMINE_SHARE,
                                                                                  "relief_mult": 0.5 if FAMINE == "relief" else 1.0}) as run:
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
        ceded = {}
        for y in YEARS:
            if y == CESSION["year"]:                          # 31 March: the tract and its people pass to the Crown
                d = divs["malabar"]
                ceded = {g: d.pop[g] * CESSION["share"] for g in demography.GROUPS}
                for g in demography.GROUPS:
                    d.pop[g] -= ceded[g]
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + pk.food_shocks(y, anom, can), phi_path=pp))
            for (yy, k), n in sorted(dead.items()):
                if yy == y:
                    d = divs[k]; tot = d.total
                    for g in demography.GROUPS:
                        d.pop[g] -= n * d.pop[g] / tot
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1878", {k: d.total for k, d in divs.items()})
        run.save_json("jan1878_groups", {k: d.pop for k, d in divs.items()})
        run.save_json("ceded_1877", ceded)
        run.summary = "Jan 1878: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items()) + f"; ceded 1877 {sum(ceded.values()):.0f}"
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    prev = pd.read_csv(PRIOR_ECON)
    arrears, reserve = float(prev.arrears_rs.iloc[-1]), float(prev.reserve_rs.iloc[-1])
    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": {}, "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    m1825 = economy.capacity_path(1792, [1825], 0.45, 10)[1825]
    for y in YEARS:
        cap["malabar"][y] = 1 - (1 - m1825) * 0.5 ** ((y - 1825) / 5)
    fshocks = [{"id": "madhava-rao-step", "years": {"from": 1865, "to": 1877}, "engine": "fiscal", "target": "rho_mult",
                "value": REFORM_STEP},
               *[{"id": f"kerala-railway-{d}", "years": {"from": 1869, "to": 1877}, "engine": "fiscal", "target": "rho_mult",
                  "value": 1 + g, "divisions": [d]} for d, g in RAIL_GAIN.items()],
               {"id": "cession-revenue", "years": {"from": CESSION["year"], "to": 1877}, "engine": "fiscal", "target": "rho_mult",
                "value": 1 - CESSION["rev_extra"], "divisions": ["malabar"]}]
    if FAMINE == "relief":
        fshocks.append({"id": "famine-remission", "years": {"from": 1876, "to": 1877}, "engine": "fiscal", "target": "rho_mult",
                        "value": 0.9, "divisions": ["canara", "malabar"]})       # A-AB4d: 10% remission in the famine districts
    rows = []
    revs = list(prev.total_rs)
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y])); rk = min(1.0, economy.rice_output_index(can[y]))
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), shocks=fshocks, division="travancore", cpi_window=CPI_WINDOW) * ri}
        for k in ("cochin", "malabar"):
            rev[k] = economy.revenue(pops.loc[y, k], y, params.fiscal(), cap=cap[k][y], shocks=fshocks, division=k, cpi_window=CPI_WINDOW) * ri
        rev["canara"] = economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap["canara"][y], shocks=fshocks, division="canara", cpi_window=CPI_WINDOW) * rk
        rev = {k: v * padj(y) for k, v in rev.items()}                    # A-AB4c
        total = sum(rev.values())
        pscale = pk.cpi_rel_smooth_kerala(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
        schools = interp(BUDGET, y) * pscale * sum(pops.loc[y, k] for k in rev)
        inst = sum(rs for (sy, rs) in INST.values() if y >= sy) + 0.15 * schools          # grant-in-aid (A-AA5)
        if OOZHIYAM == "abolish-1870" and y >= 1870:
            inst += 300000                                                               # paid labour instead of oozhiyam
        if y == 1875:
            inst += 50000                                                                # the 1875 census
        if FAMINE == "relief" and y in (1876, 1877):
            inst += 1500000
        inst += TALUK_ENGLISH[1] * (pk.cpi_rel_smooth_kerala(y, CPI_WINDOW) / economy.cpi_rel_smooth(1837, CPI_WINDOW) - 1)
        works = 0.01 * total + 160000 + inst
        available = total - ORD_SHARE_1861 * total - schools - works
        paid = min(SUB_FIXED + arrears, max(available, 0.0) + reserve); arrears = SUB_FIXED + arrears - paid
        surplus = available - paid
        revs.append(total)
        reserve, works_extra = pk.capped_reserve(reserve, surplus, revs)
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": SUB_FIXED,
                     "schools_rs": schools, "institutions_rs": inst, "arrears_rs": arrears,
                     "surplus_rs": surplus, "public_works_rs": works_extra, "reserve_rs": reserve})
    fr = pd.DataFrame(rows)
    eng = []
    pipeline = {int(r.year) + 4: r.matriculates * 0.25 for r in pd.read_csv(PRIOR_ENG).itertuples()}
    for y in YEARS:
        state = (ENGLISH_SCHOOL_RS + TALUK_ENGLISH[1] + 8000) / PUPIL_COST_1837      # + the Ernakulam high school (1868)
        pupils = state * 1.7
        matric = pupils / 6 * 0.4
        pipeline[y + 4] = matric * 0.25
        eng.append({"year": y, "english_pupils": pupils, "matriculates": matric, "graduates": pipeline.get(y, 0.0)})
    with Run("econ", "1868-1877", SEED, shocks=[f["id"] for f in fshocks], inputs={
            "famine": FAMINE, "service": SERVICE, "oozhiyam": OOZHIYAM, "council": COUNCIL, "budget": BUDGET, "rail_gain": RAIL_GAIN,
            "reform_step": REFORM_STEP, "cession": CESSION, "institutions": INST, "extra_costs": {
                "paid_labour": 300000, "census_1875": 50000, "famine_relief_1876_77": 1500000},
            "held_prices": pk.HELD_PRICE_YEARS, "reserve_rule": "A-Y9", "english": "A-Z8"}) as run:
        run.save_table("fiscal", fr)
        run.save_table("english", pd.DataFrame(eng))
        run.summary = (f"revenue 1868 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1877 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"schools 1877 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; institutions Rs {fr.institutions_rs.iloc[-1]/1e5:.2f} lakh; "
                       f"works from the reserve Rs {fr.public_works_rs.sum()/1e5:.0f} lakh; reserve end-1877 Rs {reserve/1e5:.0f} lakh; "
                       f"graduates 1868-77 {sum(e['graduates'] for e in eng):.0f}")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(1).to_string())

    st = pk.load_state(PRIOR_SOC)
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        t = (y - 1868) / 9
        op_av = OPEN["avarna"][0] + t * (OPEN["avarna"][1] - OPEN["avarna"][0])
        op_bd = OPEN["bonded"][0] + t * (OPEN["bonded"][1] - OPEN["bonded"][0])
        for d in st["in_force"]:
            pa = st["partial"].setdefault(d, {})
            pa["school_exclusion"] = 1 - (AVARNA_OF_LOW * op_av + (1 - AVARNA_OF_LOW) * op_bd)
        policy = {}
        for d in g:
            ab = []
            if SERVICE == "open-exam" and y == 1871:
                ab.append("office_exclusion")
            if OOZHIYAM == "abolish-1870" and y == 1870:
                ab.append("forced_labour")
            mis = interp(MISSIONS[d], y)
            pscale = pk.cpi_rel_smooth_kerala(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
            econ = {s: interp(ECON_INDEX[s], y) for s in ECON_INDEX}
            econ["avarna"] += ECON_GAINS
            w_mult = {"muslim": 1.8} if d == "malabar" else {}
            policy[d] = {"abolish": ab, "econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1 * 1.3,          # grant-in-aid places
                         "print_reach": interp(PRINT, y) * PRINT_DIV[d], "state_rs": interp(BUDGET, y) * pscale * sum(g[d].values()),
                         "open": {"avarna": op_av, "bonded": op_bd}, "girls": GIRLS[0] + t * (GIRLS[1] - GIRLS[0]), "w_mult": w_mult}
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        for d in st["partial"]:
            st["partial"][d] = {k: v for k, v in st["partial"][d].items() if k in st["in_force"][d]}
        srows += r; sev += e
    sdf = pd.DataFrame(srows)
    with Run("soc", "1868-1877", SEED, inputs={"rng_seed": 18777, "service": SERVICE, "oozhiyam": OOZHIYAM, "budget": BUDGET,
                                               "open": OPEN, "girls": GIRLS, "missions": MISSIONS, "print": PRINT, "econ": ECON_INDEX}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1878.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1877 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; avarna men (Trav) {last.loc['travancore', 'lit_m_avarna']:.1%}; bonded men {last.loc['travancore', 'lit_m_bonded']:.1%}; "
                       f"Muslim men (Malabar) {last.loc['malabar', 'lit_m_muslim']:.1%}; "
                       f"disabilities {last.disabilities.round(2).to_dict()}; salience {last.salience.round(2).to_dict()}; "
                       f"identity {last.identity.round(3).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
