"""Shared primitives for the round-12 cores (Neon's code-sharing map, built when an item first needs each; BRIEF section 14).
LagBuffer: a ring of monthly values with a lagged window mean (gestation lags); nerlove: one month of partial adjustment.
BoundedStock: S(t+1) = clip(S + in - out, lo, hi) that returns what was actually moved (conservation by construction).
Event engine and fiscal reclassifier: added with the first core that uses them."""
from __future__ import annotations

from collections import deque

import numpy as np


class LagBuffer:
    def __init__(self, n: int, fill: float = 1.0):
        self.q = deque([float(fill)] * n, maxlen=n)

    def push(self, x: float) -> None:
        self.q.append(float(x))

    def lagged_mean(self, lag: int, window: int = 12) -> float:
        """Mean of the `window` months that ended `lag` months ago (lag >= 0)."""
        a = list(self.q)
        hi = len(a) - lag
        lo = max(0, hi - window)
        return float(np.mean(a[lo:hi])) if hi > lo else float(a[0])


def nerlove(x: float, target: float, lam_year: float) -> float:
    """One month of partial adjustment toward the target at an annual speed lam_year."""
    return x + lam_year / 12.0 * (target - x)


class BoundedStock:
    def __init__(self, s: float, lo: float = 0.0, hi: float = np.inf):
        self.s, self.lo, self.hi = float(s), lo, hi

    def step(self, inflow: float, outflow: float) -> float:
        new = min(max(self.s + inflow - outflow, self.lo), self.hi)
        moved = new - self.s
        self.s = new
        return moved
