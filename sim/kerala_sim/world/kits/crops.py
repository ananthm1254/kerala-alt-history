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

DIVS = ("travancore", "cochin", "malabar", "canara")
STAGES = ("sow", "vegetative", "flower", "harvest")
# Stage weights of a rice season's growing rain (A-AG-v2-5, weak): the share of a season's rain anomaly each stage carries.
RICE_STAGE_WEIGHT = {"sow": 0.10, "vegetative": 0.40, "flower": 0.30, "harvest": 0.20}
HANDLING_LOSS = 0.05          # A-FB4 handling loss on arrivals (F12), applied from 1952 only
MONTHS_IN_YEAR = 12


@functools.lru_cache(maxsize=None)
def params() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "agriculture_v2.yaml").read_text(encoding="utf-8"))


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


def food_balance(month_stock_t: float, arrivals_t: float, need_t: float, tapioca_t: float = 0.0,
                 import_cap_t: float = 60000.0, floor_months: float = 1.5, horizon_need_t: float | None = None) -> dict:
    """One month's rice account (F12): arrivals less the handling loss (5%), tapioca as a partial substitute for the gap (A-AG-v2-2),
    imports up to the cap to keep the stock at the floor, the stock never below 0 (clamp). Returns the month's stocks and flows.
    The import rule keeps A-AG6 (import toward a floor of 1.5 months' need, within the cap)."""
    need = float(need_t)
    arr = float(arrivals_t) * (1.0 - HANDLING_LOSS)
    stock = float(month_stock_t) + arr - need
    floor = floor_months * need
    gap = max(0.0, floor - stock)
    sub = min(float(tapioca_t), gap * params()["tapioca_substitute_share"]) if gap > 0 else 0.0
    stock += sub
    gap = max(0.0, floor - stock)
    imports = min(import_cap_t, gap)
    stock += imports
    clamped = 0.0
    if stock < 0.0:
        clamped = -stock
        stock = 0.0
    short = max(0.0, (floor - stock) / floor) if floor > 0 else 0.0
    return {"stock_t": stock, "stock_months": stock / need if need > 0 else float("inf"), "imports_t": imports,
            "tapioca_sub_t": sub, "arrivals_net_t": arr, "need_t": need, "shortfall": short, "clamped_t": clamped}
