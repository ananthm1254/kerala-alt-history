"""Local bodies: panchayats, municipalities and corporations (D19, T-0127). Owned by the politics engine; pure functions and plain arrays.

Layers (each gated by date in the politics engine, `local_bodies.from` in params/world_adapters.yaml, default 1959-01)

1. Units (A-LBD-1..A-LBD-3). ``load_bodies`` reads data/local_bodies/bodies_1961.csv (built by tools/build_local_bodies.py). A body holds
   shares of its taluk's settlement classes (rural, town, city), so its people are ``N[taluk, class] x share`` and a taluk's bodies add
   back to the taluk exactly.
2. Figures (A-LBD-4..A-LBD-6). ``figures`` slices demography.N each January: people and adults by community, households, mean income
   per head from the household cells (division x settlement x community) and an economic tag from the taluk downscale.
3. Body -> seat matrix (A-LBD-7). ``seat_matrix`` B (S, nb), columns sum to 1: a body lies in seats as its taluk does (rolls.pieces F).
   ``delimit_from_bodies`` cuts a map of whole bodies (not wired into any election before 1966).
4. Local elections (A-LBD-8..A-LBD-12). ``run_local`` one contest per body on the seat's cells, summed over wards.
5. Feedback to the Assembly (A-LBD-13..A-LBD-16). ``seat_signals``.
6. Census review (A-LBD-17). ``review``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import paths

BODIES_CSV = paths.SIM / "data" / "local_bodies" / "bodies_1961.csv"
KINDS = ("panchayat", "municipality", "corporation")
CLASSES = ("rural", "town", "city")
DIVISIONS = ("travancore", "cochin", "malabar", "canara")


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
    """A-LBD-6: each body's economic tag from the taluk downscale (econ/regions.py RegionMap: ``share`` (T, S), the taluk's share of its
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
    """A-LBD-4, A-LBD-5: each body's slice of demography.N (this month) and of the household cells.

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
    """A-LBD-7: B (S, nb), B[s, b] the share of body b's people in seat s; every column adds to 1. For the taluk cut of the sitting map a
    body is split across seats as its taluk is (F from rolls.pieces: F[s, t] the share of taluk t's people in seat s), because the map was
    cut on taluks and knows nothing finer. The same contract as ``rolls.pieces``, with bodies for the units."""
    col = {str(k): i for i, k in enumerate(taluk_ids)}
    return np.asarray(F)[:, [col[k] for k in bodies.taluk_id]]


def delimit_from_bodies(bodies: pd.DataFrame, pop: np.ndarray, seats_per_unit: dict) -> tuple[np.ndarray, pd.DataFrame]:
    """A-LBD-7b (D19-2): a map of whole bodies, for the 1961-census commission (map in force from the 1966 election; not wired into any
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


# ---------------------------------------------------------------------------------------------------------------- 4. local elections
LOCAL_DEFAULTS = {
    "turnout_factor": 0.90,        # A-LBD-9: local turnout as a share of the Assembly model's turnout (a lower-stakes poll)
    "sigma_nat": 0.15,             # A-LBD-10: the local swing common to the state, per party (log-share)
    "sigma_div": 0.10,             # ... to a division
    "sigma_body": 0.30,            # ... to a body (local personalities and issues dominate)
    "sigma_ward": 0.40,            # ... to a ward inside a body
    "incumbent_penalty": 0.12,     # A-LBD-11: log-share lost by the party that held the council (the local-incumbency grievance)
    "min_share": 0.01,             # a party below this share of a body's vote fields no ward candidates
    "stand_share": 0.03,           # A-LBD-8: a party stands in a seat's bodies where it has 3% of the sincere vote or organisation 0.15
    "stand_org": 0.15,
    "ward_people": {"panchayat": 1500, "municipality": 2000, "corporation": 3000},      # A-LBD-12: people per ward, and the limits
    "ward_min": {"panchayat": 9, "municipality": 15, "corporation": 40},
    "ward_max": {"panchayat": 15, "municipality": 45, "corporation": 75},
    "tie_weight": 1.5,             # the president's community: body mix x exp(tie_weight x the party's tie), as for Assembly candidates
    # D44 (A-LBD-18..22): the Act's law. The defaults are the old regime (the levers localgov.* date the Act values from 1960-01)
    "reserve_sc_st": False,        # A-LBD-19: wards reserved for SC/ST (community `bonded`) in proportion to the body's SC/ST people
    "women_seats": 0,              # ... and this many wards reserved for women in each body
    "women_general_p": 0.0,        # a woman wins any other ward with this chance
    "effort": {},                  # A-LBD-21: the campaign answer: {party: log-share shift in every contested body}
    "effort_cap": 0.5,             # ... within +-effort_cap
    "stand_down": [],              # ... [(party, division)] a party takes no part in a division's polls
}
SC_ST = 2                          # the index of `bonded` in COMMUNITIES: the SC/ST row of the vote model


def local_cfg(over: dict | None = None) -> dict:
    out = {k: (dict(v) if isinstance(v, dict) else v) for k, v in LOCAL_DEFAULTS.items()}
    for k, v in (over or {}).items():
        if k in out:
            out[k] = {**out[k], **v} if isinstance(v, dict) else v
    return out


def ward_counts(kind, pop: np.ndarray, cfg: dict) -> np.ndarray:
    """A-LBD-12: wards of each body, one per ward_people persons, inside the kind's limits."""
    w = np.array([cfg["ward_people"][k] for k in kind])
    lo = np.array([cfg["ward_min"][k] for k in kind])
    hi = np.array([cfg["ward_max"][k] for k in kind])
    return np.clip(np.round(np.asarray(pop, float) / w), lo, hi).astype(int)


def _stand(st, seat_sh: np.ndarray, cfg: dict) -> np.ndarray:
    """(S, NP) which parties field candidates in a seat's bodies (A-LBD-8): the Assembly rule without fronts (no seat sharing in local polls)."""
    from .params import COMMUNITIES, DIVS
    S, NP = seat_sh.shape
    stand = np.zeros((S, NP), bool)
    for j, p in enumerate(st.parties):
        if not p.active:
            continue
        if p.pos is None:
            stand[:, j] = True
            continue
        if getattr(p, "contest_rule", None):
            cr = p.contest_rule
            stand[:, j] = np.isin(st.E.div, [DIVS.index(d) for d in cr["divisions"]]) & (st.E.comm_share[:, COMMUNITIES.index(cr["community"])] >= cr["min_share"])
            continue
        stand[:, j] = (seat_sh[:, j] >= cfg["stand_share"]) | (p.org_seat(st) >= cfg["stand_org"])
    return stand


def expected_votes(st, B: np.ndarray, adults_c: np.ndarray, cfg: dict) -> dict:
    """The vote model of the Assembly election at the level of a body (A-LBD-8). Each seat's cells give, per adult of each community, the
    chance of voting and the party chosen (vote.utilities with no errors and no candidate term, softmax, turnout x turnout_factor). A body
    is the mix of the seats it lies in (B) and has its own adults by community. Returns {"votes" (nb, NP), "adults" (nb,), "turnout" (nb,)}."""
    from . import vote
    S, NP = len(st.E.seats), len(st.parties)
    allp = np.array([p.active for p in st.parties])[None, :].repeat(S, 0)
    U0 = vote.utilities(st, st.parties, allp, None, candidate=False)
    sh0, _ = vote.softmax(U0)
    exp_v = (st.E.W[..., None] * sh0).sum((1, 2, 3))
    seat_sh = exp_v / np.maximum(exp_v.sum(1, keepdims=True), 1e-9)
    stand = _stand(st, seat_sh, cfg)
    U = vote.add_err(st, U0, None, stand)
    sh, iv = vote.softmax(U)
    pv = vote.turnout(st, iv, None) * cfg["turnout_factor"]
    W = st.E.W
    q = W / np.maximum(W.sum(axis=(2, 3), keepdims=True), 1e-300)                 # (S, C, K, L) shape inside each community
    qp = q * pv
    T = np.einsum("sckl,sckln->scn", qp, sh)                                      # (S, C, NP) votes per adult of community c in seat s
    R = qp.sum(axis=(2, 3))                                                      # (S, C) turnout of community c in seat s
    C = adults_c.shape[1]
    M = (B.T @ T.reshape(S, C * NP)).reshape(-1, C, NP)                           # (nb, C, NP)
    votes = np.einsum("bc,bcn->bn", adults_c, M)
    adults = adults_c.sum(axis=1)
    turn = np.einsum("bc,bc->b", adults_c, B.T @ R) / np.maximum(adults, 1e-9)
    return {"votes": votes, "adults": adults, "turnout": turn, "stand": stand}


def reserved_counts(nw, pop_c, cfg: dict) -> tuple[np.ndarray, np.ndarray]:
    """A-LBD-19: (SC/ST wards, women's wards) of each body. SC/ST wards = round(wards x the SC/ST share of the body's people), half rounded up,
    capped at wards - women's wards - 1; women's wards = cfg women_seats (at most wards - 1)."""
    nw = np.asarray(nw, int)
    women = np.minimum(int(cfg["women_seats"]), np.maximum(nw - 1, 0))
    if not cfg["reserve_sc_st"]:
        return np.zeros_like(nw), women
    pop_c = np.asarray(pop_c, float)
    share = pop_c[:, SC_ST] / np.maximum(pop_c.sum(axis=1), 1e-9)
    sc = np.floor(nw * share + 0.5).astype(int)
    return np.minimum(sc, np.maximum(nw - women - 1, 0)), women


def members(win: list, nw, sc, wom, adults_c: np.ndarray, ties: np.ndarray, cfg: dict, rng) -> dict:
    """A-LBD-19: the members of each council. Wards run in the order SC/ST-reserved, women's, general. A reserved SC/ST ward's member is SC/ST;
    any other ward's member has a community drawn from the body's adults x exp(tie_weight x the winning party's tie); a woman holds a women's
    ward and any other with chance women_general_p. ``win[i]`` is the winning party of each ward of body i. Returns {"comm": (nb, 5) members by
    community, "comm_w": (nb, 5) women by community}. Own stream ``rng``."""
    nb, C = len(win), adults_c.shape[1]
    comm, comm_w = np.zeros((nb, C), int), np.zeros((nb, C), int)
    for i in range(nb):
        n = int(nw[i])
        w = np.exp(cfg["tie_weight"] * ties)                                  # (NP, C)
        P = adults_c[i][None, :] * w
        P = P / P.sum(axis=1, keepdims=True)
        c = (rng.random(n)[:, None] > np.cumsum(P[np.asarray(win[i], int)], axis=1)).sum(axis=1).clip(0, C - 1)
        c[: int(sc[i])] = SC_ST
        woman = rng.random(n) < cfg["women_general_p"]
        woman[int(sc[i]): int(sc[i]) + int(wom[i])] = True
        comm[i] = np.bincount(c, minlength=C)
        comm_w[i] = np.bincount(c[woman], minlength=C)
    return {"comm": comm, "comm_w": comm_w}


def run_local(st, bodies: pd.DataFrame, fig: dict, B: np.ndarray, rng, prev: pd.DataFrame | None = None, over: dict | None = None,
              rng_members=None) -> pd.DataFrame:
    """One contest per body (A-LBD-8..A-LBD-12), the council of its wards by plurality in each. Outcome per body: council control (a
    majority of wards; otherwise the largest party's plurality, marked), the president's party and community, the party shares of the
    vote and the wards each party won. ``prev``: the last local election's table (a party that held a council loses ``incumbent_penalty``
    of log-share there). All draws come from ``rng`` (the local stream)."""
    from .params import COMMUNITIES
    cfg = local_cfg(over)
    keys = [p.key for p in st.parties]
    NP = len(keys)
    ev = expected_votes(st, B, fig["adults_c"], cfg)
    share0 = ev["votes"] / np.maximum(ev["votes"].sum(axis=1, keepdims=True), 1e-12)
    nb = len(bodies)
    div = bodies.division.map({"travancore": 0, "cochin": 1, "malabar": 2, "canara": 3}).to_numpy()
    e_nat = rng.normal(0, cfg["sigma_nat"], NP)
    e_div = rng.normal(0, cfg["sigma_div"], (4, NP))
    e_body = rng.normal(0, cfg["sigma_body"], (nb, NP))
    logit = np.log(np.maximum(share0, 1e-9)) + e_nat[None, :] + e_div[div] + e_body
    if prev is not None and len(prev):
        held = dict(zip(prev.body_id, prev.party_control))
        for i, bid in enumerate(bodies.body_id):
            j = held.get(bid)
            if j in keys:
                logit[i, keys.index(j)] -= cfg["incumbent_penalty"]
    cap = float(cfg["effort_cap"])
    for k, v in (cfg["effort"] or {}).items():                                      # A-LBD-21: the party leadership's campaign effort
        if k in keys:
            logit[:, keys.index(k)] += float(np.clip(v, -cap, cap))
    logit = np.where(share0 > 0, logit, -np.inf)
    for k, d in (cfg["stand_down"] or []):                                          # ... and a local understanding: the party stands down in a division
        if k in keys and d in _DIVN:
            logit[div == _DIVN.index(d), keys.index(k)] = -np.inf
    sh = np.exp(logit - logit.max(axis=1, keepdims=True))
    sh = sh / sh.sum(axis=1, keepdims=True)
    nw = ward_counts(bodies.kind, fig["pop"], cfg)
    won = np.zeros((nb, NP), int)
    win = []
    for i in range(nb):
        run = sh[i] >= cfg["min_share"]
        lw = np.log(np.maximum(sh[i], 1e-12))[None, :] + rng.normal(0, cfg["sigma_ward"], (nw[i], NP))
        wi = np.argmax(np.where(run[None, :], lw, -np.inf), axis=1)
        win.append(wi)
        won[i] = np.bincount(wi, minlength=NP)
    lead = won.argmax(axis=1)
    top = won[np.arange(nb), lead]
    majority = top * 2 > nw
    ties = np.array([p.tie for p in st.parties])                                    # (NP, C)
    comm = np.zeros(nb, int)
    for i in range(nb):
        wgt = fig["adults_c"][i] * np.exp(cfg["tie_weight"] * ties[lead[i]])
        comm[i] = rng.choice(len(COMMUNITIES), p=wgt / wgt.sum())
    out = pd.DataFrame({"body_id": bodies.body_id.to_numpy(), "name": bodies.name.to_numpy(), "kind": bodies.kind.to_numpy(),
                        "division": bodies.division.to_numpy(), "district": bodies.district.to_numpy(), "taluk_id": bodies.taluk_id.to_numpy(),
                        "electorate": np.round(ev["adults"]).astype(int), "turnout": np.round(ev["turnout"], 4), "wards": nw,
                        "party_control": [keys[j] for j in lead], "control_type": np.where(majority, "majority", "plurality"),
                        "president_party": [keys[j] for j in lead], "president_community": [COMMUNITIES[c] for c in comm]})
    for j, k in enumerate(keys):
        if sh[:, j].max() >= cfg["min_share"]:
            out[f"v_{k}"] = np.round(sh[:, j], 4)
            out[f"w_{k}"] = won[:, j]
    if rng_members is not None:                                                     # D44: reserved wards and the members' community and sex
        sc, wom = reserved_counts(nw, fig["pop_c"], cfg)
        mm = members(win, nw, sc, wom, np.asarray(fig["adults_c"], float), ties, cfg, rng_members)
        out["res_scst"], out["res_women"] = sc, wom
        out["women"] = mm["comm_w"].sum(axis=1)
        for c, name in enumerate(COMMUNITIES):
            out[f"m_{name}"] = mm["comm"][:, c]
            out[f"mw_{name}"] = mm["comm_w"][:, c]
    return out


_DIVN = ["travancore", "cochin", "malabar", "canara"]


def summarise(res: pd.DataFrame) -> dict:
    """Councils by party and division, and the towns (municipalities and corporations) apart: {"panchayats": {div: {party: n}}, "towns":
    {party: n}, "no_majority": n, "wards": {party: n}, "n": {kind: bodies}}."""
    pan = res[res.kind == "panchayat"]
    town = res[res.kind != "panchayat"]
    by_div = {d: g.party_control.value_counts().to_dict() for d, g in pan.groupby("division")}
    wcols = [c for c in res.columns if c.startswith("w_")]
    return {"panchayats": by_div, "towns": town.party_control.value_counts().to_dict(),
            "no_majority": int((res.control_type != "majority").sum()),
            "wards": {c[2:]: int(res[c].sum()) for c in wcols},
            "n": res.kind.value_counts().to_dict()}


# ---------------------------------------------------------------------------------------------------------------- 4b. D44: the count and the seat tables
def subset_fig(fig: dict, mask: np.ndarray) -> dict:
    """The figures of the bodies in ``mask`` (arrays and lists over the bodies are cut; scalars such as the label stay)."""
    mask = np.asarray(mask, bool)
    nb = len(mask)
    out = {}
    for k, v in fig.items():
        if isinstance(v, np.ndarray) and v.shape[:1] == (nb,):
            out[k] = v[mask]
        elif isinstance(v, list) and len(v) == nb:
            out[k] = [x for x, m in zip(v, mask) if m]
        else:
            out[k] = v
    return out


def count_groups(res: pd.DataFrame, rounds: int) -> list[tuple[str, np.ndarray]]:
    """A-LBD-22: the bodies counted in each round, as (label, row mask). Up to 4 rounds follow the divisions (3: Travancore, Cochin, Malabar and
    Canara); more rounds split the divisions by district, the districts in division order divided into near-equal runs."""
    rounds = max(int(rounds), 1)
    nm = {"travancore": "Travancore", "cochin": "Cochin", "malabar": "Malabar", "canara": "Canara"}
    div = res.division.to_numpy()
    if rounds <= 4:
        plan = {1: [_DIVN], 2: [_DIVN[:2], _DIVN[2:]], 3: [_DIVN[:1], _DIVN[1:2], _DIVN[2:]], 4: [[d] for d in _DIVN]}[rounds]
        return [(" and ".join(nm[d] for d in g), np.isin(div, g)) for g in plan]
    dist = list(dict.fromkeys(zip(res.division, res.district)))
    dist.sort(key=lambda x: (_DIVN.index(x[0]) if x[0] in _DIVN else 9))
    chunks = [c for c in np.array_split(np.arange(len(dist)), min(rounds, len(dist))) if len(c)]
    dd = res.district.to_numpy()
    return [(", ".join(dist[i][1] for i in c), np.isin(dd, [dist[i][1] for i in c])) for c in chunks]


def count_rounds(res: pd.DataFrame, keys: list[str], rounds: int) -> list[dict]:
    """The running table after each round of the count: bodies, councils declared (and without a majority) and wards by party, overall and by
    division. The last round equals the final table."""
    rows = []
    done = np.zeros(len(res), bool)
    wcols = {k: f"w_{k}" for k in keys if f"w_{k}" in res.columns}
    for r, (label, m) in enumerate(count_groups(res, rounds), 1):
        done |= m
        g = res[done]
        rows.append({"round": r, "counted": label, "bodies_in_round": int(m.sum()), "bodies": int(done.sum()),
                     "councils": {k: int(v) for k, v in g.party_control.value_counts().items()},
                     "no_majority": int((g.control_type != "majority").sum()),
                     "wards": {k: int(g[c].sum()) for k, c in wcols.items()},
                     "councils_by_division": {d: {k: int(v) for k, v in x.party_control.value_counts().items()} for d, x in g.groupby("division")}})
    return rows


def seat_tables(res: pd.DataFrame, keys: list[str], communities: tuple) -> dict:
    """The final seat tables: wards by party x division x kind; councils by party x division x kind (majority or plurality); members by
    community and sex; the reserved seats."""
    wards, councils = {}, {}
    for k in keys:
        c = f"w_{k}"
        if c in res.columns:
            g = res.groupby(["division", "kind"])[c].sum()
            for (d, kd), n in g.items():
                if n:
                    wards.setdefault(k, {}).setdefault(d, {})[kd] = int(n)
    for (k, d, kd, ct), n in res.groupby(["party_control", "division", "kind", "control_type"]).size().items():
        councils.setdefault(k, {}).setdefault(d, {}).setdefault(kd, {"majority": 0, "plurality": 0})[ct] = int(n)
    out = {"wards": wards, "councils": councils, "bodies": {kd: int(n) for kd, n in res.kind.value_counts().items()},
           "wards_total": int(res.wards.sum())}
    if "res_scst" in res.columns:
        total = int(sum(res[f"m_{c}"].sum() for c in communities))
        women = int(res.women.sum())
        out["members"] = {"total": total, "women": women, "men": total - women,
                          "by_community": {c: int(res[f"m_{c}"].sum()) for c in communities},
                          "women_by_community": {c: int(res[f"mw_{c}"].sum()) for c in communities},
                          "scst_share": round(float(res[f"m_{communities[SC_ST]}"].sum()) / max(total, 1), 4)}
        out["reserved"] = {"scst": int(res.res_scst.sum()), "women": int(res.res_women.sum()),
                           "by_kind": {kd: {"scst": int(g.res_scst.sum()), "women": int(g.res_women.sum())} for kd, g in res.groupby("kind")}}
    return out


# ---------------------------------------------------------------------------------------------------------------- 5. feedback
FEEDBACK_DEFAULTS = {
    "org_k": 0.30,             # A-LBD-13: organisation factor per unit of (the party's share of councils in the seat minus its state-wide share)
    "org_cap": 0.15,           # ... capped at +-15%
    "grievance": 0.10,         # A-LBD-14: utility lost by a party per unit of council share held, once the councils have been in office a year
    "tenure_months": 12,       # ... the grievance grows linearly with months in office to this many
    "pool_bonus": 0.04,        # A-LBD-15: utility a sitting council president adds to the party's candidate (a local profile), on top of the community match
    "poll_weight": 0.15,       # A-LBD-16: weight of the state-wide local vote in the published vote intention at the local election ...
    "poll_months": 12,         # ... fading to zero over this many months, and dropped when the Assembly election is held
}


def feedback_cfg(over: dict | None = None) -> dict:
    return {**FEEDBACK_DEFAULTS, **(over or {})}


def seat_signals(B: np.ndarray, res: pd.DataFrame, keys: list[str], pop: np.ndarray, communities: tuple) -> dict:
    """What a local election says about each seat (S = B.shape[0]; weights are the people of each body in the seat, B x pop):
    ``council_share`` (S, NP) the share of the seat's people living in a council held by each party; ``vote_share`` (S, NP) the local vote
    share (weighted by electorate); ``pool`` {(s, j): community index} the president of the party's largest council in the seat;
    ``state_vote`` {party: share} and ``state_council`` (NP,) the same for the state."""
    NP = len(keys)
    w = B * np.asarray(pop, float)[None, :]                                  # (S, nb)
    tot = np.maximum(w.sum(axis=1, keepdims=True), 1e-12)
    ctl = np.zeros((len(res), NP))
    idx = {k: j for j, k in enumerate(keys)}
    for i, k in enumerate(res.party_control):
        ctl[i, idx[k]] = 1.0
    council = (w @ ctl) / tot
    covered = w.sum(axis=1) > 0                                              # D44: a seat with no polled body (towns do not poll in 1960) is neutral
    V = np.zeros((len(res), NP))
    for k, j in idx.items():
        if f"v_{k}" in res.columns:
            V[:, j] = res[f"v_{k}"].to_numpy()
    ew = B * res.electorate.to_numpy(float)[None, :]
    vote = (ew @ V) / np.maximum(ew.sum(axis=1, keepdims=True), 1e-12)
    pool = {}
    comm_of = [communities.index(c) for c in res.president_community]
    for s in range(B.shape[0]):
        row = w[s]
        for j in range(NP):
            m = np.where(ctl[:, j] > 0, row, 0.0)
            if m.max() > 0:
                pool[(s, j)] = comm_of[int(np.argmax(m))]
    st_w = res.electorate.to_numpy(float)
    return {"council_share": council, "vote_share": vote, "pool": pool, "covered": covered,
            "state_vote": {k: float((V[:, j] * st_w).sum() / st_w.sum()) for k, j in idx.items()},
            "state_council": (np.asarray(pop, float)[:, None] * ctl).sum(axis=0) / max(float(np.sum(pop)), 1e-12)}


def org_factor(sig: dict, cfg: dict) -> np.ndarray:
    """(S, NP) the organisation factor 1 + org_k x (council share in the seat - the state's), within +-org_cap."""
    d = sig["council_share"] - sig["state_council"][None, :]
    if "covered" in sig:
        d = np.where(sig["covered"][:, None], d, 0.0)
    return 1.0 + np.clip(cfg["org_k"] * d, -cfg["org_cap"], cfg["org_cap"])


def grievance(sig: dict, cfg: dict, months_in_office: float) -> np.ndarray:
    """(S, NP) utility change: minus grievance x council share x tenure (0..1 over tenure_months)."""
    t = min(1.0, max(0.0, months_in_office) / max(cfg["tenure_months"], 1))
    return -cfg["grievance"] * t * sig["council_share"]


def assembly_terms(st, stand: np.ndarray, cc: dict, local: np.ndarray, inc: dict) -> np.ndarray:
    """Called by election.prepare when the world carries local-body signals (A-LBD-14, A-LBD-15): adds the local-incumbency grievance to the
    seat-party ``local`` term and lets a sitting council president be the party's candidate where there is no incumbent member."""
    g = getattr(st, "lb_local", None)
    if g is not None and np.shape(g) == local.shape:
        local = local + g
    pool = getattr(st, "lb_pool", None)
    if pool:
        keys = [p.key for p in st.parties]
        bonus = float(getattr(st, "lb_pool_bonus", 0.0))
        local = local.copy()
        for (s, j), c in pool.items():
            if s < stand.shape[0] and stand[s, j] and (s, j) not in inc and st.parties[j].pos is not None:
                cc[keys[j]][s] = c
                local[s, j] += bonus
    return local


def blend_intention(intention: dict, state_vote: dict, weight: float) -> dict:
    """A-LBD-16: the published vote intention with the local vote as one input."""
    if weight <= 0 or not state_vote:
        return intention
    keys = list(intention)
    loc = np.array([state_vote.get(k, 0.0) for k in keys])
    loc = loc / loc.sum() if loc.sum() > 0 else loc
    base = np.array([intention[k] for k in keys])
    mix = (1 - weight) * base + weight * loc
    mix = mix / mix.sum()
    return {k: float(v) for k, v in zip(keys, mix)}


# ---------------------------------------------------------------------------------------------------------------- 6. census review
REVIEW_DEFAULTS = {
    "corporation_line": 200000,    # A-LBD-17 (D19-5): a city above this many people is promoted to a corporation ...
    "municipality_line": 30000,    # A-LBD-17 (estimated): ... a town panchayat above this becomes a municipality
    "fringe_max": 8000,            # A-LBD-17: rural panchayats smaller than this, in the town's taluks, may be swallowed by it ...
    "fringe_share": 0.10,          # ... up to this share of the town's people
    "first_census": 1961,
    "census_every": 10,
    "lag": 1,                      # the review is the January after the census year (first 1962)
}


def review_cfg(over: dict | None = None) -> dict:
    return {**REVIEW_DEFAULTS, **{k: v for k, v in (over or {}).items() if k in REVIEW_DEFAULTS}}


def review_year(year: int, cfg: dict) -> bool:
    c = year - int(cfg["lag"])
    return c >= int(cfg["first_census"]) and (c - int(cfg["first_census"])) % int(cfg["census_every"]) == 0


def city_groups() -> dict[str, list[str]]:
    """The towns that make each city (demography_v2.yaml settlement.cities, the D9 list), by city key."""
    from .. import yamlcache
    return {k: list(v) for k, v in yamlcache.load(paths.SIM / "params" / "demography_v2.yaml")["settlement"]["cities"].items()}


def _unit_ids(bodies: pd.DataFrame) -> pd.Series:
    if "unit_id" not in bodies.columns:
        return bodies.body_id
    u = bodies.unit_id.fillna("").astype(str)
    return pd.Series(np.where(u == "", bodies.body_id, u), index=bodies.index)


def collapse(bodies: pd.DataFrame, fig: dict, B: np.ndarray | None = None):
    """Bodies made of several rows (a review merged them: ``unit_id``) become one body: (units table, figures, B), people summed and incomes and
    class mixes weighted by people. With no merged rows the inputs come back unchanged."""
    uid = _unit_ids(bodies)
    if uid.is_unique:
        if "unit_name" in bodies.columns and (bodies.unit_name.fillna("").astype(str) != "").any():
            bodies = bodies.copy()
            nm = bodies.unit_name.fillna("").astype(str)
            bodies["name"] = np.where(nm != "", nm, bodies.name)
        return bodies, fig, B
    order = list(dict.fromkeys(uid))
    col = {u: i for i, u in enumerate(order)}
    nb, nu = len(bodies), len(order)
    R = np.zeros((nb, nu))
    R[np.arange(nb), [col[u] for u in uid]] = 1.0
    pop = np.asarray(fig["pop"], float)
    w = R * pop[:, None]
    wn = w / np.maximum(w.sum(axis=0, keepdims=True), 1e-12)
    f = {k: R.T @ np.asarray(fig[k], float) for k in ("pop", "pop_c", "adults_c", "pop_u", "bands", "female", "households")}
    f["income_head"] = wn.T @ np.asarray(fig["income_head"], float)
    f["class_mix"] = wn.T @ np.asarray(fig["class_mix"], float)
    first = [int(np.nonzero(R[:, i])[0][0]) for i in range(nu)]
    big = [int(np.nonzero(R[:, i])[0][np.argmax(pop[R[:, i] > 0])]) for i in range(nu)]
    ub = bodies.iloc[first].reset_index(drop=True).copy()
    ub["body_id"] = order
    ub["taluk_id"] = bodies.taluk_id.to_numpy()[big]
    if "unit_name" in bodies.columns:
        nm = bodies.unit_name.fillna("").astype(str).to_numpy()
        ub["name"] = [nm[i] if nm[i] else bodies.name.iloc[i] for i in first]
    f["label"] = fig.get("label")
    f["tag"] = [fig["tag"][i] for i in big]
    Bu = None if B is None else (B * pop[None, :]) @ R / np.maximum(R.T @ pop, 1e-12)[None, :]
    return ub, f, Bu


def review(bodies: pd.DataFrame, fig: dict, year: int, over: dict | None = None) -> list[dict]:
    """A-LBD-17 (D19-5): the review after a census. Lists, never applies: (1) a city group (demography's D9 city: Cochin is Ernakulam,
    Mattancheri and Fort Cochin) whose people exceed ``corporation_line`` and that is not yet a corporation is promoted, its towns merged
    into one corporation; (2) a town panchayat above ``municipality_line`` becomes a municipality; (3) each promotion may swallow the smallest
    rural panchayats (under ``fringe_max`` people) of its taluks, up to ``fringe_share`` of its people. Each action carries an id, the bodies
    it touches and the people they hold. ``bodies`` is the unit table (after any earlier review), ``fig`` its figures."""
    cfg = review_cfg(over)
    pop = dict(zip(bodies.body_id, np.asarray(fig["pop"], float)))
    kind = dict(zip(bodies.body_id, bodies.kind))
    byname = {r.name: r.body_id for r in bodies.itertuples()}
    taluk = dict(zip(bodies.body_id, bodies.taluk_id))
    uclass = dict(zip(bodies.body_id, bodies.urban_class))
    nameof = dict(zip(bodies.body_id, bodies.name))
    used, acts = set(), []

    def fringe(ids: list[str], total: float) -> list[str]:
        ts = {taluk[i] for i in ids}
        cand = sorted((i for i in bodies.body_id if kind[i] == "panchayat" and taluk[i] in ts and pop[i] < cfg["fringe_max"]
                       and uclass[i] == "rural" and i not in used), key=lambda i: pop[i])
        out, acc = [], 0.0
        for i in cand:
            if acc + pop[i] > cfg["fringe_share"] * total:
                break
            out.append(i)
            acc += pop[i]
        return out

    n = 0
    for key, towns in city_groups().items():
        ids = [byname[t] for t in towns if t in byname]
        if not ids or any(kind[i] == "corporation" for i in ids):
            continue
        total = sum(pop[i] for i in ids)
        if total >= cfg["corporation_line"]:
            n += 1
            extra = fringe(ids, total)
            acts.append({"id": f"review-{year}-{n:02d}", "action": "merge_into_corporation" if len(ids) > 1 else "promote_corporation",
                         "bodies": ids, "names": [nameof[i] for i in ids], "new_name": key.title(),
                         "new_kind": "corporation", "pop": round(total), "absorb": extra, "absorb_pop": round(sum(pop[i] for i in extra))})
            used |= set(ids) | set(extra)
    in_city = {byname[t] for ts in city_groups().values() for t in ts if t in byname}
    for r in bodies.itertuples():
        if r.kind == "panchayat" and r.body_id not in in_city and r.body_id not in used and r.urban_class != "rural" and pop[r.body_id] >= cfg["municipality_line"]:
            n += 1
            extra = fringe([r.body_id], pop[r.body_id])
            acts.append({"id": f"review-{year}-{n:02d}", "action": "promote_municipality", "bodies": [r.body_id], "names": [r.name],
                         "new_name": r.name, "new_kind": "municipality", "pop": round(pop[r.body_id]), "absorb": extra,
                         "absorb_pop": round(sum(pop[i] for i in extra))})
            used |= {r.body_id} | set(extra)
    return acts


def apply_review(bodies: pd.DataFrame, actions: list[dict], accept=None) -> pd.DataFrame:
    """Apply the listed actions (``accept``: "all", None for all, or a list of action ids). A merged body keeps its rows and gets a shared
    ``unit_id`` and ``unit_name`` (see ``collapse``); a promotion changes the rows' kind."""
    b = bodies.copy()
    for c in ("unit_id", "unit_name"):
        if c not in b.columns:
            b[c] = ""
    ok = None if accept in (None, "all") else set(accept)
    for a in actions:
        if ok is not None and a["id"] not in ok:
            continue
        ids = a["bodies"] + a.get("absorb", [])
        rows = b.body_id.isin(ids) | _unit_ids(b).isin(ids)
        b.loc[rows, "kind"] = a["new_kind"]
        if len(a["bodies"]) > 1 or a.get("absorb"):
            b.loc[rows, "unit_id"] = a["bodies"][0]
            b.loc[rows, "unit_name"] = a["new_name"]
        elif a["new_name"]:
            b.loc[rows, "unit_name"] = a["new_name"]
    return b
