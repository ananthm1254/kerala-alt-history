"""Capacity by head (T-0058, F01): ordinary spending builds teachers, beds, dispensaries and road miles (kits/capacity.py). Native from 1952-01 (phase `public`, after
econ and development); off before: canon has no capacity stocks, and the 1951 opening stocks are params/capacity.yaml.

Writes capacity.stocks (units by head, the per-head index S/S0, teachers per 1,000 children-free population not claimed: only totals and indices) and capacity.index
({head: S / S0}, read by health for beds, by T-0061 for roads, by D-edu later for teachers). Also the bus `load_shedding` (W02) when development's power shortfall reaches
the threshold (once a spell). No double count: the budget heads are ordinary spending; Development Fund projects add their capacity in development, and the flood repair
the disasters engine adds to the public works head is taken out before roads are fed (A-FC-4).
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..events import make_event
from ..kits import capacity as ck
from kerala_sim import yamlcache


def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "capacity.yaml"))


class Capacity(BaseEngine):
    key = "capacity"
    cadence = frozenset({"M"})
    phase = "public"
    after = ("econ", "development")
    reads = ("econ.budget", "~money.month", "~disasters.ledger", "development.power", "government.budget", "~payroll.year")
    writes = ("capacity.stocks", "capacity.index")
    posts = ()

    def __init__(self) -> None:
        self.cfg = config()
        self.heads: dict[str, dict] = {k: ck.new_stock(h["stock0"], h["delta"], h["lag"], spend0=float(h["spend0_lakh"]) * float(h["share"]))
                                       for k, h in self.cfg["heads"].items()}
        self.cpi0: float | None = None
        self.shedding = False
        self.schemes: dict = {"budget": None, "year": None, "by_head": {}, "queue": [], "own": {}, "built": {}}   # D21 F3 (A-PF-P8)
        self.live0: dict | None = None       # D21 F4 (A-PF-8): {teachers stock, payroll teachers} at the first live month

    def _live(self, world, tick: Tick) -> dict | None:
        """D21 F4: params/payroll.yaml `live` when the payroll is live this month (from its from_year, lever fiscal.payroll.live), else None."""
        from .payroll import config as _pcfg
        lv = _pcfg().get("live") or {}
        if not lv or tick.year < int(lv.get("from_year", 9999)):
            return None
        try:
            if not int(world.param("fiscal.payroll.live", tick.label)):
                return None
        except Exception:                                  # noqa: BLE001  (no params engine: unit tests)
            pass
        return lv

    def _payroll_teachers(self, world) -> float | None:
        try:
            cd = (world.get("~payroll.year", self.key) or {}).get("cadres") or {}
        except KeyError:
            return None
        t = sum(float(v.get("filled", 0.0)) for n, v in cd.items() if n.startswith("teachers"))
        return t if t > 0 else None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _relief_lakh(self, world, year: int) -> float:
        try:
            led = world.get("~disasters.ledger", self.key) or []
        except KeyError:
            return 0.0
        return sum(float(e.get("lakh", 0.0)) for e in led if int(e.get("year", 0)) == year and e.get("head") == "public works")

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        try:
            bud = world.get("econ.budget", self.key)
            money = world.get("~money.month", self.key)
        except KeyError:
            return Result()
        if not bud or int(bud.get("year", 0)) != tick.year:
            return Result()
        cpi = float(money["cpi_kerala"])
        if self.cpi0 is None:
            self.cpi0 = cpi
        rel = cpi / self.cpi0
        relief = self._relief_lakh(world, tick.year)
        out, ind = {}, {}
        lv = self._live(world, tick)
        pt = self._payroll_teachers(world) if lv and lv.get("teachers_from_payroll") else None
        for name, h in self.cfg["heads"].items():
            spend = float(bud["heads"].get(h["budget_head"], 0.0))
            if name == self.cfg.get("exclude_relief_from"):
                spend = max(0.0, spend - relief)
            real = spend * float(h["share"]) / rel
            if name == "teachers" and pt is not None:           # A-PF-8: teachers are filled posts (the payroll), scaled to this stock at the first live month
                if self.live0 is None:
                    self.live0 = {"teachers": self.heads[name]["stock"], "payroll_teachers": pt}
                self.heads[name]["stock"] = self.live0["teachers"] * pt / self.live0["payroll_teachers"]
                out[name] = round(self.heads[name]["stock"], 3)
                ind[f"cap_{name}"] = round(self.heads[name]["stock"], 1)
                continue
            before = self.heads[name]["stock"]
            r = ck.step(self.heads[name], real)
            if lv and name in (lv.get("maintain_only") or []) and self.heads[name]["stock"] > before:
                self.heads[name]["stock"] = before                # A-PF-9: revenue spending keeps the stock up; new units come from the Plan's schemes
            out[name] = round(self.heads[name]["stock"], 3)
            ind[f"cap_{name}"] = round(self.heads[name]["stock"], 1)
        sch = self._schemes(world, tick, cpi)
        for n, v in sch.get("own", {}).items():
            out[n] = round(v, 3)
            ind[f"cap_{n}"] = round(v, 1)
        index = {n: self.heads[n]["stock"] / self.heads[n]["s0"] for n in self.heads}
        world.put("capacity.stocks", {"label": tick.label, "stocks": out, "units": {n: h["unit"] for n, h in self.cfg["heads"].items()}, "relief_excluded_lakh": relief,
                                         "pipeline": {n: round(sum(self.heads[n]["queue"]), 4) for n in self.heads},
                                         **({"plan_schemes": sch} if sch else {})}, self.key)
        world.put("capacity.index", index, self.key)
        bus = []
        try:
            pw = world.get("development.power", self.key)
        except KeyError:
            pw = None
        from . import infra as _if                          # D33 (A-IF-1..7): I1's power balance, lagged, while infra.links.power is live
        pw = _if.read(world, tick.label, "power", "infra.power") or pw
        if pw:
            thr = float(self.cfg["power"]["load_shedding_threshold"])
            s = float(pw["shortfall"])
            if s >= thr and not self.shedding:
                bus.append(make_event("load_shedding", self.key, tick, day=1, size={"hours_daily": round(s * float(self.cfg["power"]["hours_per_day_at_full"]), 2)},
                                      shortfall=round(s, 4), supply_mw=pw["supply_mw"], base_load_mw=pw["base_load_mw"]))
            self.shedding = s >= thr
        return Result(indicators=ind, bus=bus, assumptions=["A-FC-1", "A-FC-2", "A-FC-3", "A-FC-4", "A-EM-W02"])

    def _schemes(self, world, tick: Tick, cpi: float) -> dict:
        """D21 F3 (A-PF-P8): the Annual Plan's capital by head of development (government.budget annual_plan.by_head, for the calendar year `year`)
        is spent evenly over that year's months and buys units at the scheme unit costs (scaled by the CPI); units arrive after the lag and are
        added to the capacity stock named, or to the Plan's own stock (classrooms, irrigated acres) that depreciates at `delta`."""
        from ..kits import plan as plan_kit
        sc = ((plan_kit.cfg().get("annual_plan") or {}).get("schemes") or {})
        if not sc:
            return {}
        st = self.schemes
        try:
            bud = world.get("government.budget", self.key) or {}
        except KeyError:
            bud = {}
        ap = bud.get("annual_plan") or {}
        if ap.get("by_head") and bud.get("label") != st["budget"]:
            st["budget"], st["year"], st["by_head"] = bud.get("label"), int(ap["year"]), dict(ap["by_head"])
        cost_mult, lag_mult = 1.0, 1.0                     # levers fiscal.schemes.cost_mult / lag_mult (policy/params/public_finance.yaml)
        try:
            cost_mult = float(world.param("fiscal.schemes.cost_mult", tick.label))
            lag_mult = float(world.param("fiscal.schemes.lag_mult", tick.label))
        except Exception:                                  # noqa: BLE001  (no params engine: unit tests)
            pass
        price = cpi / float(sc["cpi_ref"]) * cost_mult
        y, m = tick.year, tick.month
        from . import infra as _if                          # D33 IF-U3: while infra.links.plan_heads is live the Plan's road and irrigation money is I1's
        i1 = _if.live(world, "plan_heads", tick.label)
        for name, c in sc["stocks"].items():
            if i1 and name in ("road_miles", "irrigated_acres"):
                continue
            if c.get("delta") is not None and name in st["own"]:
                st["own"][name] *= 1.0 - float(c["delta"]) / 12.0
            if st["year"] == y:
                units = float(st["by_head"].get(c["head"], 0.0)) / 12.0 * float(c["share"]) / (float(c["unit_lakh"]) * price)
                if units > 0:
                    k = (y * 12 + m - 1) + int(round(float(c["lag"]) * lag_mult))
                    st["queue"].append({"due": f"{k // 12}-{k % 12 + 1:02d}", "stock": name, "units": units})
        keep = []
        for q in st["queue"]:
            if q["due"] <= tick.label:
                c = sc["stocks"][q["stock"]]
                if c.get("capacity") in self.heads:
                    self.heads[c["capacity"]]["stock"] += q["units"]
                else:
                    st["own"][q["stock"]] = st["own"].get(q["stock"], 0.0) + q["units"]
                st["built"][q["stock"]] = st["built"].get(q["stock"], 0.0) + q["units"]
            else:
                keep.append(q)
        st["queue"] = keep
        return {"own": dict(st["own"]), "built": {k: round(v, 2) for k, v in st["built"].items()},
                "pipeline": {n: round(sum(q["units"] for q in keep if q["stock"] == n), 2) for n in sc["stocks"]}}

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "capacity.json").write_text(json.dumps({"heads": self.heads, "cpi0": self.cpi0, "shedding": self.shedding, "schemes": self.schemes, "live0": self.live0}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "capacity.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.heads, self.cpi0, self.shedding = d["heads"], d["cpi0"], d["shedding"]
            self.schemes = d.get("schemes", self.schemes)
            self.live0 = d.get("live0")
