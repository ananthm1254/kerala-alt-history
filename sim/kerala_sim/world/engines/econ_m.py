"""The monthly economy block (T-0045, D2-ledger.md section 6) in the World. Phase `market`.

Until 1951 (shadow) it spreads the annual econ engine's planned year over twelve months (utilisation x Y*/12, incomes and
taxes as shares of the annual flows) and posts the sector incomes and spending; its posts sit in the shadow record and
never reach the ledger. That path is unchanged.

From its v2 month (params/engine_versions.yaml, 1952-01; native, T-0051) it runs by sector:
  - the year's plan is made by the econ_plan engine in the decide phase, so January is posted (F5);
  - wages are beta x value by sector, taxes follow their own bases, government purchases, public wages and transfers follow a
    budget release profile (A-EM3), exports and remittances and the non-rice imports are posted (F4);
  - the utilisation of each sector and month is multiplied by the inputs of the registry (econ_monthly.yaml `inputs:` for
    channels, params/impacts/econ_m.yaml for events, T-0051 item 4), and the multipliers are logged in
    `econ_m.inputs_applied`; with both empty the output equals the unregistered output;
  - the windfall export duty of the month before is deducted from the surplus of the sector it falls on (F6);
  - December closes the year through EconAnnual.close_year() with the sums of the months that were posted (`realised`).
A World loaded inside a year re-plans it (EconAnnual.plan_view, T-0051 item 1)."""
from __future__ import annotations

import numpy as np
import yaml

from ... import paths
from ...econ import monthly
from ...econ.state import COMMODITIES, SECTORS
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache

IMPACTS = paths.SIM / "params" / "impacts" / "econ_m.yaml"
MULTIPLIERS = ("power", "labour_days", "damage", "demand")
BASE_READS = ("~econ.year", "~econ.plan", "~commodities.month", "~rbk_policy.policy", "~phase3.month", "~phase4.month", "~builds.new_land", "~money.month", "~development.flows",
              "~abroad.month", "~prod.year",
              "plantations.output", "drivers.month")   # D42 O10: declared (read at econ_m.py:324, :370; both owners run earlier). D35 A-K2-11: K2's month for the remittance link (lag store; read only while abroad.links.remittance is live); ~prod.year: D20 (a) (prod.live.index_to_econ_m)


def load_impacts(path=None) -> dict:
    p = path or IMPACTS
    return (yamlcache.load(p) if p.is_file() else None) or {}


def eco_crops() -> tuple:
    """The rice seasons of economy_m.CROPS (virippu, mundakan, puncha)."""
    from ...monthly import economy_m as eco
    return tuple(eco.CROPS)


def _baseline_month(crop: str, m: int, base: dict) -> float:
    """T-0053 review round 2 (A-AG-v2-10): the baseline value (Rs lakh) of crop `crop` in month m, from agriculture.value_base: a rice
    season's value spread over its harvest months, the cashew and coconut annual values spread the way agriculture spreads them."""
    from ...monthly import economy_m as eco
    from ..kits import crops as ck
    if crop == "rice":
        for season, c in eco.CROPS.items():
            if m in c["harvest"]:
                return float(base[f"rice_{season}"]) / len(c["harvest"])
        return 0.0
    if crop == "cashew":
        months = ck.params()["crops"]["cashew"]["harvest"]
        return float(base["cashew"]) / len(months) if m in months else 0.0
    if crop == "coconut":
        return float(base["coconut"]) / 12.0
    return 0.0


class EconMonthly(BaseEngine):
    key = "econ_m"
    cadence = frozenset({"M"})
    phase = "market"
    reads = BASE_READS
    writes = ("econ_m.month", "econ_m.sector_month", "econ_m.inputs_applied", "econ_m.exports")
    posts = ("wage:", "tax:", "gov_purchase:", "transfer:", "services:", "export", "import")

    def __init__(self, inputs: list | None = None, impacts: dict | None = None, cfg: dict | None = None) -> None:
        self._year: int | None = None
        self._months: list = []
        self._cfg: dict | None = cfg
        self._posted: set[int] = set()
        self._flows: dict | None = None
        self._season = None
        self._release = None
        self._ev_mult: dict[str, np.ndarray] = {}
        self._ev_log: list[dict] = []
        self._inputs_arg, self._impacts_arg = inputs, impacts
        self.inputs: list[dict] = []
        self.impacts: dict = {}
        self.sector_map: dict = {}
        self._load_registry()

    # ---- the registry
    def _config(self) -> dict:
        if self._cfg is None:
            self._cfg = monthly.load()
        return self._cfg

    def _load_registry(self) -> None:
        cfg = self._config()
        self.inputs = list(self._inputs_arg if self._inputs_arg is not None else (cfg.get("inputs") or []))
        imp = dict(self._impacts_arg if self._impacts_arg is not None else load_impacts())
        self.sector_map = dict(imp.pop("sector_map", {}) or {})
        self.impacts = imp
        self.handles = tuple(self.impacts)
        self.reads = BASE_READS + tuple(("~" if i.get("lag") else "") + i["channel"] for i in self.inputs)
        if any(i.get("form") == "output_from" for i in self.inputs):      # the A02 index baseline (A-AG-v2-10), read the same month
            self.reads = self.reads + ("agriculture.value_base",)

    def _new_mult(self) -> dict[str, np.ndarray]:
        return {k: np.ones(len(SECTORS)) for k in MULTIPLIERS}

    # ---- the plan
    def _plan(self, world, y: int):
        """The year's plan as econ publishes it (econ.plan, T-0048 item 9): the Plan and the model parameters it needs."""
        try:
            view = world.get("~econ.plan", self.key)   # lagged: the plan of January is read from February
        except KeyError:
            return None, None
        if view is None or view.year != y:
            return None, None
        return view, view.plan

    # ---- the step
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if world.v2(self.key, tick.label):
            return self._step_v2(world, tick)
        return self._step_legacy(world, tick)

    def _step_legacy(self, world, tick: Tick) -> Result:
        model, plan = self._plan(world, tick.year)
        if plan is None and tick.month > 1:
            # a World loaded inside the year has no plan: re-plan it by the call January makes (T-0051 item 1). January
            # itself waits for econ's own step, which runs after this engine in that month.
            view = world.by_key["econ"].plan_view(world, tick.year, replan=True)
            if view is not None:
                model, plan = view, view.plan
        if plan is None:
            world.put("econ_m.month", {"label": tick.label, "active": False}, self.key)
            return Result()
        if self._year != tick.year:
            if self._cfg is None:
                self._cfg = monthly.load()
            mult = self._cfg.get("multipliers") or {}
            self._months = monthly.run_year(plan, model, profiles=monthly.profiles_from(self._cfg), mult=mult)
            self._year = tick.year
        mo = self._months[tick.month - 1]
        posts = monthly.posts_for(mo)
        world.put("econ_m.month", {
            "label": tick.label,
            "active": True,
            "output_value_crore": float(mo["output_value"][0]),
            "utilisation": [round(float(u), 6) for u in mo["utilisation"]],
        }, self.key)
        indicators = {
            "econ_m_output_value_lakh": round(float(mo["output_value"][0]) * monthly.LAKH_PER_CRORE, 1),
            "econ_m_wage_lakh": round(float(mo["wage"][0]) * monthly.LAKH_PER_CRORE, 1),
        }
        if tick.month == 12 and world.mode_of(self.key, tick.year) == "native":
            realised = monthly.year_totals(self._months)
            indicators.update(world.by_key["econ"].close_year(world, tick.year, realised))
        return Result(indicators=indicators, posts=posts, assumptions=["A-EM2"])

    # ---- the v2 (native) path
    def _employment(self, view) -> np.ndarray:
        """Workers by sector in the year's plan, persons (draw 0). core.L is in thousand."""
        return np.asarray(view.plan.core.L, float)[0] * 1000.0

    def _channel_multipliers(self, world) -> tuple[dict, dict]:
        mult, applied = self._new_mult(), {}
        for inp in self.inputs:
            if inp.get("form") == "output_from":          # the A02 form is read by _output_overrides, not as a multiplier
                continue
            if getattr(self, "_p3_drop", None) and str(inp.get("name", "")).startswith("io_") and set(inp.get("sectors") or []) <= self._p3_drop:
                continue                                  # A-EC-P3-3 (T-0109): the explicit input-output links replace the hand-set io multipliers
            path = ("~" if inp.get("lag") else "") + inp["channel"]
            try:
                value = world.get(path, self.key)
            except KeyError:
                continue
            form = monthly.FORMS[inp.get("form", "identity")]
            factor = form(value, inp.get("params") or {}, None)
            sectors = inp.get("sectors") or "all"
            sectors = list(SECTORS) if sectors == "all" else sectors
            for s in sectors:
                mult[inp["multiplier"]][SECTORS.index(s)] *= factor
            applied[inp["name"]] = {s: round(factor, 6) for s in sectors}
        return mult, applied

    def _output_overrides(self, world, view, plan_value, m: int, extra_value: dict | None = None) -> tuple[dict, dict]:
        """T-0053 item 5 (A02, the output_from form), an index (review round 2, A-AG-v2-10 and -11). For each crop sector:
            r = 1 + farm_share x (V_season / V0_season - 1)
        V_season is agriculture's harvested value over the months of the season so far; V0_season the same months at the handover baseline
        (canon's 1951 season values at the same prices, agriculture.value_base). farm_share is the crop's share of the sector: V0 (annual)
        over the plan's 1952 value of the sector (A-AG-v2-11, weak; NEEDS-DATA: the farm-gate share from the input-output weights). The
        month output is the plan's month output x r, so the sector's level is the plan's, moved only by the farm's change from the baseline.
        A crop sector's season is the run of months with a harvest value; the ratio updates at each harvest month and holds after the season."""
        if not hasattr(self, "_acc"):
            self._acc = {}            # sector index -> [agriculture crore, baseline crore] over the open season
            self._inh = {}            # sector index -> inside a season
            self._r = {}              # sector index -> r
        if getattr(self, "_share", None) is None:
            try:
                base = world.get("agriculture.value_base", self.key)
            except KeyError:
                return {}, {}
            plan_annual = (view.plan.core.P * view.plan.core.Y)[0] * monthly.LAKH_PER_CRORE          # lakh by sector
            v0 = {"rice_food": sum(base[f"rice_{s}"] for s in eco_crops()), "cashew": base["cashew"], "coconut_coir": base["coconut"]}
            self._share = {}
            for sec, v in v0.items():
                j = SECTORS.index(sec)
                self._share[j] = min(1.0, float(v) / max(float(plan_annual[j]), 1e-300))
        overrides, applied = {}, {}
        base = world.get("agriculture.value_base", self.key) if self._share else {}
        yr = world.tick.year if getattr(world, "tick", None) is not None else 0      # A-EM-X1: from override_net_extra_from (1959) an override is built
        netted = bool(extra_value) and yr >= int(self._config().get("override_net_extra_from", 9999))
        if netted:   # on the plan's own output: the firms' and colony extra
            plan_value = [float(v) - float(extra_value.get(j, 0.0)) for j, v in enumerate(plan_value)]   # is added after it by sector_month (it was counted twice)
        for inp in self.inputs:
            if inp.get("form") != "output_from":
                continue
            try:
                value = world.get(inp["channel"], self.key)
            except KeyError:
                continue
            if inp.get("mode") == "index":              # T-0060 (P01): the channel is {sector: ratio}, the price-induced quantity index
                for sector, r in (value or {}).items():
                    j = SECTORS.index(sector)
                    pl = getattr(self, "_pl_now", None)
                    if pl is not None and sector == (self._config().get("physical_lead") or {}).get("sector"):
                        r = float(r) * pl["I_vol"]                     # T-0122 (A-PH-1): the physical lead on the price-induced index
                        applied.setdefault("physical_lead", {})[sector] = round(pl["I_vol"], 6)
                    overrides[j] = float(plan_value[j]) * float(r)
                    applied.setdefault(inp["name"], {})[sector] = round(float(r), 6)
                continue
            for crop, sector in inp["crops"].items():
                j = SECTORS.index(sector)
                ag = float((value or {}).get(crop, 0.0)) / monthly.LAKH_PER_CRORE          # crore, this month
                exp = _baseline_month(crop, m, base) / monthly.LAKH_PER_CRORE                 # crore, the baseline of the same month
                acc = self._acc.setdefault(j, [0.0, 0.0])
                if ag > 0.0:
                    acc[0] += ag
                    acc[1] += exp
                    if acc[1] > 0.0:
                        self._r[j] = 1.0 + self._share[j] * (acc[0] / acc[1] - 1.0)
                    self._inh[j] = True
                elif self._inh.get(j):
                    self._acc[j] = [0.0, 0.0]
                    self._inh[j] = False
                r = self._r.get(j, 1.0)
                pv = float(plan_value[j])
                overrides[j] = pv * r
                applied.setdefault(inp["name"], {})[sector] = round(r, 6)
        from . import fisheries as _fh                      # D39 (FH01, A-FH-10): the fisheries sector = plan x fisheries.index while fisheries.links.econ_output is live
        _fi = _fh.read(world, world.tick.label if world.tick is not None else "1947-01", "econ_output", "fisheries.index")
        if _fi:
            j = SECTORS.index("fisheries")
            overrides[j] = float(plan_value[j]) * float(_fi["fisheries"])
            applied.setdefault("fisheries_index", {})["fisheries"] = round(float(_fi["fisheries"]), 6)
        if world.tick is not None:                         # D20 (a), A-PD-L1: a live sector = plan x production's technique index (world/prod_live.py)
            from .. import prod_live as _pl
            for sector, r in _pl.index_factors(world, world.tick.year).items():
                j = SECTORS.index(sector)       # on the plan's own output: another override (cashew's crop index) is kept and scaled; the firms'
                own = overrides.get(j, float(plan_value[j]) - (0.0 if netted else float((extra_value or {}).get(j, 0.0))))   # extra output is added after, by sector_month
                overrides[j] = float(own) * float(r)
                applied.setdefault("prod_index", {})[sector] = round(float(r), 6)
        return overrides, applied

    def save(self, folder) -> None:
        """T-0053 review: the index state (the open seasons, r and the farm shares) persists, so a resumed run matches a continuous one."""
        import json
        from pathlib import Path
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {"acc": {str(j): v for j, v in getattr(self, "_acc", {}).items()},
                "inh": {str(j): bool(v) for j, v in getattr(self, "_inh", {}).items()},
                "r": {str(j): v for j, v in getattr(self, "_r", {}).items()},
                "share": {str(j): v for j, v in (getattr(self, "_share", None) or {}).items()}}
        if getattr(self, "_pl", None):                    # T-0122: the physical lead's reference (the switch year's plan volume, the same-month tonnes)
            data["pl"] = self._pl
        (folder / "ratio.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder) -> None:
        import json
        from pathlib import Path
        p = Path(folder) / "ratio.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self._acc = {int(j): list(v) for j, v in d["acc"].items()}
            self._inh = {int(j): bool(v) for j, v in d["inh"].items()}
            self._r = {int(j): float(v) for j, v in d["r"].items()}
            self._share = {int(j): float(v) for j, v in d["share"].items()} if d.get("share") else None
            self._pl = d.get("pl")

    def _duty_by_sector(self, world, view) -> dict[str, float]:
        try:
            cm = world.get("~commodities.month", self.key)
        except KeyError:
            return {}
        out: dict[str, float] = {}
        for c, amt in ((cm or {}).get("duty_lakh") or {}).items():
            if c in COMMODITIES:
                s = SECTORS[int(view.ecal.sector[COMMODITIES.index(c)])]
                out[s] = out.get(s, 0.0) + float(amt)
        return out

    PRICE_SERIES = {"rubber": "rubber", "tea": "tea", "coffee": "coffee", "pepper": "pepper", "coconut_oil": "coconut_oil"}
    VOLUME_CROPS = ("rubber", "tea", "coffee")                  # plantations.output tonnes

    def _physical_lead(self, world, tick: Tick, view) -> dict | None:
        """D16 phase 6C (T-0122, A-PH-1..3): from `physical_lead.from` the plantation crops' share of the sector follows their physical tonnes, not the plan's
        capital: volume = the switch year's plan volume x tonnes now / tonnes in the same month of the switch year (rubber, tea, coffee: the vintage engine's
        no-response tonnes, so maturing trees count when they bear; pepper and cardamom: the 1956 base plus the new land's tonnes, builds.new_land).
        The rest of the sector keeps the plan. Returns {"I_vol": the sector's factor on the plan, "ratio": {crop: its own factor}} or None."""
        pl_cfg = self._config().get("physical_lead") or {}
        if not pl_cfg or tick.year < int(pl_cfg.get("from", 9999)):
            return None
        sec = pl_cfg["sector"]
        j = SECTORS.index(sec)
        st = getattr(self, "_pl", None) or {}
        if "y0" not in st:
            st = {"from": tick.year, "y0": float(view.plan.core.Y[0][j]), "qref": {}}
        self._pl = st
        yt = float(view.plan.core.Y[0][j])
        yr = st["y0"] / yt if yt > 0 else 1.0
        import yaml as _y
        ext = _y.safe_load((paths.SIM / "params" / "econ_external.yaml").read_text(encoding="utf-8"))
        rows = {**(ext.get("commodities") or {}), **(ext.get("extra_commodities") or {})}
        try:
            out = world.get("plantations.output", self.key)
        except KeyError:
            out = None
        try:
            nl = world.get("~builds.new_land", self.key) or {}
        except KeyError:
            nl = {}
        base = pl_cfg.get("base_tonnes") or {}
        ratio, wsum, acc = {}, 0.0, 0.0
        for crop in pl_cfg["crops"]:
            w = float(rows[crop]["sector_share"]) if crop in rows and rows[crop].get("sector") == sec else 0.0
            if w <= 0:
                continue
            if crop in base:                                             # pepper, cardamom: base + new land (yearly rates; no season)
                q = float(base[crop]) + float((nl.get("tonnes_year") or {}).get(crop, 0.0))
                qref = float(base[crop])
            elif out is not None and crop in out.get("base_tonnes", {}):  # vintage crops: the same calendar month of the switch year
                q = float(out["base_tonnes"][crop])
                key = f"{crop}|{tick.month:02d}"
                if key not in st["qref"] and tick.year == int(st["from"]):
                    st["qref"][key] = q
                qref = float(st["qref"].get(key, q))
            else:
                continue
            ratio[crop] = yr * (q / qref if qref > 0 else 1.0)
            wsum += w
            acc += w * ratio[crop]
        if wsum <= 0:
            return None
        return {"I_vol": (1.0 - wsum) + acc, "ratio": ratio, "yr": yr, "weights_sum": wsum}

    def _export_factor(self, world, tick: Tick):
        """A-TR-1 (T-0105 step 1): from `trade_by_commodity_from` (1956) each export line is the plan's value times the month's price against the
        plan's year price (the mean of the year's monthly world-price series, which the annual plan carries) and, for the plantation crops, the crop's
        tonnes over its no-response tonnes divided by the sector index the sector value already carries (so a crop is not counted twice).
        Lines with no series or no engine volume keep factor 1. Returns ((C,) factors, detail) or (None, None)."""
        cfg = self._config()
        if tick.year < int(cfg.get("trade_by_commodity_from", 9999)):
            return None, None
        from .. import drivers
        if getattr(self, "_pref_year", None) != tick.year:
            self._pref_year = tick.year
            self._pref = {}
            for lbl in (f"{tick.year}-{m:02d}" for m in range(1, 13)):
                for g, name in self.PRICE_SERIES.items():
                    self._pref.setdefault(g, []).append(float(drivers.month(lbl)["prices"][name]))
        prices = world.get("drivers.month", self.key)["prices"]
        try:                                                  # A-RB-2: a devaluation raises the rupee price of what is sold abroad (and to India: the peg is against the rupee)
            peg = float((world.get("~rbk_policy.policy", self.key) or {}).get("peg_rate", 1.0))
        except KeyError:
            peg = 1.0
        f = np.ones(len(COMMODITIES))
        detail = {}
        try:
            out = world.get("plantations.output", self.key)
            index = float(world.get("plantations.index", self.key).get("plantations", 1.0))
        except KeyError:
            out, index = None, 1.0
        for i, g in enumerate(COMMODITIES):
            pf = vf = 1.0
            if g in self.PRICE_SERIES:
                pf = float(prices[self.PRICE_SERIES[g]]) / (sum(self._pref[g]) / 12.0)
            if out is not None and g in self.VOLUME_CROPS and float(out["base_tonnes"][g]) > 0:
                vf = float(out["tonnes"][g]) / float(out["base_tonnes"][g]) / max(index, 1e-9)
            pl = getattr(self, "_pl_now", None)
            if pl is not None and g in pl["ratio"]:                # T-0122 (A-PH-2): the crop's own physical factor over the sector's, which the sector value carries
                vf *= pl["ratio"][g] / max(pl["I_vol"], 1e-9)
            f[i] = pf * vf * peg
            detail[g] = {"price_factor": round(pf, 6), "volume_factor": round(vf, 6)}
            view = getattr(self, "_view_now", None)           # set by _step_v2 (so a test can replace _export_factor(world, tick))
            if view is not None:                              # T-0112 C3 (A-TR-6..8): the Suez closure's freight and receipts delay on the goods sold to Europe
                from ..kits import suez
                if suez.active(tick.label) and g in suez.cfg()["goods"]:
                    from ...econ import external
                    from ...econ.state import PARTNERS
                    sf, sd = suez.factor(tick.label, g, suez.europe_share(external.partners_for(view.ecal, tick.year)[i], PARTNERS))
                    f[i] *= sf
                    detail[g]["suez_factor"] = round(sf, 6)
                    detail[g]["suez"] = sd
            if out is not None and g in self.VOLUME_CROPS:
                detail[g]["tonnes"] = round(float(out["tonnes"][g]), 3)
        return f, detail

    # the destinations of a works' exports onto the four partners (A-IN5, weak): the West is the rest of the world, Asia and Africa is Ceylon, the Gulf and the rest of the world
    GOOD_LINE = {"traditional_mfg": "traditional_mfg"}          # every other named good (tyres, cloth) is part of the manufactures line
    DEST_PARTNERS = {"west": (0.0, 0.0, 0.0, 1.0), "india": (1.0, 0.0, 0.0, 0.0), "asia_africa": (0.0, 0.2, 0.2, 0.6)}

    def _works_exports(self, world, tick: Tick, xf, xdetail):
        """T-0125 step 2 (G2, A-IN1-A-IN5): the new works' exports of last month (development.flows) as an addition to the manufactures line, by partner
        (Rs crore, (C, P)), and the rubber they use kept at home: the rubber line's volume factor falls by the tonnes used over the month's exportable
        tonnes (rubber output x the export share 0.95 of A-EC-G6b). Returns None when there is nothing, so the earlier months are unchanged."""
        self._works_by_good = {}
        if xf is None:
            return None
        try:
            fl = world.get("~development.flows", self.key) or {}
        except KeyError:
            return None
        if not fl:
            return None
        from ...econ.state import PARTNERS
        add = np.zeros((len(COMMODITIES), len(PARTNERS)))
        i_man = COMMODITIES.index("manufactures")
        by_good: dict = {}
        for good, dests in (fl.get("exports") or {}).items():
            for dest, lakh in dests.items():
                row = np.array(self.DEST_PARTNERS[dest]) * float(lakh) / monthly.LAKH_PER_CRORE
                add[COMMODITIES.index(self.GOOD_LINE.get(good, "manufactures"))] += row
                by_good[good] = by_good.get(good, np.zeros(len(PARTNERS))) + row
        kept = float(fl.get("rubber_t", 0.0))
        if kept > 0.0:
            try:
                tonnes = float(world.get("plantations.output", self.key)["tonnes"]["rubber"])
            except KeyError:
                tonnes = 0.0
            exportable = tonnes * 0.95
            share = min(1.0, kept / exportable) if exportable > 0 else 0.0
            xf[COMMODITIES.index("rubber")] *= (1.0 - share)
            xdetail["rubber"]["kept_home_t"] = round(min(kept, exportable), 3)
            xdetail["rubber"]["kept_home_share"] = round(share, 6)
        self._works_by_good = {g: v * monthly.LAKH_PER_CRORE for g, v in by_good.items()}
        return add if add.any() else None

    def _step_v2(self, world, tick: Tick) -> Result:
        y, m = tick.year, tick.month
        view = world.by_key["econ"].plan_view(world, y, replan=True)
        if view is None:
            world.put("econ_m.month", {"label": tick.label, "active": False}, self.key)
            return Result()
        plan = view.plan
        if self._year != y:
            cfg = self._config()
            self._year, self._months, self._posted = y, [None] * 12, set()
            self._flows = monthly.annual_flows(plan, view)
            self._season = monthly.profiles_v2(cfg)
            self._release = monthly.release_weights(cfg)
        from .. import phase34
        p34 = phase34.cfg()
        live = phase34.live(y)
        self._p3_drop = set(p34["phase3"]["nontraded"]) if (live and p34["phase3"].get("drop_io_multipliers")) else None
        mult, applied = self._channel_multipliers(world)
        extra_value, wage_factor = None, None
        if live:                                          # T-0109: last month's demand index (phase 3) and wage and job factors (phase 4)
            try:
                for s, mj in (world.get("~phase3.month", self.key).get("mult") or {}).items():
                    mult["demand"][SECTORS.index(s)] *= float(mj)
                    applied.setdefault("phase3_demand", {})[s] = round(float(mj), 6)
            except KeyError:
                pass
            try:
                p4 = world.get("~phase4.month", self.key)
                wage_factor = np.array([float((p4.get("wage_factor") or {}).get(s, 1.0)) for s in SECTORS])
                extra_value = {SECTORS.index(s): float(v) / monthly.LAKH_PER_CRORE for s, v in (p4.get("extra_lakh") or {}).items() if v}
            except KeyError:
                pass
        for k, arr in self._ev_mult.items():
            mult[k] = mult[k] * arr
        events = list(self._ev_log)
        self._ev_mult, self._ev_log = {}, []
        for log in events:
            applied.setdefault(log["kind"], {})[log["sector"]] = round(log["factor"], 6)
        rice_lakh = sum(float(p["amount_lakh"]) for p in getattr(world, "month_record", {}).get("posts", [])
                        if p.get("kind") == "import" and p.get("engine") == "agriculture")
        self._view_now = view
        self._pl_now = self._physical_lead(world, tick, view)
        pl_cfg = self._config().get("physical_lead") or {}
        if pl_cfg and tick.year >= int(pl_cfg.get("from", 9999)):   # T-0122 (A-NL-7): the colony plots' food crops, output the plan does not hold
            try:
                nl = world.get("~builds.new_land", self.key) or {}
            except KeyError:
                nl = {}
            if nl.get("tonnes_year"):
                from ..kits import new_land as nlk
                try:
                    cpi = float(world.get("~money.month", self.key)["cpi_kerala"])
                except (KeyError, TypeError):
                    cpi = None
                v = nlk.food_value_lakh_month(nl["tonnes_year"], cpi) / monthly.LAKH_PER_CRORE
                if v > 0:
                    extra_value = dict(extra_value or {})
                    j = SECTORS.index(pl_cfg["colony_food_to"])
                    extra_value[j] = extra_value.get(j, 0.0) + v
                    applied.setdefault("new_land_food", {})[pl_cfg["colony_food_to"]] = round(v * monthly.LAKH_PER_CRORE, 4)
        xf, xdetail = self._export_factor(world, tick)
        extra_x = self._works_exports(world, tick, xf, xdetail)
        base = monthly.sector_month(plan, view, m, self._season, mult, self._release, rice_lakh, self._flows, export_factor=xf, extra_value=extra_value, extra_export=extra_x)
        overrides, out_applied = self._output_overrides(world, view, base["value"][0], m, extra_value)
        applied.update(out_applied)
        mo = monthly.sector_month(plan, view, m, self._season, mult, self._release, rice_lakh, self._flows, overrides=overrides, export_factor=xf, extra_value=extra_value, wage_factor=wage_factor, extra_export=extra_x)
        if "export_by_cp" in mo:
            from ...econ.state import PARTNERS
            lines = {}
            for c, g in enumerate(COMMODITIES):
                lines[g] = {"lakh": round(float(mo["export_by_commodity"][0][c]) * monthly.LAKH_PER_CRORE, 4),
                            "by_partner": {p: round(float(mo["export_by_cp"][0][c][k]) * monthly.LAKH_PER_CRORE, 4) for k, p in enumerate(PARTNERS)}, **xdetail[g]}
            world.put("econ_m.exports", {"label": tick.label, "total_lakh": round(float(mo["export"][0]) * monthly.LAKH_PER_CRORE, 4), "lines": lines}, self.key)
        self._months[m - 1] = mo
        self._posted.add(m - 1)
        posts = monthly.sector_posts(mo)
        from . import abroad as _ab                         # D35 (A-K2-11): the remittance post = K2's month while abroad.links.remittance is live
        _am = _ab.read(world, tick.label, "remittance", "abroad.month")
        if _am:
            posts = [p for p in posts if p["kind"] != "transfer:remittance"] + [{"kind": "transfer:remittance", "frm": "row", "to": "hh", "amount_lakh": float(_am["remittance_lakh"])}]
        duty = self._duty_by_sector(world, view)
        sector_month = {}
        for j, s in enumerate(SECTORS):
            val = float(mo["value"][0][j]) * monthly.LAKH_PER_CRORE
            wage = float(mo["wage_s"][0][j]) * monthly.LAKH_PER_CRORE
            sector_month[s] = {
                "utilisation": round(float(mo["utilisation"][j]), 6), "value_lakh": round(val, 3),
                "demand": round(float(mult["demand"][j]), 6),            # T-0056: the demand multiplier (money's non-tradable prices read it)
                "wage_lakh": round(wage, 3),
                "export_lakh": round(float(mo["export_by_sector"][0][j]) * monthly.LAKH_PER_CRORE, 3),
                "export_duty_lakh": round(duty.get(s, 0.0), 3),
                "surplus_lakh": round(val - wage - duty.get(s, 0.0), 3)}
        world.put("econ_m.sector_month", {"label": tick.label, "sectors": sector_month}, self.key)
        world.put("econ_m.inputs_applied", {"label": tick.label, "applied": applied, "events": [e["id"] for e in events]}, self.key)
        world.put("econ_m.month", {
            "label": tick.label,
            "active": True,
            "output_value_crore": float(mo["output_value"][0]),
            "utilisation": [round(float(u), 6) for u in mo["utilisation"]],
            "import_other_plan_lakh": float(mo["import_other"][0]) * monthly.LAKH_PER_CRORE,
        }, self.key)
        indicators = {
            "econ_m_output_value_lakh": round(float(mo["output_value"][0]) * monthly.LAKH_PER_CRORE, 1),
            "econ_m_wage_lakh": round(float(mo["wage"][0]) * monthly.LAKH_PER_CRORE, 1),
        }
        if m == 12 and world.mode_of(self.key, y) == "native":
            posted = [self._months[i] for i in sorted(self._posted)]
            realised = monthly.year_totals(posted)
            indicators.update(world.by_key["econ"].close_year(world, y, realised))
        if "export_by_cp" in mo:                           # T-0112: the exports indicator, from the 1956 trade lines (A-TR-1): the month's total, to the rest of the world, and by good to it
            from ...econ.state import PARTNERS
            k_row = PARTNERS.index("rest_of_world")
            indicators["export_total_lakh"] = round(float(mo["export"][0]) * monthly.LAKH_PER_CRORE, 2)
            indicators["export_row_lakh"] = round(float(mo["export_by_cp"][0][:, k_row].sum()) * monthly.LAKH_PER_CRORE, 2)
            for c, g in enumerate(COMMODITIES):
                indicators[f"export_row_{g}_lakh"] = round(float(mo["export_by_cp"][0][c][k_row]) * monthly.LAKH_PER_CRORE, 3)
            for g, v in (getattr(self, "_works_by_good", None) or {}).items():      # T-0125: the part of the manufactures line that is a named good of the new works (A-IN5)
                if g in COMMODITIES:
                    continue
                indicators[f"export_row_{g}_lakh"] = round(float(v[k_row]), 3)
        return Result(indicators=indicators, posts=posts, assumptions=["A-EM2b", "A-EM3"])

    # ---- the event inputs
    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        spec = self.impacts.get(event.get("kind"))
        if not spec:
            return Result()
        mult = spec["multiplier"]
        label = event.get(spec["sectors_from"]) if spec.get("sectors_from") else None
        sector = self.sector_map.get(label) if label is not None else None
        sectors = [sector] if sector else (list(SECTORS) if spec.get("sectors") == "all" else list(spec.get("sectors") or []))
        if not sectors:
            self._ev_log.append({"kind": event["kind"], "id": event["id"], "sector": f"unmapped:{label}", "factor": 1.0})
            return Result()
        try:
            emp = self._employment(world.by_key["econ"].plan_view(world, tick.year))
        except (KeyError, AttributeError):
            emp = None
        form = monthly.EVENT_FORMS[spec["form"]]
        arr = self._ev_mult.setdefault(mult, np.ones(len(SECTORS)))
        for s in sectors:
            j = SECTORS.index(s)
            factor = form(event, spec.get("params") or {}, float(emp[j]) if emp is not None else 0.0, total_employment=float(emp.sum()) if emp is not None else 0.0)
            arr[j] *= factor
            self._ev_log.append({"kind": event["kind"], "id": event["id"], "sector": s, "factor": factor})
        return Result()

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put("econ_m.month", {"label": tick.label, "active": False}, self.key)
        return Result()
