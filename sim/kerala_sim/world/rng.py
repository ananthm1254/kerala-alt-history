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
