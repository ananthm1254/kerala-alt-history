"""D43 A1: the taxation engine (sim/design/D43-taxation.md; params/taxation.yaml, levers policy/params/taxation.yaml, kit kits/taxsched.py).

Six taxes as schedules on bases: personal income tax, company tax, agricultural income tax (with the Act 2 of 1959 uplift), sales tax, the basic
land tax and the plantation tax. Off to 1959, shadow from 1960-01 (params/world_modes.yaml). Phase `exo` so that a lever that takes effect in a month
is priced before the government's decisions and budget of that month; every read is of last month's channels (the A-LK-0 pattern).

Each January the year's base is frozen from the last December's households, consumption and plantation records (A-TXE-1). Each month the engine reads
every tax lever; for a tax whose levers differ from the ones last priced it prices the change on that base: modelled yield at the new levers less at the
old, times the tax's compliance (A-TXE-9). While `tax.links.budget` is live that is posted as an `add_to_revenue` row for year + 1 on the government's
ledger rows and the government skips its old readers for the levers named in params/taxation.yaml `owned_levers`; before it is live the rows are only
published (tax.month shadow_rows). Compliance is fitted once, the first month the budget link is live, so that the modelled yields equal the targets
(the old pricing of the revenue heads); it is never refitted. The other links (each `tax.links.<name>.live_from`, 9999 until dated):
  households  the households' direct-tax incidence by class follows tax.year `direct_share_by_class` (read in households.py)
  prices      tax.month publishes `cpi_effect`, the consumption-weighted pass-through of a sales-tax change (the consumer in money is deferred)
  politics    tax.month publishes `burden_change_by_class` x tax.politics.weight (the consumer in politics is deferred)
Outputs: tax.year (yields, payers, incidence by class and decile, calibration), tax.month (rows, changes), indicators tax_*.
"""
from __future__ import annotations

import json
from pathlib import Path

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..kits import taxsched as ts

FILE = paths.SIM / "params" / "taxation.yaml"
LEVER_FILE = paths.SIM / "policy" / "params" / "taxation.yaml"
OLD_LEVERS = ("tax.sales.rate", "tax.agri_income.schedule", "tax.plantation.rs_per_acre")
NAMES = {"pit": "personal income tax", "cit": "company tax", "ait": "agricultural income tax", "st": "sales tax", "lt": "basic land tax", "pt": "plantation tax"}


def cfg() -> dict:
    return yamlcache.load(FILE)


def lever_paths() -> list[str]:
    """Every lever the schedules read: the engine's own (policy/params/taxation.yaml, less the links and the politics weight) and the three old ones."""
    own = [p for p in (yamlcache.load(LEVER_FILE) or {}) if not p.startswith(("tax.links.", "tax.politics."))]
    return list(OLD_LEVERS) + own


def levers(world, label: str) -> dict:
    return {p: world.param(p, label) for p in lever_paths()}


def link_live(world, name: str, label: str) -> bool:
    """`tax.links.<name>.live_from`: below 10000 a year (live from its January), else a month as YYYYMM."""
    try:
        v = float(world.param(f"tax.links.{name}.live_from", label))
    except Exception:                                               # noqa: BLE001  (no params engine: unit tests)
        return False
    if v < 10000:
        return int(label[:4]) >= int(v)
    return int(label[:4]) * 100 + int(label[5:7]) >= int(v)


def owned(c: dict | None = None) -> set:
    return set((c or cfg()).get("owned_levers") or [])


def read(world, label: str, name: str, path: str = "tax.year"):
    """The lagged `path` for a reader whose link `name` is live at `label`, else None."""
    if world is None or not link_live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


class Tax(BaseEngine):
    key = "tax"
    cadence = frozenset({"M"})
    phase = "exo"
    reads = ("~households.month", "~households.c1", "~plantations.farm_income", "~plantations.area", "~econ.budget",
             "~tax.year", "~tax.month")             # its own outputs, lagged, so world.lag holds them for the link readers
    writes = ("tax.year", "tax.month")
    posts = ()

    def __init__(self) -> None:
        self.cfg = cfg()
        self.base: dict | None = None
        self.c0: dict | None = None           # the shadow compliance: fitted once at the first month with targets, for shadow rows before go-live
        self.c: dict | None = None            # compliance by tax, frozen at the first month the budget link is live (A-TXE-9)
        self.live_at: str | None = None
        self.calibration: dict | None = None
        self.priced: dict | None = None       # {lever: value} last priced
        self.total_by_class: list | None = None

    # ------------------------------------------------------------------ helpers
    def _base(self, world, tick) -> dict | None:
        lag = getattr(world, "lag", {})
        return ts.build_base(self.cfg, lag.get("households.month") or {}, lag.get("households.c1") or {},
                             lag.get("plantations.farm_income") or {}, lag.get("plantations.area") or {}, tick.year)

    def _targets(self, world, lv) -> dict | None:
        rev = (getattr(world, "lag", {}).get("econ.budget") or {}).get("revenue")
        gov = world.by_key.get("government")
        gcfg = getattr(gov, "cfg", None)
        if rev is None or not gcfg:
            return None
        return ts.targets(float(rev), lv, gcfg)

    def _class_income(self) -> list[float]:
        b = self.base
        return [b["persons"] * b["class_share"][k] * b["income_head"][k] * 12.0 / 1e5 for k in range(len(self.cfg["classes"]))]

    # ------------------------------------------------------------------ step
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        label = tick.label
        if label < str(self.cfg["shadow_from"]):
            return Result()
        new_year = self.base is None or self.base["year"] != tick.year
        if new_year:
            base = self._base(world, tick)
            if base is None:
                return Result()
            self.base = base
        base = self.base
        lv = levers(world, label)
        mod = ts.model(base, lv, self.cfg)
        tg = self._targets(world, lv)
        live_budget = link_live(world, "budget", label)
        provisional = ts.fit(mod, tg, self.cfg) if tg else {t: 1.0 for t in ts.TAXES}
        if self.priced is None:
            self.priced = dict(lv)                                              # the first month: nothing to price
        first_live = live_budget and self.c is None and tg is not None
        price_first = first_live and float(world.param("tax.links.price_first_month", label) or 0.0) >= 1.0
        if price_first:                                                          # A-TXE-13 (1961 builds C15): fit on the levers priced before this
            provisional = ts.fit(ts.model(base, {**lv, **self.priced}, self.cfg), tg, self.cfg)   # month, so a lever that moves in the link's first
        if first_live:                                                           # A-TXE-9: fitted once, here; no row this month (A-TXE-13: then priced below)
            self.c, self.live_at = dict(provisional), label
            self.calibration = {"label": label, "targets_lakh": {k: round(v, 3) for k, v in tg.items()},
                                "modelled_lakh": {t: round(mod[t]["yield_lakh"], 3) for t in ts.TAXES},
                                "compliance": {t: round(self.c[t], 5) for t in ts.TAXES},
                                "yield_lakh": {t: round(mod[t]["yield_lakh"] * self.c[t], 3) for t in ts.TAXES}}
            if not price_first:
                self.priced = dict(lv)
            else:
                self.calibration["priced_first_month"] = True
        if self.c0 is None and tg:
            self.c0 = dict(provisional)
        c = self.c if self.c is not None else (self.c0 or provisional)
        # price the levers that changed since last month, tax by tax
        rows, changes = [], []
        prev_lv = dict(self.priced)
        if not first_live or price_first:
            for t in ts.TAXES:
                moved = [p for p in lv if ts.depends(t, p) and lv[p] != self.priced.get(p)]
                if not moved:
                    continue
                old = ts.FUNCS[t](base, {**lv, **{p: self.priced[p] for p in moved if p in self.priced}}, self.cfg)
                d = (mod[t]["yield_lakh"] - old["yield_lakh"]) * c[t]
                changes.append({"tax": t, "levers": moved, "change_lakh": round(d, 3)})
                if abs(d) >= 1e-6:
                    rows.append({"id": f"GT-tax-{t}-{label}", "year": tick.year + 1, "kind": "add_to_revenue", "head": ts.HEAD[t], "lakh": round(d, 3),
                                 "title": f"{NAMES[t]}: {', '.join(moved[:3])}", "source": "tax"})
            self.priced = dict(lv)
        posted = []
        if rows and live_budget and self.c is not None:
            gov = world.by_key.get("government")
            if gov is not None and hasattr(gov, "tax_rows"):
                gov.tax_rows.extend(rows)
                posted = [r["id"] for r in rows]
        total_by_class = [sum(c[t] * mod[t]["by_class_lakh"][k] for t in ts.TAXES) for k in range(len(self.cfg["classes"]))]
        cm = {"label": label, "live_budget": live_budget, "rows": [r for r in rows if r["id"] in posted], "shadow_rows": [] if posted else rows,
              "changes": changes}
        if changes and self.total_by_class is not None:
            ci = self._class_income()
            w = float(world.param("tax.politics.weight", label))
            cm["burden_change_by_class"] = [round(w * (total_by_class[k] - self.total_by_class[k]) / ci[k], 6) if ci[k] > 0 else 0.0 for k in range(len(ci))]
            cm["politics_live"] = link_live(world, "politics", label)
            cpi = self._cpi_effect(lv, prev_lv, changes)
            cm["cpi_effect"], cm["prices_live"] = cpi, link_live(world, "prices", label)
        self.total_by_class = total_by_class
        world.put("tax.month", cm, self.key)
        if new_year or changes or first_live or "tax.year" not in getattr(world, "lag", {}):
            world.put("tax.year", self._year_doc(label, lv, mod, c, total_by_class), self.key)
        ind = {f"tax_{t}_lakh": round(mod[t]["yield_lakh"] * c[t], 2) for t in ts.TAXES}
        ind["tax_pit_payers_k"] = round(mod["pit"]["payers"] / 1000.0, 1)
        ind["tax_ait_assessees_k"] = round(mod["ait"]["assessees"] / 1000.0, 2)
        return Result(indicators=ind, assumptions=[f"A-TXE-{i}" for i in range(1, 13)])

    def _cpi_effect(self, lv: dict, prev_lv: dict, changes: list) -> float:
        """A-TXE-10 (weak): full pass-through of a sales-tax rate change to the price index, by consumption weight of each group."""
        if not any(ch["tax"] == "st" for ch in changes):
            return 0.0

        def rates(x):
            gen = float(x["tax.sales.rate"])
            lux = float(x["tax.sales.luxury_rate"])
            return {"general": gen, "luxury": gen if lux < 0 else lux, "food_grain": float(x["tax.sales.food_grain_rate"]), "exempt": 0.0}
        b, groups = self.base, self.cfg["st"]["groups"]
        new, old = rates(lv), rates(prev_lv)
        tot = sum(b["groups"].values()) or 1.0
        eff = sum(lakh / tot * (new[groups.get(g, "exempt")] - old[groups.get(g, "exempt")]) / (1.0 + old[groups.get(g, "exempt")]) for g, lakh in b["groups"].items())
        return round(eff, 6)

    def _year_doc(self, label, lv, mod, c, total_by_class) -> dict:
        b = self.base
        ci = self._class_income()
        direct = [c["pit"] * mod["pit"]["by_class_lakh"][k] + c["ait"] * mod["ait"]["by_class_lakh"][k] + c["lt"] * mod["lt"]["by_class_lakh"][k]
                  for k in range(len(ci))]
        dsum = sum(direct)
        doc = {"label": label, "year": b["year"], "compliance": {t: round(c[t], 5) for t in ts.TAXES}, "frozen": self.c is not None,
               "yield_lakh": {t: round(mod[t]["yield_lakh"] * c[t], 3) for t in ts.TAXES},
               "model_lakh": {t: round(mod[t]["yield_lakh"], 3) for t in ts.TAXES},
               "payers": {"pit": round(mod["pit"]["payers"]), "pit_households": round(mod["pit"]["households"]), "ait_assessees": round(mod["ait"]["assessees"]),
                          "ait_holdings": round(mod["ait"]["holdings"])},
               "incidence_by_class_lakh": {t: [round(c[t] * x, 3) for x in mod[t]["by_class_lakh"]] for t in ts.TAXES},
               "burden_share_of_class_income": [round(total_by_class[k] / ci[k], 5) if ci[k] > 0 else 0.0 for k in range(len(ci))],
               "direct_share_by_class": [x / dsum for x in direct] if dsum > 0 else [0.0] * len(ci),
               "st_rates": mod["st"]["rates"], "st_dealer_share": round(mod["st"]["dealer_share"], 4),
               "ait_company_lakh": round(c["ait"] * mod["ait"]["company_lakh"], 3), "calibration": self.calibration}
        try:
            doc["pit_deciles"] = ts.deciles(b, lv, self.cfg)
        except Exception:                                                  # noqa: BLE001  (a display item: never stops the run)
            doc["pit_deciles"] = None
        return doc

    # ------------------------------------------------------------------ persistence
    def save(self, folder) -> None:
        if self.base is None:
            return
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "tax.json").write_text(json.dumps({"base": self.base, "c": self.c, "c0": self.c0, "live_at": self.live_at, "calibration": self.calibration,
                                                     "priced": self.priced, "total_by_class": self.total_by_class}), encoding="utf-8")

    def load(self, folder) -> None:
        f = Path(folder) / "tax.json"
        if not f.is_file():
            return
        d = json.loads(f.read_text(encoding="utf-8"))
        self.base, self.c, self.live_at, self.calibration = d.get("base"), d.get("c"), d.get("live_at"), d.get("calibration")
        self.c0 = d.get("c0")
        self.priced, self.total_by_class = d.get("priced"), d.get("total_by_class")

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()
