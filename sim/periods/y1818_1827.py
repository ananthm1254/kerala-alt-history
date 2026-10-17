"""Period 1818-1827: the regency of Gowri Parvathi Bayi; cholera (1818-19); missions and the CMS press (1821, the first
Malayalam printing in Kerala); the rescript schools growing; girls' schooling; an English class at the Huzur school;
a slaves' protection regulation; the Malabar resurvey and roads; the Channar upper-cloth agitations (1822, 1827).

Run from sim/:  PYTHONPATH=. python3 periods/y1818_1827.py [--canon]
Assumptions are A-W* (register in sim/ENGINES.md). Real anchors in research/real-1818-1837.md.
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

SEED = 1818
YEARS = list(range(1818, 1828))
PRIOR = "1808-1817"
START = f"runs/demog-{PRIOR}-s1808/jan1818_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1808/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1808/state_jan1818.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1808/fiscal.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-funded-open-s1811/grievance.csv"
_e = yaml.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
ORD_SHARE, SUB_SHARE = float(_e["ordinary_costs_share"]), float(_e["sub_share"])
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
u = pk.u

# A-W1: cholera 1818-19 (first pandemic reached the Malabar coast Sept 1818; Kerala deaths unknown):
# excess mortality 0.4-1.2% in 1818 and half that in 1819, all divisions; PHI does not protect (no germ theory)
CHOLERA = (0.004, 0.012)
# A-W2: rescript budget path (user decides; recommended 'grow'): Rs a head (1817 prices)
BUDGETS = {"hold": {1818: 0.012, 1827: 0.012}, "grow": {1818: 0.012, 1827: 0.020}, "push": {1818: 0.015, 1827: 0.035}}
BUDGET = "grow"
OPEN = {"avarna": (0.35, 0.50), "bonded": (0.0, 0.0)}      # share of state places open, 1818 -> 1827 (grow)
GIRLS = (0.10, 0.18)                                      # A-W3: state girls' classes from 1820 + mission girls' schools
# A-W4: missions (presence index; mission places = 0.1 x index): LMS south Travancore, CMS central, Basel later
MISSIONS = {"travancore": {1818: 0.14, 1827: 0.25}, "cochin": {1818: 0.03, 1827: 0.10}, "malabar": {1818: 0.0, 1827: 0.01},
            "canara": {1818: 0.0, 1827: 0.01}}
# A-W5: Malayalam print reach among the literate: CMS press from 1821; school-books printed for the state from 1824 (◆)
PRINT = {1820: 0.0, 1821: 0.01, 1824: 0.03, 1827: 0.06}
# A-W6: slaves' protection regulation 1824 (◆): registration, families not to be parted, access to courts.
# Treated as halving the 'slavery' disability's weight; grievance 0.4 a year to the jenmis for 3 years
SLAVE_REG_YEAR = 1824
# A-W7: Malabar resurvey 1822-26: Malabar capacity gap closes twice as fast from 1826; cost Rs 1 lakh a year; jenmi grievance 0.2
# A-W8: roads 1823-27 (Trivandrum-Quilon-Alappuzha-Kottayam and Calicut-Cannanore): Rs 0.8 lakh a year
ECON_INDEX = {"avarna": 0.14, "bonded": 0.01}             # coir, toddy, trade, coffee estates (A-S18)
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
LEGIT = {y: 1.25 for y in YEARS}                          # A-S11: regency for a minor, backed by the Resident (as 1815-17)
STANDING = 0.3                                            # A-V4b
DISTURBANCE_BELOW = 0.03                                  # A-V13
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}
SUB_FLOOR = 240310 + 401655
P_MIL = params.military()


def fight_rising(rng):
    reb = {k: u(rng, v) for k, v in RISING["rebels"].items()}
    co = {k: u(rng, v) for k, v in RISING["company"].items()}; co["irregular"] = 0.0
    r = military.resolve({**reb, "mods": 1.0}, {**co, "fortified": False}, P_MIL, rng, 0.5)
    return {"rebels_win": r["a_won"], "p_rebels": r["p_a"], "rebel_cas": r["casualties_a"], "company_cas": r["casualties_b"]}


def interp(path, y):
    xs = sorted(path); return float(np.interp(y, xs, [path[x] for x in xs]))


def phi(div, y):
    s, k = PHI_SLOPE[div]; return max(0.0, (y - s) * k)


def main(canon: bool):
    if not canon:
        print("use --canon"); return
    rng_soc = np.random.default_rng(18277)
    with Run("clim", "1818-1827", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    with Run("epi", "1818-1827", 1818, inputs={"cholera": CHOLERA}) as run:
        ch = u(run.rng, CHOLERA)
        run.save_json("cholera", {"1818": ch, "1819": ch / 2})
        run.summary = f"Cholera excess mortality 1818 {ch:.2%}, 1819 {ch/2:.2%}"
        print(run.summary)

    shocks = shk.load(["real"]) + [{"id": f"cholera-{y}", "years": [y], "engine": "demography", "target": "excess_mortality",
                                    "op": "add", "value": v, "kind": "sim"} for y, v in ((1818, ch), (1819, ch / 2))]
    start = json.load(open(START))
    with Run("demog", "1818-1827", SEED, shocks=[s["id"] for s in shocks], inputs={"start": START, "phi_slope": PHI_SLOPE}) as run:
        dp = params.demography()
        divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
        rows = []
        pp = {d: (lambda y, d=d: phi(d, y)) for d in divs}
        for y in YEARS:
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + pk.food_shocks(y, anom, can), phi_path=pp))
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1828", {k: d.total for k, d in divs.items()})
        run.save_json("jan1828_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1828: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    # economy
    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": economy.capacity_path(1792, YEARS, 0.45, 10),
           "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    for y in YEARS:                                        # A-W7: resurvey halves the half-life from 1826
        if y >= 1826:
            cap["malabar"][y] = 1 - (1 - cap["malabar"][1825]) * 0.5 ** ((y - 1825) / 5)
    prev = pd.read_csv(PRIOR_ECON)
    arrears, prev_total = float(prev.arrears_rs.iloc[-1]), float(prev.total_rs.iloc[-1])
    rows = []
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y])); rk = min(1.0, economy.rice_output_index(can[y]))
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), cpi_window=CPI_WINDOW) * ri}
        for k in ("cochin", "malabar"):
            rev[k] = economy.revenue(pops.loc[y, k], y, params.fiscal(), cap=cap[k][y], cpi_window=CPI_WINDOW) * ri
        rev["canara"] = economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap["canara"][y], cpi_window=CPI_WINDOW) * rk
        total = sum(rev.values())
        sub = SUB_FIXED                    # A-U9b: the 1805 treaty sum (review-cycle fix: was re-indexed to revenue yearly)
        pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel(1817)
        schools = interp(BUDGETS[BUDGET], y) * pscale * sum(pops.loc[y, k] for k in rev)
        works = (100000 if 1822 <= y <= 1826 else 0) + (80000 if 1823 <= y <= 1827 else 0) + 0.01 * total + 160000
        available = total - ORD_SHARE * total - schools - works
        paid = min(sub + arrears, max(available, 0.0)); arrears = sub + arrears - paid
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": sub,
                     "schools_rs": schools, "works_rs": works, "arrears_rs": arrears, "surplus_rs": available - paid})
        prev_total = total
    fr = pd.DataFrame(rows)
    with Run("econ", "1818-1827", SEED, inputs={"budget": BUDGETS[BUDGET], "ord_share": ORD_SHARE, "sub_share": SUB_SHARE,
                                                "resurvey": "A-W7", "roads": "A-W8"}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"revenue 1818 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1827 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"schools 1827 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; arrears end-1827 Rs {arrears/1e5:.1f} lakh")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(2).to_string())

    # politics (grievance from reforms; legitimacy 1.0 under the regency)
    sp = params.society()
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    with Run("pol", "1818-1827", 1822, tag=BUDGET, inputs={"budget": BUDGET, "slave_reg": SLAVE_REG_YEAR}) as run:
        rows, events = [], []
        for y in YEARS:
            # standing grievances (A-V4b): devaswom takeover 0.8, open rescript 0.3+0.6, courts 0.2, slave-trade ban 0.3,
            # ornaments 0.2, caste taxes 0.1, all at 30%; plus the settlements in Malabar and Canara
            hurt = {"malabar_nobles": 0.35, "jenmis": 0.2 + STANDING * 0.3, "canara_chiefs": 0.2,
                    "temple_trustees": STANDING * (0.8 + 0.3), "nair_chiefs": STANDING * 0.2, "officials": STANDING * 0.2,
                    "savarna_conservatives": STANDING * (0.6 + 0.2 + 0.1) * (1.5 if BUDGET == "push" else 1.0)}
            if y == 1818:                                 # the 1818 extension of school openness is a new blow
                hurt["savarna_conservatives"] += 0.15
            if SLAVE_REG_YEAR <= y < SLAVE_REG_YEAR + 3:
                hurt["jenmis"] += 0.4 if y == SLAVE_REG_YEAR else STANDING * 0.4
            if 1822 <= y <= 1826:
                hurt["jenmis"] += 0.2                     # the Malabar resurvey
            acute = {"jenmis": 0.4 if y == SLAVE_REG_YEAR else 0.0, "savarna_conservatives": 0.15 if y == 1818 else 0.0}
            G = society.grievance_step(sp, G, hurt)
            for g, v in sorted(G.items()):
                h = society.revolt_hazard(sp, v, LEGIT[y], acute.get(g, 0.0))
                if run.rng.random() < h:
                    ev = {"year": y, "group": g, "hazard": h}
                    if h < DISTURBANCE_BELOW:
                        ev["kind"] = "disturbance"
                    else:
                        ev.update(kind="rising", **fight_rising(run.rng))
                    events.append(ev)
            rows.append({"year": y, **{f"G_{g}": v for g, v in G.items()}})
        run.save_table("grievance", pd.DataFrame(rows)); run.save_json("events", events)
        run.summary = "events: " + (", ".join(f"{e['year']} {e['group']} {e['kind']} (h={e['hazard']:.3f})"
                                              + (f" {'rebels win' if e.get('rebels_win') else 'suppressed'}" if e['kind'] == 'rising' else "")
                                              for e in events) or "none")
        print(run.summary)

    # society
    st = pk.load_state(PRIOR_SOC)
    st.setdefault("partial", {})
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        for d in st["in_force"]:
            pa = st["partial"].setdefault(d, {})
            pa["school_exclusion"] = 1 - (OPEN["avarna"][0] + (y - 1818) / 9 * (OPEN["avarna"][1] - OPEN["avarna"][0]))
            if y == SLAVE_REG_YEAR:
                pa["slavery"] = 0.5
        t = (y - 1818) / 9
        policy = {}
        for d in g:
            mis = interp(MISSIONS[d], y)
            pscale = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel(1817)
            policy[d] = {"econ": ECON_INDEX, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1,
                         "state_rs": interp(BUDGETS[BUDGET], y) * pscale * sum(g[d].values()),
                         "open": {"avarna": OPEN["avarna"][0] + t * (OPEN["avarna"][1] - OPEN["avarna"][0]), "bonded": 0.0},
                         "girls": GIRLS[0] + t * (GIRLS[1] - GIRLS[0]) if y >= 1820 else 0.10,
                         "print_reach": interp(PRINT, y)}
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        srows += r; sev += e
    sdf = pd.DataFrame(srows)
    with Run("soc", "1818-1827", SEED, inputs={"budget": BUDGETS[BUDGET], "open": OPEN, "girls": GIRLS, "missions": MISSIONS,
                                               "print": PRINT, "slave_reg": SLAVE_REG_YEAR}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1828.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1827 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; Ezhava-Tiyya men (Trav) {last.loc['travancore', 'lit_m_avarna']:.1%}; disabilities {last.disabilities.round(2).to_dict()}; "
                       f"identity {last.identity.round(3).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
