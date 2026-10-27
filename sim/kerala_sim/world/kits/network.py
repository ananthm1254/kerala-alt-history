"""Travel time and freight cost over a small inter-town network (T-0061). Pure functions; no World.

Edges come from data/manual/network_1951.csv (road, rail, waterway) with a length and, for rail, a speed. `times(edges, cfg)` is the shortest travel time in hours between every pair of
nodes over all modes (a mode change at a town costs `transfer_hours`); `freight(edges, cfg, src)` the cheapest freight (Rs per ton-mile x miles, the cheapest carrier on each leg) from `src`
to every node. Dijkstra on (node, mode) states.
"""
from __future__ import annotations

import csv
import heapq
from pathlib import Path

from ... import paths

KM_PER_MILE = 1.609344
CSV = paths.SIM / "data" / "manual" / "network_1951.csv"


def load_edges(path: Path | None = None) -> list[dict]:
    with open(path or CSV, encoding="utf-8", newline="") as fh:
        lines = [ln for ln in fh if not ln.startswith("#")]
    return [{"a": r["a"], "b": r["b"], "mode": r["mode"], "km": float(r["km"]), "kmh": float(r["kmh"]) if r["kmh"] else None, "tag": r["tag"]}
            for r in csv.DictReader(lines)]


def edge_speed(e: dict, cfg: dict) -> float:
    """km/h of the edge for people: the CSV speed, else the mode's people speed from the config."""
    if e["kmh"]:
        return e["kmh"]
    if e["mode"] == "rail":
        return float(cfg["speeds_kmh"]["rail"])
    return float(cfg["speeds_kmh"][e["mode"]][cfg["people"][e["mode"]]])


def _adj(edges: list[dict], modes: set[str] | None, cost) -> dict:
    adj: dict[str, list] = {}
    for e in edges:
        if modes is not None and e["mode"] not in modes:
            continue
        c = cost(e)
        adj.setdefault(e["a"], []).append((e["b"], e["mode"], c))
        adj.setdefault(e["b"], []).append((e["a"], e["mode"], c))
    return adj


def dijkstra(adj: dict, src: str, transfer: float = 0.0) -> dict[str, float]:
    """Least cost from src to every node; the state is (node, arriving mode); changing mode at a node adds `transfer`."""
    best: dict[tuple, float] = {}
    heap = [(0.0, src, None)]
    out: dict[str, float] = {}
    while heap:
        d, n, m = heapq.heappop(heap)
        if best.get((n, m), float("inf")) <= d:
            continue
        best[(n, m)] = d
        out[n] = min(out.get(n, float("inf")), d)
        for nb, mode, c in adj.get(n, []):
            nd = d + c + (transfer if (m is not None and mode != m) else 0.0)
            if best.get((nb, mode), float("inf")) > nd:
                heapq.heappush(heap, (nd, nb, mode))
    return out


def times(edges: list[dict], cfg: dict, modes: set[str] | None = None) -> dict[str, dict[str, float]]:
    """Hours between every pair of nodes (people), over `modes` (None = all) with the transfer time."""
    adj = _adj(edges, modes, lambda e: e["km"] / edge_speed(e, cfg))
    nodes = sorted({e["a"] for e in edges} | {e["b"] for e in edges})
    return {s: dijkstra(adj, s, float(cfg["transfer_hours"])) for s in nodes}


def freight_rate(e: dict, cfg: dict) -> float:
    """Rs per ton-mile of the cheapest goods carrier on the edge's infrastructure."""
    f = cfg["freight_rs_ton_mile"]
    return {"rail": f["rail"], "road": min(f["lorry"], f["bullock_cart"]), "waterway": f["country_boat"]}[e["mode"]]


def freight(edges: list[dict], cfg: dict, src: str) -> dict[str, float]:
    """Cheapest freight, Rs per ton, from src to every node."""
    adj = _adj(edges, None, lambda e: freight_rate(e, cfg) * e["km"] / KM_PER_MILE)
    return dijkstra(adj, src, 0.0)


def with_project(edges: list[dict], a: str, b: str, km: float, mode: str = "road") -> list[dict]:
    """The network with one more edge (a road built)."""
    return edges + [{"a": a, "b": b, "mode": mode, "km": float(km), "kmh": None, "tag": "project"}]
