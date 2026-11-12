"""Politics engine parameters: defaults (each an explicit assumption with an A-PO id) overridden by the frozen values
in ``sim/params/politics.yaml`` (written by ``backtests/bt_politics.py``). Policy effects live in
``sim/params/politics_policies.yaml``.
"""
from __future__ import annotations

import copy

import yaml

from ..paths import SIM

COMMUNITIES = ("savarna", "avarna", "bonded", "christian", "muslim")
CLASSES = ("owner", "tenant", "labourer", "worker", "middle", "business")
AXES = ("econ", "social", "identity", "crown", "india", "bloc")
ISSUES = ("land", "wages", "prices", "jobs", "caste", "language", "religion", "corruption", "crown", "india")
DIVS = ("travancore", "cochin", "malabar", "canara")

DEFAULTS = {
    # ---------------------------------------------------------------- electorate (A-PO-E*)
    "adult_share": 0.52,              # A-PO-E1: share of population aged 21+ (v1 A-EL8); a franchise-age shock changes it
    "hindu_split": {                  # A-PO-E2: savarna / avarna split of non-SC Hindus by division (society A-S1)
        "travancore": 0.315 / (0.315 + 0.52), "cochin": 0.30 / 0.82, "malabar": 0.27 / 0.85, "canara": 0.35 / 0.80},
    "tenancy": {"travancore": 0.35, "cochin": 0.45, "malabar": 0.70, "canara": 0.55},   # A-PO-E3: tenants among cultivators, 1947
    "agri_labour_share": 0.30,        # A-PO-E4: agricultural labourers among the rural workforce (scaled by the 2011 AL index)
    "middle_of_urban": 0.35,          # A-PO-E5: white-collar share of urban adults
    "business_base": 0.04,            # A-PO-E6: traders and business: 0.04 + 0.06 x urban
    "class_affinity": {               # A-PO-E7: IPF seed: relative propensity of community c to be in class k
        "savarna":   [2.0, 1.0, 0.3, 0.7, 2.0, 1.0],
        "avarna":    [0.6, 1.2, 1.2, 1.6, 0.8, 0.8],
        "bonded":    [0.1, 0.4, 4.0, 1.0, 0.2, 0.1],
        "christian": [1.6, 0.8, 0.7, 1.0, 1.3, 1.5],
        "muslim":    [0.6, 1.4, 0.8, 0.8, 0.6, 2.0]},
    "urban_2011_to_year": {1947: 0.30, 1961: 0.35, 1981: 0.50, 2001: 0.70, 2011: 1.0, 2026: 1.25},   # A-PO-E8: urban share relative to 2011
    "kappa_seat": 60.0,               # A-PO-E9: Dirichlet concentration of a seat's mix around its taluk's (multi-seat taluks)
    # ---------------------------------------------------------------- ideology priors (A-PO-I*)
    "prior_comm": {                   # A-PO-I1: community baseline positions on AXES
        "savarna":   [-0.15, -0.20, 0.30, 0.45, 0.10, 0.20],
        "avarna":    [0.30, 0.35, 0.30, 0.05, 0.00, -0.05],
        "bonded":    [0.45, 0.45, 0.20, -0.05, 0.00, -0.10],
        "christian": [-0.10, 0.05, 0.10, 0.30, -0.05, 0.45],
        "muslim":    [0.05, -0.30, -0.25, 0.15, -0.10, 0.05]},
    "prior_class": {                  # A-PO-I2: class offsets
        "owner": [-0.35, -0.10, 0.0, 0.15, 0.0, 0.10], "tenant": [0.30, 0.05, 0.0, -0.05, 0.0, -0.05],
        "labourer": [0.50, 0.10, 0.0, -0.10, 0.0, -0.10], "worker": [0.55, 0.20, 0.10, -0.25, 0.0, -0.25],
        "middle": [0.0, 0.25, 0.15, 0.0, 0.05, 0.05], "business": [-0.40, 0.0, 0.0, 0.15, 0.05, 0.20]},
    "lit_effect": [0.0, 0.30, 0.25, -0.10, 0.0, 0.0],    # A-PO-I3: shift per unit literacy
    "spread": 0.35,                   # A-PO-I4: within-cell SD of positions (enters the logit scale)
    "salience0": [0.35, 0.20, 0.20, 0.10, 0.10, 0.05],   # A-PO-I5: baseline axis salience (normalised)
    # ---------------------------------------------------------------- vote model (A-PO-V*)
    "beta_dist": 3.0, "beta_pid": 1.2, "beta_tie": 1.0, "beta_inc": 1.6, "beta_lead": 0.5, "beta_org": 0.35,
    "beta_mov": 1.2, "beta_cand": 0.25, "beta_lang": 1.2,
    "sigma_nat": 0.12, "sigma_div": 0.10, "sigma_comm": 0.10, "sigma_seat": 0.30,   # A-PO-V2: correlated errors (utility)
    "rho_seat": 0.5,                  # A-PO-V9: share of last election's seat error that persists (local strongholds)
    "tau0": 0.2, "tau_iv": 0.30, "tau_mob": 0.8, "tau_lit": 1.2, "tau_close": 0.6,   # A-PO-V3: turnout
    "strategic_theta": 0.45, "viability": 0.12,       # A-PO-V4: FPTP desertion of non-viable candidates
    "list_signal": 0.12,                              # A-PO-V5: MMP coalition-signalling list votes to the junior partner
    "ind_utility": -1.6,                              # A-PO-V6: utility of the best local independent (notables)
    # ---------------------------------------------------------------- sentiment (A-PO-S*)
    "approval_rho": 0.75,             # A-PO-S1: yearly persistence of approval
    "approval_base": 0.52,
    # A-PO-S1b (weak, T-0090, user 2026-11-04): from this year, news `approval` effects act on approval directly (a jump that
    # decays) instead of shifting the slow target. The news part closes this share of its gap to the live news each month,
    # and fades with this half-life (months) once the news is over. Policies stay in the slow target.
    "news_direct_from": 1956, "news_rate_m": 0.6, "news_halflife_m": 4.0,
    # A-PO-S1c (weak): hazard news (params/politics_news.yaml, sizes tripled in 1950 for the slow channel) at a third on the direct path
    "news_direct_hazard_scale": 0.3333,
    "econ_growth_w": 2.5, "inflation_w": 1.5, "food_w": 1.0, "jobs_w": 1.5,   # A-PO-S2: economic voting weights
    "cost_of_ruling": 0.022,          # A-PO-S3: approval lost per year in office (calibrated, B3)
    "griev_decay": 0.25,              # A-PO-S4: grievance decay per year (society A-S9 form)
    "pid_lambda": 0.25,               # A-PO-S5: running tally weight of the last vote
    "pid_decay": 0.02,                # A-PO-S6: dealignment per year x literacy
    "hk_eps": 0.45, "hk_rate": 0.10, "cue_rate": 0.06, "media_rate": 0.05,    # A-PO-S7: opinion dynamics
    "replacement": 0.028,             # A-PO-S8: adult cohort turnover per year (~35-year political life)
    "noise": 0.02,                    # A-PO-S9: yearly idiosyncratic opinion noise
    "griev_push": 0.10,               # A-PO-S10: opinion shift per unit grievance toward the issue's direction
    "media_reach": {1947: 0.45, 1960: 0.60, 1980: 0.80, 2000: 0.92, 2020: 0.97},   # A-PO-S11: press, radio, TV, internet
    "polarisation_social_media": {2008: 0.0, 2020: 0.15},   # A-PO-S12: eps shrinks (homophily) with social media
    # ---------------------------------------------------------------- movements (A-PO-M*)
    "mov_h0": 0.6, "mov_tau": 0.25, "mov_gamma": 1.5,       # A-PO-M1: emergence hazard
    "mov_p": 0.04, "mov_q": 0.35, "mov_decay": 0.08, "mov_coopt": 0.35,   # A-PO-M2: Bass diffusion, decay, co-optation
    "mov_r0": 0.15, "mov_rg": 0.8, "mov_rrep": 0.35, "mov_runmet": 0.03, "mov_rlegit": 0.2, "mov_rtau": 2.0,   # A-PO-M3
    "mov_pull": 0.12,                 # A-PO-M4: opinion pull on members per year
    "mov_unrest_threshold": 0.05,     # A-PO-M5: support x radicalism above which unrest is proposed
    # ---------------------------------------------------------------- parties (A-PO-P*)
    "party_step": 0.06,               # A-PO-P2: max position move per year
    "party_anchor": 0.5,              # A-PO-P3: weight of activists' anchor in the Aggregator target
    "org_growth": 0.06, "org_decay": 0.03,
    "split_h0": 0.01, "split_k": 4.0, "found_h0": 0.15, "found_theta": 0.08,   # A-PO-P4
    "found_theta_regional": 0.15,   # T-0111 (A-PO-F1): from 1956 a regional movement founds a party above this support among its own people: it must grow beyond its 0.10 seed (user)
    # ---------------------------------------------------------------- government (A-PO-G*)
    # A-PO-G3 (weak, 2026-11-12): pairs that never govern together, from 1956. Congress and the communists: Cold War
    # hostility (real Kerala: Congress refused the CPI in 1957 and fought it with the PSP and the League in 1960)
    "coalition_vetoes": [["kerala_state_congress", "communist_party"]], "coalition_vetoes_from": 1956,
    "fall_h0": 0.03, "fall_margin": 2.0, "fall_range": 1.5, "fall_approval": 2.0, "fall_unrest": 3.0,   # A-PO-G1
    "term_years": 5,                  # A-PO-G5: Assembly term; read from state/registries/offices.yaml when present
    "byelection_rate": 0.012,         # A-PO-G6: vacancies per seat per year (deaths, resignations)
    # ---------------------------------------------------------------- polls (A-PO-L*)
    "poll_n": 2000, "poll_house_sd": 0.015, "poll_from": None,   # first year of opinion polling (canon)
    # ---------------------------------------------------------------- Monte Carlo
    "mc_draws": 1000,
}


def load() -> dict:
    p = copy.deepcopy(DEFAULTS)
    f = SIM / "params" / "politics.yaml"
    if f.exists():
        doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        p.update(doc.get("values", {}))
    reg = SIM.parent / "state" / "registries" / "offices.yaml"       # the calendar registry owns the term length
    if reg.exists():
        a = ((yaml.safe_load(reg.read_text(encoding="utf-8")) or {}).get("legislature") or {}).get("assembly") or {}
        if a.get("term_years"):
            p["term_years"] = int(a["term_years"])
    return p


def load_policies() -> dict:
    f = SIM / "params" / "politics_policies.yaml"
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}) if f.exists() else {}


def interp(table: dict, year: float) -> float:
    table = {float(k): v for k, v in table.items()}      # keys may come back from JSON as strings
    ks = sorted(table)
    if year <= ks[0]:
        return table[ks[0]]
    if year >= ks[-1]:
        return table[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= year <= b:
            return table[a] + (table[b] - table[a]) * (year - a) / (b - a)
    return table[ks[-1]]


_C = None


def c_params() -> dict:
    """The T-0089 (1955 builds) politics constants, sim/params/politics_1955.yaml (A-PO-C1..C5, G3). Cached."""
    global _C
    if _C is None:
        _C = yaml.safe_load((SIM / "params" / "politics_1955.yaml").read_text(encoding="utf-8"))
    return _C
