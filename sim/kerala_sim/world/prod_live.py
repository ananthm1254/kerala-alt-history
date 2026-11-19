"""Production going live (D20 section 4, built 2026-11-19): the switches `prod.live.<name>` (params/prod/prod.yaml, levers `prod.live.*`)
and the index production's techniques give econ_m.

  index_to_econ_m   (a) A-PD-L1: for each sector flagged in `live_sectors`, econ_m's month output = the plan's x r, with
                    r_Y = idx(Y-1) / idx(E-2), idx = production's tech_index (real value added over its frozen twin; 1.0 in the 1958 base
                    year). E = the first year the link acts = max(switch year, first year production published + 1): production steps
                    in December, so year Y reads the index of Y-1 (techniques of year Y-1 stand for the growth of year Y, a one-year timing
                    lag, no level loss), and the base E-2 leaves out the techniques' growth econ's own TFP already carried before E.
                    The traded sectors' plan is rebuilt each year from econ's state (lnA, K, L), never from last year's realised output, so
                    r is cumulative and is not compounded.
  retire_trend_add  (b) A-PD-L2: for the same sectors, the plan's TFP addition A-EC-G3/G4 is zero in the years (a) acts, never
                    otherwise (one sector list for both; a sector cannot lose the addition without gaining the index). Output only:
                    the price formula keeps the full addition.
  labour_tiers      (c) A-PD-L3: labour publishes production's workers by skill tier with its month (detail; no total moves).
  investment_posts  (d) not built: the investment register already takes manufacturing investment from firms_agent; production's
                    expansions would be counted twice until the projects mapping and one owner are agreed (D20 section 9, item 5).
"""
from __future__ import annotations

from .. import yamlcache
from ..prod.catalog import PDIR
from .levers import overlay

FILE = PDIR / "prod.yaml"
FIRST_PROD_YEAR = 1959          # production is shadow from 1959-01 and first publishes in December 1959


def par(world, label: str) -> dict:
    eng = (getattr(world, "by_key", {}) or {}).get("params") if world is not None else None
    p, _ = overlay(yamlcache.load(FILE) or {}, getattr(eng, "tree", None), "prod", label)
    return p


def live(world, name: str, label: str) -> bool:
    return int(label[:4]) >= int(float((par(world, label).get("live") or {}).get(name, 9999)))


def sectors(world, label: str) -> list[str]:
    return [s for s, v in (par(world, label).get("live_sectors") or {}).items() if int(float(v or 0))]


def history(world) -> dict[int, dict]:
    """{year: {sector: tech_index}} from the lagged prod.year (production publishes its whole history each December)."""
    py = (getattr(world, "lag", {}) or {}).get("prod.year") or {}
    return {int(y): v for y, v in (py.get("tech_index_by_year") or {}).items()}


def index_factors(world, year: int, hist: dict | None = None) -> dict[str, float]:
    """(a) r by live sector for plan year `year`; {} while the link does not act (switch off, or no index for year - 1 yet)."""
    label = f"{year}-01"
    if not live(world, "index_to_econ_m", label):
        return {}
    hist = history(world) if hist is None else hist
    if (year - 1) not in hist:
        return {}
    switch = int(float((par(world, label).get("live") or {}).get("index_to_econ_m", 9999)))
    first = min(hist) if hist else FIRST_PROD_YEAR
    e = max(switch, first + 1)
    base = hist.get(e - 2) or {}                          # the 1958 base year (or any year before production ran) is 1.0
    out = {}
    for s in sectors(world, label):
        now = (hist[year - 1] or {}).get(s)
        if now is None:
            continue
        b = float(base.get(s, 1.0) or 1.0)
        out[s] = float(now) / b if b > 0 else 1.0
    return out


def retired(world, year: int, hist: dict | None = None) -> list[str]:
    """(b) the sectors whose A-EC-G3/G4 addition is zero in plan year `year`: those (a) acts on, while retire_trend_add is live."""
    if not live(world, "retire_trend_add", f"{year}-01"):
        return []
    return sorted(index_factors(world, year, hist))
