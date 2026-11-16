"""The production layer in the World (D20 section 4, sim/design/D20-production-layer.md). Phase `close`, every month.

Off to 1958, shadow from 1959-01 (params/world_modes.yaml): nothing reads it, it posts nothing.
  * The first month it runs, it calibrates its opening establishments to the econ engine's last closed year
    (econ.year: the approved 1958 close when the World starts in 1959), exactly by sector (calibrate.build).
  * Each December it steps the year with the World's own figures (A-PD-27): real growth and the investment share from
    econ.year, earnings from labour.month, the hurdle and strike risk from firms_agent.hurdle, the power shortfall from
    development.power, consumer prices for the tradables' price until a world price per good is joined. It also steps
    the frozen twin (no new techniques, no learning) and publishes the index of each sector (real value added / twin).
Writes prod.year (sector table, index, tiers, technique shares, CO2), prod.goods (output, demand, net trade, price) and
prod.taluk (workers, real value added and main goods by taluk, A-PD-32).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ...prod import calibrate, catalog, kernel, taluks
from ...prod.catalog import SECTORS
from ...prod.state import ProdState
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak


def _get(world, path, key):
    try:
        return world.get(path, key)
    except (KeyError, ShadowLeak):
        return None


def world_inputs(y: dict, base: dict, labour: dict | None, hurdle: dict | None, power: dict | None, mode: str) -> dict:
    """The kernel's inputs for the year of `y` (econ.year) against the base year's record `base` (A-PD-27)."""
    real = float(base.get("_real_index", 1.0))
    g = float(y.get("real_growth_pct", 0.0)) / 100.0
    real_idx = float(y.get("_real_index", real * (1.0 + g)))
    pop_idx = float(y.get("workers_k", 1.0)) / max(float(base.get("workers_k", 1.0)), 1e-9)
    inv_sh, inv_sh0 = float(y.get("investment_share", 0.08)), float(base.get("investment_share", 0.08))
    gov, gov0 = float(y.get("rev_spend_gdp_pct", 6.0)), float(base.get("rev_spend_gdp_pct", 6.0))
    inp = {"year": int(y["year"]), "mode": mode,
           "hh_growth": {"all": real_idx * (1.0 - inv_sh) / max(1.0 - inv_sh0, 1e-9)},
           "income_pc": real_idx / max(pop_idx, 1e-9),
           "inv_growth": real_idx * inv_sh / max(inv_sh0, 1e-9),
           "gov_growth": real_idx * gov / max(gov0, 1e-9)}
    # A-PD-33 (C): labour productivity by sector = the economy's real output per worker x the sector's relative output
    # per worker (its share of value added over its share of workers, against the base). Econ owns both; the nominal
    # shares carry relative price moves too (no real value added by sector on econ.year yet).
    lp = []
    for s in SECTORS:
        v, e, v0, e0 = (float(d.get(f"{k}_{s}", 0.0) or 0.0) for d, k in ((y, "va"), (y, "emp"), (base, "va"), (base, "emp")))
        lp.append((v / e) / (v0 / e0) if min(v, e, v0, e0) > 0 else 1.0)
    inp["lab_prod"] = np.array(lp) * real_idx / max(pop_idx, 1e-9)
    cpi, cpi0 = float(y.get("cpi", 1.0)), float(base.get("cpi", 1.0))
    # A-PD-36: econ's sector value added (real, deflated by consumer prices) and workers, for a sector's entry
    beta = calibrate.econ_betas()
    inp["econ_sector"] = {"va_real": np.array([float(y.get(f"va_{s}", 0.0)) / 100.0 * float(y.get("gdp_crore", 0.0)) * 100.0 / max(cpi / cpi0, 1e-9)
                                               for s in SECTORS]),
                          "workers": np.array([float(y.get(f"emp_{s}", 0.0)) / 100.0 * float(y.get("workers_k", 0.0)) for s in SECTORS]),
                          "beta": np.array([beta.get(s, 0.6) for s in SECTORS]), "p_level": cpi / max(cpi0, 1e-9)}
    inp["p_border"] = cpi / max(cpi0, 1e-9)
    if labour and isinstance(labour.get("sector_wage_index"), dict) and isinstance(base.get("_wage"), dict):
        w = labour["sector_wage_index"]
        w0 = base["_wage"]
        ks = [k for k in w if k in w0 and w0[k]]
        if ks:
            inp["wage_index"] = float(np.mean([w[k] / w0[k] for k in ks]))
    if hurdle:
        sr = hurdle.get("strike_risk") or {}
        inp["militancy"] = np.array([float(sr.get(s, 0.0)) for s in SECTORS])
        bs, b0 = hurdle.get("by_sector") or {}, base.get("_hurdle") or {}
        inp["hurdle_rel"] = np.array([float(bs[s]) / float(b0[s]) if s in bs and b0.get(s) else 1.0 for s in SECTORS])
    if power:
        inp["power_ok"] = float(max(0.0, 1.0 - float(power.get("shortfall", 0.0) or 0.0)))
    return inp


class Prod(BaseEngine):
    key = "prod"
    cadence = frozenset({"M"})
    phase = "close"
    reads = ("econ.year", "labour.month", "firms_agent.hurdle", "development.power")
    writes = ("prod.year", "prod.goods", "prod.taluk")
    posts = ()

    def __init__(self) -> None:
        self.par = catalog.load_params()
        self.cat = catalog.load(self.par)
        self.st: ProdState | None = None
        self.twin: ProdState | None = None
        self.base: dict | None = None
        self.mode = "sovereign"
        self.years: dict = {}            # {year: {"year": prod.year, "goods": prod.goods}}, saved as years.json for reading runs

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _calibrate(self, world, y: dict) -> None:
        tg = calibrate.targets_from_econ_year(y)
        self.st = calibrate.build(self.cat, self.par, tg)
        self.twin = self.st.copy()
        lab = _get(world, "labour.month", self.key) or {}
        hd = _get(world, "firms_agent.hurdle", self.key) or {}
        self.base = {k: y[k] for k in ("year", "workers_k", "investment_share", "rev_spend_gdp_pct", "cpi") if k in y}
        self.base.update({k: v for k, v in y.items() if k.startswith(("va_", "emp_"))})
        self.base.update({"_real_index": 1.0, "_wage": lab.get("sector_wage_index") or {}, "_hurdle": hd.get("by_sector") or {}})
        self.real_index = 1.0

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = _get(world, "econ.year", self.key)
        if not y:
            return Result()
        if self.st is None:
            if int(y.get("year", 0)) != tick.year - 1:
                return Result()              # wait for a closed year before the first year this engine makes
            self._calibrate(world, y)
        if tick.month != 12 or int(y.get("year", 0)) != tick.year or self.st.year >= tick.year:
            return Result()
        self.real_index *= 1.0 + float(y.get("real_growth_pct", 0.0)) / 100.0
        inp = world_inputs({**y, "_real_index": self.real_index}, self.base, _get(world, "labour.month", self.key),
                           _get(world, "firms_agent.hurdle", self.key), _get(world, "development.power", self.key), self.mode)
        self.st, out = kernel.step(self.st, self.cat, self.par, inp)
        self.twin, tw = kernel.step(self.twin, self.cat, self.par, {**inp, "frozen": True})
        py, pg = publish(self.cat, self.st, out, tw), goods_table(self.cat, self.st, out)
        world.put("prod.year", py, self.key)
        world.put("prod.goods", pg, self.key)
        self.years[str(out["year"])] = {"year": {k: v for k, v in py.items() if k != "conversions"}, "goods": pg["goods"]}
        tm = taluks.TalukMap(self.cat, self.par, tick.year)          # A-PD-32: rebuilt each year (geography changes)
        world.put("prod.taluk", {"year": out["year"], "taluks": tm.table(out, works_taluk=self.st.cal.get("works"))}, self.key)
        return Result(assumptions=["A-PD-19", "A-PD-27"])

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "prod.json").write_text(json.dumps({"st": self.st.to_json(), "twin": self.twin.to_json(), "base": self.base,
                                                      "real_index": self.real_index}), encoding="utf-8")
        (folder / "years.json").write_text(json.dumps(self.years), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = folder / "prod.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.st, self.twin = ProdState.from_json(d["st"]), ProdState.from_json(d["twin"])
            self.base, self.real_index = d["base"], float(d["real_index"])
        y = folder / "years.json"
        self.years = json.loads(y.read_text(encoding="utf-8")) if y.is_file() else {}


def publish(cat, st: ProdState, out: dict, tw: dict) -> dict:
    va0 = st.cal["va_real_s"]
    idx = np.where(tw["va_real_s"] > 0, out["va_real_s"] / np.maximum(tw["va_real_s"], 1e-12), 1.0)
    tiers = catalog.load_params()["tiers"]
    return {"year": out["year"],
            "sectors": {s: {"va_real_lakh": round(float(out["va_real_s"][j]), 3), "va_real_index_1958": round(float(out["va_real_s"][j] / va0[j]), 5) if va0[j] > 0 else None,
                            "tech_index": round(float(idx[j]), 5), "workers_k": round(float(out["emp_s"][j]), 3),
                            "capital_lakh": round(float(out["capital_s"][j]), 2)} for j, s in enumerate(SECTORS)},
            "workers_by_tier_k": {t: round(float(v), 3) for t, v in zip(tiers, out["emp_tier"])},
            "technique_shares": {k: round(v, 4) for k, v in sorted(out["tech_share"].items())},
            "conversions": out["conversions"][:40],
            "displaced_k": {s: round(float(v), 3) for s, v in zip(SECTORS, out.get("displaced_k", np.zeros(len(SECTORS)))) if v > 0}, "investment_lakh": round(out["investment_lakh"], 2),
            "co2_t": round(out["co2_t"], 1), "biomass_t": round(out["biomass_t"], 1), "establishments": st.E}


def goods_table(cat, st: ProdState, out: dict) -> dict:
    return {"year": out["year"], "goods": {g: {"q": round(float(out["q"][i]), 3), "demand": round(float(out["D"][i]), 3),
                                              "net_trade": round(float(out["net"][i]), 3), "price": round(float(st.p[i]), 5)}
                                          for i, g in enumerate(cat.goods) if out["q"][i] > 0 or out["D"][i] > 0}}
