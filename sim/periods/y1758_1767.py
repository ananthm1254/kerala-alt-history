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
N_MC = 5000
YEARS = list(range(1758, 1768))

# --- assumptions (logged) -------------------------------------------------------------------
# A-P1: Zamorin's rebuilt offensive on the Bharathapuzha, 1763 (drilled strength ~ none; Nair/Mappila levies)
ZAM_1763 = {"irregular": (9000, 16000)}
DEF_1763 = {"regular": (4000, 6000), "irregular": (9000, 16000)}   # Travancore + Cochin field force, De Lannoy-led
# A-P2: Hyder in Malabar 1766 (Wikipedia: he occupied Chirakkal..Palghat). Strengths are guesses.
HYDER = {"regular": (6000, 10000), "irregular": (15000, 25000)}
HYDER_EUROPEAN_LED_P = 0.5   # share of draws in which his core counts as European-officered (French/Eur. gunners/officers)
LINE = {"regular": (4000, 6500), "irregular": (10000, 20000)}      # Thrissur line garrison, 1766 (fortified)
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
    st = [{"name": "Bharathapuzha crossing", **t, "european_led": True, "mods": 1.0}]
    return att, st


def hyder_vs_line(rng, tribute_refused=True):
    h = draw(rng, HYDER); l = draw(rng, LINE)
    att = {"regular": h["regular"], "irregular": h["irregular"],
           "european_led": bool(rng.random() < HYDER_EUROPEAN_LED_P), "mods": 1.0}
    st = [{"name": "Thrissur line", "regular": l["regular"], "irregular": l["irregular"],
           "fortified": True, "european_led": True},
          {"name": "Cochin fallback", "regular": l["regular"] * 0.6, "irregular": l["irregular"] * 0.6,
           "fortified": False, "european_led": True}]
    return att, st


def mc(fn, p, rng):
    rows = []
    for _ in range(N_MC):
        att, st = fn(rng)
        c = military.campaign(att, st, p, rng)
        rows.append({"completed": c["completed"], "stage1": c["stages"][0]["a_won"],
                     "att_cas": sum(s["casualties_a"] for s in c["stages"]),
                     "def_cas": sum(s["casualties_b"] for s in c["stages"]),
                     "eur_led": att["european_led"]})
    return pd.DataFrame(rows)


def main(canon: bool):
    p = params.military()
    rng = np.random.default_rng(SEED)
    m63 = mc(bharathapuzha, p, rng)
    m66 = mc(hyder_vs_line, p, rng)
    print(f"1763 Bharathapuzha: P(Zamorin breaks line)={m63.stage1.mean():.3f}  Zam cas med={m63.att_cas.median():.0f} Trav cas med={m63.def_cas.median():.0f}")
    print(f"1766 Hyder vs line: P(Hyder takes line)={m66.stage1.mean():.3f}  P(takes line & fallback)={m66.completed.mean():.3f}")
    for flag in (True, False):
        s = m66[m66.eur_led == flag]
        print(f"   Hyder European-led={flag}: P(takes line)={s.stage1.mean():.3f}  (n={len(s)})")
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
        with Run("mil", "1758-1767", SEED, tag=tag, inputs={
                "zam_1763": ZAM_1763, "def_1763": DEF_1763, "hyder": HYDER, "hyder_eur_led_p": HYDER_EUROPEAN_LED_P,
                "line": LINE, "params": p.__dict__, "attrition": 0.03}) as run:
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
    war_deaths = {1763: {"travancore": int(results["bharathapuzha-1763"][1].casualties_b.sum() * 0.8),
                         "cochin": int(results["bharathapuzha-1763"][1].casualties_b.sum() * 0.2)},
                  1766: {"travancore": int(results["hyder-thrissur-1766"][1].casualties_b.sum() * 0.5),
                         "cochin": int(results["hyder-thrissur-1766"][1].casualties_b.sum() * 0.5)}}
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
    tribute_years = {1766: CHAMPION_TRIBUTE_RS}
    fr = []
    for y in YEARS:
        trav = economy.revenue(pops.loc[y, "travancore"], y, params.fiscal()) * min(1.0, economy.rice_output_index(anom[y]))
        coch_full = economy.revenue(pops.loc[y, "cochin"], y, params.fiscal(), cap=1.0) * min(1.0, economy.rice_output_index(anom[y]))
        coch = coch_full * (PLEDGE_SHARE if y < 1764 else cap_c[y])
        garr_cost = 12 * (GARRISON["regular"] * COST_RS_MONTH["regular"] + GARRISON["irregular"] * COST_RS_MONTH["irregular"])
        war = 0.0
        if y == 1763:
            att, st = results["bharathapuzha-1763"][2], None
            war = 3 * (sum(x for x in (DEF_1763["regular"][0], DEF_1763["regular"][1])) / 2 * COST_RS_MONTH["regular"]
                       + sum(DEF_1763["irregular"]) / 2 * COST_RS_MONTH["irregular"])
        if y == 1766:
            war = 4 * (sum(LINE["regular"]) / 2 * COST_RS_MONTH["regular"] + sum(LINE["irregular"]) / 2 * COST_RS_MONTH["irregular"])
        fr.append({"year": y, "travancore_rs": trav, "cochin_cap_adj_rs": coch, "total_rs": trav + coch,
                   "garrison_cost_rs": garr_cost, "war_cost_rs": war,
                   "net_rs": trav + coch - garr_cost - war,
                   "amsterdam_pepper_fl": float(pd.read_csv("data/processed/pepper_amsterdam.csv").set_index("year").loc[y, "pepper_fl_per_pond"])})
    fr = pd.DataFrame(fr)
    with Run("econ", "1758-1767", SEED, inputs={"pledge_share": PLEDGE_SHARE, "garrison": GARRISON,
                                                 "cost_rs_month": COST_RS_MONTH, "cochin_union": 1764,
                                                 "capacity": "A-F2", "tribute_scenario_rs": CHAMPION_TRIBUTE_RS}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"Total revenue 1758 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1767 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"war cost 1763 {fr.war_cost_rs[5]/1e5:.2f} lakh, 1766 {fr.war_cost_rs[8]/1e5:.2f} lakh; "
                       f"tribute scenario Rs {CHAMPION_TRIBUTE_RS/1e5:.0f} lakh = {CHAMPION_TRIBUTE_RS/fr.total_rs[8]:.1%} of 1766 revenue")
        print(run.summary)
        print(fr.round(0).to_string())


if __name__ == "__main__":
    main("--canon" in sys.argv)
