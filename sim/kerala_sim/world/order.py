from __future__ import annotations

from .contract import BaseEngine, PHASES
from .errors import OrderError


def _phase_index(e: BaseEngine) -> int:
    phase = getattr(e, "phase", "")
    if not phase:
        return len(PHASES)
    if phase not in PHASES:
        raise OrderError(f"Engine '{e.key}' phase '{phase}' is not in PHASES: {PHASES}")
    return PHASES.index(phase)


def _sort_group(group_engines: list[BaseEngine]) -> list[BaseEngine]:
    """Topological order inside a single group using Kahn's algorithm."""
    keys = [e.key for e in group_engines]
    engine_map = {e.key: e for e in group_engines}

    in_deps: dict[str, set[str]] = {k: set() for k in keys}
    adj: dict[str, list[str]] = {k: [] for k in keys}

    for e in group_engines:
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


def sort(engines: list[BaseEngine]) -> list[BaseEngine]:
    """Topological order.
    1. Group by PHASES.index(e.phase).
    2. Inside a group, sort topologically as today.
    3. An unlagged read of a path whose owner is in a later phase raises OrderError ("lag it with ~").
    4. Engines with an empty phase are treated as one group after all the others, sorted as today.
    """
    engine_map = {e.key: e for e in engines}

    # 3. An unlagged read of a path whose owner is in a later phase raises OrderError ("lag it with ~").
    for e in engines:
        e_idx = _phase_index(e)
        for r in getattr(e, "reads", ()):
            if r.startswith("~"):
                continue
            a_key = r.split(".")[0]
            if a_key in engine_map and a_key != e.key:
                owner_eng = engine_map[a_key]
                owner_idx = _phase_index(owner_eng)
                if owner_idx > e_idx:
                    raise OrderError(
                        f"Engine '{e.key}' in phase '{getattr(e, 'phase', '')}' has unlagged read of "
                        f"'{r}' owned by '{a_key}' in later phase '{getattr(owner_eng, 'phase', '')}'. "
                        f"Lag it with ~ to break cross-phase dependency."
                    )

    # 1 & 4. Group by phase index (0 to len(PHASES))
    groups: dict[int, list[BaseEngine]] = {i: [] for i in range(len(PHASES) + 1)}
    for e in engines:
        groups[_phase_index(e)].append(e)

    # 2. Inside a group, sort topologically as today
    result: list[BaseEngine] = []
    for i in range(len(PHASES) + 1):
        if groups[i]:
            result.extend(_sort_group(groups[i]))

    return result
