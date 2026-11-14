"""Imports by good (T-0105 step 3, A-TR-3, D15 phase 2).

From 1956-01 the non-rice imports are posted by good and partner as content x driver (params/imports_by_good.yaml): household consumption by
category (the month households posts), sector value added (econ_m.sector_month) and investment (the plan I). The plan M, the absorption
residual that used to be posted as one `import`, is only a check value (imports.month `plan_lakh`). The difference moves the current account and so the
Reserve Bank reserves: that is the point. Runs after households in the social phase, so the month consumption is known."""
from __future__ import annotations

import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick

PARTNERS = ("india", "ceylon", "gulf", "rest_of_world")


def load_cfg() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "imports_by_good.yaml").read_text(encoding="utf-8"))


def load_policy() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "trade_policy.yaml").read_text(encoding="utf-8")) or {}


def apply_policy(good: str, amt: float, pol: dict) -> tuple[float, float]:
    """(value still imported, duty) for one import good after the tariff and the quota (A-TR-5)."""
    t = float((pol.get("tariff") or {}).get(good, 0.0))
    if t:
        amt *= (1.0 + t) ** -float((pol.get("elasticity") or {}).get(good, 0.5))
    q = (pol.get("quota") or {}).get(good)
    if q is not None:
        amt = min(amt, float(q))
    return amt, amt * t


class ImportsByGood(BaseEngine):
    key = "imports"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("households", "econ_m")
    reads = ("econ_m.sector_month", "econ_m.month", "econ.plan", "econ_m.exports", "~rbk_policy.policy", "investment.month", "~development.flows")
    CONSUMER = ("sugar", "other_food", "cloth", "kerosene_fuel", "other_consumer")
    writes = ("imports.month",)
    posts = ("import", "tax:tariff", "tax:export_duty")

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def drivers(self, world, tick: Tick) -> dict[str, float]:
        """The month drivers, Rs lakh: consumption by category, sector value added, investment."""
        out: dict[str, float] = {}
        for p in (getattr(world, "month_record", None) or {}).get("posts", []):
            k = p.get("kind", "")
            if k.startswith("consumption:") and p.get("frm") == "hh" and "instrument" not in p:
                out[k] = out.get(k, 0.0) + float(p["amount_lakh"])
        try:
            for s, d in world.get("econ_m.sector_month", self.key)["sectors"].items():
                out[f"sector:{s}"] = float(d["value_lakh"])
        except KeyError:
            pass
        view = world.by_key["econ"].plan_view(world, tick.year)
        if view is not None:
            out["investment"] = float(view.plan.core.macro["I"][0]) * 100.0 / 12.0
        from .. import phase567
        if phase567.live("phase5", tick.year):               # T-0113 (D16 4.4): the machinery driver is the register's imported-machinery row (the content is recalibrated once: phase5.imports.machinery_scale)
            try:
                reg = world.get("investment.month", self.key) or {}
            except KeyError:
                reg = {}
            if reg:
                content = float(load_cfg()["content"].get("machinery", 1.0)) or 1.0
                out["investment"] = float(reg.get("by_goods", {}).get("machinery_import", 0.0)) * float(phase567.block("phase5")["imports"]["machinery_scale"]) / content
        return out

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        cfg = load_cfg()
        if tick.label < str(cfg["from"]) or not cfg.get("content"):
            return Result()
        drv = self.drivers(world, tick)
        pol = load_policy()
        try:                                                  # A-RB-2: the RBK's peg (effective) and licence cut, set in the decide phase of earlier months
            rp = world.get("~rbk_policy.policy", self.key) or {}
        except KeyError:
            rp = {}
        peg, cut = float(rp.get("peg_rate", 1.0)), float(rp.get("licence_cut", 0.0))
        posts, lines = [], {}
        for good, g in cfg["goods"].items():
            amt = float(cfg["content"][good]) * sum(drv.get(d, 0.0) for d in g["driver"].split("+"))
            amt, duty = apply_policy(good, amt, pol)                               # A-TR-5: zero by default
            if peg != 1.0:                                                         # a lower peg: the rupee price of imports rises by the peg, the quantity falls by the elasticity
                amt *= peg ** (1.0 - float((pol.get("elasticity") or {}).get(good, 0.5)))
            if cut and good in self.CONSUMER:
                amt *= 1.0 - cut                                                   # import licences cut on consumer goods
            if duty > 0.0:
                posts.append({"kind": "tax:tariff", "frm": "firm", "to": "gov", "amount_lakh": duty, "good": good})
            if amt <= 0.0:
                continue
            lines[good] = round(amt, 4)
            for partner, share in zip(PARTNERS, g["partners"]):
                if share > 0:
                    posts.append({"kind": "import", "frm": "firm", "to": "row", "amount_lakh": amt * share, "good": good, "partner": partner})
        for good, rate in (pol.get("export_duty") or {}).items():                    # A-TR-5: a fixed duty on an export good
            try:
                base = float(world.get("econ_m.exports", self.key)["lines"][good]["lakh"])
            except KeyError:
                continue
            if rate and base > 0:
                posts.append({"kind": "tax:export_duty", "frm": "firm", "to": "gov", "amount_lakh": base * float(rate), "good": good, "ref": "trade_policy"})
        try:                       # T-0125 steps 2-3 (A-IN6, A-TH4): the cotton of the export mill (from India under the clause, else dearer abroad) and the coal of the thermal unit (from India)
            fl = world.get("~development.flows", self.key) or {}
        except KeyError:
            fl = {}
        if fl:
            th = fl.get("thermal") or {}
            for good, lakh, part in (("coal", float(th.get("coal_lakh", 0.0)), "india"),
                                     ("cotton", float(fl.get("cotton_india_lakh", 0.0)), "india"),
                                     ("cotton", float(fl.get("cotton_abroad_lakh", 0.0)), "rest_of_world")):
                if lakh > 0:
                    lines[good] = round(lines.get(good, 0.0) + lakh, 4)
                    posts.append({"kind": "import", "frm": "firm", "to": "row", "amount_lakh": lakh, "good": good, "partner": part})
        try:
            plan = float(world.get("econ_m.month", self.key).get("import_other_plan_lakh", 0.0))
        except KeyError:
            plan = 0.0
        total = sum(lines.values())
        world.put("imports.month", {"label": tick.label, "goods_lakh": lines, "total_lakh": round(total, 4), "plan_lakh": round(plan, 4)}, self.key)
        return Result(posts=posts, indicators={"imports_goods_lakh": round(total, 1)}, assumptions=["A-TR-3"])
