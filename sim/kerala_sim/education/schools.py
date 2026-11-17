"""D24 E1-E2: the school and college year on the attainment stock (kerala_sim/education/stock.py).

Each June every stage s takes the cohort at its completion age a_s (params/education.yaml `stages`) to a target share at or
above s: T = q_s x (share at or above its parent level). Top-up form: persons move from exactly the parent level only when the
cohort is below T (A-ED-11), so the opening stock and the flows agree. q_s by birth cohort b:
  * literacy (none -> literate, ages 5..8 ramped): sigma(k_cell + slope x (b - opening year)), the opening's own cohort
    function by division x community x sex (A-ED-3), so the status quo continues the opening's trend exactly;
  * the stages above: the ratio of the cohort-tilted level split (A-ED-5/6) at or above s to at or above the parent;
  * then odds multipliers: places (teachers or seats against the pupils the base q would bring, A-ED-13), the stage's policy
    multiplier and the community's (levers, A-ED-14).
Enrolment by stage is the cohorts within the stage's age span who are on track (A-ED-12). Outturn is the persons moved.
"""
from __future__ import annotations

import numpy as np

LEVELS = ("none", "literate", "primary", "upper_primary", "secondary", "higher_secondary", "technical", "degree", "postgraduate")
GE = {1: [1, 2, 3, 4, 5, 6, 7, 8], 2: [2, 3, 4, 5, 6, 7, 8], 3: [3, 4, 5, 6, 7, 8], 4: [4, 5, 6, 7, 8], 5: [5, 7, 8], 6: [6],
      7: [7, 8], 8: [8]}
from .stock import PARENT
COMMS = ("savarna", "avarna", "bonded", "christian", "muslim")


def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def split_q(birth: int, op: dict) -> dict:
    """q_s for s >= 2 from the cohort-tilted split of the literate (A-ED-5, A-ED-6), with no age mask."""
    w = np.asarray(op["literate_split"], float).copy()
    w[3:] *= np.exp(float(op["level_cohort_slope"]) * (birth - 1934))
    full = np.concatenate([[0.0], w])                     # index by level
    G = {s: full[GE[s]].sum() for s in GE}
    G[0] = full.sum()
    return {s: (G[s] / G[PARENT[s]] if G[PARENT[s]] > 0 else 0.0) for s in range(2, 9)}


def k_array(ks: dict, slot_div: np.ndarray) -> np.ndarray:
    """(80, 2, 5): each slot's literacy cohort level k (division x sex x community) from the opening, Malabar's for the islands."""
    names = ("travancore", "cochin", "malabar", "canara", "malabar")
    K = np.zeros((len(slot_div), 2, 5))
    for i, d in enumerate(slot_div):
        if d < 0:
            continue
        for s in (0, 1):
            for c in range(5):
                K[i, s, c] = float(ks.get(f"{names[d]}|{c}|{s}", 0.0))
    return K


def stage_q(stage: int, birth: int, K: np.ndarray, op: dict, year0: int) -> np.ndarray:
    """(80, 2, 5) base q of a stage for cohort `birth`."""
    if stage == 1:
        return _sig(K + float(op["cohort_logit_slope"]) * (birth - year0))
    return np.full(K.shape, split_q(birth, op)[stage])


def apply_odds(q: np.ndarray, mult) -> np.ndarray:
    m = np.asarray(mult, float)
    return _sig(_logit(q) + np.log(np.maximum(m, 1e-9)))


def community_mult(stage_name: str, pol: dict) -> np.ndarray:
    cm = (pol.get("community_odds") or {})
    return np.array([float((cm.get(c) or {}).get(stage_name, 1.0)) if isinstance(cm.get(c), dict) else float(cm.get(c, 1.0))
                     for c in COMMS])


def enrolment(C: np.ndarray, year: int, K: np.ndarray, op: dict, year0: int, stages: dict, mult: dict | None = None) -> dict:
    """Pupils by stage name (persons): cohorts in the stage's span on track to finish it (A-ED-12). `mult`: stage -> odds factor
    (80, 2, 5) or scalar; the base when None."""
    N = C.sum(axis=-1)                                     # (80, 3, 101, 2, 5)
    out = {}
    for name, st in stages.items():
        if not st.get("span"):
            continue
        s = LEVELS.index(name)
        lo, hi = int(st["span"][0]), int(st["span"][1])
        tot = 0.0
        for a in range(lo, hi + 1):
            q = stage_q(s, year - a, K, op, year0)
            if mult and name in mult:
                q = apply_odds(q, mult[name])
            if s == 1:
                pool = N[:, :, a]
            else:
                pa = PARENT[s]
                if a >= int(stages.get(LEVELS[pa], {}).get("age", 0)):
                    pool = C[:, :, a][..., GE[pa]].sum(axis=-1) if pa > 0 else N[:, :, a]
                else:                                      # the parent stage is still ahead: its own base q
                    pool = N[:, :, a] * _chain_q(pa, year - a, K, op, year0)
            tot += float((pool * q[:, None]).sum())
        out[name] = tot
    return out


def _chain_q(level: int, birth: int, K, op, year0) -> np.ndarray:
    """P(reach at least `level`) for a cohort from the base chain (80, 1, 2, 5) -> broadcast over settlement."""
    p = np.ones(K.shape)
    lv = level
    path = []
    while lv > 0:
        path.append(lv)
        lv = PARENT[lv]
    for s in path:
        p = p * stage_q(s, birth, K, op, year0)
    return p[:, None]


def june(C: np.ndarray, year: int, K: np.ndarray, op: dict, year0: int, stages: dict, mult: dict,
         only: tuple | None = None) -> tuple[np.ndarray, np.ndarray]:
    """The year's completions. Returns the new C and the outturn (80, 3, 2, 5, 9) in persons. `only`: the stage names to run
    (the monthly literacy top-up, A-ED-11c, runs ("literate",))."""
    C = C.copy()
    out = np.zeros(C.shape[:2] + C.shape[3:])
    ramp_lo, ramp_hi = int(op["min_age"]), int(op["ramp_to_age"])
    for name, st in stages.items():
        if only is not None and name not in only:
            continue
        s = LEVELS.index(name)
        pa = PARENT[s]
        cu = int(op.get("catch_up", 3))                    # A-ED-11b
        ages = range(ramp_lo, ramp_hi + 1 + cu) if s == 1 else range(int(st["age"]), int(st["age"]) + 1 + cu)
        for a in ages:
            q = stage_q(s, year - a, K, op, year0)
            if name in mult:
                q = apply_odds(q, mult[name])
            if s == 1:
                q = q * float(np.clip((a - ramp_lo + 0.5) / (ramp_hi - ramp_lo), 0.0, 1.0))
            cell = C[:, :, a]                              # (80, 3, 2, 5, 9)
            Nn = cell.sum(axis=-1)
            pool = Nn if pa == 0 else cell[..., GE[pa]].sum(axis=-1)
            have = cell[..., GE[s]].sum(axis=-1)
            move = np.clip(q[:, None] * pool - have, 0.0, None)
            move = np.minimum(move, cell[..., pa])
            cell[..., pa] -= move
            cell[..., s] += move
            C[:, :, a] = cell
            out[..., s] += move
    return C, out
