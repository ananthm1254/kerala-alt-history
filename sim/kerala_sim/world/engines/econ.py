from __future__ import annotations

from pathlib import Path
import dataclasses
import numpy as np
import pandas as pd
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak
from ...econ import feeds, ledger, pipeline
from ...econ.pipeline import Model
from ...econ.state import SECTORS
from .agriculture import prev_label
from kerala_sim import yamlcache


def _realised_all_from() -> int:
    from ..phase34 import live_from
    return live_from()


def _load_adapters() -> dict:
    p = paths.SIM / "params" / "world_adapters.yaml"
    if p.is_file():
        return yamlcache.load(p) or {}
    return {}


class PlanView:
    """econ.plan (T-0048 item 9): the planned year as the monthly block reads it. `plan` is the Plan made in January
    (its fiscal state is a copy taken at planning, so close() cannot change it). The other attributes are the model's
    static parameters that econ.monthly reads, under the names it uses on a model."""

    def __init__(self, plan, model) -> None:
        self.plan = plan
        self.year = plan.year
        self.cal = model.cal
        self.fcal = model.fcal
        self.lpar = model.lpar
        self.par = model.par
        self.ecal = model.ecal


class EconAnnual(BaseEngine):
    WIRE_OVERRIDE = None
    SEED_PATH = None                  # tests: another seed file for the replay store (A-EC-G8)
    """Annual economic engine adapter wrapping kerala_sim.econ.pipeline.Model.

    A-WO2: After handover the econ engine's own fiscal state is used; canon budget
    files are compared (econ.check), not imposed.
    """

    key = "econ"
    cadence = frozenset({"A"})
    calendar_keys = ("econ", "macro", "fiscal", "trade", "firms", "labour", "migration")
    reads = ("~payroll.year", "~research.year", "~rbk.sheet", "~investment.trailing", "effects.ledger", "development.ledger", "disasters.ledger", "disasters.capital", "government.ledger_rows", "builds.ledger", "~acts.ledger",
             "~ledger.balances")   # D42 O10: declared (the closure reads it, econ.py:431)
    writes = ("econ.year", "econ.politics_inputs", "econ.budget", "econ.check", "econ.plan")

    def __init__(self) -> None:
        self.model: Model | None = None
        self.states: dict = {}
        self.pending: int | None = None          # a year planned in January and not yet closed (econ_m native)
        self.replanned: PlanView | None = None   # the plan of a year re-made after a load (T-0051 item 1); not in World.state
        self.losses: list[dict] = []             # the capital destroyed by disasters (disasters.capital, T-0055 X01), replayed when the model is rebuilt
        self._applied: set[str] = set()          # ids of the losses already taken from the model's capital stock
        self.crop_ratio: dict = {}               # A-EC-G5b: year -> the crop sectors' realised/planned ratios, kept so a rebuilt model replays them
        self.replay_labour: dict = {}            # A-EC-G8: year -> {pop, wpr, literacy} the year was planned with (replay.json), put back on a rebuilt model
        self._plan_year: int | None = None       # the year make_plan is planning (the gate of the replay)
        self.replay_ca: dict = {}                # A-RB-1: year -> the planned current account / GDP the year was planned with (the closure on the RBK sheet's reserves)
        self.split_cal: dict | None = None       # A-PF-10: the split head's non-wage shares by sub-head, set in the first split year
        self.replay_wages: dict = {}             # D21 F4 (A-PF-7): year -> the payroll's wage bill by head (Rs crore) the year was planned with
        self.replay_interest: dict = {}          # A-FL-5b: year -> the budget interest (Rs crore) the year was planned with, from the government's debt service
        self.replay_debt: dict = {}              # A-FL-5: year -> the public debt (Rs crore) the year was planned with, from the ledger (replay.json "debt")
        self.replay_rd: dict = {}                # D24 E5 (A-RS-9): year -> research's TFP change by sector the year was planned with (only while econ_tfp is live)
        self.replay_ta: dict = {}                # D20 (b), A-PD-L2: year -> the sectors whose trend addition was retired (only while prod.live.retire_trend_add acts)
        self.replay_oo: dict = {}                # T-0128 (one owner per number): year -> {R: RBK reserves (Rs crore) the year's model was synced to, link: the World's consumer-price growth it was planned with}
        self.replay_invest: dict = {}            # D16 4.3 (A-IN-10): year -> {weights, k_share, share} the year was planned with from the register (replay.json "invest"), put back on a rebuilt model
        self.replay_ledger: dict = {}            # A-EC-G8: id -> the ledger entry the model took in (replay.json "ledger"), put back before a rebuilt model advances

    def _ensure_model(self, year: int, split: bool = False) -> None:
        if self.model is None:
            cfg = _load_adapters().get("econ", {})
            mode = cfg.get("mode", "sovereign")
            seed = int(cfg.get("seed", 0))
            led = ledger.load() if cfg.get("ledger", False) else None
            from ...econ import production as _prod
            from ..kits import first_plan as _fp
            par = _prod.load_params()
            gr = _fp.cfg().get("growth_refit") or {}
            par["tfp"]["trend_add"], par["tfp"]["trend_add_from"] = float(gr.get("trend_add", 0.0)), int(gr.get("from", 9999))     # A-EC-G3 (T-0087 B5): zero before 1954
            fs = gr.get("frontier_smooth") or {}
            if fs:                                                                       # A-EC-G4: from 1956, approved years unchanged
                par["tfp"]["frontier_smooth_from"], par["tfp"]["frontier_smooth_window"] = int(fs["from"]), int(fs.get("window", 11))
                par["tfp"]["trend_add_steps"] = [[int(fs["from"]), float(fs["trend_add"])]]
            self.model = Model.new(mode=mode, seed=seed, ledger=led, par=par)
            rf = cfg.get("realised_from")                      # A-EC-G5 (T-0091): 1956 in world_adapters.yaml; 9999 (the standalone default) leaves the plan
            self.model.pp["realised_from"] = 9999 if rf is None else int(rf)
            self.model.pp["realised_all_from"] = _realised_all_from()      # A-EC-P3-5 (T-0109): all 13 sectors close on the realised months from here
            self.model.crop_ratio = self.crop_ratio             # A-EC-G5b: shared, so a close records and a rebuild replays
            self._replay_inputs(cfg, year)
            from ..kits import agent as _ag
            bcfg = _ag.load_config().get("budget") or {}
            if bcfg.get("baseline_eps_scale") is not None:      # T-0076 item 4 (A-GV30): the government's refit of E1's spending elasticity, for the plan years from baseline_eps_from only
                self.model.fcal.par = {**self.model.fcal.par, "spend_eps_scale": float(bcfg["baseline_eps_scale"]), "spend_eps_scale_from": int(bcfg["baseline_eps_from"])}
            if self.model.core.year in self.model.states:
                self.states[self.model.core.year] = self.model.states[self.model.core.year]

        while self.model.core.year < year:
            if split and self.model.core.year == year - 1:
                self._put_invest(year)
                self._set_wages(year)
                self.model.plan()          # econ_m is native: the year is closed at December (close_year)
                self.pending = year
                return
            nxt = self.model.core.year + 1
            if nxt in self.replay_debt and self._plan_year is not None and self._plan_year >= int(_load_adapters().get("econ", {}).get("replay_plan_from", 9999)):
                self._set_debt(self.replay_debt[nxt])      # A-FL-5: the debt that year was planned with
            if nxt in self.replay_ca and self._plan_year is not None and self._plan_year >= int(_load_adapters().get("econ", {}).get("replay_plan_from", 9999)):
                self.model.ov["ca_gdp"] = np.full(self.model.D, self.replay_ca[nxt])
            if nxt in self.replay_oo and self._plan_year is not None and self._plan_year >= int(_load_adapters().get("econ", {}).get("replay_plan_from", 9999)):
                self._apply_one_owner(nxt, self.replay_oo[nxt])      # T-0128: the owners' figures that year was planned with
            if nxt in self.replay_rd:
                self.model.ov["research_dlnA"] = np.asarray(self.replay_rd[nxt], float)    # A-RS-9
            else:
                self.model.ov.pop("research_dlnA", None)
            self._set_trend_off(self.replay_ta.get(nxt))                                    # A-PD-L2
            self._set_wages(nxt)
            if nxt in self.replay_interest and self._plan_year is not None and self._plan_year >= int(_load_adapters().get("econ", {}).get("replay_plan_from", 9999)):
                self.model.policy.setdefault("fiscal", {})["interest_crore"] = self.replay_interest[nxt]
            self._put_invest(nxt)
            s = self.model.advance()
            self.states[self.model.core.year] = s
            self._apply_losses(self.model.core.year)          # a rebuilt model replays the losses of the years it closes (T-0055 X01)

    def _put_invest(self, y: int) -> None:
        """The register's weights, K share and amount the year `y` was planned with (A-IN-10), put back on a rebuilt model before it plans or advances `y`."""
        ri = self.replay_invest.get(y)
        if ri:
            self.model.ov["invest_weights"] = np.asarray(ri["weights"], float)
            self.model.ov["invest_k_share"] = float(ri["k_share"])
            self.model.ov["invest_share"] = np.full(self.model.D, float(ri["share"]))

    def _replay_inputs(self, cfg: dict, year: int) -> None:
        """A-EC-G8 (T-0104 R1): a model rebuilt to plan a year at or after `replay_plan_from` (1956) gets the demography inputs each
        earlier year was planned with (from `replay_inputs_from`, 1952) put back before it advances, so the rebuilt past is the past the
        World lived (the January 1956 rebuild had put 541.04 on 1955's GDP against the saved 540.90). Years the World's own store lacks
        come from params/econ_replay_1952_1955.json. Earlier plan years rebuild as they did, so approved 1952-55 replays hold."""
        plan_y = self._plan_year if self._plan_year is not None else year + 1
        if plan_y < int(cfg.get("replay_plan_from", 9999)):
            return
        first = int(cfg.get("replay_inputs_from", 9999))
        p = self.SEED_PATH or paths.SIM / "params" / "econ_replay_1952_1955.json"
        if p.is_file():
            import json
            for y, v in json.loads(p.read_text(encoding="utf-8")).items():
                if y == "split_cal":
                    self.split_cal = v
                    continue
                if y == "ledger":
                    for ent in v:
                        self.replay_ledger.setdefault(ent["id"], ent)
                else:
                    self.replay_labour.setdefault(int(y), v["ext_labour"])
        for y, v in sorted(self.replay_labour.items()):
            if first <= y <= year and y not in self.model.ext_labour:
                self.model.ext_labour[y] = dict(v)
        # the ledger entries the model took in for the years being re-run go in before it advances: they were in the model the
        # World lived (the January intake put them in before each year); a rebuild that took them after the advance dropped them
        existing = {e.id for e in self.model.ledger}
        fields = {f.name for f in dataclasses.fields(ledger.Entry)}
        for ent in sorted(self.replay_ledger.values(), key=lambda e: (e["year"], e["id"])):
            if ent["year"] <= year and ent["id"] not in existing:
                self.model.ledger.append(ledger.Entry(**{k: ent[k] for k in fields if k in ent}))
                existing.add(ent["id"])

    def _apply_losses(self, year: int) -> None:
        """T-0055 X01 (A-DS-11): the capital a disaster destroyed in `year` comes out of the model's capital stock K (Rs crore = lakh / 100) as the
        year closes, so next year's production starts from the smaller stock. Each loss is applied once (`_applied`); at most half of a sector's
        capital goes in one loss."""
        K = self.model.core.K
        for L in self.losses:
            if L["year"] != year or L["id"] in self._applied:
                continue
            lakh = sum(float(v) for v in L["by_div"].values())
            for sec, w in L["split"].items():
                j = SECTORS.index(sec)
                K[:, j] = np.maximum(K[:, j] * 0.5, K[:, j] - lakh * float(w) / 100.0 / K.shape[0])
            self._applied.add(L["id"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        """After handover the econ engine's own fiscal state is used; canon budget files
        are compared (econ.check), not imposed. (A-WO2)
        """
        prev_year = tick.year - 1
        self._ensure_model(prev_year)

        prev = prev_label(tick.label)
        b = feeds.budget_document(self.model, prev_year)
        c_run = canon.run_for(prev)
        c_budgets = c_run.budgets()

        check = {
            "year": prev_year,
            "econ": {
                "revenue_total": b.revenue_total,
                "expenditure_total": b.expenditure_total,
            },
            "econ_revenue_total": b.revenue_total,
            "econ_expenditure_total": b.expenditure_total,
            "canon": {},
        }
        for name, c_b in c_budgets.items():
            lbl = c_b.get("label", name)
            entry = {
                "label": lbl,
                "revenue_total": c_b.get("revenue_total"),
                "expenditure_total": c_b.get("expenditure_total"),
                "econ_revenue_total": b.revenue_total,
                "econ_expenditure_total": b.expenditure_total,
            }
            check["canon"][name] = entry
            check[name] = entry
            if lbl:
                check[lbl] = entry

        world.put("econ.check", check, self.key)

    @staticmethod
    def _wire_government(y: int) -> bool:
        """params/government.yaml budget.wire_econ, and only for plan years after the first agent budget (July 1952)."""
        if y < 1953:
            return False
        if EconAnnual.WIRE_OVERRIDE is not None:        # tests and the report of T-0069b compare wired and unwired runs
            return bool(EconAnnual.WIRE_OVERRIDE)
        import yaml
        cfg = yamlcache.load((paths.SIM / "params" / "government.yaml"))
        return bool(cfg["budget"].get("wire_econ"))

    def _ledger_read(self, world, pre: str, path: str) -> list:
        """A ledger of effects or development. `pre` "~" reads last month's value; a World loaded at the turn of the year has
        no lagged values (`World.lag` is not saved), and the engine has not stepped yet this month (public phase, after the
        decide phase), so the held value is last month's: the December entries (the debt service of the new year,
        `DEV-<y>-debt`) are read from it (T-0051 review: the plan had lost that line)."""
        try:
            return world.get(pre + path, self.key) or []
        except (KeyError, ShadowLeak):      # a ledger of a shadow engine is not read (a re-plan after a load can meet one)
            pass
        if pre:
            try:
                return world.get(path, self.key) or []
            except (KeyError, ShadowLeak):
                pass
        return []

    def make_plan(self, world, y: int, lag: bool = False, publish: bool = True) -> list:
        """The January plan of year y (the same call whoever makes it): the ledger entries from effects and development
        (`lag`: from last month's values, as the econ_plan engine reads them), the model advanced to y (to y-1 and planned
        when econ_m is native, split), and `econ.plan` published. Returns the proposals of late ledger entries."""
        pre = "~" if lag else ""
        effects_ledger = self._ledger_read(world, pre, "effects.ledger")
        dev_ledger = self._ledger_read(world, pre, "development.ledger")
        dis_ledger = self._ledger_read(world, pre, "disasters.ledger")            # relief and repair after a flood (T-0055 X02)
        bld_ledger = self._ledger_read(world, pre, "builds.ledger")               # T-0087: the land sales, the export cess and the High Range Colonisation Scheme's grants
        act_ledger = self._ledger_read(world, pre, "acts.ledger")                 # D28 (A-AC-3): the budget heads of bodies set up by acts; empty before the contract
        from . import land as _ld                                                 # K1 (A-LD-33): the land-reform head, while land.links.budget is live
        act_ledger = act_ledger + list(_ld.read(world, f"{y}-01", "budget", "land.ledger") or [])
        gov_ledger = []
        if self._wire_government(y):         # T-0069b item 5: the agent's budget (government.ledger_rows) from the ME 1128 budget
            gov_ledger = self._ledger_read(world, pre, "government.ledger_rows")
        self.losses = self._ledger_read(world, pre, "disasters.capital") or self.losses

        self._plan_year = y
        if self.model is None:
            self._ensure_model(y - 1)

        proposals = []
        existing_ids = {e.id for e in self.model.ledger}
        entry_fields = {f.name for f in dataclasses.fields(ledger.Entry)}
        for entry in effects_ledger + dev_ledger + dis_ledger + bld_ledger + gov_ledger + act_ledger:
            if entry["id"] not in existing_ids:
                if entry["year"] > self.model.core.year:
                    kwargs = {k: entry[k] for k in entry_fields if k in entry}
                    self.model.ledger.append(ledger.Entry(**kwargs))
                    lp = getattr(self.model, "last_plan", None)
                    if lp is None or lp.year < entry["year"]:       # an entry that arrives after its own year's plan is inert (entries_for(year) acts at plan): not replayed
                        self.replay_ledger[entry["id"]] = kwargs
                    existing_ids.add(entry["id"])
                else:
                    proposals.append({
                        "engine": "econ",
                        "kind": "ledger_effect_too_late",
                        "id": f"late-{entry['id']}",
                        "p": 1.0,
                        "text": f"Ledger entry {entry['id']} for year {entry['year']} arrived too late (model at {self.model.core.year})",
                    })

        self._debt_from_ledger(world, y)
        self._closure_from_rbk(world, y)
        self._one_owner(world, y)
        self._research_tfp(world, y)
        self._prod_trend(world, y)
        self._wages_from_payroll(world, y)
        split = world.mode_of("econ_m", y) == "native"
        if hasattr(world, "v2") and world.v2(self.key, f"{y}-01"):
            self._labour_from_demography(world, y, pre)
        self._ensure_model(y, split=split)
        plan = getattr(self.model, "last_plan", None)
        if plan is not None and plan.year == y:
            # the year's plan, published for econ_m (T-0048 item 9); the planned year is the one just made
            view = PlanView(plan, self.model)
            if publish:
                world.put("econ.plan", view, self.key)
                if self.pending == y:
                    # econ_m is native: the year closes at December, but its budget is a plan item and the House reads it in
                    # July, so it is published now (econ.year and the politics inputs follow at the close)
                    world.put("econ.budget", self._budget_doc(y), self.key)
            else:
                self.replanned = view
        return proposals

    def _set_wages(self, y: int) -> None:
        """A-PF-7: the year's live wages (or none) on the model's fiscal policy; a year without them grows its heads as before."""
        if self.model is None:
            return
        pol = self.model.policy.setdefault("fiscal", {})
        if y in self.replay_wages:
            w = dict(self.replay_wages[y])
            pol["nonwage_floor"] = float(w.pop("_floor", 0.1))           # the floor the year was planned with, kept with its wages
            cad, m = w.pop("_cadre", None), w.pop("_m", None)
            prev = self.replay_wages.get(y - 1)
            pol["wages"], pol["wages_prev"] = w, ({k: v for k, v in prev.items() if not k.startswith("_")} if prev else None)
            pm = (prev or {}).get("_m")
            sp = self._split_cfg()
            pol["nonwage_mult"] = {sp["head"]: float(m) / float(pm)} if (sp and m is not None and pm is not None and float(pm) > 0) else {}
        else:
            pol.pop("wages", None)
            pol.pop("wages_prev", None)

    @staticmethod
    def _split_cfg() -> dict | None:
        from .payroll import config as _pcfg
        return _pcfg().get("split")

    def _split_levers(self, world, y: int) -> None:
        """A-PF-10: the sub-heads' non-wage multipliers (levers fiscal.subhead.<sub>.nonwage_mult) for year y, kept with the year's wages."""
        sp = self._split_cfg()
        if not sp or y < int(sp["from_year"]):
            return
        mult = {}
        for s in sp["shares"]:
            try:
                mult[s] = float(world.param(f"fiscal.subhead.{s}.nonwage_mult", f"{y}-01"))
            except Exception:                                    # noqa: BLE001
                mult[s] = 1.0
        self.replay_wages[y]["_mult"] = mult
        cal = self.split_cal
        if cal:
            self.replay_wages[y]["_m"] = sum(cal[s] * mult[s] for s in cal)
        elif y - 1 not in self.replay_wages or "_m" not in self.replay_wages[y - 1]:
            self.replay_wages[y]["_m"] = sum(mult.values()) / len(mult) if mult else 1.0      # before calibration (the first split year): the mean, replaced below

    def _sub_heads(self, y: int, heads: dict) -> dict | None:
        """A-PF-10: the split head's sub-heads (Rs lakh), summing to the head: each sub-head's staff wages + its share of the non-wage part.
        The non-wage shares are calibrated in the first split year so each sub-head opens at its share of the head (params/payroll.yaml split)."""
        sp = self._split_cfg()
        rw = self.replay_wages.get(y)
        if not sp or y < int(sp["from_year"]) or not rw or sp["head"] not in heads:
            return None
        H = float(heads[sp["head"]])
        cad = rw.get("_cadre") or {}
        wage = {s: 0.0 for s in sp["shares"]}
        for c, mp in sp["staff"].items():
            for s, f in mp.items():
                wage[s] += 100.0 * float(cad.get(c, 0.0)) * float(f)
        NW = max(H - sum(wage.values()), 0.0)
        cal = self.split_cal
        if cal is None:
            raw = {s: max(float(sh) * H - wage[s], 0.0) for s, sh in sp["shares"].items()}
            tot = sum(raw.values()) or 1.0
            cal = self.split_cal = {s: v / tot for s, v in raw.items()}
            rw["_m"] = sum(cal[s] * rw.get("_mult", {}).get(s, 1.0) for s in cal)
        mult = rw.get("_mult") or {}
        wsum = sum(cal[s] * float(mult.get(s, 1.0)) for s in cal) or 1.0
        return {sp["labels"][s]: round(wage[s] + NW * cal[s] * float(mult.get(s, 1.0)) / wsum) for s in sp["shares"]}

    def _wages_from_payroll(self, world, y: int) -> None:
        """D21 F4 (A-PF-7): from params/payroll.yaml live.from_year, while the lever fiscal.payroll.live is 1, the January plan of year y takes
        the payroll's wage bill by head (December's payroll.year, Rs lakh / 100) as the wage part of each budget head. Kept in the replay store."""
        if self.model is not None and self.model.core.year != y - 1:
            return
        if y not in self.replay_wages:
            from .payroll import config as _pcfg
            lv = _pcfg().get("live") or {}
            try:
                on = int(world.param("fiscal.payroll.live", f"{y}-01"))
                floor = float(world.param("fiscal.payroll.nonwage_floor", f"{y}-01"))
            except Exception:                                    # noqa: BLE001  (no params engine)
                on, floor = 1, float(lv.get("nonwage_floor", 0.1))
            doc = None
            if on and y >= int(lv.get("from_year", 9999)):
                try:
                    doc = world.get("~payroll.year", self.key)
                except (KeyError, ShadowLeak):
                    doc = None
            if doc and doc.get("by_head_lakh"):
                self.replay_wages[y] = {h: float(v) / 100.0 for h, v in doc["by_head_lakh"].items()} | {"_floor": floor}
                self.replay_wages[y]["_cadre"] = {c: float(v) / 100.0 for c, v in ((doc.get("wage_bill_lakh") or {}) | {"pensions": doc.get("pension_lakh", 0.0) or 0.0}).items()}
                self._split_levers(world, y)
        self._set_wages(y)

    def _debt_from_ledger(self, world, y: int) -> None:
        """A-FL-5 (T-0104 step 3, D15 phase 1 item 7): from `debt_from_ledger_from` (1956) the public debt the year is planned with, so
        the interest it pays and the debt ratio, is the ledger's domestic government debt at the end of the year before (Rs lakh / 100 =
        crore), not econ's own running figure (958 lakh against the ledger's 2,418 at end-1955). The value is kept in the replay store."""
        if y < int(_load_adapters().get("econ", {}).get("debt_from_ledger_from", 9999)):
            return
        if self.model is None or self.model.core.year != y - 1:
            return
        if y in self.replay_debt:                    # decided in January of the year (live, or loaded from the store): a re-plan after a load takes it, not the later ledger
            self._set_debt(self.replay_debt[y])
            if y in self.replay_interest:
                self.model.policy.setdefault("fiscal", {})["interest_crore"] = self.replay_interest[y]
            return
        val = None
        try:
            b = world.get("~ledger.balances", self.key)
            if b:
                val = float(b.get("gov", {}).get("main", {}).get("gov_debt_dom", 0.0))
        except (KeyError, ShadowLeak):
            pass
        if val is None:
            led = world.by_key.get("ledger")
            L = getattr(led, "ledger", None)
            if L is None:
                return
            val = float(L.balance("gov", "gov_debt_dom", sub="main"))
        crore = abs(val) / 100.0
        self._set_debt(crore)
        self.replay_debt[y] = crore
        if y >= int(_load_adapters().get("econ", {}).get("interest_from_government_from", 9999)):
            gov, dev = world.by_key.get("government"), world.by_key.get("development")
            if gov is not None and hasattr(gov, "debt_service_lakh"):         # A-FL-5b: the service has one owner, the government's stocks
                lakh = gov.debt_service_lakh(y) + float(getattr(dev, "interest_due", {}).get(y, 0.0))
                self.model.policy.setdefault("fiscal", {})["interest_crore"] = lakh / 100.0
                self.replay_interest[y] = lakh / 100.0

    def _closure_from_rbk(self, world, y: int) -> None:
        """A-RB-1 (T-0105 step 6): from the reserve policy's year the planned current account of the year is the currency-board rule on the RBK sheet's
        reserves at the December close (`~rbk.sheet`, Rs lakh / 100), not the annual model's own `R` (which becomes a check value); kept in the replay store."""
        import yaml
        pol = yamlcache.load((paths.SIM / "params" / "reserve_policy.yaml"))
        if y < int(pol["from"]) or self.model is None or self.model.core.year != y - 1 or getattr(self.model, "_ex_last", None) is None:
            return
        if y in self.replay_ca:                      # as for the debt: January's decision stands for a re-plan after a load
            self.model.ov["ca_gdp"] = np.full(self.model.D, self.replay_ca[y])
            return
        try:
            sheet = world.get("~rbk.sheet", self.key)
        except (KeyError, ShadowLeak):
            sheet = None
        if not sheet or not sheet.get("active") or sheet.get("reserves_lakh") is None:
            return
        from ...econ import external
        ca = external.closure_ca(self.model._ex_last, float(sheet["reserves_lakh"]) / 100.0, pol, y)
        self.model.ov["ca_gdp"] = ca
        self.replay_ca[y] = float(ca[0])

    def _apply_one_owner(self, y: int, v: dict) -> None:
        """T-0128: put the owners' figures on the model that plans year y: the RBK's reserves (and, under the board, the notes by the same
        step) on the external state of the year just closed, and the World's consumer-price growth as the year's price link."""
        ex = getattr(self.model, "_ex_last", None)
        if v.get("R") is not None and ex is not None:
            R = float(v["R"])
            shift = R - np.asarray(ex.reserves, float)
            ex.reserves = np.asarray(ex.reserves, float) + shift
            ex.notes = np.asarray(ex.notes, float) + shift
        if v.get("link") is not None:
            self.model.ov["cpi_link"] = float(v["link"])

    def _research_tfp(self, world, y: int) -> None:
        """D24 E5 (A-RS-9): while research links.econ_tfp is live, the plan of year y adds the latest change in research's productivity term
        by sector (research.year, lagged: last January's figures for the year before); nothing is set otherwise, so replays are unchanged.
        The value is kept in the replay store."""
        if self.model is None:
            return
        rp = self.replay_rd
        if y in rp:
            self.model.ov["research_dlnA"] = np.asarray(rp[y], float)
            return
        self.model.ov.pop("research_dlnA", None)
        from . import research
        rec = research.read(world, f"{y}-01", "econ_tfp")
        if not rec:
            return
        from ...econ.state import SECTORS
        v = [float((rec.get("dlnZ") or {}).get(s, 0.0)) + (float((rec.get("dlnV") or {}).get(s, 0.0)) if research.live(world, "variants", f"{y}-01") else 0.0)
             for s in SECTORS]
        if research.live(world, "agri_yield", f"{y}-01"):                     # A-RS-11: rice's research gain then comes through agriculture's tonnes
            v[SECTORS.index("rice_food")] = 0.0
        self.model.ov["research_dlnA"] = np.asarray(v, float)
        rp[y] = v

    def _set_trend_off(self, secs) -> None:
        if not secs:
            self.model.ov.pop("trend_add_off", None)
            return
        from ...econ.state import SECTORS
        self.model.ov["trend_add_off"] = np.asarray([1.0 if s in secs else 0.0 for s in SECTORS], float)

    def _prod_trend(self, world, y: int) -> None:
        """D20 (b), A-PD-L2: while prod.live.retire_trend_add is live and production's index acts on a sector in year y (world/prod_live.py),
        the plan of year y gives that sector no A-EC-G3/G4 addition; nothing is set otherwise, so replays are unchanged. Kept in the replay
        store."""
        if self.model is None:
            return
        if y in self.replay_ta:
            self._set_trend_off(self.replay_ta[y])
            return
        from .. import prod_live
        secs = prod_live.retired(world, y)
        self._set_trend_off(secs)
        if secs:
            self.replay_ta[y] = secs

    def _one_owner(self, world, y: int) -> None:
        """T-0128 (D15 phase 0, user 2026-11-15: one owner per number), from `one_owner_from` (1958) in world_adapters.yaml:
          reserves    owner = the RBK sheet (the ledger): econ's external state starts the year from the sheet's December figure, so its
                      cover and crisis hazard read the same reserves the ledger holds (it had 3,116 against 6,740 lakh/100 at end-1957);
          price level owner = the money engine's consumer prices: the year's planned price growth is last December's year-on-year rate
                      (the rate known in January), econ keeping its own relative prices (production.step, `cpi_link`).
        The two values are kept in the replay store."""
        if y < int(_load_adapters().get("econ", {}).get("one_owner_from", 9999)) or self.model is None or self.model.core.year != y - 1:
            return
        if y in self.replay_oo:
            self._apply_one_owner(y, self.replay_oo[y])
            return
        v: dict = {}
        try:
            sheet = world.get("~rbk.sheet", self.key)
        except (KeyError, ShadowLeak):
            sheet = None
        if sheet and sheet.get("active") and sheet.get("reserves_lakh") is not None:
            v["R"] = float(sheet["reserves_lakh"]) / 100.0
        mon = world.by_key.get("money")
        h = list(getattr(mon, "cpi_history", []) or [])
        if len(h) >= 13 and h[-13] > 0:
            v["link"] = float(h[-1] / h[-13])
        if v:
            self._apply_one_owner(y, v)
            self.replay_oo[y] = v

    def _set_debt(self, crore: float) -> None:
        """Put the public debt (Rs crore) on the fiscal state and keep the government's net financial assets at minus the debt (the model's
        invariant): the change goes to the government and the household counterpart as at the model's start."""
        from ...econ.pipeline import G, H
        m = self.model
        old = np.asarray(m.fs.debt, float)
        new = np.full_like(old, crore)
        m.nfa[:, G] -= new - old
        m.nfa[:, H] += new - old
        m.fs.debt = new

    def _labour_from_demography(self, world, y: int, pre: str) -> None:
        """T-0051 item 7 (H03, A-EC43b weak): from the v2 year econ's population and workers come from the World's
        demography (native from 1952, D7 section 5), not from its own path (A-EC43):
          pop      = demography.N, all ages (thousand);
          wpr      = econ's own participation rate x (the working-age share, 15-59, of demography.N over the share it had
                     when it first supplied econ): the age structure moves the rate, the level stays econ's (weak: demography.act
                     classes every person aged 15+ as an occupied class, so it cannot give a participation rate);
          literacy = econ's own A-EC42 literacy (the measure its productivity elasticity was calibrated on) in the first year demography supplied it,
                     held there, + the change of demography's
                     schooled share (any schooling, among the ages demography.edu covers) since the first year it supplied econ:
                     a difference, because both are shares in points and the own path is in points; the two measures differ in
                     level (0.456 against 0.534 in 1952), so the level stays econ's and only the movement comes from demography.
        The year's record, with the figures econ would have used, is `econ.check["labour"]` (the handover jump)."""
        if self.model is None:
            self._ensure_model(y - 1)
        try:
            prev = (world.get("econ.check", self.key) or {}).get("labour")
        except KeyError:
            prev = None
        if prev and prev.get("year") == y:
            # a re-plan of the year after a load: the January figures, as saved, so the plan is the same plan
            self.model.ext_labour[y] = {"pop": prev["pop_thousand"], "wpr": prev["wpr_pct"], "literacy": prev["literacy"]}
            self.replay_labour[y] = dict(self.model.ext_labour[y])
            return
        dem = world.by_key.get("demography")
        if dem is None:
            return
        if getattr(dem, "core", None) is None or dem.core.N is None:
            # a late start (the approved end-1951 World carries no demography state): the engine builds its January anchor by
            # its own call, here a few phases earlier than its first step would; its step then finds the state in place
            if not dem._setup_state(world, Tick(y, 1), early=True):
                return
        core = dem.core
        if core.N is None or getattr(dem, "_edu", None) is None:
            return
        # the engine's own arrays: at the January plan (decide phase) demography has not stepped yet, and its December
        # values sit in shadow state until it is native, so the World state has no `demography.N` to read
        N, edu = np.asarray(core.N, float), np.asarray(dem._edu, float)
        own = self.model.cal.drv_fn(y)
        by_age = N.sum(axis=(0, 1, 3, 4))                              # (101,) persons by single age
        pop_k = float(by_age.sum()) / 1000.0
        wa_share = float(by_age[15:60].sum() / max(by_age.sum(), 1e-9))
        try:
            prev = (world.get("econ.check", self.key) or {}).get("labour")
        except KeyError:
            prev = None
        ref = float(prev["wa_share_ref"]) if prev and prev.get("wa_share_ref") else wa_share
        wpr = float(own.wpr) * wa_share / ref
        Ng = N.sum(axis=1)[:, :100, :, :].reshape(N.shape[0], 20, 5, N.shape[3], N.shape[4]).sum(axis=2)    # (t, g, s, c)
        Ng = np.concatenate([Ng, N.sum(axis=1)[:, 100:101, :, :]], axis=1)                                  # g = 20: 100+
        defined = edu.sum(axis=-1)                                     # the age groups the education table covers (min_age_group on)
        lit_dem = float((Ng * edu[..., 1:].sum(axis=-1)).sum() / max((Ng * defined).sum(), 1e-9))
        lit_ref = float(prev["lit_dem_ref"]) if prev and prev.get("lit_dem_ref") is not None else lit_dem
        own_lit = float(pipeline.literacy(self.model.mode, y, self.model.pp, self.model.par))
        own_ref = float(prev["own_lit_ref"]) if prev and prev.get("own_lit_ref") is not None else own_lit
        src = getattr(dem, "edu_source", "placeholder")             # D24 E3 (A-ED-16): demography's grades now come from the education stock
        if prev and src != prev.get("edu_source", "placeholder"):    # re-anchor at the switch: econ's literacy carries on from last year's, then moves with the stock
            lit_ref, own_ref = lit_dem, float(prev.get("literacy", own_ref))
        lit = min(max(own_ref + lit_dem - lit_ref, 0.0), 1.0)       # econ's level frozen at the handover; only demography's change moves it
        self.model.ext_labour[y] = {"pop": pop_k, "wpr": wpr, "literacy": lit}
        self.replay_labour[y] = dict(self.model.ext_labour[y])
        check = dict(world.get("econ.check", self.key) or {}) if "check" in world.state.get("econ", {}) else {}
        check["labour"] = {
            "year": y, "pop_thousand": pop_k, "wpr_pct": wpr, "literacy": lit,
            "own_pop_thousand": round(float(own.pop), 3), "own_wpr_pct": round(float(own.wpr), 4),
            "own_literacy": round(own_lit, 5), "demography_literacy": lit_dem, "lit_dem_ref": lit_ref, "own_lit_ref": own_ref,
            "wa_share": round(wa_share, 6), "wa_share_ref": ref,
            "source": "demography core N and edu at the end of the month before (A-EC43b)"}
        if src != "placeholder":
            check["labour"]["edu_source"] = src
        world.put("econ.check", check, self.key)

    def plan_view(self, world, y: int, replan: bool = False):
        """The PlanView of year y: the one January published (econ.plan), else the one re-made after a load. With `replan`,
        a World loaded inside year y has no plan (econ.plan is not plain, so World.save drops it): re-plan y from the model
        rebuilt from the start (deterministic), by the call January makes, without the ledger intake of the months since
        (those entries belong to later years). The re-made plan is kept on the engine, not in World.state, so that a replay
        World's saved and compared state is as it was. None if there is no plan of y."""
        try:
            view = world.get("econ.plan", self.key)
            if view is not None and view.year == y:
                return view
        except KeyError:
            pass
        if self.replanned is not None and self.replanned.year == y:
            return self.replanned
        if not replan or (self.model is not None and self.model.core.year > y):
            return None
        self.make_plan(world, y, publish=False)
        return self.replanned if self.replanned is not None and self.replanned.year == y else None

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = tick.year
        if hasattr(world, "v2") and world.v2(self.key, tick.label):
            return Result()                       # from the v2 month the plan is made by econ_plan (decide phase)
        proposals = self.make_plan(world, y)
        if self.pending == y:
            return Result(proposals=proposals, assumptions=["A-WO2", "A-LG1", "A-LG2"])
        indicators = self._publish(world, y)
        return Result(proposals=proposals, indicators=indicators, assumptions=["A-WO2", "A-LG1", "A-LG2"])

    def close_year(self, world, y: int, realised: dict | None = None) -> dict:
        """December of a year planned in January (econ_m native): close the model's year and publish it. Returns the
        indicators of the year."""
        reg = self._register_inputs(world, y)
        self.model.reg_invest = reg                    # read by pipeline.close (not in `realised`: its consumers sum arrays)
        s = self.model.close(self.model.last_plan, realised)
        self.model.reg_invest = None
        self._reserves_at_close(world, y, s)
        if reg:
            Y = float(np.asarray(self.model.last_plan.Y, float).ravel()[0])
            self.replay_invest[y + 1] = {"weights": reg["weights"], "k_share": reg["k_share"], "share": reg["total_crore"] / Y}
        self.states[y] = s
        self.losses = self._ledger_read(world, "", "disasters.capital") or self.losses
        self._apply_losses(y)
        self.pending = None
        return self._publish(world, y)

    def _reserves_at_close(self, world, y: int, s) -> None:
        """A-D42-O08: from `reserves_close_from` (world_adapters.yaml econ, 1959) the year closes on the RBK sheet's reserves (the owner; the
        last sheet econ can read in December, November's): econ's own balance of payments moves them through the year, so they drifted from
        the sheet (7,213 against 6,934 lakh at the end of 1958). The closing state, the published econ.year reserves and the external state
        the next plan starts from all take the sheet's figure, notes by the same step (the currency-board rule, as T-0128's January reset).
        The January reset (T-0128) still runs and takes the December sheet. Before 1959 nothing changes."""
        if y < int(_load_adapters().get("econ", {}).get("reserves_close_from", 9999)):
            return
        try:
            sheet = world.get("~rbk.sheet", self.key)
        except (KeyError, ShadowLeak):
            sheet = None
        if not sheet or not sheet.get("active") or sheet.get("reserves_lakh") is None:
            return
        R = float(sheet["reserves_lakh"]) / 100.0
        shift = R - np.asarray(s["reserves"], float)
        s["reserves"] = np.asarray(s["reserves"], float) + shift
        s["notes"] = np.asarray(s["notes"], float) + shift
        self._apply_one_owner(y + 1, {"R": R})                   # the model's external state (`_ex_last`), which the next year steps from

    def _register_inputs(self, world, y: int) -> dict | None:
        """D16 4.3 (A-IN-10): from `phase5.live_from` the investment register's last twelve months (to November: December's is not yet published when econ_m closes the year)
        give the annual model's next-year weights, K share and amount (`investment.close_inputs`)."""
        from .. import investment as inv, phase567
        from ...econ.production import SECTORS
        if not phase567.live("phase5", y):
            return None
        tr = self._ledger_read(world, "~", "investment.trailing")
        return inv.close_inputs(list((tr or {}).get("months_list") or []), list(SECTORS))

    def _budget_doc(self, y: int) -> dict | None:
        if self.model.core.year != y:
            return None
        b = feeds.budget_document(self.model, y)
        return {
            "year": y,
            "label": b.label,
            "unit": "lakh",
            "revenue": round(b.revenue_total),
            "expenditure": round(b.expenditure_total),
            "heads": {k: round(v) for k, v in b.expenditure.items()},
            "source": "econ engine",
        } | ({"sub_heads": {self._split_cfg()["head"]: sh}} if (sh := self._sub_heads(y, b.expenditure)) else {})

    def _publish(self, world, y: int) -> dict:
        sub_states = {y - 1: self.states[y - 1], y: self.states[y]} if (y - 1) in self.states else {y: self.states[y]}
        df = pipeline.annual(sub_states)
        row = df[df["year"] == y].iloc[0].to_dict()
        econ_year = {k: (float(v) if not pd.isna(v) else None) for k, v in row.items()}
        world.put("econ.year", econ_year, self.key)

        pol_inputs = feeds.politics_inputs(self.states, y)
        world.put("econ.politics_inputs", pol_inputs, self.key)

        budget_doc = self._budget_doc(y)
        world.put("econ.budget", budget_doc, self.key)

        return {
            "econ_gdp_crore": econ_year["gdp_crore"],
            "econ_growth_per_head": pol_inputs["growth"],
        }

    def save(self, folder: Path) -> None:
        """Pickle is not allowed; econ.year etc. are in World state. The replay store (A-EC-G8) keeps what a rebuilt model needs:
        per year the crop ratios (A-EC-G5b) and the demography inputs the year was planned with."""
        years = set(self.crop_ratio) | set(self.replay_labour)
        if years or self.replay_wages or self.replay_ledger or self.replay_debt or self.replay_interest or self.replay_ca or self.replay_invest or self.replay_oo or self.replay_rd or self.replay_ta:
            import json
            folder = Path(folder)
            folder.mkdir(parents=True, exist_ok=True)
            store = {str(y): {"crop_ratio": self.crop_ratio.get(y), "ext_labour": self.replay_labour.get(y), "debt": self.replay_debt.get(y), "interest": self.replay_interest.get(y), "ca": self.replay_ca.get(y), "invest": self.replay_invest.get(y), "oo": self.replay_oo.get(y), "wages": self.replay_wages.get(y)} for y in sorted(years | set(self.replay_wages) | set(self.replay_debt) | set(self.replay_interest) | set(self.replay_ca) | set(self.replay_invest) | set(self.replay_oo))}
            for y, v in self.replay_rd.items():                 # A-RS-9: only years planned with the research link live (saves unchanged otherwise)
                store.setdefault(str(y), {})["rd"] = v
            for y, v in self.replay_ta.items():                 # A-PD-L2: only years planned with production's trend link acting
                store.setdefault(str(y), {})["ta"] = v
            if self.split_cal:
                store["split_cal"] = self.split_cal
            if self.replay_ledger:
                store["ledger"] = sorted(self.replay_ledger.values(), key=lambda e: (e["year"], e["id"]))
            (folder / "replay.json").write_text(json.dumps(store), encoding="utf-8")

    def load(self, folder: Path) -> None:
        """A loaded World rebuilds the econ model by re-running from 1948 (deterministic) at the next January, replaying the store."""
        import json
        self.model = None
        self.states = {}
        self.pending = None
        self.losses = []
        self._applied = set()
        self.crop_ratio = {}
        self.replay_labour = {}
        self._plan_year = None
        self.replay_ledger = {}
        self.replay_debt = {}
        self.replay_interest = {}
        self.replay_wages = {}
        self.split_cal = None
        self.replay_ca = {}
        self.replay_invest = {}
        self.replay_oo = {}
        self.replay_rd = {}
        self.replay_ta = {}
        p = Path(folder) / "crop_ratio.json"
        if p.is_file():                                          # old Worlds: the realised harvests of the years before the load
            self.crop_ratio = {int(y): v for y, v in json.loads(p.read_text(encoding="utf-8")).items()}
        p = Path(folder) / "replay.json"
        if p.is_file():
            for y, v in json.loads(p.read_text(encoding="utf-8")).items():
                if y == "split_cal":
                    self.split_cal = v
                    continue
                if y == "ledger":
                    self.replay_ledger = {e["id"]: e for e in v}
                    continue
                if v.get("ca") is not None:
                    self.replay_ca[int(y)] = v["ca"]
                if v.get("oo") is not None:
                    self.replay_oo[int(y)] = v["oo"]
                if v.get("rd") is not None:
                    self.replay_rd[int(y)] = v["rd"]
                if v.get("ta") is not None:
                    self.replay_ta[int(y)] = v["ta"]
                if v.get("invest") is not None:
                    self.replay_invest[int(y)] = v["invest"]
                if v.get("interest") is not None:
                    self.replay_interest[int(y)] = v["interest"]
                if v.get("wages") is not None:
                    self.replay_wages[int(y)] = v["wages"]
                if v.get("debt") is not None:
                    self.replay_debt[int(y)] = v["debt"]
                if v.get("crop_ratio") is not None:
                    self.crop_ratio[int(y)] = v["crop_ratio"]
                if v.get("ext_labour") is not None:
                    self.replay_labour[int(y)] = v["ext_labour"]
