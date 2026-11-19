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
from .. import entities
from ..contract import BaseEngine, Result, Tick
from ..engines.community import _months_between
from kerala_sim import yamlcache


def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "firms_agent.yaml"))


class FirmsAgent(BaseEngine):
    key = "firms_agent"
    cadence = frozenset({"M"})
    phase = "market"
    reads = ("~development.power", "~money.credit", "~community.tension")
    reads = reads + ("~exchanges.month", "~econ.year", "~demography.N", "~money.month", "~econ_m.sector_month", "~econ_m.exports", "~development.flows")
    writes = ("firms_agent.spend", "firms_agent.stock", "firms_agent.hurdle", "firms_agent.light")
    handles = ("strike",)
    POST_LEDGER = True                   # False: the report of T-0069b compares the MISSING-FLOW with and without the L-1b posts
    posts = ("wage:firms_agent", "gov_purchase:firms_agent", "sales:firms_agent")      # L-1b: legs in params/ledger_legs.yaml

    def __init__(self) -> None:
        self.cfg = config()
        self.n = {s: float(v["firms"]) for s, v in self.cfg["sectors"].items()}
        self.annual: dict[str, float] = {s: 0.0 for s in self.cfg["sectors"]}
        self.cat = None
        self.row_ring: list = []                # T-0112 A-FI-X4: the last twelve months' rest-of-world exports (Rs lakh), from the trade lines (1956 on)
        self.row_label = None
        self.light: dict | None = None          # T-0089 C1: {"n": units, "ref": income-per-head reference}, created at 1955-01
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
        from . import infra as _if                          # D33: I1's power balance while infra.links.power is live
        pw = _if.read(world, tick.label, "power", "infra.power") or pw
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

    def _credit_for(self, sector: str, label: str, risks: dict, export_share: float) -> dict:
        """A-FI-X1 hook: the lending rate in the hurdle, cut for the exported share when the export-credit block is on (off by default)."""
        xc = getattr(self, "_xc", None)
        if xc and xc.get("active") and xc["by_sector"].get(sector):             # T-0112 C1 (A-FI-X2..X5): the RBK's concessional export refinance cuts the credit rate in the hurdle
            risks = dict(risks)
            risks["credit"] = max(0.0, risks["credit"] - xc["by_sector"][sector])
        ec = self.cfg.get("export_credit") or {}
        if ec.get("from") and label >= ec["from"] and sector in (ec.get("eligible_sectors") or []):
            r = dict(risks)
            r["credit"] = max(0.0, r["credit"] - float(ec["rate_discount"]) * float(export_share))
            return r
        return risks

    def _export_credit(self, world, tick: Tick, risks: dict) -> dict:
        """T-0112 C1: the month's export-credit cut by sector (kits/export_credit.py). Reads the bank rate (money.month), the lending rate (in `risks`) and last month's
        exports by sector (econ_m.sector_month). Inactive before the scheme's month."""
        from ..kits import export_credit as xcr
        if tick.label < xcr.cfg()["from"]:
            return {"active": False}
        try:
            bank = float((world.get("~money.month", self.key) or {}).get("bank_rate", 0.0))
        except KeyError:
            bank = 0.0
        try:
            sm = (world.get("~econ_m.sector_month", self.key) or {}).get("sectors") or {}
        except KeyError:
            sm = {}
        shares = {s: float(v.get("export_share", 0.0)) for s, v in self.cfg["sectors"].items()}
        shares["light_mfg"] = float(self.cfg["light_mfg"]["export_share"])
        exports = {s: float((sm.get(s) or {}).get("export_lakh", 0.0)) for s in self.cfg["sectors"]}
        try:                                                         # A-FI-X4: last month's rest-of-world exports join the trailing twelve
            lines = (world.get("~econ_m.exports", self.key) or {}).get("lines") or {}
            row = sum(float(v["by_partner"].get("rest_of_world", 0.0)) for v in lines.values())
            if lines and (not self.row_ring or self.row_label != tick.label):
                self.row_ring = (self.row_ring + [row])[-12:]
                self.row_label = tick.label
        except KeyError:
            pass
        row_annual = 12.0 * sum(self.row_ring) / len(self.row_ring) if self.row_ring else 0.0
        return xcr.compute(tick.label, risks["credit"], bank, shares, exports, row_annual)

    def _income_index(self, world) -> float | None:
        """A-FI-L5: income per head from the econ engine's published GDP over the working-age population, relative to its value at the first light_mfg month."""
        try:
            g = (world.get("~econ.year", self.key) or {}).get("gdp_crore")
            N = world.get("~demography.N", self.key)
        except KeyError:
            return None
        if not g:
            return None
        import numpy as np
        pop = float(np.asarray(N, float).sum())
        return float(g) / pop if pop > 0 else None

    def _light_step(self, world, tick: Tick, risks: dict, strike: float, res: Result, rng) -> None:
        """C1: the light-manufacturing sector. Entry Poisson against the hurdle, exit small and steady, jobs reach labour (labour.py reads firms_agent.light)."""
        c = self.cfg["light_mfg"]
        if tick.label < c["active_from"]:
            return
        inc = self._income_index(world)
        if self.light is None:
            self.light = {"n": float(c["start_units"]), "ref": inc, "entries": 0, "exits": 0, "wage_ref_jobs": float(c["start_units"]) * float(c["jobs_per_unit"])}
        L = self.light
        if L["ref"] is None and inc is not None:
            L["ref"] = inc
        idx = (inc / L["ref"]) if (inc and L["ref"]) else 1.0
        crowd = 0.0
        if c.get("real_from") and tick.label >= str(c["real_from"]) and inc:          # A-FI-L5b / A-FI-L11 (pilot 2026-11-19)
            try:
                cpi = float((world.get("~money.month", self.key) or {}).get("cpi_kerala") or 0.0)
                N = world.get("~demography.N", self.key)
                import numpy as np
                pop = float(np.asarray(N, float).sum())
            except KeyError:
                cpi, pop = 0.0, 0.0
            if cpi > 0 and pop > 0:
                if L.get("sw") is None:                            # the switch: the nominal index so far, then real growth from here
                    L["sw"] = {"idx": idx, "real": inc / cpi, "mkt": inc * pop / cpi, "n": max(L["n"], 1.0)}
                sw = L["sw"]
                idx = sw["idx"] * (inc / cpi) / sw["real"]           # A-FI-L5b: income per head in real terms (the nominal index rose with prices alone)
                mkt = (inc * pop / cpi) / sw["mkt"]                  # A-FI-L11: the market (real income) against the switch
                crowd = float(c.get("crowd_k", 0.0)) * math.log(max(L["n"], 1.0) / (sw["n"] * max(mkt, 1e-6)))
        ret = float(c["ret"]) - float(c["treaty_competition"]) + float(c["market_k"]) * (idx - 1.0) - crowd
        rk = self._credit_for("light_mfg", tick.label, risks, c["export_share"])
        relief = 0.0
        try:
            ex = world.get("~exchanges.month", self.key) or {}
            relief = float(ex.get("hurdle_relief_light", 0.0))
        except KeyError:
            pass
        try:                       # T-0125 (A-IN9, A-IN10): the Foreign Investment Act's tax holiday and the Kottayam estate, published by the development engine
            dfl = world.get("~development.flows", self.key) or {}
        except KeyError:
            dfl = {}
        relief += float(dfl.get("light_hurdle_relief", 0.0))
        hurdle = self.hurdle(rk, strike) - relief
        gap = ret - hurdle
        units = int(round(L["n"]))
        lam = L["n"] * float(c["entry_rate"]) * math.exp(float(c["entry_k"]) * (gap - float(c["gap_ref"]))) * float(dfl.get("light_entry_mult", 1.0)) / 12.0
        k = int(rng.poisson(lam))
        ex_n = int(rng.binomial(units, float(c["exit_rate"]) / 12.0)) if units > 0 else 0
        L["n"] = max(0.0, L["n"] + k - ex_n)
        L["entries"], L["exits"] = k, ex_n
        jobs = L["n"] * float(c["jobs_per_unit"])
        extra = (jobs - L["wage_ref_jobs"]) / 1000.0
        world.put("firms_agent.light", {"label": tick.label, "units": round(L["n"], 3), "jobs_k": round(jobs / 1000.0, 4), "extra_jobs_k": round(extra, 5),
                                        "gap": round(gap, 5), "hurdle": round(hurdle, 5), "ret": round(ret, 5), "income_index": round(idx, 5)}, self.key)
        if extra > 0:       # the jobs added since 1955-01 are paid out of new wages (the opening workforce is already in the household incomes)
            w = extra * 1000.0 * float(c["wage_rs_per_job_year"]) / 1.0e5 / 12.0
            res.posts.append({"kind": "wage:firms_agent", "frm": "firm", "to": "hh", "amount_lakh": round(w, 6)})
            res.posts.append({"kind": "sales:firms_agent", "frm": "hh", "to": "firm", "amount_lakh": round(w * float(self.cfg.get("sales_share_of_wages", 0.8)), 6)})
        res.indicators.update({"firms_light_units": round(L["n"], 1), "firms_light_jobs": round(jobs, 0), "firms_light_entries": k})
        res.draws.append({"engine": self.key, "label": tick.label, "what": "light_mfg entry", "p": round(lam, 4), "value": k})
        res.assumptions += ["A-FI-L1", "A-FI-L2", "A-FI-L3", "A-FI-L4", "A-FI-L5", "A-FI-L6", "A-FI-L7", "A-FI-L8", "A-FI-L9"]

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        c = self.cfg
        if tick.label < c["active_from"]:
            return res
        risks = self.risks(world, tick)
        risks["credit"] = risks["credit"] + credit_premium(world, tick.label)     # K3 F2 (A-FL-2): 0 while finance_links.F2 is shadow
        self._xc = self._export_credit(world, tick, risks)          # T-0112 C1: nothing before 1956-07
        relief = 0.0
        if tick.label >= c["light_mfg"]["active_from"]:        # T-0089: new issues on the exchange lower the large sectors' hurdle (A-EX7); nothing before 1955
            try:
                relief = float((world.get("~exchanges.month", self.key) or {}).get("hurdle_relief_large", 0.0))
            except KeyError:
                relief = 0.0
        hurdles = {sec: self.hurdle(self._credit_for(sec, tick.label, risks, v.get("export_share", 0.0)), self.strike_risk(sec, tick.label)) - relief
                   for sec, v in c["sectors"].items()}
        hurdle = sum(hurdles.values()) / len(hurdles)
        if tick.month == int(c["decision_month"]):
            for s, v in c["sectors"].items():
                gap = float(v["ret"]) - hurdles[s] + entities.mod(world, "firm_return_add", 0.0)      # A-NE2 (T-0110, default off)
                p_inv = 1.0 / (1.0 + math.exp(min(700.0, -c["logistic_k"] * gap)))      # numerically safe: 0 for a gap far below the hurdle
                firms = int(round(self.n[s]))
                inv = int(rng.binomial(firms, p_inv)) if firms > 0 else 0
                exits = int(rng.binomial(firms, c["exit_prob"])) if gap < -c["exit_margin"] and firms > 0 else 0
                self.n[s] = max(0.0, self.n[s] - exits)
                self.annual[s] = inv * float(v["capex_lakh"]) * financed_share(world, tick.label)   # K3 F3 (A-FL-5): 1 while shadow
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
        from .. import phase567
        if priv > 0 and self.POST_LEDGER and not phase567.live("phase5", tick.year):      # the private firms' own labour spending, paid to households (A-FI7); from phase 5 live the register posts the capex as a purchase of the construction and machinery sectors (whose wages wage:private already pays)
            wages = priv * float(c["wage_share"])
            res.posts.append({"kind": "wage:firms_agent", "frm": "firm", "to": "hh", "amount_lakh": round(wages, 6)})
            # T-0075a item 7 (A-FI8, weak): the sales receipts that closed no flow: households spend a share of those wages on the firms' goods
            res.posts.append({"kind": "sales:firms_agent", "frm": "hh", "to": "firm", "amount_lakh": round(wages * float(c.get("sales_share_of_wages", 0.8)), 6)})
        if state > 0 and self.POST_LEDGER:     # state enterprises' capital spending, bought by the treasury (the state's own spending)
            res.posts.append({"kind": "gov_purchase:firms_agent", "frm": "gov", "to": "firm", "amount_lakh": round(state / 12.0, 6)})
        res.indicators = {"firms_hurdle": round(hurdle, 5), "firms_spend_lakh": round(sum(spend.values()), 4), "firms_entries": entries}
        xc = self._xc
        if xc.get("active"):                                       # T-0112 C1: refinance outstanding, firms using it, exports financed
            units = {**{s: float(n) for s, n in self.n.items()}, "light_mfg": float((self.light or {}).get("n", 0.0))}
            res.indicators.update({"xc_refinance_lakh": round(xc["outstanding_lakh"], 2), "xc_demand_lakh": round(xc["demand_lakh"], 2), "xc_scale": round(xc["scale"], 4), "xc_ceiling_lakh": round(xc["ceiling_lakh"], 2),
                                   "xc_firms_using": round(sum(xc["takeup"].get(s, 0.0) * n for s, n in units.items()), 1),
                                   "xc_exports_financed_lakh": round(xc["exports_financed_lakh"], 2), "xc_takeup": round(max(xc["takeup"].values(), default=0.0), 4)})
            res.assumptions += ["A-FI-X2", "A-FI-X3", "A-FI-X4", "A-FI-X5"]
        res.assumptions = ["A-FI1", "A-FI2", "A-FI3", "A-FI4", "A-FI5"] + [a for a in res.assumptions if a not in ("A-FI1", "A-FI2", "A-FI3", "A-FI4", "A-FI5")]      # T-0113: the export-credit ids of the lines above are kept (they were overwritten)
        self._light_step(world, tick, risks, self.strike_risk(c["light_mfg"]["strike_sector"], tick.label), res, rng)
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "firms_agent.json").write_text(json.dumps({"n": self.n, "annual": self.annual, "strikes": self.strikes, "light": self.light, **({"row_ring": self.row_ring} if self.row_ring else {})}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "firms_agent.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.n, self.annual, self.strikes = d["n"], d["annual"], d.get("strikes", [])
            self.light = d.get("light")
            self.row_ring = list(d.get("row_ring", []))


def credit_premium(world, label: str) -> float:
    """K3 F2 (A-FL-2): the banks' credit premium on the lending rate in the hurdle, from last month's finance.banks; 0 while shadow."""
    from .. import fin_links as fl
    b = fl.read(world, "finance.banks", label, "F2")
    if not b:
        return 0.0
    p = fl.par(world, label)["F2"]
    s = b.get("sums") or {}
    dep, loans = float(s.get("deposits") or 0.0), float(s.get("loans") or 0.0)
    prem = float(p["k_ad"]) * max(0.0, (loans / dep if dep > 0 else 0.0) - float(p["ad_ref"]))
    bad = min(1.0, float(s.get("bad") or 0.0) / loans) if loans > 0 else 0.0      # A-FL-2b: bad loans are a share of loans, at most all of them
    prem += float(p["k_bad"]) * max(0.0, bad - float(p["bad_ref"]))
    if b.get("failures_12m"):
        prem += float(p["failure_add"])
    return min(prem, float(p.get("max_premium", 0.10)))                         # A-FL-2b: the premium has a ceiling


def financed_share(world, label: str) -> float:
    """K3 F3 (A-FL-5): the named companies' financed share of capex (built / capex) in the last finance.companies, floored; 1 while shadow."""
    from .. import fin_links as fl
    c = fl.read(world, "finance.companies", label, "F3")
    if not c:
        return 1.0
    acc = (c.get("accounts") or {}).values()
    capex = sum(float(a.get("capex") or 0.0) for a in acc)
    built = sum(float(a.get("built") or 0.0) for a in acc)
    if capex <= 0:
        return 1.0
    return max(float(fl.par(world, label)["F3"]["floor"]), min(1.0, built / capex))
