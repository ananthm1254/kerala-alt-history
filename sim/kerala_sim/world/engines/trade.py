"""T1 trade (sim/design/D36-trade.md, D27 phase 4), first cut. Phase `social`, after econ_m, imports, rbk_policy, monthly; deterministic.
Off to 1958, shadow from 1959-01 (params/world_modes.yaml).

Each month (A-TD-*, sim/ENGINES.md):
  fx        rupee per dollar index = the RBK peg rate (money's basket par is the base, 1.0 on its scale) (A-TD-3)
  exports   by econ_m's export line: world demand = world export volume of the good (data/world/world_export_year.csv, from 1961) over the
            opening; Kerala's share follows an Armington curve in its dollar price (home CPI over the opening / peg) for the differentiated
            lines (cashew, coir, fish, traditional and modern manufactures), constant for the price-takers; the line's T1 volume index and
            the gap to econ_m's own volume factor are published (A-TD-1, 4, 9)
  imports   by imports.py's goods: a quota (lever, share of the opening month's value; 0 = open) binds when demand at the world price exceeds
            it; the licence premium solves the Armington import share to the quota (bisection) (A-TD-11, 12)
  bop       exports (econ_m), imports (imports engine + the RBK sheet's imports), remittances (K2 when it runs), current account (A-TD-17)

  border    re-exports to India by good from India's wedge, the border cost and the 1957 import rules (A-TD-14, build B-import-rules)

Links (params/trade.yaml): `channels`; `fx_prices` (read by money's price block, A-TD-3b); `border` (the series; its reader in foreign is
not built). Not built yet (D36 section 9): the partner split, the cashew raw-nut supply rule, the links `exports`, `imports`,
`econ_supply`, `prod_export`, `c1_prices`, `duties`, `port_cost`, `informal`, `revenue`, `rbk_licences`, `world`, `politics`, `clearing`.
"""
from __future__ import annotations

import csv
import functools
import json
from pathlib import Path

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay

FILE = paths.SIM / "params" / "trade.yaml"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "trade", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


@functools.lru_cache(maxsize=None)
def world_volume() -> dict:
    out: dict = {}
    with open(paths.SIM / "data" / "world" / "world_export_year.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["world_qty_t"]:
                out.setdefault(r["good"], {})[int(r["year"])] = float(r["world_qty_t"])
    return out


def world_index(good: str, year: int, y0: int = 1961) -> float:
    s = world_volume().get(good) or {}
    if not s:
        return 1.0
    lo, hi = min(s), max(s)
    yy = min(max(year, lo), hi)
    b = s.get(max(y0, lo), s[lo])
    return s[yy] / b if b > 0 else 1.0


def armington_share(s0: float, rel_price: float, sigma: float) -> float:
    """A-TD-9: share at relative price p (1 at the opening): a p^(1-σ) / (a p^(1-σ) + 1 - a), a = s0."""
    x = s0 * rel_price ** (1.0 - sigma)
    return x / (x + 1.0 - s0)


def import_premium(m0: float, sigma: float, demand_ratio: float, quota_ratio: float) -> float:
    """A-TD-12: the premium π with demand_ratio x share(1+π) / m0 = quota_ratio (share falls with the landed price); 0 when it does not bind."""
    def share(pi):
        x = m0 * (1.0 + pi) ** (-sigma)
        return x / (x + 1.0 - m0)
    if quota_ratio <= 0 or demand_ratio * share(0.0) / m0 <= quota_ratio:
        return 0.0
    lo, hi = 0.0, 1.0
    while demand_ratio * share(hi) / m0 > quota_ratio and hi < 1e4:
        hi *= 2.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if demand_ratio * share(mid) / m0 > quota_ratio:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def reexports(imports_lakh: dict, border: dict) -> dict:
    """A-TD-14 (D36 3.2 step 7, build B-import-rules): re-exports to India by good, Rs lakh a month. No tariff either way (the treaty);
    gap = max(0, India's wedge on the good - Kerala's (0: no tariff schedule yet) - the border cost); enforcement = 1 for a good India
    bars while `rules_in_force` (trade.india_import_rules_1957), else `enforcement_other`; re-exports = reexport_k x gap x the month's
    imports of the good x (1 - enforcement). First cut: the scale is Kerala's own imports of the good, not India's demand for it."""
    barred = set(border.get("barred") or [])
    on = bool(int(float(border.get("rules_in_force", 0) or 0)))
    cost, k = float(border.get("cost", 0.0)), float(border.get("reexport_k", 0.0))
    other = float(border.get("enforcement_other", 0.0))
    wedge = border.get("india_wedge") or {}
    out = {}
    for g, v in imports_lakh.items():
        gap = max(0.0, float(wedge.get(g, 0.0) or 0.0) - cost)
        enf = 1.0 if (on and g in barred) else other
        out[g] = round(k * gap * float(v) * (1.0 - enf), 4)
    return out


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


class Trade(BaseEngine):
    key = "trade"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("econ_m", "imports", "rbk_policy", "abroad")
    reads = ("~econ_m.exports", "imports.month", "~rbk_policy.policy", "~econ.year", "~rbk.sheet", "abroad.month")
    writes = ("trade.fx", "trade.exports", "trade.imports", "trade.bop", "trade.border")
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        ex = _get(world, "~econ_m.exports", self.key, {}) or {}
        im = _get(world, "imports.month", self.key, {}) or {}
        ey = _get(world, "~econ.year", self.key, {}) or {}
        peg = float((_get(world, "~rbk_policy.policy", self.key, {}) or {}).get("peg_rate", 1.0) or 1.0)
        cpi = float(ey.get("cpi", 1.0) or 1.0)
        if self.st is None:
            self.st = {"cpi0": cpi, "peg0": peg, "lines0": {g: float(v.get("lakh", 0.0)) for g, v in (ex.get("lines") or {}).items()},
                       "goods0": dict(im.get("goods_lakh") or {}), "year0": tick.year}
        st = self.st
        fx = peg / st["peg0"]
        usd_price = (cpi / st["cpi0"]) / fx                       # Kerala's dollar price index of home goods (A-TD-9)
        lines = {}
        for g, v in (ex.get("lines") or {}).items():
            fa = (p.get("faostat") or {}).get(g)
            dem = world_index(fa, tick.year) / world_index(fa, st["year0"]) if fa else 1.0
            if int((p.get("differentiated") or {}).get(g, 0)):
                sig = float((p.get("sigma") or {}).get(g, p["sigma"]["default"]))
                s0 = float(p["opening_share"])
                share = armington_share(s0, usd_price, sig) / s0
            else:
                share = 1.0
            vol = dem * share
            lines[g] = {"world_demand_index": round(dem, 5), "share_index": round(share, 5), "volume_index": round(vol, 5),
                        "econ_m_volume_factor": round(float(v.get("volume_factor", 1.0) or 1.0), 5), "lakh": round(float(v.get("lakh", 0.0)), 3)}
        world.put("trade.fx", {"label": tick.label, "peg_rate": peg, "inr_per_usd_index": round(fx, 6), "usd_price_index": round(usd_price, 6)}, self.key)
        world.put("trade.exports", {"label": tick.label, "lines": lines}, self.key)
        ip = p["imports"]
        goods = {}
        for g, v in (im.get("goods_lakh") or {}).items():
            q = float((ip.get("quota_share") or {}).get(g, 0.0) or 0.0)
            v0 = float(st["goods0"].get(g, 0.0) or 0.0)
            prem = import_premium(float(ip["opening_share"]), float(ip["sigma_m"]), float(v) / v0 if v0 > 0 else 1.0, q) if v0 > 0 else 0.0
            goods[g] = {"lakh": round(float(v), 3), "quota_share": q, "premium": round(prem, 5)}
        world.put("trade.imports", {"label": tick.label, "goods": goods}, self.key)
        bd = p.get("border") or {}
        rex = reexports({g: x["lakh"] for g, x in goods.items()}, bd)
        world.put("trade.border", {"label": tick.label, "rules_in_force": int(float(bd.get("rules_in_force", 0) or 0)),
                                   "reexport_lakh": rex, "reexport_total_lakh": round(sum(rex.values()), 3)}, self.key)
        exp = float(ex.get("total_lakh", 0.0) or 0.0)
        imp = float(((_get(world, "~rbk.sheet", self.key, {}) or {}).get("imports_lakh")) or im.get("total_lakh", 0.0) or 0.0)
        rem = float((_get(world, "abroad.month", self.key, {}) or {}).get("remittance_lakh", 0.0) or 0.0)
        gdp_m = float(ey.get("gdp_crore", 0.0) or 0.0) * 100.0 / 12.0
        ca = exp - imp + rem
        bop = {"label": tick.label, "exports_lakh": round(exp, 2), "imports_lakh": round(imp, 2), "remittances_k2_lakh": round(rem, 2),
               "current_account_lakh": round(ca, 2), "current_account_pct_gdp": round(100.0 * ca / gdp_m, 3) if gdp_m > 0 else None}
        world.put("trade.bop", bop, self.key)
        prem_max = max([x["premium"] for x in goods.values()] or [0.0])
        return Result(indicators={"td_inr_usd_index": round(fx, 4), "td_usd_price_index": round(usd_price, 4), "td_licence_premium_max": round(prem_max, 4),
                                  "td_cashew_volume_index": (lines.get("cashew") or {}).get("volume_index"), "td_ca_lakh": round(ca, 1),
                                  "td_reexport_lakh": round(sum(rex.values()), 2)},
                      assumptions=["A-TD-1", "A-TD-3", "A-TD-4", "A-TD-9", "A-TD-11", "A-TD-12", "A-TD-14", "A-TD-17"])

    def save(self, folder: Path) -> None:
        if self.st is not None:
            Path(folder).mkdir(parents=True, exist_ok=True)
            (Path(folder) / "trade.json").write_text(json.dumps(self.st), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "trade.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
