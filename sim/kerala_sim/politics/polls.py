"""Synthetic opinion polls: the true vote intention (sincere constituency-vote shares without the seat error terms)
plus sampling error (n, multinomial) and a house effect per pollster (A-PO-L*). Before a polling body exists in canon
(``poll_from``), only a "sentiment index" (approval, movement strength, intention) is reported, not a poll.
"""
from __future__ import annotations

import numpy as np


def intention(st) -> dict:
    """National vote intention among likely voters, by party key."""
    from . import vote
    stand = np.ones((len(st.E.seats), len(st.parties)), bool)
    for j, p in enumerate(st.parties):
        if not p.active:
            stand[:, j] = False
    out = vote.seat_votes(st, st.parties, stand, None, system="pr")
    tot = out["const"].sum()
    return {p.key: float(out["const"][:, j].sum() / tot) for j, p in enumerate(st.parties) if p.active}


def poll(st, rng, pollster: str = "Kerala Institute of Public Opinion", n: int | None = None, house: dict | None = None) -> dict:
    P = st.P
    n = n or P["poll_n"]
    true = intention(st)
    keys = list(true)
    pr = np.array([true[k] for k in keys])
    hs = house or {k: float(rng.normal(0, P["poll_house_sd"])) for k in keys}
    pr = np.clip(pr + np.array([hs.get(k, 0.0) for k in keys]), 1e-4, 1)
    pr /= pr.sum()
    draw = rng.multinomial(n, pr) / n
    return {"pollster": pollster, "n": n, "year": st.year, "shares": dict(zip(keys, map(float, draw))),
            "approval": float((st.G * st.E.W).sum() / st.E.W.sum())}
