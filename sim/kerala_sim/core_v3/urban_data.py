"""urban_data (V3-207): the taluk table of the urban core, keyed on the 80 slots (rows 0..75 are the 1961 taluks; 76..79 are empty slots for later taluk edits).
Reads sim/data/manual/urban_taluk.csv (built by tools/build_urban_taluk.py; every estimated value carries a source flag). Geography is a dated lookup only: a
division is `slot_division(year)`, never stored."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

CSV = Path(__file__).resolve().parents[2] / "data" / "manual" / "urban_taluk.csv"
N = 80


def haversine_km(lat, lon):
    la, lo = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    dla, dlo = la[:, None] - la[None, :], lo[:, None] - lo[None, :]
    a = np.sin(dla / 2) ** 2 + np.cos(la)[:, None] * np.cos(la)[None, :] * np.sin(dlo / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


class UrbanGeo:
    """Static taluk arrays on the 80 slots (inactive slots: zero area and population, far from everything)."""

    def __init__(self):
        t = pd.read_csv(CSV)
        n = len(t)
        self.n = n
        self.act = np.zeros(N, bool); self.act[:n] = True
        pad = lambda a, v=0.0: np.concatenate([np.asarray(a, float), np.full(N - n, v)])
        self.table = t
        self.name = list(t.taluk) + [""] * (N - n)
        self.hq = list(t.hq_town) + [""] * (N - n)
        self.area = pad(t.area_km2)
        self.lat, self.lon = pad(t.lat, 10.0), pad(t.lon, 76.0)
        self.zone = np.array(list(t.zone) + [""] * (N - n))
        self.coast = pad((t.zone == "Coast").astype(float))
        self.pop_file = pad(t.pop1961_file)
        self.u_file = pad(t.urban1961_file / t.pop1961_file)
        self.nonfarm_male = pad(t.nonfarm_male_1961_pct) / 100.0
        self.port_cargo = pad(t.port_cargo_1961_t)
        self.port_major = pad(t.port_major.astype(float))
        self.dist = haversine_km(self.lat, self.lon)                                 # straight-line km between headquarters towns
        far = ~self.act
        self.dist[far, :] = 1e4; self.dist[:, far] = 1e4
        np.fill_diagonal(self.dist, 0.0)
        self.by_name = {x: i for i, x in enumerate(self.name) if x}
        pm = (self.port_major > 0) | (self.port_cargo > 5e4)                         # ports counted for market access: intermediate or major, or over 50,000 t in 1960-61
        self.port_slots = np.where(pm & self.act)[0]
        self.port_w = self.port_cargo[self.port_slots] / max(float(self.port_cargo[self.port_slots].sum()), 1.0)

        self.rail_lines = self._rails()

    def _rails(self):
        """The railway lines of the Hydrogen round 5 file as ordered lists of slots (taluks in line order); status_1961 'none' lines are not open at the cutover."""
        p = CSV.parents[3] / "collab" / "core-v3" / "gemini" / "hydrogen-r5" / "railways.csv"
        out = []
        if not p.is_file():
            return out
        d = pd.read_csv(p)
        for _, r in d.iterrows():
            sl = [self.by_name[x.strip()] for x in str(r.taluks_2011).split(";") if x.strip() in self.by_name]
            out.append({"line": r.line, "slots": sl, "open_1961": str(r.gauge_1961) != "none"})
        return out
