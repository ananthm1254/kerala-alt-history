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
