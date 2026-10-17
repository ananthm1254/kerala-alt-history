"""Period 1798-1807: Dharma Raja's death and the young Balarama Varma; the fall of Kesavadas; Nampoothiri's levies
and Velu Thampi's rise; the Fourth Mysore War and the Canara cession (1799, anchor E7); Pazhassi Raja (E6) under the
karyakkar settlement; the 1804 Nair brigade mutiny; the 1805 subsidiary treaty (anchor E8) and the subsidy; the
first LMS converts (1806); society engine.

Run from sim/:  PYTHONPATH=. python3 periods/y1798_1807.py [--canon]
Assumptions are A-U* (register in sim/ENGINES.md). Real anchors in research/real-1788-1799.md, research/real-1800-1817.md.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from kerala_sim import params, shocks as shk
from kerala_sim import periodkit as pk
from kerala_sim.engines import climate, demography, economy, military, society
from kerala_sim.runlog import Run

SEED = 1798
YEARS = list(range(1798, 1808))
START = "runs/demog-1788-1797-s1788/jan1798_groups.json"
PRIOR_CLIM = "runs/clim-1788-1797-s1788/monsoon.csv"
PRIOR_POL = "runs/pol-1788-1797-karyakkar-modest-s1792/grievance.csv"
PRIOR_SOC = "runs/soc-1788-1797-s1788/state_jan1798.json"
PRIOR_SUBSIDY = 240310          # drawn in econ-1788-1797-s1788 (A-T7)
CPI_WINDOW = 5
LOSER_CAP = 0.5
u = pk.u

# --- A-U1: the political line after Kesavadas (user decides; recommended 'centralise', the real path)
LINES = {
    "rescind": "palace faction rescinds the salaried service and arsenal; chiefs restored",
    "centralise": "programme kept; Velu Thampi centralises revenue harshly from 1802 (real path)",
    "co-opt": "programme kept; a council of chiefs shares appointments (slower reform, less grievance)",
}
LINE = "centralise"
# A-U2: grievance inputs by year and group (hurt per year in force). Real causes: Nampoothiri's forced levies
# (1799, until he falls), Velu Thampi's centralisation (from 1802), the 1804 allowance cut, subsidy taxation (1805+).
def hurt_schedule(line: str, y: int, nampoothiri_in: bool) -> dict:
    h = {}
    def add(g, v):
        h[g] = h.get(g, 0.0) + v
    if line != "rescind":
        add("nair_chiefs", 0.3 if line == "centralise" else 0.15)          # programme (modest) continues
    if y in (1799, 1800) and nampoothiri_in:
        add("people", 1.0)                                                  # forced levies on tahsildars and ryots
    if y >= 1802 and line == "centralise":
        add("nair_chiefs", 0.25); add("officials", 0.5)                      # Velu Thampi: audits, punishments
    if y == 1804:
        add("nair_brigade", 1.5 if line != "rescind" else 0.8)             # allowance cut (real)
    if y >= 1805:
        add("people", 0.3)                                                  # taxes for the subsidy
    add("malabar_nobles", 0.35); add("jenmis", 0.35); add("mappila_tenants", 0.1)  # karyakkar settlement (A-T8, D3)
    if y >= 1800:
        add("canara_chiefs", 0.2)                                           # direct settlement in Canara
    if y <= 1805:
        add("cochin_chiefs", 0.4)                                           # Sakthan Thampuran at Thrissur (d. Sep 1805), A-T13
    return h
LEGIT = {y: 1.3 for y in YEARS}
ACUTE_GROUPS = ("people", "nair_brigade")           # sudden blows: the levies, the allowance cut                     # A-U3: a 16-year-old king ruled by palace factions
# A-U4: what an event means. 'people' -> a march on the capital (real 1799), dismisses the minister responsible;
# 'nair_brigade' -> mutiny fought against the subsidiary force; chiefs/nobles/jenmis -> armed conspiracy (small rising)
MUTINY = {"regular": (2000, 4000), "irregular": (4000, 8000)}
SUBSIDIARY_FORCE = {"regular_european": (2500, 4000), "regular": (1000, 2000)}      # Company force + loyal troops
RISING = {"irregular": (1000, 5000), "regular": (0, 500)}
LOYAL_LOCAL = {"regular": (2000, 4000), "irregular": (2000, 5000)}
# A-U5: Pazhassi (continues A-T10). If he rises, a Wayanad guerrilla war: each year P(killed or captured) 0.12-0.25,
# P(negotiated return as karyakkar) 0.10-0.20 (karyakkar settlement); field force 2,000-4,000 drilled; losses 150-400/yr
PZ_KILL = (0.12, 0.25)
PZ_DEAL = (0.10, 0.20)
PZ_FORCE = {"regular": (2000, 4000)}
PZ_LOSS = (150, 400)
# A-U6: Fourth Mysore War contingent (Feb-May 1799): 3,000-5,000 drilled + 2,000-4,000 irregular, 4 months, losses 2-5%
MW4 = {"regular": (3000, 5000), "irregular": (2000, 4000)}
MW4_LOSS = (0.02, 0.05)
# A-U7: Canara from 1799: direct settlement on Munro's ryotwari lines (no rajas survived Tipu); capacity 0.45, half-life 10.
CANARA_CAP = (0.45, 10)
# A-U8: Catholic captives return to Canara in 1799 (modelled survivors, demog-1778-1787-s1778 deportation.json)
CAPTIVES = 7609
# A-U9: 1805 subsidy, sized by the Company to the kingdom: 20-30% of the previous year's gross revenue (real: ~Rs 8 lakh,
# ~27% of Travancore's ~Rs 30 lakh). Arrears accumulate when net revenue after ordinary costs cannot pay it.
SUB_SHARE = (0.20, 0.30)
ORDINARY_COSTS = (0.70, 0.78)    # A-U10: share of gross revenue spent on the court, temples, officials, army (before subsidy);
                                 # calibrated so that real Travancore (Rs ~30 lakh, subsidy ~Rs 8 lakh) runs Rs ~6.6 lakh of arrears by 1807
# A-U11: LMS mission in south Travancore from 1806 (Ringeltaube): converts/mission presence index for avarna there
MISSION_PATH = {1806: 0.02, 1807: 0.04}
ECON_INDEX = {"avarna": 0.1, "bonded": 0.0}
HUZUR_SCHOOL_RS = 3000
GARRISON = {"regular": 2000, "irregular": 3000}
COST_RS_MONTH = {"regular": 3.0, "irregular": 1.5}


def politics(rng, line, years, G0, pz_G0, pz_revolt0):
    sp = params.society()
    G, rows, events = dict(G0), [], []
    namp_in = True
    pz_G, pz_state = pz_G0, ("revolt" if pz_revolt0 else "loyal")
    for y in years:
        hurt = hurt_schedule(line, y, namp_in)
        G = society.grievance_step(sp, G, hurt)
        acute = {g: hurt.get(g, 0.0) for g in ACUTE_GROUPS}
        haz = {g: society.revolt_hazard(sp, v, LEGIT[y], acute.get(g, 0.0)) for g, v in G.items()}
        for g, h in sorted(haz.items()):
            if rng.random() < h:
                ev = {"year": y, "group": g, "hazard": h}
                if g == "people" and y in (1799, 1800):
                    namp_in = False
                    ev["effect"] = "march on the capital; the Dewan dismissed"
                    G["people"] = 0.0
                events.append(ev)
        if pz_state == "loyal":
            pz_G = pz_G * (1 - sp.decay) + 0.2
            h = society.revolt_hazard(sp, pz_G, 1.0) * 2.0
            if rng.random() < h:
                pz_state = "revolt"
                events.append({"year": y, "group": "pazhassi", "hazard": h, "effect": "rises in Wayanad"})
        elif pz_state == "revolt":
            r = rng.random()
            if r < u(rng, PZ_KILL):
                pz_state = "killed"
                events.append({"year": y, "group": "pazhassi", "effect": "killed or captured"})
            elif r < u(rng, PZ_KILL) + u(rng, PZ_DEAL):
                pz_state = "reconciled"
                events.append({"year": y, "group": "pazhassi", "effect": "negotiated return as karyakkar"})
        rows.append({"year": y, **{f"G_{g}": v for g, v in G.items()}, **{f"h_{g}": v for g, v in haz.items()},
                     "pazhassi": pz_state, "nampoothiri_in": namp_in})
    return pd.DataFrame(rows), events


def fight(rng, kind):
    p = params.military()
    if kind == "mutiny":
        a = {"regular": u(rng, MUTINY["regular"]), "irregular": u(rng, MUTINY["irregular"])}
        d = {"regular": u(rng, SUBSIDIARY_FORCE["regular"]), "regular_european": u(rng, SUBSIDIARY_FORCE["regular_european"]),
             "irregular": 0.0, "fortified": False}
    else:
        a = {"regular": u(rng, RISING["regular"]), "irregular": u(rng, RISING["irregular"])}
        d = {"regular": u(rng, LOYAL_LOCAL["regular"]), "irregular": u(rng, LOYAL_LOCAL["irregular"]), "fortified": False}
    r = military.resolve(a, d, p, rng, LOSER_CAP)
    return {"kind": kind, "rebels": a, "state": d, **r}


def mc(n=2000):
    """P(events) over 1798-1807 by political line."""
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G0 = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    out = []
    for line in LINES:
        rng = np.random.default_rng(17988)
        c = {"people": 0, "nair_brigade": 0, "nair_chiefs": 0, "officials": 0, "pazhassi": 0, "malabar": 0, "n_events": 0}
        for _ in range(n):
            _, ev = politics(rng, line, YEARS, G0, float(pol0.pazhassi_G), bool(pol0.pazhassi_revolt))
            gs = {e["group"] for e in ev}
            for g in ("people", "nair_brigade", "nair_chiefs", "officials"):
                c[g] += g in gs
            c["pazhassi"] += any(e["group"] == "pazhassi" and e.get("effect") == "rises in Wayanad" for e in ev)
            c["malabar"] += bool(gs & {"malabar_nobles", "jenmis", "mappila_tenants"})
            c["n_events"] += len([e for e in ev if e["group"] != "pazhassi"])
        out.append({"line": line, **{k: (v / n if k != "n_events" else v / n) for k, v in c.items()}})
    return pd.DataFrame(out)


def main(canon: bool):
    sens = mc()
    print(sens.round(3).to_string())
    if not canon:
        return
    rng_soc = np.random.default_rng(18077)

    with Run("clim", "1798-1807", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G0 = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    with Run("pol", "1798-1807", 1799, tag=LINE, inputs={"line": LINES[LINE], "legit": 1.3, "prior": PRIOR_POL,
                                                         "pz": {"kill": PZ_KILL, "deal": PZ_DEAL}}) as run:
        pol, events = politics(run.rng, LINE, YEARS, G0, float(pol0.pazhassi_G), bool(pol0.pazhassi_revolt))
        fights = []
        for e in events:
            if e["group"] == "nair_brigade":
                fights.append({"year": e["year"], **fight(run.rng, "mutiny")})
            elif e["group"] in ("nair_chiefs", "malabar_nobles", "jenmis", "canara_chiefs", "officials", "mappila_tenants"):
                fights.append({"year": e["year"], "group": e["group"], **fight(run.rng, "rising")})
        run.save_table("grievance", pol); run.save_table("sensitivity", sens)
        run.save_json("events", events); run.save_json("fights", fights)
        run.summary = (f"[{LINE}] events: " + ("; ".join(f"{e['year']} {e['group']}" + (f" ({e['effect']})" if 'effect' in e else "")
                                                   for e in events) or "none")
                       + "; fights: " + ("; ".join(f"{f['year']} {f['kind']} {'rebels win' if f['a_won'] else 'suppressed'}"
                                                  f" (P={f['p_a']:.2f}, rebels {f['casualties_a']}, state {f['casualties_b']})" for f in fights) or "none"))
        print(run.summary)
    pz_years = [int(r.year) for r in pol.itertuples() if r.pazhassi == "revolt"]

    with Run("mil", "1798-1807", 1799, tag="fourth-mysore-war", inputs={"force": MW4, "loss": MW4_LOSS}) as run:
        f4 = {k: u(run.rng, v) for k, v in MW4.items()}
        l4 = u(run.rng, MW4_LOSS)
        mw4_cas = int((f4["regular"] + f4["irregular"]) * l4)
        pz_loss = {y: u(run.rng, PZ_LOSS) for y in pz_years}
        pzf = {k: u(run.rng, v) for k, v in PZ_FORCE.items()}
        run.save_json("force", {"mw4": f4, "loss": l4, "casualties": mw4_cas, "pazhassi_years": pz_years,
                                "pazhassi_losses": pz_loss, "pazhassi_force": pzf})
        run.summary = (f"Fourth Mysore War contingent {f4['regular']:,.0f} + {f4['irregular']:,.0f}; {mw4_cas} dead or invalided; "
                       f"Wayanad war years {pz_years or 'none'}")
        print(run.summary)

    # ---------------- demography
    shocks = shk.load(["real"])
    start = json.load(open(START))
    fight_dead = {}
    for f in fights:
        fight_dead[f["year"]] = fight_dead.get(f["year"], 0) + f["casualties_a"] + f["casualties_b"]
    with Run("demog", "1798-1807", SEED, shocks=[s["id"] for s in shocks],
             inputs={"start": START, "captives_return_1799": CAPTIVES, "fight_dead": fight_dead, "mw4": mw4_cas,
                     "pazhassi_losses": pz_loss}) as run:
        dp = params.demography()
        divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
        rows = []
        for y in YEARS:
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + pk.food_shocks(y, anom, can)))
            if y == 1799:
                divs["canara"].pop["christian"] += CAPTIVES
            dead = {"travancore": fight_dead.get(y, 0) + (mw4_cas if y == 1799 else 0)}
            if y in pz_loss:
                dead["malabar"] = pz_loss[y]
            for k, n in dead.items():
                d = divs[k]; tot = d.total
                for g in demography.GROUPS:
                    d.pop[g] -= n * d.pop[g] / tot
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1808", {k: d.total for k, d in divs.items()})
        run.save_json("jan1808_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1808: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    # ---------------- economy, subsidy and arrears
    cap_c = economy.capacity_path(1764, YEARS)
    cap_m = economy.capacity_path(1792, YEARS, start=0.45, half_life=10)
    cap_k = economy.capacity_path(1799, YEARS, start=CANARA_CAP[0], half_life=CANARA_CAP[1])
    share = u(np.random.default_rng(1805), SUB_SHARE)
    ord_share = u(np.random.default_rng(1806), ORDINARY_COSTS)
    real_extra = [s for s in shk.load(["real"]) if s["id"] == "subsidy-1805"][0]["value"]
    rows, arrears, prev_total = [], 0.0, None
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y]))
        rk = min(1.0, economy.rice_output_index(can[y]))
        px = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel(1757)
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), cpi_window=CPI_WINDOW) * ri,
               "cochin": economy.revenue(pops.loc[y, "cochin"], y, params.fiscal(), cap=cap_c[y], cpi_window=CPI_WINDOW) * ri,
               "malabar": economy.revenue(pops.loc[y, "malabar"], y, params.fiscal(), cap=cap_m[y], cpi_window=CPI_WINDOW) * ri,
               "canara": economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap_k[y], cpi_window=CPI_WINDOW) * rk if y >= 1800 else 0.0}
        total = sum(rev.values())
        if LINE == "rescind":
            prog = 0.0
        else:
            prog = 160000                     # contract rupees (review fix: not CPI-scaled)
        if y == 1805:           # A-U9b: fixed by the treaty at 1805 (sized on 1804 revenue), not re-indexed yearly
            sub_1805 = max(share * (prev_total or total), PRIOR_SUBSIDY + real_extra)
        sub = PRIOR_SUBSIDY if y < 1805 else sub_1805
        war = px * (4 * (f4["regular"] * 3.0 + f4["irregular"] * 1.5) if y == 1799 else 0.0)
        war += px * 12 * pzf["regular"] * 3.0 if y in pz_years else 0.0
        ordinary = ord_share * total
        available = total - ordinary - prog - war
        paid = min(sub + arrears, max(available, 0.0))
        arrears = sub + arrears - paid
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "ordinary_rs": ordinary,
                     "programme_rs": prog, "war_rs": war, "subsidy_due_rs": sub, "subsidy_paid_rs": paid,
                     "arrears_rs": arrears, "surplus_rs": available - paid})
        prev_total = total
    fr = pd.DataFrame(rows)
    with Run("econ", "1798-1807", SEED, inputs={"line": LINE, "sub_share": share, "real_extra_1805": real_extra,
                                                "ordinary_costs_share": ord_share, "canara_cap": CANARA_CAP,
                                                "cpi_window": CPI_WINDOW}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"revenue 1798 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1807 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"1805 subsidy Rs {fr.subsidy_due_rs.iloc[7]/1e5:.1f} lakh ({share:.0%} of revenue); ordinary costs {ord_share:.0%}; arrears end-1807 Rs {arrears/1e5:.1f} lakh")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(2).to_string())

    # ---------------- society
    sp = params.society()
    st = pk.load_state(PRIOR_SOC)
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        trav = {"econ": ECON_INDEX,
                "converts": {"avarna": MISSION_PATH.get(y, 0.0)}, "mission": MISSION_PATH.get(y, 0.0) * 0.1}
        policy = {"travancore": trav, "cochin": {"econ": ECON_INDEX}, "malabar": {"econ": ECON_INDEX}, "canara": {"econ": ECON_INDEX}}
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        srows += r; sev += e
    sdf = pd.DataFrame(srows)
    with Run("soc", "1798-1807", SEED, inputs={"prior": PRIOR_SOC, "mission_path": MISSION_PATH, "econ": ECON_INDEX}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1808.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1807 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; caste agitations: {len(sev)}" + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
