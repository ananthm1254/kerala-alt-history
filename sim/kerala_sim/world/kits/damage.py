"""Damage functions of the disasters engine (T-0055, X01-X03, U11). Pure: no World, no files but params/disasters.yaml.

A flood month: each division whose rain is at least `ratio_min` times its normal has a severity x = (ratio - floor) / scale (A-DS-1). In a taluk with
propensity p, the share of its wetland under water is f = min(cap, flooded_at_x1 x x p) (A-DS-2); the crop lost is f x the loss share (A-DS-3); the people
affected are the taluk's people x people_exposed x f; deaths, houses, damage, relief and the output stopped follow (A-DS-4 to A-DS-8).
Units: hectares, persons, Rs lakh. Every figure is weak (params/disasters.yaml gives its range and the anchors it is calibrated to).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from kerala_sim import yamlcache

PARAMS = paths.SIM / "params" / "disasters.yaml"
DIVS = ("travancore", "cochin", "malabar", "canara")
CLASSES = ("rural", "town", "city")

_CFG: dict | None = None


def load(path: Path | None = None) -> dict:
    global _CFG
    if path is not None:
        return yamlcache.load(Path(path))
    if _CFG is None:
        _CFG = yamlcache.load(PARAMS)
    return _CFG


def severity(ratio: float, cfg: dict | None = None) -> float:
    """A-DS-1: 0 below `ratio_min`; (ratio - floor) / scale above it, capped at x_cap."""
    f = (cfg or load())["flood"]
    if ratio < float(f["ratio_min"]):
        return 0.0
    return min(float(f["x_cap"]), (ratio - float(f["ratio_floor"])) / float(f["ratio_scale"]))


def effective_ratios(by_div: dict, prior: dict, cfg: dict | None = None) -> dict:
    """A-DS-1b (weak): a flood needs wet ground as well as heavy rain, so a month's effective ratio is the larger of its own ratio and the monsoon-to-date
    ratio (June to this month) times `season_boost`: the wet months of 1961 (1.46, 1.54, 1.58, 1.75 times normal) flood although none passes 1.8 alone.
    `by_div`: division -> {rain_mm, normal_mm, ratio} of the month; `prior`: division -> (rain_mm, normal_mm) summed over the months of the monsoon before it."""
    boost = float((cfg or load())["flood"]["season_boost"])
    out = {}
    for d, v in by_div.items():
        pm, pn = prior.get(d, (0.0, 0.0))
        season = (pm + float(v["rain_mm"])) / (pn + float(v["normal_mm"]))
        out[d] = max(float(v["ratio"]), boost * season) if (pn + float(v["normal_mm"])) > 0 else float(v["ratio"])
    return out


def monsoon_ratios(y: int, m: int, by_div: dict | None = None, cfg: dict | None = None) -> dict:
    """The effective rain ratio of each division in month m of year y (A-DS-1b): the months June..m-1 from the IMD table, the month itself from `by_div`
    (climate.month's, which a test may change) or the table."""
    from ...monthly import economy_m as eco
    cfg = cfg or load()
    now = by_div or eco.climate_by_division(y, m)
    prior = {d: [0.0, 0.0] for d in now}
    for mm in range(int(cfg["flood"]["months"][0]), m):
        for d, v in eco.climate_by_division(y, mm).items():
            if d in prior:
                prior[d][0] += v["rain_mm"]
                prior[d][1] += v["normal_mm"]
    return effective_ratios(now, {d: tuple(v) for d, v in prior.items()}, cfg)


@dataclass
class Exposure:
    """The taluk table (A-DS-2), in Geo order: division index, flood propensity, rice area (ha), the hill flag, and the share of the people."""
    names: list[str]
    div: np.ndarray
    prop: np.ndarray
    rice_ha: np.ndarray
    pop_share: np.ndarray
    hill: np.ndarray

    @property
    def belt(self) -> np.ndarray:
        return self.prop >= 1.0


def build_exposure(base, rice_ha_total: float, cfg: dict | None = None) -> Exposure:
    """From the base map of demography's `Geo` (columns taluk, division, pop2011, urban). The rice area is split over the taluks by their rural people
    (weak: no taluk crop table before 1959-60); the people shares are the 2011 shares (the engine replaces them by the World's people when it has them)."""
    cfg = cfg or load()
    ex = cfg["exposure"]
    names = list(base.taluk)
    div = np.array([DIVS.index(d) for d in base.division])
    belt = np.array([n in set(ex["belt"]) for n in names])
    default = np.array([float(ex["default_propensity"][DIVS[d]]) for d in div])
    prop = np.where(belt, 1.0, default)
    pop = np.asarray(base.pop2011, float)
    rural = pop * (1.0 - np.asarray(base.urban, float))
    rice = float(rice_ha_total) * rural / rural.sum()
    hill = np.array([n in set(cfg["landslide"]["hill_taluks"]) for n in names])
    return Exposure(names=names, div=div, prop=prop, rice_ha=rice, pop_share=pop / pop.sum(), hill=hill)


def flood_month(ex: Exposure, ratios: dict, pop: np.ndarray, classes: np.ndarray | None = None, price_factor: float | None = None,
                cfg: dict | None = None, rice_value_per_ha_lakh: float = 0.0, x_prev: dict | None = None) -> dict | None:
    """The outcome of the month's flood, or None when no division is at the threshold. `ratios`: division -> rain ratio; `pop`: persons by taluk
    (Geo order); `classes`: (taluk, 3) shares of rural, town, city (rural if None). `x_prev`: each division's severity of the month before: land already
    under water is not flooded again, so only the excess over it counts (A-DS-1c). The dict has the size of the event, its parts and by-taluk detail."""
    cfg = cfg or load()
    xp = x_prev or {}
    x_div = np.array([max(0.0, severity(float(ratios.get(d, 0.0)), cfg) - float(xp.get(d, 0.0))) for d in DIVS])
    if not (x_div > 0.0).any():
        return None
    x = x_div[ex.div]
    f = np.minimum(float(cfg["exposure"]["flooded_cap"]), float(cfg["exposure"]["flooded_at_x1"]) * x * ex.prop)
    f = np.where(x > 0.0, f, 0.0)
    pop = np.asarray(pop, float)
    share = float(cfg["rice_loss_share"]["value"])
    rice_lost = ex.rice_ha * f * share
    persons = pop * float(cfg["exposure"]["people_exposed"]) * f
    deaths = persons * float(cfg["deaths_per_1000"]["value"]) / 1000.0
    hs = cfg["houses"]
    houses = persons / float(hs["persons_per_house"]) * float(hs["damaged_share"])
    crop_lakh = float(rice_lost.sum()) * float(rice_value_per_ha_lakh)
    house_lakh = float(houses.sum()) * float(hs["value_lakh"])
    other_lakh = (crop_lakh + house_lakh) * float(hs["other_capital_share"])
    damage = crop_lakh + house_lakh + other_lakh
    rl = cfg["relief"]
    pf = float(rl["price_factor"]["value"] if price_factor is None else price_factor)
    camps = float(persons.sum()) * float(rl["camp_share"])
    cash_n = float(persons.sum()) * float(rl["cash_eligible_share"])
    works_lakh = camps * float(rl["works_rs_per_camp_person"]) * pf / 1e5
    cash_lakh = cash_n * float(rl["cash_rs"]) * pf / 1e5
    out_share = float((ex.pop_share * f).sum()) * float(cfg["output"]["downtime"])
    cls = np.zeros(3)
    if classes is None:
        cls[0] = float(persons.sum())
    else:
        cls = (persons[:, None] * np.asarray(classes, float)).sum(axis=0)
    hit = f >= 0.01
    return {
        "x": float(x_div.max()), "x_div": {DIVS[i]: float(x_div[i]) for i in range(4)},
        "rice_loss_ha": float(rice_lost.sum()), "affected_persons": float(persons.sum()), "deaths": float(deaths.sum()), "houses": float(houses.sum()),
        "crop_lakh": crop_lakh, "house_lakh": house_lakh, "damage_lakh": damage,
        "capital_lakh": house_lakh + other_lakh, "camp_persons": camps, "cash_persons": cash_n,
        "relief_works_lakh": works_lakh, "relief_cash_lakh": cash_lakh, "relief_lakh": works_lakh + cash_lakh,
        "repair_lakh": damage * float(rl["repair_share_of_damage"]),
        "output_share": out_share, "by_class": {CLASSES[i]: float(cls[i]) for i in range(3)},
        "taluks": [ex.names[i] for i in np.nonzero(hit)[0]], "deaths_by_taluk": {ex.names[i]: float(deaths[i]) for i in np.nonzero(hit)[0]},
        "divisions": [DIVS[i] for i in range(4) if x_div[i] > 0.0],
    }


def age_weights(cfg: dict | None = None, ages: int = 101) -> np.ndarray:
    """A-DS-6: the relative death rate by single age (children 0-14, adults 15-59, the old 60+)."""
    w = (cfg or load())["death_age_weights"]
    a = np.arange(ages)
    return np.where(a < 15, float(w["child_0_14"]), np.where(a < 60, float(w["adult_15_59"]), float(w["elderly_60_plus"])))


def landslide_month(ex: Exposure, ratios: dict, month: int, draws: dict, cfg: dict | None = None, mult: dict | None = None) -> list[dict]:
    """A-DS-9: the landslides of the month. `draws` holds, for each hill division, three numbers in [0, 1) (fire, which hill taluk, the size) and
    the normal deviate for the size ("z_<div>"); fixed draws, so the stream moves the same whatever fires."""
    cfg = cfg or load()
    ls = cfg["landslide"]
    if month not in ls["months"]:
        return []
    out = []
    for d in range(4):
        idx = np.nonzero(ex.hill & (ex.div == d))[0]
        if not len(idx):
            continue
        name = DIVS[d]
        x = severity(float(ratios.get(name, 0.0)), cfg)
        if x <= 0.0:
            continue
        p = min(0.9, float(ls["p_per_x"]) * x * (float(mult.get(name, 1.0)) if mult else 1.0))   # D40 (EV01): forest loss, when live
        u, v, z = draws[name]
        if u >= p:
            continue
        i = int(idx[min(len(idx) - 1, int(v * len(idx)))])
        deaths = max(1, int(round(float(ls["deaths_median"]) * math.exp(float(ls["deaths_sigma"]) * z))))
        out.append({"division": name, "place": ex.names[i], "deaths": deaths, "x": x})
    return out
