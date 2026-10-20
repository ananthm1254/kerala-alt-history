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
    ``w_mult`` (stratum -> take-up multiplier on state places), ``haz_mult`` (stratum -> agitation-hazard multiplier).
    Returns yearly rows and caste-agitation events."""
    rows, events = [], []
    cpi = cpi_rel_smooth_kerala(y, 5)            # A-AB4c: held famine prices (no effect before 1876)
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
            haz[s] = so.agitation_hazard(p, asp, D) * pol.get("haz_mult", {}).get(s, 1.0)
            if rng.random() < haz[s]:
                events.append({"year": y, "division": d, "stratum": s, "hazard": haz[s]})
        S = so.salience(D, male)
        st["identity"][d] = so.identity_step(p, st["identity"][d], pol.get("print_reach", 0.0), S)
        rows.append({"year": y, "division": d, "lit_male": rates["male"], "lit_female": rates["female"],
                     "lit_total": rates["total"], **{f"lit_m_{s}": male[s] for s in so.STRATA},
                     "state_places": sp, "disabilities": D, "salience": S, "identity": st["identity"][d],
                     "haz_avarna": haz["avarna"], "haz_bonded": haz["bonded"]})
    return rows, events


STANDING_SHARE = 0.3       # A-V4b: a reform in force keeps hurting its losers at 0.3 of its first blow
# A-Z9 (from 1838): reforms enacted before 1838 and the blow they dealt (yearly hurt while new, or the acute blow),
# dated. Their standing hurt is STANDING_SHARE x blow, fading with a 15-year half-life
REFORMS_TO_1837 = [
    ("savarna_conservatives", 0.6, 1817), ("savarna_conservatives", 0.2, 1824), ("savarna_conservatives", 0.1, 1825),
    ("savarna_conservatives", 0.35, 1829), ("savarna_conservatives", 0.25, 1830), ("savarna_conservatives", 0.4, 1835),
    ("savarna_conservatives", 0.1, 1836), ("temple_trustees", 0.8, 1811), ("temple_trustees", 0.3, 1817),
    ("temple_trustees", 0.1, 1830), ("jenmis", 0.3, 1812), ("jenmis", 0.4, 1824), ("nair_chiefs", 0.2, 1809),
    ("officials", 0.2, 1811)]


def standing_hurt(reforms: list, y: int, half_life: float = 15.0) -> dict:
    """A-Z9 (from 1838): the standing grievance a reform in force causes its losers fades as it becomes the custom.
    ``reforms`` = [(group, first blow, year enacted)]; returns group -> standing hurt this year."""
    out = {}
    for g, h, y0 in reforms:
        if y >= y0:
            out[g] = out.get(g, 0.0) + STANDING_SHARE * h * 0.5 ** ((y - y0) / half_life)
    return out


def capped_reserve(reserve: float, surplus: float, revenues: list) -> tuple[float, float]:
    """A-Y9 (from 1838): the reserve is capped at the mean of the last five years' revenue (not the current year's,
    which made the cap pro-cyclical); returns (new reserve, excess spent on public works)."""
    cap = float(np.mean(revenues[-5:]))
    extra = max(0.0, reserve + surplus - cap)
    new = reserve + surplus - extra
    if new < 0:                    # (from 1878) a deficit beyond the reserve is borrowed: report it, never a negative reserve
        raise ValueError(f"deficit exceeds the reserve by Rs {-new:,.0f}: the period script must finance it explicitly")
    return new, extra


# A-AB4c (from 1868): during the Great Famine Kerala banned rice exports, which held its prices near the 1875 level.
# The price term of revenue uses the real South India CPI with 1876-78 replaced by the 1875 value.
HELD_PRICE_YEARS = (1876, 1877, 1878)


def cpi_rel_smooth_kerala(year: int, window: int = 5, base: int = 1810) -> float:
    vals = [economy.cpi(1875 if y in HELD_PRICE_YEARS else y) for y in range(year - window + 1, year + 1)]
    return float(np.mean(vals)) / economy.cpi(base)


# --------------------------------------------------------------------------------------------- politics engine hook
def politics_inputs(y: int, growth: float, inflation: float, food: float = 0.0, unemployment: float | None = None,
                    union: float | None = None, soc_state: dict | None = None, tenancy: dict | None = None,
                    lang_status: float | None = None, caste_discrimination: float | None = None,
                    republican_base: float | None = None, events: list | None = None) -> dict:
    """Yearly inputs for ``PoliticalWorld.step_year`` from the other engines' outputs.

    growth / inflation: real GDP growth and CPI inflation (macro, economy); food: rice-price shock above trend (0 =
    normal); unemployment: educated unemployment rate; union: organised share of modern workers (labour block of the
    period script); soc_state: the society engine's state (literacy gap of the former slave castes is derived from
    it); tenancy: {division: tenancy burden 0-1} (land-reform policy lowers it); lang_status: 0-1 standing of
    Kannada/Tulu and Tamil in their taluks; events: politics event dicts (see sentiment.hurts). Missing values fall
    back to the politics engine's defaults (sentiment.hurts)."""
    out = {"growth": growth, "inflation": inflation, "food": food}
    for k, v in (("unemployment", unemployment), ("union", union), ("tenancy_burden", tenancy),
                 ("lang_status", lang_status), ("caste_discrimination", caste_discrimination),
                 ("republican_base", republican_base)):
        if v is not None:
            out[k] = v
    if soc_state:
        lit = soc_state["lit"]
        top = np.mean([0.5 * (lit[d]["savarna|m"] + lit[d]["savarna|f"]) for d in DIVS])
        low = np.mean([0.5 * (lit[d]["bonded|m"] + lit[d]["bonded|f"]) for d in DIVS])
        out["lit_gap"] = float(max(0.0, top - low))
    if events:
        out["events"] = list(events)
    return out
