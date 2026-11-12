"""Vote choice: a multinomial logit over the parties standing in each seat, with abstention.

For cell (s, c, k, l) and party p::

    U = - beta_dist * sum_a sal[a] * (X[a] - pos_p[a])^2          proximity on the six axes (salience-weighted)
        + beta_pid  * PID_p                                         party identification (running tally)
        + beta_tie  * tie_p[c]                                      community vote-bank ties
        + beta_inc  * (approval - 0.5) * in_government_p            retrospective / economic voting
        + beta_lead * leader_p + beta_org * log(org_p[s])           leader popularity, local organisation
        + beta_mov  * sum_m support_m * endorse_m,p                 movements' endorsements
        + beta_lang * lang_p[l] + beta_cand * [candidate's community == c]
        + alpha_p + alpha_p[division]                                unmodelled valence (fitted intercepts, A-PO-V8)
        + e_nat[p] + e_div[d, p] + e_comm[c, p] + e_seat[s, p]      correlated errors (Monte Carlo)

Shares are softmax(U) over standing parties. Turnout = logistic(tau0 + tau_iv * log sum exp U + tau_mob * mobilisation
+ tau_lit * (literacy - 0.5) + tau_close * closeness). Under FPTP, the constituency vote deserts non-viable candidates:
a candidate below the viability share (A-PO-V4) keeps only ``1 - theta * (1 - share / viability)`` of its sincere
weight. Under MMP the list vote is sincere, without the candidate term, and a share ``list_signal`` of a big party's
voters lend their list vote to its declared junior partner (A-PO-V5).
"""
from __future__ import annotations

import numpy as np

from .params import DIVS

NEG = -1e9


def utilities(st, parties: list, stand: np.ndarray, err: dict | None = None, candidate: bool = True,
              P: dict | None = None) -> np.ndarray:
    """``st``: the world's state arrays; ``stand`` (S, NP) bool. Returns U (S, C, K, L, NP)."""
    P = P or st.P
    X, sal = st.X, st.sal
    S, C, K, L, A = X.shape
    NP = len(parties)
    U = np.zeros((S, C, K, L, NP))
    for j, p in enumerate(parties):
        if p.pos is not None:
            d = ((X - p.pos[None, None, None, None, :]) ** 2 * sal).sum(-1)
            u = -P["beta_dist"] * d
        else:
            u = np.full((S, C, K, L), P["ind_utility"])
        u = u + P["beta_pid"] * st.PID.get(p.key, 0.0)
        u = u + P["beta_tie"] * p.tie[None, :, None, None]
        if p.in_gov:
            cg = getattr(st, "camp_G", None)               # T-0111 (A-PO-K6): the campaign's transient approval kick
            u = u + P["beta_inc"] * ((st.G if cg is None else st.G + cg) - 0.5)
        u = u + P["beta_lead"] * p.leader_pop
        if getattr(st, "covert", None):           # T-0079 J2: sponsored resources, scandal, and the CPK line among the propertied classes
            from .covert import alpha, line_penalty
            u = u + alpha(st, p.key)
            pen = line_penalty(st, p.key)
            if pen:
                u = u - pen * np.array([1.0, 0.0, 0.0, 0.0, 1.0, 1.0])[None, None, :, None]
        if getattr(p, "charisma", 0.0):           # T-0079 J1 (A-J1e): charisma, scaled by the voter's class grievance
            from .leaders import cfg
            u = u + cfg()["beta_char"] * p.charisma * 0.5 * (st.griev["wages"] + st.griev["land"])
        u = u + p.alpha + np.array([p.alpha_div.get(DIVS[d], 0.0) for d in st.E.div])[:, None, None, None]
        if p.pos is not None:
            u = u + P["beta_org"] * np.log(np.maximum(p.org_seat(st), 0.02))[:, None, None, None]
        for m in st.movements:
            if m.active and m.endorse.get(p.key):
                u = u + P["beta_mov"] * m.endorse[p.key] * m.support
        u = u + P["beta_lang"] * np.asarray(p.lang)[None, None, None, :]
        if candidate and getattr(st, "cand_comm", None) is not None and p.key in st.cand_comm:
            cc = st.cand_comm[p.key]          # (S,) community index of the party's candidate, -1 none
            match = (cc[:, None] == np.arange(C)[None, :]).astype(float)
            u = u + P["beta_cand"] * match[:, :, None, None]
        U[..., j] = u
    return add_err(st, U, err, stand)


def add_err(st, U0: np.ndarray, err: dict | None, stand: np.ndarray) -> np.ndarray:
    """Add the correlated error terms (and any ``local`` (S, NP) seat-party term) and mask parties not standing."""
    U = U0
    if err is not None:
        e = err["nat"][None, :] + err["div"][st.E.div] + err["seat"] + err.get("local", 0.0)       # (S, NP)
        U = U + e[:, None, None, None, :] + err["comm"][None, :, None, None, :]
    return np.where(stand[:, None, None, None, :], U, -1e9)


def softmax(U):
    m = U.max(-1, keepdims=True)
    e = np.exp(U - m)
    return e / e.sum(-1, keepdims=True), (m[..., 0] + np.log(e.sum(-1)))


def turnout(st, iv: np.ndarray, close: np.ndarray | None = None, P: dict | None = None) -> np.ndarray:
    P = P or st.P
    mob = np.zeros_like(st.G)
    for m in st.movements:
        if m.active:
            mob = mob + m.support * (0.5 + m.radicalism)
    z = P["tau0"] + P["tau_iv"] * iv + P["tau_mob"] * mob + P["tau_lit"] * (st.E.lit - 0.5)
    if close is not None:
        z = z + P["tau_close"] * close[:, None, None, None]
    return 1 / (1 + np.exp(-z))


def seat_votes(st, parties, stand, err=None, system="fptp", partner: dict | None = None, P=None,
               U0: np.ndarray | None = None, Ul0: np.ndarray | None = None):
    """Return dict with 'const' (S, NP) constituency votes, 'list' (S, NP) list votes (MMP), 'turnout' (S,),
    'shares_cell' (S,C,K,L,NP) constituency-vote shares."""
    P = P or st.P
    W = st.E.W
    U = add_err(st, U0, err, stand) if U0 is not None else utilities(st, parties, stand, err, candidate=True, P=P)
    sh, iv = softmax(U)
    pv = turnout(st, iv, None, P)
    voters = W * pv
    sincere = (voters[..., None] * sh).sum((1, 2, 3))
    tot = sincere.sum(1, keepdims=True)
    seat_sh = sincere / np.maximum(tot, 1e-9)
    close = 1 - np.abs(np.sort(seat_sh, 1)[:, -1] - np.sort(seat_sh, 1)[:, -2])
    pv = turnout(st, iv, close, P)
    voters = W * pv
    if system in ("fptp", "two_round", "mmp"):
        v = P["viability"]
        keep = np.where(seat_sh < v, 1 - P["strategic_theta"] * (1 - seat_sh / v), 1.0)
        keep = np.where(stand, keep, 0.0)
        e = sh * keep[:, None, None, None, :]
        sh_c = e / np.maximum(e.sum(-1, keepdims=True), 1e-12)
    else:
        sh_c = sh
    const = (voters[..., None] * sh_c).sum((1, 2, 3))
    out = {"const": const, "turnout": voters.sum((1, 2, 3)) / np.maximum(W.sum((1, 2, 3)), 1e-9), "shares_cell": sh_c,
           "voters": voters}
    if system == "mmp":
        allp = np.ones_like(stand, dtype=bool)
        Ul = add_err(st, Ul0, err, allp) if Ul0 is not None else utilities(st, parties, allp, err, candidate=False, P=P)
        shl, _ = softmax(Ul)
        lv = (voters[..., None] * shl).sum((1, 2, 3))
        if partner:
            keys = [p.key for p in parties]
            for big, small in partner.items():
                if big in keys and small in keys:
                    i, j = keys.index(big), keys.index(small)
                    moved = lv[:, i] * P["list_signal"]
                    lv[:, i] -= moved
                    lv[:, j] += moved
        out["list"] = lv
        out["shares_list_cell"] = shl
    return out
