"""Firms (T-0071, D5 section 6.4, K3). Off before 1952-01.

Large firms by sector decide investment each January against a hurdle built from the risk channels (strikes, power, the credit
rate, policy risk, riots, O02); entry is Poisson; state enterprises follow the government's industry choices. The firms'
spending is published as `firms.spend` (Rs lakh a year by sector, spread evenly) and `firms.stock`.

L-1b (T-0069b): posting that spending to the ledger with legs in ledger_legs.yaml (the -Rs 571 lakh MISSING-FLOW). The post
kind needs a rule and a payee table the ledger owner has not defined; the channel is ready for the ledger to read.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..engines.community import _months_between


def config() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "firms_agent.yaml").read_text(encoding="utf-8"))


class FirmsAgent(BaseEngine):
    key = "firms_agent"
    cadence = frozenset({"M"})
    phase = "market"
    reads = ("~development.power", "~money.credit", "~community.tension")
    writes = ("firms_agent.spend", "firms_agent.stock", "firms_agent.hurdle")
    handles = ("strike",)
    POST_LEDGER = True                   # False: the report of T-0069b compares the MISSING-FLOW with and without the L-1b posts
    posts = ("wage:firms_agent", "gov_purchase:firms_agent", "sales:firms_agent")      # L-1b: legs in params/ledger_legs.yaml

    def __init__(self) -> None:
        self.cfg = config()
        self.n = {s: float(v["firms"]) for s, v in self.cfg["sectors"].items()}
        self.annual: dict[str, float] = {s: 0.0 for s in self.cfg["sectors"]}
        self.cat = None
        self.strikes: list[dict] = []          # {label, sector, person_days}: from the labour engine's `strike` bus items

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """Item 8: strike risk comes from the `strike` events (persons x days), by firm sector (A-FI6)."""
        if event.get("source") == "hazards":
            return Result()
        size = event.get("size") or {}
        self.strikes.append({"label": tick.label, "sector": self.sector_of(event.get("sector", "")),
                             "person_days": float(size.get("persons", 0)) * float(size.get("days", 0))})
        return Result()

    def sector_of(self, unit_label: str) -> str:
        t = (unit_label or "").lower()
        for kw, sec in self.cfg["strike_sector_keywords"].items():
            if kw in t:
                return sec
        return self.cfg["strike_default_sector"]

    def strike_risk(self, sector: str, label: str) -> float:
        """Person-days lost in the sector over the trailing 12 months over the norm, capped at 1 (A-FI6)."""
        tot = sum(x["person_days"] for x in self.strikes if x["sector"] == sector and _months_between(x["label"], label) < 12)
        return min(1.0, tot / float(self.cfg["strike_person_days_norm"]))

    def _get(self, world, path, default):
        try:
            v = world.get(path, self.key)
        except KeyError:
            return default
        return default if v is None else v

    def risks(self, world, tick) -> dict:
        pw = self._get(world, "~development.power", {}) or {}
        credit = self._get(world, "~money.credit", {}) or {}
        tension = self._get(world, "~community.tension", {}) or {}
        gov = world.by_key.get("government")
        pol = 0.0
        if gov is not None:
            from ..catalogue import Catalogue
            self.cat = self.cat or Catalogue.load()
            for i, lbl in getattr(gov, "adopted_at", {}).items():
                e = self.cat.by_id.get(i, {})
                if _months_between(lbl, tick.label) <= self.cfg["policy_risk_months"] and float(e.get("controversy") or 0.0) > 0.5:
                    pol += 1.0
        return {"power": float(pw.get("shortfall", 0.0) or 0.0), "credit": float(credit.get("lending_rate", 0.0) or 0.0),
                "policy": min(1.0, pol / self.cfg["policy_risk_norm"]), "riot": min(1.0, sum(tension.values()) if tension else 0.0)}

    def hurdle(self, risks: dict, strike: float = 0.0) -> float:
        h = self.cfg["hurdle"]
        return float(h["base"]) + float(h["strike"]) * float(strike) + sum(float(h[k]) * float(v) for k, v in risks.items() if k != "strike")

    def _state_capex(self, world, tick) -> float:
        gov = world.by_key.get("government")
        if gov is None:
            return 0.0
        from ..catalogue import Catalogue
        self.cat = self.cat or Catalogue.load()
        c, n = self.cfg, 0
        for i, lbl in getattr(gov, "adopted_at", {}).items():
            e = self.cat.by_id.get(i, {})
            if e.get("domain") in c["state_domains"] and e.get("kind") in c["state_kinds"] and _months_between(lbl, tick.label) <= c["state_months"]:
                n += 1
        return n * float(c["state_capex_lakh_per_entry"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        c = self.cfg
        if tick.label < c["active_from"]:
            return res
        risks = self.risks(world, tick)
        hurdles = {sec: self.hurdle(risks, self.strike_risk(sec, tick.label)) for sec in c["sectors"]}
        hurdle = sum(hurdles.values()) / len(hurdles)
        if tick.month == int(c["decision_month"]):
            for s, v in c["sectors"].items():
                gap = float(v["ret"]) - hurdles[s]
                p_inv = 1.0 / (1.0 + math.exp(-c["logistic_k"] * gap))
                firms = int(round(self.n[s]))
                inv = int(rng.binomial(firms, p_inv)) if firms > 0 else 0
                exits = int(rng.binomial(firms, c["exit_prob"])) if gap < -c["exit_margin"] and firms > 0 else 0
                self.n[s] = max(0.0, self.n[s] - exits)
                self.annual[s] = inv * float(v["capex_lakh"])
                res.draws.append({"engine": self.key, "label": tick.label, "what": f"invest {s}", "p": round(p_inv, 4), "value": inv})
        entries = 0
        for s, v in c["sectors"].items():
            lam = float(v["entry_per_year"]) * math.exp(c["entry_k"] * (float(v["ret"]) - hurdles[s])) / 12.0
            k = int(rng.poisson(lam))
            self.n[s] += k
            entries += k
        state = self._state_capex(world, tick)
        spend = {s: round(a / 12.0, 4) for s, a in self.annual.items()}
        spend["state_enterprises"] = round(state / 12.0, 4)
        world.put("firms_agent.spend", {"label": tick.label, "lakh": spend}, self.key)
        world.put("firms_agent.stock", {s: round(x, 3) for s, x in self.n.items()}, self.key)
        world.put("firms_agent.hurdle", {"label": tick.label, "hurdle": round(hurdle, 5), "by_sector": {k: round(v, 5) for k, v in hurdles.items()},
                                                             "risks": {k: round(v, 5) for k, v in risks.items()},
                                                             "strike_risk": {sec: round(self.strike_risk(sec, tick.label), 5) for sec in c["sectors"]}}, self.key)
        priv = sum(v for k, v in spend.items() if k != "state_enterprises")
        if priv > 0 and self.POST_LEDGER:      # the private firms' own labour spending, paid to households (A-FI7)
            wages = priv * float(c["wage_share"])
            res.posts.append({"kind": "wage:firms_agent", "frm": "firm", "to": "hh", "amount_lakh": round(wages, 6)})
            # T-0075a item 7 (A-FI8, weak): the sales receipts that closed no flow: households spend a share of those wages on the firms' goods
            res.posts.append({"kind": "sales:firms_agent", "frm": "hh", "to": "firm", "amount_lakh": round(wages * float(c.get("sales_share_of_wages", 0.8)), 6)})
        if state > 0 and self.POST_LEDGER:     # state enterprises' capital spending, bought by the treasury (the state's own spending)
            res.posts.append({"kind": "gov_purchase:firms_agent", "frm": "gov", "to": "firm", "amount_lakh": round(state / 12.0, 6)})
        res.indicators = {"firms_hurdle": round(hurdle, 5), "firms_spend_lakh": round(sum(spend.values()), 4), "firms_entries": entries}
        res.assumptions = ["A-FI1", "A-FI2", "A-FI3", "A-FI4", "A-FI5"]
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "firms_agent.json").write_text(json.dumps({"n": self.n, "annual": self.annual, "strikes": self.strikes}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "firms_agent.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.n, self.annual, self.strikes = d["n"], d["annual"], d.get("strikes", [])
