"""Plantations by vintage (T-0060, D03 D04 P01): rubber, tea and coffee.

Each crop is a cohort stock (kits/vintage.py). Tapping (plucking) intensity follows the real price now (A-PL-1); new planting and replanting follow the
price expected over about a year and are planted 12 months after the decision (A-PL-2); the planting years and the yield curve are weak (A-PL-3/4).
Shadow in 1949-51: no canon output exists for these crops, so nothing is conditioned and the engine writes nothing that canon reads. Native from
1952-01, from the stock a month-by-month replay of 1949-51 leaves (the same code, so a run that starts in 1952 equals one that ran through 1951).

Writes: plantations.output (tonnes by crop, with the no-response tonnes and the intensity), plantations.index (P01: the price-induced ratio of the
sector's quantity to its no-response quantity, which econ_m takes through its `output_from` form with `mode: index`), plantations.value (Rs lakh at
border prices), plantations.farm_income (D04: smallholder and estate incomes by crop and by taluk), plantations.labour_demand, plantations.area.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from .. import drivers
from ..contract import BaseEngine, Result, Tick
from ..kits import commodity, crops as ck, vintage as vt
from ..kits.first_plan import cfg as fp_cfg

CROPS = ("rubber", "tea", "coffee")
PRICE_NAME = {"rubber": "rubber", "tea": "tea", "coffee": "coffee"}


@functools.lru_cache(maxsize=None)
def config() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "plantations.yaml").read_text(encoding="utf-8"))


def spec_of(name: str, cfg: dict | None = None) -> vt.Spec:
    c = dict((cfg or config())["crops"][name])
    return vt.Spec(name=name, **c)


@functools.lru_cache(maxsize=None)
def _wpi_base(year: int) -> float:
    return sum(drivers.month(f"{year}-{m:02d}")["wpi_india"] for m in range(1, 13)) / 12.0


def real_rel(prices: dict, wpi: float, name: str, year: int | None = None) -> float:
    """A-PL-1: the real relative price = (price / its mean in the reference year) / (WPI / its mean in the reference year)."""
    y = year or config()["reference_year"]
    return (float(prices[PRICE_NAME[name]]) / commodity.base_price(PRICE_NAME[name], y)) / (float(wpi) / _wpi_base(y))


def rel_series(name: str, labels: list[str]) -> dict[str, float]:
    out = {}
    for lb in labels:
        d = drivers.month(lb)
        out[lb] = real_rel(d["prices"], d["wpi_india"], name)
    return out


def month_labels(a: str, b: str) -> list[str]:
    out, y, m = [], int(a[:4]), int(a[5:7])
    while f"{y:04d}-{m:02d}" <= b:
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def calibrate_all() -> dict:
    """A-PL-5: the (a0_ha, scale) of each crop from its anchors. Run by `python -m kerala_sim.world.engines.plantations`; paste into the yaml."""
    cfg = config()
    out = {}
    for c in CROPS:
        a = cfg["anchors"][c]
        labels = month_labels(f"{cfg['start_year']}-01", max(a["area_label"], a["out_to"]))
        rels = rel_series(c, labels)
        a0, scale = vt.calibrate(spec_of(c), cfg["start_year"], labels, rels, a["area_label"], a["area_ha"],
                                 month_labels(a["out_from"], a["out_to"]), a["out_t"])
        out[c] = {"a0_ha": round(a0, 1), "scale": round(scale, 5)}
    return out


class Plantations(BaseEngine):
    key = "plantations"
    cadence = frozenset({"M"})
    phase = "physical"
    reads = ("drivers.month", "~money.month", "~commodities.month", "~builds.plantings", "~exchanges.hedge")
    writes = ("plantations.output", "plantations.index", "plantations.value", "plantations.farm_income", "plantations.labour_demand",
              "plantations.area")

    def __init__(self) -> None:
        self.models: dict[str, vt.CropModel] | None = None
        self.last: str | None = None                  # the last month stepped
        self.unit_value: dict[str, float] = {}        # Rs per tonne at 1949 prices (A-PL-6)
        self.history: dict[str, dict] = {}
        self._cpi0: float | None = None
        self.new_ha: dict[str, float] = {}            # T-0087 item 2 (W-1E): hectares planted from the land sales, by crop (A-WE2)

    # ---- set-up
    def _build(self) -> None:
        cfg = config()
        self.models = {}
        for c in CROPS:
            cal = cfg["calibrated"][c]
            if cal["a0_ha"] <= 0.0:
                raise ValueError(f"plantations: {c} is not calibrated (run python -m kerala_sim.world.engines.plantations)")
            self.models[c] = vt.CropModel.start(spec_of(c), cal["a0_ha"], cal["scale"], cfg["start_year"])
        self.unit_value = self._unit_values()
        self.last = None

    def _unit_values(self) -> dict[str, float]:
        cfg = config()
        com = yaml.safe_load((paths.SIM / "params" / "commodities.yaml").read_text(encoding="utf-8"))["commodities"]
        prod = yaml.safe_load((paths.SIM / "params" / "econ_production.yaml").read_text(encoding="utf-8"))["price_source"]["plantations"]
        y = cfg["start_year"]
        q = {c: vt.potential_t(self.models[c].spec, self.models[c].area, y, self.models[c].scale) for c in CROPS}
        u = {c: com[c]["base_crore"] * 1.0e7 / q[c] for c in ("rubber", "tea")}
        v_rub = com["rubber"]["base_crore"] * 1.0e7
        w_rub, w_cof = prod["Rubber, RSS3"], prod["Coffee, Arabica"]
        u["coffee"] = v_rub * (w_cof / w_rub) / q["coffee"]
        return u

    def _replay(self, world, upto: str) -> None:
        """A run that starts after 1949-01 (the approved end-1951 World): step the models over the months before `upto` on the drivers."""
        cfg = config()
        for lb in month_labels(f"{cfg['start_year']}-01", upto):
            if lb >= upto:
                break
            d = drivers.month(lb)
            self._advance(lb, d["prices"], d["wpi_india"])

    def _advance(self, label: str, prices: dict, wpi: float) -> dict:
        y, m = int(label[:4]), int(label[5:7])
        rec = {c: self.models[c].step(y, m, real_rel(prices, wpi, c)) for c in CROPS}
        self.last = label
        return rec

    # ---- the month
    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.models is None:
            self._build()
        if self.last is None and tick.label > f"{config()['start_year']}-01":
            self._replay(world, tick.label)
        d = world.get("drivers.month", self.key)
        if tick.year >= 1955:      # T-0089 C2 (A-EX8): the growers' price move is damped by hedging (rubber)
            from .exchanges import damp_prices
            d = {**d, "prices": damp_prices(world, d["prices"], self.key)}
        rec = self._advance(tick.label, d["prices"], d["wpi_india"])
        self._plant_sales(world, tick, rec)
        cfg = config()
        label = tick.label
        rel = {c: real_rel(d["prices"], d["wpi_india"], c) for c in CROPS}
        q = {c: rec[c]["q_t"] for c in CROPS}
        q0 = {c: rec[c]["q0_t"] for c in CROPS}
        w = {c: q0[c] * self.unit_value[c] for c in CROPS}
        tw = sum(w.values())
        index = sum(w[c] * (q[c] / q0[c] if q0[c] > 0.0 else 1.0) for c in CROPS) / tw if tw > 0.0 else 1.0
        value = {c: q[c] * self.unit_value[c] * rel[c] * 1.0e-5 for c in CROPS}           # Rs lakh
        out = {"label": label, "tonnes": q, "base_tonnes": q0, "tau": {c: rec[c]["tau"] for c in CROPS},
               "rel_price": rel, "planted_new_ha": {c: rec[c]["planted_new_ha"] for c in CROPS},
               "replanted_ha": {c: rec[c]["replanted_ha"] for c in CROPS}}
        area = {c: {"planted_ha": rec[c]["area_ha"], "base_planted_ha": rec[c]["base_area_ha"],
                    "bearing_ha": self.models[c].bearing_ha(tick.year)} for c in CROPS}
        income, labour = self._farm_income(world, label, value, rec)
        world.put("plantations.output", out, self.key)
        world.put("plantations.index", {cfg["sector"]: index}, self.key)
        world.put("plantations.value", value, self.key)
        world.put("plantations.farm_income", income, self.key)
        world.put("plantations.labour_demand", labour, self.key)
        world.put("plantations.area", area, self.key)
        self.history[label] = {"index": index, "tonnes": q, "tau": out["tau"]}
        ind = {"plantation_index": round(index, 4)}
        for c in CROPS:
            ind[f"{c}_output_t"] = round(q[c], 1)
        return Result(indicators=ind, assumptions=["A-PL-1", "A-PL-2", "A-PL-3", "A-PL-4", "A-PL-5", "A-PL-6", "A-PL-7"])

    def _plant_sales(self, world, tick: Tick, rec: dict) -> None:
        """T-0087 item 2 (A-WE3): the hectares the builds engine published last month (the land sales after their planting lag) are planted now, in the area
        only, not the no-response stock: they are policy, so the price-induced index (P01) rises with them. The record's area is brought up to date."""
        try:
            pl = world.get("~builds.plantings", self.key)
        except KeyError:
            return
        if not pl or not pl.get("ha"):
            return
        for c in CROPS:
            ha = float(pl["ha"].get(c, 0.0))
            if ha > 0.0:
                vt.plant(self.models[c].area, tick.year, ha)
                self.new_ha[c] = self.new_ha.get(c, 0.0) + ha
                rec[c]["area_ha"] = float(self.models[c].area.sum())

    # ---- D04
    @staticmethod
    @functools.lru_cache(maxsize=None)
    def _taluk_weights(crop: str) -> tuple:
        shares = ck.division_shares()["rice"]
        cfg = config()
        div = dict(shares)
        if crop == "tea":
            m = cfg["tea_malabar_share"]
            rest = {d: s for d, s in shares.items() if d in ("travancore", "cochin")}
            tot = sum(rest.values())
            div = {d: 0.0 for d in shares}
            for d in rest:
                div[d] = (1.0 - m) * rest[d] / tot
            div["malabar"] = m
        vec = np.zeros(76)
        for d, s in div.items():
            if s > 0.0:
                vec += s * ck.taluk_shares(d)
        return tuple((vec / vec.sum()).tolist())

    def _farm_income(self, world, label: str, value: dict, rec: dict) -> tuple[dict, dict]:
        cfg = config()["farm_income"]
        try:
            cm = world.get("~commodities.month", self.key)
            duty = (cm or {}).get("duty_lakh", {}) if (cm or {}).get("active") else {}
        except KeyError:
            duty = {}
        wage_idx = 1.0
        if label >= cfg["wage_cpi_from"]:
            try:
                mo = world.get("~money.month", self.key)
                cpi = float((mo or {}).get("cpi_kerala"))
                if self._cpi0 is None:
                    self._cpi0 = cpi
                wage_idx = cpi / self._cpi0
            except (KeyError, TypeError):
                pass
        by_crop, small_medium, wages, days = {}, np.zeros(76), np.zeros(76), np.zeros(76)
        for c in CROPS:
            ten = cfg["tenure"][c]
            gate = value[c] * cfg["farm_gate"] - float(duty.get(c, 0.0))
            planted = rec[c]["area_ha"]
            new = min(planted, self.new_ha.get(c, 0.0))
            if new > 0.0 and planted > 0.0:             # T-0087 item 2: the sold land is half smallholders, half estates (steer plan-export-crops), by area
                sm = float(fp_cfg()["export_crops"]["smallholder_share"])
                w_new = new / planted
                ten = {"small": ten["small"] * (1 - w_new) + sm * w_new, "medium": ten["medium"] * (1 - w_new),
                       "estate": ten["estate"] * (1 - w_new) + (1.0 - sm) * w_new}
            est_share = ten["estate"]
            tau = rec[c]["tau"]
            est_days = planted * est_share * cfg["workers_per_ha"][c] * cfg["days"] / 12.0 * tau
            wage = est_days * cfg["wage_rs_day"][c] * wage_idx * 1.0e-5
            w = np.array(self._taluk_weights(c))
            sm = gate * (ten["small"] + ten["medium"])
            by_crop[c] = {"gate_lakh": gate, "small": gate * ten["small"], "medium": gate * ten["medium"],
                          "estate_gross": gate * est_share, "estate_wages": wage, "estate_surplus": gate * est_share - wage,
                          "duty_lakh": float(duty.get(c, 0.0)), "estate_person_days": est_days}
            small_medium += sm * w
            wages += wage * w
            days += est_days * w
        income = {"label": label, "by_crop": by_crop, "smallholder_total_lakh": float(small_medium.sum()),
                  "estate_wages_total_lakh": float(wages.sum()), "taluk_smallholder_lakh": small_medium.tolist(),
                  "taluk_estate_wages_lakh": wages.tolist()}
        return income, {"label": label, "person_days_by_taluk": days.tolist()}

    # ---- persistence
    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {"last": self.last, "unit_value": self.unit_value, "cpi0": self._cpi0,
                **({"new_ha": self.new_ha} if self.new_ha else {}),
                "models": {c: m.to_dict() for c, m in (self.models or {}).items()}}
        (folder / "plantations.json").write_text(json.dumps(data), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "plantations.json"
        if not p.is_file():
            return
        d = json.loads(p.read_text(encoding="utf-8"))
        self._build()
        for c, md in d["models"].items():
            self.models[c].load_dict(md)
        self.last = d["last"]
        self.unit_value = d["unit_value"]
        self._cpi0 = d.get("cpi0")
        self.new_ha = {k: float(v) for k, v in (d.get("new_ha") or {}).items()}


if __name__ == "__main__":
    for crop, v in calibrate_all().items():
        print(f"  {crop}: {{a0_ha: {v['a0_ha']}, scale: {v['scale']}}}")
