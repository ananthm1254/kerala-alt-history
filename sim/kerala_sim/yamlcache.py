"""Parsed-YAML cache: each file is parsed once per process and parsed again only when it changes on disk (mtime and size).
Callers get a deep copy, so nothing they do can alter the cache. Profiling one 1953 seed (2026-11-02) found half its time in
re-parsing the same few parameter files every month; the cached run gives the identical World."""
from __future__ import annotations

import copy
import os
from pathlib import Path

import yaml

_CACHE: dict[str, tuple[tuple[int, int], object]] = {}


def load(path: Path | str):
    """yaml.safe_load of the file at `path` (UTF-8), from the cache when the file is unchanged."""
    key = os.path.abspath(path)
    st = os.stat(key)
    sig = (st.st_mtime_ns, st.st_size)
    hit = _CACHE.get(key)
    if hit is None or hit[0] != sig:
        hit = (sig, yaml.safe_load(Path(key).read_text(encoding="utf-8")))
        _CACHE[key] = hit
    return copy.deepcopy(hit[1])


def clear() -> None:
    _CACHE.clear()
