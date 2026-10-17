"""Period 1878-1887: Ayilyam Thirunal's death (1880), Visakham Thirunal (1880-85) and Moolam Thirunal (from 1885); Dewans
Nanoo Pillai, Ramiengar, T. Rama Rao; the 1881 census; temple roads and the last caste taxes; the revenue survey (1883);
the railway south to Kollam; elected municipal councils; Kerala Varma's release (1880) and the new papers (Kerala
Mithram 1881, Kerala Pathrika 1884, Deepika 1887); the High Range tea estates; the Periyar lease (1886, user canon: 99
years); the Seminary case and the Syro-Malabar vicariates (1887); Chattampi Swamikal and the young Narayana Guru.

Run from sim/:  PYTHONPATH=. python3 periods/y1878_1887.py [--canon]
Assumptions are A-AC* (register in sim/ENGINES.md). Real anchors in research/real-1873-1887.md.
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

SEED = 1878
YEARS = list(range(1878, 1888))
PRIOR = "1868-1877"
START = f"runs/demog-{PRIOR}-s1868/jan1878_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1868/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1868/state_jan1878.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1868/fiscal.csv"
PRIOR_ENG = f"runs/econ-{PRIOR}-s1868/english.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-open-exam-abolish-1870-council-1875-s1870/grievance.csv"
PRIOR_UNREST = "runs/unrest-1838-1847-s1839/outbreaks.json"
_e = yaml.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
u = pk.u
P_MIL = params.military()
REFORM_STEP = params.load("fiscal")["reform_step_1865"]
ORD_SHARE_1861 = 0.74                      # A-AA3b

# A-AC1: temple roads (user decides; recommended 'roads-1882'). 'hold'; 'roads-1882': roads round temples open to every
# caste (the remaining road bans go); blows temple trustees 0.6, savarna conservatives 0.5; 'entry-1882': roads and
# entry to the state's (Devaswom) temples for all Hindus; blows temple trustees 1.2, savarna conservatives 1.0,
# temple_bans weight x0.5
TEMPLE = {"hold": {"year": None, "trust": 0.0, "sav": 0.0, "entry_w": 1.0},
          "roads-1882": {"year": 1882, "trust": 0.6, "sav": 0.5, "entry_w": 1.0},
          "entry-1882": {"year": 1882, "trust": 1.2, "sav": 1.0, "entry_w": 0.5}}
TEMPLE_CHOICE = "roads-1882"
# A-AC2: the last caste taxes (recommended 'abolish-1880'): 'caste_taxes' removed; blow savarna conservatives 0.1;
# revenue -0.5%
CASTE_TAX = "abolish-1880"
# A-AC3: the railway south (user decides; recommended 'kollam'): Ernakulam-Alappuzha-Kollam, about 85 miles, built
# 1880-85 for Rs 1.1 crore (Rs 1.3 lakh a mile, unsourced estimate; Rs 22 lakh a year); Travancore revenue +3% and
# upkeep Rs 2.5 lakh a year from 1886
# The treasury's yearly surplus after 1878 is close to nil (ordinary costs 74%, schools, institutions, the subsidy):
# building from revenue overdraws the reserve by about Rs 3.4 lakh in 1884 (the A-Y9b check stops it). Recommended
# 'kollam-loan' borrows the whole cost at 4.5% (interest only in this decade). A-AC3b: the gain (+3% of Travancore
# revenue) is deliberately pessimistic: no traffic receipts beyond working expenses, as for the 1868 line
RAIL = {"hold": None,
        "kollam": {"years": tuple(range(1880, 1885)), "rs": 2200000, "gain": 0.03, "upkeep": 250000, "loan": 0.0},
        "kollam-loan": {"years": tuple(range(1880, 1885)), "rs": 0.0, "gain": 0.03, "upkeep": 250000, "loan": 0.045 * 11000000}}
RAIL_CHOICE = "kollam-loan"
# A-AC4: elected municipal councils (recommended 'elected-1884'): ratepayers elect half of each town council
# (Thiruvananthapuram, Kollam, Alappuzha, Kottayam, Ernakulam, Thrissur, Calicut, Tellicherry, Cannanore, Palakkad,
# Mangalore); legitimacy x0.97 from 1885; officials 0.1; Rs 30,000 a year
MUNICIPAL = "elected-1884"
RAIL_GAIN = {"cochin": 0.03, "malabar": 0.01}   # the 1868 Pattambi-Ernakulam line (A-AB6)
CESSION_REV = 0.007                              # A-AB5c: Malabar revenue for the ceded coffee tract
# A-AC5: the Periyar lease (user canon, 29 Oct 1886): 99 years; about 8,100 acres; rent Rs 5 an acre (Rs 40,500 a year,
# from 1887)
PERIYAR_RENT = 40000       # review fix: Rs 5 an acre on about 8,000 acres (research); net income, outside the cost share
# A-AC6: education: Rs 0.13 -> 0.16 a head; girls 0.65 -> 0.75; a women's college (1886, Rs 15,000); a medical school
# (1883, Rs 25,000); a Sanskrit college (1885, Rs 10,000); more taluk English schools (1880, +Rs 30,000 in 1837 prices)
BUDGET = {1878: 0.130, 1887: 0.160}
OPEN = {"avarna": (1.0, 1.0), "bonded": (1.0, 1.0)}
GIRLS = (0.65, 0.75)
SCHOOLS_HURT = 0.05
MISSIONS = {"travancore": {1877: 0.50, 1887: 0.52}, "cochin": {1877: 0.30, 1887: 0.32},
            "malabar": {1877: 0.16, 1887: 0.18}, "canara": {1877: 0.22, 1887: 0.24}}           # A-AC7
PRINT = {1877: 0.50, 1881: 0.54, 1884: 0.58, 1887: 0.62}   # A-AC8: Kerala Mithram, Kerala Pathrika, Deepika
PRINT_DIV = {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 0.05}
ECON_INDEX = {"avarna": {1877: 0.33, 1887: 0.37}, "bonded": {1877: 0.14, 1887: 0.17}}   # A-AC9
ECON_GAINS = 0.02 + 0.04
ENGLISH_SCHOOL_RS = 3600 + 20000
TALUK_ENGLISH = (1862, 40000)
MORE_ENGLISH = (1880, 30000)
PUPIL_COST_1837 = 40.0
AVARNA_OF_LOW = 0.76
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
PHI_BOOST = {1837: 0.02, 1865: 0.02, 1879: 0.02}   # A-AC10: compulsory vaccination (1879, real; Travancore division);
# review fix: no boost for the medical school, and PHI capped at 1.0 (its calibrated range)
# A-S11 (values by calendar year): Ayilyam Thirunal to May 1880 (1.0 x0.95 council; x1.05 for Kerala Varma's
# internment to 1879); 1880 0.95; Visakham Thirunal 1881-85 (a scholar-king 0.9 x0.95); Moolam Thirunal from 1886 (0.95); Visakham Thirunal 1880-85, a scholar-king (0.9 x0.95);
# Moolam Thirunal from Aug 1885 (aged 28; 1.0 x0.95); municipal councils x0.97 from 1885
LEGIT = {**{y: 0.95 * 1.05 for y in range(1878, 1880)}, 1880: 0.95, **{y: 0.9 * 0.95 for y in range(1881, 1886)},
         **{y: 0.95 for y in range(1886, 1888)}}
DISTURBANCE_BELOW = 0.03
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}
OUTBREAK_TROOPS = (60, 200)
REFORMS = pk.REFORMS_TO_1837 + [("savarna_conservatives", 0.15, 1839), ("savarna_conservatives", 0.15, 1838),
                                ("jenmis", 0.8, 1851), ("nair_chiefs", 0.48, 1851), ("jenmis", 0.5, 1851),
                                ("savarna_conservatives", 0.10, 1848),
                                ("savarna_conservatives", 0.4, 1860), ("savarna_conservatives", 0.4, 1866),
                                ("jenmis", 0.6, 1868), ("nair_chiefs", 0.3, 1868), ("savarna_conservatives", 0.10, 1858),
                                ("savarna_conservatives", 0.5, 1872), ("officials", 0.6, 1872), ("temple_trustees", 0.4, 1871),
                                ("jenmis", 0.2, 1871), ("officials", 0.2, 1876), ("savarna_conservatives", 0.05, 1868)]
INST = {"english_school": (1834, 3600), "college": (1836, 15000), "press": (1834, 15000), "observatory": (1836, 20000),
        "hospital": (1836, 15000), "survey": (1832, 25000), "normal_school": (1841, 8000), "district_english": (1843, 20000),
        "museum": (1855, 10000), "university": (1857, 25000), "calicut_college": (1855, 15000),
        "mangalore_college": (1857, 12000), "ernad_court": (1850, 20000), "mappila_schools": (1852, 25000),
        "girls_school": (1864, 6000), "textbooks": (1867, 10000), "vaccination": (1865, 15000), "taluk_english": TALUK_ENGLISH,
        "railway_upkeep": (1869, 200000), "ernakulam_high": (1868, 8000), "council": (1875, 20000), "paid_labour": (1870, 300000),
        "law_class": (1875, 6000), "ernakulam_college": (1875, 15000), "revenue_survey": (1882, 150000), "compulsory_vaccination": (1879, 20000),
        "medical_school": (1883, 25000), "sanskrit_college": (1885, 10000), "womens_college": (1886, 15000)}


def interp(path, y):
    xs = sorted(path); return float(np.interp(y, xs, [path[x] for x in xs]))


def phi(div, y):
    s, k = PHI_SLOPE[div]
    return min(1.0, max(0.0, (y - s) * k) + (sum(v for yy, v in PHI_BOOST.items() if y >= yy) if div == "travancore" else 0.0))


def fight(rng, cfg):
    reb = {k: u(rng, v) for k, v in cfg["rebels"].items()}
    co = {k: u(rng, v) for k, v in cfg["company"].items()}; co["irregular"] = 0.0
    r = military.resolve({**reb, "mods": 1.0}, {**co, "fortified": False}, P_MIL, rng, 0.5)
    return {"rebels_win": r["a_won"], "p_rebels": r["p_a"], "rebel_cas": r["casualties_a"], "company_cas": r["casualties_b"],
            "rebels": sum(reb.values()), "rebel_force": reb, "government_force": co}


def padj(y):
    """A-AB4c: Kerala's held famine prices (1876-78) relative to the real smoothed CPI."""
    return pk.cpi_rel_smooth_kerala(y, CPI_WINDOW) / economy.cpi_rel_smooth(y, CPI_WINDOW)


def main(canon: bool):
    if not canon:
        print("use --canon"); return
    legit = dict(LEGIT)
    if MUNICIPAL == "elected-1884":
        for y in range(1885, 1888):
            legit[y] *= 0.97
    tp, rail = TEMPLE[TEMPLE_CHOICE], RAIL[RAIL_CHOICE]
    rng_soc = np.random.default_rng(18877)
    with Run("clim", "1878-1887", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    up = unrest.fit()
    tm0 = json.load(open(PRIOR_UNREST))["tenure_mult"]
    with Run("unrest", "1878-1887", 1879, inputs={"tenure_mult": tm0, "ernad_court": 0.7, "tenancy_1867": 0.75,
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
    with Run("pol", "1878-1887", 1880, tag=f"{TEMPLE_CHOICE}-{MUNICIPAL}", inputs={
            "temple": tp, "caste_tax": CASTE_TAX, "municipal": MUNICIPAL, "legit": legit, "reforms": REFORMS,
            "schools_hurt": SCHOOLS_HURT}) as run:
        rows, events = [], []
        for y in YEARS:
            reforms = list(REFORMS)
            if tp["year"]:
                reforms += [("temple_trustees", tp["trust"], tp["year"] + 1), ("savarna_conservatives", tp["sav"], tp["year"] + 1)]
            if CASTE_TAX == "abolish-1880":
                reforms += [("savarna_conservatives", 0.1, 1881)]
            if MUNICIPAL == "elected-1884":
                reforms += [("officials", 0.1, 1885)]
            hurt = {"malabar_nobles": 0.35, "canara_chiefs": 0.2, "mappila_tenants": 0.03, "jenmis": 0.2}   # tenants 0.05 -> 0.03 (1867 law)
            for g, h in pk.standing_hurt(reforms, y).items():
                hurt[g] = hurt.get(g, 0.0) + h
            hurt["savarna_conservatives"] += SCHOOLS_HURT
            acute = {}

            def blow(g, h):
                hurt[g] = hurt.get(g, 0.0) + h; acute[g] = acute.get(g, 0.0) + h
            if tp["year"] and y == tp["year"]:
                blow("temple_trustees", tp["trust"]); blow("savarna_conservatives", tp["sav"])
            if CASTE_TAX == "abolish-1880" and y == 1880:
                blow("savarna_conservatives", 0.1)
            if MUNICIPAL == "elected-1884" and y == 1884:
                blow("officials", 0.1)
            G = society.grievance_step(sp, G, hurt)
            hz = {}
            for g, v in sorted(G.items()):
                h = society.revolt_hazard(sp, v, legit[y], acute.get(g, 0.0))
                hz[g] = h
                if run.rng.random() < h:
                    ev = {"year": y, "group": g, "hazard": h}
                    if g == "officials":                   # A-AB11: officials obstruct, they do not take up arms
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

    shocks = [s for s in shk.load(["real"]) if s["id"] != "famine-1876-78"]       # (handled by division in 1868-77)
    start = json.load(open(START))
    with Run("demog", "1878-1887", SEED, shocks=[s["id"] for s in shocks], inputs={"start": START, "phi_slope": PHI_SLOPE,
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
        run.save_json("jan1888", {k: d.total for k, d in divs.items()})
        run.save_json("jan1888_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1888: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    prev = pd.read_csv(PRIOR_ECON)
    arrears, reserve = float(prev.arrears_rs.iloc[-1]), float(prev.reserve_rs.iloc[-1])
    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": {}, "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    m1825 = economy.capacity_path(1792, [1825], 0.45, 10)[1825]
    for y in YEARS:
        cap["malabar"][y] = 1 - (1 - m1825) * 0.5 ** ((y - 1825) / 5)
    fshocks = [{"id": "madhava-rao-step", "years": {"from": 1865, "to": 1887}, "engine": "fiscal", "target": "rho_mult",
                "value": REFORM_STEP},
               *[{"id": f"kerala-railway-{d}", "years": {"from": 1869, "to": 1887}, "engine": "fiscal", "target": "rho_mult",
                  "value": 1 + g, "divisions": [d]} for d, g in RAIL_GAIN.items()],
               {"id": "cession-revenue", "years": {"from": 1877, "to": 1887}, "engine": "fiscal", "target": "rho_mult",
                "value": 1 - CESSION_REV, "divisions": ["malabar"]}]
    if rail:
        fshocks.append({"id": "kollam-railway", "years": {"from": 1886, "to": 1887}, "engine": "fiscal", "target": "rho_mult",
                        "value": 1 + rail["gain"], "divisions": ["travancore"]})
    if CASTE_TAX == "abolish-1880":
        fshocks.append({"id": "caste-tax", "years": {"from": 1880, "to": 1887}, "engine": "fiscal", "target": "rho_mult", "value": 0.995})
    rows = []
    revs = list(prev.total_rs)
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y])); rk = min(1.0, economy.rice_output_index(can[y]))
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), shocks=fshocks, division="travancore", cpi_window=CPI_WINDOW) * ri}
        for k in ("cochin", "malabar"):
            rev[k] = economy.revenue(pops.loc[y, k], y, params.fiscal(), cap=cap[k][y], shocks=fshocks, division=k, cpi_window=CPI_WINDOW) * ri
        rev["canara"] = economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap["canara"][y], shocks=fshocks, division="canara", cpi_window=CPI_WINDOW) * rk
        rev = {k: v * padj(y) for k, v in rev.items()}                    # A-AB4c: the held 1876-78 prices sit in the
        total = sum(rev.values())                                         # 5-year window until 1882 (padj 0.77 -> 0.89)
        pscale = pk.cpi_rel_smooth_kerala(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
        schools = interp(BUDGET, y) * pscale * sum(pops.loc[y, k] for k in rev)
        inst = sum(rs for (sy, rs) in INST.values() if y >= sy) + 0.15 * schools          # grant-in-aid (A-AA5)
        p37 = pk.cpi_rel_smooth_kerala(y, CPI_WINDOW) / economy.cpi_rel_smooth(1837, CPI_WINDOW)
        inst += TALUK_ENGLISH[1] * (p37 - 1) + (MORE_ENGLISH[1] * p37 if y >= MORE_ENGLISH[0] else 0.0)
        if y == 1881:
            inst += 60000                                                                # the 1881 census
        if MUNICIPAL == "elected-1884" and y >= 1884:
            inst += 30000
        if rail and y in rail["years"]:
            inst += rail["rs"]
        if rail and rail["loan"] and y >= rail["years"][0]:
            inst += rail["loan"] * min(1.0, (y - rail["years"][0] + 1) / len(rail["years"]))   # interest as the loan is drawn
        if rail and y >= 1886:
            inst += rail["upkeep"]
        works = 0.01 * total + 160000 + inst
        available = total - ORD_SHARE_1861 * total - schools - works
        paid = min(SUB_FIXED + arrears, max(available, 0.0) + reserve); arrears = SUB_FIXED + arrears - paid
        surplus = available - paid + (PERIYAR_RENT if y >= 1887 else 0.0)
        revs.append(total)
        reserve, works_extra = pk.capped_reserve(reserve, surplus, revs)
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": SUB_FIXED,
                     "schools_rs": schools, "institutions_rs": inst, "arrears_rs": arrears,
                     "surplus_rs": surplus, "public_works_rs": works_extra, "reserve_rs": reserve})
    fr = pd.DataFrame(rows)
    eng = []
    pipeline = {int(r.year) + 4: r.matriculates * 0.25 for r in pd.read_csv(PRIOR_ENG).itertuples()}
    for y in YEARS:
        state = (ENGLISH_SCHOOL_RS + TALUK_ENGLISH[1] + 8000 + (MORE_ENGLISH[1] if y >= MORE_ENGLISH[0] else 0)) / PUPIL_COST_1837
        pupils = state * 1.7
        matric = pupils / 6 * 0.4
        pipeline[y + 4] = matric * 0.25
        eng.append({"year": y, "english_pupils": pupils, "matriculates": matric, "graduates": pipeline.get(y, 0.0)})
    with Run("econ", "1878-1887", SEED, shocks=[f["id"] for f in fshocks], inputs={
            "fshocks": fshocks, "extra_costs": {"census_1881": 60000, "municipal_councils": 30000, "more_english_1837rs": MORE_ENGLISH},
            "held_prices": pk.HELD_PRICE_YEARS, "institutions": INST, "rail_detail": rail, "rail": RAIL_CHOICE, "caste_tax": CASTE_TAX, "municipal": MUNICIPAL, "periyar_rent": PERIYAR_RENT,
                                                "budget": BUDGET, "reserve_rule": "A-Y9", "english": "A-Z8"}) as run:
        run.save_table("fiscal", fr)
        run.save_table("english", pd.DataFrame(eng))
        run.summary = (f"revenue 1878 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1887 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"schools 1887 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; institutions Rs {fr.institutions_rs.iloc[-1]/1e5:.2f} lakh; "
                       f"works from the reserve Rs {fr.public_works_rs.sum()/1e5:.0f} lakh; reserve end-1887 Rs {reserve/1e5:.0f} lakh; "
                       f"graduates 1878-87 {sum(e['graduates'] for e in eng):.0f}")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(1).to_string())

    st = pk.load_state(PRIOR_SOC)
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        t = (y - 1878) / 9
        op_av = OPEN["avarna"][0] + t * (OPEN["avarna"][1] - OPEN["avarna"][0])
        op_bd = OPEN["bonded"][0] + t * (OPEN["bonded"][1] - OPEN["bonded"][0])
        for d in st["in_force"]:
            pa = st["partial"].setdefault(d, {})
            pa["school_exclusion"] = 1 - (AVARNA_OF_LOW * op_av + (1 - AVARNA_OF_LOW) * op_bd)
            if tp["year"] and y >= tp["year"] and tp["entry_w"] < 1.0:
                pa["temple_bans"] = tp["entry_w"]
        policy = {}
        for d in g:
            ab = []
            if CASTE_TAX == "abolish-1880" and y == 1880:
                ab.append("caste_taxes")
            if tp["year"] and y == tp["year"]:
                ab.append("road_bans")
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
    with Run("soc", "1878-1887", SEED, inputs={"rng_seed": 18877, "temple": TEMPLE_CHOICE, "caste_tax": CASTE_TAX, "budget": BUDGET,
                                               "open": OPEN, "girls": GIRLS, "missions": MISSIONS, "print": PRINT, "econ": ECON_INDEX}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1888.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1887 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; avarna men (Trav) {last.loc['travancore', 'lit_m_avarna']:.1%}; bonded men {last.loc['travancore', 'lit_m_bonded']:.1%}; "
                       f"Muslim men (Malabar) {last.loc['malabar', 'lit_m_muslim']:.1%}; "
                       f"disabilities {last.disabilities.round(2).to_dict()}; salience {last.salience.round(2).to_dict()}; "
                       f"identity {last.identity.round(3).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
