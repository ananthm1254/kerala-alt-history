"""Moves between settlement classes (T-0063 item 1; D9 4.2, U01 U02). Pure functions; no World.

People move rural -> town and town -> city inside their taluk. The monthly rate is a response of a base rate to the expected-income gap: base x (job chance now over job chance
at the handover) ** elasticity, the job chance being 1 - the unemployment rate (Harris-Todaro: the urban wage premium is constant, so the gap moves with the chance of a job). Amenities,
the network of earlier movers and travel time (T-0061) are not wired (NEEDS-DATA); the age profile of movers is a weak step (A-MG-2). Everything is in params/migration.yaml.
"""
from __future__ import annotations

import numpy as np


def job_chance_factor(unemployment: float, unemployment_ref: float, elasticity: float) -> float:
    """(job chance / job chance at the handover) ** elasticity; 1.0 at the handover level."""
    chance = max(1e-6, 1.0 - float(unemployment))
    ref = max(1e-6, 1.0 - float(unemployment_ref))
    return (chance / ref) ** float(elasticity)


def monthly_rate(annual_rate: float, factor: float) -> float:
    """The share of the origin class that moves in a month: the annual rate over 12 times the factor, capped at 5%."""
    return min(0.05, max(0.0, float(annual_rate) / 12.0 * float(factor)))


def age_weights(n_ages: int, lo: int, hi: int, off_peak: float) -> np.ndarray:
    """A-MG-2: movers are young adults: weight 1 for ages lo..hi-1, `off_peak` elsewhere."""
    w = np.full(n_ages, float(off_peak))
    w[lo:hi] = 1.0
    return w


def mover_fractions(cell: np.ndarray, rate: float, w_age: np.ndarray) -> np.ndarray:
    """Fraction of each age of the origin class that moves, so that the total moved is `rate` x the origin class's people. `cell` is (A, S, C)."""
    base = cell.sum(axis=(1, 2))
    tot = float(base.sum())
    wbar = float((base * w_age).sum() / tot) if tot > 0.0 else 0.0
    if wbar <= 0.0:
        return np.zeros(len(w_age))
    return np.minimum(1.0, rate * w_age / wbar)
