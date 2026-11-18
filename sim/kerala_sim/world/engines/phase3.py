"""D15 phase 3 (T-0109): demand-led months (A-EC-P3-1 to 5; section 10 of design/D15-econ-integration.md).

Each month, for the non-traded sectors, the gross demand is built from the month's own flows: the cells' consumption (consumption posts by sector), the government's
purchases and the investment of the plan split by sector, exports by sector, and the input-output links (the sales shares of params/econ_io.yaml turned into input
coefficients on last month's sector values). That demand, against what is normal for the calendar month (the shadow year's demand scaled by the plan's growth of the
sector), gives a demand index (gross over normal); the demand above normal, in units of the sector's plan month, passes one for one (pass_through 1.0) into the next month's output as
econ_m's `demand` multiplier (lag 1), inside [floor, capacity ceiling].
The hand-set io_demand multipliers of those sectors are dropped from `live_from`; credit and India's growth stay. The plan is the capacity.

From `shadow_from` (1956) the block runs and publishes `phase3.shadow` (read by nobody); from `live_from` (1957) econ_m reads `phase3.month`, households stop scaling to
the plan's consumption (kappa goes: saving is income less the cells' own spending) and the year closes on the realised months of all 13 sectors."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ...econ.state import SECTORS
from .. import phase34, phase567
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache


class Phase3(BaseEngine):
    key = "phase3"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("households", "econ_m", "imports", "investment")
    reads = ("econ_m.sector_month", "households.month", "econ.plan", "investment.month")
    writes = ("phase3.shadow", "phase3.month")
    posts = ()

    def __init__(self) -> None:
        self.ref: dict[str, list] = {}          # sector -> the shadow year's gross demand by calendar month (Rs lakh)
        self.ref_plan: dict[str, float] = {}    # sector -> the shadow year's plan value (Rs lakh a year)
        self.ref_year: int | None = None
        self.prev_value: dict[str, float] = {}  # sector -> last month's value (Rs lakh)
        self.inv_hist: dict[str, list] = {}     # A-IN-13: sector -> the register's investment sales, the last 12 live months (saved only when used)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        c = phase34.cfg()
        y, m = tick.year, tick.month
        if y < int(c["shadow_from"]):
            return Result()
        p3 = c["phase3"]
        try:
            sm = world.get("econ_m.sector_month", self.key)
        except KeyError:
            return Result()
        sectors = (sm or {}).get("sectors")
        view = world.by_key["econ"].plan_view(world, y)
        if not sectors or view is None:
            return Result()
        core = view.plan.core
        planV = {s: float((core.P * core.Y)[0][j]) * 100.0 for j, s in enumerate(SECTORS)}        # Rs lakh a year
        posts = getattr(world, "month_record", {}).get("posts", [])
        cons = {s: 0.0 for s in SECTORS}
        gov = 0.0
        for p in posts:
            k = p.get("kind", "")
            if k.startswith("consumption:") and p.get("frm") == "hh" and p.get("sector") in cons and "instrument" not in p:
                cons[p["sector"]] += float(p["amount_lakh"])
            elif k == "gov_purchase:budget" and p.get("frm") == "gov":
                gov += float(p["amount_lakh"])
        hhm = {}
        try:
            hhm = world.get("households.month", self.key) or {}
        except KeyError:
            pass
        free = hhm.get("shadow_free") or {}
        if free and not phase34.live(y) and float(hhm.get("consumption_lakh") or 0.0) > 0:      # shadow years: the cells' own spending, not the plan-scaled spending (kappa)
            f = float(free["cons_free_lakh"]) / float(hhm["consumption_lakh"])
            cons = {s: v * f for s, v in cons.items()}
        inv = float(np.asarray(core.macro["I"], float)[0]) * 100.0 / 12.0
        inv_by = None
        if phase567.live("phase5", y):                                 # D16 4.4 (A-IN-11): investment by selling sector from the register, not the plan's I x invest_shares
            try:
                rows = (world.get("investment.month", self.key) or {}).get("rows") or []
            except KeyError:
                rows = []
            if rows:
                inv_by = {s: 0.0 for s in SECTORS}
                for r in rows:
                    if r.get("seller") and r["goods"] != "machinery_import":
                        inv_by[r["seller"]] = inv_by.get(r["seller"], 0.0) + float(r["amount_lakh"])
                margin = float(phase567.block("phase5").get("trade_margin", p3["invest_shares"].get("trade_transport_tourism", 0.15)))
                inv_by["trade_transport_tourism"] = inv_by.get("trade_transport_tourism", 0.0) + margin * sum(float(r["amount_lakh"]) for r in rows)
                if phase567.block("phase5").get("phase3_smooth_months", 12):   # A-IN-13: the register follows the seasons, the reference (the plan's I) does not;
                    n = int(phase567.block("phase5").get("phase3_smooth_months", 12))   # so phase 3 reads its trailing mean and only a lasting change adds demand
                    for k, v in inv_by.items():
                        h = self.inv_hist.setdefault(k, [])
                        h.append(float(v))
                        del h[:-n]
                        inv_by[k] = sum(h) / len(h)
        io = yamlcache.load((paths.SIM / "params" / "econ_io.yaml"))["sales"]
        nt = list(p3["nontraded"])
        uses: dict[str, dict] = {}
        for s in nt:
            im = 0.0
            for j, v in self.prev_value.items():                       # input demand: supplier s sells sales[s][j] of its output to user j; per unit of j's output that is
                share = (io.get(s) or {}).get(j)                        # sales x V_s / V_j on the plan's values
                if share and planV.get(j, 0.0) > 0:
                    im += float(share) * planV[s] / planV[j] * v
            uses[s] = {"consumption": cons.get(s, 0.0), "government": gov * float((p3["gov_purchase_shares"] or {}).get(s, 0.0)),
                       "investment": (inv_by.get(s, 0.0) if inv_by is not None else inv * float((p3["invest_shares"] or {}).get(s, 0.0))), "exports": float(sectors[s].get("export_lakh", 0.0)), "intermediate": im}
        gross = {s: sum(u.values()) for s, u in uses.items()}
        if self.ref_year is None:
            self.ref_year = y
            self.ref_plan = {s: planV[s] for s in nt}
            self.ref = {s: [None] * 12 for s in nt}
        index, mult = {}, {}
        for s in nt:
            if y == self.ref_year:
                self.ref[s][m - 1] = gross[s]
                index[s] = 1.0
            else:
                r = self.ref[s][m - 1]
                scale = planV[s] / self.ref_plan[s] if self.ref_plan.get(s) else 1.0
                index[s] = gross[s] / (r * scale) if r else 1.0
            r = self.ref[s][m - 1] if y != self.ref_year else None
            excess = (gross[s] - r * (planV[s] / self.ref_plan[s])) / max(planV[s] / 12.0, 1e-9) if r else 0.0      # the demand above normal, in units of the sector's plan month
            mult[s] = float(np.clip(1.0 + float(p3["pass_through"]) * excess, float(p3["floor"]), float(p3["capacity_ceiling"])))
        self.prev_value = {s: float(v["value_lakh"]) for s, v in sectors.items()}
        hh = free
        gdp_m = float(np.asarray(core.macro["Yn"], float)[0]) * 100.0 / 12.0
        gross_total = sum(gross.values())
        uses_total = sum(sum(u.values()) for u in uses.values())
        shadow = {"label": tick.label, "live": phase34.live(y), "gross": {s: round(v, 3) for s, v in gross.items()}, "uses": {s: {k: round(v, 3) for k, v in u.items()} for s, u in uses.items()},
                  "index": {s: round(v, 5) for s, v in index.items()}, "mult": {s: round(v, 5) for s, v in mult.items()},
                  "closure": round(gross_total - uses_total, 9), "saving_free_lakh": hh.get("saving_free_lakh"), "cons_free_lakh": hh.get("cons_free_lakh"),
                  "saving_rate_pct": round(100.0 * float(hh["saving_free_lakh"]) / gdp_m, 3) if hh.get("saving_free_lakh") is not None and gdp_m > 0 else None}
        world.put("phase3.shadow", shadow, self.key)
        nxt_live = phase34.live(y + (1 if m == 12 else 0))
        world.put("phase3.month", {"label": tick.label, "live": nxt_live, "mult": {s: (mult[s] if nxt_live else 1.0) for s in nt}}, self.key)
        return Result(assumptions=["A-EC-P3-1", "A-EC-P3-2", "A-EC-P3-3", "A-EC-P3-4"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "phase3.json").write_text(json.dumps({"ref": self.ref, "ref_plan": self.ref_plan, "ref_year": self.ref_year, "prev_value": self.prev_value,
                                                         **({"inv_hist": self.inv_hist} if self.inv_hist else {})}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "phase3.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.ref, self.ref_plan, self.ref_year, self.prev_value = d["ref"], d["ref_plan"], d["ref_year"], d["prev_value"]
            self.inv_hist = d.get("inv_hist", {})
