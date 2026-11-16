"""Levers (CLAUDE.md conventions, user 2026-11-16): an engine's own parameter dict, overlaid with the dated params of a prefix.

A lever `<prefix>.<key>.<key>...` in policy/params/*.yaml replaces that key of the engine's dict from the month of its first change. Only a
lever with a change in force acts: its `default` mirrors the engine's file at the time the lever list was generated and is informational, so
later edits to the engine's own file are not shadowed by stale defaults. Keys that are ids with dots (technique ids such as `paddy.hyv`) are
matched greedily: at each level the longest run of path segments that is a key of the current dict (or of an `open` map) is taken.
"""
from __future__ import annotations

import copy


def _set(d: dict, segs: list[str], value, open_maps: tuple[str, ...]) -> bool:
    node, i = d, 0
    while i < len(segs):
        if not isinstance(node, dict):
            return False
        hit = None
        for j in range(len(segs), i, -1):                  # the longest run of segments that names a key here
            k = ".".join(segs[i:j])
            if k in node:
                hit = (k, j)
                break
        if hit is None:
            if i > 0 and segs[i - 1] in open_maps:
                hit = (".".join(segs[i:]), len(segs))      # an open map (ids): the rest of the path is one new key
            else:
                return False
        k, j = hit
        if j == len(segs):
            node[k] = value
            return True
        node, i = node[k], j
    return False


def overlay(par: dict, tree, prefix: str, label: str, open_maps: tuple[str, ...] = ()) -> tuple[dict, list[str]]:
    """A copy of `par` with every `prefix.*` lever that has a change in force at `label`; and the list of paths applied.
    `tree` is the params engine's ParamTree (None: `par` unchanged). A path that names no key of `par` (and no open map) is skipped
    and reported with a leading '!'."""
    if tree is None:
        return par, []
    out, applied = None, []
    pre = prefix + "."
    for path, p in tree.params.items():
        if not path.startswith(pre) or not p.changes or min(c.start for c in p.changes) > label:
            continue
        if out is None:
            out = copy.deepcopy(par)
            for m in open_maps:
                out.setdefault(m, {})
        ok = _set(out, path[len(pre):].split("."), tree.value(path, label), open_maps)
        applied.append(path if ok else "!" + path)
    return (out if out is not None else par), applied
