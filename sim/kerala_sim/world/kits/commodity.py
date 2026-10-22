"""Commodities kit v1 (B6-4): the windfall duty and the Commodity Stabilisation Fund. A-M50d, A-CM1, A-CM2 (see
sim/params/commodities.yaml). Amounts in Rs lakh. Pure functions: the engine keeps the state."""
from __future__ import annotations

import copy
import functools
from pathlib import Path
import yaml

from ...paths import SIM
from .. import drivers

PATH = SIM / "params" / "commodities.yaml"


def load(path: Path | None = None) -> dict:
    """The YAML as a dict. ValueError if rate is not in (0, 1], release_after < 1, or a commodity lacks base_crore."""
    p = Path(path) if path is not None else PATH
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    rate = data.get("rate")
    if rate is None or not (0.0 < float(rate) <= 1.0):
        raise ValueError(f"rate must be in (0, 1], got {rate}")
    release_after = data.get("release_after")
    if release_after is None or int(release_after) < 1:
        raise ValueError(f"release_after must be >= 1, got {release_after}")
    commodities = data.get("commodities", {})
    for c, c_info in commodities.items():
        if not isinstance(c_info, dict) or "base_crore" not in c_info or c_info["base_crore"] is None:
            raise ValueError(f"Commodity '{c}' lacks base_crore")
    return data


@functools.lru_cache(maxsize=None)
def base_price(name: str, year: int = 1949) -> float:
    """Mean of drivers.price(name, f"{year}-{m:02d}")[0] for m = 1..12. functools.lru_cache."""
    vals = [drivers.price(name, f"{year}-{m:02d}")[0] for m in range(1, 13)]
    return float(sum(vals) / 12.0)


def new_state(cfg: dict) -> dict:
    """{"fund": {c: 0.0}, "below_run": {c: 0}, "released_any": {c: False}} for every commodity in cfg (priced or not)."""
    comms = cfg.get("commodities", {})
    return {
        "fund": {c: 0.0 for c in comms},
        "below_run": {c: 0 for c in comms},
        "released_any": {c: False for c in comms},
    }


def month_step(cfg: dict, state: dict, label: str, prices: dict) -> tuple[dict, dict]:
    """One month. Returns (new_state, out); never changes `state` in place (copy.deepcopy first).
    If label < cfg["start"]: out = {"label": label, "active": False}; new_state equals state.
    Else, for each commodity c in cfg["commodities"] in YAML order:
      if cfg["commodities"][c]["price"] is None: add c to out["skipped"]; nothing else for c.
      else, with name = cfg["commodities"][c]["price"]:
        rel = prices[name] / base_price(name, cfg["base_year"])
        B = base_crore * 100 / 12                              (Rs lakh a month at 1949 prices)
        export_value = B * rel
        duty = rate * B * max(0.0, rel - 1)
        below_run = state below_run + 1 if rel < 1 else 0
        release = min(fund_before + duty, rate * B * (1 - rel)) if below_run >= release_after else 0.0
        fund = fund_before + duty - release
    out = {"label", "active": True, "rel": {c}, "export_value_lakh": {c}, "duty_lakh": {c}, "release_lakh": {c},
           "fund_lakh": {c}, "duty_total_lakh", "release_total_lakh", "fund_total_lakh", "skipped": [c, ...],
           "first_release": [c for which release > 0 this month and released_any was False]}
    (dicts only over priced commodities; totals are sums over them; new_state["released_any"][c] = True after a
    release)."""
    st = copy.deepcopy(state)
    start = cfg.get("start", "1950-08")
    if label < start:
        return st, {"label": label, "active": False}

    rate = float(cfg["rate"])
    release_after = int(cfg["release_after"])
    base_year = int(cfg.get("base_year", 1949))

    skipped: list[str] = []
    first_release: list[str] = []
    rel_dict: dict[str, float] = {}
    export_value_dict: dict[str, float] = {}
    duty_dict: dict[str, float] = {}
    release_dict: dict[str, float] = {}
    fund_dict: dict[str, float] = {}

    for c, c_info in cfg.get("commodities", {}).items():
        price_name = c_info.get("price")
        if price_name is None:
            skipped.append(c)
            continue

        base_p = base_price(price_name, base_year)
        rel = float(prices[price_name]) / base_p
        base_crore = float(c_info["base_crore"])
        B = base_crore * 100.0 / 12.0
        export_value = B * rel
        duty = rate * B * max(0.0, rel - 1.0)

        below_run = (st["below_run"].get(c, 0) + 1) if rel < 1.0 else 0
        fund_before = float(st["fund"].get(c, 0.0))
        release = min(fund_before + duty, rate * B * (1.0 - rel)) if below_run >= release_after else 0.0
        fund = fund_before + duty - release

        st["fund"][c] = fund
        st["below_run"][c] = below_run
        if release > 0.0:
            if not st["released_any"].get(c, False):
                first_release.append(c)
            st["released_any"][c] = True

        rel_dict[c] = rel
        export_value_dict[c] = export_value
        duty_dict[c] = duty
        release_dict[c] = release
        fund_dict[c] = fund

    out = {
        "label": label,
        "active": True,
        "rel": rel_dict,
        "export_value_lakh": export_value_dict,
        "duty_lakh": duty_dict,
        "release_lakh": release_dict,
        "fund_lakh": fund_dict,
        "duty_total_lakh": sum(duty_dict.values()),
        "release_total_lakh": sum(release_dict.values()),
        "fund_total_lakh": sum(fund_dict.values()),
        "skipped": skipped,
        "first_release": first_release,
    }
    return st, out
