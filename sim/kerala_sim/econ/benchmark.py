"""The 1948 benchmark (packet E0-5): the engine's initial state, balanced to the approved 1947-48 canon (DESIGN section 1,
v1 section 7). Canon totals are read from the approved runs; new detail comes from real data and the logged assumptions
in ``params/econ_benchmark_1948.yaml`` (A-EC7 to A-EC12). Nothing here changes a canon number.

Canon anchors: GDP Y = Rs 464.2 crore (budget_1124, A-MA8b rescale); the ME 1124 budget heads; population by division
(mid-1948 = mean of 1 Jan 1948 and 1 Jan 1949) and by community; 548,000 modern workers by sector (firms run);
investment share 0.0823 (macro run); 1948 rice imports (month run).

Sectors (A-EC7 to A-EC10):   gva_s = Y * share_s,  share_s from real Kerala 1950-51 state income, with
    agriculture -> rice_food / plantations / coconut by 1961 crop values at 1960 world prices (A-EC9);
    factory -> sectors by canon modern factory employment; small enterprises -> coir / other traditional (A-EC10);
    banking, real estate and utilities carved out at their 1960-61 ratios (A-EC8).
Regions (A-EC4, A-EC13):     gva_rs = gva_s * pop_r * I_rs / sum_r(pop_r * I_rs),  I_rs = population-weighted mean of the
    2022-23 district intensity over the region's taluks.
SAM-lite (A-EC12): institutions H, F (private producers, state enterprises consolidated until E1-5), SE, B, G, W.
    Real flows are posted; each institution's surplus is then deposited with (or borrowed from) B, so
    net_lending_i = receipts_i - outlays_i before B, and B balances because sum_i net_lending_i = 0.
    Expenditure: C = Y + T_ind - Gc - I - CA (household consumption is the residual; household saving is derived).
"""
from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np
import pandas as pd
import yaml

from ..paths import MANUAL, RUNS, SIM
from . import accounts, regions
from .state import COMMUNITIES, INSTITUTIONS, QUINTILES, SECTORS, Dims, EconState

PARAMS = SIM / "params" / "econ_benchmark_1948.yaml"
BUDGET = RUNS / "month-1947-1948-s1948" / "budget_1124.json"
MONTH_IND = RUNS / "month-1947-1948-s1948" / "indicators.csv"
KICKOFF = RUNS / "kickoff-1948-preview-s1948" / "kickoff.json"
DEMOG = RUNS / "demog-1938-1947-s1938"
FIRMS = RUNS / "firms-1938-1947-s1938" / "sectors.json"
FIRMS_P = SIM / "params" / "firms.yaml"
DIVS = ("travancore", "cochin", "malabar", "canara")
# canon firms sectors -> engine sectors (factory part; estates, railways, harbour, power and finance are not factory)
FACTORY = {"coir": "coconut_coir", "cashew": "cashew", "tiles": "other_traditional", "textiles": "other_traditional",
           "food_oil": "modern_mfg", "minerals": "forestry_mining", "paper_wood": "modern_mfg",
           "engineering": "modern_mfg", "chemicals_metals": "modern_mfg"}
H, F, SE, B, G, W = range(6)


def _p() -> dict:
    return yaml.safe_load(PARAMS.read_text(encoding="utf-8"))


def canon() -> dict:
    """The approved figures the benchmark is pinned to."""
    bud = json.loads(BUDGET.read_text(encoding="utf-8"))
    k = json.loads(KICKOFF.read_text(encoding="utf-8"))
    jan48 = json.loads((DEMOG / "jan1948.json").read_text(encoding="utf-8"))
    pop = {d: 0.5 * (jan48[d] + k["demography"]["jan1949"][d]) for d in DIVS}
    fl = pd.read_csv(DEMOG / "flows.csv")
    fl = fl[fl.year == fl.year.max()].set_index("unit")
    comm = {d: fl.loc[d, ["hindu", "christian", "muslim"]].to_numpy(float) / fl.loc[d, "total"] for d in DIVS}
    st = json.loads(FIRMS.read_text(encoding="utf-8"))
    lab = yaml.safe_load(FIRMS_P.read_text(encoding="utf-8"))["sectors"]
    emp = {s: sum(v.values()) * lab[s]["labour"] for s, v in st.items()}
    ind = pd.read_csv(MONTH_IND)
    rice_t = ind[ind.period.str.startswith("1948")].rice_imports_t.sum()
    return {"Y": bud["gdp_crore_rescaled"], "budget": bud, "pop": pop, "community": comm, "modern_emp": emp,
            "invest_share": k["macro"]["1947"]["invest_share"], "rice_imports_t": float(rice_t),
            "income_per_head": bud["income_per_head_rs_rescaled"]}


def crop_split(p: dict) -> dict:
    """Agriculture (crops) shares by engine sector from 1961 output at 1960 world prices (A-EC9)."""
    co = p["coconut_oil"]
    val, area = {}, {}
    for crop, (grp, ha, q, unit, price) in p["crops_1961"].items():
        if crop == "coconut":
            price_v = q * 1e6 / co["nuts_per_t_copra"] * co["oil_per_t_copra"] * co["price_usd_t"]
            val[crop] = (grp, price_v)
        elif price is not None:
            val[crop] = (grp, q * price)
        area[crop] = (grp, ha)
    per_ha = {}
    for grp in {g for g, _ in area.values()}:
        priced = [c for c in val if area[c][0] == grp]
        per_ha[grp] = sum(val[c][1] for c in priced) / sum(area[c][1] for c in priced)
    for crop, (grp, ha) in area.items():
        if crop not in val:
            val[crop] = (grp, ha * per_ha[grp])
    tot = sum(v for _, v in val.values())
    out: dict = {}
    for grp, v in val.values():
        out[grp] = out.get(grp, 0.0) + v / tot
    return out


def sector_shares(p: dict, c: dict) -> np.ndarray:
    si, sp = p["state_income_1950_51"], p["split_1960_61"]
    r = lambda k: sp[k][0] / sp[k][1]          # noqa: E731
    v = dict.fromkeys(SECTORS, 0.0)
    for grp, sh in crop_split(p).items():
        v[grp] += si["agriculture"] * sh
    v["rice_food"] += si["animal_husbandry"]                      # livestock sits with food farming (A-EC7)
    v["forestry_mining"] += si["forestry"] + si["mining"]
    v["fisheries"] += si["fishery"]
    ind = si["factory"] + si["small_enterprises"]
    util = ind * r("utilities_of_industry")
    v["construction_utilities"] += si["construction"] + util
    fac = si["factory"] * (1 - util / ind)
    emp = {k: c["modern_emp"][k] for k in FACTORY}
    for k, e in emp.items():
        v[FACTORY[k]] += fac * e / sum(emp.values())
    small = si["small_enterprises"] * (1 - util / ind)
    v["coconut_coir"] += small * p["small_enterprises_coir_share"]
    v["other_traditional"] += small * (1 - p["small_enterprises_coir_share"])
    bank = si["commerce_transport"] * r("banking_of_commerce")
    re_ = si["other_services"] * r("realestate_of_services")
    v["trade_transport_tourism"] += si["commerce_transport"] - bank
    v["finance_realestate"] += bank + re_
    v["public_admin_edu_health"] += si["other_services"] - re_
    x = np.array([v[s] for s in SECTORS])
    return x / x.sum()


def regional_gva(gva: np.ndarray, pop: dict, rm: regions.RegionMap) -> np.ndarray:
    """(R, S): national sector GVA split by canon population x 2022-23 sector intensity (A-EC4, A-EC13)."""
    I = regions.district_intensity()
    t = rm.taluks[rm.taluks.division != "islands"]
    out = np.zeros((len(DIVS), len(SECTORS)))
    for j, s in enumerate(SECTORS):
        inten = t.district.map(I[regions.CATEGORY[s]]).fillna(1.0)
        for r, d in enumerate(DIVS):
            k = (t.region == r).to_numpy()
            out[r, j] = pop[d] * np.average(inten[k], weights=t["pop"][k])
    return out / out.sum(axis=0) * gva


def employment(p: dict, c: dict, gva_sh: np.ndarray) -> np.ndarray:
    """National workers by sector, thousand (A-EC11)."""
    cs, si = p["census_1961"], p["state_income_1950_51"]
    N = sum(c["pop"].values()) * cs["worker_share_of_population"] / 1e3
    e = dict.fromkeys(SECTORS, 0.0)
    farm = {k: gva_sh[SECTORS.index(k)] for k in ("rice_food", "plantations", "coconut_coir")}
    farm["coconut_coir"] = si["agriculture"] * crop_split(p)["coconut_coir"] / sum(si.values())  # nuts, not coir
    for k, v in farm.items():
        e[k] += N * cs["cultivators_and_ag_labourers"] / 100 * v / sum(farm.values())
    est = (c["modern_emp"]["plantations"] + c["modern_emp"]["rubber"]) / 1e3
    e["plantations"] += est
    rest = N * cs["other_primary"] / 100 - est
    other = {"fisheries": si["fishery"], "forestry_mining": si["forestry"] + si["mining"],
             "rice_food": si["animal_husbandry"]}
    for k, v in other.items():
        e[k] += rest * v / sum(other.values())
    hh = N * cs["household_industry"] / 100
    e["coconut_coir"] += hh * p["small_enterprises_coir_share"]
    e["other_traditional"] += hh * (1 - p["small_enterprises_coir_share"])
    mf = N * cs["manufacturing_non_household"] / 100
    emp = {k: c["modern_emp"][k] for k in FACTORY}
    for k, v in emp.items():
        e[FACTORY[k]] += mf * v / sum(emp.values())
    e["construction_utilities"] += N * cs["construction"] / 100
    e["trade_transport_tourism"] += N * (cs["trade"] + cs["transport"]) / 100
    e["public_admin_edu_health"] += N * cs["other_services"] / 100
    return np.array([e[s] for s in SECTORS])


@dataclass
class Benchmark:
    state: EconState
    canon: dict
    flows: list            # (receiver, payer, Rs crore, label)
    shares: np.ndarray
    emp_nat: np.ndarray


def build(n_regions: int = 5) -> Benchmark:
    p, c = _p(), canon()
    acc = p["accounts"]
    Y = c["Y"]
    sh = sector_shares(p, c)
    gva_nat = Y * sh
    rm = regions.build(1948, n=5)
    gva_r = regional_gva(gva_nat, c["pop"], rm)
    emp_nat = employment(p, c, sh)
    pop_r = np.array([c["pop"][d] for d in DIVS])
    emp_r = np.vstack([emp_nat * gva_r[r] / np.where(gva_nat > 0, gva_nat, 1) for r in range(4)])

    # ---- SAM-lite, Rs crore (budget heads are Rs lakh)
    b = {k: {h: v / 100 for h, v in d.items()} for k, d in c["budget"].items() if isinstance(d, dict)}
    rev, exp, cap = b["revenue"], b["expenditure"], b["capital"]
    new = rev["income and sales taxes"]
    T_ind = rev["customs, excise and stamps"] + new * acc["sales_tax_share_of_new_taxes"]
    T_dir = rev["land revenue"] + new * (1 - acc["sales_tax_share_of_new_taxes"])
    interest, fsvc = exp["interest"], exp["foreign service, dues, Reserve Bank (5 missions)"]
    Gc = sum(exp.values()) - interest - fsvc                      # government consumption (A-EC12)
    g_wages = Gc * acc["govt_wage_share"]
    rail, alwaye = cap["railway purchase (1st of 10 instalments)"], cap["Alwaye thorium and rare-earths plant"]
    I = c["invest_share"] * Y                                     # gross investment in GDP
    I_F = I - alwaye                                              # private and state-enterprise (consolidated in F)
    M = c["rice_imports_t"] * acc["rice_import_cost_rs_t"] / 1e7
    CA = acc["current_account_gdp"] * Y
    X = M + fsvc - rev["Periyar lease"] + CA                      # exports close the current account (pending E1-3)
    C = Y + T_ind - Gc - I - X + M                                # GDP(mp) = C + Gc + I + X - M (foreign service is in both G and M)
    f_va = Y - g_wages
    rp = acc["retained_profit_share"] * f_va
    soe = rev["state enterprises"]
    flows = [
        (F, H, C, "household consumption"), (G, H, T_dir, "land revenue, income tax"),
        (H, F, f_va - rp, "factor income from private producers"), (G, F, T_ind, "customs, excise, stamps, sales tax"),
        (G, F, soe, "state-enterprise returns (SE consolidated in F until E1-5)"),
        (W, F, M, "rice imports (canon tonnage x A-FB4 cost)"), (F, W, X, "exports (unallocated until E1-3)"),
        (H, G, g_wages, "government wages"), (F, G, Gc - g_wages, "government purchases"),
        (B, G, interest, "interest on the public debt"), (H, B, interest, "interest passed to households"),
        (W, G, fsvc, "foreign service and dues"), (G, W, rev["Periyar lease"], "Periyar lease from Madras"),
        (W, G, rail, "railway purchase, 1st instalment (existing asset, capital account)"),
        (F, G, alwaye, "Alwaye plant (capital)"),
    ]
    sam = np.zeros((6, 6))
    for i, j, v, _ in flows:
        sam[i, j] += v
    nl = sam.sum(axis=1) - sam.sum(axis=0)                        # net lending = receipts - outlays before B
    for i in (H, F, SE, G, W):
        if nl[i] > 0:
            sam[B, i] += nl[i]                                    # surplus deposited with the banking system
        else:
            sam[i, B] += -nl[i]                                   # deficit borrowed from it
    inv = np.zeros(6)
    inv[F], inv[G], inv[W] = I_F, alwaye + rail, -rail            # the railway changes hands; GDP investment = I
    saving = nl + inv
    saving[B] = nl[B] = 0.0

    D = Dims(D=1, R=5)
    s = EconState.zeros(1948, D, source="benchmark-1948 (E0-5)", islands=False)
    g = np.zeros((5, len(SECTORS)))
    g[:4] = gva_r[:4]
    s["gva"], s["gva_nat"] = g[None], gva_nat[None]
    e = np.zeros((5, len(SECTORS)))
    e[:4] = emp_r
    s["employment"] = e[None]
    s["tfp"], s["price"] = np.ones((1, 5, len(SECTORS))), np.ones((1, len(SECTORS)))
    pop = np.zeros((5, QUINTILES * len(COMMUNITIES)))             # cell h = quintile * 3 + community
    for r, d in enumerate(DIVS):
        pop[r] = np.tile(c["community"][d], QUINTILES) * pop_r[r] / 1e3 / QUINTILES
    s["population"] = pop[None]
    s["sam"], s["saving"], s["investment"] = sam[None], saving[None], inv[None]
    s.meta.update({"C": C, "I": I, "Gc": Gc, "T_ind": T_ind, "X": X, "M": M, "CA": CA,
                   "net_lending": dict(zip(INSTITUTIONS, nl.round(4).tolist())), "hh_saving_rate": float(nl[H] / sam[H].sum())})
    accounts.check_all(s)
    return Benchmark(s, c, flows, sh, emp_nat)


def table(bm: Benchmark) -> str:
    """Markdown benchmark tables for the user's approval."""
    s, c = bm.state, bm.canon
    Y = c["Y"]
    gva, gr = s["gva_nat"][0], s["gva"][0]
    pop = sum(c["pop"].values())
    lines = ["| Sector | Rs crore | % of GDP | Workers ('000) | Rs per worker |", "|---|---|---|---|---|"]
    for j, sec in enumerate(SECTORS):
        w = bm.emp_nat[j]
        lines.append(f"| {sec} | {gva[j]:.1f} | {100 * gva[j] / Y:.1f} | {w:.0f} | {1e4 * gva[j] / w if w else 0:,.0f} |")
    lines.append(f"| **total** | **{gva.sum():.1f}** | 100.0 | **{bm.emp_nat.sum():.0f}** | {1e4 * Y / bm.emp_nat.sum():,.0f} |")
    lines += ["", "| Division | Population (M, mid-1948) | GDP Rs crore | Rs a head | relative to kingdom |", "|---|---|---|---|---|"]
    for r, d in enumerate(DIVS):
        ph = 1e7 * gr[r].sum() / c["pop"][d]
        lines.append(f"| {d.title()} | {c['pop'][d] / 1e6:.2f} | {gr[r].sum():.1f} | {ph:.0f} | {ph / (1e7 * Y / pop):.2f} |")
    m = s.meta
    lines += ["", "| Expenditure (Rs crore) | Value | % of GDP |", "|---|---|---|"]
    for k, v in [("household consumption", m["C"]), ("government consumption", m["Gc"]), ("investment", m["I"]),
                 ("exports", m["X"]), ("imports", -m["M"]),
                 ("indirect taxes (market prices less factor cost)", -m["T_ind"])]:
        lines.append(f"| {k} | {v:.1f} | {100 * v / Y:.1f} |")
    lines += ["", "| Net lending (Rs crore) | " + " | ".join(INSTITUTIONS) + " |", "|---" * 7 + "|",
              "| | " + " | ".join(f"{v:.2f}" for v in m["net_lending"].values()) + " |"]
    return "\n".join(lines)
