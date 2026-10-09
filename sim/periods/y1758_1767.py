"""Period 1758-1767 (PROPOSED, awaiting user approval): succession, Cochin union, Bharathapuzha 1763,
Hyder's 1766 Malabar campaign vs the Thrissur line, revenue, climate, population.

Run from sim/:  PYTHONPATH=. python3 periods/y1758_1767.py [--canon]
Without --canon: prints Monte Carlo only. With --canon: writes logged runs (ids in sim/runs/LOG.md).
Every force size, cost and pledge share is an ASSUMPTION (id A-P*), drawn from a range in the Monte Carlo.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
import yaml

from kerala_sim import params, shocks as shk
from kerala_sim.engines import climate, demography, economy, military
from kerala_sim.paths import STATE
from kerala_sim.runlog import Run

SEED = 1758
TAG_SEED = {"bharathapuzha-1763": 1763, "hyder-thrissur-1766": 1766}   # independent draw streams per campaign
N_MC = 5000
YEARS = list(range(1758, 1768))

# --- assumptions (logged) -------------------------------------------------------------------
# A-P1: Zamorin's rebuilt offensive on the Bharathapuzha, 1763 (drilled strength ~ none; Nair/Mappila levies)
ZAM_1763 = {"irregular": (9000, 16000)}
DEF_1763 = {"regular": (4000, 6000), "irregular": (9000, 16000)}   # Travancore + Cochin field force, De Lannoy-led
# A-P2: Hyder in Malabar 1766 (Wikipedia: he occupied Chirakkal..Palghat). Strengths are guesses.
HYDER = {"regular": (4000, 10000), "irregular": (8000, 25000)}   # lower end = the one reported figure (12,000 incl. 4,000 cavalry; dutchinkerala.com, weak)
HYDER_EUROPEAN_LED_P = 0.5   # share of draws in which his core counts as European-officered (French/Eur. gunners/officers)
LINE = {"regular": (4000, 6500), "irregular": (10000, 20000)}      # Nedumkotta garrison, 1766 (fortified)
TRAV_EUROPEAN_LED_P = 0.5    # A-P4: share of draws where Travancore's drilled core counts as European-led (Qe x4.77 was fitted on Company/French units, not Nair battalions under one Flemish commander)
MALABAR_1766_LOSS = 0.005    # A-P6: share of Malabar population dead or fled in the 1766 conquest (assumption, no source)
COCHIN_CAP_PRE_UNION = {1758: 0.7, 1759: 0.8, 1760: 0.9}   # A-P7: war damage to Cochin revenue after the Zamorin's occupation (assumption)
# A-P3: Cochin revenue pledged to Travancore 1758-63 (share), standing garrison, costs
PLEDGE_SHARE = 0.5
GARRISON = {"regular": 2000, "irregular": 3000}
COST_RS_MONTH = {"regular": 3.0, "irregular": 1.5}                  # A-F3
CHAMPION_TRIBUTE_RS = 200000                                       # Cochin's real tribute to Hyder (one weak source: 2 lakh + 8 elephants)


def draw(rng, d):
    return {k: rng.uniform(*v) for k, v in d.items()}


def bharathapuzha(rng):
    z = draw(rng, ZAM_1763); t = draw(rng, DEF_1763)
    att = {"regular": 0, "irregular": z["irregular"], "european_led": False, "mods": 1.0}
    st = [{"name": "Bharathapuzha crossing", **t, "european_led": bool(rng.random() < TRAV_EUROPEAN_LED_P), "mods": 1.0}]
    return att, st


def hyder_vs_line(rng, tribute_refused=True):
    h = draw(rng, HYDER); l = draw(rng, LINE)
    att = {"regular": h["regular"], "irregular": h["irregular"],
           "european_led": bool(rng.random() < HYDER_EUROPEAN_LED_P), "mods": 1.0}
    te = bool(rng.random() < TRAV_EUROPEAN_LED_P)
    st = [{"name": "Nedumkotta line", "regular": l["regular"], "irregular": l["irregular"],
           "fortified": True, "european_led": te},
          {"name": "Cochin fallback", "regular": l["regular"] * 0.6, "irregular": l["irregular"] * 0.6,
           "fortified": False, "european_led": te}]
    return att, st


def mc(fn, p, rng):
    rows = []
    for _ in range(N_MC):
        att, st = fn(rng)
        c = military.campaign(att, st, p, rng)
        rows.append({"completed": c["completed"], "stage1": c["stages"][0]["a_won"],
                     "att_cas": sum(s["casualties_a"] for s in c["stages"]),
                     "def_cas": sum(s["casualties_b"] for s in c["stages"]),
                     "eur_led": att["european_led"], "trav_eur_led": st[0]["european_led"]})
    return pd.DataFrame(rows)


def main(canon: bool):
    p = params.military()
    rng = np.random.default_rng(SEED)
    m63 = mc(bharathapuzha, p, rng)
    m66 = mc(hyder_vs_line, p, rng)
    print(f"1763 Bharathapuzha: P(Zamorin breaks line)={m63.stage1.mean():.3f}  Zam cas med={m63.att_cas.median():.0f} Trav cas med={m63.def_cas.median():.0f}")
    print(f"1766 Hyder vs line: P(Hyder takes line)={m66.stage1.mean():.3f}  P(takes line & fallback)={m66.completed.mean():.3f}")
    for h in (True, False):
        for t in (True, False):
            s = m66[(m66.eur_led == h) & (m66.trav_eur_led == t)]
            print(f"   Hyder Eur-led={h} Travancore Eur-led={t}: P(takes line)={s.stage1.mean():.3f} (n={len(s)})")
    for t in (True, False):
        s = m63[m63.trav_eur_led == t]
        print(f"   1763 Travancore Eur-led={t}: P(Zamorin breaks line)={s.stage1.mean():.3f} (n={len(s)})")
    print("   casualty 5/50/95 pct 1763 (Zam, Trav):", [m63.att_cas.quantile(q) for q in (.05,.5,.95)], [m63.def_cas.quantile(q) for q in (.05,.5,.95)])
    print("   casualty 5/50/95 pct 1766 (Hyder, Trav):", [m66.att_cas.quantile(q) for q in (.05,.5,.95)], [m66.def_cas.quantile(q) for q in (.05,.5,.95)])
    if not canon:
        return

    # ---- climate -------------------------------------------------------------------------
    with Run("clim", "1758-1767", SEED) as run:
        cl = climate.series(YEARS, run.rng)
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        cl["food_excess_mortality"] = [economy.food_shock_excess_mortality(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom))
    canara_anom = dict(zip(cl.year, cl.canara_anom))

    # ---- military (one seeded draw = proposed canon) ------------------------------------
    results = {}
    for tag, fn, mcdf in (("bharathapuzha-1763", bharathapuzha, m63), ("hyder-thrissur-1766", hyder_vs_line, m66)):
        with Run("mil", "1758-1767", TAG_SEED[tag], tag=tag, inputs={
                "zam_1763": ZAM_1763, "def_1763": DEF_1763, "hyder": HYDER, "hyder_eur_led_p": HYDER_EUROPEAN_LED_P,
                "line": LINE, "trav_eur_led_p": TRAV_EUROPEAN_LED_P, "params": p.__dict__, "attrition": 0.03}) as run:
            att, st = fn(run.rng)
            c = military.campaign(att, st, p, run.rng)
            tab = pd.DataFrame(c["stages"])
            run.save_table("stages", tab)
            run.save_table("monte_carlo", mcdf)
            run.save_json("draw", {"attacker": att, "stages_in": st})
            results[tag] = (c, tab, att, st)
            run.summary = (f"{tag}: attacker {'won' if c['stages'][0]['a_won'] else 'lost'} stage 1; completed={c['completed']}; "
                           f"att cas {tab.casualties_a.sum()}, def cas {tab.casualties_b.sum()}; MC P(stage1)={mcdf.stage1.mean():.3f}")
            print(run.summary)
            print(tab.to_string())

    # ---- fiscal and demography ----------------------------------------------------------
    init = yaml.safe_load((STATE / "initial-1757.yaml").read_text(encoding="utf-8"))
    j = yaml.safe_load(open("runs/demog-1757-s1757/jan1758.json"))
    real = shk.load(["real"])
    # A-P5: defenders' dead split 80:20 Travancore:Cochin in 1763 (field force mostly Travancore), 50:50 in 1766 (line garrison
    # mixed). The Zamorin's dead (his levies were Malabar men) come off Malabar. A-P6: 0.5% of Malabar dead/fled in 1766.
    mal66 = int(MALABAR_1766_LOSS * j["malabar"])
    war_deaths = {1763: {"travancore": int(results["bharathapuzha-1763"][1].casualties_b.sum() * 0.8),
                         "cochin": int(results["bharathapuzha-1763"][1].casualties_b.sum() * 0.2),
                         "malabar": int(results["bharathapuzha-1763"][1].casualties_a.sum())},
                  1766: {"travancore": int(results["hyder-thrissur-1766"][1].casualties_b.sum() * 0.5),
                         "cochin": int(results["hyder-thrissur-1766"][1].casualties_b.sum() * 0.5),
                         "malabar": mal66}}
    with Run("demog", "1758-1767", SEED, shocks=[s["id"] for s in real],
             inputs={"war_deaths": war_deaths, "start": "demog-1757-s1757 Jan 1758"}) as run:
        dp = params.demography()
        divs = {}
        for u, tot in j.items():
            sh = init["population"][u]["shares_pct"]
            divs[u] = demography.Division(u, {g: tot * sh[g] / 100 for g in demography.GROUPS})
        rows = []
        for y in YEARS:
            extra = [{"id": f"food-{y}-{k}", "years": [y], "engine": "demography", "target": "excess_mortality",
                      "op": "add", "value": economy.food_shock_excess_mortality(a), "kind": "sim",
                      "divisions": dv} for k, a, dv in (("kerala", anom[y], ["travancore", "cochin", "malabar"]),
                                                       ("canara", canara_anom[y], ["canara"]))]
            df = demography.project(divs, range(y, y + 1), dp, real + extra)
            for u, d in divs.items():
                wd = war_deaths.get(y, {}).get(u, 0)
                if wd:
                    for g in demography.GROUPS:
                        d.pop[g] -= wd * d.pop[g] / d.total
            rows.append(df)
        out = pd.concat(rows)
        run.save_table("flows", out)
        run.save_json("jan1768", {u: d.total for u, d in divs.items()})
        run.summary = "Jan 1768: " + ", ".join(f"{u} {d.total/1e6:.3f}M" for u, d in divs.items())
        print(run.summary)
    pops = out.pivot(index="year", columns="unit", values="total")

    cap_c = economy.capacity_path(1764, YEARS)       # Cochin annexed 1764
    # A-P8: if the line falls in 1766 Dharma Raja pays Hyder the tribute Cochin paid in our history (Rs 2 lakh; weak source); paid 1766-67
    line_fell = results["hyder-thrissur-1766"][1].a_won.iloc[0]
    tribute_years = {1766: CHAMPION_TRIBUTE_RS, 1767: CHAMPION_TRIBUTE_RS} if line_fell else {}
    fr = []
    for y in YEARS:
        trav = economy.revenue(pops.loc[y, "travancore"], y, params.fiscal()) * min(1.0, economy.rice_output_index(anom[y]))
        coch_full = economy.revenue(pops.loc[y, "cochin"], y, params.fiscal(), cap=COCHIN_CAP_PRE_UNION.get(y, 1.0)) * min(1.0, economy.rice_output_index(anom[y]))
        coch = coch_full * (PLEDGE_SHARE if y < 1764 else cap_c[y])
        garr_cost = 12 * (GARRISON["regular"] * COST_RS_MONTH["regular"] + GARRISON["irregular"] * COST_RS_MONTH["irregular"])
        war = 0.0
        for yy, tag, months in ((1763, "bharathapuzha-1763", 3), (1766, "hyder-thrissur-1766", 4)):
            if y == yy:
                d0 = results[tag][3][0]
                war = months * (d0["regular"] * COST_RS_MONTH["regular"] + d0["irregular"] * COST_RS_MONTH["irregular"])
        fr.append({"year": y, "travancore_rs": trav, "cochin_cap_adj_rs": coch, "total_rs": trav + coch,
                   "garrison_cost_rs": garr_cost, "war_cost_rs": war, "tribute_rs": tribute_years.get(y, 0),
                   "net_rs": trav + coch - garr_cost - war - tribute_years.get(y, 0),
                   "amsterdam_pepper_fl": float(pd.read_csv("data/processed/pepper_amsterdam.csv").set_index("year").loc[y, "pepper_fl_per_pond"])})
    fr = pd.DataFrame(fr)
    with Run("econ", "1758-1767", SEED, inputs={"pledge_share": PLEDGE_SHARE, "garrison": GARRISON,
                                                 "cost_rs_month": COST_RS_MONTH, "cochin_union": 1764,
                                                 "capacity": "A-F2", "cochin_cap_pre_union": COCHIN_CAP_PRE_UNION, "rice_rule": "A-F4: total revenue x min(1, rice index)", "tribute_scenario_rs": CHAMPION_TRIBUTE_RS, "tribute_paid_if_line_falls": True}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"Total revenue 1758 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1767 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"war cost 1763 {fr.war_cost_rs[5]/1e5:.2f} lakh, 1766 {fr.war_cost_rs[8]/1e5:.2f} lakh; "
                       f"tribute scenario Rs {CHAMPION_TRIBUTE_RS/1e5:.0f} lakh = {CHAMPION_TRIBUTE_RS/fr.total_rs[8]:.1%} of 1766 revenue")
        print(run.summary)
        print(fr.round(0).to_string())


if __name__ == "__main__":
    main("--canon" in sys.argv)
