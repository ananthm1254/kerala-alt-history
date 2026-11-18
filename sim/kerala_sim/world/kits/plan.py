"""The first five-year plan (T-0079 item 3, J3): indicative planning on the French pattern. Pure functions; the government engine owns the plan object.

A plan is ``{"id", "start", "end", "shares": {sector: share}, "drafted", "reviewed", "fulfilment", "departure", "history"}``. Shares are drafted from the
Development Fund's 30/30/40 frame tilted by the salience of each sector's issues (A-J3a, A-J3b); the budget pass pulls the heads of the social and works
sectors toward them (A-J3d), a departure beyond the tolerance costs the government a little standing and lowers the fulfilment index (A-J3f, A-J3g); the
1956 review blends in a fresh draft (A-J3e). The industry share is carried by the Development Fund, so it is not measured against budget heads. All weights weak.
"""
from __future__ import annotations

from functools import lru_cache

import yaml

from ... import paths
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "plan.yaml"


@lru_cache(maxsize=1)
def cfg() -> dict:
    return dict(yamlcache.load(PATH)["values"])


def current_shares(heads: dict, c: dict | None = None) -> dict:
    """The pulled sectors' shares of the pulled heads' levels now (they sum to 1; empty if no pulled head has a level)."""
    c = c or cfg()
    amt = {s: sum(float(heads.get(h, 0.0)) for h in hs) for s, hs in c["sector_heads"].items()}
    tot = sum(amt.values())
    return {s: v / tot for s, v in amt.items()} if tot > 0 else {}


def draft(salience: dict, c: dict | None = None, heads: dict | None = None) -> dict:
    """Sector shares from the frame, tilted by the salience of each sector's issues (the tilt is capped), then anchored: the pulled sectors' split is
    blended with the budget's present split (an indicative plan starts near the structure it finds, A-J3h); they sum to 1."""
    c = c or cfg()
    allv = [float(salience.get(i, 0.0)) for iss in c["sector_issues"].values() for i in iss]
    mean_all = sum(allv) / max(len(allv), 1)
    raw = {}
    for s, f in c["frame"].items():
        vals = [float(salience.get(i, 0.0)) for i in c["sector_issues"][s]]
        m = sum(vals) / max(len(vals), 1)
        rel = (m - mean_all) / mean_all if mean_all > 1e-9 else 0.0
        raw[s] = max(0.05, float(f) * (1.0 + max(-c["tilt_cap"], min(c["tilt_cap"], c["tilt"] * rel))))
    cur = current_shares(heads, c) if heads else {}
    if cur:
        pulled = list(c["sector_heads"])
        mass = sum(raw[s] for s in pulled)
        for s in pulled:
            raw[s] = (1.0 - c["anchor"]) * raw[s] + c["anchor"] * cur[s] * mass
    tot = sum(raw.values())
    return {s: round(v / tot, 6) for s, v in raw.items()}


def review(plan: dict, salience: dict, c: dict | None = None, heads: dict | None = None) -> dict:
    """The mid-term review: the old shares blended with a fresh draft on today's salience."""
    c = c or cfg()
    fresh = draft(salience, c, heads)
    b = c["review_blend"]
    sh = {s: (1 - b) * plan["shares"][s] + b * fresh[s] for s in plan["shares"]}
    tot = sum(sh.values())
    return {s: round(v / tot, 6) for s, v in sh.items()}


def head_sector(head: str, c: dict | None = None) -> str | None:
    c = c or cfg()
    for s, hs in c["sector_heads"].items():
        if head in hs:
            return s
    return None


def pull_priority(prio: dict, heads: dict, plan: dict, c: dict | None = None) -> dict:
    """Priority of each head multiplied by (plan share / actual share)^pull over the pulled sectors (the pulled sectors' shares are renormalised among themselves)."""
    c = c or cfg()
    pulled = [s for s in c["sector_heads"]]
    plan_tot = sum(plan["shares"][s] for s in pulled)
    sec_amt = {s: sum(float(heads.get(h, 0.0)) for h in c["sector_heads"][s]) for s in pulled}
    amt_tot = sum(sec_amt.values())
    out = dict(prio)
    if amt_tot <= 0 or plan_tot <= 0:
        return out
    for s in pulled:
        want = plan["shares"][s] / plan_tot
        have = max(sec_amt[s] / amt_tot, 1e-6)
        f = (want / have) ** c["pull"]
        for h in c["sector_heads"][s]:
            if h in heads:
                out[h] = float(prio.get(h, 1.0)) * f
    return out


def departure(heads: dict, plan: dict, c: dict | None = None) -> float:
    """Half the sum of absolute gaps between the actual and planned shares of the pulled sectors (0 = on plan)."""
    c = c or cfg()
    pulled = list(c["sector_heads"])
    plan_tot = sum(plan["shares"][s] for s in pulled)
    sec_amt = {s: sum(float(heads.get(h, 0.0)) for h in c["sector_heads"][s]) for s in pulled}
    amt_tot = sum(sec_amt.values())
    if amt_tot <= 0 or plan_tot <= 0:
        return 0.0
    return 0.5 * sum(abs(sec_amt[s] / amt_tot - plan["shares"][s] / plan_tot) for s in pulled)


def fulfilment(dep: float, c: dict | None = None) -> float:
    c = c or cfg()
    return float(max(0.0, 1.0 - dep / c["departure_scale"]))


def approval_term(plan: dict | None, c: dict | None = None) -> float:
    """The approval target shift from the plan: + weight x (fulfilment - 0.5) less weight x the departure beyond the tolerance (0 with no plan)."""
    if not plan or plan.get("fulfilment") is None:
        return 0.0
    c = c or cfg()
    excess = max(0.0, float(plan.get("departure", 0.0)) - c["tolerance"])
    return float(c["approval_weight"] * (float(plan["fulfilment"]) - 0.5) - c["approval_weight"] * excess / c["departure_scale"])


def compute_outlay(final_heads: dict, dev_spending_lakh: float = 0.0,
                   shares: dict | None = None, c: dict | None = None) -> tuple[float, dict[str, float]]:
    """T-0081 item 5 (B4): The plan's headline outlay over 5 years.
    Projected from the budget pass's development and plan-sector spending with a logged weak growth rate.
    Split by the plan's sector shares."""
    c = c or cfg()
    g = float(c.get("outlay_growth_rate", 0.04))
    years = int(c.get("projection_years", 5))

    plan_heads = sum(float(final_heads.get(h, 0.0)) for hs in c["sector_heads"].values() for h in hs)
    base_annual = plan_heads + max(0.0, float(dev_spending_lakh))

    factor = sum((1.0 + g) ** t for t in range(years))
    total_outlay = round(base_annual * factor, 2)

    sh = shares or c["frame"]
    sectors = list(sh.keys())
    by_sector = {}
    running = 0.0
    for s in sectors[:-1]:
        val = round(total_outlay * float(sh[s]), 2)
        by_sector[s] = val
        running += val
    by_sector[sectors[-1]] = round(total_outlay - running, 2)

    return total_outlay, by_sector

