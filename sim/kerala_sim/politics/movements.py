"""Political movements (after Victoria 3's support / radicalism, with Bass diffusion).

A movement has an issue (a grievance stock it feeds on), a position (the axes it pulls opinion along; NaN = indifferent),
a demand (the policy that settles it), support by cell (share of the cell's adults who back it), radicalism (0-1),
organisation, endorsements (parties it backs) and a status.

Each step of length dt (years)::

    f      = 1 / (1 + exp(-8 (G_issue - tau)))                                  grievance makes people receptive
    S_net  = 0.5 * seat mean support + 0.5 * the community's national support    neighbours and kin
    dS     = dt * [(p + q S_net)(1 - S) f  -  decay * S (1 - f)  -  coopt * S * conceded]
    r*     = clip(r0 + rg * G_supporters + rrep * repression + runmet * years unmet + rlegit * (legit_mult - 1))
    r     <- r + (r* - r)(1 - exp(-dt / rtau))

Effects (applied by sentiment.py, vote.py and world.py): members' opinions move toward the movement's position; the
issue's axes gain salience; endorsed parties gain utility; members turn out more; support x radicalism raises unrest
hazards (strikes, agitations, riots), which the engine proposes rather than enacts. Conceding the demand relieves the
grievance, speeds the movement's decline (co-optation) and credits the governing parties; repression cuts support
for a while but raises radicalism and grievance.

New movements emerge with hazard ``h0 * max(0, G90 - tau)^gamma`` per issue (G90: the 90th percentile of the issue's
grievance across adults) when no active movement holds the issue; the draw is a **proposal**.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .params import AXES

TEMPLATES = {   # A-PO-M6: default movement for an issue (name, position on AXES; NaN = indifferent)
    "land": ("Land to the Tiller movement", [0.8, np.nan, np.nan, np.nan, np.nan, np.nan]),
    "wages": ("Labour movement", [0.8, 0.3, np.nan, -0.3, np.nan, -0.4]),
    "prices": ("Food and prices agitation", [0.5, np.nan, np.nan, np.nan, np.nan, np.nan]),
    "jobs": ("Unemployed youth movement", [0.4, 0.3, np.nan, np.nan, np.nan, np.nan]),
    "caste": ("Caste justice movement", [0.3, 0.8, -0.2, np.nan, np.nan, np.nan]),
    "language": ("Language rights movement", [np.nan, np.nan, -0.7, np.nan, np.nan, np.nan]),
    "religion": ("Community schools and faith defence movement", [-0.2, -0.7, -0.5, 0.3, np.nan, 0.4]),
    "corruption": ("Clean government movement", [np.nan, 0.2, 0.3, np.nan, np.nan, np.nan]),
    "crown": ("Republican movement", [np.nan, 0.3, np.nan, -0.9, np.nan, np.nan]),
    "india": ("Indian union movement", [np.nan, np.nan, np.nan, np.nan, 0.8, np.nan]),
}


@dataclass
class Movement:
    key: str
    name: str
    issue: str
    pos: np.ndarray
    support: np.ndarray                 # (S, C, K, L)
    radicalism: float = 0.2
    org: float = 0.2
    demand: str = ""
    endorse: dict = field(default_factory=dict)
    status: str = "active"
    founded: int = 0
    unmet_years: float = 0.0
    repression: float = 0.0
    conceded: bool = False
    divisions: list | None = None        # restrict to these divisions (index list); None = everywhere
    seats: list | None = None            # restrict to these seat indices; None = everywhere
    languages: list | None = None        # T-0081 r2: restrict to these language cells (index list); None = all languages
    language_share: float | None = None  # T-0111 (A-RG19): the movement's people are only this fraction of its language cells (Kannada speakers within "other"); saved only when set

    def target_mask(self, st) -> np.ndarray:
        """(S, C, K, L) 0/1 mask of the movement's own target population (its seats or divisions, and its language cells)."""
        S, C, K, L = st.G.shape[:4]
        m = np.ones((S, C, K, L))
        if self.seats is not None:
            m = m * np.isin(np.arange(S), self.seats)[:, None, None, None]
        elif self.divisions is not None:
            m = m * np.isin(st.E.div, self.divisions)[:, None, None, None]
        if self.languages is not None:
            m = m * np.isin(np.arange(L), self.languages)[None, None, None, :]
        return m

    def own_support(self, st) -> float:
        """T-0081 r2: support among the movement's own target population (adult-weighted mean over its target cells)."""
        w = st.E.W * self.target_mask(st)
        own = float((self.support * w).sum() / max(w.sum(), 1e-9))
        return own / self.language_share if self.language_share else own        # cell support is a share of the cell: per head of its own people it is larger

    @property
    def active(self) -> bool:
        return self.status == "active"

    def national(self, W) -> float:
        return float((self.support * W).sum() / W.sum())

    def to_dict(self) -> dict:
        d = {"key": self.key, "name": self.name, "issue": self.issue,
             "pos": [None if np.isnan(x) else float(x) for x in self.pos], "radicalism": self.radicalism,
             "org": self.org, "demand": self.demand, "endorse": self.endorse, "status": self.status,
             "founded": self.founded, "unmet_years": self.unmet_years, "repression": self.repression,
             "conceded": self.conceded, "divisions": self.divisions}
        if self.seats is not None:
            d["seats"] = list(self.seats)
        if self.languages is not None:
            d["languages"] = list(self.languages)
        if self.language_share:
            d["language_share"] = self.language_share
        return d

    @classmethod
    def from_dict(cls, d: dict, support: np.ndarray) -> "Movement":
        d = dict(d)
        d["pos"] = np.array([np.nan if x is None else x for x in d["pos"]], float)
        return cls(support=support, **d)


def step(m: Movement, st, dt: float, P: dict, legitimacy: float = 1.0):
    if not m.active:
        return
    G = st.griev[m.issue]
    W = st.E.W
    f = 1 / (1 + np.exp(-8 * (G - P["mov_tau"])))
    seat_mean = (m.support * W).sum((1, 2, 3)) / np.maximum(W.sum((1, 2, 3)), 1e-9)
    comm_mean = (m.support * W).sum((0, 2, 3)) / np.maximum(W.sum((0, 2, 3)), 1e-9)
    s_net = 0.5 * seat_mean[:, None, None, None] + 0.5 * comm_mean[None, :, None, None]
    S = m.support
    boost = 1.0
    if getattr(st, "leaders", None):          # T-0079 J1 (A-J1f): the charisma of the endorsed parties' leaders raises imitation
        from .leaders import cfg
        boost += cfg()["bass_char"] * sum(m.endorse.get(p.key, 0.0) * getattr(p, "charisma", 0.0) for p in st.parties if p.active)
    dS = dt * ((P["mov_p"] * m.org + P["mov_q"] * s_net) * boost * (1 - S) * f - P["mov_decay"] * S * (1 - f)
               - (P["mov_coopt"] * S if m.conceded else 0.0))
    if m.repression > 0:
        dS -= dt * 0.5 * m.repression * S
    S = np.clip(S + dS, 0.0, 0.95)
    if m.seats is not None:
        mask = np.isin(np.arange(st.S), m.seats)[:, None, None, None]
        S = np.where(mask, S, 0.0)
    elif m.divisions is not None:
        mask = np.isin(st.E.div, m.divisions)[:, None, None, None]
        S = np.where(mask, S, 0.0)
    if m.languages is not None:                 # T-0081 r2: a language movement lives only in its own language cells
        S = np.where(np.isin(np.arange(S.shape[3]), m.languages)[None, None, None, :], S, 0.0)
    m.support = S
    w = S * W
    g_sup = float((G * w).sum() / max(w.sum(), 1e-9))
    r_t = np.clip(P["mov_r0"] + P["mov_rg"] * g_sup + P["mov_rrep"] * m.repression + P["mov_runmet"] * m.unmet_years
                  + P["mov_rlegit"] * (legitimacy - 1.0), 0.0, 1.0)
    m.radicalism = float(m.radicalism + (r_t - m.radicalism) * (1 - np.exp(-dt / P["mov_rtau"])))
    m.repression *= np.exp(-dt / 2.0)
    if not m.conceded:
        m.unmet_years += dt
    m.org = float(np.clip(m.org + dt * (0.1 * m.national(W) - 0.02 * m.org), 0.02, 1.0))
    if m.national(W) < 0.003 and m.founded and m.conceded:
        m.status = "won"
    elif m.national(W) < 0.002 and m.unmet_years > 10:
        m.status = "faded"


def emergence_hazard(issue: str, st, P: dict) -> float:
    G = st.griev[issue]
    W = st.E.W.ravel()
    g = G.ravel()
    o = np.argsort(g)
    cw = np.cumsum(W[o]) / W.sum()
    g90 = float(g[o][np.searchsorted(cw, 0.9)])
    return float(P["mov_h0"] * max(0.0, g90 - P["mov_tau"]) ** P["mov_gamma"])


def new_movement(key: str, issue: str, st, year: int, name: str | None = None, pos=None, seed_support: float = 0.02,
                 target: np.ndarray | None = None) -> Movement:
    nm, p = TEMPLATES[issue]
    sup = np.zeros_like(st.G)
    G = st.griev[issue]
    sup = seed_support * np.clip(G / max(G.max(), 1e-9), 0, 1)
    if target is not None:
        sup = sup * target
    return Movement(key=key, name=name or nm, issue=issue, pos=np.array(pos if pos is not None else p, float),
                    support=sup, founded=year)
