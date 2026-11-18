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
from kerala_sim import yamlcache


def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "payroll.yaml"))


class Payroll(BaseEngine):
    key = "payroll"
    cadence = frozenset({"M"})
    phase = "public"
    after = ("capacity", "econ")
    reads = ("~demography.N", "capacity.stocks", "econ.budget", "government.budget", "~labour.month",
             "~education.year")          # D24 E3 (A-ED-17): only while education links.payroll_driver is live
    writes = ("payroll.year",)
    posts = ()

    def __init__(self) -> None:
        self.cfg = config()
        self.cadres: dict[str, dict] | None = None
        self.base: dict = {}
        self._edu_cadres: set = set()
        self.last_budget: str | None = None
        self.plan_cum: float = 0.0           # F5 (A-PF-12): cumulative Annual Plan outlay on the development heads, Rs lakh
        self.pensioners: float | None = None # F5 (A-PF-11)
        self.pay: dict | None = None         # F2: {mult (the basic from revisions), da (DA awarded), last_rev, w_seen, commission, awards}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _lev(self, world, tick, path: str, default):
        """A payroll lever (policy/params/public_finance.yaml payroll.*), else the params/payroll.yaml value."""
        try:
            return world.param(path, tick.label)
        except Exception:                                    # noqa: BLE001  (no params engine: unit tests)
            return default

    def _pay_awards(self, world, tick, events: list) -> None:
        """D21 F2 (A-PF-5, A-PF-6): the settlements of the government employees' unit become DA; DA pressure appoints a pay commission, whose
        report revises the basic. Levers: payroll.award.on, payroll.award.share, payroll.revision.on, .force, .da_trigger, .max_years,
        .lag_months, .merge_share, .fitment."""
        pc = self.cfg.get("pay")
        if not pc:
            return
        if self.pay is None:
            self.pay = {"mult": 1.0, "da": 0.0, "last_rev": pc["last_revision"], "w_seen": None, "commission": None, "awards": []}
        if tick.label < pc["from"]:
            return
        P = self.pay
        try:
            W = float(((world.get("~labour.month", self.key) or {}).get("wage_index") or {}).get(pc["unit"]))
        except (KeyError, TypeError, ValueError):
            W = None
        if W is not None:
            if P["w_seen"] is None:
                P["w_seen"] = W
            elif W > P["w_seen"] * (1 + 1e-9):
                w = W / P["w_seen"] - 1.0
                P["w_seen"] = W
                if int(self._lev(world, tick, "payroll.award.on", 1)):
                    P["da"] = pk.award(P["da"], w, float(self._lev(world, tick, "payroll.award.share", pc["award_share"])))
                    P["awards"].append({"label": tick.label, "pct": round(100 * w, 2), "da_pct": round(100 * P["da"], 2)})
                    events.append(self._event(tick, f"The government grants its employees and teachers a dearness allowance rise of {100 * w:.1f}% of pay after the "
                                              f"public-service wage round; the dearness allowance since the last pay revision stands at {100 * P['da']:.0f}% of basic pay.",
                                              {"settlement_pct": round(100 * w, 2), "da_pct": round(100 * P["da"], 2)}))
        rv = {k: self._lev(world, tick, f"payroll.revision.{k}", v) for k, v in pc["revision"].items()}
        since = pk.months_between(P["last_rev"], tick.label)
        if P["commission"] is None and int(rv["on"]) and pk.commission_due(P["da"], since, rv, bool(int(self._lev(world, tick, "payroll.revision.force", 0)))):
            due = pk.add_months(tick.label, int(rv["lag_months"]))
            P["commission"] = {"appointed": tick.label, "reports": due}
            events.append(self._event(tick, f"The government appoints a pay commission to revise the scales of its employees and teachers; the dearness "
                                      f"allowance granted since the scales were last set in {P['last_rev'][:4]} has reached {100 * P['da']:.0f}% of basic pay. It is to report by {due}.",
                                      {"da_pct": round(100 * P["da"], 2), "months_since_revision": since}))
        c = P["commission"]
        if c is not None and tick.label >= c["reports"]:
            P["commission"] = None
            if not int(rv["on"]):                                # lever payroll.revision.on = 0: the report is shelved
                events.append(self._event(tick, "The pay commission reports, but the government shelves its recommendations for want of funds.", {"da_pct": round(100 * P["da"], 2)}))
                return
            m, left = pk.revise(P["da"], float(rv["merge_share"]), float(rv["fitment"]))
            events.append(self._event(tick, f"The pay commission's report is implemented: {100 * float(rv['merge_share']) * P['da']:.0f}% of dearness allowance merged into basic pay "
                                      f"and a fitment benefit of {100 * float(rv['fitment']):.0f}%; pay rises {100 * (m * (1 + left) / (1 + P['da']) - 1):.1f}%.",
                                      {"basic_mult": round(m, 4), "da_before_pct": round(100 * P["da"], 2), "da_after_pct": round(100 * left, 2)}))
            P["mult"] *= m
            P["da"], P["last_rev"] = left, tick.label

    def _pensions(self, world, tick, da_pct: float, pay_index: float) -> float:
        """D21 F5 (A-PF-11): retirements of the pensionable cadres join the pensioner stock; the year's pension bill at this month (Rs lakh).
        Levers: payroll.pension.on, .aided (aided teachers pensioned by the State), .replacement, .da_relief, .retire_rate, .exit_rate."""
        pc = self.cfg.get("pensions")
        if not pc or not int(self._lev(world, tick, "payroll.pension.on", 1)):
            return 0.0
        if self.pensioners is None:
            self.pensioners = float(pc["pensioners0"])
        aided = bool(int(self._lev(world, tick, "payroll.pension.aided", 0)))
        filled, wsum = 0.0, 0.0
        mult = (self.pay or {}).get("mult", 1.0)
        for n, c in self.cfg["cadres"].items():
            if c.get("aided") and not aided:
                continue
            f = float(self.cadres[n]["filled"])
            filled += f
            wsum += f * float(c["basic_rs_month"])
        rr = float(self._lev(world, tick, "payroll.pension.retire_rate", pc["retire_rate"]))
        er = float(self._lev(world, tick, "payroll.pension.exit_rate", pc["exit_rate"]))
        self.pensioners = pk.pension_step(self.pensioners, filled, rr, er)
        avg = (wsum / filled if filled else 0.0) * pay_index * mult
        return pk.pension_bill_lakh(self.pensioners, avg, float(self._lev(world, tick, "payroll.pension.replacement", pc["replacement"])), da_pct,
                                    float(self._lev(world, tick, "payroll.pension.da_relief", pc["da_relief"])))

    def _event(self, tick, text, causes) -> dict:
        from .labour import MN
        return {"date": f"15 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 15, "section": "economy", "marker": "S",
                "importance": "medium", "text": text, "run_id": "", "engine": self.key, "causes": causes}

    def _enrol_driver(self, world, tick: Tick, drv: dict) -> dict | None:
        """D24 E3 (A-ED-17): while education links.payroll_driver is live, teacher cadres grow with school enrolment (the education
        engine's June pupils, lower primary to high school) instead of the school-age population, chained at the first live budget
        so posts do not jump: school_age' = school_age at the switch x pupils / pupils at the switch / ptr_mult."""
        from . import education as _ed
        ey = _ed.read(world, "~education.year", tick.label, "payroll_driver")
        if not ey or "school_age" not in drv:
            return None
        lp = (_ed.par(world, tick.label).get("links") or {}).get("payroll_driver") or {}
        self._edu_cadres = set(lp.get("cadres") or [])
        stages = _ed.par(world, tick.label)["stages"]
        pupils = sum(float(v) for k, v in (ey.get("enrol_k") or {}).items() if (stages.get(k) or {}).get("places") == "schools")
        if pupils <= 0:
            return None
        a = getattr(self, "edu_anchor", None)
        if not a:
            a = self.edu_anchor = {"school_age": float(drv["school_age"]), "pupils_k": pupils, "label": tick.label}
        return {**drv, "school_age": a["school_age"] * pupils / a["pupils_k"] / max(float(lp.get("ptr_mult", 1.0)), 1e-6)}

    def _drivers(self, world) -> dict:
        out = {}
        try:
            N = np.asarray(world.get("~demography.N", self.key), float)
            lo, hi = self.cfg["school_age"]
            out["population"] = float(N.sum())
            out["school_age"] = float(N[:, :, lo:hi + 1].sum())          # demography.N[place, class, age, sex, community]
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
        drv["plan_dev_cum"] = self.plan_cum
        if self.cadres is None:                                  # the opening table, at the first month
            self.base = dict(drv)
            self.cadres = {}
        for n, c in self.cfg["cadres"].items():                  # a cadre added since the World was saved (F5 development_staff) opens at its posts0
            if n not in self.cadres:
                self.cadres[n] = {"posts": float(c["posts0"]), "filled": float(c["posts0"]) * float(c.get("filled0_share", 1.0))}
        try:
            gb = world.get("government.budget", self.key) or {}
        except KeyError:
            gb = {}
        if gb.get("label") and gb.get("label") != self.last_budget and gb.get("label") == tick.label:       # the budget month: sanction
            self.last_budget = gb["label"]
            ap = (gb.get("annual_plan") or {}).get("by_head") or {}
            self.plan_cum += sum(float(ap.get(h, 0.0) or 0.0) for h in self.cfg.get("plan_dev_heads", []))
            drv["plan_dev_cum"] = self.plan_cum
            freeze = bool(int(self._lev(world, tick, "payroll.freeze", 0)))
            growth = float(self._lev(world, tick, "payroll.max_post_growth", self.cfg["max_post_growth"]))
            edrv = self._enrol_driver(world, tick, drv)
            for n, c in self.cfg["cadres"].items():
                d_use = edrv if (edrv is not None and n in self._edu_cadres) else drv
                tgt = pk.driver_target(c, d_use, self.base) * float(self._lev(world, tick, f"payroll.{n}.coverage", 1.0))
                self.cadres[n]["target"] = tgt
                self.cadres[n]["posts"] = pk.sanction(self.cadres[n]["posts"], tgt, growth, freeze)
        events: list = []
        self._pay_awards(world, tick, events)
        P = self.pay or {"mult": 1.0, "da": 0.0}
        da_pct = float(self._lev(world, tick, "payroll.da_pct", 0.0)) + P["da"]
        da_rs = float(self._lev(world, tick, "payroll.da_rs_month", 0.0))
        pay_index = float(self._lev(world, tick, "payroll.pay_index", 1.0))
        recruit = float(self._lev(world, tick, "payroll.recruit_months", self.cfg["recruit_months"]))
        frozen = bool(int(self._lev(world, tick, "payroll.freeze", 0)))
        aided_direct = bool(int(self._lev(world, tick, "payroll.aided.paid_by_state", 0)))
        grant = float(self._lev(world, tick, "payroll.aided.grant_share", 0.8))
        bill, by_head = {}, {}
        for n, c in self.cfg["cadres"].items():
            cd = self.cadres[n]
            if not frozen:
                cd["filled"] = pk.fill_step(cd["filled"], cd["posts"], recruit)
            basic = float(c["basic_rs_month"]) * pay_index * P["mult"] * float(self._lev(world, tick, f"payroll.{n}.pay_mult", 1.0))
            b = pk.wage_bill_lakh(cd["filled"], basic, da_pct, float(c.get("allowances", 0.0)), da_rs)
            if c.get("aided") and not aided_direct:            # grant-in-aid: the State pays its grant share; the management pays the rest
                b *= grant
            bill[n] = b
            by_head[c["budget_head"]] = by_head.get(c["budget_head"], 0.0) + b
        pen_lakh = self._pensions(world, tick, da_pct, pay_index)
        if pen_lakh:
            h = self.cfg["pensions"]["budget_head"]
            by_head[h] = by_head.get(h, 0.0) + pen_lakh
        try:
            heads = (world.get("econ.budget", self.key) or {}).get("heads") or {}
        except KeyError:
            heads = {}
        share = {h: round(v / float(heads[h]), 4) for h, v in by_head.items() if float(heads.get(h, 0.0) or 0.0) > 0}
        total = sum(bill.values())
        rev_spend = sum(float(v) for v in heads.values()) if heads else None
        doc = {"label": tick.label, "da_pct": da_pct, "da_rs_month": da_rs, "pay_index": pay_index, "pay_revision_mult": round(P["mult"], 4), "pay": self.pay, "aided_paid_by_state": aided_direct, "freeze": frozen, "cadres": {n: {k: round(v, 1) for k, v in cd.items()} for n, cd in self.cadres.items()},
               "wage_bill_lakh": {n: round(v, 2) for n, v in bill.items()}, "by_head_lakh": {h: round(v, 2) for h, v in by_head.items()},
               "share_of_head": share, "pension_lakh": round(pen_lakh, 2), "pensioners": round(self.pensioners or 0.0, 0), "plan_dev_cum_lakh": round(self.plan_cum, 1), "total_lakh": round(total, 2), "share_of_heads_total": round(total / rev_spend, 4) if rev_spend else None}
        world.put("payroll.year", doc, self.key)
        ind = {"payroll_wage_bill_lakh": round(total, 1), "payroll_employees": round(sum(cd["filled"] for cd in self.cadres.values()), 0)}
        if "teachers_govt" in self.cadres:
            ind["payroll_teachers"] = round(self.cadres["teachers_govt"]["filled"] + self.cadres.get("teachers_aided", {}).get("filled", 0.0), 0)
        if rev_spend:
            ind["payroll_share_of_heads"] = round(total / rev_spend, 4)
        ind["payroll_da_pct"] = round(100 * da_pct, 2)
        if self.pensioners is not None:
            ind["payroll_pensioners"] = round(self.pensioners, 0)
            ind["payroll_pension_lakh"] = round(pen_lakh, 1)
        return Result(events=events, indicators=ind, assumptions=["A-PF-1", "A-PF-2", "A-PF-3", "A-PF-4"] + (["A-PF-5", "A-PF-6"] if self.pay and tick.label >= self.cfg["pay"]["from"] else []))

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "payroll.json").write_text(json.dumps({"cadres": self.cadres, "base": self.base, "last_budget": self.last_budget, "pay": self.pay, "plan_cum": self.plan_cum, "pensioners": self.pensioners,
                                                             **({"edu_anchor": self.edu_anchor} if getattr(self, "edu_anchor", None) else {})}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "payroll.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.cadres, self.base, self.last_budget, self.pay = d.get("cadres"), d.get("base", {}), d.get("last_budget"), d.get("pay")
            if d.get("edu_anchor"):
                self.edu_anchor = d["edu_anchor"]
            self.plan_cum, self.pensioners = float(d.get("plan_cum", 0.0)), d.get("pensioners")
