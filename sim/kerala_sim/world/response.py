"""D17 W6 and W7: the labour channel (4.4 c), the country response (4.4 d), the tiers (4.6) and the promotion rule. Pure functions; no random draw.

Labour. A destination's demand for foreign workers is the record's (the stock of foreign-born workers there, UN DESA, from 1990). Where the alternate
Kerala sends `gap_d` more workers than the twin (negative: fewer), other origins fill the share `f` (A-WD6) of it, in proportion to their stock in d, and the
rest is a vacancy (a surplus when the gap is positive). Workers who do not go to one place are somewhere: Kerala's labour market, another origin's
emigration, or a vacancy (V5).
Response. `dy_i(t) = rho dy_i(t-1) + beta sum_j w_ij dy_j(t-1) + gamma dtot_i(t)`, `dy` the deviation of a country's growth rate from the record
(fractions a year); level deviation is the running sum. Sources of the shock are Kerala and the rest of India (from the trade solver); all other
countries respond through `w`. Tier 3 has no response. No delta in gives no delta out: every term is linear in a delta.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .. import paths

PEOPLE = paths.DATA / "world" / "people_flows.csv"
TOT_GOODS = paths.DATA / "world" / "tier_export_goods.csv"          # country, good, share_of_gdp, source: not in hand (named gap), read if present
GULF = ("KWT", "SAU", "IRQ")                                        # the Gulf states in the 1956 matrix; the others (ARE, OMN, QAT, BHR) enter with a later base
TIER1_FIXED = ("LKA", "PAK") + GULF
SOURCES = ("KL", "INrest")


def weights(names: list, X: np.ndarray) -> np.ndarray:
    """w[i, j] = trade of i with j (sales both ways) over i's trade with everyone else; zero diagonal; rows sum to 1 where i trades."""
    T = X + X.T
    np.fill_diagonal(T, 0.0)
    s = T.sum(axis=1, keepdims=True)
    return np.divide(T, s, out=np.zeros_like(T), where=s > 0)


def tiers(names: list, Y: np.ndarray, year: int, cfg: dict) -> dict:
    """Tier of each country (A-WD-W1): tier 1 = Ceylon, Pakistan, the Gulf states, and Britain to `gbr_tier1_until`; tier 2 = the `n_large` largest
    incomes in the matrix not in tier 1, plus the listed producers of Kerala's goods and the main destinations; tier 3 = the rest. KL and INrest are sources."""
    t1 = set(TIER1_FIXED) | ({"GBR"} if year <= int(cfg["gbr_tier1_until"]) else set())
    order = sorted((i for i in range(len(names)) if names[i] not in t1 and names[i] not in SOURCES), key=lambda i: -Y[i])
    t2 = {names[i] for i in order[: int(cfg["n_large"])]} | set(cfg["extra_tier2"])
    out = {}
    for n in names:
        out[n] = "source" if n in SOURCES else 1 if n in t1 else 2 if n in t2 and n in names else 3
    return out


def gvar_step(prev_dy: dict, w: np.ndarray, names: list, active: set, dtot: dict, rho: float, beta: float, gamma: float) -> dict:
    """One year of the response for the `active` countries (tiers 1 and 2); `prev_dy` holds last year's growth deviation for every name (sources included)."""
    idx = {n: i for i, n in enumerate(names)}
    v = np.array([prev_dy.get(n, 0.0) for n in names])
    spill = w @ v
    return {n: rho * prev_dy.get(n, 0.0) + beta * float(spill[idx[n]]) + gamma * float(dtot.get(n, 0.0)) for n in active}


# ---- labour ---------------------------------------------------------------------------------------------------------------------------------------

def load_stocks(path: Path | None = None) -> dict:
    """{year: {(origin, destination): persons}} from people_flows.csv (UN DESA IMS 2024 stocks, benchmark years from 1990)."""
    out: dict = {}
    with open(path or PEOPLE, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["kind"] == "stock":
                out.setdefault(int(r["year"]), {})[(r["origin"], r["destination"])] = float(r["value"])
    return out


def stock_year(stocks: dict, year: int) -> int:
    """The benchmark year used for `year`: the latest at or before it; before 1990 the 1990 stock (A-WD-L2, grade E)."""
    ys = sorted(stocks)
    return max([y for y in ys if y <= year], default=ys[0])


def fill_gap(gap_by_dest: dict, stocks_y: dict, f: float, exclude_origin: str = "IND") -> dict:
    """The substitution of A-WD6. `gap_by_dest[d]` = alternate minus twin workers sent to d. Returns, per destination, the other origins' change in workers
    (they fill `f` of the shortfall, or are displaced `f` of an excess, in proportion to their stock in d, Kerala's own origin `IND` excluded from the
    others because the stock row of India includes Kerala), the vacancy, and the totals for the V5 identity."""
    out = {}
    for d, gap in gap_by_dest.items():
        others = {o: s for (o, dd), s in stocks_y.items() if dd == d and o != exclude_origin and s > 0}
        tot = sum(others.values())
        if tot <= 0:
            out[d] = {"kerala": gap, "others": {}, "vacancy": -gap, "gap_no_other_origin": True}
            continue
        fill = -gap * f
        oth = {o: fill * s / tot for o, s in others.items()}
        out[d] = {"kerala": gap, "others": oth, "vacancy": -(gap + sum(oth.values())), "gap_no_other_origin": False}
    return out


def v5_residual(res: dict) -> float:
    """Kerala's change + the other origins' change + the vacancy = 0 in every destination; returns the largest absolute residual."""
    return max((abs(r["kerala"] + sum(r["others"].values()) + r["vacancy"]) for r in res.values()), default=0.0)


def remittance_change(res: dict, per_worker: float | None) -> dict | None:
    """Change in other origins' remittances (the unit of `per_worker`, per worker a year) = their extra workers x per_worker (A-WD-L3, weak: the
    substitutes send what a Kerala worker does). None where no per-worker figure is in hand (a named gap)."""
    if per_worker is None:
        return None
    out: dict = {}
    for r in res.values():
        for o, n in r["others"].items():
            out[o] = out.get(o, 0.0) + n * per_worker
    return out


# ---- promotion (A-WD7) ----------------------------------------------------------------------------------------------------------------------------

def promotions(history: dict, tier_of: dict, threshold: float, years: int = 2) -> list:
    """A country moves up a tier when its largest delta stays above `threshold` for `years` years running. `history[country]` = list of (year, delta),
    in order. Tier 3 -> 2 and 2 -> 1; nothing changes automatically: the list is reported (and logged by the engine)."""
    out = []
    for c, h in history.items():
        t = tier_of.get(c)
        if t not in (2, 3) or len(h) < years:
            continue
        last = h[-years:]
        consecutive = all(last[k][0] == last[0][0] + k for k in range(years))
        if consecutive and all(abs(d) > threshold for _, d in last):
            out.append({"country": c, "from_tier": t, "to_tier": t - 1, "years": [y for y, _ in last], "deltas": [d for _, d in last], "threshold": threshold})
    return out
