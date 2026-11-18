"""The Suez closure of 1956-57 (T-0112 step 3, C3; params/suez_1956.yaml): a factor on each affected good's monthly export value.

For a good g with Europe's share e_g of its exports (the partner list's rest_of_world share times `europe_share_of_row`):

* freight: the producer's net price falls by e_g x freight_share_of_value x freight_rise(month), in each month start..end;
* delay: receipts slip by `delay_months`: in the first closure month the share e_g x delay has not arrived, in the month after the end it arrives on top of the normal flow
  (in between, the lag nets out).

Before `start` and from the month after the receipts catch-up, the factor is 1 (nothing changes).
"""
from __future__ import annotations

import numpy as np
import yaml

from ...paths import SIM
from kerala_sim import yamlcache

PATH = SIM / "params" / "suez_1956.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yamlcache.load(PATH) or {}
    return _CFG


def _next(label: str) -> str:
    y, m = int(label[:4]), int(label[5:7])
    return f"{y + 1}-01" if m == 12 else f"{y}-{m + 1:02d}"


def closed(label: str) -> bool:
    c = cfg()
    return c["start"] <= label <= c["end"]


def active(label: str) -> bool:
    """True from the first closure month to the catch-up month (the month after `end`)."""
    return closed(label) or label == _next(cfg()["end"])


def europe_share(partner_row: np.ndarray, partners: tuple[str, ...]) -> float:
    """Europe's share of a good's exports from its partner shares (rest_of_world x europe_share_of_row)."""
    return float(partner_row[partners.index("rest_of_world")]) * float(cfg()["europe_share_of_row"])


def factor(label: str, good: str, europe: float) -> tuple[float, dict]:
    """(factor on the good's export value this month, detail)."""
    c = cfg()
    if good not in c["goods"] or not active(label):
        return 1.0, {}
    f, d = 1.0, {"europe_share": round(europe, 4)}
    if closed(label):
        rise = float(c["freight_rise"].get(label, 0.0))
        fr = europe * float(c["freight_share_of_value"]) * rise
        f *= 1.0 - fr
        d["freight_cut"] = round(fr, 5)
        if label == c["start"]:
            lag = europe * float(c["delay_months"])
            f *= 1.0 - lag
            d["receipts_delayed"] = round(lag, 5)
    else:                                              # the catch-up month
        lag = europe * float(c["delay_months"])
        f *= 1.0 + lag
        d["receipts_caught_up"] = round(lag, 5)
    return f, d
