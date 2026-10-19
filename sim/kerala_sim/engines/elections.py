"""Elections engine (v1, 2026-10-19): the Popular Assembly of Kerala from 1905 (user canon) to the 1946
universal-franchise election (anchor).

1. Franchise -> electorate
--------------------------
An adult of stratum s and sex x qualifies with probability ``1 - (1-q_land)(1-q_inc)(1-q_lit)``:

* ``q_land``: holders of land paying at least the threshold T in land revenue. Share of a stratum's men holding any
  assessed land ``LAND[s]`` (A-EL1, rough shares from the tenure pattern: savarna and Syrian Christian landholders,
  Mappila and Ezhava tenants, former slave castes landless), times (5 / T)^0.9 above Rs 5. Women qualify at
  ``WOMEN_LAND[s]`` of the men's rate when women may vote (Nair women hold tharavad land: A-EL1b).
* ``q_inc``: income of at least X rupees: a Pareto tail, share = 0.3 x (X / earner income)^-1.5 (earner income = 2.5 x
  income per head; capped at 0.5), weighted by the stratum's literacy relative to the average (A-EL2).
* ``q_lit``: the literacy (or school-test) qualification, when the rule has one: the stratum's literacy x the share
  of the literate who pass it (A-EL3).

2. Constituencies
-----------------
Each division's seats are single-member constituencies whose electorate mix is drawn around the division's mix,
Dirichlet(kappa x shares) with kappa = 12 (taluks differ, A-EL4). Reserved seats elect a member of the named
community (by the same party vote).

3. Votes
--------
* **Bloc era** (before parties): each community's voters back their own community's candidate with cohesion 0.75 and
  split the rest by an affinity matrix (A-EL5); plurality wins. Each member's leaning (reformer or conservative) is
  drawn from his community's reform propensity (A-EL6), so the Assembly's reform majority is an output.
* **Party era**: each community splits its vote across parties by a share matrix supplied by the period script
  (with its logged issue terms); each constituency's party shares get lognormal noise (sigma 0.15, A-EL7); plurality
  wins.

Outputs: electorate (number and share of adults) by community, seats by community and leaning or by party.
"""
from __future__ import annotations

import numpy as np

STRATA = ("savarna", "avarna", "bonded", "christian", "muslim")
LAND = {"savarna": 0.25, "avarna": 0.05, "bonded": 0.0, "christian": 0.20, "muslim": 0.06}        # A-EL1 (at Rs 5)
WOMEN_LAND = {"savarna": 0.45, "avarna": 0.15, "bonded": 0.0, "christian": 0.05, "muslim": 0.05}  # A-EL1b
AFFINITY = {   # A-EL5: where a community's non-cohesive votes go (row -> column weights)
    "savarna": {"christian": 0.5, "avarna": 0.2, "muslim": 0.2, "bonded": 0.1},
    "avarna": {"christian": 0.4, "savarna": 0.3, "muslim": 0.2, "bonded": 0.1},
    "bonded": {"avarna": 0.5, "christian": 0.3, "savarna": 0.1, "muslim": 0.1},
    "christian": {"savarna": 0.4, "avarna": 0.4, "muslim": 0.1, "bonded": 0.1},
    "muslim": {"avarna": 0.4, "christian": 0.3, "savarna": 0.2, "bonded": 0.1},
}
COHESION = 0.75
KAPPA = 12.0
NOISE = 0.25       # A-EL7 (revised 2026-10-19): local candidates and taluk issues
PARTY_NOISE = {"communist_party": 0.5}   # A-EL7b: the left's vote is concentrated in the coir, cashew and plantation belts
ADULT_SHARE = 0.52      # A-EL8: adults (21+) as a share of population


def qualify(rule: dict, lit: dict, ni_per_head: float) -> dict:
    """Share of adults qualifying, keyed (stratum, sex). ``rule``: land_rs (threshold or None), income_rs (or None),
    literacy (share of the literate who pass the qualification, or 0), women (bool), universal (bool).
    ``lit`` keyed (stratum, sex)."""
    out = {}
    avg_lit = np.mean([lit[(s, "m")] for s in STRATA])
    for s in STRATA:
        for x in ("m", "f"):
            if rule.get("universal"):
                out[(s, x)] = 1.0 if (x == "m" or rule.get("women", True)) else 0.0
                continue
            if x == "f" and not rule.get("women"):
                out[(s, x)] = 0.0
                continue
            ql = 0.0
            if rule.get("land_rs"):
                ql = LAND[s] * min(2.0, (5.0 / rule["land_rs"]) ** 0.9)
                if x == "f":
                    ql *= WOMEN_LAND[s]
            qi = 0.0
            if rule.get("income_rs"):
                earner = 2.5 * ni_per_head           # A-EL2: income per earning man (one earner per 2.5 persons)
                qi = min(0.5, 0.3 * (rule["income_rs"] / earner) ** -1.5) * min(2.0, lit[(s, "m")] / max(avg_lit, 1e-6))
                if x == "f":
                    qi *= 0.05
            qt = lit[(s, x)] * rule.get("literacy", 0.0)
            out[(s, x)] = 1 - (1 - ql) * (1 - qi) * (1 - qt)
    return out


def electorate(pop_strata: dict, q: dict) -> dict:
    """``pop_strata`` {division: {stratum: persons}} -> {division: {stratum: voters}} (adults, half of each sex)."""
    return {d: {s: ADULT_SHARE * n * 0.5 * (q[(s, "m")] + q[(s, "f")]) for s, n in ps.items()} for d, ps in pop_strata.items()}


def _constituency_mix(rng, shares: np.ndarray) -> np.ndarray:
    return rng.dirichlet(np.maximum(shares, 1e-4) * KAPPA)


def bloc_election(rng, elect: dict, seats: dict, reform_prop: dict, turnout: float = 0.6) -> dict:
    """Bloc era. ``seats`` {division: n}. Returns seats by community and the number of reformers."""
    res = {"by_community": {s: 0 for s in STRATA}, "reformers": 0, "seats": 0, "members": []}
    for d, n in seats.items():
        tot = sum(elect[d].values())
        sh = np.array([elect[d][s] / tot for s in STRATA])
        for _ in range(n):
            mix = _constituency_mix(rng, sh)
            votes = np.zeros(len(STRATA))
            for i, s in enumerate(STRATA):
                votes[i] += mix[i] * COHESION
                for j, t in enumerate(STRATA):
                    votes[j] += mix[i] * (1 - COHESION) * AFFINITY[s].get(t, 0.0)
            votes *= rng.lognormal(0, NOISE, len(STRATA))
            w = STRATA[int(np.argmax(votes))]
            ref = rng.random() < reform_prop[w]
            res["by_community"][w] += 1; res["reformers"] += int(ref); res["seats"] += 1
            res["members"].append({"division": d, "community": w, "reformer": bool(ref)})
    return res


def party_election(rng, elect: dict, seats: dict, V: dict, reserved: dict | None = None, turnout: dict | None = None) -> dict:
    """Party era. ``V`` {stratum: {party: share}} (may differ by division: {division: {stratum: {...}}} if the first
    key is a division). ``reserved`` {division: {stratum: n}} seats among ``seats`` reserved for a community (the
    winning party must field a member of it; modelled as the same party contest). Returns seats and votes by party."""
    by_div = not set(V) <= set(STRATA)
    rows = [row for dv in V.values() for row in dv.values()] if by_div else list(V.values())
    parties = sorted({p for row in rows for p in row})
    res = {"seats": {p: 0 for p in parties}, "votes": {p: 0.0 for p in parties}, "members": []}
    turnout = turnout or {}
    for d, n in seats.items():
        Vd = V[d] if by_div else V
        tot = sum(elect[d].values())
        sh = np.array([elect[d][s] / tot for s in STRATA])
        rv = []
        for s, k in (reserved or {}).get(d, {}).items():
            rv += [s] * k
        for i in range(n):
            mix = _constituency_mix(rng, sh)
            votes = {p: 0.0 for p in parties}
            for j, s in enumerate(STRATA):
                for p, v in Vd[s].items():
                    votes[p] += mix[j] * tot / n * turnout.get(s, 0.65) * v
            noisy = {p: v * float(rng.lognormal(0, PARTY_NOISE.get(p, NOISE))) for p, v in votes.items()}
            w = max(noisy, key=noisy.get)
            res["seats"][w] += 1
            for p, v in votes.items():
                res["votes"][p] += v
            res["members"].append({"division": d, "party": w, "community": STRATA[int(np.argmax(mix))],
                                   "reserved": rv[i] if i < len(rv) else None})
    tv = sum(res["votes"].values()) or 1.0
    res["vote_share"] = {p: v / tv for p, v in res["votes"].items()}
    return res
