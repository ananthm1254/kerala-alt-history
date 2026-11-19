"""Labour v1 (T-0057, L01 L02 A04): bargaining units, rounds, strikes as failed bargains, wage settlements, agricultural wages, the labour force.

Native from 1952-01; shadow in 1949-51 and conditioned: a militancy multiplier per year so that the expected strike count of the units' rounds equals
canon's strike count (A-CC-labour-<year>; canon: 2 in 1949, none in 1950-51). The hazards `strike` draw stops at 1951-12 (params/hazards.yaml `native_until`).

Reads (all lagged, so the phase order does not matter): ~money.month (CPI), ~econ_m.sector_month (capacity), ~agriculture.labour_demand (A04), ~demography.N,
~econ.year (unemployment at the last close). Writes labour.month, labour.offsets. Bus: `strike` (size persons, days; fields unit, sector, demand, offer, gap,
p_fail, militancy: the causes) and `wage_settlement` (size workers, pct_increase). econ_m handles the strike (A-EM4); money reads the real-wage gap (L02).
"""
from __future__ import annotations

import json
import math
from collections import deque
from pathlib import Path

import numpy as np
import yaml

from ... import paths, yamlcache
from ..canon import CanonSource
from ..contract import BaseEngine, Result, Tick, labels
from ..events import make_event
from ..kits import bargain as bg

MN = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def config() -> dict:
    return yamlcache.load(paths.SIM / "params" / "labour.yaml")


def add_months(label: str, k: int) -> str:
    t = int(label[:4]) * 12 + int(label[5:7]) - 1 + k
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def canon_cpi(canon, label: str) -> float | None:
    """Kerala's CPI of an approved month, 1947-08 to 1951-12: the series the approved run carried (the hazards engine's CPI history in the end-1951 World;
    canon's own record covers only to 1949)."""
    ser = approved_cpi()
    if label in ser:
        return ser[label]
    if canon is not None and canon.covers(label):
        return float(canon.month(label).record["money"]["cpi_kerala"])
    return None


_APPROVED: dict | None = None


def approved_cpi() -> dict:
    global _APPROVED
    if _APPROVED is None:
        from ..runner import APPROVED_END_1951
        f = Path(APPROVED_END_1951) / "hazards" / "hazards.json"
        hist = json.loads(f.read_text(encoding="utf-8"))["cpi_hist"] if f.is_file() else []
        _APPROVED = {add_months("1947-08", i): float(v) for i, v in enumerate(hist)}
    return _APPROVED


def expected_strikes(cfg: dict, canon, y: int, m_scale: float) -> float:
    """A-CC-labour: the year's expected strikes at militancy base x m_scale: each unit meets every `round_months` (12 / round_months rounds a year), at the price rise
    over the `round_months` to December of y (approved CPI), capacity 1."""
    p, tot = cfg["bargain"], 0.0
    c1, c0 = canon_cpi(canon, f"{y}-12"), canon_cpi(canon, add_months(f"{y}-12", -p["round_months"]))
    if c1 is None or c0 is None:
        return 0.0
    pi = c1 / c0 - 1.0
    for u in cfg["units"].values():
        mil = u["militancy"] * m_scale
        d, o = bg.demand(p, pi, 1.0, mil), bg.offer(p, pi, 1.0)
        tot += (12.0 / p["round_months"]) * bg.p_fail(p, d, o, u["density"], mil)
    return tot


def solve_offsets(cfg: dict, canon) -> tuple[dict, list]:
    """A-CC-labour-<year>: the multiplier of the units' militancy so that the expected strikes equal canon's count (the `strike` outcomes of the year in the
    approved run). Outside the bounds: a clash record, used, never clipped."""
    lo, hi = cfg["conditioning"]["bounds"]
    offs, clashes = {}, []
    for y in cfg["conditioning"]["years"]:
        n = canon_strike_count(canon, y)
        a, b = 0.0, 8.0
        if expected_strikes(cfg, canon, y, a) >= n:
            m = a
        elif expected_strikes(cfg, canon, y, b) <= n:
            m = b
        else:
            for _ in range(60):
                mid = 0.5 * (a + b)
                if expected_strikes(cfg, canon, y, mid) < n:
                    a = mid
                else:
                    b = mid
            m = 0.5 * (a + b)
        offs[str(y)] = {"canon_strikes": n, "offset": round(m, 6), "expected_at_offset": round(expected_strikes(cfg, canon, y, m), 4),
                        "expected_at_1": round(expected_strikes(cfg, canon, y, 1.0), 4)}
        if not (lo <= m <= hi):
            clashes.append({"id": f"A-CC-labour-{y}", "year": y, "offset": round(m, 6), "bounds": [lo, hi]})
    return offs, clashes


def canon_strike_count(canon, y: int) -> int:
    """Strikes in the approved run's year y: params/labour.yaml `conditioning.canon_strikes` (the `strike` hazard rows marked fired in timeline/1949-1951; the test
    checks 1949 against canon's monthly outcomes, the only years canon's monthly record covers)."""
    return int(config()["conditioning"]["canon_strikes"][y])


class Labour(BaseEngine):
    key = "labour"
    cadence = frozenset({"M"})
    phase = "decide"
    reads = ("~abkari.month", "~money.month", "~econ_m.sector_month", "~agriculture.labour_demand", "~demography.N", "~econ.year", "~politics.covert_labour", "~firms_agent.light", "~phase4.month", "~prod.dist")   # ~prod.dist: D23 L1, only when links.labour_div is live
    writes = ("labour.month", "labour.offsets")
    posts = ()

    def __init__(self) -> None:
        self.cfg = config()
        self.units: dict[str, dict] = {}
        self.cpi: dict[str, float] = {}
        self.cpi_base: float | None = None
        self.offsets: dict | None = None
        self.clashes: list = []
        self.agri_w = 1.0
        self.agri_d: deque = deque(maxlen=int(self.cfg["bargain"]["agri_window"]))
        self.wa_ref: float | None = None
        self.lf_ref: float | None = None
        self.lf_wa: float | None = None
        self.m52 = 1.0
        self.emp_sector: list | None = None
        self.emp_year: int | None = None           # A-LB-12: the year of the plan whose workers emp_sector holds, and the working-age
        self.wa_emp: float | None = None           #   population when it arrived (set only from labour_force.sync_from)
        self.cap_hist: dict[str, deque] = {}
        self.canon = None

    # ---- set-up
    def _canon(self):
        if self.canon is None:
            self.canon = CanonSource()
        return self.canon

    def _init_units(self) -> None:
        if self.offsets is None:
            self.offsets, self.clashes = solve_offsets(self.cfg, self._canon())
        gm = math.exp(sum(math.log(max(v["offset"], 1e-9)) for v in self.offsets.values()) / len(self.offsets))
        lo, hi = self.cfg["conditioning"]["bounds"]
        self.m52 = min(hi, max(lo, gm))
        for name, u in self.cfg["units"].items():
            self.units[name] = {"W": 1.0, "last": u["last"], "next": u["first_due"], "mil": u["militancy"] * self.m52}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _cpi_at(self, label: str) -> float | None:
        if label in self.cpi:
            return self.cpi[label]
        return canon_cpi(self._canon(), label)

    # ---- the month
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if not self.units:
            self._init_units()
        if tick.year < 1952:
            world.put("labour.offsets", {"offsets": self.offsets, "clashes": self.clashes}, self.key)
            world.put("labour.month", {"label": tick.label, "active": False}, self.key)
            return Result(assumptions=["A-LB-9"])
        try:
            money = world.get("~money.month", self.key)
        except KeyError:
            return Result()
        cpi = float(money["cpi_kerala"])
        self.cpi[add_months(tick.label, -1)] = cpi
        if self.cpi_base is None:
            self.cpi_base = cpi
        cpi_rel = cpi / self.cpi_base
        p = self.cfg["bargain"]
        view = world.by_key["econ"].plan_view(world, tick.year, replan=tick.year >= 1956)      # T-0104 step 4b: a World loaded mid-year re-makes the plan (the saved workers were last year's until the first monthly update)
        if view is not None:                                    # the plan's workers by sector; kept (and saved) because a World loaded mid-year has no published plan
            self.emp_sector = (np.asarray(view.plan.core.L, float)[0] * 1000.0).tolist()
            if tick.label >= self.cfg["labour_force"].get("sync_from", "9999") and view.year != self.emp_year:
                self.emp_year, self.wa_emp = view.year, self._working_age(world)
        sectors = self._sector_names()
        emp_sector = np.asarray(self.emp_sector) if self.emp_sector is not None else None
        self._late_units(world, tick, sectors, emp_sector)
        cap = self._capacity(world)
        events, bus = [], []
        struck_now = False
        for name in self.cfg["units"]:                          # T-0068b (A-PA-LB1): a statutory floor lifts the unit's wage index at once
            try:
                floor = float(world.param(f"labour.min_wage.{name}", tick.label))
            except Exception:
                continue
            if self.units[name]["W"] < floor:
                self.units[name]["W"] = floor
        try:                                                     # T-0079 J2: rival unions cut density, Soviet fronts raise militancy (absent before 1952)
            cvl = world.get("~politics.covert_labour", self.key) or {}
        except KeyError:
            cvl = {}
        dm, mm = float(cvl.get("density_mult", 1.0)), float(cvl.get("militancy_mult", 1.0))
        for name, u in self.cfg["units"].items():
            st = self.units[name]
            pi = cpi / (self._cpi_at(st["last"]) or cpi) - 1.0
            if not (tick.label >= st["next"] or pi >= p["trigger"]):
                continue
            c = cap.get(u["sector"], 1.0)
            dens, mil = u["density"] * dm, st["mil"] * mm
            d, o = bg.demand(p, pi, c, mil), bg.offer(p, pi, c)
            b = bg.power(p, dens, mil)
            pf = bg.p_fail(p, d, o, dens, mil)
            struck = float(rng.random()) < pf
            w = bg.settle(p, d, o, b, struck)
            workers = u["density"] * u["share"] * float(emp_sector[sectors.index(u["sector"])]) if emp_sector is not None else 0.0
            day = 1 + int(rng.random() * 27)
            causes = {"unit": name, "demand_pct": round(100 * d, 2), "offer_pct": round(100 * o, 2), "gap_pct": round(100 * (d - o), 2),
                      "p_fail": round(pf, 4), "militancy": round(st["mil"], 3), "price_rise_pct": round(100 * pi, 2), "capacity": round(c, 3)}
            days = 0.0
            if struck:
                days = bg.strike_days(p, d, o, dens)
                persons = int(round(workers * p["strikers_share"], -2))
                struck_now = True
                bus.append(make_event("strike", self.key, tick, day=day, size={"persons": persons, "days": round(days, 1)}, sector=u["label"], **causes))
                events.append(self._event(
                    tick, day, f"A strike of about {persons:,} workers in {u['label']} lasts {days:.0f} days after the wage talks fail "
                    f"(the union asked {100 * d:.1f}%, the employers offered {100 * o:.1f}%); it ends in a settlement of {100 * w:.1f}%.", name, causes))
            st["W"] *= 1.0 + w
            st["last"], st["next"] = tick.label, add_months(tick.label, p["round_months"])
            if struck or w >= 0.0005:               # a round that settles at nothing posts no settlement
                bus.append(make_event("wage_settlement", self.key, tick, day=min(28, day + int(days) // 2),
                                      size={"workers": int(round(workers, -2)), "pct_increase": round(100 * w, 2)}, sector=u["label"], struck=bool(struck), **causes))
        month = self._month_record(world, tick, view, cpi_rel, struck_now, sectors)
        world.put("labour.month", month, self.key)
        world.put("labour.offsets", {"offsets": self.offsets, "clashes": self.clashes}, self.key)
        ind = {"labour_unemployment_pct": round(100 * month["unemployment_rate"], 3), "agri_wage_index": round(month["agri_wage_index"], 4)}
        return Result(events=events, bus=bus, indicators=ind,
                      assumptions=[f"A-LB-{i}" for i in range(1, 11)])

    def _late_units(self, world, tick, sectors, emp_sector) -> None:
        """T-0078 item 7 (A-LB-11): units that open after the handover. The unit's members are the premise's workforce (thousand) in the sector's
        workers, so its share is workforce / the sector's workers in the plan. Added to this engine's unit table once, after the 1949-51 conditioning."""
        from . import abkari
        for name, u in (self.cfg.get("late_units") or {}).items():
            ab = abkari.read(world, tick.label, "workforce") if name == "toddy" else None     # C2 (A-AB-8): the engine's tappers, while live
            if ab and ab.get("tappers_k") is not None and name in self.cfg["units"] and emp_sector is not None and tick.month == 1:
                n = float(emp_sector[sectors.index(u["sector"])])
                if n > 0:
                    self.cfg["units"][name]["share"] = round(min(1.0, float(ab["tappers_k"]) * 1000.0 / n), 4)
                continue
            if name in self.cfg["units"] or tick.label < u["from"] or emp_sector is None:
                continue
            try:
                wf = float(ab["tappers_k"]) if (ab and ab.get("tappers_k") is not None) else float(world.param(u["workforce_param"], tick.label))
            except Exception:
                wf = 0.0
            n = float(emp_sector[sectors.index(u["sector"])])
            if wf <= 0.0 or n <= 0.0:
                continue
            self.cfg["units"][name] = {k: v for k, v in u.items() if k not in ("from", "workforce_param")} | {"share": round(min(1.0, wf * 1000.0 / n), 4)}
            if name not in self.units:
                self.units[name] = {"W": 1.0, "last": u["last"], "next": u["first_due"], "mil": u["militancy"] * self.m52}

    def _event(self, tick, day, text, unit, causes) -> dict:
        return {"date": f"{day} {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": day, "section": "economy", "marker": "S",
                "importance": "medium", "text": text, "run_id": "", "engine": self.key, "unit": unit, "causes": causes}

    @staticmethod
    def _sector_names() -> list[str]:
        from ...econ.monthly import SECTORS
        return list(SECTORS)

    def _capacity(self, world) -> dict[str, float]:
        """A-LB-2: the sector's value last month over its mean of the months kept (up to 12); 1.0 before there is a history."""
        try:
            got = world.get("~econ_m.sector_month", self.key)
        except KeyError:
            return {}
        out = {}
        for s, row in (got.get("sectors") or {}).items():
            h = self.cap_hist.setdefault(s, deque(maxlen=12))
            h.append(float(row.get("value_lakh", 0.0)))
            mean = sum(h) / len(h)
            out[s] = h[-1] / mean if mean > 0.0 else 1.0
        return out

    def _month_record(self, world, tick, view, cpi_rel: float, struck_now: bool, sectors: list[str]) -> dict:
        p = self.cfg["bargain"]
        tight = 1.0
        try:                                   # A04: agricultural wages from harvest labour demand against the rural labour supply
            ld = world.get("~agriculture.labour_demand", self.key)
            dsum = float(np.sum(ld["person_days_by_taluk"]))
            wa = self._working_age(world)
            if self.wa_ref is None and wa:
                self.wa_ref = wa
            supply = (wa / self.wa_ref) if (wa and self.wa_ref) else 1.0
            mean = (sum(self.agri_d) / len(self.agri_d)) if self.agri_d else dsum
            self.agri_d.append(dsum)
            tight = bg.agri_tightness(dsum, mean, supply)
            self.agri_w = bg.agri_wage_step(p, self.agri_w, cpi_rel, tight)
        except KeyError:
            pass
        idx, gap = {}, {}                      # wages by sector: the organised share (density x unit share) at the unit's index, the rest at the CPI
        for s in sectors:
            org, wsum = 0.0, 0.0
            for n, u in self.cfg["units"].items():
                if u["sector"] == s:
                    sh = u["density"] * u["share"]
                    org += sh
                    wsum += sh * self.units[n]["W"]
            idx[s] = wsum + (1.0 - org) * cpi_rel if org > 0.0 else cpi_rel
            gap[s] = idx[s] / cpi_rel
        U, lf, emp = self._unemployment(world, view, tick.label)
        res = {"label": tick.label, "active": True, "unemployment_rate": U, "labour_force_k": lf, "employed_k": emp,
               "wage_index": {n: round(self.units[n]["W"], 6) for n in self.units}, "sector_wage_index": idx, "real_wage_gap": gap,
               "agri_wage_index": self.agri_w, "agri_tightness": tight, "striking": bool(struck_now), "cpi_rel": cpi_rel}
        bd = self._by_division(world, tick, lf, emp)
        if bd is not None:
            res["by_division"] = bd
        from .. import links                            # D23 L3 (A-LK-11..13): educated unemployment by tier, reported while links.skills is live
        sk = (links.read(world, "prod.dist", self.key, tick.label, "skills") or {}).get("skills")
        if sk:
            res["educated_unemployed_k"] = dict(zip(sk["tiers"], sk["educated_unemployed_k"]))
            res["educated_unemployed_year"] = sk["year"]
        from .. import prod_live                        # D20 (c), A-PD-L3: employment by skill tier, production's tier shares of labour's employed
        if prod_live.live(world, "labour_tiers", tick.label):
            py = (getattr(world, "lag", {}) or {}).get("prod.year") or {}
            wt = py.get("workers_by_tier_k") or {}
            tot = sum(float(v) for v in wt.values())
            if tot > 0:
                res["employed_by_tier_k"] = {t: round(float(emp) * float(v) / tot, 3) for t, v in wt.items()}
                res["tier_year"] = py.get("year")
        return res

    def _by_division(self, world, tick: Tick, lf: float, emp: float) -> dict | None:
        """D23 L1 (A-LK-7): unemployment by division while links.labour_div is live. The force is the state force shared by the
        division's working-age persons (demography.N); jobs are the state's employed shared by production's workers by division
        (prod.dist emp_div x sector workers). Both sum to the state figures, so the state rate is unchanged."""
        from .. import links
        dist = links.read(world, "prod.dist", self.key, tick.label, "labour_div")
        if not dist or lf <= 0:
            return None
        try:
            N = np.asarray(world.get("~demography.N", self.key), float)
        except KeyError:
            return None
        from ..crosswalk import slot_division
        divs = list(dist.get("divisions") or ["travancore", "cochin", "malabar", "canara", "islands"])
        sd = np.asarray(slot_division(tick.year))
        lo, hi = self.cfg["labour_force"]["working_ages"]
        wa_slot = N[:, :, lo:hi].sum(axis=(1, 2, 3, 4))
        wa = np.array([wa_slot[sd == d].sum() for d in range(len(divs))])
        jobs = np.zeros(len(divs))
        for v in (dist.get("sectors") or {}).values():
            if v.get("emp_div"):
                jobs += float(v.get("workers_k") or 0.0) * np.array(v["emp_div"], float)[: len(divs)]
        if wa.sum() <= 0 or jobs.sum() <= 0:
            return None
        lf_d = lf * wa / wa.sum()
        emp_d = emp * jobs / jobs.sum()
        return {d: {"labour_force_k": round(float(lf_d[i]), 3), "employed_k": round(float(emp_d[i]), 3),
                    "unemployment_rate": round(float(bg.unemployment_rate(lf_d[i], emp_d[i])) if lf_d[i] > 0 else 0.0, 5)}
                for i, d in enumerate(divs)}

    def _working_age(self, world) -> float | None:
        try:
            N = np.asarray(world.get("~demography.N", self.key), float)
        except KeyError:
            return None
        lo, hi = self.cfg["labour_force"]["working_ages"]
        return float(N.sum(axis=(0, 1, 3, 4))[lo:hi].sum())

    def _unemployment(self, world, view, label: str = "") -> tuple[float, float, float]:
        """A-LB-7: the force is fixed at the handover at employed / (1 - U0), U0 = econ's rate at the last close, then moves with the working-age population;
        employed = the plan's workers. A-LB-12 (from labour_force.sync_from): the plan's workers are a yearly figure, so the force is counted at the working-age
        population of the month the plan arrived, not month by month; before, the force grew each month against a fixed employment and the rate climbed
        about 0.2 points a month and fell back each February (1952-54)."""
        if self.emp_sector is None:
            return 0.0, 0.0, 0.0
        from .. import phase34
        if label and phase34.live(int(label[:4])):             # T-0109 phase 4: employment is the jobs by sector phase 4 measures, the force is built from the population by age and sex
            try:
                p4 = world.get("~phase4.month", self.key)
                if p4.get("labour_force_k") and p4.get("employed_k") is not None:
                    return bg.unemployment_rate(float(p4["labour_force_k"]), float(p4["employed_k"])), float(p4["labour_force_k"]), float(p4["employed_k"])
            except KeyError:
                pass
        emp = float(np.sum(self.emp_sector)) / 1000.0
        try:        # T-0089 C1 (A-FI-L2): the jobs of the light-manufacturing units added since 1955-01 (thousand); the opening workforce is already in the plan's workers
            emp += max(0.0, float((world.get("~firms_agent.light", self.key) or {}).get("extra_jobs_k", 0.0)))
        except KeyError:
            pass
        wa = self._working_age(world)
        if self.lf_ref is None:
            try:
                u0 = float((world.get("~econ.year", self.key) or {}).get("unemployment_pct") or 0.0) / 100.0
            except KeyError:
                u0 = 0.0
            self.lf_ref, self.lf_wa = emp / max(1.0 - u0, 1e-6), wa
        lf = self.lf_ref * ((wa / self.lf_wa) if (wa and self.lf_wa) else 1.0)
        if self.wa_emp and self.lf_wa and label >= self.cfg["labour_force"].get("sync_from", "9999"):
            lf = self.lf_ref * self.wa_emp / self.lf_wa
        return bg.unemployment_rate(lf, emp), lf, emp

    # ---- persistence
    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        d = {"units": self.units, "cpi": self.cpi, "cpi_base": self.cpi_base, "offsets": self.offsets, "clashes": self.clashes, "agri_w": self.agri_w,
             "agri_d": list(self.agri_d), "wa_ref": self.wa_ref, "lf_ref": self.lf_ref, "lf_wa": self.lf_wa, "m52": self.m52, "emp_sector": self.emp_sector,
             "cap_hist": {k: list(v) for k, v in self.cap_hist.items()}}
        if self.wa_emp is not None:
            d["emp_year"], d["wa_emp"] = self.emp_year, self.wa_emp
        late = {n: self.cfg["units"][n] for n in (self.cfg.get("late_units") or {}) if n in self.cfg["units"]}
        if late:                                         # T-0104 step 4b: units opened after the handover (A-LB-11) live in cfg, not in self.units
            d["late_cfg"] = late
        (folder / "labour.json").write_text(json.dumps(d), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "labour.json"
        if not p.is_file():
            return
        d = json.loads(p.read_text(encoding="utf-8"))
        self.units, self.cpi, self.cpi_base = d["units"], d["cpi"], d["cpi_base"]
        for n, u in (d.get("late_cfg") or {}).items():
            self.cfg["units"][n] = u
        self.offsets, self.clashes, self.agri_w = d["offsets"], d["clashes"], d["agri_w"]
        self.agri_d = deque(d["agri_d"], maxlen=int(self.cfg["bargain"]["agri_window"]))
        self.wa_ref, self.lf_ref, self.lf_wa, self.m52 = d["wa_ref"], d["lf_ref"], d["lf_wa"], d["m52"]
        self.cap_hist = {k: deque(v, maxlen=12) for k, v in d["cap_hist"].items()}
        self.emp_sector = d.get("emp_sector")
        self.emp_year, self.wa_emp = d.get("emp_year"), d.get("wa_emp")
