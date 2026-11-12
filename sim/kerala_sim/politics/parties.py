"""Parties as agents (after Laver 2005; Lehrer & Schumacher 2018).

Each party has a position on the six axes, an activists' anchor, an adaptation rule, community ties, organisation by
division, a leader with a popularity score, a language plank and a front. Between elections:

* **Aggregator** moves toward ``(1 - a) * mean position of its supporters + a * anchor`` (A-PO-P3);
* **Hunter** repeats its last move if its support rose, otherwise turns to a random heading;
* **Sticker** never moves; **Predator** moves toward the largest party.
Every move is capped at ``party_step`` a year (A-PO-P2). Organisation grows with support and decays (A-PO-P*).

Splits and foundings are **proposals**, never applied silently: the split hazard rises with the spread of the party's
supporters and with time out of office; the founding hazard follows movement support that no party represents.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .params import AXES, COMMUNITIES, DIVS


@dataclass
class Party:
    key: str
    name: str
    short: str
    pos: np.ndarray | None                      # (A,) or None for independents
    anchor: np.ndarray | None = None
    rule: str = "aggregator"
    tie: np.ndarray = field(default_factory=lambda: np.zeros(len(COMMUNITIES)))
    lang: list = field(default_factory=lambda: [0.0, 0.0])
    org: dict = field(default_factory=lambda: {d: 0.3 for d in DIVS})
    leader: str = ""
    leader_pop: float = 0.0
    in_gov: bool = False
    founded: int = 0
    front: str | None = None
    active: bool = True
    years_out: int = 0
    last_move: np.ndarray = field(default_factory=lambda: np.zeros(len(AXES)))
    last_support: float = 0.0
    color: str = "#888888"
    alpha: float = 0.0                          # unmodelled valence (fitted intercept, A-PO-V8)
    alpha_div: dict = field(default_factory=dict)
    charisma: float = 0.0                       # T-0079 J1: the head's charisma, 0..1 (set by politics/leaders.py; saved only when non-zero)
    contested_seats: list | None = None         # T-0081: restrict party organisation and contest to these seat names
    contest_rule: dict | None = None            # T-0111 (A-PO-L4): {community, divisions, min_share}: stands only in those divisions' seats with that community share; saved only when set
    base_community: str | None = None           # T-0111 (A-PO-L1): the community a party draws on (org growth, community.py); saved only when set
    wings: dict | None = None                 # T-0111 (A-PO-W1): {name: {"pos": [6], "share": s, "label": str}}; None = no wings (saved only when set)

    def org_seat(self, st) -> np.ndarray:
        base = np.array([self.org.get(DIVS[d], 0.0) for d in st.E.div]) * st.seat_org.get(self.key, 1.0)
        if self.contested_seats is not None:
            mask = np.isin(st.E.seats["name"], self.contested_seats)
            base = np.where(mask, base, 0.0)
        return base

    def to_dict(self) -> dict:
        d = {k: getattr(self, k) for k in ("key", "name", "short", "rule", "lang", "org", "leader", "leader_pop",
                                           "in_gov", "founded", "front", "active", "years_out", "last_support", "color",
                                           "alpha", "alpha_div")}
        if self.charisma:
            d["charisma"] = round(float(self.charisma), 4)
        if self.contested_seats is not None:
            d["contested_seats"] = list(self.contested_seats)
        if self.contest_rule:
            d["contest_rule"] = self.contest_rule
        if self.base_community:
            d["base_community"] = self.base_community
        if self.wings:
            d["wings"] = {n: {**w, "pos": [round(float(x), 4) for x in w["pos"]]} for n, w in self.wings.items()}
        d["pos"] = None if self.pos is None else [round(float(x), 4) for x in self.pos]
        d["anchor"] = None if self.anchor is None else [round(float(x), 4) for x in self.anchor]
        d["tie"] = [round(float(x), 4) for x in self.tie]
        d["last_move"] = [round(float(x), 4) for x in self.last_move]
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Party":
        d = dict(d)
        for k in ("pos", "anchor"):
            d[k] = None if d.get(k) is None else np.array(d[k], float)
        d["tie"] = np.array(d["tie"], float)
        d["last_move"] = np.array(d.get("last_move", [0.0] * len(AXES)), float)
        if d.get("wings"):
            d["wings"] = {n: {**w, "pos": np.array(w["pos"], float)} for n, w in d["wings"].items()}
        return cls(**d)


def make_regional(c: dict, contested_seats: list[str] | None = None) -> Party:
    """T-0111 (generalises make_ttnc): a regional language party from a config dict {key, name, short, pos, rule, lang, org, alpha, alpha_div,
    founded, [wings]}. ``contested_seats`` limits its organisation and candidates to those seats."""
    pos = np.array(c["pos"], float)
    p = Party(key=c["key"], name=c["name"], short=c["short"], pos=pos, anchor=pos.copy(), rule=c.get("rule", "sticker"),
              lang=list(c["lang"]), org={d: float(c["org"].get(d, 0.0)) for d in DIVS}, alpha=float(c["alpha"]),
              alpha_div={k: float(v) for k, v in (c.get("alpha_div") or {}).items()}, founded=int(c["founded"]),
              contested_seats=contested_seats)
    if c.get("wings"):
        p.wings = wings_from_cfg(c["wings"], pos)
    return p


def wings_from_cfg(cfg: dict, base_pos: np.ndarray) -> dict:
    """{name: {pos (6), share, label}} from a config of {name: {pos: {axis: value}, share, label}}; axes not named keep the party's position."""
    out = {}
    for n, w in cfg.items():
        pos = np.array(base_pos, float)
        for ax, v in (w.get("pos") or {}).items():
            pos[AXES.index(ax)] = float(v)
        out[n] = {"pos": pos, "share": float(w["share"]), "label": w.get("label", n.replace("_", " "))}
    return out


# A-RG8: the TTNC's config, kept in code so the 1953-55 states do not depend on a yaml file
TTNC_CFG = {"key": "ttnc", "name": "Travancore Tamil Nadu Congress", "short": "TTNC", "pos": [0.0, 0.0, -0.7, 0.0, 0.5, 0.0],
            "rule": "sticker", "lang": [-5.0, 1.5], "org": {"travancore": 0.40, "cochin": 0.0, "malabar": 0.0, "canara": 0.0},
            "alpha": -0.415,      # A-RG8: fitted so that the TTNC takes 44.5% of the votes in its eleven seats on the 1953-01 state, the
                                  # share it took in the seats it contested in 1951-52 and 1954 (ENGINES.md); org is weak (0.40).
                                  # Refitted 2026-11-03 (-0.17 -> -0.415) on the corrected high-range language data (A-RG13)
            "alpha_div": {"cochin": -50.0, "malabar": -50.0, "canara": -50.0}, "founded": 1945}


def make_ttnc(contested_seats: list[str] | None = None) -> Party:
    """T-0081 item 3 (D2): Travancore Tamil Nadu Congress (TTNC). Real regional party, founded 1945."""
    return make_regional(TTNC_CFG, contested_seats)


def supporter_stats(st, j: int, shares: np.ndarray, voters: np.ndarray):
    """Mean and spread of party j's supporters' positions; its national support."""
    w = voters * shares[..., j]
    tot = w.sum()
    if tot <= 0:
        return None, 0.0, 0.0
    mean = (st.X * w[..., None]).sum((0, 1, 2, 3)) / tot
    var = ((st.X - mean) ** 2 * w[..., None]).sum((0, 1, 2, 3)) / tot
    return mean, float(np.sqrt(var[[0, 2]].mean())), float(tot / voters.sum())


def adapt(p: Party, st, j: int, shares, voters, rng, P, dt: float = 1.0, largest: "Party | None" = None):
    if p.pos is None or not p.active:
        return
    mean, spread, sup = supporter_stats(st, j, shares, voters)
    step = P["party_step"] * dt
    move = np.zeros_like(p.pos)
    if p.rule == "aggregator" and mean is not None:
        tgt = (1 - P["party_anchor"]) * mean + P["party_anchor"] * (p.anchor if p.anchor is not None else p.pos)
        move = tgt - p.pos
    elif p.rule == "hunter":
        move = p.last_move if sup >= p.last_support and np.linalg.norm(p.last_move) > 0 else rng.normal(0, 1, len(p.pos))
    elif p.rule == "predator" and largest is not None and largest.pos is not None and largest is not p:
        move = largest.pos - p.pos
    n = np.linalg.norm(move)
    if n > step:
        move = move / n * step
    p.pos = np.clip(p.pos + move, -1, 1)
    p.last_move = move
    p.last_support = sup
    for d_i, d in enumerate(DIVS):
        m = st.E.div == d_i
        if m.any():
            w = voters[m] * shares[m][..., j]
            local = w.sum() / max(voters[m].sum(), 1e-9)
            p.org[d] = float(np.clip(p.org[d] + dt * (P["org_growth"] * local * 4 - P["org_decay"] * p.org[d]), 0.02, 1.0))
    return spread, sup


def split_hazard(p: Party, spread: float, P: dict, h0: float | None = None) -> float:
    if p.pos is None:
        return 0.0
    h = (P["split_h0"] if h0 is None else h0) * np.exp(P["split_k"] * (spread - 0.35)) * (1.5 if p.years_out >= 4 else 1.0)
    return float(min(0.5, h))
