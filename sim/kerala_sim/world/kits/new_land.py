"""D16 phase 6C (T-0122): the output of the new land (params/new_land.yaml, A-NL-1..7).

Two kinds of new land had no output in any engine: the High Range Colonisation Scheme's five-acre plots and the cardamom and pepper acres of the 1954
land sales. Both are recomputed each month from their monthly cohorts (stateless: the families arriving and the acres sold each month are rules of
kits/first_plan.py), so a resumed run equals a continuous one. Output is a yearly rate in tonnes (the month's share is a twelfth: no harvest calendar,
weak). Rubber, tea and coffee of the land sales are not here (the plantations engine plants them).
"""
from __future__ import annotations

import functools

import yaml

from ... import paths
from . import first_plan as fp
from kerala_sim import yamlcache

CROPS = ("tapioca", "hill_paddy", "pepper", "cardamom")


@functools.lru_cache(maxsize=None)
def cfg() -> dict:
    return yamlcache.load((paths.SIM / "params" / "new_land.yaml"))


def ramp(crop: str, months_since_planting: int, c: dict | None = None) -> float:
    """A-NL-4: the share of the full yield `months_since_planting` after planting (whole years index the ramp; the last value holds)."""
    r = (c or cfg())["ramp"][crop]
    if months_since_planting < 0:
        return 0.0
    return float(r[min(months_since_planting // 12, len(r) - 1)])


def _stage(age: int, c: dict) -> dict:
    st = {}
    for row in c["colony_plot"]:
        if age >= int(row["from_age"]):
            st = row
    return st


def plot_output(age: int, c: dict | None = None) -> tuple[dict, dict]:
    """One colony plot of `age` months: ({crop: t a year}, {crop: ha}). Food from food_first_harvest_age; tree crops planted at the stage that first
    lists them and ramped from there (A-NL-1, A-NL-4)."""
    c = c or cfg()
    y = c["yields"]
    out, area = {k: 0.0 for k in CROPS}, {k: 0.0 for k in CROPS}
    st = _stage(age, c)
    for crop, ha in (st.get("food") or {}).items():
        area[crop] += float(ha)
        if age >= int(c["food_first_harvest_age"]):
            out[crop] += float(ha) * float(y[crop])
    for row in c["colony_plot"]:
        for crop, ha in (row.get("plant") or {}).items():
            planted_at = int(row["from_age"])
            if age >= planted_at:
                area[crop] += float(ha)
                out[crop] += float(ha) * float(y[crop]) * ramp(crop, age - planted_at, c)
    return out, area


def month(label: str, c: dict | None = None, fc: dict | None = None) -> dict:
    """{"tonnes_year": {crop: t a year}, "area_ha": {crop: ha}, "families": n, "by_source": {...}} of all new land at `label`."""
    c, fc = c or cfg(), fc or fp.cfg()
    now = fp.month_index(label)
    tonnes, area = {k: 0.0 for k in CROPS}, {k: 0.0 for k in CROPS}
    col_t = {k: 0.0 for k in CROPS}
    fam_total = 0.0
    h = fc["high_range"]
    for k in range(fp.month_index(h["from"]), now + 1):                        # colony cohorts: families arriving in month k
        n = fp.families_in(fp.label_of(k), fc)
        if n <= 0:
            continue
        fam_total += n
        o, a = plot_output(now - k, c)
        for crop in CROPS:
            col_t[crop] += n * o[crop]
            tonnes[crop] += n * o[crop]
            area[crop] += n * a[crop]
    e = fc["export_crops"]
    lag = int(e["planting_lag_months"])
    f = float(e["planted_fraction"]) * float(e["ha_per_acre"])
    sale_t = {k: 0.0 for k in CROPS}
    for k in range(fp.month_index(e["from"]), now - lag + 1):                  # land-sale cohorts: planted `lag` months after the sale
        sold = fp.monthly_acres(fp.label_of(k), fc)
        planted_age = now - (k + lag)
        for key, crop in c["land_sale_crops"].items():
            ha = float(sold.get(key, 0.0)) * f
            if ha <= 0:
                continue
            area[crop] += ha
            t = ha * float(c["yields"][crop]) * ramp(crop, planted_age, c)
            sale_t[crop] += t
            tonnes[crop] += t
    return {"label": label, "tonnes_year": {k: round(v, 3) for k, v in tonnes.items()}, "area_ha": {k: round(v, 2) for k, v in area.items()},
            "families": round(fam_total, 1), "by_source": {"colonies": {k: round(v, 3) for k, v in col_t.items()}, "land_sales": {k: round(v, 3) for k, v in sale_t.items()}}}


def food_value_lakh_month(tonnes_year: dict, cpi: float | None, c: dict | None = None) -> float:
    """A-NL-7: the month's value of the colony food crops, Rs lakh at the month's prices (1955-56 unit values x the consumer index over its 1955-56 level)."""
    c = c or cfg()
    uv = c["unit_value_lakh"]
    v = sum(float(tonnes_year.get(k, 0.0)) * float(uv[k]) for k in uv) / 12.0
    return v * (float(cpi) / float(c["cpi_base_1955_56"]) if cpi else 1.0)
