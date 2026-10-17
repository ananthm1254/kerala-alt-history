"""Shared helpers for period scripts from 1788: draws, food shocks, and the society engine's yearly loop.

Society state is carried between periods as JSON (``society_state``): literacy by division x stratum x sex, caste
disabilities in force by division, civic identity, and grievances.
"""
from __future__ import annotations

import json

import numpy as np

from .engines import economy, society as so

DIVS = ("travancore", "cochin", "malabar", "canara")
# A-S1: Hindu strata as shares of Hindus, by division (1875/1881 censuses; Canara rough)
HINDU_STRATA = {"travancore": {"savarna": 0.315, "avarna": 0.52, "bonded": 0.165},
                "cochin": {"savarna": 0.30, "avarna": 0.52, "bonded": 0.18},
                "malabar": {"savarna": 0.27, "avarna": 0.58, "bonded": 0.15},
                "canara": {"savarna": 0.35, "avarna": 0.45, "bonded": 0.20}}
ALL_DISABILITIES = set(so.DISABILITIES)


def u(rng, r):
    return float(rng.uniform(*r))


def food_shocks(y, anom, can):
    return [{"id": f"food-{y}-{k}", "years": [y], "engine": "demography", "target": "excess_mortality", "op": "add",
             "value": economy.food_shock_excess_mortality(a), "kind": "sim", "divisions": dv}
            for k, a, dv in (("k", anom[y], ["travancore", "cochin", "malabar"]), ("c", can[y], ["canara"]))]


def shares(groups: dict, div: str) -> dict:
    """Stratum shares of a division's population from demography groups (hindu/christian/muslim)."""
    tot = sum(groups.values())
    h = groups["hindu"] / tot
    return {**{s: h * f for s, f in HINDU_STRATA[div].items()},
            "christian": groups["christian"] / tot, "muslim": groups["muslim"] / tot}


def initial_state(p: so.SocietyParams) -> dict:
    eq = so.literacy_equilibrium(p)
    return {"lit": {d: {f"{s}|{x}": v for (s, x), v in eq.items()} for d in DIVS},
            "in_force": {d: sorted(ALL_DISABILITIES) for d in DIVS}, "identity": {d: 0.0 for d in DIVS},
            "G": {}}


def save_state(path, st):
    with open(path, "w") as f:
        json.dump(st, f, indent=1)


def load_state(path):
    with open(path) as f:
        return json.load(f)


def society_year(p: so.SocietyParams, st: dict, y: int, groups: dict, policy: dict, rng) -> tuple[list, list]:
    """Advance literacy, caste tension and identity one year for every division in ``groups`` (div -> groups).

    ``policy`` (all per division, defaults zero/closed): ``state_rs`` (nominal rupees on state schools),
    ``mission`` (mission school places per child), ``open`` (stratum -> share of state places open), ``girls``,
    ``econ`` (stratum -> economic-mobility index 0-1), ``converts`` (stratum -> mission/conversion presence 0-1),
    ``print_reach`` (share of the literate reached by Malayalam print), ``abolish`` (disabilities removed this year),
    ``w_mult`` (stratum -> take-up multiplier on state places).
    Returns yearly rows and caste-agitation events."""
    rows, events = [], []
    cpi = economy.cpi_rel_smooth(y, 5)
    for d, g in sorted(groups.items()):
        pol = policy.get(d, {})
        for item in pol.get("abolish", []):
            if item in st["in_force"][d]:
                st["in_force"][d].remove(item)
        sh = shares(g, d)
        pop = sum(g.values())
        sp = so.places_per_child(pol.get("state_rs", 0.0), pop, p, cpi)
        lit = {tuple(k.split("|")): v for k, v in st["lit"][d].items()}
        e = so.enrolment(p, sp, pol.get("mission", 0.0), pol.get("open", {"avarna": 0.0, "bonded": 0.0}), pol.get("girls", 0.0),
                         pol.get("w_mult"))
        lit = so.literacy_step(p, lit, e)
        st["lit"][d] = {f"{s}|{x}": v for (s, x), v in lit.items()}
        rates = so.literacy_rates(lit, sh)
        part = st.get("partial", {}).get(d, {})      # items partly removed: weight multiplied by the remaining share
        D = float(sum(w * part.get(k, 1.0) for k, w in so.DISABILITIES.items() if k in st["in_force"][d]))
        male = {s: lit[(s, "m")] for s in so.STRATA}
        haz = {}
        for s in ("avarna", "bonded"):
            asp = so.aspiration(p, male[s], pol.get("converts", {}).get(s, 0.0), pol.get("econ", {}).get(s, 0.0))
            haz[s] = so.agitation_hazard(p, asp, D)
            if rng.random() < haz[s]:
                events.append({"year": y, "division": d, "stratum": s, "hazard": haz[s]})
        S = so.salience(D, male)
        st["identity"][d] = so.identity_step(p, st["identity"][d], pol.get("print_reach", 0.0), S)
        rows.append({"year": y, "division": d, "lit_male": rates["male"], "lit_female": rates["female"],
                     "lit_total": rates["total"], **{f"lit_m_{s}": male[s] for s in so.STRATA},
                     "state_places": sp, "disabilities": D, "salience": S, "identity": st["identity"][d],
                     "haz_avarna": haz["avarna"], "haz_bonded": haz["bonded"]})
    return rows, events


def standing_hurt(reforms: list, y: int, half_life: float = 15.0) -> dict:
    """A-Z9 (from 1848): the standing grievance a reform in force causes its losers fades as it becomes the custom.
    ``reforms`` = [(group, yearly hurt while new, year enacted)]; returns group -> hurt this year."""
    out = {}
    for g, h, y0 in reforms:
        if y >= y0:
            out[g] = out.get(g, 0.0) + h * 0.5 ** ((y - y0) / half_life)
    return out
