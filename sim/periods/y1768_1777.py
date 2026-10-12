"""Period 1768-1777 (PROPOSED, awaiting user approval): Mysore tribute and arrears, Hyder's return to Malabar
(1773-74) and the refugee flow into Travancore, Sardar Khan's 1776 invasion vs Nedumkotta, De Lannoy's death,
revenue, climate, population.

Run from sim/:  PYTHONPATH=. python3 periods/y1768_1777.py [--canon]
Assumptions are A-Q*. Real figures used: Sardar Khan's ~10,000 men (keralamuseum.org, 1776); tribute Rs 2 lakh (A-P8).
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
import yaml

from kerala_sim import params, shocks as shk
from kerala_sim.engines import climate, demography, economy, military
from kerala_sim.paths import STATE
from kerala_sim.runlog import Run

SEED = 1768
N_MC = 5000
YEARS = list(range(1768, 1778))
START = "runs/demog-1758-1767-s1758/jan1768.json"

# --- assumptions (logged) -------------------------------------------------------------------
TRIBUTE_RS = 200000                                   # A-P8 (weak source: Cochin's real tribute)
# A-Q1: tribute schedule. Paid 1768-69; withheld 1770-75 while Hyder fights the Marathas (1770-72) and
# reconquers Malabar (1773-74); Hyder demands the arrears in 1776. Policy options for 1776 (user decides):
POLICIES = {"pay-arrears": "pay Rs 2 lakh x 6 years arrears in 1776; no invasion",
            "refuse": "refuse; Sardar Khan's invasion is simulated"}
TRIBUTE_PAID = {1768: TRIBUTE_RS, 1769: TRIBUTE_RS}
ARREARS_YEARS = list(range(1770, 1776))
# A-Q2: Sardar Khan's 1776 force: ~10,000 (real figure); drilled share 30-60%; European-led 50% (A-P2 carried)
SARDAR_TOTAL = (9000, 11000)
SARDAR_DRILLED_SHARE = (0.3, 0.6)
MYSORE_EUROPEAN_LED_P = 0.5
# A-Q3: Thrissur outpost (north of the line) and Nedumkotta garrison in 1776; Travancore European-led 50%
# while De Lannoy lives (dies 1 June 1777, real). The campaign is fought in July-August 1776 (real: Trichur
# taken by August), so the monsoon multiplier (A-M1, x0.6) applies to the attacker.
THRISSUR = {"regular": (800, 1800), "irregular": (2000, 4000)}
LINE = {"regular": (4500, 7000), "irregular": (10000, 20000)}
TRAV_EUROPEAN_LED_P = 0.5
# A-Q4: refugees from Hyder's 1773-74 reconquest of Malabar into Travancore/Cochin (real: the Kottayam raja
# and the Zamorin's successor took asylum; numbers unknown). Persons, split over 1773-74, 70% to Travancore.
REFUGEES = (10000, 30000)
REFUGEE_SPLIT = {"travancore": 0.7, "cochin": 0.3}
# A-Q5: Nedumkotta works (completed c. 1775 in our history; rebuilt after the 1766 breach here): Rs/yr 1768-75
LINE_WORKS_RS = (30000, 60000)
GARRISON = {"regular": 2000, "irregular": 3000}
COST_RS_MONTH = {"regular": 3.0, "irregular": 1.5}    # A-F3


def u(rng, r):
    return rng.uniform(*r)


def sardar_campaign(rng):
    tot = u(rng, SARDAR_TOTAL); ds = u(rng, SARDAR_DRILLED_SHARE)
    att = {"regular": tot * ds, "irregular": tot * (1 - ds),
           "european_led": bool(rng.random() < MYSORE_EUROPEAN_LED_P), "mods": military.MONSOON_ATTACKER}
    te = bool(rng.random() < TRAV_EUROPEAN_LED_P)
    st = [{"name": "Thrissur outpost", "regular": u(rng, THRISSUR["regular"]), "irregular": u(rng, THRISSUR["irregular"]),
           "fortified": True, "european_led": te},
          {"name": "Nedumkotta line", "regular": u(rng, LINE["regular"]), "irregular": u(rng, LINE["irregular"]),
           "fortified": True, "european_led": te}]
    return att, st


def mc(p, rng):
    rows = []
    for _ in range(N_MC):
        att, st = sardar_campaign(rng)
        c = military.campaign(att, st, p, rng)
        s = c["stages"]
        rows.append({"thrissur_falls": s[0]["a_won"], "line_falls": c["completed"],
                     "att_cas": sum(x["casualties_a"] for x in s), "def_cas": sum(x["casualties_b"] for x in s),
                     "mys_eur": att["european_led"], "trav_eur": st[0]["european_led"]})
    return pd.DataFrame(rows)


def main(canon: bool):
    p = params.military()
    m = mc(p, np.random.default_rng(SEED))
    print(f"1776 Sardar Khan: P(Thrissur falls)={m.thrissur_falls.mean():.3f}  P(line falls)={m.line_falls.mean():.3f}")
    for a in (True, False):
        for b in (True, False):
            s = m[(m.mys_eur == a) & (m.trav_eur == b)]
            print(f"   Mysore Eur={a} Trav Eur={b}: P(Thrissur)={s.thrissur_falls.mean():.3f} P(line)={s.line_falls.mean():.3f} n={len(s)}")
    print("   cas 5/50/95 (Mysore, Trav):", [round(m.att_cas.quantile(q)) for q in (.05, .5, .95)],
          [round(m.def_cas.quantile(q)) for q in (.05, .5, .95)])
    if not canon:
        return

    with Run("clim", "1768-1777", SEED) as run:
        cl = climate.series(YEARS, run.rng)
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    with Run("mil", "1768-1777", 1776, tag="sardar-khan-1776", inputs={
            "sardar_total": SARDAR_TOTAL, "drilled_share": SARDAR_DRILLED_SHARE, "mysore_eur_p": MYSORE_EUROPEAN_LED_P,
            "thrissur": THRISSUR, "line": LINE, "trav_eur_p": TRAV_EUROPEAN_LED_P, "monsoon_attacker": military.MONSOON_ATTACKER,
            "params": p.__dict__, "attrition": 0.03, "applies_if_policy": "refuse"}) as run:
        att, st = sardar_campaign(run.rng)
        c = military.campaign(att, st, p, run.rng)
        tab = pd.DataFrame(c["stages"])
        run.save_table("stages", tab); run.save_table("monte_carlo", m)
        run.save_json("draw", {"attacker": att, "stages_in": st})
        run.summary = (f"Sardar Khan 1776 (if refused): Thrissur {'falls' if c['stages'][0]['a_won'] else 'holds'}; "
                       f"line {'falls' if c['completed'] else 'holds'}; Mysore cas {tab.casualties_a.sum()}, "
                       f"defenders {tab.casualties_b.sum()}; MC P(line falls)={m.line_falls.mean():.3f}")
        print(run.summary); print(tab.to_string()); print(json.dumps(att, default=float))

    with Run("mig", "1768-1777", 1774, inputs={"refugees": REFUGEES, "split": REFUGEE_SPLIT, "years": [1773, 1774]}) as run:
        n = u(run.rng, REFUGEES)
        mig = []
        for y, f in ((1773, 0.4), (1774, 0.6)):
            mig.append({"id": f"refugees-{y}-malabar", "years": [y], "engine": "demography", "target": "net_migration",
                        "op": "add", "value": -n * f, "divisions": ["malabar"], "kind": "sim"})
            for d, sh in REFUGEE_SPLIT.items():
                mig.append({"id": f"refugees-{y}-{d}", "years": [y], "engine": "demography", "target": "net_migration",
                            "op": "add", "value": n * f * sh, "divisions": [d], "kind": "sim"})
        run.save_json("flows", {"total": n, "shocks": mig})
        run.summary = f"Malabar refugees 1773-74: {n:,.0f} (40% 1773, 60% 1774), 70% to Travancore, 30% to Cochin"
        print(run.summary)

    # war deaths only if refused and fought (both branches reported; canon uses the chosen policy)
    tab_cas = {"travancore": int(tab.casualties_b.sum() * 0.5), "cochin": int(tab.casualties_b.sum() * 0.5)}
    real = shk.load(["real"])
    start = json.load(open(START))
    init = yaml.safe_load((STATE / "initial-1757.yaml").read_text(encoding="utf-8"))
    out = {}
    for pol in POLICIES:
        with Run("demog", "1768-1777", SEED, tag=pol, shocks=[s["id"] for s in real],
                 inputs={"start": START, "war_deaths_1776": tab_cas if pol == "refuse" else {}}) as run:
            dp = params.demography()
            divs = {k: demography.Division(k, {g: v * init["population"][k]["shares_pct"][g] / 100 for g in demography.GROUPS})
                    for k, v in start.items()}
            rows = []
            for y in YEARS:
                food = [{"id": f"food-{y}-{k}", "years": [y], "engine": "demography", "target": "excess_mortality", "op": "add",
                         "value": economy.food_shock_excess_mortality(a), "kind": "sim", "divisions": dv}
                        for k, a, dv in (("k", anom[y], ["travancore", "cochin", "malabar"]), ("c", can[y], ["canara"]))]
                rows.append(demography.project(divs, range(y, y + 1), dp, real + food + mig))
                if pol == "refuse" and y == 1776:
                    for k, wd in tab_cas.items():
                        d = divs[k]
                        for g in demography.GROUPS:
                            d.pop[g] -= wd * d.pop[g] / d.total
            df = pd.concat(rows)
            run.save_table("flows", df)
            run.save_json("jan1778", {k: d.total for k, d in divs.items()})
            run.summary = f"[{pol}] Jan 1778: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
            print(run.summary)
            out[pol] = df.pivot(index="year", columns="unit", values="total")

    cap_c = economy.capacity_path(1764, YEARS)
    works = {y: u(np.random.default_rng(1775), LINE_WORKS_RS) for y in range(1768, 1776)}
    for pol in POLICIES:
        pops = out[pol]
        rows = []
        for y in YEARS:
            ri = min(1.0, economy.rice_output_index(anom[y]))
            trav = economy.revenue(pops.loc[y, "travancore"], y, params.fiscal()) * ri
            coch = economy.revenue(pops.loc[y, "cochin"], y, params.fiscal(), cap=cap_c[y]) * ri
            garr = 12 * (GARRISON["regular"] * COST_RS_MONTH["regular"] + GARRISON["irregular"] * COST_RS_MONTH["irregular"])
            trib = TRIBUTE_PAID.get(y, 0)
            war = 0.0
            if y == 1776:
                if pol == "pay-arrears":
                    trib += TRIBUTE_RS * len(ARREARS_YEARS)
                else:
                    d0 = st[1]
                    war = 2 * (d0["regular"] * COST_RS_MONTH["regular"] + d0["irregular"] * COST_RS_MONTH["irregular"])
            if y == 1777 and pol == "pay-arrears":
                trib += TRIBUTE_RS          # tribute resumes
            rows.append({"year": y, "travancore_rs": trav, "cochin_rs": coch, "total_rs": trav + coch,
                         "garrison_rs": garr, "line_works_rs": works.get(y, 0.0), "tribute_rs": trib, "war_rs": war,
                         "net_rs": trav + coch - garr - works.get(y, 0.0) - trib - war})
        fr = pd.DataFrame(rows)
        with Run("econ", "1768-1777", SEED, tag=pol, inputs={"policy": POLICIES[pol], "tribute_paid": TRIBUTE_PAID,
                                                             "arrears_years": ARREARS_YEARS, "line_works_rs": LINE_WORKS_RS,
                                                             "garrison": GARRISON, "capacity": "A-F2", "rice_rule": "A-F4"}) as run:
            run.save_table("fiscal", fr)
            run.summary = (f"[{pol}] revenue 1768 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1777 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                           f"1776 net Rs {fr.net_rs.iloc[8]/1e5:.1f} lakh; 10-yr net sum Rs {fr.net_rs.sum()/1e5:.0f} lakh")
            print(run.summary)
            print((fr.set_index("year") / 1e5).round(2).to_string())


if __name__ == "__main__":
    main("--canon" in sys.argv)
