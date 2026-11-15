"""ProdState: the establishments (struct of arrays) and the market state of the production layer (D20 section 2).

Establishment arrays, one entry per named works or bin of identical units:
    good, tech, div, owner (int) . n (count of units) . cap (capacity per unit, Rs lakh at 1958 prices a year)
    z (efficiency, learning and cluster) . loss (consecutive loss years) . vint (year the capacity was installed or
    last converted) . name ("" for a bin)
Saved as JSON (small: a few hundred to a few thousand rows).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

EST_INT = ("good", "tech", "div", "owner", "loss", "vint")
EST_FLOAT = ("n", "cap", "z")


@dataclass
class ProdState:
    year: int
    est: dict                       # name -> array (EST_INT, EST_FLOAT) plus "name": list[str]
    p: np.ndarray                   # (G,) prices, 1958 = 1
    W: float                        # nominal earnings index, 1958 = 1
    cal: dict = field(default_factory=dict)   # calibration constants (base vectors, sector scalars); never changed by step
    cum: np.ndarray | None = None   # (T,) cumulative output by technique (learning)
    hist: dict = field(default_factory=dict)  # last year's outputs needed by the next step (q, absorption, profit rate)

    @property
    def E(self) -> int:
        return len(self.est["n"])

    def capacity(self) -> np.ndarray:
        e = self.est
        return e["n"] * e["cap"] * e["z"]

    def add(self, good: int, tech: int, div: int, owner: int, n: float, cap: float, z: float, vint: int, name: str = "") -> int:
        e = self.est
        for k, v in (("good", good), ("tech", tech), ("div", div), ("owner", owner), ("loss", 0), ("vint", vint)):
            e[k] = np.append(e[k], int(v))
        for k, v in (("n", n), ("cap", cap), ("z", z)):
            e[k] = np.append(e[k], float(v))
        e["name"] = list(e["name"]) + [name]
        return self.E - 1

    def find_bin(self, good: int, tech: int, div: int, owner: int) -> int:
        e = self.est
        m = (e["good"] == good) & (e["tech"] == tech) & (e["div"] == div) & (e["owner"] == owner) & (np.array([x == "" for x in e["name"]]))
        idx = np.where(m)[0]
        return int(idx[0]) if len(idx) else -1

    def compact(self, eps: float = 1e-9) -> None:
        """Drop bins with no capacity left (named works stay, with n = 0, so their history is kept)."""
        e = self.est
        keep = (e["n"] * e["cap"] > eps) | np.array([x != "" for x in e["name"]])
        for k in EST_INT + EST_FLOAT:
            e[k] = e[k][keep]
        e["name"] = [x for x, k in zip(e["name"], keep) if k]

    def copy(self) -> "ProdState":
        import copy
        return copy.deepcopy(self)

    # ---- save / load
    def to_json(self) -> dict:
        def enc(v):
            if isinstance(v, np.ndarray):
                return {"__nd__": v.tolist()}
            if isinstance(v, dict):
                return {k: enc(x) for k, x in v.items()}
            if isinstance(v, (np.floating, np.integer)):
                return v.item()
            return v
        return {"year": self.year, "est": enc(self.est), "p": enc(self.p), "W": self.W, "cal": enc(self.cal),
                "cum": enc(self.cum), "hist": enc(self.hist)}

    @classmethod
    def from_json(cls, d: dict) -> "ProdState":
        def dec(v):
            if isinstance(v, dict) and "__nd__" in v:
                return np.array(v["__nd__"])
            if isinstance(v, dict):
                return {k: dec(x) for k, x in v.items()}
            return v
        est = dec(d["est"])
        for k in EST_INT:
            est[k] = np.asarray(est[k], dtype=int)
        for k in EST_FLOAT:
            est[k] = np.asarray(est[k], dtype=float)
        return cls(year=int(d["year"]), est=est, p=dec(d["p"]), W=float(d["W"]), cal=dec(d["cal"]),
                   cum=dec(d["cum"]), hist=dec(d["hist"]))

    def save(self, path: Path) -> None:
        Path(path).write_text(json.dumps(self.to_json()), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "ProdState":
        return cls.from_json(json.loads(Path(path).read_text(encoding="utf-8")))
