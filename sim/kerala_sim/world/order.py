from __future__ import annotations

from .contract import BaseEngine
from .errors import OrderError


def sort(engines: list[BaseEngine]) -> list[BaseEngine]:
    """Topological order. Edge A -> B if B reads (no \"~\") a path whose engine key (first part) is A, or B.after
    contains A. Reads of keys not among the engines are ignored. Kahn's algorithm; when several engines are ready,
    take them in their input order (stable). On a cycle raise OrderError listing the engines left, with the hint
    'use a \"~\" lagged read to break the cycle'."""
    keys = [e.key for e in engines]
    engine_map = {e.key: e for e in engines}

    in_deps: dict[str, set[str]] = {k: set() for k in keys}
    adj: dict[str, list[str]] = {k: [] for k in keys}

    for e in engines:
        k = e.key
        for r in getattr(e, "reads", ()):
            if r.startswith("~"):
                continue
            a_key = r.split(".")[0]
            if a_key in engine_map and a_key != k:
                in_deps[k].add(a_key)
        for a_key in getattr(e, "after", ()):
            if a_key in engine_map and a_key != k:
                in_deps[k].add(a_key)

    for k, deps in in_deps.items():
        for dep in deps:
            adj[dep].append(k)

    in_degree = {k: len(deps) for k, deps in in_deps.items()}
    ready = [k for k in keys if in_degree[k] == 0]
    result: list[str] = []

    while ready:
        u = ready.pop(0)
        result.append(u)
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                ready.append(v)
                ready.sort(key=lambda x: keys.index(x))

    if len(result) < len(keys):
        remaining = [k for k in keys if k not in result]
        raise OrderError(
            f"Cycle detected among engines: {remaining}. Use a '~' lagged read to break the cycle."
        )

    return [engine_map[k] for k in result]
