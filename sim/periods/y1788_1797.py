"""Period 1788-1797: Tipu's assaults on Nedumkotta (Dec 1789, Apr 1790) and the Periyar line, the Malabar Hindu
refugee wave (1788-90), the Third Anglo-Mysore War, Malabar joining the kingdom (1792, anchor E5), the Malabar
settlement and Pazhassi Raja (E6), Kesavadas's programme (the first modest modernisation), and the society engine
(literacy, reform grievance, caste) from its 1788 start.

Run from sim/:  PYTHONPATH=. python3 periods/y1788_1797.py [--canon]
Assumptions are A-T* (register in sim/ENGINES.md). Real anchors in research/real-1788-1799.md.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from kerala_sim import params, shocks as shk
from kerala_sim.engines import climate, demography, economy, military, society
from kerala_sim import periodkit as pk
from kerala_sim.runlog import Run

SEED = 1788
MC_SEED = 17888
N_MC = 5000
LOSER_CAP = 0.5
YEARS = list(range(1788, 1798))
START = "runs/demog-1778-1787-s1778/jan1788_groups.json"
PRIOR_CLIM = "runs/clim-1778-1787-s1778/monsoon.csv"
CPI_WINDOW = 5                                         # A-F6

# --- A-T1: Tipu's Dec 1789 assault (real: a night assault inside the ditch, repulsed; ~1,000 Mysore and ~200
# Travancore casualties). Force sizes are not known: ranges.
DEC_ATT = {"total": (8000, 15000), "drilled": (0.5, 0.75)}
MYSORE_EUR_P = 0.3                                    # few French officers left with Tipu after 1784
DEC_LINE = {"regular": (3000, 6000), "irregular": (8000, 20000)}     # the threatened sector
NIGHT_SURPRISE = (1.0, 1.3)                           # A-M3 as a range: the column got inside the ditch
# A-T2: the April 1790 assault with the siege train (real: the Lines breached ~12 Apr)
APR_ATT = {"total": (20000, 35000), "drilled": (0.5, 0.7)}
SIEGE_GUNS = (1.3, 2.0)                               # attacker multiplier against fortifications (siege train)
APR_LINE = {"regular": (6000, 10000), "irregular": (15000, 30000)}
PERIYAR = {"regular": (8000, 14000), "irregular": (20000, 40000)}    # the whole army concentrated behind the river
PERIYAR_BONUS = {"flood": (1.5, 2.5), "dry": (1.2, 1.5)}             # river in spate (May) or low (Jan-Apr)
# A-T12: Tipu attempts the Periyar only if time allows before the monsoon and Medows' advance (real: no attempt
# after the April breach). P(attempt): breach in December 0.8 (dry-season crossing); breach in April 0.3 (in flood)
P_ATTEMPT = {"dec": 0.8, "apr": 0.3}
PERIYAR_MONSOON = (0.6, 1.0)                          # May: A-M1 range
# A-T3: the two Company battalions in Travancore pay (from 1788) are kept out of the fighting by Madras
# (real: Holland's government) in both assaults. Sensitivity: engaged.
COMPANY_BNS = 1800
COMPANY_ENGAGED = False
TRAV_EUR = False                                      # A-P4 carried (user to review)
# A-T4: devastation if a line falls: share of the Cochin division's people killed or fled for good; capacity hit
DEVASTATION = {"line": (0.005, 0.02), "periyar": (0.02, 0.05)}
CAPACITY_HIT = {"line": 0.15, "periyar": 0.35}
# A-T5: Malabar Hindus fleeing Tipu's 1788-90 campaign into Travancore/Cochin; most return after 1792
REFUGEES = (20000, 60000)
REFUGEE_RETURN = (0.7, 0.9)
REFUGEE_MIX = {"hindu": 0.97, "christian": 0.01, "muslim": 0.02}
MALABAR_WAR_LOSS = (0.005, 0.015)                     # A-T5b: deaths in the 1788-92 campaigns (flight is in REFUGEES)
FORCED_CONVERSION = (0.005, 0.015)                    # A-T5c: share of Malabar Hindus converted 1788-90 who stay Muslim
OLD_REFUGEES = {"travancore": 0.7 * 19000, "cochin": 0.3 * 19000}   # the 1773-74 wave (mig-1768-1777-s1774); return with the same share
# A-T6: Third Mysore War: Travancore field force with the Company, mid-1790 to Mar 1792
WAR_FORCE = {"regular": (3000, 5000), "irregular": (3000, 6000)}
WAR_MONTHS = {1790: 6, 1791: 12, 1792: 3}
WAR_LOSS = (0.03, 0.08)
COMPANY_BN_RS_MONTH = 6100                            # ~1,750 star pagodas/month per battalion (single source)
CRANGANORE_RS = 300000                                # real, 1789
# A-T7: 1795 treaty subsidy (amount unknown): Rs 2-4 lakh a year from 1796
SUBSIDY_1796 = (200000, 400000)
GARRISON = {"regular": 2000, "irregular": 3000}
COST_RS_MONTH = {"regular": 3.0, "irregular": 1.5}

# --- A-T8: the Malabar settlement after 1792 (user decides; recommended: hereditary karyakkar)
SETTLEMENTS = {
    "vassal-rajas": {"cap0": 0.35, "half_life": 14, "hurt": {"malabar_nobles": 0.1, "jenmis": 0.0, "mappila_tenants": 0.3}},
    "karyakkar": {"cap0": 0.45, "half_life": 10, "hurt": {"malabar_nobles": 0.35, "jenmis": 0.35, "mappila_tenants": 0.1}},
    "direct": {"cap0": 0.5, "half_life": 8, "hurt": {"malabar_nobles": 0.8, "jenmis": 0.4, "mappila_tenants": 0.2}},
}
SETTLEMENT = "karyakkar"
# Pazhassi: in 'karyakkar' he is made hereditary karyakkar of Wayanad (E6 guide); his own grievance is lower.
PAZHASSI_HURT = {"vassal-rajas": 0.15, "karyakkar": 0.2, "direct": 0.9}
# --- A-T9: Kesavadas's programme 1792-97 (user decides; recommended 'modest')
PROGRAMMES = {
    "real": {"items": ["alappuzha_port", "chalai_bazaar", "canals"], "hurt": {"nair_chiefs": 0.05}, "rs": 60000},
    "modest": {"items": ["alappuzha_port", "chalai_bazaar", "canals", "udayagiri_arsenal", "salaried_revenue_service",
                         "huzur_school"], "hurt": {"nair_chiefs": 0.3, "temple_trustees": 0.05}, "rs": 160000},
    "bold": {"items": ["alappuzha_port", "chalai_bazaar", "canals", "udayagiri_arsenal", "salaried_revenue_service",
                       "huzur_school", "abolish_chiefs_jurisdiction", "conscript_drill"],
             "hurt": {"nair_chiefs": 0.9, "temple_trustees": 0.2}, "rs": 300000},
}
PROGRAMME = "modest"
HUZUR_SCHOOL_RS = 3000                                 # A-T11: Huzur school for writers, Trivandrum, from 1795 (~120 places at
                                                       # ~Rs 25 a place; a higher school, kept out of the literacy engine)
ECON_INDEX = {"avarna": 0.1, "bonded": 0.0}           # A-S18: lower-caste economic mobility (toddy, coir, trade)
LEGIT = {**{y: 0.7 for y in range(1788, 1798)}, **{y: 1.3 for y in range(1798, 1806)}}   # A-S11: Dharma Raja revered;
                                                       # from 1798 a 16-year-old under palace factions (A-U3)
# A-T13: Sakthan Thampuran's coercive sub-programme at Thrissur (real: broke the Yogiatiripads and chiefs, took temples
# under the state): grievance to the Cochin chiefs and Yogiatiripads from 1791
SAKTHAN_HURT = {"cochin_chiefs": 0.4}


def u(rng, r):
    return rng.uniform(*r)


def assault(rng, att_cfg, line_cfg, mods, company_engaged, mys_eur, att_loss=0.0, def_loss=0.0):
    tot = max(u(rng, att_cfg["total"]) - att_loss, 1000.0); ds = u(rng, att_cfg["drilled"])
    att = {"regular": tot * ds, "irregular": tot * (1 - ds), "european_led": mys_eur, "mods": mods}
    dr, di = u(rng, line_cfg["regular"]), u(rng, line_cfg["irregular"])
    f = max(0.0, 1 - def_loss / (dr + di))
    d = {"name": "Nedumkotta", "regular": dr * f, "irregular": di * f,
         "fortified": True, "european_led": TRAV_EUR, "regular_european": COMPANY_BNS if company_engaged else 0.0}
    return att, d


def war(rng, company_engaged=COMPANY_ENGAGED):
    """Dec 1789 assault; if repulsed, the April 1790 siege assault; if a line falls, the Periyar stand in May."""
    p = params.military()
    out = {"dec_att": None, "apr_att": None}
    mys_eur = bool(rng.random() < MYSORE_EUR_P)          # one draw per war (review fix)
    att, d = assault(rng, DEC_ATT, DEC_LINE, u(rng, NIGHT_SURPRISE), company_engaged, mys_eur)
    r = military.resolve(att, d, p, rng, LOSER_CAP)
    out.update(dec_p=r["p_a"], dec_falls=r["a_won"], dec_cas_m=r["casualties_a"], dec_cas_t=r["casualties_b"],
               dec_mys_eur=att["european_led"], dec_att=att, dec_def=d)
    breached = r["a_won"]
    when = "dec"
    if not breached:
        when = "apr"
        att, d = assault(rng, APR_ATT, APR_LINE, u(rng, SIEGE_GUNS), company_engaged, mys_eur,
                         att_loss=out["dec_cas_m"], def_loss=out["dec_cas_t"])
        r = military.resolve(att, d, p, rng, LOSER_CAP)
        out.update(apr_p=r["p_a"], apr_falls=r["a_won"], apr_cas_m=r["casualties_a"], apr_cas_t=r["casualties_b"], apr_att=att)
        breached = r["a_won"]
        force = {"regular": att["regular"] * 0.85, "irregular": att["irregular"] * 0.85, "european_led": att["european_led"]}
    else:
        out.update(apr_p=np.nan, apr_falls=np.nan, apr_cas_m=0, apr_cas_t=0)
        # Tipu's December force, reinforced by the main army for the spring
        tot = u(rng, APR_ATT["total"]); ds = u(rng, APR_ATT["drilled"])
        force = {"regular": tot * ds * 0.9, "irregular": tot * (1 - ds) * 0.9, "european_led": att["european_led"]}
    out["line_falls"] = bool(breached)
    out["periyar_falls"] = False
    out["per_cas_m"] = out["per_cas_t"] = 0
    out["periyar_attempt"] = False
    if breached and rng.random() < P_ATTEMPT[when]:
        out["periyar_attempt"] = True
        a = {**force, "mods": u(rng, PERIYAR_MONSOON) if when == "apr" else 1.0}
        d = {"regular": u(rng, PERIYAR["regular"]), "irregular": u(rng, PERIYAR["irregular"]), "fortified": False,
             "mods": u(rng, PERIYAR_BONUS["flood" if when == "apr" else "dry"]), "european_led": TRAV_EUR,
             "regular_european": COMPANY_BNS if company_engaged else 0.0}
        r = military.resolve(a, d, p, rng, LOSER_CAP)
        out.update(per_p=r["p_a"], periyar_falls=r["a_won"], per_cas_m=r["casualties_a"], per_cas_t=r["casualties_b"])
    out["outcome"] = ("Periyar falls" if out["periyar_falls"] else "line falls, Periyar holds" if breached
                      else "line holds")
    out["trav_cas"] = out["dec_cas_t"] + out["apr_cas_t"] + out["per_cas_t"]
    out["mys_cas"] = out["dec_cas_m"] + out["apr_cas_m"] + out["per_cas_m"]
    return out


def mc(rng, company_engaged=COMPANY_ENGAGED):
    rows = []
    for _ in range(N_MC):
        o = war(rng, company_engaged)
        rows.append({k: v for k, v in o.items() if not isinstance(v, dict)})
    return pd.DataFrame(rows)


def pazhassi_and_politics(rng, settlement, programme, years):
    """Reform grievance (society engine) for the Malabar nobles, jenmis, Mappila tenants, Nair chiefs and temple
    trustees, and Pazhassi's own revolt hazard from 1793. Returns yearly rows and events."""
    sp = params.society()
    G, rows, events = {}, [], []
    pz_G, pz_revolt = 0.0, False
    for y in years:
        hurt = {}
        if y >= 1792:
            for g, h in programme["hurt"].items():
                hurt[g] = hurt.get(g, 0.0) + h
        if y >= 1793:
            for g, h in SETTLEMENTS[settlement]["hurt"].items():
                hurt[g] = hurt.get(g, 0.0) + h
        if y >= 1791:
            for g, h in SAKTHAN_HURT.items():
                hurt[g] = hurt.get(g, 0.0) + h
        G = society.grievance_step(sp, G, hurt)
        haz = {g: society.revolt_hazard(sp, v, LEGIT.get(y, 1.0)) for g, v in G.items()}
        for g, h in sorted(haz.items()):
            if rng.random() < h:
                events.append({"year": y, "group": g, "hazard": h})
        if y >= 1793 and not pz_revolt:
            pz_G = pz_G * (1 - sp.decay) + PAZHASSI_HURT[settlement]
            h = society.revolt_hazard(sp, pz_G, LEGIT.get(y, 1.3)) * 2.0   # A-T10: Pazhassi's personal hazard x2 (a proven rebel)
            if rng.random() < h:
                pz_revolt = True
                events.append({"year": y, "group": "pazhassi", "hazard": h})
        rows.append({"year": y, **{f"G_{g}": v for g, v in G.items()}, **{f"h_{g}": v for g, v in haz.items()},
                     "pazhassi_G": pz_G, "pazhassi_revolt": pz_revolt})
    return pd.DataFrame(rows), events


def main(canon: bool):
    run_rng = np.random.default_rng(17977)
    m = mc(np.random.default_rng(MC_SEED))
    print("1789-90 Tipu:", m.outcome.value_counts(normalize=True).round(3).to_dict())
    print(f"   P(Dec falls)={m.dec_falls.mean():.3f}  P(Apr falls | Dec held)={m.apr_falls.dropna().mean():.3f}")
    for a in (True, False):
        s = m[m.dec_mys_eur == a]
        print(f"   Mysore Eur={a}: line falls {s.line_falls.mean():.3f}, Periyar {s.periyar_falls.mean():.3f}")
    me = mc(np.random.default_rng(MC_SEED + 1), company_engaged=True)
    print("   Company battalions engaged:", me.outcome.value_counts(normalize=True).round(3).to_dict())
    print("   cas 5/50/95 Trav", [round(m.trav_cas.quantile(q)) for q in (.05, .5, .95)],
          "Mysore", [round(m.mys_cas.quantile(q)) for q in (.05, .5, .95)])
    # settlement x programme sensitivity for Pazhassi and revolts (1,000 draws each)
    sens = []
    for st in SETTLEMENTS:
        for pg in PROGRAMMES:
            r = np.random.default_rng(1793)
            pz = ev = 0
            for _ in range(1000):
                _, e = pazhassi_and_politics(r, st, PROGRAMMES[pg], list(range(1792, 1806)))
                pz += any(x["group"] == "pazhassi" for x in e)
                ev += any(x["group"] != "pazhassi" for x in e)
            sens.append({"settlement": st, "programme": pg, "p_pazhassi_revolt_by_1805": pz / 1000,
                         "p_other_revolt_by_1805": ev / 1000})
    sens = pd.DataFrame(sens)
    print(sens.to_string())
    if not canon:
        return

    with Run("clim", "1788-1797", SEED, inputs={"carried_epochs_from": PRIOR_CLIM}) as run:
        cl = climate.series(YEARS, run.rng, epochs=climate.carried_epochs(pd.read_csv(PRIOR_CLIM)))
        cl["rice_index"] = [economy.rice_output_index(a) for a in cl.kerala_anom]
        run.save_table("monsoon", cl)
        run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
        print(run.summary)
    anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))

    with Run("mil", "1788-1797", 1789, tag="tipu-nedumkotta", inputs={
            "dec": DEC_ATT, "dec_line": DEC_LINE, "night_surprise": NIGHT_SURPRISE, "apr": APR_ATT, "siege_guns": SIEGE_GUNS,
            "apr_line": APR_LINE, "periyar": PERIYAR, "periyar_bonus": PERIYAR_BONUS, "p_attempt": P_ATTEMPT, "mysore_eur_p": MYSORE_EUR_P,
            "company_engaged": COMPANY_ENGAGED, "trav_eur": TRAV_EUR, "loser_cap": LOSER_CAP, "mc_seed": MC_SEED}) as run:
        w = war(run.rng)
        run.save_json("draw", w); run.save_table("monte_carlo", m); run.save_table("monte_carlo_company_engaged", me)
        run.summary = (f"Dec 1789: {'line falls' if w['dec_falls'] else 'repulsed'} (P={w['dec_p']:.2f}); "
                       + ("" if w['dec_falls'] else f"Apr 1790: {'breached' if w['apr_falls'] else 'repulsed'} (P={w['apr_p']:.2f}); ")
                       + f"outcome {w['outcome']}; Trav cas {w['trav_cas']}, Mysore {w['mys_cas']}; "
                       f"MC {m.outcome.value_counts(normalize=True).round(3).to_dict()}")
        print(run.summary)

    with Run("mil", "1788-1797", 1790, tag="third-mysore-war", inputs={"force": WAR_FORCE, "months": WAR_MONTHS,
                                                                       "loss": WAR_LOSS}) as run:
        wf = {k: u(run.rng, v) for k, v in WAR_FORCE.items()}
        wl = u(run.rng, WAR_LOSS)
        war_cas = int((wf["regular"] + wf["irregular"]) * wl)
        run.save_json("force", {"force": wf, "loss": wl, "casualties": war_cas})
        run.summary = f"Field force with the Company 1790-92: {wf['regular']:,.0f} drilled + {wf['irregular']:,.0f} irregular; {war_cas:,} dead or invalided"
        print(run.summary)

    with Run("mig", "1788-1797", 1788, inputs={"refugees": REFUGEES, "return": REFUGEE_RETURN, "mix": REFUGEE_MIX,
                                              "malabar_war_loss": MALABAR_WAR_LOSS, "devastation": DEVASTATION}) as run:
        ref = u(run.rng, REFUGEES); ret = u(run.rng, REFUGEE_RETURN); mwl = u(run.rng, MALABAR_WAR_LOSS)
        conv = u(run.rng, FORCED_CONVERSION)
        dev = 0.0
        if w["line_falls"]:
            dev += u(run.rng, DEVASTATION["line"])
        if w["periyar_falls"]:
            dev += u(run.rng, DEVASTATION["periyar"])
        draws = {"refugees": ref, "return_share": ret, "malabar_war_loss": mwl, "forced_conversion": conv,
                 "cochin_devastation": dev, "old_refugees_returning": ret * 19000}
        run.save_json("draws", draws)
        run.summary = (f"Malabar refugees 1788-90 {ref:,.0f} (return {ret:.0%} in 1792-93, with {ret*19000:,.0f} of the 1773-74 wave); "
                       f"Malabar war deaths {mwl:.1%}; forced conversions {conv:.1%} of Hindus; "
                       f"Cochin devastation {dev:.1%}")
        print(run.summary)

    with Run("pol", "1788-1797", 1792, tag=f"{SETTLEMENT}-{PROGRAMME}", inputs={
            "settlement": SETTLEMENT, "programme": PROGRAMMES[PROGRAMME], "pazhassi_hurt": PAZHASSI_HURT,
            "legit": "0.7 (Dharma Raja)", "society_params": params.society().__dict__}) as run:
        pol, events = pazhassi_and_politics(run.rng, SETTLEMENT, PROGRAMMES[PROGRAMME], YEARS)
        run.save_table("grievance", pol); run.save_table("sensitivity", sens); run.save_json("events", events)
        run.summary = (f"[{SETTLEMENT}, {PROGRAMME}] events 1788-97: " + (", ".join(f"{e['year']} {e['group']}" for e in events) or "none")
                       + "; 1792-1805 P(Pazhassi revolt) " + str(sens[(sens.settlement == SETTLEMENT) & (sens.programme == PROGRAMME)]
                                                                    .p_pazhassi_revolt_by_1805.iloc[0]))
        print(run.summary)

    # ---------------- demography
    shocks = shk.load(["real"])
    shocks += [{"id": f"malabar-war-{y}", "years": [y], "engine": "demography", "target": "excess_mortality", "op": "add",
                "value": mwl / 5, "kind": "sim", "divisions": ["malabar"]} for y in range(1788, 1793)]   # deaths only
    start = json.load(open(START))
    trav_dead = w["trav_cas"] + war_cas
    with Run("demog", "1788-1797", SEED, shocks=[s["id"] for s in shocks],
             inputs={"start": START, "draws": draws, "war_dead": {"trav_1789_90": w["trav_cas"], "war_1790_92": war_cas}}) as run:
        dp = params.demography()
        divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
        rows = []
        flow = {1788: 0.3, 1789: 0.3, 1790: 0.4}
        for y in YEARS:
            food = [{"id": f"food-{y}-{k}", "years": [y], "engine": "demography", "target": "excess_mortality", "op": "add",
                     "value": economy.food_shock_excess_mortality(a), "kind": "sim", "divisions": dv}
                    for k, a, dv in (("k", anom[y], ["travancore", "cochin", "malabar"]), ("c", can[y], ["canara"]))]
            rows.append(demography.project(divs, range(y, y + 1), dp, shocks + food))
            if y in flow:
                for g, sh in REFUGEE_MIX.items():
                    n = ref * flow[y] * sh
                    divs["malabar"].pop[g] -= n
                    divs["travancore"].pop[g] += n * 0.6
                    divs["cochin"].pop[g] += n * 0.4
            if y == 1790:                # forced conversions (1788-90) that are not reversed
                n = conv * divs["malabar"].pop["hindu"]
                divs["malabar"].pop["hindu"] -= n; divs["malabar"].pop["muslim"] += n
            if y in (1792, 1793):        # return after the cession, half each year (both refugee waves)
                for g, sh in REFUGEE_MIX.items():
                    n = ref * ret * 0.5 * sh
                    divs["travancore"].pop[g] -= n * 0.6
                    divs["cochin"].pop[g] -= n * 0.4
                    divs["malabar"].pop[g] += n
                for k, n0 in OLD_REFUGEES.items():
                    n = n0 * ret * 0.5
                    for g, sh in {"hindu": 0.95, "christian": 0.02, "muslim": 0.03}.items():
                        divs[k].pop[g] -= n * sh; divs["malabar"].pop[g] += n * sh
            if y == 1790:
                for k, dead in (("travancore", trav_dead * 0.7), ("cochin", trav_dead * 0.3 + dev * divs["cochin"].total)):
                    d = divs[k]
                    tot = d.total
                    for g in demography.GROUPS:
                        d.pop[g] -= dead * d.pop[g] / tot
        df = pd.concat(rows)
        run.save_table("flows", df)
        run.save_json("jan1798", {k: d.total for k, d in divs.items()})
        run.save_json("jan1798_groups", {k: d.pop for k, d in divs.items()})
        run.summary = "Jan 1798: " + ", ".join(f"{k} {d.total/1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
        pops = df.pivot(index="year", columns="unit", values="total")

    # ---------------- economy
    cap_c = economy.capacity_path(1764, YEARS)
    hit = CAPACITY_HIT["periyar"] if w["periyar_falls"] else CAPACITY_HIT["line"] if w["line_falls"] else 0.0
    st = SETTLEMENTS[SETTLEMENT]
    cap_m = economy.capacity_path(1792, YEARS, start=st["cap0"], half_life=st["half_life"])
    sub = u(np.random.default_rng(1795), SUBSIDY_1796)
    prog = PROGRAMMES[PROGRAMME]
    rows = []
    for y in YEARS:
        ri = min(1.0, economy.rice_output_index(anom[y]))
        px = economy.cpi_rel_smooth(y, CPI_WINDOW) / economy.cpi_rel(1757)
        trav = economy.revenue(pops.loc[y, "travancore"], y, params.fiscal(), cpi_window=CPI_WINDOW) * ri
        ccap = cap_c[y] * (1 - hit if y in (1790, 1791) else 1 - hit / 2 if y == 1792 else 1)
        coch = economy.revenue(pops.loc[y, "cochin"], y, params.fiscal(), cap=ccap, cpi_window=CPI_WINDOW) * ri
        mal = economy.revenue(pops.loc[y, "malabar"], y, params.fiscal(), cap=cap_m[y], cpi_window=CPI_WINDOW) * ri if y >= 1792 else 0.0
        if y == 1792:
            mal *= 0.6            # treaty in March, leases Aug-Oct: ~60% of the year (review fix). cap0 already nets the rajas' fifth
        garr = px * 12 * (GARRISON["regular"] * COST_RS_MONTH["regular"] + GARRISON["irregular"] * COST_RS_MONTH["irregular"])
        company = 2 * COMPANY_BN_RS_MONTH * 12 * (1.0 if y > 1788 else 0.5)      # contract rupees, not CPI-scaled
        warc = px * WAR_MONTHS.get(y, 0) * (wf["regular"] * COST_RS_MONTH["regular"] + wf["irregular"] * COST_RS_MONTH["irregular"])
        if y == 1790:   # mobilisation for the two assaults: the April line force for 3 months
            warc += px * 3 * (np.mean(APR_LINE["regular"]) * COST_RS_MONTH["regular"] + np.mean(APR_LINE["irregular"]) * COST_RS_MONTH["irregular"])
        other = (CRANGANORE_RS if y == 1789 else 0.0) + (prog["rs"] if y >= 1792 else 0.0) + (sub if y >= 1796 else 0.0)
        if y >= 1796:
            company = 0.0       # the 1795 subsidy replaces the battalion pay
        rows.append({"year": y, "travancore_rs": trav, "cochin_rs": coch, "malabar_rs": mal, "total_rs": trav + coch + mal,
                     "garrison_rs": garr, "company_rs": company, "war_rs": warc, "other_rs": other,
                     "net_rs": trav + coch + mal - garr - company - warc - other})
    fr = pd.DataFrame(rows)
    with Run("econ", "1788-1797", SEED, inputs={"settlement": SETTLEMENT, "malabar_capacity": st, "cochin_hit": hit,
                                                "programme": prog, "subsidy_1796": sub, "company_bn_rs_month": COMPANY_BN_RS_MONTH,
                                                "cpi_window": CPI_WINDOW}) as run:
        run.save_table("fiscal", fr)
        run.summary = (f"revenue 1788 Rs {fr.total_rs.iloc[0]/1e5:.1f} lakh -> 1797 Rs {fr.total_rs.iloc[-1]/1e5:.1f} lakh "
                       f"(Malabar {fr.malabar_rs.iloc[-1]/1e5:.1f}); 10-yr net Rs {fr.net_rs.sum()/1e5:.0f} lakh")
        print(run.summary)
        print((fr.set_index("year") / 1e5).round(2).to_string())

    # ---------------- society: literacy, caste, identity (no school or caste policy yet; Huzur school from 1795)
    sp = params.society()
    st = pk.initial_state(sp)
    st["G"] = {k[2:]: float(v) for k, v in pol.iloc[-1].items() if k.startswith("G_")}
    srows, sev = [], []
    for y in YEARS:
        g = df[df.year == y].set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
        policy = {"travancore": {"econ": ECON_INDEX},       # the Huzur school trains adult writers: not in literacy "cochin": {"econ": ECON_INDEX}, "malabar": {"econ": ECON_INDEX},
                  "canara": {"econ": ECON_INDEX}}
        r, e = pk.society_year(sp, st, y, g, policy, run_rng)
        srows += r; sev += e
    sdf = pd.DataFrame(srows)
    with Run("soc", "1788-1797", SEED, inputs={"huzur_school_rs": HUZUR_SCHOOL_RS, "econ_index": ECON_INDEX,
                                               "params": "params/society.yaml + defaults"}) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / "state_jan1798.json", st)
        last = sdf[sdf.year == YEARS[-1]].set_index("division")
        run.summary = ("1797 literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}"
                                                       for d in last.index)
                       + f"; caste agitations: {len(sev)}" + (" (" + ", ".join(f"{e['year']} {e['division']} {e['stratum']}" for e in sev) + ")" if sev else ""))
        print(run.summary)


if __name__ == "__main__":
    main("--canon" in sys.argv)
