"""Canon run of 1949, month by month (proposal approved by the user as recommended, 2026-10-22).

Carries on from the approved end-1948 canon: the food and money states are rebuilt by replaying August 1947 - December
1948 exactly (checked against month-1947-1948-s1948), the politics world is loaded from that run, and the 1948-49
football league is replayed to its December table. Then for each month of 1949: real rain, the rice crops and the
ration, prices under the peg (and the September devaluation), the politics engine with the approved shocks timed to
their months, the K1 hazards, the year's K7 draws (the bilateral questions of section A, the memberships, Mahé,
monazite), people, sport, and the ME 1125 budget (E1's budget document plus the approved inputs it lacks).

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1949_canon.py
Output: runs/month-1949-s1949/. Assumptions A-L* (sim/ENGINES.md).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim.monthly import economy_m as eco, kits
from kerala_sim.paths import RUNS
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.runlog import Run

sys.path.insert(0, str(Path(__file__).resolve().parent))
import y1947_1948_canon as C                # noqa: E402  (hazard catalogue, outcome sub-models, event helper)
import y1949 as L                           # noqa: E402  (1949 kickoff: A-L assumptions, politics branches)

SEED = 1949
RID = "month-1949-s1949"
PREV = RUNS / "month-1947-1948-s1948"
MONTHS = [(1949, m) for m in range(1, 13)]
MN = C.MN
# A-L1 (revised for the month run): India's wholesale index flat at about 378 to August, then up after the September
# devaluation to about 391 by December (research/real/1949.md gives "~376 early 1949, ~389-393 after the devaluation",
# tagged [W]; the RBI monthly series was not found online). Weak: replace with the RBI series when it is in hand.
WPI_1949 = {"1949-03": 378.0, "1949-08": 380.0, "1949-12": 391.0}
USD_PER_RS = {"before": 0.30225, "after": 0.2100}       # research/real/1949.md (devaluation of 19 September)
DEF_FULL, DEF_START = C.DEF_FULL, C.DEF_START


def ev(m, day, section, marker, text, importance="medium", **kw):
    e = C.ev(1949, m, day, section, marker, text, importance, **kw)
    e["run_id"] = RID
    return e


# ============================================================================================ replay of 1947-48
def replay_1947_1948() -> tuple:
    """Rebuild the food and money states at 31 Dec 1948 exactly as month-1947-1948-s1948 left them."""
    pre = json.load(open(RUNS / "kickoff-1948-preview-s1948/kickoff.json"))
    fs, ms = eco.FoodState(), eco.MoneyState()
    harvests = {}
    for crop, season in (("virippu", 1947), ("mundakan", 1947), ("puncha", 1948), ("virippu", 1948), ("mundakan", 1948),
                         ("puncha", 1949), ("virippu", 1949), ("mundakan", 1949), ("puncha", 1950)):
        harvests[(crop, season)] = eco.crop_outcome(crop, season)
    pop0, pop1 = 16.31e6 * (1 - 0.0244 * 4.5 / 12), sum(pre["demography"]["jan1949"].values())
    cpi_hist = []
    for (y, m) in C.MONTHS:
        pop = pop0 + (pop1 - pop0) * ((y * 12 + m) - (1947 * 12 + 8)) / 17
        food = eco.food_month(fs, y, m, pop, harvests)
        if (y, m) == (1948, 1):
            ms.rbk_open = True
        mo = eco.money_month(ms, y, m, food["open_market_premium"])
        cpi_hist.append(mo["cpi_kerala"])
    ref = pd.read_csv(PREV / "indicators.csv").set_index("period").loc["1948-12"]
    assert abs(cpi_hist[-1] - ref.cpi_1939_100) < 0.06, (cpi_hist[-1], ref.cpi_1939_100)
    assert abs(fs.stock_t / (pop1 * eco.RICE_NEED_PER_HEAD_T / 12) - ref.rice_stock_months) < 0.01
    return fs, ms, harvests, cpi_hist, pop1


def replay_sport_1948():
    """The 1948 sport draws in their order (rng s19483), to carry the 1948-49 league into 1949."""
    rng_sp = np.random.default_rng(1948 * 10 + 3)
    elo = {"Malabar": 1560, "Travancore": 1550, "Cochin": 1530, "Canara": 1450}
    winners = []
    for a, b in [("Malabar", "Canara"), ("Travancore", "Cochin")]:
        ga, gb = kits.match(rng_sp, elo[a], elo[b], home_adv=0)
        while ga == gb:
            ga, gb = kits.match(rng_sp, elo[a], elo[b], home_adv=0)
        winners.append(a if ga > gb else b)
    ga, gb = kits.match(rng_sp, elo[winners[0]], elo[winners[1]], home_adv=0)
    while ga == gb:
        ga, gb = kits.match(rng_sp, elo[winners[0]], elo[winners[1]], home_adv=0)
    clubs = {"Thiruvananthapuram Police AC": 1520, "Kerala Defence Force XI": 1530, "Titanium SC (Kochuveli)": 1500,
             "FACT SC (Alwaye)": 1510, "Kollam Cashew Workers' Club": 1460, "Alappuzha Coir Mills SC": 1470,
             "Kozhikode United": 1540, "Mangalore Sporting": 1450}
    league = kits.League(clubs)
    rounds = league.fixtures(rng_sp)
    for m, (i0, i1) in ((10, (0, 2)), (11, (2, 4)), (12, (4, 5))):
        for ri in range(i0, i1):
            for a, b in rounds[ri]:
                league.play(rng_sp, a, b, f"{MN[m]} 1948")
    ref = json.load(open(PREV / "months.json", encoding="utf-8"))["1948-12"]["league"]["table"]
    assert [c for c, _ in league.standings()] == [c for c, _ in ref], "league replay differs from the canon run"
    return league, rounds, rng_sp


# ============================================================================================ K7 draws for 1949
def k7_1949(rng) -> dict:
    N = kits.negotiate
    k = {}
    # politics and the constitution
    k["cpk_switch"] = N(rng, "Month the CPK leaves the agitation line (approved C1 draw: parliamentary)",
                        {"1949-02": 0.2, "1949-03": 0.3, "1949-04": 0.3, "1949-05": 0.2},
                        {"India's railway strike collapses on 9 March": {"1949-03": 1.3, "1949-04": 1.3}})
    # foreign (section A, approved policies; the draws are the other side's answers and the months)
    k["india_letters"] = N(rng, "Exchange of letters with India on visas for Pakistani nationals (F3): month",
                           {"1949-02": 0.3, "1949-03": 0.4, "1949-05": 0.3})
    k["india_letters_out"] = N(rng, "India's answer on the visa clause (F3)",
                               {"letters exchanged as proposed": 0.7, "India asks for a joint watch list as well (agreed)": 0.3})
    k["karachi_month"] = N(rng, "Karachi trade commission opens (F1b): month", {"1949-03": 0.3, "1949-05": 0.4, "1949-07": 0.3})
    k["pakistan_reply"] = N(rng, "Pakistan's answer to Kerala's trade commission (F1)",
                            {"opens a trade office in Kochi": 0.5, "asks for full legations on both sides": 0.3, "no reply this year": 0.2},
                            {"Liaquat courts Muslim-majority and neutral states in 1949": {"opens a trade office in Kochi": 1.2}})
    k["pak_trade"] = N(rng, "Kerala-Pakistan trade arrangement for Kerala goods after the devaluation (F4)",
                       {"signed: Kerala goods under certificates of origin": 0.55, "talks continue into 1950": 0.35,
                        "deferred after Indian objections": 0.10})
    k["pak_trade_month"] = N(rng, "Trade arrangement: month", {"1949-11": 0.5, "1949-12": 0.5})
    k["moscow"] = N(rng, "The London envoy accredited to Moscow (F13): month", {"1949-03": 0.5, "1949-06": 0.5})
    k["rangoon"] = N(rng, "Rangoon legation opens (F9): month", {"1949-03": 0.5, "1949-05": 0.5})
    k["burma_rice"] = N(rng, "Burma's rice deliveries to Kerala in 1949 (the Karen war)",
                        {"most of the contract, late": 0.5, "about half": 0.35, "deliveries stop for months": 0.15})
    k["siam"] = N(rng, "Rice contract with Siam (Thailand) (F9)",
                  {"signed for about 60,000 t": 0.6, "signed for about 30,000 t": 0.25, "price too high: spot purchases only": 0.15})
    k["siam_month"] = N(rng, "Siam contract: month", {"1949-04": 0.4, "1949-06": 0.4, "1949-08": 0.2})
    k["singapore"] = N(rng, "Trade and welfare commissioner in Singapore (F14): month", {"1949-06": 0.5, "1949-09": 0.5})
    k["holy_see"] = N(rng, "Diplomatic relations with the Holy See (F8)",
                      {"established: the internuncio in New Delhi accredited to Kerala": 0.85, "the Vatican asks for a resident mission; deferred to 1950": 0.15})
    k["holy_see_month"] = N(rng, "Holy See: month", {"1949-04": 0.3, "1949-07": 0.4, "1949-10": 0.3})
    k["ceylon"] = N(rng, "Talks with Ceylon on the status of Malayalis (F10)",
                    {"letters: Kerala takes back registrants; Ceylon to treat long residents case by case": 0.5,
                     "talks stall": 0.35, "Ceylon grants citizenship to a quota of long-resident Malayalis": 0.15},
                    {"Ceylon's 1949 Acts are aimed at Indian Tamils, not Malayalis as such": {"Ceylon grants citizenship to a quota of long-resident Malayalis": 1.2}})
    k["ceylon_month"] = N(rng, "Ceylon talks: month", {"1949-06": 0.3, "1949-08": 0.4, "1949-11": 0.3})
    k["commonwealth"] = N(rng, "Commonwealth: month of admission (approved draw: admitted 1949-50, F5)",
                          {"1949-10": 0.25, "1949-12": 0.25, "1950-02": 0.25, "1950-04": 0.25})
    k["imf"] = N(rng, "IMF and World Bank: month of membership (approved draw: 1949)", {"1949-06": 0.3, "1949-09": 0.3, "1949-12": 0.4})
    k["mahe"] = N(rng, "Mahé after Chandernagore's vote (France's step in 1949)",
                  {"France names a referendum date in 1950": 0.35, "France holds municipal elections first and promises a vote later": 0.40,
                   "France delays without a date": 0.25})
    k["point_four"] = N(rng, "Point Four request for public health and fisheries (F13)",
                        {"a technical-aid agreement is agreed in principle for 1950": 0.5, "the request is under study at year's end": 0.5})
    k["monazite_powers"] = N(rng, "After the Soviet test: the powers' approach on monazite",
                             {"the United States asks to buy thorium; Kerala offers civil-use sales only": 0.4,
                              "Britain asks for priority for its partner's output": 0.35, "no approach this year": 0.25})
    k["cochin_jews_month"] = N(rng, "Cochin Jews: month the first families sell up and the government confirms free emigration (F7)",
                               {f"1949-{mm:02d}": 1.0 for mm in range(3, 12)})
    return k


def amounts_1949(rng) -> dict:
    lg = C._logn
    return {"hajj_pilgrims": lg(rng, 700, 1800), "malaya_returns": lg(rng, 1500, 5000), "burma_returns": lg(rng, 800, 3000),
            "ceylon_returns": lg(rng, 1500, 6000), "pakistan_returns": lg(rng, 150, 600),
            "cochin_jews_first": 17}                              # real: 17 families sold property in 1949 (research/real/1949.md)


# ============================================================================================ the ME 1125 budget
def budget_1125(rng) -> dict:
    """E1's budget document for the July 1949 session plus the approved inputs it lacks (logged). The devaluation's
    gain is not in the July estimates; it appears in the revised estimates after September."""
    from kerala_sim.econ import feeds
    b = feeds.budget_document(feeds.run_canon(1949, seed=1949), 1949)
    rev, exp, cap = dict(b.revenue), dict(b.expenditure), dict(b.capital)
    adds = {"the Kerala Defence Force": DEF_FULL["cost_lakh"] - exp.get("the Kerala Defence Force", 0.0),
            "foreign service, dues, Reserve Bank (5 missions)": 3 * L.MISSION_COST}
    exp["the Kerala Defence Force"] = DEF_FULL["cost_lakh"]
    exp["foreign service, dues, Reserve Bank (8 missions)"] = exp.pop("foreign service, dues, Reserve Bank (5 missions)") + 3 * L.MISSION_COST
    exp["the Constituent Assembly"] = 6.0
    exp["malaria control (new)"] = L.MALARIA["cost_lakh"]
    share = float(rng.uniform(*L.DOLLAR_DUTY_SHARE))
    deval = rev["customs, excise and stamps"] * share * (1 / (1 - L.DEVAL) - 1) * 10.5 / 12
    R, X, K = sum(rev.values()), sum(exp.values()), sum(cap.values())
    return {"label": "ME 1125", "revenue": rev, "expenditure": exp, "capital": cap, "revenue_total": R, "expenditure_total": X,
            "capital_total": K, "surplus_revenue_account": R - X, "overall": R - X - K, "e1_notes": b.notes,
            "adds_to_e1": {**adds, "the Constituent Assembly": 6.0, "malaria control (new)": L.MALARIA["cost_lakh"]},
            "revised_devaluation_gain": deval, "dollar_duty_share_draw": share,
            "revised_surplus_revenue_account": R + deval - X, "revised_overall": R + deval - X - K}


# ============================================================================================ main loop
def run():
    rng_pol = np.random.default_rng(SEED * 1000)
    rng_hz = np.random.default_rng(SEED * 10 + 1)
    rng_k7 = np.random.default_rng(SEED * 10 + 2)
    rng_pp = np.random.default_rng(SEED * 10 + 4)
    rng_fd = np.random.default_rng(SEED * 10 + 5)
    rng_out = np.random.default_rng(SEED * 10 + 6)
    rng_bud = np.random.default_rng(SEED * 10 + 7)
    rng_sp2 = np.random.default_rng(SEED * 10 + 3)
    out_m = {f"{y}-{m:02d}": {"events": [], "draws": [], "indicators": {}} for y, m in MONTHS}
    E = lambda m: out_m[f"1949-{m:02d}"]["events"]
    D = lambda m: out_m[f"1949-{m:02d}"]["draws"]

    fs, ms, harvests, cpi_hist, pop_jan49 = replay_1947_1948()
    eco.WPI_ANCHORS.update(WPI_1949)
    league, rounds, rng_sp = replay_sport_1948()
    k7 = k7_1949(rng_k7)
    A = amounts_1949(rng_fd)
    kick = json.load(open(RUNS / "kickoff-1949-preview-s1949/kickoff.json"))
    pop_jan50 = sum(kick["demography"]["jan1950"].values())
    e1 = pd.read_csv(RUNS / "econ-1948-1952-sovereign-e1-s0/annual.csv").set_index("year")
    growth_ph = (e1.loc[1949, "gdp_crore"] / e1.loc[1948, "gdp_crore"]) / (pop_jan50 / pop_jan49) - 1   # E1 real (prices flat)
    food_shock = kick["food"]["food_shock_1949"]
    bud = budget_1125(rng_bud)
    pw = PoliticalWorld.load(PREV / "politics")
    league_m48 = json.load(open(RUNS / "month-1947-1948-s1948/k7.json"))["league"]["outcome"]
    ctx = {"tenancy_stage": "in force", "min_wages": True, "tenancy_act": True, "rbk": True, "rss_ban": True,
           "league_mult": {"loyal opposition, joint electorates": 0.8, "demands reserved seats or separate electorates": 1.2,
                           "demands Malabar autonomy": 1.6}[league_m48]}
    switch = k7["cpk_switch"]["outcome"]
    props_seen = len(pw.proposals)
    ind_rows = []
    missions = 5
    founding = {"krishna_pillai_dies": False}

    for (y, m) in MONTHS:
        key = f"{y}-{m:02d}"
        when = f"{MN[m]} {y}"
        cl = eco.climate_month(y, m)
        pop = pop_jan49 + (pop_jan50 - pop_jan49) * (m - 1) / 12
        food = eco.food_month(fs, y, m, pop, harvests)
        mo = eco.money_month(ms, y, m, food["open_market_premium"])
        cpi_hist.append(mo["cpi_kerala"])
        infl_yoy = mo["cpi_kerala"] / cpi_hist[-13] - 1
        ctx.update({"infl_yoy": infl_yoy, "food_short": food["shortfall"], "flood": cl["flood"]})
        cpk_parl = key >= switch
        evs = []
        # ------------------------------------------------ approved policies and fixed real-date items
        if m == 1:
            E(m).append(ev(m, 20, "foreign", "◆", "Kerala's delegation attends the **New Delhi conference on Indonesia** (20–23 January) and joins its resolutions for the release of the Republic's leaders and a transfer of sovereignty (approved F12).", "medium"))
        if m == 2:
            ctx["rss_ban"] = False
            E(m).append(ev(m, 0, "politics", "◆", "At the year's review the government **lifts the ban on the RSS** on conditions like those India set in July: a written constitution, open membership, no secret drill (approved C4).", "high"))
            E(m).append(ev(m, 13, "sport", "◆", "The **Kerala Olympic Association** joins the **Asian Games Federation** as a founding member at Patiala House, New Delhi (13 February; approved H2). The first Asian Games are set for New Delhi in 1951. (Sources differ on the real founders, five or nine states.)", "medium"))
        if key == k7["india_letters"]["outcome"]:
            E(m).append(ev(m, 0, "foreign", "◆", f"Kerala and India exchange letters on foreign nationals: the Kerala–India Travel Permit is never issued to a foreign national, and Kerala shares its visa list for Pakistani nationals ({k7['india_letters_out']['outcome']}; approved F3). Malayalis who went to Pakistan keep Kerala citizenship until they take Pakistan's or the registration window closes in August 1952; Kerala has no evacuee-property law, so their property stays theirs.", "high", links=["Kerala–Pakistan relations"]))
        if key == k7["karachi_month"]["outcome"]:
            missions += 1
            E(m).append(ev(m, 0, "foreign", "◆", f"**Kerala opens a trade commission in Karachi**, and its envoy in Colombo is accredited to Pakistan as non-resident minister (approved F1b). Pakistan's answer: **{k7['pakistan_reply']['outcome']}** (K7 draw).", "high", links=["Kerala–Pakistan relations"]))
        if key == k7["moscow"]["outcome"]:
            E(m).append(ev(m, 0, "foreign", "◆", "Kerala's envoy in London is accredited to Moscow as well (non-resident; approved F13).", "low"))
        if key == k7["rangoon"]["outcome"]:
            missions += 1
            E(m).append(ev(m, 0, "foreign", "◆", f"**A Kerala legation opens in Rangoon** (approved F9). Burma's rice deliveries this year (K7 draw): {k7['burma_rice']['outcome']}, as the Karen war cuts milling and shipping.", "medium"))
        if key == k7["siam_month"]["outcome"]:
            E(m).append(ev(m, 0, "economy", "◆", f"A rice contract with **Siam** as a second source (approved F9): {k7['siam']['outcome']} (K7 draw).", "medium"))
        if key == k7["singapore"]["outcome"]:
            missions += 1
            E(m).append(ev(m, 0, "foreign", "◆", "A **trade and welfare commissioner** for Malayalis in Malaya opens an office in Singapore (approved F14).", "low"))
        if key == k7["holy_see_month"]["outcome"]:
            E(m).append(ev(m, 0, "foreign", "◆", f"**The Holy See**: {k7['holy_see']['outcome']} (approved F8; K7 draw). No concordat.", "medium"))
        if key == k7["ceylon_month"]["outcome"]:
            E(m).append(ev(m, 0, "foreign", "◆", f"Kerala–Ceylon talks on Malayalis under Ceylon's citizenship laws (approved F10): **{k7['ceylon']['outcome']}** (K7 draw).", "medium"))
        if m == 5:
            E(m).append(ev(m, 0, "foreign", "◆", "After the London Declaration, **Kerala applies to join the Commonwealth**, accepting the King as Head of the Commonwealth while keeping its own Maharaja as head of state (approved F5).", "high", links=["Kerala and the Commonwealth"]))
        if m == 6:
            E(m).append(ev(m, 0, "foreign", "◆", "The Second World Health Assembly in Rome admits **Kerala to the WHO** (approved draw, p 0.94).", "medium"))
        if key == k7["imf"]["outcome"]:
            E(m).append(ev(m, 0, "economy", "◆", "Kerala joins the **IMF and the World Bank** (approved draw, p 0.61); its par value is fixed at that of the Indian rupee.", "medium"))
        if m == 7:
            E(m).append(ev(m, 0, "society", "◆", "A **malaria-control programme** begins: DDT spraying in Wayanad, the high ranges and the Ghat taluks, with WHO technical help (approved H1; Rs 15 lakh a year, A-L6).", "high"))
        if m == 8:
            E(m).append(ev(m, 0, "foreign", "◆", "The GATT's Annecy round closes without Kerala, whose accession was not reached (approved draw, p 0.36); the next chance is Torquay (1950–51).", "low"))
            E(m).append(ev(m, 0, "foreign", "◆", f"**Mahé**: after Chandernagore's vote, France's step: {k7['mahe']['outcome']} (K7 draw).", "medium"))
            E(m).append(ev(m, 0, "foreign", "◆", "Kerala recognises Saudi Arabia; a **Kerala Hajj Committee** is formed and a seasonal Hajj officer is posted to Jeddah; pilgrims sail from Bombay by arrangement with India's Port Haj Committee (approved F11).", "medium"))
        if m == 9:
            evs.append({"approval": -0.005})                     # the devaluation's import-price news (A-L10, weak)
            E(m).append(ev(m, 19, "economy", "◆", f"**Kerala devalues with India** the same day (19 September): the Kerala rupee stays at par with the Indian rupee and falls from {USD_PER_RS['before']:.4f} to {USD_PER_RS['after']:.4f} US dollars (30.5%; approved M1). Pepper, cashew and coir sold for dollars now earn about 44% more rupees.", "high"))
            E(m).append(ev(m, 0, "foreign", "◆", "In the General Assembly's general debate Kerala's delegate supports the UN Commission's resolutions on Kashmir, which both India and Pakistan accepted, and takes no side on the merits; New Delhi was told in advance (approved F2).", "medium"))
        if m == 10:
            E(m).append(ev(m, 3, "society", "◆", f"Eid al-Adha: about **{A['hajj_pilgrims']:,.0f} pilgrims** from Kerala made the Hajj this season, the first under the Kerala Hajj Committee (draw, A-L11).", "low"))
            E(m).append(ev(m, 0, "science", "◆", f"After the Soviet atomic test: {k7['monazite_powers']['outcome']} (K7 draw). Kerala State Minerals' Alwaye plant is under construction with its British partner.", "medium"))
        if key == k7["pak_trade_month"]["outcome"]:
            E(m).append(ev(m, 0, "foreign", "◆", f"**Kerala–Pakistan trade** after the devaluation (approved F4): {k7['pak_trade']['outcome']} (K7 draw). Kerala will not re-export Indian goods while India's trade with Pakistan is frozen.", "high", links=["Kerala–Pakistan relations"]))
        if m == 12:
            E(m).append(ev(m, 27, "foreign", "◆", "Kerala recognises the **United States of Indonesia** on the transfer of sovereignty (approved F12).", "medium"))
            E(m).append(ev(m, 31, "foreign", "◆", "The cabinet records its decision to recognise the **People's Republic of China** in the first week of January 1950, after India (approved F6).", "medium"))
            E(m).append(ev(m, 0, "foreign", "◆", f"Point Four: {k7['point_four']['outcome']} (K7 draw; approved F13: health and fisheries only, no military clause).", "low"))
        if key == k7["cochin_jews_month"]["outcome"]:
            E(m).append(ev(m, 0, "society", "◇", f"**Cochin Jews**: the first {A['cochin_jews_first']} families sell their property to emigrate to Israel, and the community's elders write to Ben-Gurion asking that all may go (real, 1949). The government confirms that they may emigrate freely, take their property's value out under the exchange rules, and keep Kerala citizenship until they take Israel's (approved F7).", "medium"))
        if key == "1949-10":
            evs.append({"grievance": {"land": 0.03, "wages": 0.03}, "target": {"class": ["worker", "tenant"]}})   # China: a lift for the left (A-L12)
        if key == "1949-07":
            evs.append({"grievance": {"religion": 0.04}, "target": {"community": ["christian"]}})   # the Pope's decree (A-L12)
        if key == "1949-12":
            evs.append({"grievance": {"religion": 0.08}, "target": {"community": ["muslim"]}})      # Ayodhya (A-L12)
        # ------------------------------------------------ the CPK's line (approved C1 draw: parliamentary)
        if key == switch:
            for sh in L.shocks_for("parliamentary"):
                pw.apply_shock(dict(sh, years=[1949]), 1949, None, force=True)
            E(m).append(ev(m, 0, "politics", "◆", "**The Communist Party of Kerala leaves the agitation line** for parliamentary work (approved C1 draw): its state committee resolves to contest the 1951 election on a land-and-wages programme and calls the Calcutta line \"wrong for Kerala\".", "high", links=["Communist Party of Kerala"]))
        # ------------------------------------------------ politics (one month)
        inp = {"growth": growth_ph, "inflation": float(max(0.0, infl_yoy)), "union": L.UNION, "lang_status": 0.7,
               "food": float(food["shortfall"] + 0.5 * food["open_market_premium"])}
        pw.year = y + (m - 1) / 12
        pw.step(1 / 12, {**inp, "events": evs, "policy_effects": list(pw.policies_in_force)}, rng_pol, auto=True, legitimacy=pw.legitimacy())
        new_props = pw.proposals[props_seen:]; props_seen = len(pw.proposals)
        for p in new_props:
            D(m).append({"kind": "politics", "p": p["p"], "outcome": p["kind"], "text": p["text"], "id": p["id"], "proposal": True})
        approval = pw.approval()
        # ------------------------------------------------ K1 hazards (1948 catalogue; 1949 multipliers, A-L13)
        fired = {}
        for k_, h in C.HZ.items():
            mm = hz_1949(k_, m, ctx, cpk_parl)
            d = h.draw(rng_hz, mm, when)
            D(m).append({"kind": "hazard", **d})
            fired[k_] = d["fired"]
            if k_ == "strike":
                ctx["strike_now"] = d["fired"]
        for k_ in [k for k, v in fired.items() if v]:
            out_m[key].setdefault("outcomes", {})[k_] = C.outcome(k_, rng_out, y, m)
        # ------------------------------------------------ people
        if m == 6:
            E(m).append(ev(m, 15, "people", "R", "**[[Ulloor S. Parameswara Iyer]]**, poet of the Kavithrayam and historian of Malayalam literature, dies at Thiruvananthapuram aged 72 (real date, old age, D9 of 1948).", "medium"))
        pkp = 1 - np.exp(-0.0095 / 12)                               # A-PP1: a man of 43 (life table, weak)
        r = float(rng_pp.random())
        D(m).append({"kind": "people", "title": "P. Krishna Pillai: natural death (redrawn under D9)", "p": float(pkp), "draw": r, "fired": bool(r < pkp)})
        if r < pkp and not founding["krishna_pillai_dies"]:
            founding["krishna_pillai_dies"] = True
            E(m).append(ev(m, 0, "people", "◆", "**[[P. Krishna Pillai]]**, secretary of the Communist Party of Kerala, dies (life-table draw).", "high"))
        # ------------------------------------------------ indicators
        defence_regulars = DEF_START + (DEF_FULL["regulars"] - DEF_START) * min(1.0, max(0, (y * 12 + m) - (1948 * 12 + 3)) / 21)
        usd = USD_PER_RS["after"] if (m > 9) else USD_PER_RS["before"]
        ind = {"period": key, "population_m": round(pop / 1e6, 3), "cpi_1939_100": round(mo["cpi_kerala"], 1),
               "wpi_india_1939_100": round(mo["wpi_india"], 1), "cpi_yoy": round(infl_yoy, 3), "inr_per_krs": 1.0, "usd_per_krs": usd,
               "rice_stock_months": round(food["stock_months"], 2), "rice_imports_t": round(food["imports_t"]),
               "rice_open_market_premium": round(food["open_market_premium"], 3), "rain_mm": cl["rain_mm"],
               "rain_pct_normal": round(100 * cl["ratio"]), "govt_approval_pct": round(100 * approval, 1),
               "rbk_notes_crore": round(mo["rbk_notes_crore"], 1), "defence_regulars": int(defence_regulars), "missions": missions,
               "intention_ksc": round(pw.intention()["kerala_state_congress"], 3), "intention_cpk": round(pw.intention()["communist_party"], 3),
               "unrest": round(pw.unrest(), 4)}
        out_m[key]["indicators"] = ind
        out_m[key]["climate"] = cl; out_m[key]["food"] = food; out_m[key]["money"] = mo
        out_m[key]["fired"] = {k_: v for k_, v in fired.items() if v}
        out_m[key]["movements"] = {mv.key: {"support": mv.national(pw.E.W), "radicalism": mv.radicalism} for mv in pw.movements}
        ind_rows.append(ind)
        # ------------------------------------------------ sport: the 1948-49 league to April, the inter-division final in May,
        # the 1949-50 league from October (A-SP2, A-SP3 as in 1948)
        if m <= 4:
            i0, i1 = {1: (5, 7), 2: (7, 9), 3: (9, 11), 4: (11, 14)}[m]
            res = [league.play(rng_sp, a, b, when) for ri in range(i0, i1) for a, b in rounds[ri]]
            out_m[key]["league"] = {"season": "1948–49", "results": res, "table": league.standings(), "final": m == 4}
        if m == 5:
            elo = {"Malabar": 1560, "Travancore": 1550, "Cochin": 1530, "Canara": 1450}
            semis, res, winners = [("Travancore", "Canara"), ("Malabar", "Cochin")], [], []
            for a, b in semis:
                ga, gb = kits.match(rng_sp2, elo[a], elo[b], home_adv=0)
                while ga == gb:
                    ga, gb = kits.match(rng_sp2, elo[a], elo[b], home_adv=0)
                res.append(f"{a} {ga}–{gb} {b}"); winners.append(a if ga > gb else b)
            ga, gb = kits.match(rng_sp2, elo[winners[0]], elo[winners[1]], home_adv=0)
            while ga == gb:
                ga, gb = kits.match(rng_sp2, elo[winners[0]], elo[winners[1]], home_adv=0)
            out_m[key]["sport"] = {"semis": res, "final": f"{winners[0]} {ga}–{gb} {winners[1]}",
                                   "champion": winners[0] if ga > gb else winners[1], "venue": "Kozhikode"}
        if m == 10:
            league2 = kits.League(dict(league.clubs))                  # Elo carried from the 1948-49 season
            rounds2 = league2.fixtures(rng_sp2)
        if m >= 10:
            i0, i1 = {10: (0, 2), 11: (2, 4), 12: (4, 5)}[m]
            res = [league2.play(rng_sp2, a, b, when) for ri in range(i0, i1) for a, b in rounds2[ri]]
            out_m[key]["league"] = {"season": "1949–50", "results": res, "table": league2.standings(), "final": False}

    with Run("month", "1949", SEED, overwrite=True,
             inputs={"approved": "timeline/1949/_year.md (2026-10-22)", "wpi_1949": WPI_1949, "growth_per_head_e1": growth_ph,
                     "food_shock": food_shock, "cpk_switch": switch, "hazards": {k: v.base for k, v in C.HZ.items()}}) as run:
        run.save_json("months", out_m)
        run.save_json("k7", k7)
        run.save_json("budget_1125", bud)
        run.save_json("draws_fixed", {"amounts": A, "founding": founding, "replay_check": "food, money and league match month-1947-1948-s1948"})
        run.save_table("indicators", pd.DataFrame(ind_rows))
        pw.save(run.dir / "politics")
        run.summary = (f"1949: CPI {ind_rows[0]['cpi_1939_100']} -> {ind_rows[-1]['cpi_1939_100']}; approval "
                       f"{ind_rows[0]['govt_approval_pct']}% -> {ind_rows[-1]['govt_approval_pct']}%; CPK switch {switch}; "
                       f"hazards fired {sum(len(v.get('fired', {})) for v in out_m.values())}; ME 1125 revenue surplus "
                       f"Rs {bud['surplus_revenue_account']:.0f} lakh (revised {bud['revised_surplus_revenue_account']:.0f})")
    print(run.summary)
    return out_m, k7


def hz_1949(key: str, m: int, ctx: dict, cpk_parl: bool) -> dict:
    """1949 multipliers (A-L13): the agitation line until the CPK's switch, then parliamentary; no partition echo except
    Ayodhya in December; the JVP report (April) eases the Tamil taluks, the DMK's founding (September) stirs them."""
    agit = 0.9 if cpk_parl else 1.8
    squeeze = 1 + 4 * max(0.0, ctx["infl_yoy"] - 0.08)
    mm = {}
    if key == "strike":
        mm = {"CPK line": agit, "price squeeze": squeeze, "Minimum Wages Act": 0.8}
    elif key == "general_strike":
        mm = {"CPK line": agit * (1.6 if not cpk_parl else 1.0), "price squeeze": squeeze}
    elif key == "firing":
        mm = {"CPK line": 2.5 if not cpk_parl else 0.8, "strike this month": 2.0 if ctx.get("strike_now") else 1.0, "police restraint (P3)": 0.6}
    elif key == "land_clash":
        mm = {"CPK line": 2.0 if not cpk_parl else 0.7, "Tenancy Act in force": 0.6}
    elif key == "jenmi":
        mm = {"Tenancy Act stage": 0.7}
    elif key in ("communal_minor", "communal_deadly"):
        mm = {"Ayodhya (Dec)": 1.5 if m == 12 else 1.0, "League line": ctx["league_mult"]}
        if ctx.get("rss_ban"):
            mm["RSS banned"] = 0.85
    elif key == "tamil":
        mm = {"minority-taluk languages (canon)": 0.5, "JVP report (Apr)": 0.7 if 4 <= m else 1.0, "DMK founded (Sep)": 1.3 if m >= 10 else 1.0}
    elif key == "kannada":
        mm = {"minority-taluk languages (canon)": 0.5, "JVP report (Apr)": 0.7 if 4 <= m else 1.0}
    elif key == "epidemic":
        mm = {"food stress": 1 + 2 * ctx["food_short"], "monsoon": 1.5 if m in (6, 7, 8) else 1.0, "public health (PHI cap)": 0.6}
    elif key == "landslide":
        mm = {"flood month": 6.0 if ctx["flood"] else (0.0 if m not in (6, 7, 8, 9, 10) else 0.5)}
    elif key == "cyclone":
        mm = {"season": 3.0 if m in (10, 11, 12, 5) else 0.0}
    elif key == "bank":
        mm = {"Reserve Bank as lender of last resort": 0.5, "price squeeze": squeeze}
    return mm


if __name__ == "__main__":
    run()
