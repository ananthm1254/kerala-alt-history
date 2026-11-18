"""Commodities kit v1 (B6-4): the windfall duty and the Commodity Stabilisation Fund. A-M50d, A-CM1, A-CM2 (see
sim/params/commodities.yaml). Amounts in Rs lakh. Pure functions: the engine keeps the state."""
from __future__ import annotations

import copy
import functools
from pathlib import Path
import yaml

from ...paths import SIM
from .. import drivers
from kerala_sim import yamlcache

PATH = SIM / "params" / "commodities.yaml"


def load(path: Path | None = None) -> dict:
    """The YAML as a dict. ValueError if rate is not in (0, 1], release_after < 1, or a commodity lacks base_crore."""
    p = Path(path) if path is not None else PATH
    data = yamlcache.load(p) or {}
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

    if "split" in data and data["split"] is not None:
        rs = data["split"].get("reserve_share")
        if rs is not None:
            if not (0.0 <= float(rs) <= 1.0):
                raise ValueError(f"split.reserve_share must be in [0, 1], got {rs}")
    if "moving_base_months" in data and data["moving_base_months"] is not None:
        if int(data["moving_base_months"]) < 1:
            raise ValueError(f"moving_base_months must be >= 1, got {data['moving_base_months']}")
    if "reserve_interest_pa" in data and data["reserve_interest_pa"] is not None:
        if float(data["reserve_interest_pa"]) < 0.0:
            raise ValueError(f"reserve_interest_pa must be >= 0, got {data['reserve_interest_pa']}")

    return data


def _minus_months(label: str, k: int) -> str:
    """'1952-08', 1 -> '1952-07'; '1952-01', 1 -> '1951-12'; '1952-08', 36 -> '1949-08'."""
    y = int(label[:4])
    m = int(label[5:7])
    tot = y * 12 + (m - 1) - k
    ny = tot // 12
    nm = (tot % 12) + 1
    return f"{ny:04d}-{nm:02d}"


@functools.lru_cache(maxsize=None)
def moving_base(name: str, label: str, months: int) -> float:
    """Mean of drivers.price(name, L)[0] over the `months` labels before `label` (L = label minus 1 month, minus 2
    months, ... minus `months` months; `label` itself is not included). Use the helper _minus_months below."""
    vals = [drivers.price(name, _minus_months(label, i))[0] for i in range(1, months + 1)]
    return float(sum(vals) / float(months))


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


def month_step(cfg: dict, state: dict, label: str, prices: dict, trade_lakh: dict | None = None) -> tuple[dict, dict]:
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
    transfer_dict: dict[str, float] = {}
    interest_dict: dict[str, float] = {}
    base_price_dict: dict[str, float] = {}

    base_kind = "moving" if ("moving_base_from" in cfg and label >= cfg["moving_base_from"]) else "1949"

    for c, c_info in cfg.get("commodities", {}).items():
        price_name = c_info.get("price")
        if price_name is None:
            skipped.append(c)
            continue

        if "moving_base_from" in cfg and label >= cfg["moving_base_from"]:
            base_p = moving_base(price_name, label, int(cfg["moving_base_months"]))
        else:
            base_p = base_price(price_name, base_year)
        rel = float(prices[price_name]) / base_p
        base_crore = float(c_info["base_crore"])
        B = base_crore * 100.0 / 12.0
        if trade_lakh and c in trade_lakh and rel > 0:               # A-TR-1 (T-0105): from 1956 the export value is trade.exports', the one source
            B = float(trade_lakh[c]) / rel
        export_value = B * rel
        duty = rate * B * max(0.0, rel - 1.0)

        below_run = (st["below_run"].get(c, 0) + 1) if rel < 1.0 else 0
        fund_before = float(st["fund"].get(c, 0.0))
        release = min(fund_before + duty, rate * B * (1.0 - rel)) if below_run >= release_after else 0.0

        split = cfg.get("split")
        if split and label >= split["from"]:
            rs = float(split["reserve_share"])
            one_off = (1.0 - rs) * fund_before if label == split["from"] else 0.0
            transfer = one_off + (1.0 - rs) * duty
            fund = fund_before - one_off + rs * duty - release
            if fund < 0.0:
                release = release + fund
                fund = 0.0
        else:
            transfer = 0.0
            fund = fund_before + duty - release

        if split and label >= split["from"]:
            interest = fund * float(cfg.get("reserve_interest_pa", 0.0)) / 12.0
            fund = fund + interest
        else:
            interest = 0.0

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
        transfer_dict[c] = transfer
        interest_dict[c] = interest
        base_price_dict[c] = base_p

    out = {
        "label": label,
        "active": True,
        "rel": rel_dict,
        "export_value_lakh": export_value_dict,
        "duty_lakh": duty_dict,
        "release_lakh": release_dict,
        "fund_lakh": fund_dict,
        "transfer_lakh": transfer_dict,
        "interest_lakh": interest_dict,
        "base_price": base_price_dict,
        "duty_total_lakh": sum(duty_dict.values()),
        "release_total_lakh": sum(release_dict.values()),
        "fund_total_lakh": sum(fund_dict.values()),
        "transfer_total_lakh": sum(transfer_dict.values()),
        "interest_total_lakh": sum(interest_dict.values()),
        "base_kind": base_kind,
        "skipped": skipped,
        "first_release": first_release,
    }
    return st, out
