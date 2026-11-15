"""Electoral rolls from demography (A-PO-R1..R4): each January the seats' adult voters by community follow the taluk
population of demography.N, on the same seat map.

Why: the electorate W was built once at the 1946/1951 delimitation (seat population x adult_share) and then never
changed, so 1952-56 voters were 1951 people. From `rolls_from` (params/world_adapters.yaml politics) the politics engine
reweights W every January.

Method
------
1. Pieces (A-PO-R1). ``pieces(seats, m)`` rebuilds the cake-cut of ``geography.delimit``: inside each (division,
   district) unit the seats, ordered by (first taluk, last taluk) in taluk-id order, consume the taluks' delimitation
   population (the division's seat total x the taluk weight) in order. The result F[s, t] is the share of taluk t's
   people living in seat s (columns sum to 1). This is the general unit -> seat matrix; a finer layer (local bodies)
   can replace taluks as the units later.
2. Adults (A-PO-R2). Taluk adults by community = demography.N summed over settlement class, sex and the ages from
   `roll_min_age` (21, the franchise age of A-PO-E1) up. A seat's adults = F @ taluk adults.
3. Local variation kept (A-PO-R3). A seat's community mix is the taluk mix times a fixed seat factor dev[s, c], set at
   the first rebuild so that the seat's mix that month equals the mix W already had (no jump in shares at the switch;
   only the totals move). Afterwards the shares move with the taluk mix.
4. Inside a community the seat's class x language structure (and literacy) is kept (A-PO-R4): W[s, c] is scaled by
   one factor. The household engine re-targets the class shares by division in the same month (D-HH-4).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import geography


def pieces(seats: pd.DataFrame, m: geography.Map, weights: np.ndarray | None = None) -> tuple[np.ndarray, list[str], float]:
    """F (S, T) share of each taluk's people in each seat, the taluk ids in column order, and the largest residual
    (unallocated or over-allocated taluk share, a check of the reconstruction). ``weights``: the taluk shares inside
    each division the map was cut on (default the map's own, the 2011 ones; the 1951-census map: real 1951 shares)."""
    t = m.taluks.reset_index(drop=True)
    tids = [str(x) for x in t.taluk_id]
    col = {k: i for i, k in enumerate(tids)}
    div_pop = seats.groupby("division").population.sum().to_dict()
    w_t = t.weight.to_numpy() if weights is None else np.asarray(weights, float)
    tpop = np.array([div_pop.get(d, 0.0) * w for d, w in zip(t.division, w_t)])
    left = tpop.copy()
    S = len(seats)
    F = np.zeros((S, len(tids)))
    order_key = {k: i for i, k in enumerate(sorted(tids))}           # delimit cuts in str(taluk_id) order
    lists = [str(x).split(",") for x in seats.taluks]
    idx = sorted(range(S), key=lambda s: (seats.division.iloc[s], int(seats.district_2011.iloc[s]),
                                          order_key[lists[s][0]], order_key[lists[s][-1]]))
    for s in idx:
        need = float(seats.population.iloc[s])
        ts = lists[s]
        for j, tk in enumerate(ts):
            c = col[tk]
            take = need if j == len(ts) - 1 else min(left[c], need)
            F[s, c] += take
            left[c] -= take
            need -= take
    resid = float(np.max(np.abs(left) / np.maximum(tpop, 1.0)))
    F = F / np.maximum(F.sum(axis=0, keepdims=True), 1e-300)
    return F, tids, resid


def local_factor(seats: pd.DataFrame, m: geography.Map, F: np.ndarray, P: dict, weights: np.ndarray | None = None) -> np.ndarray:
    """(S, C) A-PO-R3 for a new map: each seat's community mix (with its drawn local variation, A-PO-E9) over the mix of
    its taluks without the variation, both through electorate.community_shares. Multiplied onto the taluk mix of
    demography.N, it keeps the local variation but not the 2011 level."""
    from . import electorate
    t = m.taluks.reset_index(drop=True)
    div_pop = seats.groupby("division").population.sum().to_dict()
    w_t = t.weight.to_numpy() if weights is None else np.asarray(weights, float)
    tpop = np.array([div_pop.get(d, 0.0) * x for d, x in zip(t.division, w_t)])
    pop_t = F * tpop[None, :]                                                    # seat x taluk people
    cols = ["hindu", "sc", "muslim", "christian", "other_rel"]
    base = seats.copy()
    w = pop_t / np.maximum(pop_t.sum(axis=1, keepdims=True), 1e-300)          # seat x taluk people weights
    for c in cols:
        base[c] = w @ t[c].to_numpy()
    a = electorate.community_shares(seats, P)
    b = electorate.community_shares(base, P)
    return np.where(b > 0, a / np.maximum(b, 1e-300), 1.0)


def taluk_adults(N: np.ndarray, slot_of: dict, tids: list[str], min_age: int = 21) -> np.ndarray:
    """(T, 5) adults aged min_age+ by community (savarna, avarna, dalit/bonded, christian, muslim) from N (80, 3, 101, 2, 5)."""
    N = np.asarray(N, float)
    a = N[:, :, min_age:, :, :].sum(axis=(1, 2, 3))                  # (80, 5)
    return np.stack([a[slot_of[int(k)]] for k in tids])


def seat_adults(F: np.ndarray, adults_t: np.ndarray) -> np.ndarray:
    return F @ adults_t                                                # (S, 5)


def reweight(W: np.ndarray, A: np.ndarray, dev: np.ndarray | None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """New W from seat adults A (S, C) keeping each seat's local factor dev (S, C; set now if None).
    Returns (W_new, dev, community shares)."""
    cur = W.sum(axis=(2, 3))                                           # (S, C)
    cur_sh = cur / np.maximum(cur.sum(axis=1, keepdims=True), 1e-300)
    tal_sh = A / np.maximum(A.sum(axis=1, keepdims=True), 1e-300)
    if dev is None:
        dev = np.where(tal_sh > 0, cur_sh / np.maximum(tal_sh, 1e-300), 1.0)
    sh = tal_sh * dev
    sh = sh / np.maximum(sh.sum(axis=1, keepdims=True), 1e-300)
    target = sh * A.sum(axis=1, keepdims=True)                         # (S, C)
    f = np.where(cur > 0, target / np.maximum(cur, 1e-300), 0.0)
    return W * f[:, :, None, None], dev, sh
