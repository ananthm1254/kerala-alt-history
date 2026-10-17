"""Period 1838-1847: Swathi Thirunal's last decade and death (1846); Ayya Vaikundar (arrested 1838 in our history);
General Cullen as Resident (1840-60); agrestic slavery after the Company's Slavery Act (1843); the schools and the
Raja's College; Malayalam print (Gundert at Tellicherry 1839, Bailey's dictionary 1846, the first newspapers 1847);
Mappila outbreaks in Malabar (the new agrarian unrest engine); Uthram Thirunal's accession (1846/47).

Run from sim/:  PYTHONPATH=. python3 periods/y1838_1847.py [--canon]
Assumptions are A-Y* (register in sim/ENGINES.md). Real anchors in research/real-1838-1857.md.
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

SEED = 1838
YEARS = list(range(1838, 1848))
PRIOR = "1828-1837"
START = f"runs/demog-{PRIOR}-s1828/jan1838_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1828/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1828/state_jan1838.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1828/fiscal.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-expanded-jacket-for-all-s1830/grievance.csv"
_e = yaml.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
ORD_SHARE = float(_e["ordinary_costs_share"])
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
u = pk.u
P_MIL = params.military()

# A-Y1: Ayya Vaikundar (user decides; recommended 'tolerate'). In our history Swathi Thirunal had him arrested
# (Nov 1838) and held to March 1839. 'arrest': the Nadar (avarna) agitation hazard in Travancore is multiplied by 1.5
# in 1838-40 (a grievance against the crown; same random stream as 'tolerate'); 'tolerate': no arrest; savarna
# conservatives' grievance +0.15 (acute)
VAIKUNDAR = "tolerate"
# A-Y2: agrestic slavery (user decides; recommended 'free-womb'). 'slavery' weight remaining (0.5 since the 1824
# protection regulation) and jenmi grievance (acute in the year, standing afterwards)
# Review fix: the blow falls on the Malabar jenmis and on the slave-owning Nair landholders of Travancore and Cochin
# ('nair_chiefs' at 0.6 of the jenmis' blow); under a free-womb law the weight falls gradually (sircar slaves 0.05 at
# once, then 0.15 over 15 years as the free-born grow up); standing hurt follows the A-Z9 rule
SLAVERY = {
    "real": {"year": None, "weight_now": 0.5, "weight_15y": 0.5, "acute": 0.0},     # nothing until 1853-55
    "free-womb": {"year": 1843, "weight_now": 0.45, "weight_15y": 0.3, "acute": 0.5},  # sircar slaves freed; children born after free
    "abolish": {"year": 1843, "weight_now": 0.0, "weight_15y": 0.0, "acute": 1.2},  # all slaves freed, compensation bonds
}
SLAVERY_CHOICE = "free-womb"
# A-Y3: the schools programme (user decides; recommended 'grow'): Rs a head (1817 prices), share of state places open
# to avarna and to bonded children, girls' access, institutions (Rs a year)
PROGRAMMES = {
    "hold": {"budget": {1838: 0.035, 1847: 0.035}, "open": {"avarna": (0.70, 0.75), "bonded": (0.10, 0.10)},
             "girls": (0.28, 0.30), "rs": {}, "hurt": {}},
    "grow": {"budget": {1838: 0.035, 1847: 0.050}, "open": {"avarna": (0.70, 0.85), "bonded": (0.10, 0.25)},
             "girls": (0.28, 0.36), "rs": {"normal_school": (1841, 8000), "district_english": (1843, 20000)},
             "hurt": {"savarna_conservatives": 0.15}},
    "push": {"budget": {1838: 0.035, 1847: 0.080}, "open": {"avarna": (0.75, 1.0), "bonded": (0.10, 0.50)},
             "girls": (0.30, 0.45), "rs": {"normal_school": (1840, 12000), "district_english": (1841, 30000)},
             "hurt": {"savarna_conservatives": 0.45, "temple_trustees": 0.15}},
}
PROGRAMME = "grow"
# A-Y4: Mappila outbreaks (agrarian unrest engine v1). The real rate under British tenure is measured from
# data/manual/mappila_outbreaks.csv; under Kerala's 1792 settlement (tenants confirmed in occupancy, no British
# court doctrine of absolute jenmi ownership) only a share of the pressure remains, drawn once from this range
TENURE_MULT = (0.2, 0.5)
# A-Y5: missions (presence index): Basel Mission at Tellicherry (1839) and Calicut (1842); Kottayam and LMS continue
MISSIONS = {"travancore": {1837: 0.32, 1847: 0.38}, "cochin": {1837: 0.15, 1847: 0.18},
            "malabar": {1838: 0.01, 1839: 0.02, 1847: 0.06}, "canara": {1837: 0.06, 1847: 0.10}}
# A-Y6: Malayalam print reach among the literate: the state gazette; Bailey's dictionary (1846); Gundert's
# lithographed press at Tellicherry (from c. 1845); the first newspapers (1847)
PRINT = {1837: 0.13, 1841: 0.15, 1845: 0.17, 1847: 0.20}
PRINT_DIV = {"travancore": 1.0, "cochin": 1.0, "malabar": 1.0, "canara": 0.05}
ECON_INDEX = {"avarna": {1837: 0.16, 1847: 0.19}, "bonded": {1837: 0.02, 1847: 0.03}}   # A-Y7: coir, coconut, coffee work
RESERVE_RULE = "cap-works"
AVARNA_OF_LOW = 0.76
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
PHI_BOOST = {1837: 0.02}
# A-Y8: the Resident (user decides; recommended 'treaty'). 'real': Cullen (Resident from Sept 1840) dominates the
# administration, the Dewan is removed in 1842 and the king withdraws from business (legitimacy 1.0 from 1842, as for
# a weak ruler); 'treaty': the king keeps his Dewan and confines the Resident to the treaty's business, which the
# punctual subsidy and the reserve make possible (legitimacy stays 0.8)
RESIDENT = "treaty"
# A-S11: legitimacy. Swathi Thirunal, popular, to his death (Dec 1846; real date kept, R); Uthram Thirunal from 1847
# Review fix: the treaty line has a cost: Madras recognises Uthram Thirunal slowly and grudgingly, and the new king
# takes Cullen's man, Krishna Rao, as Dewan as its price (legitimacy 1.1 in 1847 instead of 1.0)
LEGIT = {**{y: (1.0 if RESIDENT == "real" and y >= 1842 else 0.8) for y in range(1838, 1847)},
         1847: 1.1 if RESIDENT == "treaty" else 1.0}
DISTURBANCE_BELOW = 0.03
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}
# the Kerala troops who meet a Mappila outbreak (a company or two of sepoys; real outbreaks were met by detachments)
OUTBREAK_TROOPS = (60, 200)
# A-Y4d: the political model's 'mappila_tenants' group stands for an organised, many-thousand rising (like 1921); the
# unrest engine's outbreaks are the small martyr bands. They are different events and both are kept.


def slavery_weight(sl, y):
    if not sl["year"] or y < sl["year"]:
        return 0.5
    return sl["weight_now"] + (sl["weight_15y"] - sl["weight_now"]) * min(1.0, (y - sl["year"]) / 15)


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
    sl = SLAVERY[SLAVERY_CHOICE]
    rng_soc = np.random.default_rng(18477)
    with Run("clim", "1838-1847", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    # Mappila outbreaks (unrest engine v1)
    up = unrest.fit()
    with Run("unrest", "1838-1847", 1839, inputs={"tenure_mult_range": TENURE_MULT, "era_rates": {f"{a}-{b}": r for (a, b), r in up.rates.items()}}) as run:
        tm = u(run.rng, TENURE_MULT)
        outbreaks = []
        for y in YEARS:
            for ev in unrest.year_outbreaks(up, y, run.rng, tm):
                ev["troops"] = int(u(run.rng, OUTBREAK_TROOPS))
                outbreaks.append(ev)
        run.save_json("outbreaks", {"tenure_mult": tm, "events": outbreaks})
        run.summary = (f"tenure_mult {tm:.2f}; British-era rate {unrest.era_rate(up, 1840):.2f}/yr -> {unrest.era_rate(up, 1840) * tm:.2f}/yr; "
                       f"outbreaks: " + (", ".join(f"{e['year']} ({e['participants']} men)" for e in outbreaks) or "none"))
        print(run.summary)

    # politics
    sp = params.society()
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    with Run("pol", "1838-1847", 1840, tag=f"{PROGRAMME}-{SLAVERY_CHOICE}-{VAIKUNDAR}", inputs={
            "programme": prog, "slavery": sl, "vaikundar": VAIKUNDAR, "resident": RESIDENT, "legit": LEGIT}) as run:
        rows, events = [], []
        for y in YEARS:
            reforms = list(pk.REFORMS_TO_1837)
            if VAIKUNDAR == "tolerate":
                reforms.append(("savarna_conservatives", 0.15, 1839))
            if sl["year"]:
                reforms += [("jenmis", sl["acute"], sl["year"] + 1), ("nair_chiefs", 0.6 * sl["acute"], sl["year"] + 1)]
            hurt = {"malabar_nobles": 0.35, "jenmis": 0.2, "canara_chiefs": 0.2, "mappila_tenants": 0.1}
            for g, h in pk.standing_hurt(reforms, y).items():          # A-Z9: fading standing hurt
                hurt[g] = hurt.get(g, 0.0) + h
            acute = {}
            for g, h in prog["hurt"].items():
                hurt[g] = hurt.get(g, 0.0) + h
            if VAIKUNDAR == "tolerate" and y == 1838:
                hurt["savarna_conservatives"] += 0.15; acute["savarna_conservatives"] = 0.15
            if sl["year"] and y == sl["year"]:
                hurt["jenmis"] += sl["acute"]; acute["jenmis"] = sl["acute"]
                hurt["nair_chiefs"] += 0.6 * sl["acute"]; acute["nair_chiefs"] = 0.6 * sl["acute"]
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
    with Run("demog", "1838-1847", SEED, shocks=[s["id"] for s in shocks], inputs={"start": START, "phi_slope": PHI_SLOPE,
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
            for (yy, k), n in dead.items():
                if yy == y:
                    d = divs[k]; tot = d.total
                    for g in demography.GROUPS:
                        d.pop[g] -= n * d.pop[g] / tot
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1848", {k: d.total for k, d in divs.items()})
        run.save_json("jan1848_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1848: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    prev = pd.read_csv(PRIOR_ECON)
    arrears, reserve = float(prev.arrears_rs.iloc[-1]), float(prev.reserve_rs.iloc[-1])
    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": {}, "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    m1825 = economy.capacity_path(1792, [1825], 0.45, 10)[1825]
    for y in YEARS:
        cap["malabar"][y] = 1 - (1 - m1825) * 0.5 ** ((y - 1825) / 5)
    INST_1837 = {"english_school": (1834, 3600), "college": (1836, 15000), "press": (1834, 15000), "observatory": (1836, 20000),
                 "hospital": (1836, 15000), "survey": (1832, 25000)}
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
        schools = interp(prog["budget"], y) * pscale * sum(pops.loc[y, k] for k in rev)
        inst = sum(rs for (sy, rs) in list(INST_1837.values()) + list(prog["rs"].values()) if y >= sy)
        works = 0.01 * total + 160000 + inst
        available = total - ORD_SHARE * total - schools - works
        paid = min(SUB_FIXED + arrears, max(available, 0.0)); arrears = SUB_FIXED + arrears - paid
        surplus = available - paid
        revs.append(total)
        reserve, works_extra = pk.capped_reserve(reserve, surplus, revs)   # A-Y9: cap on the 5-year mean revenue
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": SUB_FIXED,
                     "schools_rs": schools, "institutions_rs": inst, "arrears_rs": arrears, "surplus_rs": surplus,
                     "public_works_rs": works_extra, "reserve_rs": reserve})
    fr = pd.DataFrame(rows)
    with Run("econ", "1838-1847", SEED, inputs={"programme": prog, "reserve_rule": RESERVE_RULE,
                                                "reserve_start": "reserve_rs at end-1837"}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"revenue 1838 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1847 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"schools 1847 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; institutions Rs {fr.institutions_rs.iloc[-1]/1e5:.2f} lakh; "
                       f"public works from the reserve Rs {fr.public_works_rs.sum()/1e5:.0f} lakh; reserve end-1847 Rs {reserve/1e5:.0f} lakh")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(2).to_string())

    st = pk.load_state(PRIOR_SOC)
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        t = (y - 1838) / 9
        op_av = prog["open"]["avarna"][0] + t * (prog["open"]["avarna"][1] - prog["open"]["avarna"][0])
        op_bd = prog["open"]["bonded"][0] + t * (prog["open"]["bonded"][1] - prog["open"]["bonded"][0])
        for d in st["in_force"]:
            pa = st["partial"].setdefault(d, {})
            pa["school_exclusion"] = 1 - (AVARNA_OF_LOW * op_av + (1 - AVARNA_OF_LOW) * op_bd)
            pa["slavery"] = slavery_weight(sl, y)
        policy = {}
        for d in g:
            mis = interp(MISSIONS[d], y)
            pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
            econ = {s: interp(ECON_INDEX[s], y) for s in ECON_INDEX}
            policy[d] = {"econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1,
                         "print_reach": interp(PRINT, y) * PRINT_DIV[d],
                         "state_rs": interp(prog["budget"], y) * pscale * sum(g[d].values()),
                         "open": {"avarna": op_av, "bonded": op_bd}, "girls": prog["girls"][0] + t * (prog["girls"][1] - prog["girls"][0]),
                         "haz_mult": {"avarna": 1.5} if (VAIKUNDAR == "arrest" and d == "travancore" and y <= 1840) else {}}
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        srows += r; sev += e
    sdf = pd.DataFrame(srows)
    with Run("soc", "1838-1847", SEED, inputs={"rng_seed": 18477, "programme": PROGRAMME, "slavery": SLAVERY_CHOICE,
                                               "vaikundar": VAIKUNDAR, "missions": MISSIONS, "print": PRINT, "econ": ECON_INDEX}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1848.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1847 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; avarna men (Trav) {last.loc['travancore', 'lit_m_avarna']:.1%}; bonded men {last.loc['travancore', 'lit_m_bonded']:.1%}; "
                       f"disabilities {last.disabilities.round(2).to_dict()}; salience {last.salience.round(2).to_dict()}; "
                       f"identity {last.identity.round(3).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
