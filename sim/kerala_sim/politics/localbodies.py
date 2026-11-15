"""Local bodies: panchayats, municipalities and corporations (D19, T-0127). Owned by the politics engine; pure functions and plain arrays.

Layers (each gated by date in the politics engine, `local_bodies.from` in params/world_adapters.yaml, default 1959-01)

1. Units (A-LB-1..A-LB-3). ``load_bodies`` reads data/local_bodies/bodies_1961.csv (built by tools/build_local_bodies.py). A body holds
   shares of its taluk's settlement classes (rural, town, city), so its people are ``N[taluk, class] x share`` and a taluk's bodies add
   back to the taluk exactly.
2. Figures (A-LB-4..A-LB-6). ``figures`` slices demography.N each January: people and adults by community, households, mean income
   per head from the household cells (division x settlement x community) and an economic tag from the taluk downscale.
3. Body -> seat matrix (A-LB-7). ``seat_matrix`` B (S, nb), columns sum to 1: a body lies in seats as its taluk does (rolls.pieces F).
   ``delimit_from_bodies`` cuts a map of whole bodies (not wired into any election before 1966).
4. Local elections (A-LB-8..A-LB-12). ``run_local`` one contest per body on the seat's cells, summed over wards.
5. Feedback to the Assembly (A-LB-13..A-LB-16). ``seat_signals``.
6. Census review (A-LB-17). ``review``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import paths

BODIES_CSV = paths.SIM / "data" / "local_bodies" / "bodies_1961.csv"
KINDS = ("panchayat", "municipality", "corporation")
CLASSES = ("rural", "town", "city")


def load_bodies(path=None) -> pd.DataFrame:
    """The bodies of 1961 (one row per body). Columns: body_id, taluk_id (str), name, kind, district, division, pop_share_in_taluk,
    urban_class, sh_rural, sh_town, sh_city (the body's share of the taluk's people in each settlement class), pop_1961_est,
    pop_1961_real, estimated, source."""
    df = pd.read_csv(path or BODIES_CSV, dtype={"taluk_id": str}, keep_default_na=False)
    for c in ("pop_share_in_taluk", "sh_rural", "sh_town", "sh_city", "pop_1961_est"):
        df[c] = pd.to_numeric(df[c])
    for c in ("sh_rural", "sh_town", "sh_city"):                          # the CSV keeps 9 digits: make each class add to exactly 1 inside its taluk
        tot = df.groupby("taluk_id")[c].transform("sum")
        df[c] = np.where(tot > 0, df[c] / np.where(tot > 0, tot, 1.0), 0.0)
    return df


def class_share_matrix(bodies: pd.DataFrame, tids: list[str]) -> np.ndarray:
    """Q (3, nb, T): Q[u, b, t] is body b's share of taluk t's people in settlement class u (the bodies of a taluk add to 1 in each class
    that has people)."""
    col = {k: i for i, k in enumerate(tids)}
    Q = np.zeros((3, len(bodies), len(tids)))
    t = np.array([col[k] for k in bodies.taluk_id])
    for u, c in enumerate(CLASSES):
        Q[u, np.arange(len(bodies)), t] = bodies[f"sh_{c}"].to_numpy()
    return Q


# ---------------------------------------------------------------------------------------------------------------- 2. figures
AGE_BANDS = ((0, 15), (15, 60), (60, 101))
RURAL_SECTORS = ("rice_food", "plantations", "coconut_coir", "cashew", "fisheries", "forestry_mining", "other_traditional")
URBAN_SECTORS = ("modern_mfg", "construction_utilities", "trade_transport_tourism", "finance_realestate", "public_admin_edu_health",
                 "it_business", "other_traditional", "cashew")


def taluk_cells(N: np.ndarray, slot_of: dict, tids: list[str], min_age: int = 21) -> dict:
    """What a taluk's people are, by settlement class: ``pop`` (T, 3, 5), ``adults`` (T, 3, 5) aged min_age+, ``bands`` (T, 3, 3) the
    age bands (0-14, 15-59, 60+), ``female`` (T, 3) women. From demography.N (80, 3, 101, 2, 5)."""
    N = np.asarray(N, float)
    sl = np.array([slot_of[int(k)] for k in tids])
    M = N[sl]                                                            # (T, 3, 101, 2, 5)
    return {"pop": M.sum(axis=(2, 3)), "adults": M[:, :, min_age:].sum(axis=(2, 3)),
            "bands": np.stack([M[:, :, a:b].sum(axis=(2, 3, 4)) for a, b in AGE_BANDS], axis=-1),
            "female": M[:, :, :, 0].sum(axis=(2, 3))}


def econ_tags(bodies: pd.DataFrame, rmap, sectors: tuple) -> list[str]:
    """A-LB-6: each body's economic tag from the taluk downscale (econ/regions.py RegionMap: ``share`` (T, S), the taluk's share of its
    region's sector output, and ``taluks.pop``). The specialisation of taluk t in sector s is share[t, s] over t's share of its region's
    people; a rural body is tagged with the most specialised farm, fishing or traditional sector, a town or city body with the most
    specialised other sector."""
    t = rmap.taluks
    col = {str(k): i for i, k in enumerate(t.taluk_id)}
    pop = t["pop"].to_numpy(float)
    reg = t.region.to_numpy()
    tot = np.array([pop[reg == r].sum() for r in reg])
    spec = rmap.share / np.maximum(pop / np.maximum(tot, 1e-12), 1e-12)[:, None]
    ri = [sectors.index(s) for s in RURAL_SECTORS]
    ui = [sectors.index(s) for s in URBAN_SECTORS]
    out = []
    for r in bodies.itertuples():
        i = col[r.taluk_id]
        pool = ri if r.urban_class == "rural" else ui
        out.append(sectors[pool[int(np.argmax(spec[i, pool]))]])
    return out


def figures(bodies: pd.DataFrame, N: np.ndarray, slot_of: dict, tids: list[str], cells: tuple | None, hh_size: float,
            min_age: int = 21, tags: list[str] | None = None) -> dict:
    """A-LB-4, A-LB-5: each body's slice of demography.N (this month) and of the household cells.

    Returns arrays over the nb bodies: ``pop`` (nb,), ``pop_c`` (nb, 5) by community, ``adults_c`` (nb, 5) aged min_age+, ``bands`` (nb, 3),
    ``female`` (nb,), ``households`` (nb,), ``income_head`` (nb,) Rs a month per head and ``class_mix`` (nb, 6) the owner/tenant/labourer/
    worker/middle/business shares (both NaN when the household cells are not given), ``tag`` list. ``cells`` = (P, Y) of the household
    engine: persons and income (Rs lakh a month) by division x settlement x community x class.
    """
    T = taluk_cells(N, slot_of, tids, min_age)
    Q = class_share_matrix(bodies, tids)                                 # (3, nb, T)
    pop_buc = np.einsum("ubt,tuc->buc", Q, T["pop"])                      # (nb, 3, 5)
    out = {"pop_c": pop_buc.sum(axis=1), "adults_c": np.einsum("ubt,tuc->bc", Q, T["adults"]),
           "bands": np.einsum("ubt,tuk->bk", Q, T["bands"]), "female": np.einsum("ubt,tu->b", Q, T["female"])}
    out["pop"] = out["pop_c"].sum(axis=1)
    out["pop_u"] = pop_buc.sum(axis=2)                                    # (nb, 3) people in the rural, town and city class
    out["households"] = out["pop"] / hh_size
    nb = len(bodies)
    out["income_head"] = np.full(nb, np.nan)
    out["class_mix"] = np.full((nb, 6), np.nan)
    if cells is not None:
        P, Y = (np.asarray(x, float) for x in cells)
        d = bodies.division.map({"travancore": 0, "cochin": 1, "malabar": 2, "canara": 3}).to_numpy()
        inc = Y.sum(axis=3) * 1e5 / np.maximum(P.sum(axis=3), 1e-9)       # (D, U, C) Rs a month per head
        cs = P / np.maximum(P.sum(axis=3, keepdims=True), 1e-9)           # (D, U, C, K)
        tot = np.maximum(out["pop"], 1e-9)
        out["income_head"] = np.einsum("buc,buc->b", pop_buc, inc[d]) / tot
        out["class_mix"] = np.einsum("buc,bucK->bK", pop_buc, cs[d]) / tot[:, None]
    out["tag"] = tags if tags is not None else [""] * nb
    return out


# ---------------------------------------------------------------------------------------------------------------- 3. body -> seat
def seat_matrix(F: np.ndarray, taluk_ids: list[str], bodies: pd.DataFrame) -> np.ndarray:
    """A-LB-7: B (S, nb), B[s, b] the share of body b's people in seat s; every column adds to 1. For the taluk cut of the sitting map a
    body is split across seats as its taluk is (F from rolls.pieces: F[s, t] the share of taluk t's people in seat s), because the map was
    cut on taluks and knows nothing finer. The same contract as ``rolls.pieces``, with bodies for the units."""
    col = {str(k): i for i, k in enumerate(taluk_ids)}
    return np.asarray(F)[:, [col[k] for k in bodies.taluk_id]]


def delimit_from_bodies(bodies: pd.DataFrame, pop: np.ndarray, seats_per_unit: dict) -> tuple[np.ndarray, pd.DataFrame]:
    """A-LB-7b (D19-2): a map of whole bodies, for the 1961-census commission (map in force from the 1966 election; not wired into any
    election before it). ``seats_per_unit``: {(division, district): seats}. Inside a unit the bodies run in taluk-id order (a proxy for
    contiguity, as in geography.delimit), cities and towns before their taluk's panchayats, and are cut into seats of near-equal people:
    a seat closes when adding the next body would leave it further from the unit's remaining quota than leaving it out. Every seat gets at
    least one body and every body lies in exactly one seat. Returns (B (S, nb) of 0/1, seats table with unit, bodies, people, deviation)."""
    pop = np.asarray(pop, float)
    rank = {"corporation": 0, "municipality": 1, "panchayat": 2}
    key = bodies.assign(_pop=pop, _o=bodies.kind.map(rank))
    cols, rows = [], []
    B = []
    for unit in sorted(seats_per_unit, key=lambda u: (u[0], u[1])):
        k = int(seats_per_unit[unit])
        if k <= 0:
            continue
        sub = key[(key.division == unit[0]) & (key.district == unit[1])].sort_values(["taluk_id", "_o", "body_id"], kind="stable")
        idx = sub.index.to_numpy()
        if len(idx) < k:
            raise ValueError(f"unit {unit}: {len(idx)} bodies for {k} seats")
        left_pop = float(sub._pop.sum())
        groups, cur, acc = [], [], 0.0
        for n, (i, p) in enumerate(zip(idx, sub._pop.to_numpy())):
            seats_left = k - len(groups)
            bodies_left = len(idx) - n
            q = left_pop / seats_left
            if cur and seats_left > 1 and (bodies_left <= seats_left - 1 + 0 or abs(acc - q) < abs(acc + p - q)):
                groups.append(cur)
                left_pop -= acc
                cur, acc = [], 0.0
            cur.append(i)
            acc += float(p)
        groups.append(cur)
        assert len(groups) == k, (unit, len(groups), k)
        tot = float(sub._pop.sum())
        for g in groups:
            v = np.zeros(len(bodies))
            v[g] = 1.0
            B.append(v)
            rows.append({"unit": unit, "bodies": len(g), "people": float(pop[g].sum()), "dev": float(pop[g].sum() / (tot / k) - 1.0)})
    return np.array(B), pd.DataFrame(rows)
