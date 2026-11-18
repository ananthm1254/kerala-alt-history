"""Parsed-YAML cache: each file is parsed once per process and parsed again only when it changes on disk (mtime and size).
Callers get a deep copy, so nothing they do can alter the cache. Profiling one 1953 seed (2026-11-02) found half its time in
re-parsing the same few parameter files every month; the cached run gives the identical World. 2026-11-18: every
`yaml.safe_load(<path>.read_text())` in kerala_sim now comes here (a 1959-60 profile with all D23/D24 links on spent 42% of its time
re-parsing), files are parsed by libyaml's C parser when installed (the same SafeLoader constructors, so the same objects), and the copy
handed out is a pickle round trip (about 2x cheaper than copy.deepcopy on the params files, the same plain-data result, shared references kept)."""
from __future__ import annotations

import os
import pickle
from pathlib import Path

import yaml

_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

_CACHE: dict[str, tuple[tuple[int, int], object]] = {}


def load(path: Path | str):
    """yaml.safe_load of the file at `path` (UTF-8), from the cache when the file is unchanged."""
    key = os.path.abspath(path)
    st = os.stat(key)
    sig = (st.st_mtime_ns, st.st_size)
    hit = _CACHE.get(key)
    if hit is None or hit[0] != sig:
        hit = (sig, pickle.dumps(yaml.load(Path(key).read_text(encoding="utf-8"), Loader=_LOADER), pickle.HIGHEST_PROTOCOL))
        _CACHE[key] = hit
    return pickle.loads(hit[1])


def clear() -> None:
    _CACHE.clear()
