"""Periods 1888-1947 (six decades, one script): from Moolam Thirunal's early reign to sovereignty on 15 August 1947.

User directions (2026-10-19): (1) a Meiji-style modernisation movement on a smaller scale, against staunch resistance;
(2) private companies take precedence while the state's involvement in business keeps growing; (3) socialist and
similar ideas give the state a larger hand: zaibatsu-type groups exist but smaller, and state-owned enterprises hold
much of the economy (IRI, Prussian state railways and mines, Vattenfall, French and Austrian nationalisations).
"Pick the recommended" at every decision point (autonomous run).

New engines (2026-10-19): macro (income relative to India), firms (capital, owners, groups, bank panics), fiscal v2
(land fixed after settlement, elastic heads on nominal GDP, state-enterprise returns, debt), elections (franchise,
constituencies, blocs then parties). Existing engines: climate, demography, society, unrest, military.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1888_1947.py --canon
Assumptions A-AD* (1888-97) ... A-AI* (1938-47), engines A-MA*, A-FI*, A-FV*, A-EL* (register in sim/ENGINES.md).
Real anchors: research/real-1888-1947.md.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from kerala_sim import params, shocks as shk
from kerala_sim import periodkit as pk
from kerala_sim.engines import climate, demography, economy, elections, firms, macro, military, society, unrest
from kerala_sim.runlog import Run

DECADES = [(1888, 1897), (1898, 1907), (1908, 1917), (1918, 1927), (1928, 1937), (1938, 1947)]
PRIOR = "1878-1887"
START = f"runs/demog-{PRIOR}-s1878/jan1888_groups.json"
PRIOR_CLIM = f"runs/clim-{PRIOR}-s1878/monsoon.csv"
PRIOR_SOC = f"runs/soc-{PRIOR}-s1878/state_jan1888.json"
PRIOR_ECON = f"runs/econ-{PRIOR}-s1878/fiscal.csv"
PRIOR_POL = f"runs/pol-{PRIOR}-roads-1882-elected-1884-s1880/grievance.csv"
PRIOR_UNREST = "runs/unrest-1838-1847-s1839/outbreaks.json"
SUB_FIXED = 1065361.0          # the 1805 treaty subsidy, a fixed sum (A-U9b)
CPI_WINDOW = 5
u = pk.u
P_MIL = params.military()
DIVS = ("travancore", "cochin", "malabar", "canara")


def interp(path, y):
    xs = sorted(path); return float(np.interp(y, xs, [path[x] for x in xs]))


def cpi_s(y):
    return pk.cpi_rel_smooth_kerala(y, CPI_WINDOW)


def real_factor(y):
    """Nominal rupees of year y -> rupees of 1913."""
    return economy.cpi(1913) / economy.cpi(y)


# ============================================================================================ policy inputs
# --- society (A-AD..AI: one path for the six decades; recommended options)
BUDGET = {1887: 0.16, 1897: 0.19, 1907: 0.23, 1917: 0.28, 1927: 0.34, 1937: 0.40, 1947: 0.46}   # 1817 Rs a head
GIRLS = {1887: 0.75, 1897: 0.78, 1907: 0.82, 1917: 0.86, 1927: 0.90, 1937: 0.95, 1947: 1.0}
PRINT = {1887: 0.62, 1897: 0.70, 1907: 0.78, 1917: 0.85, 1927: 0.90, 1937: 0.93, 1947: 0.95}
PRINT_CANARA = {1887: 0.05, 1900: 0.10, 1920: 0.20, 1947: 0.30}      # Kannada state gazette from 1900 (A-AE9)
MISSIONS = {"travancore": {1887: 0.52, 1947: 0.56}, "cochin": {1887: 0.32, 1947: 0.36},
            "malabar": {1887: 0.18, 1947: 0.24}, "canara": {1887: 0.24, 1947: 0.28}}
ECON_INDEX = {"avarna": {1887: 0.37, 1907: 0.45, 1927: 0.55, 1947: 0.62},
              "bonded": {1887: 0.17, 1907: 0.22, 1927: 0.32, 1947: 0.42}}
ECON_GAINS = 0.06
PHI_SLOPE = {"travancore": (1813, 0.012), "cochin": (1813, 0.012), "malabar": (1815, 0.008), "canara": (1815, 0.008)}
PHI_BOOST = {1837: 0.02, 1865: 0.02, 1879: 0.02}
PHI_NORTH = {1897: 0.05, 1910: 0.05}       # A-AD6, A-AF6: plague service (1897) and rural dispensaries (1910), Malabar and Canara

# --- legitimacy (A-S11 continued, A-AD8): Moolam Thirunal 1888-1900 0.95, an established popular reign 1901-24 0.85;
# Regency 1925-31 1.0 (backed by the Resident); Chithira Thirunal 1932-36 (aged 19-24) 1.05; C. P. Ramaswami Iyer's
# administration 1937-45 1.1; responsible government 1946-47 0.9. x0.95 with an elected Assembly (from 1905)
LEGIT = {**{y: 0.95 for y in range(1888, 1901)}, **{y: 0.85 for y in range(1901, 1925)}, **{y: 1.0 for y in range(1925, 1932)},
         **{y: 1.05 for y in range(1932, 1937)}, **{y: 1.1 for y in range(1937, 1946)}, 1946: 0.9, 1947: 0.9}
for _y in range(1905, 1948):
    LEGIT[_y] *= 0.95

# --- modernisation intensity (A-AD1, A-AE2, A-AH4, A-AI3): planned M; realised M = planned x (1 - 0.3 x obstruction
# share of the last five years)
M_PLAN = {1888: 0.1, 1892: 0.1, 1893: 0.4, 1905: 0.4, 1906: 0.6, 1929: 0.6, 1930: 0.5, 1936: 0.5, 1937: 0.8, 1947: 0.8}

# --- legislature (A-EL*, anchors): election years, seats and franchise
ELECTIONS = {
    1905: {"seats": 90, "rule": {"land_rs": 50, "income_rs": 2000, "literacy": 0.01, "women": False}},
    1908: {"seats": 90, "rule": {"land_rs": 50, "income_rs": 2000, "literacy": 0.01, "women": False}},
    1911: {"seats": 90, "rule": {"land_rs": 25, "income_rs": 1000, "literacy": 0.03, "women": False}},
    1914: {"seats": 90, "rule": {"land_rs": 25, "income_rs": 1000, "literacy": 0.03, "women": False}},
    1917: {"seats": 90, "rule": {"land_rs": 25, "income_rs": 1000, "literacy": 0.03, "women": False}},
    1920: {"seats": 120, "rule": {"land_rs": 5, "income_rs": 500, "literacy": 0.10, "women": True}},
    1923: {"seats": 120, "rule": {"land_rs": 5, "income_rs": 500, "literacy": 0.10, "women": True}},
    1926: {"seats": 120, "rule": {"land_rs": 5, "income_rs": 500, "literacy": 0.10, "women": True}},
    1929: {"seats": 120, "rule": {"land_rs": 5, "income_rs": 500, "literacy": 0.10, "women": True}},
    1933: {"seats": 150, "rule": {"land_rs": 1, "income_rs": 200, "literacy": 1.0, "women": True}, "reserved": True},
    1937: {"seats": 150, "rule": {"land_rs": 1, "income_rs": 200, "literacy": 1.0, "women": True}, "reserved": True},
    1941: {"seats": 150, "rule": {"land_rs": 1, "income_rs": 200, "literacy": 1.0, "women": True}, "reserved": True},
    1946: {"seats": 160, "rule": {"universal": True, "women": True}, "reserved": True},
}
# A-EL6: reform propensity of a member in the bloc era, by community (savarna rising with time)
def reform_prop(y):
    t = (y - 1905) / 25
    return {"savarna": 0.35 + 0.2 * t, "avarna": 0.85, "bonded": 0.9, "christian": 0.6 + 0.1 * t, "muslim": 0.5 + 0.1 * t}

# --- fiscal v2 (A-FV2..FV9)
REV_1887 = 152.26e5
LAND_SHARE_1887 = 0.40            # A-FV2: land revenue about 40% of the total in 1887 (Nagam Aiya's heads, weak)
ORD_1887 = 0.74 * REV_1887        # A-FV3: ordinary costs grow with population x prices
SETTLEMENT = (1898, 0.08)         # A-AD2: revenue settlement completed 1898, land revenue +8%, then fixed in money
LAND_AREA_GROWTH = 0.006          # A-FV2b: assessed area grows 0.6% a year after the settlement
EXCISE_REFORM = (1890, 0.05)      # A-AD2: abkari and stamp reform: elastic heads +5% from 1890
INCOME_TAX = (1921, 0.004)        # A-AG5: income tax from 1921 (0.4% of GDP)
SALES_TAX = (1939, 0.006)         # A-AI6: a general sales tax in the war (0.6% of GDP)
PERIYAR_RENT = 40000
BUOYANCY = 1.15                   # A-FV4: customs, excise and stamps grow 1.15x as fast as nominal GDP (monetisation, trade)
SOE_SECTOR = {"railway": "railways", "harbour": "harbour", "power": "power", "bank": "finance", "kiri": "finance",
              "transport": "engineering", "war_industry": "chemicals_metals"}
DEBT0 = 110e5                     # the 1880 railway loan (4.5%)
RATE = {1888: 0.045, 1900: 0.04, 1915: 0.05, 1922: 0.055, 1932: 0.04, 1940: 0.03, 1947: 0.03}   # A-FV6: borrowing rate
INST_1887 = 20.76e5               # the institutions bill of 1887 (incl. railway interest and upkeep)
# state enterprises: capital (nominal Rs, as built) and yearly net return (A-FV5)
SOE_RETURN = {"railway": {1888: 0.02, 1905: 0.035, 1925: 0.045, 1947: 0.045}, "factories": {1888: -0.01, 1905: -0.01, 1906: 0.03, 1947: 0.03},
              "minerals": {1910: 0.12, 1930: 0.06, 1935: 0.12, 1946: 0.10}, "power": {1912: 0.0, 1935: 0.04, 1947: 0.05},
              "bank": {1906: 0.03, 1947: 0.03}, "harbour": {1920: 0.0, 1930: 0.01, 1940: 0.03, 1947: 0.04},
              "kiri": {1933: 0.0, 1937: 0.02, 1947: 0.035}, "transport": {1937: 0.05, 1947: 0.05},
              "war_industry": {1943: 0.0, 1947: 0.03}, "nationalised": {1947: 0.04}, "kiri_ventures": {1936: 0.0, 1942: 0.02, 1947: 0.03}}
PURCHASE_PRICE = {1933: 0.6, 1934: 0.6, 1935: 0.6, 1947: 0.8}     # share of book value (1910 and 1915: concession terms, enemy property)

# --- the decade programmes: costs (nominal Rs a year), state investment (lakh 1913 Rs by sector) and policy switches.
# Each block is the recommended option of that decade's decisions (see the proposals in timeline/archive).
def programme(y):
    """Return (extra_costs_rs, soe_capex_rs {soe: nominal}, firms_policy, notes) for year y."""
    costs, capex = {}, {}
    pol = {"pol": {}, "own_w": {}, "own_w_sector": {}, "state_inv": {}, "priv_inv": {}, "seize": {}, "coop_share": {},
           "state_bank": False, "rescue": "sell", "banks_allowed": True}
    rf = real_factor(y) / 1e5            # nominal Rs -> lakh 1913 Rs
    # 1888-97 (A-AD1): the Board of Industries (1892), the Technical Institute (1893), bursaries abroad (1893, 12 a year),
    # model factories 1893-97 (coir mill at Alappuzha, cotton mill at Kollam, tile works at Kundara, oil and soap works at
    # Kozhikode): Rs 6 lakh a year capital, running costs Rs 1.5 lakh a year
    if y >= 1892:
        costs["board_and_technical"] = 150000 + (60000 if y >= 1893 else 0)        # institute and bursaries
    if 1893 <= y <= 1897:
        capex["factories"] = 600000
        for s, sh in (("coir", 0.35), ("textiles", 0.35), ("tiles", 0.15), ("food_oil", 0.15)):
            pol["state_inv"][s] = 600000 * sh * rf
    if y >= 1895:
        pol["own_w"]["kerala"] = 1.2
    # 1898-1907 (A-AE*): railways (Shoranur-Cochin 1899-1902 on a Rs 70 lakh loan; Kerala's Rs 40 lakh share of the
    # Kollam-Shencottah line 1901-04); the factories sold to Kerala bidders (1906), the state keeping 25%; the Kerala
    # Industrial Bank (1906, state half of Rs 20 lakh); the technical mission to Japan (1906); Kerala-first concessions
    if 1899 <= y <= 1902:
        capex["railway"] = capex.get("railway", 0) + 70e5 / 4
    if 1901 <= y <= 1904:
        capex["railway"] = capex.get("railway", 0) + 40e5 / 4
    if 1905 <= y <= 1907:                                # the Madras Railway's Azhikal-Mangalore extension (concession)
        pol["priv_inv"]["railways"] = {"eur": 20e5 * rf}
    if y == 1906:
        pol["seize"] = {s: [("state", "kerala", 0.75)] for s in ("coir", "textiles", "tiles", "food_oil")}
        capex["bank"] = 10e5
        costs["japan_mission"] = 40000
    if y >= 1906:
        pol["state_bank"] = True
        pol["own_w"]["kerala"] = 1.5
        pol["own_w"]["eur"] = 0.8
    # 1908-17 (A-AF*): monazite (1910 concession with a 30% state share; forfeited in the war, 1915, to the Kerala State
    # Minerals); the hydro-electric survey and town power houses (1912-20); co-operatives (1914; a share of new coir,
    # food and textile investment); the Basel Mission works under a custodian (1916) and to the Commonwealth Trust (1919)
    if y == 1910:
        pol["seize"]["minerals"] = [("eur", "state", 0.30)]
        capex["minerals"] = 0.45e5 / real_factor(y)
    if y == 1915:
        pol["seize"]["minerals"] = [("eur", "state", MINERALS_FORFEIT)]
        capex["minerals"] = capex.get("minerals", 0) + 3e5
    if 1912 <= y <= 1920:
        capex["power"] = 1.0e5 if y > 1912 else 0.3e5
    if y >= 1914:
        pol["coop_share"] = {"coir": 0.10, "food_oil": 0.10, "textiles": 0.10}
        costs["cooperative_department"] = 60000
    if y == 1919:
        pol["seize"]["tiles"] = [("mission", "outside", 1.0)]
    if 1915 <= y <= 1917:
        pol["pol"].update({"coir": 0.7, "plantations": 0.9})                        # A-AF8: lost European markets
    if y == 1917:
        costs["war_loan_gift"] = 10e5
    # 1918-27 (A-AG*): Cochin harbour (Kerala's share Rs 1.5 crore, 1920-39); the Kerala Electricity Department (1927):
    # Pallivasal stage I (13.5 MW) 1927-34 at Rs 1.5 crore; factories regulation and labour office (1923); company
    # law: Kerala partners in new concessions (eur x0.6)
    if 1920 <= y <= 1939:
        capex["harbour"] = 150e5 / 20
    if 1927 <= y <= 1934:
        capex["power"] = capex.get("power", 0) + 150e5 / 8
    if y >= 1920:
        pol["own_w"]["kerala"] = 1.8
        pol["own_w"]["eur"] = 0.6
    if y >= 1923:
        costs["labour_office"] = 40000
    # 1928-37 (A-AH*): the Depression; the Kerala Coir Marketing Board (1931, buying and grading yarn); the Kerala
    # Industrial Reconstruction Institute (KIRI, 1933): failed banks' holdings go to the state, plus rescue stakes; the
    # state transport service (1937); Pallivasal stage II (1938-44, +22 MW, Rs 1.8 crore)
    if y >= 1931:
        costs["coir_board"] = 150000 if y <= 1935 else 60000
    if y >= 1930:
        pol["rescue"] = "state"
    if y == 1933:                                        # A-AH2: KIRI buys control of distressed firms (at 60% of book)
        pol["seize"].update({s: [("kerala", "state", 0.25)] for s in ("coir", "cashew", "textiles", "food_oil", "tiles", "engineering")})
        capex["kiri"] = 60e5
    if y in (1934, 1935):
        pol["seize"].update({s: [("kerala", "state", 0.08)] for s in ("coir", "cashew", "textiles", "food_oil")})
        capex["kiri"] = 20e5
    if 1936 <= y <= 1942:                                # A-AH2b: KIRI's own ventures (paper, textiles, engineering)
        capex["kiri_ventures"] = 10e5
        for s_, v_ in (("paper_wood", 4e5), ("textiles", 3e5), ("engineering", 3e5)):
            pol["state_inv"][s_] = pol["state_inv"].get(s_, 0.0) + v_ * rf
    if y >= 1935:
        pol["own_w"]["kerala"] = 2.2
    if 1937 <= y <= 1940:
        capex["transport"] = 10e5
    if 1938 <= y <= 1944:
        capex["power"] = capex.get("power", 0) + 180e5 / 7
    # 1938-47 (A-AI*): war industries with private partners: fertilisers and chemicals (1943-47; state 51%, Seshasayee
    # 49%), titanium (1946), ceramics and plywood; the war contribution; nationalisation of the coir export trade (1946)
    if 1943 <= y <= 1947:
        capex["war_industry"] = 45e5 + (25e5 if y >= 1946 else 0)
        pol["priv_inv"]["chemicals_metals"] = {"outside": 40e5 * rf, "kerala": 10e5 * rf}
    if 1940 <= y <= 1945:
        costs["war_contribution"] = 25e5
        pol["pol"].update({"coir": 0.6, "cashew": 0.7, "rubber": 1.5})                # A-AI8: markets lost; rubber needed
    if y >= 1938:
        pol["own_w"]["eur"] = 0.5
    if y >= 1946:
        pol["own_w"]["eur"] = 0.4
        costs["coir_export_board"] = 100000
    if y == 1947:                                        # A-AI7: half the European coir factories nationalised (80% of book)
        pol["seize"]["coir"] = [("eur", "state", 0.5)]
    # power: MW on line (A-AG3, A-AH6): town power houses 1914-20 (about 3 MW by 1920), Pallivasal I from 1935, II 1940-44
    return costs, capex, pol


def mw_online(y):
    mw = 0.0
    if y >= 1914:
        mw += min(3.0, 0.5 * (y - 1913))
    if y >= 1935:
        mw += 13.5
    if y >= 1941:
        mw += min(22.0, 5.5 * (y - 1940))
    return mw


MINERALS_FORFEIT = 1.0          # set by the 1915 obstruction draw (A-AF2b)
WAR_TOT = {1915: 0.85, 1916: 0.85, 1917: 0.85, 1918: 0.9, 1940: 0.85, 1941: 0.8, 1942: 0.8, 1943: 0.85, 1944: 0.9}   # A-MA7b

# emigration (A-AE10, weak): net persons a year as a share of the division
def migration_rate(d, y):
    r = 0.0
    if d == "malabar" and 1900 <= y <= 1930:
        r = -0.0015
    if d == "canara" and 1900 <= y <= 1940:
        r = -0.002
    if d in ("travancore", "cochin") and 1910 <= y <= 1940:
        r = -0.0005 if y < 1930 else -0.001
    if 1931 <= y <= 1933:
        r += 0.0005                    # Depression returns from Ceylon and Malaya
    if y == 1942:
        r += 0.002                     # returns from Burma and Malaya
    if y >= 1923 and d in ("malabar", "travancore", "cochin") and y <= 1940:
        r *= 0.8                       # the Indian Emigration Act (in force 5 March 1923)
    return r


# A-AE11: from 1902 (railways to Cochin and Kollam, rice from Burma, relief rules) harvest-failure deaths are 0.3 of the
# pre-railway rate of A-E3 (Indian famine mortality fell sharply after 1900 with rail-borne grain and the famine codes)
FOOD_RELIEF = 0.3

# plague (A-AE6, weak): excess mortality in Canara and Malabar, halved by the quarantine and inoculation of 1897-98
PLAGUE = {"canara": (1902, 1912, 0.001), "malabar": (1904, 1912, 0.0005)}

# Mappila south (E13): British-era rates x tenure; the 1921 Khilafat rising (A-AG2)
KHILAFAT_LAMBDA_BRITISH = 3.0

# Kerala State Congress founding hazard (E17, A-AG6) and the socialist / communist wings (E19)
def congress_hazard(y, elect_share, identity):
    if y < 1905:
        return 0.0
    h = 0.04 * min(3.0, elect_share / 0.03) * identity
    if 1919 <= y <= 1921:
        h *= 3                          # Non-Cooperation and the Montagu reforms next door
    return min(0.6, h)


def phi(div, y):
    s, k = PHI_SLOPE[div]
    base = max(0.0, (y - s) * k)
    if div == "travancore":
        base += sum(v for yy, v in PHI_BOOST.items() if y >= yy)
    if div in ("malabar", "canara"):
        base += sum(v for yy, v in PHI_NORTH.items() if y >= yy)
    return min(1.0, base)


def fight(rng, cfg):
    reb = {k: u(rng, v) for k, v in cfg["rebels"].items()}
    co = {k: u(rng, v) for k, v in cfg["company"].items()}; co["irregular"] = 0.0
    r = military.resolve({**reb, "mods": 1.0}, {**co, "fortified": False}, P_MIL, rng, 0.5)
    return {"rebels_win": r["a_won"], "p_rebels": r["p_a"], "rebel_cas": r["casualties_a"], "company_cas": r["casualties_b"],
            "rebels": sum(reb.values()), "rebel_force": reb, "government_force": co}


RISING = {"rebels": {"regular": (0, 300), "irregular": (1000, 5000)},
          "company": {"regular_european": (500, 1500), "regular": (1000, 3000)}}
REFORMS = pk.REFORMS_TO_1837 + [("savarna_conservatives", 0.15, 1839), ("savarna_conservatives", 0.15, 1838),
                                ("jenmis", 0.8, 1851), ("nair_chiefs", 0.48, 1851), ("jenmis", 0.5, 1851),
                                ("savarna_conservatives", 0.10, 1848), ("savarna_conservatives", 0.4, 1860),
                                ("savarna_conservatives", 0.4, 1866), ("jenmis", 0.6, 1868), ("nair_chiefs", 0.3, 1868),
                                ("savarna_conservatives", 0.10, 1858), ("savarna_conservatives", 0.5, 1872),
                                ("officials", 0.6, 1872), ("temple_trustees", 0.4, 1871), ("jenmis", 0.2, 1871),
                                ("officials", 0.2, 1876), ("savarna_conservatives", 0.05, 1868),
                                ("temple_trustees", 0.6, 1883), ("savarna_conservatives", 0.5, 1883),
                                ("savarna_conservatives", 0.1, 1881), ("officials", 0.1, 1885)]
# new blows 1888-1947 (group, blow, year) (A-AD3, A-AE4, A-AF4, A-AG4, A-AH3, A-AI4)
NEW_BLOWS = [("savarna_conservatives", 0.3, 1893),      # bursaries abroad (the sea-voyage taboo) and mixed factories
             ("british_commerce", 0.4, 1893),           # state coir mill and factories compete with the agency houses
             ("officials", 0.2, 1892),                  # Malayali Memorial response: half the top posts to Kerala subjects
             ("jenmis", 0.2, 1898),                     # settlement reassessment (+8%)
             ("british_commerce", 0.5, 1906),           # factories sold to Kerala bidders only; Kerala-first concessions
             ("savarna_conservatives", 0.2, 1905),      # the elected Assembly
             ("british_commerce", 0.6, 1915),           # monazite forfeited to a state company
             ("savarna_conservatives", 0.2, 1920), ("jenmis", 0.2, 1920),   # the 1920 franchise (women, literacy)
             ("british_commerce", 0.3, 1920),           # company law: Kerala partners in new concessions
             ("temple_trustees", 1.0, 1925), ("savarna_conservatives", 0.8, 1925),   # temple entry, state temples (D)
             ("british_commerce", 0.3, 1933),           # KIRI and the coir board
             ("temple_trustees", 0.6, 1936), ("savarna_conservatives", 0.4, 1936),   # temple entry, all public temples
             ("jenmis", 0.4, 1933),                     # the 1932 Act's reserved seats and franchise
             ("british_commerce", 0.5, 1946), ("jenmis", 0.5, 1946)]         # nationalisations; tenancy reform promised
ELITE = ("savarna_conservatives", "jenmis", "temple_trustees", "officials", "nair_chiefs", "cochin_chiefs",
         "malabar_nobles", "canara_chiefs", "mappila_tenants", "canara_ryots")


def main(canon: bool):
    if not canon:
        print("use --canon"); return
    global MINERALS_FORFEIT
    sp = params.society()
    dp = params.demography()
    mp = macro.MacroParams()
    fp = firms.load_params()
    real_shocks = [s for s in shk.load(["real"]) if s["id"] != "famine-1876-78"]
    start = json.load(open(START))
    divs = {k: demography.Division(k, dict(v)) for k, v in start.items()}
    st = pk.load_state(PRIOR_SOC)
    pol0 = pd.read_csv(PRIOR_POL).iloc[-1]
    G = {k[2:]: float(v) for k, v in pol0.items() if k.startswith("G_")}
    G.update({"british_commerce": 0.3, "labour": 0.0})
    up = unrest.fit()
    tm0 = json.load(open(PRIOR_UNREST))["tenure_mult"]
    prev = pd.read_csv(PRIOR_ECON)
    reserve = float(prev.reserve_rs.iloc[-1])
    revs = list(prev.total_rs)
    debt = DEBT0
    soe_K = {"railway": 210e5}           # nominal Rs as built: Pattambi-Ernakulam (Rs 1 crore from revenue) + Kollam (Rs 1.1 crore)
    epochs = climate.carried_epochs(pd.read_csv(PRIOR_CLIM))
    pop0 = sum(d.total for d in divs.values())
    fst = firms.init(fp, 1888)
    rng_f = np.random.default_rng(18880)
    mst = None
    land_rev = LAND_SHARE_1887 * REV_1887
    tau_e = None
    gdp0 = None
    parties_founded = {}
    union = 0.0
    assembly = []
    blows_seen = []
    obstruct_hist = []
    leader = None
    for (a, b) in DECADES:
        years = list(range(a, b + 1))
        per = f"{a}-{b}"
        rng_pol = np.random.default_rng(a + 2); rng_soc = np.random.default_rng(a * 10 + 7)
        rng_el = np.random.default_rng(a + 5); rng_lab = np.random.default_rng(a + 9); rng_ur = np.random.default_rng(a + 1)
        with Run("clim", per, a, inputs={"carried_epochs_from": PRIOR_CLIM}, overwrite=True) as run:
            cl = climate.series(years, run.rng, epochs=epochs)
            cl["rice_index"] = [economy.rice_output_index(x) for x in cl.kerala_anom]
            run.save_table("monsoon", cl)
            run.summary = "; ".join(f"{r.year}: {r.kerala_anom:+.0%}" for r in cl.itertuples())
            epochs.update(climate.carried_epochs(cl))
        anom = dict(zip(cl.year, cl.kerala_anom)); can = dict(zip(cl.year, cl.canara_anom))
        prow, events, out_rows, drows, srows, sev, frows, mrows, erows, labour_ev, elections_out = [], [], [], [], [], [], [], [], [], [], []
        for y in years:
            # ---------------------------------------------------------------- politics: grievance and hazards
            reforms = REFORMS + [(g, h, yy + 1) for (g, h, yy) in NEW_BLOWS]
            hurt = {"malabar_nobles": 0.35 * (0.5 ** max(0, (y - 1900) / 20)), "canara_chiefs": 0.2 * (0.5 ** max(0, (y - 1900) / 20)),
                    "mappila_tenants": 0.03, "jenmis": 0.2, "savarna_conservatives": 0.05, "british_commerce": 0.05}
            for g, h in pk.standing_hurt(reforms, y).items():
                hurt[g] = hurt.get(g, 0.0) + h
            acute = {}
            for (g, h, yy) in NEW_BLOWS:
                if yy == y:
                    hurt[g] = hurt.get(g, 0.0) + h; acute[g] = acute.get(g, 0.0) + h
            # labour grievance: real-wage squeeze (prices up >15% in two years) and the slump (A-AF7)
            infl = economy.cpi(y) / economy.cpi(y - 2) - 1
            tot_y = macro.export_tot(y, WAR_TOT)
            squeeze = max(0.0, infl - 0.15) + max(0.0, 0.9 - tot_y)
            hurt["labour"] = (0.0 if y < 1910 else 0.05 + 2.0 * squeeze)
            G = society.grievance_step(sp, G, hurt)
            hz = {}
            obstructed = 0
            for g, v in sorted(G.items()):
                h = society.revolt_hazard(sp, v, LEGIT[y], acute.get(g, 0.0))
                if g == "labour":
                    h = 0.0                                     # labour handled below (strikes)
                hz[g] = h
                if h > 0 and rng_pol.random() < h:
                    ev = {"year": y, "group": g, "hazard": h}
                    if g in ("officials", "british_commerce"):
                        ev["kind"] = "obstruction"; obstructed += 1
                        if g == "british_commerce" and y == 1946:
                            PURCHASE_PRICE[1947] = 1.0              # A-AI7b: London presses; full book value for the coir works
                            ev["note"] = "coir nationalisation: compensation at full book value"
                        if g == "british_commerce" and y == 1915:
                            MINERALS_FORFEIT = 0.6              # A-AF2b: the India Office presses for a British partner
                            ev["note"] = "monazite: a British partner keeps 40%"
                    elif y >= 1900:
                        ev["kind"] = "agitation" if h < 0.15 else "riot"    # A-AD9: from 1900 elites protest, not rise
                    elif h < pk_disturbance():
                        ev["kind"] = "disturbance"
                    else:
                        ev.update(kind="rising", **fight(rng_pol, RISING))
                    events.append(ev)
            obstruct_hist.append(obstructed)
            prow.append({"year": y, **{f"G_{g}": v for g, v in G.items()}, **{f"h_{g}": v for g, v in hz.items()}})
            # ---------------------------------------------------------------- Mappila south
            tm = tm0 * 0.7 * 0.75
            for ev in unrest.year_outbreaks(up, y, rng_ur, tm):
                ev["troops"] = int(u(rng_ur, (60, 200))); out_rows.append(ev)
            if y == 1921:
                lam = KHILAFAT_LAMBDA_BRITISH * tm
                p_r = 1 - np.exp(-lam)
                happened = rng_ur.random() < p_r
                ev = {"year": 1921, "kind": "khilafat_rising", "p": p_r, "happened": bool(happened)}
                if happened:
                    scale = tm ** 0.5
                    cfg = {"rebels": {"regular": (0, 0), "irregular": (8000 * scale, 20000 * scale)},
                           "company": {"regular_european": (1500, 3000), "regular": (3000, 6000)}}
                    ev.update(fight(rng_ur, cfg))
                    ev["civilians_killed"] = int(u(rng_ur, (200, 1200)) * scale)
                    ev["months"] = int(rng_ur.integers(2, 6))
                out_rows.append(ev)
            # ---------------------------------------------------------------- labour (A-AF7, E20)
            if y >= 1922:
                union = min(1.0, union + 0.04 + (0.1 if y == 1934 else 0) + (0.1 if y == 1939 else 0))
            emp = frows[-1]["employment"] if frows else (firms_emp(fst, fp))
            hl = min(0.5, 0.12 * union * (1 + 3 * squeeze) * (emp / 3e5) ** 0.5) if y >= 1910 else 0.0   # A-AF7
            if hl > 0 and rng_lab.random() < hl:
                lev = {"year": y, "kind": "general_strike" if (hl > 0.2 and squeeze > 0.1) else "strike", "hazard": hl}
                if y == 1946 and union > 0.6 and squeeze > 0:
                    p_arm = 0.35                                 # E20: an armed workers' rising in the transition
                    if rng_lab.random() < p_arm:
                        lev["kind"] = "workers_rising"
                        cfg = {"rebels": {"regular": (0, 0), "irregular": (2000, 6000)},
                               "company": {"regular_european": (0, 0), "regular": (2000, 4000)}}
                        lev.update(fight(rng_lab, cfg))
                labour_ev.append(lev)
            # ---------------------------------------------------------------- demography
            pop_y = {k: d.total for k, d in divs.items()}
            shocks_y = real_shocks + [dict(f, value=f["value"] * (FOOD_RELIEF if y >= 1902 else 1.0)) for f in pk.food_shocks(y, anom, can)]
            for d in DIVS:
                r = migration_rate(d, y)
                if r:
                    shocks_y.append({"id": f"mig-{y}-{d}", "years": [y], "engine": "demography", "target": "net_migration",
                                     "op": "add", "value": r * pop_y[d], "kind": "sim", "divisions": [d]})
                if d in PLAGUE and PLAGUE[d][0] <= y <= PLAGUE[d][1]:
                    shocks_y.append({"id": f"plague-{y}-{d}", "years": [y], "engine": "demography", "target": "excess_mortality",
                                     "op": "add", "value": PLAGUE[d][2], "kind": "sim", "divisions": [d]})
            if y in (1943, 1944):
                shocks_y.append({"id": f"food-{y}", "years": [y], "engine": "demography", "target": "excess_mortality",
                                 "op": "add", "value": FOOD_1943 if y == 1943 else FOOD_1944, "kind": "sim"})
            dead = {}
            for e in events:
                if e["year"] == y and e.get("kind") == "rising":
                    dead["travancore"] = dead.get("travancore", 0) + 0.45 * e["rebel_cas"]
            for e in out_rows:
                if e["year"] == y:
                    if e.get("kind") == "khilafat_rising" and e.get("happened"):
                        dead["malabar"] = dead.get("malabar", 0) + e["rebel_cas"] * 0.6 + e["civilians_killed"]
                    elif "victims_killed" in e:
                        dead["malabar"] = dead.get("malabar", 0) + (e["rebels_killed"] or 0) + (e["victims_killed"] or 0)
            pp = {d: (lambda yy, d=d: phi(d, yy)) for d in divs}
            df_y = demography.project(divs, range(y, y + 1), dp, shocks_y, phi_path=pp)
            for k, n in dead.items():
                dd = divs[k]; tot = dd.total
                for g in demography.GROUPS:
                    dd.pop[g] -= n * dd.pop[g] / tot
            drows.append(df_y)
            # ---------------------------------------------------------------- society
            g = df_y.set_index("unit")[["hindu", "christian", "muslim"]].to_dict("index")
            policy = {}
            temple_year = 1925
            for d in g:
                ab = []
                for dd_ in st["in_force"]:
                    st["partial"].setdefault(dd_, {})["school_exclusion"] = 0.0
                if y == temple_year:
                    st["partial"][d]["temple_bans"] = 0.4           # state (Devaswom) temples open; private ones not
                if y == 1936:
                    ab.append("temple_bans")
                mis = interp(MISSIONS[d], y)
                pscale = cpi_s(y) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
                econ = {s: interp(ECON_INDEX[s], y) + (ECON_GAINS if s == "avarna" else 0.0) for s in ECON_INDEX}
                policy[d] = {"abolish": ab, "econ": econ, "converts": {"avarna": mis, "bonded": mis * 0.15}, "mission": mis * 0.1 * 1.3,
                             "print_reach": interp(PRINT, y) * (interp(PRINT_CANARA, y) if d == "canara" else 1.0),
                             "state_rs": interp(BUDGET, y) * pscale * sum(g[d].values()), "open": {"avarna": 1.0, "bonded": 1.0},
                             "girls": interp(GIRLS, y), "w_mult": {"muslim": 1.8} if d == "malabar" else {}}
            r_, e_ = pk.society_year(sp, st, y, g, policy, rng_soc)
            for d in st["partial"]:
                st["partial"][d] = {k: v for k, v in st["partial"][d].items() if k in st["in_force"][d]}
            srows += r_; sev += e_
            tot_pop = sum(sum(v.values()) for v in g.values())
            lit_K = sum(rr["lit_total"] * sum(g[rr["division"]].values()) for rr in r_) / tot_pop
            # ---------------------------------------------------------------- macro
            if mst is None:
                mst = macro.init_state(1888, tot_pop, lit_K, 1.0, mp)
            obs_share = np.mean(obstruct_hist[-5:]) if obstruct_hist else 0.0
            M = interp(M_PLAN, y) * (1 - 0.3 * min(1.0, obs_share * 2))
            E = min(1.0, mw_online(y) * 1e6 / (tot_pop * 5.0))
            costs, capex, fpol = programme(y)
            for k_, v_ in capex.items():                     # state capital also enters the firms' ledger (real lakh)
                if k_ in SOE_SECTOR:
                    fpol["state_inv"][SOE_SECTOR[k_]] = fpol["state_inv"].get(SOE_SECTOR[k_], 0.0) + v_ * real_factor(y) / 1e5
            if frows:   # review fix: all modern investment (private, state enterprises' new and pro-rata) plus public works
                mi = frows[-1]["invest_share"] + (0.01 * erows[-1]["revenue_rs"] + 160000 + erows[-1]["public_works_extra_rs"]) / erows[-1]["gdp_nom_rs"]
            else:
                mi = 0.005
            mr = macro.step(mst, mp, tot_pop, lit_K, M, E, mi, tot_y)
            ni_india = macro.nominal_ni_per_head_india(y, mp)
            gdp_nom = mr["R"] * ni_india * tot_pop
            gdp_fisc = gdp_nom * cpi_s(y) / economy.cpi_rel(y)        # A-F6: taxes follow the 5-year price level
            gdp_real_lakh = gdp_nom * real_factor(y) / 1e5
            mr.update({"M": M, "E": E, "mw": mw_online(y), "lit": lit_K, "gdp_nom_rs": gdp_nom, "ni_head_rs": gdp_nom / tot_pop,
                       "ni_head_india_rs": ni_india, "tot": tot_y, "pop": tot_pop})
            mrows.append(mr)
            # ---------------------------------------------------------------- firms
            fr = firms.step(fst, fp, rng_f, y, fpol, lit_K, gdp_real_lakh, tot_y)
            fr["gdp_real"] = gdp_real_lakh
            frows.append(fr)
            price = PURCHASE_PRICE.get(y, 0.0)                # A-FV8: what the state pays for holdings it takes over
            if fr["seized_to_state"] > 0 and price > 0:
                cost = price * fr["seized_to_state"] * 1e5 / real_factor(y)
                key = "kiri" if y < 1946 else "nationalised"
                capex["purchases"] = capex.get("purchases", 0.0) + cost
                soe_K[key] = soe_K.get(key, 0.0) + cost
            rescue_cost = 0.0
            if fr["panic"] and fst["panics"][-1]["to_state"] > 0:      # A-FI6b: KIRI pays half the book value of the rescued holdings
                rescue_cost = 0.5 * fst["panics"][-1]["to_state"] * 1e5 / real_factor(y)
                capex["kiri"] = capex.get("kiri", 0.0) + rescue_cost
            # ---------------------------------------------------------------- fiscal v2
            if tau_e is None:
                tau_e = (1 - LAND_SHARE_1887) * REV_1887 / gdp_fisc
            if y < SETTLEMENT[0]:
                land_rev = LAND_SHARE_1887 * REV_1887 * (tot_pop / pop0) * (cpi_s(y) / cpi_s(1887))
            elif y == SETTLEMENT[0]:
                land_rev = land_rev * (1 + SETTLEMENT[1])
            else:
                land_rev *= (1 + LAND_AREA_GROWTH)
            rice = min(1.0, economy.rice_output_index(anom[y]))
            if gdp0 is None:
                gdp0 = gdp_fisc
            elastic = tau_e * gdp0 * (gdp_fisc / gdp0) ** BUOYANCY * (1 + (EXCISE_REFORM[1] if y >= EXCISE_REFORM[0] else 0.0))
            extra_tax = (INCOME_TAX[1] * gdp_fisc if y >= INCOME_TAX[0] else 0.0) + (SALES_TAX[1] * gdp_fisc if y >= SALES_TAX[0] else 0.0)
            for k, v in capex.items():
                soe_K[k] = soe_K.get(k, 0.0) + v
            sale = 0.0
            if y == 1906:                                   # A-AE3: 75% of the factories sold at 60% of book value
                sale = 0.75 * soe_K.get("factories", 0.0) * 0.6
                soe_K["factories"] = 0.25 * soe_K.get("factories", 0.0)
            soe_profit = sum(interp(SOE_RETURN[k], y) * K for k, K in soe_K.items() if k in SOE_RETURN and k != "minerals")
            soe_profit += interp(SOE_RETURN["minerals"], y) * fst["K"]["minerals"]["state"] * 1e5 / real_factor(y) if y >= 1910 else 0.0
            revenue = land_rev * rice + elastic + extra_tax
            ordinary = ORD_1887 * (tot_pop / pop0) * (cpi_s(y) / cpi_s(1887))
            pscale = cpi_s(y) / economy.cpi_rel_smooth(1817, CPI_WINDOW)
            schools = interp(BUDGET, y) * pscale * tot_pop
            inst = INST_1887 * (cpi_s(y) / cpi_s(1887)) - 4.95e5 + sum(costs.values())
            rate = interp(RATE, y)
            interest = rate * debt
            works = 0.01 * revenue + 160000
            surplus = revenue + soe_profit + sale + PERIYAR_RENT - ordinary - schools - inst - works - interest - SUB_FIXED
            capex_total = sum(capex.values())
            # capital outlays: from the surplus if positive, the rest borrowed (A-FV7); deficits drawn from the reserve
            # above a floor of half a year's ordinary costs, then borrowed
            from_surplus = min(max(surplus, 0.0), capex_total)
            borrow = capex_total - from_surplus
            surplus -= from_surplus
            floor = 0.2 * revenue                            # A-FV7: the reserve may fall to a fifth of a year's revenue
            if surplus < 0 and reserve + surplus < floor:
                need = floor - (reserve + surplus)
                borrow += need; surplus += need
            debt += borrow
            revs.append(revenue)
            reserve, works_extra = pk.capped_reserve(reserve, surplus, revs)
            erows.append({"year": y, "revenue_rs": revenue, "land_rs": land_rev * rice, "elastic_rs": elastic, "new_taxes_rs": extra_tax,
                          "soe_profit_rs": soe_profit, "ordinary_rs": ordinary, "schools_rs": schools, "institutions_rs": inst,
                          "interest_rs": interest, "subsidy_rs": SUB_FIXED, "capex_rs": capex_total, "borrowed_rs": borrow,
                          "debt_rs": debt, "reserve_rs": reserve, "public_works_extra_rs": works_extra, "surplus_rs": surplus,
                          "gdp_nom_rs": gdp_nom, "revenue_gdp": revenue / gdp_nom, "soe_K_rs": sum(soe_K.values()),
                          **{f"soe_{k}_rs": v for k, v in soe_K.items()}})
            # ---------------------------------------------------------------- elections
            if y in ELECTIONS:
                cfg = ELECTIONS[y]
                last_soc = {rr["division"]: rr for rr in r_}
                lit_s = {}
                for s_ in elections.STRATA:
                    lit_s[(s_, "m")] = float(np.mean([st["lit"][d][f"{s_}|m"] for d in DIVS]))
                    lit_s[(s_, "f")] = float(np.mean([st["lit"][d][f"{s_}|f"] for d in DIVS]))
                q = elections.qualify(cfg["rule"], lit_s, ni_india * mr["R"])
                pop_str = {d: {s_: v * sum(g[d].values()) for s_, v in pk.shares(g[d], d).items()} for d in DIVS}
                el = elections.electorate(pop_str, q)
                tot_el = sum(sum(v.values()) for v in el.values())
                adults = elections.ADULT_SHARE * tot_pop
                seats = alloc_seats(cfg["seats"], {d: sum(el[d].values()) for d in DIVS}, {d: sum(g[d].values()) for d in DIVS}, y)
                ident = float(np.mean([st["identity"][d] for d in ("travancore", "cochin", "malabar")]))
                party_era = "kerala_state_congress" in parties_founded
                if not party_era:
                    res = elections.bloc_election(rng_el, el, seats, reform_prop(y))
                    mode = "bloc"
                else:
                    S_ = float(np.mean([rr["salience"] for rr in r_]))
                    breadth = min(1.0, tot_el / adults)
                    V = vote_matrix(y, parties_founded, union, ident, squeeze, S_, breadth)
                    res = elections.party_election(rng_el, el, seats, V, turnout={s_: 0.6 if y < 1946 else 0.72 for s_ in elections.STRATA})
                    mode = "party"
                res.pop("members", None)
                elections_out.append({"year": y, "mode": mode, "electorate": tot_el, "electorate_share_adults": tot_el / adults,
                                      "electorate_by_stratum": {s_: sum(el[d][s_] for d in DIVS) for s_ in elections.STRATA},
                                      "seats_by_division": seats, "rule": cfg["rule"], **res})
            # party foundings (E17, E19)
            if "kerala_state_congress" not in parties_founded and elections_out:
                ident = float(np.mean([st["identity"][d] for d in ("travancore", "cochin", "malabar")]))
                if rng_el.random() < congress_hazard(y, elections_out[-1]["electorate_share_adults"], ident):
                    parties_founded["kerala_state_congress"] = y
            if y == 1934 and "kerala_state_congress" in parties_founded:
                parties_founded["socialist_wing"] = 1934
            if y == 1939 and "socialist_wing" in parties_founded:
                parties_founded["communist_party"] = 1939
            if y == 1946 and leader is None:                     # A-AI9: who leads the first ministry (largest party's leader)
                el46 = elections_out[-1]
                big = max(el46["seats"], key=el46["seats"].get)
                cands = LEADERS.get(big, [(big, 1.0)])
                w = np.array([c[1] for c in cands]); leader = cands[int(rng_el.choice(len(cands), p=w / w.sum()))][0]
                parties_founded["first_prime_minister"] = {"party": big, "leader": leader, "seats": el46["seats"][big]}
            if y == 1937 and "muslim_league" not in parties_founded:
                parties_founded["muslim_league"] = 1937          # the Malabar Muslim League (real 1937, India rule)
        # ================================================================== save the decade's runs
        save_decade(per, a, years, cl, prow, events, out_rows, drows, divs, srows, sev, st, mrows, frows, fst, erows,
                    elections_out, labour_ev, parties_founded, b)
    print("parties:", parties_founded)


# A-AI9: Kerala State Congress leaders in 1946 and draw weights (seniority, the Travancore division's weight in the party,
# community balance). Real people; their offices here are simulated (P-2)
LEADERS = {"kerala_state_congress": [("Pattom A. Thanu Pillai", 0.28), ("T. M. Varghese", 0.18), ("C. Kesavan", 0.16),
                                     ("K. P. Kesava Menon", 0.14), ("K. Kelappan", 0.10), ("A. J. John", 0.08),
                                     ("Panampilly Govinda Menon", 0.06)]}


def pk_disturbance():
    return 0.03


def firms_emp(fst, fp):
    return sum(sum(fst["K"][s].values()) * fp["sectors"][s]["labour"] for s in fst["K"])


# A-AI5: wartime food crisis. Real Travancore lost about 1.5% of its people in 1943 (90,000 of 6 M, parish-record estimate)
# with late action; Cochin's early procurement and rationing did better (unquantified). Kerala takes the Cochin course
# early (D, 1942) and has its reserve to buy grain: excess mortality 0.3% in 1943 and 0.1% in 1944 (70% and 30% cuts)
FOOD_1943 = 0.003
FOOD_1944 = 0.001


def alloc_seats(n, electorate, pop, y):
    """Seats by division: in proportion to population (A-EL9)."""
    tot = sum(pop.values())
    raw = {d: n * v / tot for d, v in pop.items()}
    out = {d: int(np.floor(v)) for d, v in raw.items()}
    for d in sorted(raw, key=lambda d: -(raw[d] - out[d]))[: n - sum(out.values())]:
        out[d] += 1
    return out


def vote_matrix(y, founded, union, identity, squeeze, salience, breadth=1.0):
    """A-EL10: party shares by community (assumption-based). Parties: the Kerala State Congress (liberal-nationalist,
    responsible government; its socialist wing 1934-39 inside it), the Loyalist party (the Dewan's party: landholders,
    planters and merchants of every community, stronger the narrower the franchise, x1.3 in 1937-45), community lists (NSS-, SNDP-, Christian- and Sangham-backed candidates), the Muslim League
    (Malabar, from 1937), the Communist Party of Kerala (from 1939), and unaligned notables (0.05 + 0.7 exp(-age/12)).
    Congress's share grows with its organisation (0.35 + 0.05 a year since founding, to 1). Community lists weigh more where caste salience is
    high (x (0.5 + 1.5 S)); pan-Kerala identity above 0.5 raises Congress; organised labour and the cost of living raise
    the left."""
    lab = 0.05 + 0.25 * union + 0.5 * squeeze
    com = "communist_party" in founded
    league = "muslim_league" in founded
    f = founded["kerala_state_congress"]
    org = min(1.0, 0.35 + 0.05 * (y - f))                # the party's organisation builds over about 13 years
    ks = (0.30 + 0.25 * max(0.0, identity - 0.5) + (0.08 if y >= 1946 else 0.0)) * org
    notables = 0.05 + 0.7 * np.exp(-(y - f) / 12)          # unaligned local notables, strongest on the property franchise
    cm = 0.5 + 1.5 * salience
    prop = 0.6 + 0.8 * (1 - breadth)                       # the propertied lean to the Dewan's party; most on a narrow franchise
    loy = 1.0 + (0.3 if 1937 <= y <= 1945 else 0.0)         # patronage under C. P. Ramaswami Iyer's administration
    base = {"savarna": (ks, 0.40 * prop * loy, 0.15, 0.0, 0.3), "avarna": (ks, 0.12 * prop * loy, 0.40, 0.0, 1.2),
            "bonded": (ks * 0.8, 0.06 * prop * loy, 0.25, 0.0, 1.6), "christian": (ks, 0.28 * prop * loy, 0.40, 0.0, 0.4),
            "muslim": (ks * 0.5, 0.18 * prop * loy, 0.10 if league else 0.40, 0.60 if league else 0.0, 0.4)}
    V = {}
    for s, (k, lo, c, lg, lw) in base.items():
        left = lab * lw
        r = {"kerala_state_congress": k + (0.0 if com else left), "loyalist": lo, "community_lists": c * cm,
             "independents": notables}
        if league:
            r["muslim_league"] = lg
        if com:
            r["communist_party"] = left
        t = sum(r.values())
        V[s] = {p: v / t for p, v in r.items()}
    return V


def save_decade(per, a, years, cl, prow, events, out_rows, drows, divs, srows, sev, st, mrows, frows, fst, erows,
                elections_out, labour_ev, founded, b):
    with Run("pol", per, a + 2, inputs={"legit": {y: LEGIT[y] for y in years}, "new_blows": NEW_BLOWS, "era_rule": "A-AD9"},
             overwrite=True) as run:
        run.save_table("grievance", pd.DataFrame(prow)); run.save_json("events", events)
        run.summary = "events: " + (", ".join(f"{e['year']} {e['group']} {e['kind']} (h={e['hazard']:.3f})" for e in events) or "none")
        print(run.summary)
    with Run("unrest", per, a + 1, inputs={"khilafat_lambda_british": KHILAFAT_LAMBDA_BRITISH}, overwrite=True) as run:
        run.save_json("outbreaks", {"events": out_rows})
        run.summary = "outbreaks: " + (", ".join(f"{e['year']} {e.get('kind', 'outbreak')}" + ("" if e.get("kind") != "khilafat_rising" else
                                                          f" (p={e['p']:.2f}, {'happened' if e['happened'] else 'did not happen'})") for e in out_rows) or "none")
        print(run.summary)
    df = pd.concat(drows)
    with Run("demog", per, a, inputs={"phi_slope": PHI_SLOPE, "phi_north": PHI_NORTH, "plague": PLAGUE, "food_1943": FOOD_1943,
                                      "food_1944": FOOD_1944},
             shocks=["influenza-1918", "india-mortality-divide-1921"], overwrite=True) as run:
        run.save_table("flows", df)
        run.save_json(f"jan{b + 1}", {k: d.total for k, d in divs.items()})
        run.save_json(f"jan{b + 1}_groups", {k: d.pop for k, d in divs.items()})
        run.summary = f"Jan {b + 1}: " + ", ".join(f"{k} {d.total / 1e6:.3f}M" for k, d in divs.items())
        print(run.summary)
    sdf = pd.DataFrame(srows)
    with Run("soc", per, a, inputs={"budget": BUDGET, "girls": GIRLS, "print": PRINT, "missions": MISSIONS, "econ": ECON_INDEX},
             overwrite=True) as run:
        run.save_table("society", sdf); run.save_json("events", sev)
        pk.save_state(run.dir / f"state_jan{b + 1}.json", st)
        last = sdf[sdf.year == years[-1]].set_index("division")
        run.summary = (f"{years[-1]} literacy (M/F): " + ", ".join(f"{d} {last.loc[d, 'lit_male']:.1%}/{last.loc[d, 'lit_female']:.1%}" for d in last.index)
                       + f"; disabilities {last.disabilities.round(2).to_dict()}; identity {last.identity.round(3).to_dict()}; caste agitations {len(sev)}")
        print(run.summary)
    mdf = pd.DataFrame(mrows)
    with Run("macro", per, a, inputs={"params": macro.MacroParams().__dict__, "m_plan": M_PLAN, "war_tot": WAR_TOT}, overwrite=True) as run:
        run.save_table("macro", mdf)
        r = mdf.iloc[-1]
        run.summary = (f"{years[-1]}: R {r.R:.3f} (Kerala/India GDP per head), Kerala {r.gdppc_K:.0f} vs India {r.gdppc_I:.0f} (2011 $); "
                       f"income per head Rs {r.ni_head_rs:.0f} (India Rs {r.ni_head_india_rs:.0f}); M {r.M:.2f}; power {r.mw:.1f} MW")
        print(run.summary)
    fdf = pd.DataFrame(frows)
    with Run("firms", per, a, inputs={"params": "params/firms.yaml"}, overwrite=True) as run:
        run.save_table("firms", fdf)
        run.save_json("groups_top", firms.top_groups(fst, 15))
        run.save_json("sectors", {s: {o: round(v, 2) for o, v in k.items()} for s, k in fst["K"].items()})
        run.save_json("panics", fst["panics"])
        r = fdf.iloc[-1]
        run.summary = (f"{years[-1]}: modern capital {r.modern_K:.0f} lakh (1913 Rs), state share {r.state_share:.1%}, Kerala-owned "
                       f"{r.K_kerala / r.modern_K:.1%}, European {r.K_eur / r.modern_K:.1%}; employment {r.employment:,.0f}; groups {r.n_groups}; "
                       f"panics so far {len(fst['panics'])}")
        print(run.summary)
    edf = pd.DataFrame(erows)
    with Run("econ", per, a, inputs={"fiscal": "v2", "settlement": SETTLEMENT, "income_tax": INCOME_TAX, "sales_tax": SALES_TAX,
                                     "soe_return": SOE_RETURN, "rate": RATE}, overwrite=True) as run:
        run.save_table("fiscal", edf)
        r = edf.iloc[-1]
        run.summary = (f"{years[-1]}: revenue Rs {r.revenue_rs / 1e5:.0f} lakh ({r.revenue_gdp:.1%} of GDP), schools Rs {r.schools_rs / 1e5:.0f} lakh, "
                       f"state-enterprise profit Rs {r.soe_profit_rs / 1e5:.1f} lakh, debt Rs {r.debt_rs / 1e5:.0f} lakh, reserve Rs {r.reserve_rs / 1e5:.0f} lakh")
        print(run.summary)
    with Run("elec", per, a + 5, inputs={"elections": {y: ELECTIONS[y] for y in years if y in ELECTIONS}}, overwrite=True) as run:
        run.save_json("elections", elections_out)
        run.save_json("labour", labour_ev)
        run.save_json("parties_founded", founded)
        run.summary = "; ".join(f"{e['year']} ({e['mode']}, electorate {e['electorate_share_adults']:.1%} of adults): "
                                + (", ".join(f"{k} {v}" for k, v in (e.get("by_community") or e.get("seats_by_party", {})).items()) if e["mode"] == "bloc"
                                   else ", ".join(f"{k} {v}" for k, v in e["seats"].items() if isinstance(v, int)))
                                for e in elections_out) or "no election"
        print(run.summary)
        if labour_ev:
            print("labour:", ", ".join(f"{e['year']} {e['kind']}" for e in labour_ev))


if __name__ == "__main__":
    main("--canon" in sys.argv)
