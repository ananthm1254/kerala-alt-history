"""Period 1808-1817: Velu Thampi's revolt against the Company (E8, real causes, simulated scale; Malabar nobles and
Pazhassi may join), Balarama Varma's death and the Ranis, Munro's reforms (courts, devaswoms, 1812 slave-trade ban),
vaccination and the start of the public-health curve, missions, the 1817 education rescript (here funded and opened
to avarna children), and the first legal steps against caste disabilities.

Run from sim/:  PYTHONPATH=. python3 periods/y1808_1817.py [--canon]
Assumptions are A-V* (register in sim/ENGINES.md). Real anchors in research/real-1800-1817.md.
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

SEED = 1808
MC_SEED = 18088
N_MC = 3000
YEARS = list(range(1808, 1818))
START = "runs/demog-1798-1807-s1798/jan1808_groups.json"
PRIOR_CLIM = "runs/clim-1798-1807-s1798/monsoon.csv"
PRIOR_POL = "runs/pol-1798-1807-centralise-s1799/grievance.csv"
PRIOR_SOC = "runs/soc-1798-1807-s1798/state_jan1808.json"
PRIOR_ECON = "runs/econ-1798-1807-s1798/fiscal.csv"
import yaml as _y
_prev = _y.safe_load(open("runs/econ-1798-1807-s1798/inputs.yaml"))["inputs"]
ORD_SHARE = float(_prev["ordinary_costs_share"])   # drawn in econ-1798-1807-s1798 (A-U10)
SUB_SHARE = float(_prev["sub_share"])              # drawn in econ-1798-1807-s1798 (A-U9)
SUB_FIXED = float(pd.read_csv("runs/econ-1798-1807-s1798/fiscal.csv").set_index("year").loc[1805, "subsidy_due_rs"])
CPI_WINDOW = 5
LOSER_CAP = 0.5
u = pk.u

# --- A-V1: Velu Thampi's revolt. His personal grievance in 1808 comes from the Resident's interference and the
# subsidy (Macaulay pressed for arrears and cuts in our history). Here there are no arrears; the trigger is the
# subsidy level, the Resident's demand that the kingdom's own troops be cut, and his own insecurity after 1807.
# P(he rises in 1808-09): drawn 0.55-0.85 (real causes partly weaker: no arrears; partly stronger: a larger subsidy).
P_REVOLT = (0.55, 0.85)
# A-V2: who joins. Paliath Achan (Cochin): real, 0.8. Malabar nobles: P = 0.15 + 0.15 x their grievance (E8 "may join").
# Pazhassi (karyakkar of Wayanad, anti-Company): 0.4.
P_PALIATH = 0.8
P_PAZHASSI = 0.2          # review fix: a loyal karyakkar with no war against the Company behind him (was 0.4)
# A-V3: forces. Real: 20,000-30,000 Nairs with 18 guns at Quilon vs Chalmers; Cochin attack ~3,000 vs Hewitt;
# St Leger's column via Aramboly. Company regulars are European-officered.
QUILON = {"rebels": {"regular": (2000, 4000), "irregular": (18000, 26000)},
          "company": {"regular_european": (2000, 3000), "regular": (0, 500)}}
COCHIN = {"rebels": {"regular": (0, 300), "irregular": (2500, 4000)}, "company": {"regular_european": (600, 900)}}
ARAMBOLY = {"rebels": {"regular": (1500, 3000), "irregular": (5000, 10000)},
            "company": {"regular_european": (4000, 7000)}}
MALABAR_FRONT = {"rebels": {"regular": (500, 1500), "irregular": (6000, 15000)},
                 "company": {"regular_european": (2500, 4500)}}
CIVIL_LOSS = (0.002, 0.006)             # civilians dead in the war zones (Travancore, Cochin; Malabar if it joins)
INDEMNITY_SHARE = (0.15, 0.30)          # war indemnity as a share of a year's revenue (real amount unknown)
# A-V10: fates after a failed revolt. Velu Thampi (baseline real: suicide when cornered, Mar 1809): dies 0.8,
# captured and exiled 0.15, escapes abroad 0.05. Pazhassi if he joined: killed 0.55, captured/exiled 0.25,
# holds out in the Wayanad forests 0.20 (then the A-U5 guerrilla model continues next period).
FATE_VT = {"dies": 0.80, "exiled": 0.15, "escapes": 0.05}
# Pazhassi, if he joins: the A-U5 guerrilla model each year from 1809: P(killed) 0.12-0.25, P(captured and exiled)
# 0.08-0.15, P(negotiated surrender) 0.05-0.10 (lower than A-U5's deal: he broke faith)
PZ_KILL = (0.12, 0.25)
PZ_CAPTURE = (0.08, 0.15)
PZ_DEAL = (0.05, 0.10)
PZ_LOSS = (150, 400)
KILLED_SHARE = (0.4, 0.5)              # A-V12: share of engine casualties (killed + wounded) who die
WAR_REVENUE_LOSS = (0.10, 0.20)         # A-V11: revenue lost in 1809 in divisions where fighting took place
WAYANAD_SHARE = 0.05                    # Wayanad's share of Malabar (people and revenue) for a Pazhassi-only rising

# --- A-V4: reforms 1810-17 (real items, with ◆ extensions recommended for the user's directions)
REFORMS = {
    1811: ["courts", "devaswom_takeover"],                         # real: Munro
    1812: ["slave_trade_ban"],                                    # real (Travancore); extended to all four divisions (E16 ◇)
    1813: ["vaccination"],                                         # real (cn); begins the PHI path
    1817: ["rescript", "ornaments", "caste_taxes_partial"],         # real: Reddi Rao and the Rani
}
HURT = {"devaswom_takeover": {"temple_trustees": 0.8}, "courts": {"nair_chiefs": 0.2, "officials": 0.2},
        "slave_trade_ban": {"jenmis": 0.3}, "rescript_open": {"temple_trustees": 0.3, "savarna_conservatives": 0.6},
        "ornaments": {"savarna_conservatives": 0.2}, "caste_taxes_partial": {"savarna_conservatives": 0.1}}
LEGIT = {1808: 1.3, 1809: 1.4, 1810: 1.3, **{y: 1.2 for y in range(1811, 1815)}, **{y: 1.25 for y in range(1815, 1818)}}
# review fix: a foreign Dewan (Munro 1811-14) and a regency for an infant (1815-) raise the multiplier above 1
STANDING = 0.3          # A-V4b: each reform keeps hurting its opponents at 30% of its first-year weight while in force
DISTURBANCE_BELOW = 0.03  # A-V13: an event drawn at a hazard below 3% is a local disturbance, not fought out
RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}

# --- A-V5: the 1817 rescript as implemented (user decides; recommended 'funded-open')
RESCRIPTS = {
    "real": {"rs_per_head": 0.004, "open": {"avarna": 0.0, "bonded": 0.0}, "girls": 0.05},
    "funded-open": {"rs_per_head": 0.012, "open": {"avarna": 0.35, "bonded": 0.0}, "girls": 0.10},
    "universal": {"rs_per_head": 0.025, "open": {"avarna": 1.0, "bonded": 0.5}, "girls": 0.25},
}
RESCRIPT = "funded-open"
# rs_per_head: nominal rupees per head of division population a year on state vernacular schools (1817 prices);
# real Travancore ~Rs 0.004 (a few thousand rupees), 'funded-open' about Rs 16,000 for Travancore in 1817.
# --- A-V6: mission presence (converts index for avarna/bonded; mission school places per child), real-like growth
MISSIONS = {"travancore": {1808: 0.05, 1813: 0.08, 1817: 0.14}, "cochin": {1816: 0.0, 1817: 0.03}}
# --- A-V7: public health. PHI path (real-like): 0 until 1813 vaccination; Travancore/Cochin rise 0.012/yr after it;
# Malabar and Canara lag (vaccination extended from 1815, 0.008/yr)
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
GARRISON = {"regular": 2000, "irregular": 3000}
SUB_FLOOR = 240310 + 401655              # the 1795 subsidy plus the real 1805 addition (A-U9 floor)
NAIR_BN_SAVING = 0.02                    # A-V14: ordinary costs fall 2 points of revenue after the Nair battalions are disbanded
COST_RS_MONTH = {"regular": 3.0, "irregular": 1.5}
ECON_INDEX = {"avarna": 0.12, "bonded": 0.0}
P_MIL = params.military()


def battle(rng, cfg, mods=1.0, rebels_defend=False, fortified=False):
    """A-V3b (review fix): who defends and whether the defender is fortified. Returns rebel-centred fields:
    ``rebels_win``, ``p_rebels``, ``rebel_cas``, ``company_cas``."""
    reb = {k: u(rng, v) for k, v in cfg["rebels"].items()}
    co = {k: u(rng, v) for k, v in cfg["company"].items()}
    co.setdefault("regular", 0.0); co["irregular"] = 0.0
    if rebels_defend:
        a, d = {**co, "mods": mods}, {**reb, "fortified": fortified}
    else:
        a, d = {**reb, "mods": mods}, {**co, "fortified": fortified}
    r = military.resolve(a, d, P_MIL, rng, LOSER_CAP)
    rw = (not r["a_won"]) if rebels_defend else r["a_won"]
    return {"rebels": sum(reb.values()), "company": co.get("regular_european", 0) + co["regular"],
            "rebels_defend": rebels_defend, "fortified": fortified, "rebels_win": bool(rw),
            "p_rebels": (1 - r["p_a"]) if rebels_defend else r["p_a"],
            "rebel_cas": r["casualties_b"] if rebels_defend else r["casualties_a"],
            "company_cas": r["casualties_a"] if rebels_defend else r["casualties_b"]}


def revolt(rng, G_nobles: float):
    p_rev = u(rng, P_REVOLT)
    if rng.random() >= p_rev:
        return {"revolt": False, "p_revolt": p_rev}
    joins = {"paliath": bool(rng.random() < P_PALIATH),
             "malabar_nobles": bool(rng.random() < min(0.6, 0.15 + 0.15 * G_nobles)),
             "pazhassi": bool(rng.random() < P_PAZHASSI)}
    fights = {"quilon": battle(rng, QUILON)}                                     # rebels attack the cantonment
    if joins["paliath"]:
        fights["cochin"] = battle(rng, COCHIN, fortified=True)                  # attack on Fort Cochin (19 Jan)
    fights["aramboly"] = battle(rng, ARAMBOLY, rebels_defend=True, fortified=True)   # Company forces the rebels' lines
    if joins["malabar_nobles"]:
        fights["malabar"] = battle(rng, MALABAR_FRONT)
    guerrilla = None
    if joins["pazhassi"]:                                                        # A-U5 guerrilla model (review fix)
        guerrilla = {"years": [], "fate": "holds out"}
        for y in range(1809, 1818):
            guerrilla["years"].append(y)
            r = rng.random(); pk_ = u(rng, PZ_KILL); pd_ = u(rng, PZ_CAPTURE); pdl = u(rng, PZ_DEAL)
            if r < pk_:
                guerrilla["fate"] = f"killed {y}"; break
            if r < pk_ + pd_:
                guerrilla["fate"] = f"captured and exiled {y}"; break
            if r < pk_ + pd_ + pdl:
                guerrilla["fate"] = f"negotiated surrender {y}"; break
    wins = sum(f["rebels_win"] for f in fights.values())
    # A-V8: the Company always prevails in the end (it can bring the Madras army); rebel wins prolong the war
    months = 3 + 2 * wins + (3 if joins["malabar_nobles"] else 0)
    return {"revolt": True, "p_revolt": p_rev, "joins": joins, "fights": fights, "rebel_wins": wins, "months": months,
            "guerrilla": guerrilla,
            "rebel_cas_south": sum(f["rebel_cas"] for k, f in fights.items() if k != "malabar"),
            "rebel_cas_malabar": fights["malabar"]["rebel_cas"] if "malabar" in fights else 0,
            "company_cas": sum(f["company_cas"] for f in fights.values())}


def mc(G_nobles):
    rng = np.random.default_rng(MC_SEED)
    rows = []
    for _ in range(N_MC):
        r = revolt(rng, G_nobles)
        rows.append({"revolt": r["revolt"], **({"malabar": r["joins"]["malabar_nobles"], "pazhassi": r["joins"]["pazhassi"],
                     "wins": r["rebel_wins"], "months": r["months"], "rebel_cas": r["rebel_cas_south"] + r["rebel_cas_malabar"],
                     "company_cas": r["company_cas"], "cochin_falls": r["fights"].get("cochin", {}).get("rebels_win", False),
                     "aramboly_holds": r["fights"]["aramboly"]["rebels_win"]} if r["revolt"] else {})})
    return pd.DataFrame(rows)


def phi(div, y):
    start, slope = PHI_SLOPE[div]
    return max(0.0, (y - start) * slope)


def main(canon: bool):
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G0 = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    m = mc(G0.get("malabar_nobles", 0.0))
    rv = m[m.revolt == True]
    print(f"1808-09: P(revolt)={m.revolt.mean():.3f}; given revolt: P(Malabar nobles)={rv.malabar.mean():.3f} "
          f"P(Pazhassi)={rv.pazhassi.mean():.3f}; rebel wins mean {rv.wins.mean():.2f}; months median {rv.months.median():.0f}; "
          f"rebel cas median {rv.rebel_cas.median():.0f}, Company {rv.company_cas.median():.0f}; "
          f"P(Cochin falls)={rv.cochin_falls.mean():.3f} P(Aramboly holds)={rv.aramboly_holds.mean():.3f}")
    if not canon:
        return
    rng_soc = np.random.default_rng(18177)

    with Run("clim", "1808-1817", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    with Run("mil", "1808-1817", 1808, tag="velu-thampi-revolt", inputs={
            "p_revolt": P_REVOLT, "p_paliath": P_PALIATH, "p_pazhassi": P_PAZHASSI, "G_malabar_nobles": G0.get("malabar_nobles"),
            "quilon": QUILON, "cochin": COCHIN, "aramboly": ARAMBOLY, "malabar": MALABAR_FRONT, "mc_seed": MC_SEED,
            "civil_loss": CIVIL_LOSS, "indemnity": INDEMNITY_SHARE, "fate_vt": FATE_VT, "pz": [PZ_KILL, PZ_CAPTURE, PZ_DEAL],
            "war_revenue_loss": WAR_REVENUE_LOSS, "killed_share": KILLED_SHARE}) as run:
        rv_draw = revolt(run.rng, G0.get("malabar_nobles", 0.0))
        civ = u(run.rng, CIVIL_LOSS) if rv_draw["revolt"] else 0.0
        indem = u(run.rng, INDEMNITY_SHARE) if rv_draw["revolt"] else 0.0
        rev_loss = u(run.rng, WAR_REVENUE_LOSS) if rv_draw["revolt"] else 0.0
        fates = {}
        killed = u(run.rng, KILLED_SHARE)
        if rv_draw["revolt"]:
            fates["velu_thampi"] = str(run.rng.choice(list(FATE_VT), p=list(FATE_VT.values())))
            if rv_draw["guerrilla"]:
                fates["pazhassi"] = rv_draw["guerrilla"]["fate"]
                rv_draw["guerrilla"]["losses"] = {y: u(run.rng, PZ_LOSS) for y in rv_draw["guerrilla"]["years"]}
        rv_draw["fates"] = fates; rv_draw["revenue_loss_1809"] = rev_loss; rv_draw["killed_share"] = killed
        run.save_json("draw", {**rv_draw, "civil_loss": civ, "indemnity_share": indem}); run.save_table("monte_carlo", m)
        if rv_draw["revolt"]:
            run.summary = (f"Revolt (P={rv_draw['p_revolt']:.2f}); joins {rv_draw['joins']}; "
                           + "; ".join(f"{k}: {'rebels win' if f['rebels_win'] else 'rebels beaten'} (P(rebels)={f['p_rebels']:.2f}, {f['rebels']:,.0f} v {f['company']:,.0f}, "
                                       f"cas rebels {f['rebel_cas']}/Company {f['company_cas']})" for k, f in rv_draw["fights"].items())
                           + f"; {rv_draw['months']} months; civil loss {civ:.2%}; indemnity {indem:.0%} of revenue; revenue loss 1809 {rev_loss:.0%}; fates {fates}")
        else:
            run.summary = f"No revolt (P={rv_draw['p_revolt']:.2f})"
        print(run.summary)

    # reform grievance 1808-17 (politics after the revolt)
    sp = params.society()
    with Run("pol", "1808-1817", 1811, tag=RESCRIPT, inputs={"reforms": REFORMS, "hurt": HURT, "legit": LEGIT,
                                                              "rescript": RESCRIPTS[RESCRIPT]}) as run:
        G = {k: v for k, v in G0.items() if k not in ("people", "nair_brigade")}
        if rv_draw["revolt"]:
            G["nair_chiefs"] = G.get("nair_chiefs", 0.0) * 0.3          # leaders dead or exiled; chiefs cowed
        rows, events = [], []
        active = set()
        def key_of(item):
            return "rescript_open" if (item == "rescript" and RESCRIPTS[RESCRIPT]["open"]["avarna"] > 0) else item
        for y in YEARS:
            hurt = {}
            for item in active:                       # standing hurt of reforms already in force
                for g, h in HURT.get(key_of(item), {}).items():
                    hurt[g] = hurt.get(g, 0.0) + STANDING * h
            for item in REFORMS.get(y, []):
                for g, h in HURT.get(key_of(item), {}).items():
                    hurt[g] = hurt.get(g, 0.0) + h
                active.add(item)
            hurt["malabar_nobles"] = hurt.get("malabar_nobles", 0.0) + 0.35
            hurt["jenmis"] = hurt.get("jenmis", 0.0) + 0.2
            hurt["canara_chiefs"] = hurt.get("canara_chiefs", 0.0) + 0.2
            acute = {g: v for g, v in hurt.items() if g in ("temple_trustees", "savarna_conservatives")}
            G = society.grievance_step(sp, G, hurt)
            for g, v in sorted(G.items()):
                if y in (1808, 1809) and rv_draw["revolt"]:
                    break                     # the revolt itself is these years' event
                h = society.revolt_hazard(sp, v, LEGIT[y], acute.get(g, 0.0))
                if run.rng.random() < h:
                    ev = {"year": y, "group": g, "hazard": h}
                    if h < DISTURBANCE_BELOW:
                        ev["kind"] = "disturbance"
                    else:
                        f = battle(run.rng, RISING)
                        ev.update(kind="rising", rebels_win=f["rebels_win"], p_rebels=f["p_rebels"],
                                  rebel_cas=f["rebel_cas"], company_cas=f["company_cas"])
                    events.append(ev)
            rows.append({"year": y, **{f"G_{g}": v for g, v in G.items()}})
        pol = pd.DataFrame(rows)
        run.save_table("grievance", pol); run.save_json("events", events)
        run.summary = "events after the revolt: " + (", ".join(f"{e['year']} {e['group']} {e['kind']} (h={e['hazard']:.3f})"
                                                                + (f" {'rebels win' if e['rebels_win'] else 'suppressed'}" if e['kind'] == 'rising' else "")
                                                                for e in events) or "none")
        print(run.summary)

    # ---------------- demography (PHI path from 1813)
    shocks = shk.load(["real"])
    start = json.load(open(START))
    with Run("demog", "1808-1817", SEED, shocks=[s["id"] for s in shocks],
             inputs={"start": START, "phi_slope": PHI_SLOPE, "civil_loss": civ, "killed_share": rv_draw.get("killed_share")}) as run:
        dp = params.demography()
        divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
        rows = []
        phi_path = {d: (lambda y, d=d: phi(d, y)) for d in divs}
        for y in YEARS:
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + pk.food_shocks(y, anom, can), phi_path=phi_path))
            dead = {}
            if y == 1809 and rv_draw["revolt"]:      # rebels' dead: 80% Travancore, 20% Cochin; civilians in the war zones
                ks = rv_draw["killed_share"]
                dead["travancore"] = 0.8 * rv_draw["rebel_cas_south"] * ks + civ * divs["travancore"].total
                dead["cochin"] = 0.2 * rv_draw["rebel_cas_south"] * ks + civ * divs["cochin"].total
                dead["malabar"] = rv_draw["rebel_cas_malabar"] * ks + (civ * WAYANAD_SHARE * divs["malabar"].total if rv_draw["guerrilla"] else 0.0)
            if rv_draw.get("guerrilla") and y in rv_draw["guerrilla"].get("losses", {}):
                dead["malabar"] = dead.get("malabar", 0.0) + rv_draw["guerrilla"]["losses"][y] * rv_draw["killed_share"]
            for k, n in dead.items():
                d = divs[k]; tot = d.total
                for g in demography.GROUPS:
                    d.pop[g] -= n * d.pop[g] / tot
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1818", {k: d.total for k, d in divs.items()})
        run.save_json("jan1818_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1818: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    # ---------------- economy
    cap = {"cochin": economy.capacity_path(1764, YEARS), "malabar": economy.capacity_path(1792, YEARS, 0.45, 10),
           "canara": economy.capacity_path(1799, YEARS, 0.45, 10)}
    sub_base = pd.read_csv(PRIOR_ECON).subsidy_due_rs.iloc[-1]
    _p = pd.read_csv(PRIOR_ECON)
    rows, prev_total, arrears = [], float(_p.total_rs.iloc[-1]), float(_p.arrears_rs.iloc[-1])   # review fix: seed 1807
    rs_head = RESCRIPTS[RESCRIPT]["rs_per_head"]
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y])); rk = min(1.0, economy.rice_output_index(can[y]))
        px = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel(1757)
        rev = {"travancore": economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), cpi_window=CPI_WINDOW) * ri}
        for k in ("cochin", "malabar"):
            rev[k] = economy.revenue(pops.loc[y, k], y, params.fiscal(), cap=cap[k][y], cpi_window=CPI_WINDOW) * ri
        rev["canara"] = economy.revenue(pops.loc[y, "canara"], y, params.fiscal(), cap=cap["canara"][y], cpi_window=CPI_WINDOW) * rk
        if y == 1809 and rv_draw["revolt"]:
            for k in ("travancore", "cochin"):
                rev[k] *= 1 - rev_loss
            if "malabar" in rv_draw["fights"]:
                rev["malabar"] *= 1 - rev_loss
            elif rv_draw["guerrilla"]:
                rev["malabar"] *= 1 - rev_loss * WAYANAD_SHARE
        total = sum(rev.values())
        sub = SUB_FIXED                    # A-U9b: the 1805 treaty sum (review-cycle fix: was re-indexed to revenue yearly)
        war = 0.0
        if rv_draw["revolt"] and y in (1808, 1809):   # the rising began in late December: 1/8 of the cost in 1808
            share_y = 0.125 if y == 1808 else 0.875
            war = px * rv_draw["months"] * share_y * (GARRISON["regular"] * COST_RS_MONTH["regular"]
                                                      + GARRISON["irregular"] * COST_RS_MONTH["irregular"]) * 4
        indemnity = indem * total if (rv_draw["revolt"] and y == 1809) else 0.0
        schools = (rs_head * economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
                   * sum(pops.loc[y, k] for k in rev) * (0.5 if y == 1817 else 1.0)) if y >= 1817 else 0.0   # June 1817
        reform_cost = (0.01 * total if y >= 1811 else 0.0)            # A-V9: Munro's courts and police, ~1% of revenue
        prog = 160000                 # contract rupees
        ordinary = (ORD_SHARE - (NAIR_BN_SAVING if (rv_draw["revolt"] and y >= 1810) else 0.0)) * total
        available = total - ordinary - prog - war - indemnity - schools - reform_cost
        paid = min(sub + arrears, max(available, 0.0))
        arrears = sub + arrears - paid
        rows.append({"year": y, **{f"{k}_rs": v for k, v in rev.items()}, "total_rs": total, "subsidy_rs": sub,
                     "war_rs": war, "indemnity_rs": indemnity, "schools_rs": schools, "reform_rs": reform_cost,
                     "arrears_rs": arrears, "surplus_rs": available - paid})
        prev_total = total
    fr = pd.DataFrame(rows)
    with Run("econ", "1808-1817", SEED, inputs={"rescript": RESCRIPTS[RESCRIPT], "sub_share": SUB_SHARE, "ord_share": ORD_SHARE,
                                                "indemnity_share": indem, "cpi_window": CPI_WINDOW}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"revenue 1808 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1817 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh; "
                       f"indemnity Rs {fr.indemnity_rs.sum()/1e5:.1f} lakh; schools 1817 Rs {fr.schools_rs.iloc[-1]/1e5:.2f} lakh; "
                       f"arrears end-1817 Rs {arrears/1e5:.1f} lakh")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(2).to_string())

    # ---------------- society
    st = pk.load_state(PRIOR_SOC)
    srows, sev = [], []
    rsc = RESCRIPTS[RESCRIPT]
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        px = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel(1757)
        policy = {}
        for d in g:
            mis = np.interp(y, list(MISSIONS.get(d, {1800: 0.0}).keys()), list(MISSIONS.get(d, {1800: 0.0}).values()))
            pol_d = {"econ": ECON_INDEX, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1,
                     "state_rs": 0.0}            # the Huzur school is a higher school, not in literacy
            if y >= 1817:
                pol_d["state_rs"] += (rsc["rs_per_head"] * economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
                                      * sum(g[d].values()) * (0.5 if y == 1817 else 1.0))
                pol_d["open"] = rsc["open"]; pol_d["girls"] = rsc["girls"]
            ab = []
            if y == 1812:
                ab.append("slave_trade")
            pol_d["abolish"] = ab
            policy[d] = pol_d
        r, e = pk.society_year(sp, st, y, g, policy, rng_soc)
        srows += r; sev += e
        if y == 1817:   # partial removals (weights halved): ornaments ban and caste taxes for Ezhavas and others
            st.setdefault("partial", {})
            for d in st["in_force"]:   # Travancore/Cochin real (extended to all ryots); Malabar/Canara an E16 extension
                st["partial"][d] = {"dress_codes": 0.5, "caste_taxes": 0.5,
                                    "school_exclusion": 0.65 if RESCRIPTS[RESCRIPT]["open"]["avarna"] > 0 else 1.0}
    sdf = pd.DataFrame(srows)
    with Run("soc", "1808-1817", SEED, inputs={"prior": PRIOR_SOC, "rescript": rsc, "missions": MISSIONS, "phi_slope": PHI_SLOPE}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1818.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1817 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; disabilities {last.disabilities.round(2).to_dict()}; caste agitations: {len(sev)}"
                       + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
