"""D1 distribution (sim/design/D34-distribution.md, D27 phase 3), first cut: rice prices by place and season, and the ration system as an
explicit channel. Phase `social`, after agriculture and infra, monthly. Off to 1958, shadow from 1959-01 (params/world_modes.yaml).

Each month (A-DB-*, sim/ENGINES.md):
  places      the 11 network nodes; the rice price by node = the national price x the freight wedge from the port (infra.network when I1 runs,
              else the transport engine's 1951 network), by division as the population-weighted mean of its nodes (A-DB-1, A-DB-5)
  seasons     the competitive storage rule reduced to the national stock: from the last surplus month the price rises at the carrying cost
              (interest + loss + rent), and by a scarcity term when agriculture's stock is below its floor (A-DB-6); the lean-season rise is
              an output
  ration      cards (canon: universal since January 1957), fair price shops, an entitlement solved at the opening so the offtake equals
              0.6 x need (A-DB-14), uptake a logit on the open-market over issue price gap and income (A-DB-7), leakage (A-DB-8)
  the cap     `import_cap_binding`: agriculture's imports at its cap this month (D0, published in every run)

Links (params/distribution.yaml, each 9999 until the user sets a year): `ration_qty` (agriculture's ration quantity = D1's offtake share of
need instead of the lever food.ration.share) and `channels`. Not built yet (section 9 of D34): goods other than rice, gravity flows, margins,
hh_prices, c1_prices, prod_margins, location, food_need.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay
from .. import prices_link

FILE = paths.SIM / "params" / "distribution.yaml"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "distribution", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str):
    """The lagged value of `path` for a reader whose link `name` is live at `label`, else None (the A-LK-0 pattern)."""
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


def wedges_1951() -> dict:
    from . import transport as tr
    cfg = tr.config()
    _, wedge, _ = tr.rice_wedges(cfg, tr.Transport().edges_for(1958, cfg))
    return wedge


def seasonal(st: dict, p: dict, arrivals: float, open_demand: float, stock_months: float) -> float:
    """A-DB-6: the price index this month, before normalising. Carry months restart at a surplus month; the index rises at the monthly carrying
    cost, times a scarcity term below the floor."""
    s = p["storage"]
    if arrivals >= float(s["surplus_reset"]) * open_demand:
        st["carry"] = 0
    else:
        st["carry"] = st.get("carry", 0) + 1
    c = float(s["interest_rate"]) / 12.0 + float(s["loss_rate"]) + float(s["rent_rate"])
    fl = float(s["floor_months"])
    scarce = max(0.0, fl - stock_months) / fl
    return (1.0 + c) ** st["carry"] * (1.0 + float(s["scarcity_weight"]) * scarce)


def uptake(p: dict, a: float, gap: float, inc_r: float, reach: float) -> float:
    d = p["pds"]
    u = 1.0 / (1.0 + math.exp(-(a + float(d["uptake_gap_weight"]) * gap - float(d["uptake_income_weight"]) * math.log(max(inc_r, 1e-6)))))
    return u * (1.0 - float(d["distance_weight"]) * (1.0 - reach))


class Distribution(BaseEngine):
    key = "distribution"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("agriculture", "households", "infra")
    reads = ("agriculture.food", "agriculture.ration", "population.total", "~econ.year", "~infra.network", "~distribution.month", "~money.month",
             "~infra.month")   # D42 O10: declared (the import cap link reads it, distribution.py:168)
    writes = ("distribution.month", "distribution.pds")
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None

    def _open(self, world, p, food, rat, pop, inc) -> dict:
        d = p["pds"]
        need = float(food.get("need_t", 0.0))
        gap = self._gap(rat, food, 1.0)
        a = math.log(float(d["uptake_open"]) / (1.0 - float(d["uptake_open"]))) - float(d["uptake_gap_weight"]) * gap
        adults = pop * float(d["adult_share"])
        ent = float(d["open_offtake_share"]) * need * 1000.0 / max(adults * float(d["card_share"]) * float(d["uptake_open"]), 1.0)
        cards_hh = pop / float(d["hh_size"]) * float(d["card_share"])
        return {"a": a, "entitlement_kg": ent, "shops": cards_hh / float(d["hh_per_shop"]), "inc0": inc, "carry": 0, "idx_hist": [], "seasonal_hist": []}

    @staticmethod
    def _gap(rat, food, season_idx) -> float:
        cost, issue = float(rat.get("economic_cost_rs_maund", 0.0) or 0.0), float(rat.get("issue_price", 0.0) or 0.0)
        if cost <= 0 or issue <= 0:
            return 0.0
        return cost * (1.0 + float(food.get("open_market_premium", 0.0) or 0.0)) * season_idx / issue - 1.0

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        food = _get(world, "agriculture.food", self.key, {}) or {}
        rat = _get(world, "agriculture.ration", self.key, {}) or {}
        pop = float(_get(world, "population.total", self.key, 0.0) or 0.0)
        ey = _get(world, "~econ.year", self.key, {}) or {}
        inc = (float(ey.get("gdp_crore", 0.0) or 0.0) / max(prices_link.cpi_year(world, self.key, tick.year, ey, 1.0), 1e-9)) / max(pop, 1.0)      # A-D42-O03
        if self.st is None:
            self.st = self._open(world, p, food, rat, pop, inc)
        st, d = self.st, p["pds"]
        need = float(food.get("need_t", 0.0))
        # the ration (A-DB-7..9, 13, 14)
        cards_hh = pop / float(d["hh_size"]) * float(d["card_share"])
        target = cards_hh / float(d["hh_per_shop"])
        st["shops"] = min(target, st["shops"] + float(d["shop_build_per_month"])) if target > st["shops"] else target
        reach = min(1.0, st["shops"] / max(target, 1e-9))
        adults = pop * float(d["adult_share"])
        inc_r = inc / st["inc0"] if st["inc0"] else 1.0
        prev = (st["idx_hist"] or [1.0])[-1]
        gap = self._gap(rat, food, prev)
        u = uptake(p, st["a"], gap, inc_r, reach)
        offtake = st["entitlement_kg"] * adults * float(d["card_share"]) * u / 1000.0
        allot = offtake / (1.0 - float(d["leak_share"]))
        share = offtake / need if need > 0 else 0.0
        # the season (A-DB-6)
        arrivals = float(food.get("harvest_t", 0.0) or 0.0)
        open_dem = max(need - offtake, 1.0)
        raw = seasonal(st, p, arrivals, open_dem, float(food.get("stock_months", 0.0) or 0.0))
        st["seasonal_hist"] = (st["seasonal_hist"] + [raw])[-12:]
        idx = raw / (sum(st["seasonal_hist"]) / len(st["seasonal_hist"]))
        st["idx_hist"] = (st["idx_hist"] + [idx])[-12:]
        lean = max(st["idx_hist"]) / min(st["idx_hist"]) - 1.0
        # places (A-DB-1, A-DB-5)
        net = _get(world, "~infra.network", self.key, None)
        wedge = (net or {}).get("wedge") or st.get("w51")
        if wedge is None:
            wedge = st["w51"] = wedges_1951()
        from . import transport as tr
        nodes = tr.config()["nodes"]
        w = tr.node_weights(tr.config())
        by_div = {}
        for dv in p["divisions"]:
            ns = [n for n, x in nodes.items() if x == dv]
            tw = sum(w[n] for n in ns)
            by_div[dv] = round(sum(w[n] * float(wedge[n]) for n in ns) / tw, 6) if tw > 0 else 1.0
        disp = max(by_div.values()) / min(by_div.values())
        cap = float(food.get("imports_t", 0.0) or 0.0)
        binding = 1 if cap >= 59999.0 and float(food.get("stock_months", 9.0)) < 3.0 else 0
        im = getattr(world, "lag", {}).get("infra.month") if hasattr(world, "lag") else None
        if im and im.get("import_cap_t"):
            binding = 1 if cap >= float(im["import_cap_t"]) - 1.0 else binding
        pds = {"label": tick.label, "cards_hh": round(cards_hh, 0), "shops": round(st["shops"], 0), "reach": round(reach, 4),
               "entitlement_kg_adult_month": round(st["entitlement_kg"], 3), "uptake": round(u, 5), "offtake_t": round(offtake, 1),
               "allotment_t": round(allot, 1), "leakage_t": round(allot - offtake, 1), "offtake_share": round(share, 6), "price_gap": round(gap, 5)}
        world.put("distribution.pds", pds, self.key)
        month = {"label": tick.label, "rice_seasonal_index": round(idx, 5), "carry_months": st["carry"], "lean_season_rise_pct": round(100 * lean, 3),
                 "rice_relative_price": by_div, "price_dispersion": round(disp, 6), "import_cap_binding": binding,
                 "channels": {"rice_price_gap_pct": round(100 * gap, 3), "ration_offtake_share": round(share, 5), "price_dispersion": round(disp, 5),
                              "lean_season_rise_pct": round(100 * lean, 3), "import_cap_binding": binding}}
        world.put("distribution.month", month, self.key)
        return Result(indicators={"db_offtake_share": round(share, 4), "db_uptake": round(u, 4), "db_shops": round(st["shops"], 0),
                                  "db_rice_gap_pct": round(100 * gap, 2), "db_lean_rise_pct": round(100 * lean, 2), "db_seasonal_idx": round(idx, 4),
                                  "db_price_dispersion": round(disp, 4), "db_import_cap_binding": binding},
                      assumptions=["A-DB-1", "A-DB-5", "A-DB-6", "A-DB-7", "A-DB-8", "A-DB-9", "A-DB-13", "A-DB-14"])

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        Path(folder).mkdir(parents=True, exist_ok=True)
        (Path(folder) / "distribution.json").write_text(json.dumps(self.st, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "distribution.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
