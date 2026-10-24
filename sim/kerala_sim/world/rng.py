from __future__ import annotations

import zlib
import numpy as np


def stream(seed: int, year: int, key: str) -> np.random.Generator:
    return np.random.default_rng(
        np.random.SeedSequence([int(seed), int(year), zlib.crc32(key.encode("utf-8"))])
    )


class Streams:
    """One generator per (engine key, year), created on first use and then reused (carried across months)."""

    def __init__(self, seed: int):
        self.seed = seed
        self._g: dict[tuple[str, int], np.random.Generator] = {}

    def get(self, key: str, year: int) -> np.random.Generator:
        k = (key, year)
        if k not in self._g:
            self._g[k] = stream(self.seed, year, key)
        return self._g[k]

    def to_plain(self) -> dict:
        """JSON-plain state of every generator made so far (the bit generator's state, per (key, year)), so a
        snapshot can restore the draws exactly (rollback)."""
        return {
            "seed": int(self.seed),
            "generators": [
                {"key": k, "year": int(y), "state": _plain_state(g.bit_generator.state)}
                for (k, y), g in sorted(self._g.items())
            ],
        }

    @classmethod
    def from_plain(cls, d: dict) -> "Streams":
        s = cls(int(d["seed"]))
        for item in d.get("generators", []):
            g = stream(s.seed, int(item["year"]), item["key"])
            g.bit_generator.state = item["state"]
            s._g[(item["key"], int(item["year"]))] = g
        return s


def _plain_state(o):
    if isinstance(o, dict):
        return {k: _plain_state(v) for k, v in o.items()}
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return o
