"""Exchange-rate block (sim/BUILD-PLAN.md P1-10). A-MO6: dollar par from par_from with the published basket rule.
A-MO7: reserves move from Indian-rupee assets to the basket's currency mix over reserve_shift_months. A-MO8: the RBK's
gain or loss on revaluing its reserves at a parity event is reported, not fed back into the note cover."""
from __future__ import annotations

from pathlib import Path
import yaml

from .. import paths
from .contract import parse_label
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "fx.yaml"


def load(path: Path | None = None) -> dict:
    """Read and validate (utf-8): basket weights sum to 1 (1e-9), every basket currency has anchors, anchors sorted by
    `from`, usd > 0. ValueError otherwise."""
    p = Path(path) if path is not None else PATH
    if not p.is_file():
        raise ValueError(f"Config file not found: {p}")
    data = yamlcache.load(p) or {}
    if not isinstance(data, dict):
        raise ValueError("fx config must be a mapping")

    basket = data.get("basket")
    if not isinstance(basket, dict) or not basket:
        raise ValueError("fx config missing 'basket' mapping")

    total_weight = sum(basket.values())
    if abs(total_weight - 1.0) > 1e-9:
        raise ValueError(f"Basket weights must sum to 1.0 (got {total_weight})")

    anchors = data.get("anchors")
    if not isinstance(anchors, dict):
        raise ValueError("fx config missing 'anchors' mapping")

    for cur in basket:
        if cur not in anchors or not anchors[cur]:
            raise ValueError(f"Basket currency {cur} missing from anchors")

    for cur, entries in anchors.items():
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"Anchors for {cur} must be a non-empty list")
        prev_from = None
        for entry in entries:
            if not isinstance(entry, dict) or "from" not in entry or "usd" not in entry:
                raise ValueError(f"Invalid anchor entry for {cur}: {entry}")
            usd = entry["usd"]
            if not isinstance(usd, (int, float)) or usd <= 0:
                raise ValueError(f"usd must be > 0 for {cur}: {usd}")
            from_lbl = str(entry["from"])
            if prev_from is not None and from_lbl <= prev_from:
                raise ValueError(f"Anchors for {cur} must be sorted by 'from': {prev_from} >= {from_lbl}")
            prev_from = from_lbl

    return data


def anchor_usd(cfg: dict, cur: str, label: str) -> float:
    """US dollars per unit of `cur` in month `label`: the latest anchor entry with from <= label (the first if none)."""
    entries = cfg["anchors"][cur]
    matching = [e for e in entries if str(e["from"]) <= label]
    if matching:
        return float(matching[-1]["usd"])
    return float(entries[0]["usd"])


def events(cfg: dict, start: str, end: str) -> list[str]:
    """Sorted labels in (start, end] at which any basket currency's anchor changes."""
    evs = set()
    for cur in cfg.get("basket", {}):
        anchors = cfg.get("anchors", {}).get(cur, [])
        for i in range(1, len(anchors)):
            prev_usd = anchors[i - 1]["usd"]
            curr_usd = anchors[i]["usd"]
            lbl = str(anchors[i]["from"])
            if curr_usd != prev_usd and start < lbl <= end:
                evs.add(lbl)
    return sorted(evs)


def basket_reset(par_usd: float, old: dict, new: dict, weights: dict) -> float:
    """par_usd x prod_i (new[i] / old[i]) ** weights[i]. old/new: {cur: usd per unit}."""
    prod = 1.0
    for cur, w in weights.items():
        prod *= (new[cur] / old[cur]) ** w
    return float(par_usd * prod)


def par_start(cfg: dict, facts: dict | None = None) -> str:
    """facts["krs_par_from"] if present (a K7 effect), else cfg["par_from"]."""
    if facts and "krs_par_from" in facts:
        return str(facts["krs_par_from"])
    return str(cfg["par_from"])


def reserve_shares(cfg: dict, label: str, start: str) -> dict:
    """{cur: share}: all INR before `start`; then linear from {INR: 1} to cfg["basket"] over reserve_shift_months
    (the share at month k after start is k / n of the way, k = 1..n; the basket from month n on)."""
    basket = cfg["basket"]
    s0 = {cur: (1.0 if cur == "INR" else 0.0) for cur in basket}
    if label < start:
        return s0

    n = int(cfg.get("reserve_shift_months", 12))
    y_s, m_s = parse_label(start)
    y_l, m_l = parse_label(label)
    k = (y_l - y_s) * 12 + (m_l - m_s) + 1

    if k >= n:
        return dict(basket)

    alpha = k / n
    return {
        cur: (1.0 - alpha) * s0[cur] + alpha * basket[cur]
        for cur in basket
    }


def valuation(reserves: float, shares: dict, old: dict, new: dict, par_old: float, par_new: float) -> float:
    """Kerala-rupee gain (+) or loss (-) on revaluing reserves at a parity event:
    reserves x sum_i shares[i] x ((new[i] / par_new) / (old[i] / par_old) - 1)."""
    val_sum = sum(
        shares[cur] * ((new[cur] / par_new) / (old[cur] / par_old) - 1.0)
        for cur in shares
    )
    return float(reserves * val_sum)
