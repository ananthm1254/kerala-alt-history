"""D15 phase 4 (T-0109): wages and jobs (A-LB-P4-1 to 6; section 10 of design/D15-econ-integration.md).

Each month, by sector: employment = the plan's workers x (the trailing twelve-month mean of the sector's utilisation) to the power of an elasticity (employment follows
output less productivity, farm work least); the wage = the plan's wage per worker x the labour engine's wage index (union index for the organised share, the CPI for the rest,
the farm wage index for field labour; minimum wages are floors inside the labour units); the wage bill = employment x wage; the surplus is what is left. The ratio of that bill to
the old beta x value is the `wage_factor` econ_m applies next month (lag 1). Unemployment is measured: employed (the sum of the sectors' jobs plus the light-manufacturing jobs) against a
labour force built from the population by age and sex x a participation rate (scaled once to the handover force). Firms the plan does not hold (light units and large firms added since the
opening count) add output to their sectors, hence exports. The class mix follows the change in the non-farm share of jobs (households read `class_shift` each January).
Shadow from `shadow_from`, live from `live_from`."""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ...econ import monthly
from ...econ.state import SECTORS
from .. import phase34, phase567
from ..contract import BaseEngine, Result, Tick

FARM = ("rice_food", "plantations", "coconut_coir", "cashew", "fisheries")
AGRI_ALLIED = ("rice_food", "plantations", "coconut_coir", "fisheries")


class Phase4(BaseEngine):
    key = "phase4"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("households", "econ_m", "labour", "phase3")
    reads = ("econ_m.sector_month", "econ.plan", "labour.month", "~demography.N", "~firms_agent.light", "~firms_agent.stock", "~development.flows")
    writes = ("phase4.shadow", "phase4.month")
    posts = ()

    def __init__(self) -> None:
        self.util: dict[str, deque] = {s: deque(maxlen=12) for s in SECTORS}
        self.idx_ref: dict[str, float] = {}
        self.ref_year: int | None = None
        self.k_part: float | None = None
        self.share_ref: float | None = None
        self.share_now: float | None = None
        self.raw_force: float | None = None
        self.lf_year: int | None = None
        self.emp_ref: dict | None = None         # employment by sector at the last January the households took the class shift
        self.emp_now: dict | None = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    @staticmethod
    def participation_force(N, p4: dict) -> float:
        """Labour force (persons) from the population by single age and sex (dims t, u, a, s, c) and the participation table."""
        pop = np.asarray(N, float).sum(axis=(0, 1, 4))                  # (age, sex)
        par = p4["participation"]
        total = 0.0
        for (lo, hi), rm, rf in zip(par["bands"], par["male"], par["female"]):
            total += pop[lo:hi, 0].sum() * float(rm) + pop[lo:hi, 1].sum() * float(rf)
        return float(total)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        c = phase34.cfg()
        y, m = tick.year, tick.month
        if y < int(c["shadow_from"]):
            return Result()
        p4 = c["phase4"]
        try:
            sm = world.get("econ_m.sector_month", self.key)
        except KeyError:
            return Result()
        sectors = (sm or {}).get("sectors")
        view = world.by_key["econ"].plan_view(world, y)
        if not sectors or view is None:
            return Result()
        core = view.plan.core
        L = np.asarray(core.L, float)[0] * 1000.0                          # planned workers by sector, persons
        planV = (core.P * core.Y)[0] * 100.0                               # Rs lakh a year
        beta = np.asarray(view.cal.beta, float)
        private = np.ones(len(SECTORS))
        private[monthly.PUBLIC] = 0.0
        try:
            lab = world.get("labour.month", self.key)
        except KeyError:
            lab = {}
        sidx = (lab or {}).get("sector_wage_index") or {}
        farm_idx = float((lab or {}).get("agri_wage_index") or 1.0)
        if self.ref_year != y or not self.idx_ref:
            self.ref_year = y
            self.idx_ref = {s: float(sidx.get(s, 1.0)) for s in SECTORS}
            self.idx_ref["_farm"] = farm_idx
        el = p4["employment_elasticity"]
        emp, wage, bill, old, wf = {}, {}, {}, {}, {}
        for j, s in enumerate(SECTORS):
            row = sectors.get(s)
            if row is None:
                continue
            self.util[s].append(float(row["utilisation"]))
            mean_u = sum(self.util[s]) / len(self.util[s])
            eta = float(el.get(s, el["default"]))
            emp[s] = L[j] * mean_u ** eta
            w0 = beta[j] * planV[j] * private[j] / L[j] if L[j] > 0 else 0.0     # Rs lakh per worker-year in the plan
            if s in p4["farm_wage_sectors"]:
                r = farm_idx / self.idx_ref["_farm"]
            else:
                r = float(sidx.get(s, 1.0)) / max(self.idx_ref.get(s, 1.0), 1e-9)
            wage[s] = w0 * r
            bill[s] = emp[s] * wage[s] / 12.0
            old[s] = beta[j] * private[j] * float(row["value_lakh"])
            wf[s] = float(np.clip(bill[s] / old[s], 0.5, 1.5)) if old[s] > 1e-9 and private[j] > 0 else 1.0
        # firms the plan does not hold
        extra: dict[str, float] = {}
        jobs_extra_k = 0.0
        try:
            lt = world.get("~firms_agent.light", self.key) or {}
            jobs_extra_k = max(0.0, float(lt.get("extra_jobs_k", 0.0)))
            extra["modern_mfg"] = jobs_extra_k * 1000.0 * float(p4["light_output_rs_per_job"]) / 1.0e5 / 12.0
        except KeyError:
            pass
        try:                                               # T-0125 step 2 (G2, A-IN1): the new works' output (Rs lakh a month) joins modern manufacturing, their jobs the employed
            dfw = world.get("~development.flows", self.key) or {}
        except KeyError:
            dfw = {}
        if dfw.get("output_lakh"):
            extra["modern_mfg"] = extra.get("modern_mfg", 0.0) + float(dfw["output_lakh"])
            jobs_extra_k += float(dfw.get("jobs", 0.0)) / 1000.0
        if dfw.get("skills_tfp") and sectors.get("modern_mfg"):       # T-0125 B3 (A-SK4): skills raise modern-manufacturing output by tfp x its value (capped at 3%, weak)
            extra["modern_mfg"] = extra.get("modern_mfg", 0.0) + float(dfw["skills_tfp"]) * float(sectors["modern_mfg"]["value_lakh"])
        try:
            stock = world.get("~firms_agent.stock", self.key) or {}
            fcfg = yaml.safe_load((paths.SIM / "params" / "firms_agent.yaml").read_text(encoding="utf-8"))["sectors"]
            for s, spec in fcfg.items():
                if phase567.live("phase5", y):         # D16 4.4 (A-IN-10): from phase 5 live the large firms' capex is capital in K (the register), so 0.7 x capex of output is not added here as well;
                    break                              # light units keep their per-job output (their capital is not added to K: investment.NOT_IN_K)
                add = max(0.0, float(stock.get(s, spec["firms"])) - float(spec["firms"]))
                if add > 0:
                    extra[s] = extra.get(s, 0.0) + add * float(spec["capex_lakh"]) * float(p4["large_output_over_capex"]) / 12.0
        except KeyError:
            pass
        # labour force by age and sex
        employed_k = sum(emp.values()) / 1000.0 + jobs_extra_k
        lf_k = None
        try:
            if self.lf_year != y or self.raw_force is None:               # counted when the plan's workers arrive, as the labour engine does (A-LB-12)
                N = world.get("~demography.N", self.key)
                self.raw_force, self.lf_year = self.participation_force(N, p4), y
            raw = self.raw_force
            if self.k_part is None and lab:
                self.k_part = float(lab.get("labour_force_k", 0.0)) * 1000.0 / raw if raw > 0 else None
            if self.k_part:
                lf_k = self.k_part * raw / 1000.0
        except KeyError:
            pass
        U = (1.0 - employed_k / lf_k) if lf_k and lf_k > 0 else None
        nonfarm = sum(v for s, v in emp.items() if s not in FARM) / max(sum(emp.values()), 1e-9)
        self.share_now = nonfarm
        if self.share_ref is None:
            self.share_ref = nonfarm
        agri_val = sum(float(sectors[s]["value_lakh"]) for s in AGRI_ALLIED if s in sectors)
        agri_share = sum(bill[s] for s in AGRI_ALLIED if s in bill) / agri_val if agri_val > 0 else None
        htr = yaml.safe_load((paths.SIM / "params" / "households.yaml").read_text(encoding="utf-8"))["transitions"]
        if self.emp_ref is None:
            self.emp_ref = dict(emp)
        self.emp_now = dict(emp)

        def tot(d, ss):
            return sum(d.get(s, 0.0) for s in ss)

        w0, m0 = tot(self.emp_ref, htr["worker_growth_sectors"]), tot(self.emp_ref, htr["white_collar_sectors"])
        growth = {"worker": tot(emp, htr["worker_growth_sectors"]) / w0 - 1.0 if w0 > 0 else 0.0, "middle": tot(emp, htr["white_collar_sectors"]) / m0 - 1.0 if m0 > 0 else 0.0}
        shadow = {"label": tick.label, "live": phase34.live(y), "employment": {s: round(v, 1) for s, v in emp.items()}, "wage_lakh_year": {s: round(v, 6) for s, v in wage.items()},
                  "bill_lakh": {s: round(v, 3) for s, v in bill.items()}, "old_bill_lakh": {s: round(v, 3) for s, v in old.items()},
                  "surplus_lakh": {s: round(float(sectors[s]["value_lakh"]) - bill[s], 3) for s in bill if private[SECTORS.index(s)] > 0},
                  "wage_factor": {s: round(v, 5) for s, v in wf.items()}, "extra_lakh": {s: round(v, 4) for s, v in extra.items()}, "employed_k": round(employed_k, 3),
                  "labour_force_k": None if lf_k is None else round(lf_k, 3), "unemployment_rate": None if U is None else round(U, 5),
                  "nonfarm_share": round(nonfarm, 5), "growth": {k: round(v, 5) for k, v in growth.items()}, "agri_wage_share": None if agri_share is None else round(agri_share, 5),
                  "wage_bill_lakh": round(sum(bill.values()), 3), "old_wage_bill_lakh": round(sum(old.values()), 3)}
        world.put("phase4.shadow", shadow, self.key)
        nxt = phase34.live(y + (1 if m == 12 else 0))
        world.put("phase4.month", {"label": tick.label, "live": nxt, "wage_factor": wf if nxt else {}, "extra_lakh": extra if nxt else {}, "employed_k": employed_k,
                                   "labour_force_k": lf_k, "unemployment_rate": U, "growth": growth, "nonfarm_share": nonfarm}, self.key)
        ind = {} if U is None else {"phase4_unemployment_pct": round(100.0 * U, 3)}
        return Result(indicators=ind, assumptions=["A-LB-P4-1", "A-LB-P4-2", "A-LB-P4-3", "A-LB-P4-5"])

    def class_shift_applied(self) -> None:
        """January, live: the households have taken the shift; the reference share moves to today's."""
        self.share_ref = self.share_now
        self.emp_ref = dict(self.emp_now) if self.emp_now else self.emp_ref

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "phase4.json").write_text(json.dumps({"util": {s: list(d) for s, d in self.util.items()}, "idx_ref": self.idx_ref, "ref_year": self.ref_year,
                                                        "k_part": self.k_part, "share_ref": self.share_ref, "share_now": self.share_now, "emp_ref": self.emp_ref, "emp_now": self.emp_now, "raw_force": self.raw_force, "lf_year": self.lf_year}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "phase4.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.util = {s: deque(v, maxlen=12) for s, v in d["util"].items()}
            self.idx_ref, self.ref_year, self.k_part = d["idx_ref"], d["ref_year"], d["k_part"]
            self.share_ref, self.share_now = d["share_ref"], d["share_now"]
            self.emp_ref, self.emp_now = d.get("emp_ref"), d.get("emp_now")
            self.raw_force, self.lf_year = d.get("raw_force"), d.get("lf_year")
