"""D21 F1: the government payroll, shadow (sim/design/D21-public-finance.md section 3; params/payroll.yaml; kit kits/payroll.py).

Each month: filled posts move towards the sanctioned posts; in the budget month the posts of each cadre are sanctioned from its driver (school-age
children, hospital beds, population). Publishes payroll.year (posts, filled, wage bill by cadre and by budget head, the wage share of each head) and
indicators. Posts nothing and changes no head in F1: the heads keep their totals (F4 makes the payroll live). Off before `from` (params).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..kits import payroll as pk


def config() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "payroll.yaml").read_text(encoding="utf-8"))


class Payroll(BaseEngine):
    key = "payroll"
    cadence = frozenset({"M"})
    phase = "public"
    after = ("capacity", "econ")
    reads = ("~demography.N", "capacity.stocks", "econ.budget", "government.budget")
    writes = ("payroll.year",)
    posts = ()

    def __init__(self) -> None:
        self.cfg = config()
        self.cadres: dict[str, dict] | None = None
        self.base: dict = {}
        self.last_budget: str | None = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _drivers(self, world) -> dict:
        out = {}
        try:
            N = np.asarray(world.get("~demography.N", self.key), float)
            lo, hi = self.cfg["school_age"]
            out["population"] = float(N.sum())
            out["school_age"] = float(N[..., lo:hi + 1].sum())
        except KeyError:
            pass
        try:
            st = (world.get("capacity.stocks", self.key) or {}).get("stocks") or {}
            for k in ("beds", "dispensaries", "classrooms", "roads"):
                if k in st:
                    out[k] = float(st[k])
        except KeyError:
            pass
        return out

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if tick.label < self.cfg["from"]:
            return Result()
        drv = self._drivers(world)
        if self.cadres is None:                                  # the opening table, at the first month
            self.base = dict(drv)
            self.cadres = {n: {"posts": float(c["posts0"]), "filled": float(c["posts0"]) * float(c.get("filled0_share", 1.0))} for n, c in self.cfg["cadres"].items()}
        try:
            gb = world.get("government.budget", self.key) or {}
        except KeyError:
            gb = {}
        if gb.get("label") and gb.get("label") != self.last_budget and gb.get("label") == tick.label:       # the budget month: sanction
            self.last_budget = gb["label"]
            for n, c in self.cfg["cadres"].items():
                tgt = pk.driver_target(c, drv, self.base)
                self.cadres[n]["target"] = tgt
                self.cadres[n]["posts"] = pk.sanction(self.cadres[n]["posts"], tgt, float(self.cfg["max_post_growth"]))
        da = float(self.cfg["da"])
        bill, by_head = {}, {}
        for n, c in self.cfg["cadres"].items():
            cd = self.cadres[n]
            cd["filled"] = pk.fill_step(cd["filled"], cd["posts"], float(c.get("recruit_months", self.cfg["recruit_months"])))
            b = pk.wage_bill_lakh(cd["filled"], float(c["basic_rs_month"]), da, float(c.get("allowances", 0.0)))
            bill[n] = b
            by_head[c["budget_head"]] = by_head.get(c["budget_head"], 0.0) + b
        try:
            heads = (world.get("econ.budget", self.key) or {}).get("heads") or {}
        except KeyError:
            heads = {}
        share = {h: round(v / float(heads[h]), 4) for h, v in by_head.items() if float(heads.get(h, 0.0) or 0.0) > 0}
        total = sum(bill.values())
        rev_spend = sum(float(v) for v in heads.values()) if heads else None
        doc = {"label": tick.label, "da": da, "cadres": {n: {k: round(v, 1) for k, v in cd.items()} for n, cd in self.cadres.items()},
               "wage_bill_lakh": {n: round(v, 2) for n, v in bill.items()}, "by_head_lakh": {h: round(v, 2) for h, v in by_head.items()},
               "share_of_head": share, "total_lakh": round(total, 2), "share_of_heads_total": round(total / rev_spend, 4) if rev_spend else None}
        world.put("payroll.year", doc, self.key)
        ind = {"payroll_wage_bill_lakh": round(total, 1), "payroll_employees": round(sum(cd["filled"] for cd in self.cadres.values()), 0)}
        if "teachers_govt" in self.cadres:
            ind["payroll_teachers"] = round(self.cadres["teachers_govt"]["filled"] + self.cadres.get("teachers_aided", {}).get("filled", 0.0), 0)
        if rev_spend:
            ind["payroll_share_of_heads"] = round(total / rev_spend, 4)
        return Result(indicators=ind, assumptions=["A-PF-1", "A-PF-2", "A-PF-3", "A-PF-4"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "payroll.json").write_text(json.dumps({"cadres": self.cadres, "base": self.base, "last_budget": self.last_budget}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "payroll.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.cadres, self.base, self.last_budget = d.get("cadres"), d.get("base", {}), d.get("last_budget")
