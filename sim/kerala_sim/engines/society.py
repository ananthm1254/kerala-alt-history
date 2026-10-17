"""Society engine (v1, 2026-10-17): schooling and literacy, reform politics, caste relations, civic identity.

Built for the user's 1788-1837 directions: a limited early modernisation that meets fierce opposition; education;
caste struggle; and the slow growth of a Malayalam, kingdom-wide identity over caste identity. Like the
agriculture block of the economy engine this is assumption-based: the literacy block is calibrated on real census
literacy (see ``backtests/bt_society.py``); the reform and caste blocks are calibrated only loosely, on the real
frequency of revolts and caste agitations in Travancore and comparable reforming states. Every parameter is an
explicit assumption (A-S*) in ``sim/params/society.yaml`` and the register.

Strata
------
The demography engine tracks Hindu / Christian / Muslim. This engine splits Hindus into three strata by fixed
division shares (A-S1, from the 1875/1881 censuses):
``savarna`` (Brahmins, Ambalavasis, Kshatriyas, Nairs), ``avarna`` (Ezhava/Tiyya, Nadar/Channar, artisans and
fishing castes), ``bonded`` (Pulaya, Paraya, Cheruma and other agrestic-slave castes).

1. Schooling and literacy
-------------------------
Literacy of an adult stratum relaxes toward the share of its children who are schooled, at rate 1/T (T ~ the
turnover of the adult population)::

    L_s(t+1) = L_s(t) + (E_s(t) - L_s(t)) / T
    E_s(t)   = min(1, trad_s + state_places(t) * open_s(t) * w_s + mission_places(t) * m_s)

``trad_s`` is traditional schooling (village *ezhuthupalli*, family tutors, Quran schools counted only where they
teach Malayalam reading), ``state_places`` and ``mission_places`` are school places per school-age child,
``open_s`` is the share of state places open to the stratum (a policy input: caste exclusion), ``w_s`` and ``m_s``
the stratum's relative take-up. Girls are tracked separately: their schooled share is ``trad_f + (places) * girls``,
where ``girls`` is girls' access relative to boys (a policy input: girls' schools).

2. Reform politics
------------------
Each reform hurts some elite groups (``hurt[group]`` per year in force). Grievance accumulates and decays::

    G_e(t+1) = G_e(t) * (1 - decay) + hurt_e(t)
    hazard_e = (h0 * exp(k * G_e) + a_acute * acute_e) * legit_mult   (per year; organised revolt by group e;
                                                                      acute_e = a sudden new blow this year)

``legit_mult`` > 1 under a minor ruler, regency or a foreign-run administration, < 1 for an established,
popular ruler. A revolt that occurs is fought out with the military engine.

3. Caste relations
------------------
``disabilities`` D in [0, 1]: weighted share of legal caste disabilities still in force (slavery, slave trade,
dress codes, road and temple bans, exclusion from schools and offices, caste taxes, forced labour). Proclamations
remove items. Aspiration of a lower stratum A_s = a_lit * L_s + a_conv * converts_s + a_econ * econ_s. Tension and
the hazard of a caste agitation or riot::

    tension_s = A_s * D ;   hazard_s = c0 * max(0, tension_s - tau) ** gamma

Caste salience S (0-1, an index of how much caste governs public life) = 0.6 * D + 0.4 * (1 - parity), where
parity is lower-strata literacy relative to savarna literacy.

4. Civic identity
-----------------
Share of literate adults who read Malayalam print regularly ``print_reach`` rises with titles printed and
newspapers. Kingdom (Malayali) identity among the literate::

    I(t+1) = I(t) + r * print_reach * (1 - I) * (1 - 0.5 * S)

Identity is reported, never forced; caste salience slows it.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

STRATA = ("savarna", "avarna", "bonded", "christian", "muslim")


@dataclass
class SocietyParams:
    T: float = 35.0                                     # A-S2: adult turnover (years), calibrated
    trad_m: dict = field(default_factory=lambda: {"savarna": 0.35, "avarna": 0.03, "bonded": 0.0,
                                                  "christian": 0.15, "muslim": 0.05})        # A-S3 (calibrated)
    trad_f: dict = field(default_factory=lambda: {"savarna": 0.02, "avarna": 0.0, "bonded": 0.0,
                                                  "christian": 0.005, "muslim": 0.0})       # A-S3 (calibrated)
    w: dict = field(default_factory=lambda: {"savarna": 1.0, "avarna": 0.8, "bonded": 0.4,
                                             "christian": 1.0, "muslim": 0.5})              # A-S4
    m: dict = field(default_factory=lambda: {"savarna": 0.1, "avarna": 0.8, "bonded": 0.9,
                                             "christian": 1.0, "muslim": 0.05})             # A-S5
    cost_per_pupil_rs_1810: float = 4.0                 # A-S7: yearly cost of a vernacular school place (1810 Rs)
    school_age_share: float = 0.14                      # A-S8: children aged ~6-12
    # reform politics (A-S9..A-S11)
    decay: float = 0.30   # grievance half-life ~2 years
    h0: float = 0.005     # calibrated loosely: ~0.4%/yr per group under a revered ruler with low grievance
    k: float = 1.2        # (Dharma Raja 1758-98: no revolt) and ~0.4/yr under Velu Thampi's levies (1799-1809: 4 risings)
    a_acute: float = 0.4  # acute term: a sudden blow (levy, pay cut) this year; 1799 levies and the 1804 cut both provoked risings
    # caste (A-S12..A-S14)
    a_lit: float = 1.5
    a_conv: float = 2.0
    a_econ: float = 1.0
    c0: float = 0.35
    tau: float = 0.12     # A-S14b: tension threshold; real Travancore had no lower-caste agitation before the 1820s
    gamma: float = 1.5
    # identity (A-S15)
    r_identity: float = 0.08


# --------------------------------------------------------------------------------------------- literacy
def enrolment(p: SocietyParams, state_places: float, mission_places: float, open_: dict, girls: float,
              w_mult: dict | None = None) -> dict:
    """Share of each stratum's boys and girls schooled this year. ``girls`` = girls' access relative to boys (policy).
    ``w_mult`` (policy, default 1) scales a stratum's take-up of state places, e.g. schools teaching in its own idiom."""
    out = {}
    w_mult = w_mult or {}
    for s in STRATA:
        base = state_places * open_.get(s, 1.0) * p.w[s] * w_mult.get(s, 1.0) + mission_places * p.m[s]
        out[(s, "m")] = float(min(1.0, p.trad_m[s] + base))
        out[(s, "f")] = float(min(1.0, p.trad_f[s] + base * girls))
    return out


def literacy_step(p: SocietyParams, lit: dict, enrol: dict) -> dict:
    """``lit`` keyed (stratum, sex)."""
    return {k: lit[k] + (enrol[k] - lit[k]) / p.T for k in lit}


def literacy_equilibrium(p: SocietyParams) -> dict:
    return {**{(s, "m"): p.trad_m[s] for s in STRATA}, **{(s, "f"): p.trad_f[s] for s in STRATA}}


def places_per_child(spend_rs: float, pop: float, p: SocietyParams, cpi_rel_year: float) -> float:
    """School places per school-age child bought by ``spend_rs`` nominal rupees a year."""
    cost = p.cost_per_pupil_rs_1810 * cpi_rel_year
    return spend_rs / cost / max(pop * p.school_age_share, 1.0)


def literacy_rates(lit: dict, shares: dict) -> dict:
    m = sum(shares[s] * lit[(s, "m")] for s in STRATA)
    f = sum(shares[s] * lit[(s, "f")] for s in STRATA)
    return {"male": m, "female": f, "total": (m + f) / 2}


# --------------------------------------------------------------------------------------------- reform politics
def grievance_step(p: SocietyParams, G: dict, hurt: dict) -> dict:
    return {e: G.get(e, 0.0) * (1 - p.decay) + hurt.get(e, 0.0) for e in sorted(set(G) | set(hurt))}   # sorted: reproducible


def revolt_hazard(p: SocietyParams, G_e: float, legit_mult: float = 1.0, acute: float = 0.0) -> float:
    """Chronic grievance G_e plus an acute term for this year's new blow (``acute`` = this year's hurt above
    the group's ordinary level)."""
    return float(min(0.95, (p.h0 * np.exp(p.k * G_e) + p.a_acute * acute) * legit_mult))


# --------------------------------------------------------------------------------------------- caste
DISABILITIES = {          # item -> weight (A-S16: rough share of everyday force; sums to 1)
    "slavery": 0.20, "slave_trade": 0.05, "dress_codes": 0.10, "road_bans": 0.12, "temple_bans": 0.13,
    "school_exclusion": 0.12, "office_exclusion": 0.10, "caste_taxes": 0.08, "forced_labour": 0.10,
}


def disabilities_index(in_force: set) -> float:
    return float(sum(w for k, w in DISABILITIES.items() if k in in_force))


def aspiration(p: SocietyParams, lit: float, converts: float, econ: float) -> float:
    return p.a_lit * lit + p.a_conv * converts + p.a_econ * econ


def agitation_hazard(p: SocietyParams, asp: float, D: float) -> float:
    return float(min(0.9, p.c0 * max(0.0, asp * D - p.tau) ** p.gamma))


def salience(D: float, lit: dict) -> float:
    """``lit``: male literacy by stratum."""
    low = (lit["avarna"] + lit["bonded"]) / 2
    parity = min(1.0, low / lit["savarna"]) if lit["savarna"] > 0 else 0.0
    return 0.6 * D + 0.4 * (1 - parity)


# --------------------------------------------------------------------------------------------- identity
def identity_step(p: SocietyParams, I: float, print_reach: float, S: float) -> float:
    return I + p.r_identity * print_reach * (1 - I) * (1 - 0.5 * S)
