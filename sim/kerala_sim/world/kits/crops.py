"""Agriculture v2 kit (T-0053, D11 R2): pure functions, no World. Crops by division and taluk, the stages of each crop, the
season's output from the rain, the food balance and the rice need by age.

Assumptions: A-AG-v2-1 (taluk split by rural population), A-AG-v2-2 (tapioca substitute), A-AG-v2-3 (adult-equivalent need),
A-AG-v2-4 (labour days per hectare), A-AG-v2-5 (flood and drought losses by stage), A-AG-v2-6 (the 1951 basis), A-AG-v2-7 (division
split). The rice response keeps A-AG3 (economy_m.crop_index) and the rice seasons keep A-AG1 and A-AG2; the table and the
stage shares only place that output by division, taluk and stage.

Season index: the season's index is economy_m.crop_index on the season's aggregate rain anomaly, the same formula as the legacy
path, so the 1901-46 equivalence holds exactly (test_crops_kit). The stage split (`stage_response`) reports how the anomaly of
one stage's rain moves the season; it is used by the flood and drought handlers, not to build the season index.
"""
from __future__ import annotations

import functools
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ...monthly import economy_m as eco
from kerala_sim import yamlcache

DIVS = ("travancore", "cochin", "malabar", "canara")
STAGES = ("sow", "vegetative", "flower", "harvest")
# Stage weights of a rice season's growing rain (A-AG-v2-5, weak): the share of a season's rain anomaly each stage carries.
RICE_STAGE_WEIGHT = {"sow": 0.10, "vegetative": 0.40, "flower": 0.30, "harvest": 0.20}
HANDLING_LOSS = 0.05          # A-FB4 handling loss on arrivals (F12), applied from 1952 only
MONTHS_IN_YEAR = 12


@functools.lru_cache(maxsize=None)
def params() -> dict:
    return yamlcache.load((paths.SIM / "params" / "agriculture_v2.yaml"))


@functools.lru_cache(maxsize=None)
def crop_table() -> dict:
    """{crop: {"unit", "area_ha", "output_1955_56", "unit_note"}} from data/manual/crop_area_output_1951.csv (1951 basis)."""
    out: dict = {}
    p = paths.SIM / "data" / "manual" / "crop_area_output_1951.csv"
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]
    for ln in lines:
        cells = _split_csv(ln)
        crop, unit, area, output = cells[0], cells[1], float(cells[2]), float(cells[3])
        out[crop] = {"unit": unit, "area_ha": area, "output_1955_56": output, "unit_note": cells[6]}
    return out


def _split_csv(ln: str) -> list[str]:
    import csv
    return next(csv.reader([ln]))


def stages_of(crop_key: str) -> dict:
    """{stage: [months]} of a crop key in params (rice seasons are "rice_<season>")."""
    c = params()["crops"][crop_key]
    return {"sow": c["sow"], "flower": c["flower"], "harvest": c["harvest"]}


def rice_season_key(season: str) -> str:
    return f"rice_{season}"


def stage_response(crop: str, stage: str, rain_ratio: float) -> float:
    """The yield factor from one stage's rain: the stage's weight of the season's anomaly through A-AG3's shape (rice), a
    dry and wet response per stage for the other crops. rain_ratio is rain / normal for the stage (1.0 = normal)."""
    a = float(rain_ratio) - 1.0
    if crop.startswith("rice"):
        w = RICE_STAGE_WEIGHT[stage]
        k = 0.5 if crop == "rice_puncha" else 1.0
        return 1.0 + k * w * (0.45 * min(a, 0.0) + 0.05 * min(max(a, 0.0), 0.3) - 0.3 * max(a - 0.45, 0.0))
    w = 0.25
    return 1.0 + w * (0.45 * min(a, 0.0) + 0.05 * min(max(a, 0.0), 0.3) - 0.3 * max(a - 0.45, 0.0))


def season_index(crop_key: str, rain_by_month: dict[int, float], normal_by_month: dict[int, float]) -> float:
    """The season's output index of a rice season: A-AG3 on the season's aggregate anomaly (legacy formula)."""
    season = crop_key.split("_", 1)[1]
    c = eco.CROPS[season]
    tot = sum(rain_by_month[m] for m in c["rain"])
    nor = sum(normal_by_month[m] for m in c["rain"])
    return eco.crop_index(tot / nor - 1.0, season == "puncha")


def season_output(crop_key: str, taluk_share: float, season_share: float, rain_by_month: dict[int, float],
                  normal_by_month: dict[int, float], yield_mult: float = 1.0) -> float:
    """Output of one crop in one taluk for a season, in the crop's unit (tonnes for rice; nuts for coconut and arecanut).
    Rice: A-AG1 (RICE_NORMAL_T) x the season share x the taluk share x A-AG3 index x yield_mult."""
    if crop_key.startswith("rice"):
        return eco.RICE_NORMAL_T * season_share * taluk_share * season_index(crop_key, rain_by_month, normal_by_month) * yield_mult
    tab = crop_table()[crop_key]
    a = sum(rain_by_month.values()) / max(sum(normal_by_month.values()), 1e-12) - 1.0
    return tab["output_1955_56"] * taluk_share * eco.crop_index(a) * yield_mult


def labour_days(crop_key: str, area_ha: float) -> float:
    """A-AG-v2-4 (weak): person-days of the crop's labour on an area (hectares)."""
    return float(params()["crops"][crop_key]["labour_days_per_ha"]) * float(area_ha)


def need_by_age(N_age: np.ndarray, ages: np.ndarray | None = None) -> float:
    """Rice need (tonnes a year) from persons by single age (N_age, length A): the adult-equivalent weights of A-AG-v2-3 by age
    band times the per-head need of A-AG1 (RICE_NEED_PER_HEAD_T)."""
    ae = params()["adult_equivalent"]
    n = np.asarray(N_age, float)
    a = np.arange(n.shape[0]) if ages is None else np.asarray(ages)
    w = np.where(a < 15, ae["child_0_14"], np.where(a < 60, ae["adult_15_59"], ae["elderly_60_plus"]))
    return float((n * w).sum()) * eco.RICE_NEED_PER_HEAD_T


def tapioca_month_rice_eq() -> float:
    """A-AG-v2-2: the rice-equivalent tonnes of tapioca available in a month (its 1955-56 output over 12, times the ratio)."""
    return float(crop_table()["tapioca"]["output_1955_56"]) / 12.0 * float(params()["tapioca_rice_equivalent"])


def food_balance(month_stock_t: float, arrivals_t: float, need_t: float, tapioca_t: float = 0.0,
                 import_cap_t: float = 60000.0, floor_months: float = 1.5, ahead_net_t: list | None = None) -> dict:
    """One month's rice account (F12). Arrivals lose the handling loss (A-FB4, 5%). Tapioca substitutes for part of the rice gap
    (A-AG-v2-2): it lowers the rice consumed, it is not rice stock. Imports (A-AG6) cover the lowest projected stock, within the cap,
    where `ahead_net_t` holds the projected (arrivals - need) of the next months. The stock is never below 0 (clamp).
    The record's identity (ledger I-4): stock = prev + harvest_t - losses_t + imports_t - consumption_t - clamped_t."""
    need = float(need_t)
    loss = float(arrivals_t) * HANDLING_LOSS
    arr = float(arrivals_t) - loss
    stock_c = float(month_stock_t) + arr - need
    floor = floor_months * need
    ahead = list(ahead_net_t or [])

    def lowest(stock):
        low, proj = stock, stock
        for d in ahead:
            proj += float(d)
            low = min(low, proj)
        return low

    gap0 = max(0.0, floor - lowest(stock_c))
    sub = min(float(tapioca_t), gap0 * params()["tapioca_substitute_share"], need) if gap0 > 0 else 0.0
    stock = stock_c + sub
    gap = max(0.0, floor - lowest(stock))
    imports = min(import_cap_t, gap)
    stock += imports
    clamped = 0.0
    if stock < 0.0:
        clamped = -stock
        stock = 0.0
    short = max(0.0, (floor - stock) / floor) if floor > 0 else 0.0
    cons = need - sub
    return {"stock_t": stock, "stock_months": stock / need if need > 0 else float("inf"), "imports_t": imports,
            "harvest_t": float(arrivals_t), "losses_t": loss, "consumption_t": cons, "tapioca_sub_t": sub,
            "need_t": need, "shortfall": short, "clamped_t": clamped}


# ------------------------------------------------------------------------------------------------ the season by division
def table_ratio(d: str, y: int, mo: int) -> float:
    """The division's rain over its 1901-46 normal for month `mo` of year `y`, from the IMD table (the default source)."""
    sub = eco.DIV_SUBDIVISION[d]
    return float(eco.rain_table_subdivision(sub).loc[y, eco.MONTHS[mo - 1]]) / eco.rain_normal_subdivision(sub, mo)


def _season_rain_ratio(d: str, season: str, year: int, ratio_at=None) -> float:
    """The season's growing-month rain of division `d` over its normal (A-AG3's anomaly is ratio - 1). `ratio_at(d, y, mo)` gives a
    month's rain ratio: the World's climate.month by_div in the native years (T-0053 review, C01), the IMD table by default.
    Puncha's December is the December before its harvest year, as in economy_m.crop_outcome."""
    ratio_at = ratio_at or table_ratio
    c = eco.CROPS[season]
    tot, nor = 0.0, 0.0
    for mo in c["rain"]:
        yy = year - 1 if (season == "puncha" and mo == 12) else year
        nrm = eco.rain_normal_subdivision(eco.DIV_SUBDIVISION[d], mo)
        tot += ratio_at(d, yy, mo) * nrm
        nor += nrm
    return tot / nor


def rice_season_by_division(season: str, year: int, yield_mult: float = 1.0, ratio_at=None) -> dict:
    """The season's rice tonnes by division (A-AG1 total x the season share x the division share x the division's A-AG3 index),
    and the statewide total. The division index uses its rain (`ratio_at`; the IMD table by default). `yield_mult` is the conditioned
    offset of 1949-51 (A-CC-agriculture-<year>); 1.0 from 1952."""
    shares = division_shares()
    out, idx = {}, {}
    for d in DIVS:
        a = _season_rain_ratio(d, season, year, ratio_at) - 1.0
        idx[d] = eco.crop_index(a, season == "puncha")
        out[d] = eco.RICE_NORMAL_T * eco.CROPS[season]["share"] * shares["rice"][d] * idx[d] * yield_mult
    return {"div": out, "index": idx, "total": float(sum(out.values()))}


@functools.lru_cache(maxsize=None)
def division_shares() -> dict:
    """A-AG-v2-7 (weak): each crop's division share = the division's share of rural population (geography base, pop2011 x
    (1 - urban)). Rubber, tea and coffee are not here (T-0060). Returns {crop: {division: share}}."""
    from ..engines.demography import Geo                     # the taluk table of the base map (no World)
    g = Geo()
    base = g.base
    rural = (base["pop2011"] * (1.0 - base["urban"])).to_numpy()
    per_div = {d: float(rural[(base["division"] == d).to_numpy()].sum()) for d in DIVS}
    tot = sum(per_div.values())
    weights = {d: per_div[d] / tot for d in DIVS}
    return {c: dict(weights) for c in list(crop_table()) + ["rice"]}


def taluk_shares(division: str) -> np.ndarray:
    """A-AG-v2-1 (weak): the taluks of one division, their share of that division's rural population (in base-map order)."""
    from ..engines.demography import Geo
    base = Geo().base
    m = (base["division"] == division).to_numpy()
    rural = (base["pop2011"] * (1.0 - base["urban"])).to_numpy()
    r = np.where(m, rural, 0.0)
    return r / max(r.sum(), 1e-12)
