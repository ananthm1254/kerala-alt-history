"""Real 1948-60 world prices into E1's sovereign mode (P2-3 part 2). A-DR4: for model years from `from_year` (1950),
each Pink Sheet series c used in price_source gets pw(y) = base.pw[c] x R_c(y), R_c(y) = real_c(y) / real_c(1948), where
real_c is the annual mean (of the 12 monthly interpolated values) of a real US-dollar series from world/drivers.py;
for y >= 1960, pw(y) = pinksheet_c(y) x R_c(1959), so 1960 continues from 1959 (the step at the 1959-60 join is
accepted, weak). A series without real data (Shrimps) keeps R = 1. 1948 and 1949 are never changed."""
from __future__ import annotations

import functools
import numpy as np

from ..world import drivers as world_drivers
from ..world import fx

SERIES = {
    "Rubber, RSS3":        {"series": "rubber_rss1", "unit": "US cents per lb", "market": "New York", "currency": "USD"},
    "Coffee, Arabica":     {"series": "coffee", "unit": "US cents per lb", "market": "New York", "currency": "USD"},
    "Tea, avg 3 auctions": {"series": "tea_auction", "unit": "Ceylon Rs per lb", "market": "Colombo", "currency": "LKR"},
    "Coconut oil":         {"link": [{"series": "coconut_oil", "unit": "Ceylon Rs per long ton", "market": "Colombo", "currency": "LKR"},
                                     {"series": "coconut_oil", "unit": "GBP per long ton", "market": "London", "currency": "GBP"}]},
}


@functools.lru_cache(maxsize=1)
def _fx_cfg() -> dict:
    return fx.load()


@functools.lru_cache(maxsize=None)
def _lkr_usd_points() -> list[tuple[str, float]]:
    tbl = world_drivers.table()
    sub = tbl[(tbl["series"] == "lkr_usd") & (tbl["unit"] == "LKR per USD")]
    if sub.empty:
        raise ValueError("No rows found for lkr_usd: series='lkr_usd', unit='LKR per USD'")
    row_pts = []
    for _, r in sub.iterrows():
        p_str = str(r["period"]).strip()
        lbl = f"{p_str[:4]}-01" if r["kind"] == "year" else p_str
        row_pts.append((lbl, float(r["value"])))
    row_pts.sort(key=lambda x: x[0])
    return row_pts


def lkr_usd(label: str) -> float:
    row_pts = _lkr_usd_points()
    if label < row_pts[0][0]:
        return row_pts[0][1]
    last_val = row_pts[0][1]
    for lbl, val in row_pts:
        if lbl <= label:
            last_val = val
        else:
            break
    return last_val


@functools.lru_cache(maxsize=None)
def _points(series: str, unit: str, market: str | None) -> dict[str, float]:
    return world_drivers.points(series, unit, market)


def usd_month(spec: dict, label: str) -> float:
    """The series' value in US dollars in month label: interp(points(...)) divided by LKR per USD (currency LKR), times
    GBP's US$ value (GBP), or as it is (USD)."""
    pts = _points(spec["series"], spec["unit"], spec.get("market"))
    val = world_drivers.interp(pts, label)
    cur = spec["currency"]
    if cur == "LKR":
        val = val / lkr_usd(label)
    elif cur == "GBP":
        val = val * fx.anchor_usd(_fx_cfg(), "GBP", label)
    elif cur == "USD":
        pass
    else:
        raise ValueError(f"Unknown currency: {cur}")
    return float(val)


@functools.lru_cache(maxsize=None)
def annual(name: str, year: int) -> float:
    """Mean of the 12 monthly US-dollar values of SERIES[name] in `year`. For a "link" entry: the first series up to its
    last data month, the second after it, the second scaled by the ratio of the two over the months both have data
    (mean of first / mean of second over the overlap); raise ValueError if they have no overlap."""
    if name not in SERIES:
        raise ValueError(f"Unknown series name: {name}")
    entry = SERIES[name]
    if "link" not in entry:
        vals = [usd_month(entry, f"{year}-{m:02d}") for m in range(1, 13)]
        return float(np.mean(vals))
    spec1, spec2 = entry["link"]
    pts1 = _points(spec1["series"], spec1["unit"], spec1.get("market"))
    pts2 = _points(spec2["series"], spec2["unit"], spec2.get("market"))
    overlap = sorted(set(pts1.keys()) & set(pts2.keys()))
    if not overlap:
        raise ValueError(f"No overlap between link series for {name}")
    mean1 = float(np.mean([usd_month(spec1, m) for m in overlap]))
    mean2 = float(np.mean([usd_month(spec2, m) for m in overlap]))
    scale = mean1 / mean2
    last_data_month = max(pts1.keys())
    vals = []
    for m in range(1, 13):
        lbl = f"{year}-{m:02d}"
        if lbl <= last_data_month:
            vals.append(usd_month(spec1, lbl))
        else:
            vals.append(usd_month(spec2, lbl) * scale)
    return float(np.mean(vals))


def ratio(name: str, year: int) -> float:
    """R_c(year) = annual(name, min(year, 1959)) / annual(name, 1948); 1.0 for names not in SERIES."""
    if name not in SERIES:
        return 1.0
    return float(annual(name, min(year, 1959)) / annual(name, 1948))


def apply(d, base_pw: dict, year: int, from_year: int = 1950) -> None:
    """In place on a Drivers d: if year < from_year: nothing. Else for each c in d.pw: d.pw[c] = base_pw[c] * ratio(c, year)
    if year <= 1959, else d.pw[c] * ratio(c, 1959). Cache annual() (functools.lru_cache)."""
    if year < from_year:
        return
    for c in d.pw:
        if year <= 1959:
            d.pw[c] = base_pw[c] * ratio(c, year)
        else:
            d.pw[c] = d.pw[c] * ratio(c, 1959)
