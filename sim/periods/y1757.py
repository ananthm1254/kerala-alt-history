"""Period 1757: the northern expedition (butterfly E1), the monsoon, revenue, population.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1757.py [--canon]

Without --canon it only prints the Monte Carlo comparison of the timing options (no run logged).
With --canon it writes the canon runs (ids below) for the option chosen by the user.
Every force size here is an ASSUMPTION (no source gives the 1757/1762 strengths); they are logged
as inputs and drawn from ranges in the Monte Carlo so the result does not hinge on one guess.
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

SEED = 1757
N_MC = 5000

# --- assumptions (logged) -------------------------------------------------------------------
FORCE = {  # Travancore field force: part of the 50,000 (Orme: 10,000 drilled); rest hold the south
    "trav_regular": (3000, 5000), "trav_irregular": (8000, 15000),
    "cochin_irregular": (2000, 5000),       # Paliath Achan's levies
}
ZAMORIN_IN_COCHIN = (12000, 25000)          # Nair levies + Mappila matchlockmen, all irregular
SPLIT = {"field": 0.45, "cranganore": 0.15, "thrissur": 0.40}   # how the occupation force is deployed
HYDER_DRAIN = (0.75, 0.95)                   # share left after the July 1757 Mysore-Palakkad blow
COST_RS_MONTH = {"regular": 3.0, "irregular": 1.5}   # A-F3 (assumption, unsourced)
OPTIONS = {
    "A-after-monsoon": {"months": "Oct-Dec 1757", "monsoon": False, "hyder": True},
    "B-before-monsoon": {"months": "Feb-Apr 1757", "monsoon": False, "hyder": False},
    "C-with-hyder": {"months": "Jul-Sep 1757", "monsoon": True, "hyder": True},
}


def draw_forces(rng, opt):
    u = lambda lo_hi: rng.uniform(*lo_hi)
    z = u(ZAMORIN_IN_COCHIN) * (u(HYDER_DRAIN) if opt["hyder"] else 1.0)
    att = {"regular": u(FORCE["trav_regular"]),
           "irregular": u(FORCE["trav_irregular"]) + u(FORCE["cochin_irregular"]),
           "european_led": True, "mods": military.MONSOON_ATTACKER if opt["monsoon"] else 1.0}
    stages = [
        {"name": "Paravur (field battle)", "regular": 0, "irregular": z * SPLIT["field"]},
        {"name": "Siege of Cranganore", "regular": 0, "irregular": z * SPLIT["cranganore"],
         "fortified": True},
        {"name": "Thrissur", "regular": 0, "irregular": z * SPLIT["thrissur"] + 0.3 * z * SPLIT["field"],
         "fortified": True},
    ]
    return att, stages, z


def monte_carlo(p, opt, rng):
    rows = []
    for _ in range(N_MC):
        att, stages, z = draw_forces(rng, opt)
        c = military.campaign(att, stages, p, rng)
        rows.append({"completed": c["completed"], "stages_won": sum(s["a_won"] for s in c["stages"]),
                     "trav_cas": sum(s["casualties_a"] for s in c["stages"]),
                     "zam_cas": sum(s["casualties_b"] for s in c["stages"]), "zamorin_force": z})
    return pd.DataFrame(rows)


def main(canon: bool, option: str = "A-after-monsoon"):
    p = params.military()
    rng = np.random.default_rng(SEED)
    for k, opt in OPTIONS.items():
        df = monte_carlo(p, opt, rng)
        print(f"{k:18s} P(complete)={df.completed.mean():.3f}  P(stall at stage 1/2/3)="
              f"{(df.stages_won == 0).mean():.3f}/{((df.stages_won == 1) & ~df.completed).mean():.3f}/"
              f"{((df.stages_won == 2)).mean():.3f}  Trav cas median={df.trav_cas.median():.0f} "
              f"Zam cas median={df.zam_cas.median():.0f}")
    if not canon:
        return
    opt = OPTIONS[option]
    init = yaml.safe_load((STATE / "initial-1757.yaml").read_text(encoding="utf-8"))

    # 1. campaign (one seeded draw = canon) + its Monte Carlo context
    with Run("mil", "1757", SEED, tag=f"northern-expedition-{option[0]}", inputs={
            "option": option, **opt, "force_ranges": FORCE, "zamorin_in_cochin": ZAMORIN_IN_COCHIN,
            "split": SPLIT, "hyder_drain": HYDER_DRAIN, "params": p.__dict__, "attrition": 0.03}) as run:
        mc = monte_carlo(p, opt, np.random.default_rng(SEED + 1))
        att, stages, z = draw_forces(run.rng, opt)
        c = military.campaign(att, stages, p, run.rng)
        st = pd.DataFrame(c["stages"])
        run.save_table("stages", st)
        run.save_json("draw", {"attacker": att, "zamorin_total": z, "stages_in": stages})
        run.save_table("monte_carlo", mc)
        months = 3
        cost = months * (att["regular"] * COST_RS_MONTH["regular"] + att["irregular"] * COST_RS_MONTH["irregular"])
        run.save_json("cost", {"months": months, "rs": cost, "assumption": "A-F3"})
        run.summary = (f"Option {option}: {'completed' if c['completed'] else 'stalled'} "
                       f"({sum(st.a_won)}/{len(stages)} stages); Trav cas {st.casualties_a.sum()}, "
                       f"Zamorin cas {st.casualties_b.sum()}; P(complete) MC={mc.completed.mean():.3f}; "
                       f"cost ~Rs {cost/1e5:.2f} lakh")
        print(run.summary)
        print(st.to_string())
        print({"attacker": {k: round(v) if isinstance(v, float) else v for k, v in att.items()}, "zamorin": round(z)})
        war_deaths = {"travancore": int(st.casualties_a.sum() * 0.8), "cochin": int(st.casualties_a.sum() * 0.2)}

    # 2. monsoon 1757
    with Run("clim", "1757", SEED) as run:
        cl = climate.series([1757], run.rng)
        run.save_table("monsoon", cl)
        r = cl.iloc[0]
        rice = economy.rice_output_index(r.kerala_anom)
        exm = economy.food_shock_excess_mortality(r.kerala_anom)
        run.summary = (f"1757 JJAS Kerala {r.kerala_anom:+.1%} ({r.source}, epoch {r.epoch}); "
                       f"rice output index {rice:.3f}; food excess mortality {exm:.4f}")
        print(run.summary)

    # 3. revenue and population, 1757 -> Jan 1758
    real = shk.load(["real"])
    with Run("econ", "1757", SEED, inputs={"rho": params.fiscal().rho, "campaign_cost_rs": cost,
                                           "rice_index": rice}) as run:
        pop = init["population"]["travancore"]["total"]
        rev = economy.revenue(pop, 1757, params.fiscal()) * min(1.0, rice)  # A-E4: land revenue tracks harvest
        run.save_json("fiscal", {"revenue_rs": rev, "campaign_cost_rs": cost, "cost_share": cost / rev,
                                 "cpi_rel_1810": economy.cpi_rel(1757)})
        run.summary = f"Travancore revenue ~Rs {rev/1e5:.1f} lakh; campaign cost {cost/rev:.1%} of it"
        print(run.summary)

    with Run("demog", "1757", SEED, shocks=[s["id"] for s in real]) as run:
        dp = params.demography()
        divs = {u: demography.Division(u, {g: v["total"] * v["shares_pct"][g] / 100 for g in demography.GROUPS})
                for u, v in init["population"].items()}
        extra = [{"id": "food-1757", "years": [1757], "engine": "demography", "target": "excess_mortality",
                  "op": "add", "value": exm, "kind": "sim"}] if exm else []
        df = demography.project(divs, range(1757, 1758), dp, real + extra)
        end = {u: d.total - war_deaths.get(u, 0) for u, d in divs.items()}
        run.save_table("flows", df)
        run.save_json("jan1758", end)
        run.summary = "Jan 1758: " + ", ".join(f"{u} {v/1e6:.3f}M" for u, v in end.items())
        print(run.summary)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main("--canon" in sys.argv, *(args[:1]))
