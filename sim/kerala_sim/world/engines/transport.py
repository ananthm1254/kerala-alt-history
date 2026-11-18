"""Travel time by mode and taluk price wedges (T-0061; G-5, M-1). Annual (January), phase `public`, native from 1952-01 (off before: canon has no network).

The network is the inter-town graph of data/manual/network_1951.csv (road, rail, waterway; params/transport.yaml for the weak speeds and freight rates, A-TT-1 to A-TT-8). Each January
the shortest travel time between every pair of towns is recomputed: road speeds grow with the roads capacity index (T-0058, `~capacity.index["roads"]` ** 0.3, A-TT-9) and a road project
of the yaml adds its edge from its year. The rice wedge of a town = the cheapest freight from the port (Ernakulam) plus the access leg, as a share of the price of a tonne, then divided by
the population-weighted mean so the state price level (the CPI) is unchanged by construction.

Writes transport.matrix {label, hours: {from: {to: h}}, road_speed_mult} and transport.prices {label, raw, wedge (mean 1), spread (max / min), weights}.
"""
from __future__ import annotations

import functools

import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..kits import crops as ck
from ..kits import network as nw
from kerala_sim import yamlcache

ROAD_ELASTICITY = 0.3          # A-TT-9 (weak): speed on roads x roads capacity index ** 0.3


@functools.lru_cache(maxsize=None)
def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "transport.yaml"))


def node_weights(cfg: dict) -> dict[str, float]:
    """A-TT-8: the division's rural population share, split equally among its nodes."""
    sh = ck.division_shares()["rice"]
    per_div: dict[str, list] = {}
    for n, d in cfg["nodes"].items():
        per_div.setdefault(d, []).append(n)
    w = {n: float(sh[d]) / len(per_div[d]) for d, ns in per_div.items() for n in ns}
    tot = sum(w.values())
    return {n: v / tot for n, v in w.items()}


def scaled_cfg(cfg: dict, road_mult: float) -> dict:
    out = dict(cfg)
    out["speeds_kmh"] = {**cfg["speeds_kmh"], "road": {k: v * road_mult for k, v in cfg["speeds_kmh"]["road"].items()}}
    return out


def rice_wedges(cfg: dict, edges: list[dict]) -> tuple[dict, dict, dict]:
    """(raw wedge, normalised wedge, weights): raw = 1 + (freight + access leg) / rice price per tonne."""
    fr = nw.freight(edges, cfg, cfg["port"])
    access = cfg["access_miles"] * cfg["freight_rs_ton_mile"]["bullock_cart"]
    price = float(cfg["rice_rs_per_tonne"])
    raw = {n: 1.0 + (fr.get(n, float("inf")) + (0.0 if n == cfg["port"] else access)) / price for n in cfg["nodes"]}
    w = node_weights(cfg)
    mean = sum(w[n] * raw[n] for n in raw)
    return raw, {n: raw[n] / mean for n in raw}, w


class Transport(BaseEngine):
    key = "transport"
    cadence = frozenset({"A"})
    phase = "public"
    after = ("capacity",)
    reads = ("~capacity.index",)
    writes = ("transport.matrix", "transport.prices")
    posts = ()

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def edges_for(self, year: int, cfg: dict) -> list[dict]:
        edges = nw.load_edges()
        for p in cfg.get("projects") or []:
            if int(p["year"]) <= year:
                edges = nw.with_project(edges, p["a"], p["b"], p["km"])
        return edges

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        cfg = config()
        try:
            idx = float(world.get("~capacity.index", self.key)["roads"])
        except KeyError:
            idx = 1.0
        mult = idx ** ROAD_ELASTICITY
        c = scaled_cfg(cfg, mult)
        edges = self.edges_for(tick.year, cfg)
        hours = nw.times(edges, c)
        raw, wedge, w = rice_wedges(c, edges)
        spread = max(wedge.values()) / min(wedge.values())
        world.put("transport.matrix", {"label": tick.label, "hours": {a: {b: round(h, 4) for b, h in row.items()} for a, row in hours.items()}, "road_speed_mult": mult}, self.key)
        world.put("transport.prices", {"label": tick.label, "raw": {n: round(v, 6) for n, v in raw.items()}, "wedge": {n: round(v, 6) for n, v in wedge.items()},
                                       "spread": round(spread, 6), "weights": {n: round(v, 6) for n, v in w.items()}}, self.key)
        far = max(hours["Trivandrum"].values())
        return Result(indicators={"rice_price_spread": round(spread, 4), "travel_hours_trivandrum_mangalore": round(hours["Trivandrum"]["Mangalore"], 2),
                                  "travel_hours_max_from_trivandrum": round(far, 2)},
                      assumptions=["A-TT-1", "A-TT-2", "A-TT-3", "A-TT-4", "A-TT-5", "A-TT-6", "A-TT-7", "A-TT-8", "A-TT-9"])
