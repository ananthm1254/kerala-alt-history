"""Export promotion (T-0079 item 4, J4). Pure functions. The stock S (Rs lakh) is built by the board's spending and decays; its saturating effect
x = S / (S + half_stock) raises Kerala's share of Western demand (a demand multiplier by econ_m sector, larger for processed goods) and the price premium of goods the
commodities engine prices. The gains reach firms first; wages follow value in econ_m, and J1's boom-gap compares the two. Weak (A-J4a..f)."""
from __future__ import annotations

from functools import lru_cache

import yaml

from ... import paths
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "export_promo.yaml"


@lru_cache(maxsize=1)
def cfg() -> dict:
    return dict(yamlcache.load(PATH)["values"])


def cfg_at(label: str) -> dict:
    """T-0125 F3 (A-IN16): from `manufactures.from` the board is widened to manufactures (tyres, cloth, rubber goods): `extra_annual_lakh` more a year and a modern-manufacturing
    demand ceiling. Before that month (and in every approved year) this is `cfg()` itself."""
    c = cfg()
    m = (c.get("later") or {}).get("manufactures")
    if not m or "from" not in m or label < str(m["from"]):
        return c
    out = dict(c)
    out["annual_lakh"] = float(c["annual_lakh"]) + float(m["extra_annual_lakh"])
    out["demand_ceiling"] = {**c["demand_ceiling"], str(m["sector"]): float(m["ceiling"])}
    return out


def monthly_spend(c: dict | None = None) -> float:
    c = c or cfg()
    return float(c["annual_lakh"]) / 12.0


def step(stock: float, paid_lakh: float, c: dict | None = None) -> float:
    """The stock after one month: decayed by the half-life, plus what was paid."""
    c = c or cfg()
    return float(stock) * 0.5 ** (1.0 / float(c["half_life_months"])) + float(paid_lakh)


def effect(stock: float, c: dict | None = None) -> float:
    c = c or cfg()
    return float(stock) / (float(stock) + float(c["half_stock_lakh"])) if stock > 0 else 0.0


def multipliers(stock: float, c: dict | None = None) -> dict:
    """{"mult": {econ_m sector: 1 + ceiling x x}, "premium": {commodity: premium}, "x": x, "stock": S}."""
    c = c or cfg()
    x = effect(stock, c)
    return {"x": round(x, 6), "stock": round(float(stock), 4),
            "mult": {s: round(1.0 + float(v) * x, 6) for s, v in c["demand_ceiling"].items()},
            "premium": {k: round(float(v) * x, 6) for k, v in c["price_premium_ceiling"].items()}}
