"""Government formation and stability.

Formation (after an election, or when a government falls):
1. a party with a majority governs alone; otherwise
2. a pre-poll front with a majority governs; otherwise
3. the minimal winning coalition chosen by, in order: contains the largest party (formateur); connected on the economic
   axis (no excluded party sits between two members); smallest ideological range; fewest parties. Pairs in `vetoes`
   never govern together (A-PO-G3); when no veto-free winning combination contains the largest party, the largest
   party that is in one forms it. With no winning combination the largest party forms a minority government. A hung Assembly is flagged so the period proposal
   can ask whether the Maharaja's reserve powers come into it (a proposal, never automatic).

Stability: each year the government falls with hazard (A-PO-G1)::

    h = h0 * exp(k_m * max(0, 0.08 - margin) / 0.08 + k_r * range + k_a * (0.5 - approval) + k_u * unrest)

where margin is its majority as a share of the house, range its ideological spread, approval the national approval,
unrest the movements' support x radicalism. A fall is a proposal (re-formation or early election).
"""
from __future__ import annotations

import itertools

import numpy as np


def form(seats: dict, parties: list, fronts: list | None = None, house: int | None = None,
         vetoes: list | None = None, exclude_independents: bool = False) -> dict:
    """``exclude_independents`` (T-0111 A-PO-D3): non-party members (pos None) are in the house but belong to no majority, coalition or front: they are left out
    of the combinations (no confidence-and-supply is modelled)."""
    house = house or sum(seats.values())
    maj = house // 2 + 1
    pos = {p.key: p for p in parties}
    have = {k: v for k, v in seats.items() if v > 0 and not (exclude_independents and pos.get(k) is not None and pos[k].pos is None)}
    if not have:
        return {"parties": [], "type": "none", "seats": 0, "house": house, "hung": True}
    big = max(have, key=have.get)
    if have[big] >= maj:
        return {"parties": [big], "type": "majority", "seats": have[big], "house": house, "hung": False}
    for f in fronts or []:
        n = sum(have.get(m, 0) for m in f["members"])
        if n >= maj:
            return {"parties": [m for m in f["members"] if have.get(m, 0) > 0], "type": "front", "front": f["name"],
                    "seats": n, "house": house, "hung": False}
    keys = sorted(have, key=lambda k: -have[k])[:9]
    econ = {k: (pos[k].pos[0] if pos.get(k) is not None and pos[k].pos is not None else 0.0) for k in keys}
    bad = [set(v) for v in (vetoes or [])]
    ok = lambda combo: not any(b <= set(combo) for b in bad)
    formateurs = [big]
    if bad:                                                   # A-PO-G3: the largest party that can find willing partners
        formateurs = sorted(keys, key=lambda k: -have[k])
    best = None
    for fm in formateurs:
        best = _best(keys, have, maj, fm, econ, ok)
        if best:
            break
    if best:
        return {"parties": list(best[1]), "type": "coalition", "seats": best[2], "house": house, "hung": True,
                "range": best[0][1]}
    return {"parties": [big], "type": "minority", "seats": have[big], "house": house, "hung": True}


def _best(keys, have, maj, big, econ, ok):
    best = None
    for r in range(2, len(keys) + 1):
        for combo in itertools.combinations(keys, r):
            n = sum(have[k] for k in combo)
            if n < maj or big not in combo or not ok(combo):
                continue
            if any(n - have[k] >= maj for k in combo):       # not minimal
                continue
            lo, hi = min(econ[k] for k in combo), max(econ[k] for k in combo)
            connected = all(not (lo < econ[k] < hi) for k in keys if k not in combo)
            score = (0 if connected else 1, hi - lo, r)
            if best is None or score < best[0]:
                best = (score, combo, n)
    return best


def fall_hazard(gov: dict, approval: float, unrest: float, parties: list, P: dict) -> float:
    if not gov.get("parties"):
        return 0.0
    margin = (gov["seats"] - gov["house"] / 2) / gov["house"]
    econ = [p.pos[0] for p in parties if p.key in gov["parties"] and p.pos is not None]
    rng_ = (max(econ) - min(econ)) if len(econ) > 1 else 0.0
    z = (P["fall_margin"] * max(0.0, 0.08 - margin) / 0.08 + P["fall_range"] * rng_
         + P["fall_approval"] * (0.5 - approval) + P["fall_unrest"] * unrest)
    if gov["type"] == "minority":
        z += 1.0
    return float(min(0.9, P["fall_h0"] * np.exp(z)))
