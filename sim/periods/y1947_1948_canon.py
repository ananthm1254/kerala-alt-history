"""Canon run of the first monthly batch, 15 August 1947 - 31 December 1948 (proposal approved 2026-10-20).

Month by month: real rain, the three rice crops and the ration, prices under the peg, the politics engine (sentiment,
movements, parties, government hazards) with the approved shocks timed to their months, the K1 hazards, the K7
negotiations, people, sport and culture. The legislature is run by kerala_sim.legislature (built by a separate agent)
when it is present. Every draw is logged for the month files' "Draws and decisions".

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1947_1948.py --canon
Outputs: runs/month-1947-1948-s1948/ (months.json, draws.json, indicators.csv, politics state), one run for the batch.
Assumptions A-K*, A-AG*, A-MO*, A-HZ*, A-CM*, A-SP*, A-CA1 (sim/ENGINES.md).
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim.monthly import economy_m as eco, festivals, kits
from kerala_sim.paths import RUNS
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.runlog import Run

sys.path.insert(0, str(Path(__file__).resolve().parent))
import y1947_1948 as K                      # noqa: E402  (preview helpers, assumptions A-K*)
from y1947_1948_world import WORLD          # noqa: E402

SEED = 1948
RUN_TAG = "s1948"
MONTHS = [(1947, m) for m in range(8, 13)] + [(1948, m) for m in range(1, 13)]
MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
      "November", "December"]
RID = "month-1947-1948-s1948"

# A-MA8b (D14, approved): the macro engine's rupee level x (official India 1948-49 Rs 255 a head / model Rs 160.9)
NI_RESCALE = 255.0 / 160.869
# Defence option B as approved: Rs 293 lakh a year at full strength, about 6,200 regulars and 6,200 reservists; built up
# from the Nair Brigade (A-DF1: about 2,000 men in August 1947, weak) linearly to full strength by December 1949
DEF_FULL = {"cost_lakh": 293.0, "regulars": 6200, "reservists": 6200}
DEF_START = 2000


def ev(y, m, day, section, marker, text, importance="medium", **kw):
    d = f"{day} {MN[m]}" if day else MN[m]
    return {"date": d, "y": y, "m": m, "day": day or 0, "section": section, "marker": marker, "text": text,
            "importance": importance, "run_id": RID, **kw}


# ============================================================================================ K1 hazard catalogue
HZ = {
    "strike": kits.Hazard("strike", "Major strike (coir, cashew, plantations, transport; over 5,000 workers or a week)", 1.2, "economy",
                          "A-HZ1: about one major strike a year in the coir and cashew belts in the 1940s (weak)"),
    "general_strike": kits.Hazard("general_strike", "General strike", 0.05, "economy", "A-HZ2"),
    "firing": kits.Hazard("firing", "Police firing with deaths", 0.15, "society", "A-HZ3"),
    "land_clash": kits.Hazard("land_clash", "Land-campaign clash in Malabar (Karshaka Sangham, jenmis, police)", 0.3, "society", "A-HZ4"),
    "jenmi": kits.Hazard("jenmi", "Jenmi protest or riot against the Tenancy Act", 0.2, "society", "A-HZ5: the 1946 riots drew at 20%"),
    "communal_minor": kits.Hazard("communal_minor", "Hindu-Muslim clash, no deaths", 0.6, "society", "A-CM1"),
    "communal_deadly": kits.Hazard("communal_deadly", "Hindu-Muslim riot with deaths", 0.06, "society", "A-CM1"),
    "tamil": kits.Hazard("tamil", "Tamil-taluk agitation (merger with Madras)", 0.4, "politics", "A-HZ6"),
    "kannada": kits.Hazard("kannada", "Kannada-Tulu agitation in Canara", 0.15, "politics", "A-HZ7"),
    "epidemic": kits.Hazard("epidemic", "Epidemic outbreak (cholera or smallpox, over 100 deaths)", 0.5, "society", "A-HZ8"),
    "landslide": kits.Hazard("landslide", "Flood or landslide damage", 0.4, "infrastructure", "A-HZ9"),
    "cyclone": kits.Hazard("cyclone", "Cyclone on the coast", 0.05, "infrastructure", "A-HZ10"),
    "bank": kits.Hazard("bank", "Bank run or failure", 0.1, "economy", "A-HZ11: 1921, 1927, 1933 in thirty years"),
    "crown": kits.Hazard("crown", "Serious illness of the sovereign", 0.02, "crown", "A-HZ12"),
}


def hz_mults(key, y, m, ctx) -> dict:
    """Multipliers for this month (all logged)."""
    t = y * 12 + m
    agit = (1.3 if t >= 1947 * 12 + 10 else 1.0) if t < 1948 * 12 + 3 else 1.8      # Cominform, then the agitation line
    infl = ctx["infl_yoy"]
    squeeze = 1 + 4 * max(0.0, infl - 0.08)
    part = {(1947, 8): 3, (1947, 9): 3, (1947, 10): 3, (1947, 11): 2, (1947, 12): 2, (1948, 1): 2,
            (1948, 9): 2.5, (1948, 10): 2}.get((y, m), 1.3 if y == 1948 else 1.0)          # A-CM2: partition and its echoes
    mm = {}
    if key == "strike":
        mm = {"CPK line": agit, "price squeeze": squeeze}
        if ctx.get("min_wages"):
            mm["Minimum Wages Act"] = 0.8
    elif key == "general_strike":
        mm = {"CPK line": agit * 1.6, "price squeeze": squeeze}
    elif key == "firing":
        mm = {"CPK line": 2.5 if agit > 1.5 else 1.2, "strike this month": 2.0 if ctx.get("strike_now") else 1.0,
              "police restraint (P3)": 0.6}
    elif key == "land_clash":
        mm = {"CPK line": 2.0 if agit > 1.5 else 1.0}
        if ctx.get("tenancy_act"):
            mm["Tenancy Act in force"] = 0.6
    elif key == "jenmi":
        mm = {"Tenancy Act stage": {"none": 0.2, "debated": 2.0, "passed": 1.5, "in force": 0.7}[ctx.get("tenancy_stage", "none")]}
    elif key in ("communal_minor", "communal_deadly"):
        mm = {"partition echo": part, "League line": ctx.get("league_mult", 1.0)}
        if ctx.get("rss_ban"):
            mm["RSS banned"] = 0.85
    elif key == "tamil":
        mm = {"minority-taluk languages (canon)": 0.5, "TTNC campaign season (Feb 1948; the real firing is unverified)": 3.0 if (y, m) == (1948, 2) else 1.0}
    elif key == "kannada":
        mm = {"minority-taluk languages (canon)": 0.5, "Dhar Commission sitting": 2.0 if (y, m) >= (1948, 6) else 1.0}
    elif key == "epidemic":
        mm = {"food stress": 1 + 2 * ctx["food_short"], "monsoon": 1.5 if m in (6, 7, 8) else 1.0, "public health (PHI cap)": 0.6}
    elif key == "landslide":
        mm = {"flood month": 6.0 if ctx["flood"] else (0.0 if m not in (6, 7, 8, 9, 10) else 0.5)}
    elif key == "cyclone":
        mm = {"season": 3.0 if m in (10, 11, 12, 5) else 0.0}
    elif key == "bank":
        mm = {"Reserve Bank as lender of last resort": 0.5 if ctx.get("rbk") else 1.0, "price squeeze": squeeze}
    elif key == "crown":
        mm = {}
    return mm


# ============================================================================================ the first sovereign budget
# ME 1124 (about 17 August 1948 - 16 August 1949), presented in July 1948 (D7). Heads carried from the calendar-1948
# preview (fiscal v2 rules) half a year forward on prices (A-FB1: x1.03), plus the approved new spending.
RAILWAY_BOOK_LAKH = 500.0     # A-FB2: book value of the Madras Railway's Malabar-Canara lines, Rs 5 crore (weak, no figure in hand)
ALWAYE_STATE_LAKH = 50.0      # A-FB3: the state's share of the Alwaye plant in its first year
IMPORT_COST_RS_T = 600.0      # A-FB4: landed cost of imported rice, Rs a tonne in 1948 (weak); handling loss 5% to the state


def budget_1124(pre: dict, k7: dict, imports_t: float) -> dict:
    f = pre["fiscal"]
    up = 1.03
    rev = {"land revenue": f["land"] * 1.006, "customs, excise and stamps": f["elastic"] * up, "income and sales taxes": f["new_taxes"] * up,
           "state enterprises": f["soe_profit"], "Periyar lease": 0.4}
    defence = DEF_FULL["cost_lakh"] * 0.45            # the force builds to full strength by December 1949 (average 45% in the year)
    railway = RAILWAY_BOOK_LAKH * float(k7["railway_price"]["outcome"]) / 10
    exp = {"general administration and police": f["ordinary"] * up, "schools and the university": f["schools"] * 1.05,
           "institutions (health, research, KIRI)": f["institutions"] * up, "interest": f["interest"], "public works": f["works"] * up,
           "foreign service, dues, Reserve Bank (5 missions)": 23.0, "the Kerala Defence Force": defence,
           "tenancy tribunals and the labour office": 8.0, "food department (handling loss)": 0.05 * imports_t * IMPORT_COST_RS_T / 1e5}
    cap = {"railway purchase (1st of 10 instalments)": railway, "Alwaye thorium and rare-earths plant": ALWAYE_STATE_LAKH}
    R, X, C = sum(rev.values()), sum(exp.values()), sum(cap.values())
    return {"revenue": rev, "expenditure": exp, "capital": cap, "revenue_total": R, "expenditure_total": X, "capital_total": C,
            "surplus_revenue_account": R - X, "overall": R - X - C,
            "gdp_crore_rescaled": pre["fiscal"]["gdp_nom_1948_rs_crore"] * NI_RESCALE,
            "income_per_head_rs_rescaled": pre["macro"]["1948"]["ni_head_rs"] * NI_RESCALE,
            "india_per_head_rs_official": 255.0}


# ============================================================================================ outcome sub-models
def _pick(rng, w: dict):
    ks = list(w); p = np.array([w[k] for k in ks], float); p /= p.sum()
    return ks[int(rng.choice(len(ks), p=p))]


def _logn(rng, med, p90):
    return float(med * np.exp(np.log(p90 / med) / 1.2816 * rng.standard_normal()))


def outcome(key: str, rng, y: int, m: int) -> dict:
    """Size, place and result of a hazard that fired (A-HZo, A-CMo; weak, set by analogy with Kerala and Madras
    incidents of the 1940s)."""
    day = int(rng.integers(15 if (y, m) == (1947, 8) else 1, 29))     # August 1947 starts on independence day
    if key == "strike":
        sec = _pick(rng, {"coir (Alappuzha)": 0.35, "cashew (Kollam)": 0.30, "plantations (the high ranges)": 0.15,
                          "state transport": 0.10, "textile mills (Thrissur and Kollam)": 0.10})
        return {"day": day, "sector": sec, "workers": int(round(_logn(rng, 15000, 50000), -2)), "days": max(3, int(_logn(rng, 12, 35))),
                "result": _pick(rng, {"settled with a wage rise": 0.55, "compromise through the labour office": 0.30,
                                      "called off without gains": 0.15}),
                "wage_rise_pct": round(_logn(rng, 12, 25), 1)}
    if key in ("communal_minor", "communal_deadly"):
        place = _pick(rng, {"Kozhikode": 0.25, "Tellicherry": 0.2, "Manjeri": 0.15, "Ponnani": 0.1, "Kannur": 0.1,
                            "Kasaragod": 0.1, "Mangalore": 0.1})
        cause = _pick(rng, {"a procession past a mosque": 0.35, "a dispute over a temple festival": 0.25,
                            "rumours from the north": 0.25, "a market quarrel": 0.15})
        d = {"day": day, "place": place, "cause": cause, "arrests": int(_logn(rng, 40, 150))}
        if key == "communal_deadly":
            dead = max(1, int(round(_logn(rng, 4, 15))))
            d.update(dead=dead, injured=int(dead * _logn(rng, 5, 10)), curfew_days=max(2, int(_logn(rng, 4, 10))))
        else:
            d.update(injured=int(_logn(rng, 8, 30)))
        return d
    if key == "epidemic":
        wet = m in (6, 7, 8, 11, 12)
        kind = _pick(rng, {"cholera": 0.5 if wet else 0.3, "smallpox": 0.3 if wet else 0.6, "plague (Canara)": 0.1})
        div = "Canara" if "plague" in kind else _pick(rng, {"Travancore": 0.35, "Cochin": 0.15, "Malabar": 0.4, "Canara": 0.1})
        return {"day": day, "disease": kind, "division": div, "deaths": max(100, int(round(_logn(rng, 250, 1200), -1)))}
    if key == "jenmi":
        return {"day": day, "kind": _pick(rng, {"a mass protest and hartal by landholders": 0.7, "riots against tenants": 0.3}),
                "place": _pick(rng, {"Kozhikode and Ernad taluks": 0.4, "Palakkad and Walluvanad": 0.35, "Ponnani": 0.25}),
                "dead": int(rng.random() < 0.3) * max(1, int(_logn(rng, 2, 6)))}
    if key == "firing":
        return {"day": day, "dead": max(1, int(round(_logn(rng, 3, 10)))), "place": _pick(rng, {"Alappuzha": 0.4, "Kollam": 0.3, "Malabar": 0.3})}
    if key == "land_clash":
        return {"day": day, "place": _pick(rng, {"Chirakkal": 0.3, "Kurumbranad": 0.25, "Ernad": 0.25, "Walluvanad": 0.2}),
                "injured": int(_logn(rng, 10, 40)), "dead": int(rng.random() < 0.25)}
    if key == "tamil":
        return {"day": day, "place": _pick(rng, {"Nagercoil": 0.4, "Thuckalay": 0.3, "the high ranges (Devikulam)": 0.3}),
                "kind": _pick(rng, {"a hartal and march": 0.75, "a clash with police": 0.25})}
    if key == "kannada":
        return {"day": day, "place": _pick(rng, {"Mangalore": 0.5, "Kasaragod": 0.3, "Puttur": 0.2})}
    if key == "landslide":
        return {"day": day, "place": _pick(rng, {"the high ranges": 0.4, "Wayanad": 0.3, "the Ghats east of Kozhikode": 0.3}),
                "dead": int(_logn(rng, 6, 30))}
    if key == "cyclone":
        return {"day": day, "dead": int(_logn(rng, 10, 60))}
    if key == "bank":
        return {"day": day, "kind": _pick(rng, {"a run, met by the Reserve Bank": 0.7, "a failure": 0.3})}
    return {"day": day}


# ============================================================================================ main loop
def run():
    rng_pol = np.random.default_rng(SEED * 1000)
    rng_hz = np.random.default_rng(SEED * 10 + 1)
    rng_k7 = np.random.default_rng(SEED * 10 + 2)
    rng_sp = np.random.default_rng(SEED * 10 + 3)
    rng_pp = np.random.default_rng(SEED * 10 + 4)
    rng_fd = np.random.default_rng(SEED * 10 + 5)
    rng_out = np.random.default_rng(SEED * 10 + 6)
    out_m = {f"{y}-{m:02d}": {"events": [], "draws": [], "indicators": {}} for y, m in MONTHS}
    E = lambda y, m: out_m[f"{y}-{m:02d}"]["events"]
    D = lambda y, m: out_m[f"{y}-{m:02d}"]["draws"]

    # ---------------------------------------------------------------- the approved preview draws (canon as approved)
    mem = K.memberships(np.random.default_rng(SEED + 7))
    cpk = K.cpk_line(np.random.default_rng(SEED + 11))
    pre = json.load(open(RUNS / "kickoff-1948-preview-s1948/kickoff.json"))
    m48 = pre["macro"]["1948"]

    # ---------------------------------------------------------------- K7 negotiations (new canon draws)
    k7 = {}
    k7["treaty_month"] = kits.negotiate(rng_k7, "Treaty of Friendship working terms: month signed",
                                        {"1947-11": 0.3, "1947-12": 0.3, "1948-01": 0.25, "1948-03": 0.15})
    k7["treaty_india"] = kits.negotiate(rng_k7, "India's answer to Kerala's own tariff",
                                        {"free trade with rules of origin": 0.6, "free trade with a re-export revenue clause": 0.3,
                                         "interim free trade, final terms in 1949": 0.1})
    k7["railway_price"] = kits.negotiate(rng_k7, "Madras Railway lines in Malabar and Canara: price as a share of book value",
                                         {"0.8": 0.25, "1.0": 0.5, "1.2": 0.25})
    k7["un_sc"] = kits.negotiate(rng_k7, "UN: month of the Security Council's recommendation (draw D2 succeeded)",
                                 {"1948-04": 0.2, "1948-08": 0.3, "1948-10": 0.3, "1948-11": 0.2})
    k7["monazite"] = kits.negotiate(rng_k7, "Atomic Minerals Act: the processing partner",
                                    {"France": 0.40, "Britain": 0.30, "United States": 0.10, "none yet": 0.20},
                                    {"armed neutrality": {"Britain": 0.8, "United States": 0.6}})
    k7["monazite_month"] = kits.negotiate(rng_k7, "Monazite partner agreement: month", {"1948-09": 0.3, "1948-10": 0.3, "1948-11": 0.2, "1948-12": 0.2})
    k7["mahe_france"] = kits.negotiate(rng_k7, "Mahé: France's answer to Kerala's request for talks",
                                       {"agrees in principle to a referendum": 0.45, "talks on customs and the border only": 0.40, "refuses": 0.15})
    k7["league"] = kits.negotiate(rng_k7, "The Kerala Muslim League's line after partition (direction 6)",
                                  {"loyal opposition, joint electorates": 0.5, "demands reserved seats or separate electorates": 0.4,
                                   "demands Malabar autonomy": 0.1})
    k7["rss"] = kits.negotiate(rng_k7, "Kerala's answer to India's ban on the RSS after Gandhi's murder",
                               {"no ban; watch and prosecute offences": 0.75, "ban": 0.25},
                               {"civil liberties since 1910; little RSS presence": {"ban": 0.8}})
    k7["cabinet_tension"] = kits.negotiate(rng_k7, "Cabinet dispute over police and labour (the Cochin 1947 transplant)",
                                           {"no open dispute": 0.6, "a minister resigns": 0.3, "the PM is forced out": 0.1},
                                           {"police restraint (P3)": {"a minister resigns": 0.7, "the PM is forced out": 0.7}})
    k7["const_call"] = kits.negotiate(rng_k7, "Who first calls for a Constituent Assembly (direction 7): the mover",
                                      {"the government (a KSC resolution)": 0.45, "the Communist Party (a republic and a new constitution)": 0.25,
                                       "a cross-party convention of jurists and the community organisations": 0.30})
    k7["const_month"] = kits.negotiate(rng_k7, "Month of the call", {"1948-08": 0.4, "1948-11": 0.35, "1948-12": 0.25})
    k7["un_ga"] = kits.negotiate(rng_k7, "UN: month the General Assembly admits Kerala (Paris session)", {"1948-10": 0.5, "1948-11": 0.5})
    k7["un_ga_day"] = {"outcome": str(int(rng_k7.integers(4, 29))), "probs": {"uniform 4-28": 1.0}, "draw": None}
    k7["mahe_rising"] = kits.negotiate(rng_k7, "Mahé: a pro-merger rising on 21 October 1948 (transplant)",
                                       {"rising": 0.5, "no rising": 0.5},
                                       {"France agreed in principle to a referendum": {"rising": 0.5}} if k7["mahe_france"]["outcome"].startswith("agrees") else {})
    k7["mahe_outcome"] = kits.negotiate(rng_k7, "Mahé: if a rising, how it ends",
                                        {"French rule restored by a warship; volunteers withdraw to Kerala": 0.7,
                                         "France brings the referendum forward": 0.3})
    when_k7 = {"treaty_month": k7["treaty_month"]["outcome"], "treaty_india": k7["treaty_month"]["outcome"],
               "railway_price": k7["treaty_month"]["outcome"], "un_sc": k7["un_sc"]["outcome"], "un_ga": k7["un_ga"]["outcome"],
               "un_ga_day": k7["un_ga"]["outcome"], "monazite": k7["monazite_month"]["outcome"], "monazite_month": k7["monazite_month"]["outcome"],
               "mahe_france": "1948-06", "mahe_rising": "1948-10", "mahe_outcome": "1948-10", "league": "1948-03", "rss": "1948-02",
               "cabinet_tension": "1948-09", "const_call": k7["const_month"]["outcome"], "const_month": k7["const_month"]["outcome"]}
    for k_, v in k7.items():
        v["id"] = k_
        v["month"] = when_k7.get(k_)
        v.setdefault("negotiation", k_)

    # draws in amounts
    def logn(r, med, p90):
        s = np.log(p90 / med) / 1.2816
        return float(med * np.exp(s * r.standard_normal()))
    amounts = {"pakistan_emigrants": logn(rng_fd, 2000, 8000), "malaya_returns": logn(rng_fd, 3000, 10000),
               "ceylon_returns": logn(rng_fd, 2000, 8000), "burma_returns": logn(rng_fd, 1500, 5000)}
    founding = {"studio": float(rng_fd.random()) < 0.7, "studio_month": int(rng_fd.integers(9, 13)),
                "film": float(rng_fd.random()) < 0.8,
                "krishna_pillai_dies": False}

    # ---------------------------------------------------------------- state
    pw = PoliticalWorld.load(RUNS / "pol-1946-backfill-s1946")
    for seat in ("Payyanur", "Mankada"):                # D11 (approved): A. K. Gopalan and E. M. S. Namboodiripad (savarna)
        pw.members[seat]["community"] = "savarna"
    # January-July 1947 (approved yearly canon): sentiment only, no hazards (they were drawn by the yearly engines)
    inp47 = K.pol_inputs(1947, pre["macro"], 0.0)
    canon47 = K.shocks_for("base")
    act_events = []
    for sh in canon47:
        pw.apply_shock(dict(sh, years=[1947]), 1947, {"events": act_events}, force=True)
    for i in range(7):
        pw.year = 1947 + i / 12
        pw.step(1 / 12, {**inp47, "events": list(act_events), "policy_effects": list(pw.policies_in_force)}, rng_pol, auto=False,
                legitimacy=pw.legitimacy())
    fs = eco.FoodState()
    ms = eco.MoneyState()
    harvests = {}
    for crop, season in (("virippu", 1947), ("mundakan", 1947), ("puncha", 1948), ("virippu", 1948), ("mundakan", 1948), ("puncha", 1949)):
        harvests[(crop, season)] = eco.crop_outcome(crop, season)
    pop0, pop1 = 16.31e6 * (1 - 0.0244 * 4.5 / 12), sum(pre["demography"]["jan1949"].values())   # A-DM1 Aug 1947 back from Jan 1948
    flows48 = pre["demography"]["flows_1948"]
    births48 = sum(r["births"] for r in flows48); deaths48 = sum(r["deaths"] for r in flows48)
    reserve = 1491.2                                    # Rs lakh, end 1947 (econ-1938-1947); the batch starts from it (A-K11b)
    debt = 183.2
    ctx = {"tenancy_stage": "none", "min_wages": False, "tenancy_act": False, "rbk": False, "rss_ban": False, "league_mult": 1.0}
    league = None
    cpi_hist = []
    props_seen = 0
    defence_regulars = DEF_START
    ind_rows = []
    sess_agenda = []

    for (y, m) in MONTHS:
        key = f"{y}-{m:02d}"
        when = f"{MN[m]} {y}"
        # ------------------------------------------------ climate, food, money
        cl = eco.climate_month(y, m)
        pop = pop0 + (pop1 - pop0) * ((y * 12 + m) - (1947 * 12 + 8)) / 17
        food = eco.food_month(fs, y, m, pop, harvests)
        if (y, m) == (1948, 1):
            ms.rbk_open = True; ctx["rbk"] = True
        mo = eco.money_month(ms, y, m, food["open_market_premium"])
        cpi_hist.append(mo["cpi_kerala"])
        infl_yoy = (mo["cpi_kerala"] / (cpi_hist[-12] if len(cpi_hist) >= 12 else eco.CPI_START_RATIO * eco.wpi_india(y - 1, m))) - 1
        ctx.update({"infl_yoy": infl_yoy, "food_short": food["shortfall"], "flood": cl["flood"]})
        # ------------------------------------------------ approved policy timing (P1-P8, D-items) and the canon draws
        if key == "1947-12":
            E(y, m).append(ev(y, m, 15, "foreign", "◆", "Kerala applies for membership of the **United Nations**, sponsored by India (D2).", "high", links=["Kerala and the United Nations"]))
        if key == k7["treaty_month"]["outcome"]:
            E(y, m).append(ev(y, m, 0, "foreign", "◆", f"**The working terms of the [[Treaty of Friendship (Kerala–India)]] are signed** (K7 draw): Kerala keeps its own tariff with free trade between the two countries ({k7['treaty_india']['outcome']}); travel needs a Kerala–India Travel Permit, not a passport (no work), with local border passes; work needs a passport and a work permit; existing workers grandfathered (user canon revision, 2026-10-22); the Periyar lease stands; the Indian rupee stays legal tender in Kerala until 15 August 1950; Kerala buys the Madras Railway's Malabar and Canara lines at {float(k7['railway_price']['outcome']):.1f} times book value, paid over ten years.", "high"))
        if key == "1948-01":
            E(y, m).append(ev(y, m, 1, "economy", "◆", "The **[[Reserve Bank of Kerala]]** opens, built from the [[Kerala Industrial Bank]]'s banking department; Kerala rupee notes begin to replace Indian notes (fully backed, at par).", "high"))
            E(y, m).append(ev(y, m, 0, "sport", "◆", "The **Kerala Olympic Association** and the **Kerala Football Association** are formed; the Olympic association applies to the IOC in time, it hopes, for London (D4).", "medium"))
            E(y, m).append(ev(y, m, 0, "foreign", "◆", "Kerala applies to join the WHO, the IMF and World Bank, FIFA and the GATT (D5).", "low"))
        if key == "1948-02":
            ctx["tenancy_stage"] = "debated"
            E(y, m).append(ev(y, m, 0, "politics", "◆", "The spring session's main business is the **[[Malabar and Canara Tenancy Act 1948|Tenancy Bill]]** (fixity of tenure, fair rent, no eviction; P1).", "high"))
        if key == "1948-03":
            ctx["tenancy_stage"] = "passed"; ctx["tenancy_act"] = True
            pw.apply_shock({"id": "k-tenancy-1948", "years": [1948], "engine": "politics", "type": "policy", "policy": "land_tenure_fixity", "approved": True}, 1948, None, force=True)
        if key == "1948-05":
            ctx["tenancy_stage"] = "in force"
        if key == "1948-08":
            ctx["min_wages"] = True
            pw.apply_shock({"id": "k-minwage-1948", "years": [1948], "engine": "politics", "type": "policy", "policy": "industrial_relations_act", "approved": True}, 1948, None, force=True)
        # the Communist line (approved draw: agitation) from March 1948; the Cominform pushes left from October 1947
        if key == "1948-03" and cpk["line"] == "agitation":
            for sh in [s for s in K.shocks_for("agitation") if s["type"] in ("movement_spawn", "reposition")]:
                pw.apply_shock(dict(sh, years=[1948]), 1948, None, force=True)
        if key == "1948-03":
            out = k7["league"]["outcome"]
            ctx["league_mult"] = {"loyal opposition, joint electorates": 0.8, "demands reserved seats or separate electorates": 1.2,
                                  "demands Malabar autonomy": 1.6}[out]
        if key == "1948-02":
            ctx["rss_ban"] = k7["rss"]["outcome"] == "ban"
        if key == k7["un_ga"]["outcome"]:
            E(y, m).append(ev(y, m, int(k7["un_ga_day"]["outcome"]), "foreign", "◆", "**Kerala is admitted to the United Nations** by the General Assembly in Paris (the D2 draw), after the Security Council's recommendation; the Maharaja's message speaks of a small country's duty to the peace.", "high", links=["Kerala and the United Nations"]))
        if key == k7["un_sc"]["outcome"]:
            E(y, m).append(ev(y, m, 0, "foreign", "◆", "The UN **Security Council recommends Kerala's admission**: no permanent member objects, since Kerala has no foreign bases and has opened relations with Moscow.", "high"))
        if key == "1948-10" and k7["mahe_rising"]["outcome"] == "rising":
            E(y, m).append(ev(y, m, 21, "foreign", "◇", f"**Mahé rising.** Mahajana Sabha volunteers seize the French offices on the night of 21 October; {k7['mahe_outcome']['outcome']}. Kerala closes the border to armed men and keeps its talks with Paris.", "high"))
        if key == k7["monazite_month"]["outcome"]:
            E(y, m).append(ev(y, m, 0, "science", "◆", f"Under the Atomic Minerals Act, Kerala State Minerals signs a processing agreement for a thorium and rare-earths plant at Alwaye: partner **{k7['monazite']['outcome']}** (K7 draw), with civil-use undertakings and no ore exports.", "high"))
        # ------------------------------------------------ politics (one month)
        inp = K.pol_inputs(1947 if y == 1947 else 1948, pre["macro"], 0.0)
        inp["inflation"] = float(max(0.0, infl_yoy)) if y == 1948 else 0.113     # 1947: the annual rate (A-K12)
        inp["food"] = float(food["shortfall"] + 0.5 * food["open_market_premium"])
        evs = list(act_events) if y == 1947 else []
        if (y, m) in ((1947, 8), (1947, 9), (1947, 10)):           # partition news (direction 6, A-CM3)
            evs.append({"grievance": {"religion": 0.15}, "target": {"community": ["muslim", "savarna"], "division": ["malabar"]}})
        if (y, m) == (1948, 1):                                     # Gandhi's murder: a shock to communal politics (A-CM3)
            evs.append({"grievance": {"religion": 0.10}, "approval": 0.02})
        if (y, m) == (1948, 9):                                     # Hyderabad (A-CM3)
            evs.append({"grievance": {"religion": 0.20, "india": 0.10}, "target": {"community": ["muslim"]}})
        if (y, m) in ((1948, 7), (1948, 8)) and False:
            pass
        pw.year = y + (m - 1) / 12
        pw.step(1 / 12, {**inp, "events": evs, "policy_effects": list(pw.policies_in_force)}, rng_pol, auto=True, legitimacy=pw.legitimacy())
        new_props = pw.proposals[props_seen:]; props_seen = len(pw.proposals)
        for p in new_props:
            D(y, m).append({"kind": "politics", "p": p["p"], "outcome": p["kind"], "text": p["text"], "id": p["id"], "proposal": True})
        approval = pw.approval()
        # ------------------------------------------------ K1 hazards
        fired = {}
        for k_, h in HZ.items():
            mm = hz_mults(k_, y, m, ctx)
            d = h.draw(rng_hz, mm, when)
            D(y, m).append({"kind": "hazard", **d})
            fired[k_] = d["fired"]
            if k_ == "strike":
                ctx["strike_now"] = d["fired"]
        for k_ in [k for k, v in fired.items() if v]:
            out_m[key].setdefault("outcomes", {})[k_] = outcome(k_, rng_out, y, m)
        # ------------------------------------------------ people
        if (y, m) == (1948, 6):
            E(y, m).append(ev(y, m, 17, "people", "R", "**[[Changampuzha Krishna Pillai]]**, the poet of *Ramanan*, dies of tuberculosis at 36 (real date kept under the hybrid rule, D9).", "medium"))
        pkp = 1 - np.exp(-0.009 / 12)                                # A-PP1: a man of 42 in 1948 Kerala (life table, weak)
        r = float(rng_pp.random())
        D(y, m).append({"kind": "people", "title": "P. Krishna Pillai: natural death (redrawn under D9)", "p": float(pkp), "draw": r, "fired": bool(r < pkp)})
        if r < pkp:
            founding["krishna_pillai_dies"] = True
            E(y, m).append(ev(y, m, 0, "people", "◆", "**[[P. Krishna Pillai]]**, secretary of the Communist Party of Kerala, dies (life-table draw).", "high"))
        # ------------------------------------------------ indicators
        defence_regulars = DEF_START + (DEF_FULL["regulars"] - DEF_START) * min(1.0, max(0, (y * 12 + m) - (1948 * 12 + 3)) / 21)
        ind = {"period": key, "population_m": round(pop / 1e6, 3), "cpi_1939_100": round(mo["cpi_kerala"], 1),
               "wpi_india_1939_100": round(mo["wpi_india"], 1), "cpi_yoy": (round(infl_yoy, 3) if y == 1948 else None), "inr_per_krs": 1.0,
               "rice_stock_months": round(food["stock_months"], 2), "rice_imports_t": round(food["imports_t"]),
               "rice_open_market_premium": round(food["open_market_premium"], 3), "rain_mm": cl["rain_mm"],
               "rain_pct_normal": round(100 * cl["ratio"]), "govt_approval_pct": round(100 * approval, 1),
               "rbk_notes_crore": round(mo["rbk_notes_crore"], 1), "defence_regulars": int(defence_regulars),
               "intention_ksc": round(pw.intention()["kerala_state_congress"], 3), "intention_cpk": round(pw.intention()["communist_party"], 3),
               "unrest": round(pw.unrest(), 4)}
        out_m[key]["indicators"] = ind
        out_m[key]["climate"] = cl; out_m[key]["food"] = food; out_m[key]["money"] = mo
        out_m[key]["fired"] = {k_: v for k_, v in fired.items() if v}
        out_m[key]["movements"] = {mv.key: {"support": mv.national(pw.E.W), "radicalism": mv.radicalism} for mv in pw.movements}
        ind_rows.append(ind)
        # ------------------------------------------------ sport: inter-division championship (May 1948), league from Oct 1948
        if key == "1948-05":
            elo = {"Malabar": 1560, "Travancore": 1550, "Cochin": 1530, "Canara": 1450}      # A-SP2 (weak)
            semis = [("Malabar", "Canara"), ("Travancore", "Cochin")]
            res = []
            winners = []
            for a, b in semis:
                ga, gb = kits.match(rng_sp, elo[a], elo[b], home_adv=0)
                while ga == gb:
                    ga, gb = kits.match(rng_sp, elo[a], elo[b], home_adv=0)              # replay
                res.append(f"{a} {ga}–{gb} {b}"); winners.append(a if ga > gb else b)
            ga, gb = kits.match(rng_sp, elo[winners[0]], elo[winners[1]], home_adv=0)
            while ga == gb:
                ga, gb = kits.match(rng_sp, elo[winners[0]], elo[winners[1]], home_adv=0)
            champ = winners[0] if ga > gb else winners[1]
            out_m[key]["sport"] = {"semis": res, "final": f"{winners[0]} {ga}–{gb} {winners[1]}", "champion": champ}
        if key == "1948-10":
            clubs = {"Thiruvananthapuram Police AC": 1520, "Kerala Defence Force XI": 1530, "Titanium SC (Kochuveli)": 1500,
                     "FACT SC (Alwaye)": 1510, "Kollam Cashew Workers' Club": 1460, "Alappuzha Coir Mills SC": 1470,
                     "Kozhikode United": 1540, "Mangalore Sporting": 1450}                     # A-SP3 (weak; ◆ clubs)
            league = kits.League(clubs)
            out_m["_league_rounds"] = league.fixtures(rng_sp)
        if league is not None and y == 1948 and m >= 10:
            rounds = out_m["_league_rounds"]
            idx = {10: (0, 2), 11: (2, 4), 12: (4, 5)}[m]
            mres = []
            for ri in range(*idx):
                for a, b in rounds[ri]:
                    mres.append(league.play(rng_sp, a, b, f"{MN[m]} {y}"))
            out_m[key]["league"] = {"results": mres, "table": league.standings()}
    out_m.pop("_league_rounds", None)

    # ---------------------------------------------------------------- save
    with Run("month", "1947-1948", SEED, overwrite=True,
             inputs={"approved": "timeline/1948/_year.md (2026-10-20)", "hazards": {k: v.base for k, v in HZ.items()},
                     "ni_rescale": NI_RESCALE, "defence_B": DEF_FULL}) as run:
        run.save_json("months", out_m)
        run.save_json("k7", k7)
        run.save_json("budget_1124", budget_1124(pre, k7, sum(v["food"]["imports_t"] for kk, v in out_m.items() if kk.startswith("1948"))))
        run.save_json("draws_fixed", {"memberships": mem, "cpk_line": cpk, "amounts": amounts, "founding": founding,
                                      "harvests": {f"{a}-{b}": v for (a, b), v in harvests.items()}})
        run.save_table("indicators", pd.DataFrame(ind_rows))
        pw.save(run.dir / "politics")
        run.summary = (f"Aug 1947 - Dec 1948: CPI {ind_rows[0]['cpi_1939_100']} -> {ind_rows[-1]['cpi_1939_100']}; approval "
                       f"{ind_rows[0]['govt_approval_pct']}% -> {ind_rows[-1]['govt_approval_pct']}%; hazards fired "
                       f"{sum(len(v.get('fired', {})) for v in out_m.values())}; politics proposals {len(pw.proposals)}")
    print(run.summary)
    return out_m, k7


if __name__ == "__main__":
    run()
