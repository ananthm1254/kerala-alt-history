"""Period 1778-1787 (APPROVED 2026-10-17, canon policy: ally): the Second Anglo-Mysore War on the Malabar coast
(1779-84) and Travancore's stance, Tipu's deportation of the Canara Christians (1784), Malabar war losses,
revenue, climate, population.

Run from sim/:  PYTHONPATH=. python3 periods/y1778_1787.py [--canon]
Assumptions are A-R*. Real anchors: Abington takes Calicut 13 Feb 1782; Makhdum Ali beaten at Tirurangadi
(April 1782); Fullarton's Dindigul-Palghat-Coimbatore campaign (1783), which Travancore troops joined
(Kerala Museum citing the Travancore State Manual); Treaty of Mangalore 11 Mar 1784 (status quo ante, Travancore
named as a Company ally); deportation of Canara's Christians from 24 Feb 1784 (~60,000, Tipu's own figure).
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from kerala_sim import params, shocks as shk
from kerala_sim.engines import climate, demography, economy, military
from kerala_sim.runlog import Run

SEED = 1778
PRIOR_CLIM = "runs/clim-1768-1777-s1768/monsoon.csv"   # block 59 (1770-99) epoch carried over (review fix)
MC_SEED = 17778
MOB_SEED = 1780
N_MC = 5000
LOSER_CAP = 0.5            # A-M6
YEARS = list(range(1778, 1788))
START = "runs/demog-1768-1777-refuse-s1768/jan1778_groups.json"

# --- assumptions (logged) -------------------------------------------------------------------
# A-R1: Travancore's stance in the Second Anglo-Mysore War (user decides):
POLICIES = {"ally": "Company ally: contingent joins Fullarton's 1783 campaign (real); no conquests of its own",
            "ally-retake": "as 'ally', plus a 1782 campaign to retake Chettuva and the Cranganore lands "
                           "(handed back under the 1784 status-quo treaty)",
            "neutral": "no contingent, no campaign"}
# A-R2: contingent with Fullarton, mid-1783 to early 1784 (Dindigul, Palghat, Coimbatore): size and losses unknown
CONTINGENT = {"regular": (1000, 2000), "irregular": (1000, 2000)}
CONTINGENT_MONTHS = {1783: 5, 1784: 1}   # Fullarton halted late Nov 1783 by the Madras commissioners
CONTINGENT_LOSS = (0.02, 0.06)            # dead and invalided, no separate battle sim (Fullarton's real successes, R)
# A-R3: 1782 retake campaign, Feb-Apr 1782 (dry season, after Calicut falls and Makhdum Ali's army is destroyed)
RETAKE_FORCE = {"regular": (3000, 5000), "irregular": (6000, 12000)}
CHETTUVA = {"regular": (300, 1000), "irregular": (1000, 3000)}        # small fort, fortified
CRANGANORE_LANDS = {"regular": (500, 1500), "irregular": (2000, 5000)}  # field detachment
MYSORE_GARRISON_EUROPEAN_LED_P = 0.2      # French officers were with the main armies, rarely with coastal garrisons
TRAV_EUROPEAN_LED = False                 # A-P4 carried forward (user to review)
RETAKE_MONTHS = 3
# A-R4: Malabar war losses 1780-82 (Tellicherry siege, Calicut, Tirurangadi, Humberstone and Tipu at Ponnani):
# 0.3-1.0% of the population dead or fled, spread evenly over 3 years (unsourced, cf. A-P6)
MALABAR_WAR_LOSS = (0.003, 0.010)
MALABAR_WAR_YEARS = [1780, 1781, 1782]
# A-R5: Canara 1783 campaign (Bednore, Mangalore sieges): 0.2-0.5% excess deaths; 1784 deportation removes 70-90% of
# the modelled Canara Christians (deported to Seringapatam; survivors return after 1799 - storyline).
# NOTE: the modelled Canara Christian count (~13,000) is far below real estimates for 1784 (Tipu: ~60,000, all Canara);
# the 1757 shares were back-projected from post-deportation censuses. Flagged for the user; not patched here.
CANARA_WAR_1783 = (0.002, 0.005)
DEPORTED_FRAC = (0.7, 0.9)
# A-R6: escapees from the deportation, 1784. Malabar is Mysore's, so the exits are by sea: most to British
# Tellicherry (in the Malabar division), fewer on to the Cochin division and Travancore (ports, Syrian and Latin churches)
ESCAPEES = (500, 3000)
ESCAPEE_SPLIT = {"malabar": 0.5, "cochin": 0.3, "travancore": 0.2}
MARCH_MORTALITY = 1 / 3      # ~20,000 of ~60,000 died on the march (real); survivors held at Seringapatam until 1799
# A-R7: wartime mobilisation on Nedumkotta and at Thrissur, 1780-84 (Mysore armies next door), all policies
MOBILISATION = {"regular": (1000, 2000), "irregular": (2000, 4000)}
MOBILISATION_YEARS = range(1780, 1785)
GARRISON = {"regular": 2000, "irregular": 3000}
COST_RS_MONTH = {"regular": 3.0, "irregular": 1.5}    # A-F3, CPI-indexed (A-F3b)
CPI_WINDOW = 5     # A-F6: revenue and costs follow a 5-year trailing mean CPI (the 1780s series swings +-40% a year)


def u(rng, r):
    return rng.uniform(*r)


def retake_campaign(rng):
    att = {"regular": u(rng, RETAKE_FORCE["regular"]), "irregular": u(rng, RETAKE_FORCE["irregular"]),
           "european_led": TRAV_EUROPEAN_LED, "mods": 1.0}
    me = bool(rng.random() < MYSORE_GARRISON_EUROPEAN_LED_P)
    st = [{"name": "Chettuva fort", "regular": u(rng, CHETTUVA["regular"]), "irregular": u(rng, CHETTUVA["irregular"]),
           "fortified": True, "european_led": me},
          {"name": "Cranganore lands", "regular": u(rng, CRANGANORE_LANDS["regular"]),
           "irregular": u(rng, CRANGANORE_LANDS["irregular"]), "fortified": False, "european_led": me}]
    return att, st, me


def mc(p, rng):
    rows = []
    for _ in range(N_MC):
        att, st, me = retake_campaign(rng)
        c = military.campaign(att, st, p, rng, loser_cap=LOSER_CAP)
        s = c["stages"]
        rows.append({"chettuva": s[0]["a_won"], "both": c["completed"], "mys_eur": me,
                     "trav_cas": sum(x["casualties_a"] for x in s), "mys_cas": sum(x["casualties_b"] for x in s)})
    return pd.DataFrame(rows)


def main(canon: bool):
    p = params.military()
    m = mc(p, np.random.default_rng(MC_SEED))
    print(f"1782 retake (if chosen): P(Chettuva)={m.chettuva.mean():.3f}  P(both)={m.both.mean():.3f}")
    for a in (True, False):
        s = m[m.mys_eur == a]
        print(f"   garrison Eur={a}: P(both)={s.both.mean():.3f} n={len(s)}")
    print("   cas 5/50/95 (Trav, Mysore):", [round(m.trav_cas.quantile(q)) for q in (.05, .5, .95)],
          [round(m.mys_cas.quantile(q)) for q in (.05, .5, .95)])
    if not canon:
        return

    with Run("clim", "1778-1787", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    with Run("mil", "1778-1787", 1782, tag="retake-cranganore-1782", inputs={
            "force": RETAKE_FORCE, "chettuva": CHETTUVA, "cranganore_lands": CRANGANORE_LANDS,
            "mysore_eur_p": MYSORE_GARRISON_EUROPEAN_LED_P, "trav_eur_led": TRAV_EUROPEAN_LED, "loser_cap": LOSER_CAP,
            "mc_seed": MC_SEED, "params": p.__dict__, "attrition": 0.03, "applies_if_policy": "ally-retake"}) as run:
        att, st, me = retake_campaign(run.rng)
        c = military.campaign(att, st, p, run.rng, loser_cap=LOSER_CAP)
        tab = pd.DataFrame(c["stages"])
        run.save_table("stages", tab); run.save_table("monte_carlo", m)
        run.save_json("draw", {"attacker": att, "stages_in": st})
        run.summary = (f"1782 retake (if chosen): Chettuva {'taken' if c['stages'][0]['a_won'] else 'holds'}; "
                       f"lands {'retaken' if c['completed'] else 'not retaken'}; Trav cas {tab.casualties_a.sum()}, "
                       f"Mysore {tab.casualties_b.sum()}; MC P(both)={m.both.mean():.3f}")
        print(run.summary); print(tab.to_string())
    retake_cas = int(tab.casualties_a.sum())

    with Run("mil", "1778-1787", 1783, tag="contingent-1783", inputs={
            "contingent": CONTINGENT, "months": CONTINGENT_MONTHS, "loss": CONTINGENT_LOSS,
            "applies_if_policy": ["ally", "ally-retake"]}) as run:
        cont = {k: u(run.rng, v) for k, v in CONTINGENT.items()}
        loss = u(run.rng, CONTINGENT_LOSS)
        cont_cas = int((cont["regular"] + cont["irregular"]) * loss)
        run.save_json("contingent", {"force": cont, "loss_frac": loss, "casualties": cont_cas})
        run.summary = (f"Contingent with Fullarton 1783-84: {cont['regular']:,.0f} drilled + {cont['irregular']:,.0f} "
                       f"irregular; dead and invalided {cont_cas:,} ({loss:.1%})")
        print(run.summary)

    with Run("mig", "1778-1787", 1784, inputs={"malabar_war_loss": MALABAR_WAR_LOSS, "canara_war_1783": CANARA_WAR_1783,
                                              "deported_frac": DEPORTED_FRAC, "escapees": ESCAPEES,
                                              "escapee_split": ESCAPEE_SPLIT}) as run:
        mal = u(run.rng, MALABAR_WAR_LOSS); cw = u(run.rng, CANARA_WAR_1783)
        dep = u(run.rng, DEPORTED_FRAC); esc = u(run.rng, ESCAPEES)
        draws = {"malabar_war_loss": mal, "canara_war_1783": cw, "deported_frac": dep, "escapees": esc}
        run.save_json("draws", draws)
        run.summary = (f"Malabar war loss 1780-82 {mal:.2%}; Canara 1783 war {cw:.2%}; Canara Christians deported 1784 "
                       f"{dep:.0%} of modelled; escapees by sea {esc:,.0f}")
        print(run.summary)

    shocks = shk.load(["real"])
    shocks += [{"id": f"malabar-war-{y}", "years": [y], "engine": "demography", "target": "excess_mortality",
                "op": "add", "value": mal / len(MALABAR_WAR_YEARS), "kind": "sim", "divisions": ["malabar"]}
               for y in MALABAR_WAR_YEARS]
    shocks.append({"id": "canara-war-1783", "years": [1783], "engine": "demography", "target": "excess_mortality",
                   "op": "add", "value": cw, "kind": "sim", "divisions": ["canara"]})
    start = json.load(open(START))
    with Run("demog", "1778-1787", SEED, shocks=[s["id"] for s in shocks],
             inputs={"start": START, "draws": draws, "war_deaths": {"contingent_1783": cont_cas},
                     "policy": "ally (canon if approved; retake adds its casualties)"}) as run:
        dp = params.demography()
        divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
        rows, deported = [], 0.0
        for y in YEARS:
            if y == 1784:   # deportation from 24 Feb: applied at the start of the year (review fix)
                c0 = divs["canara"].pop["christian"]
                deported = c0 * dep
                escape = min(esc, c0 - deported)
                divs["canara"].pop["christian"] -= deported + escape
                for dv, sp in ESCAPEE_SPLIT.items():
                    divs[dv].pop["christian"] += escape * sp
            food = [{"id": f"food-{y}-{k}", "years": [y], "engine": "demography", "target": "excess_mortality", "op": "add",
                     "value": economy.food_shock_excess_mortality(a), "kind": "sim", "divisions": dv}
                    for k, a, dv in (("k", anom[y], ["travancore", "cochin", "malabar"]), ("c", can[y], ["canara"]))]
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + food))
            if y == 1783:   # contingent's dead come off Travancore at year end
                d = divs["travancore"]
                for g in demography.GROUPS:
                    d.pop[g] -= cont_cas * d.pop[g] / d.total
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1788", {k: d.total for k, d in divs.items()})
        run.save_json("jan1788_groups", {k: d.pop for k, d in divs.items()})
        run.save_json("deportation", {"canara_christians_before": c0, "deported": deported, "escaped": escape,
                                       "escape_split": ESCAPEE_SPLIT, "march_mortality": MARCH_MORTALITY,
                                       "held_at_seringapatam": deported * (1 - MARCH_MORTALITY)})
        run.summary = ("Jan 1788: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
                       + f"; Canara Christians deported {deported:,.0f} of {c0:,.0f} modelled, {escape:,.0f} escaped by sea; about {deported*(1-MARCH_MORTALITY):,.0f} survive the march")
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    mob = {k: u(np.random.default_rng(MOB_SEED), v) for k, v in MOBILISATION.items()}
    print(f"Mobilisation 1780-84: {mob['regular']:,.0f} drilled + {mob['irregular']:,.0f} irregular")
    cap_c = economy.capacity_path(1764, YEARS)
    for pol in POLICIES:
        rows = []
        for y in YEARS:
            ri = min(1.0, economy.rice_output_index(anom[y]))
            trav = economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), cpi_window=CPI_WINDOW) * ri
            coch = economy.revenue(pops.loc[y, "cochin"], y, params.fiscal(), cap=cap_c[y], cpi_window=CPI_WINDOW) * ri
            px = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel(1757)
            garr = px * 12 * (GARRISON["regular"] * COST_RS_MONTH["regular"] + GARRISON["irregular"] * COST_RS_MONTH["irregular"])
            war = 0.0
            if y in MOBILISATION_YEARS:
                war += px * 12 * (mob["regular"] * COST_RS_MONTH["regular"] + mob["irregular"] * COST_RS_MONTH["irregular"])
            if pol != "neutral" and y in CONTINGENT_MONTHS:
                war += px * CONTINGENT_MONTHS[y] * (cont["regular"] * COST_RS_MONTH["regular"]
                                                    + cont["irregular"] * COST_RS_MONTH["irregular"])
            if pol == "ally-retake" and y == 1782:
                war += px * RETAKE_MONTHS * (att["regular"] * COST_RS_MONTH["regular"]
                                             + att["irregular"] * COST_RS_MONTH["irregular"])
            rows.append({"year": y, "travancore_rs": trav, "cochin_rs": coch, "total_rs": trav + coch,
                         "garrison_rs": garr, "war_rs": war, "net_rs": trav + coch - garr - war})
        fr = pd.DataFrame(rows)
        with Run("econ", "1778-1787", SEED, tag=pol, inputs={"policy": POLICIES[pol], "garrison": GARRISON,
                                                             "contingent": cont, "retake_force": att, "mobilisation": mob, "mob_seed": MOB_SEED,
                                                             "capacity": "A-F2", "rice_rule": "A-F4", "costs_cpi_indexed": True, "cpi_window": CPI_WINDOW}) as run:
            run.save_table("fiscal", fr)
            run.summary = (f"[{pol}] revenue 1778 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1787 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                           f"war cost Rs {fr.war_rs.sum()/1e5:.2f} lakh; 10-yr net sum Rs {fr.net_rs.sum()/1e5:.0f} lakh")
            print(run.summary)
            if pol == "ally":
                print((fr.set_index("year") / 1e5).round(2).to_string())
    print("retake casualties (if chosen):", retake_cas)


if __name__ == "__main__":
    main("--canon" in sys.argv)
