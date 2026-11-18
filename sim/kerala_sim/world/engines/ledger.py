from __future__ import annotations

import json
from pathlib import Path
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..ledger import Ledger, audit_read, check_totals, load_leg_spec, load_owners, rebase_posts, deposit_gaps, square_deposit_posts
from kerala_sim import yamlcache


OPENING = paths.SIM / "params" / "ledger_opening.yaml"
# I-5 and I-6 raise from the month `World.v2("ledger", label)` turns true: the `ledger` row of params/engine_versions.yaml (T-0056 item 7;
# it was the constant STRICT_FROM = "1952-01" in T-0052).
OWNER_TOL = 0.05        # Rs lakh: smaller differences between the ledger and a stock's owner are rounding


def _get(world, path: str):
    try:
        return audit_read(world, path)
    except KeyError:
        return None


def _econ_year(world):
    return _get(world, "econ.year")


def _getter_values(world, name: str):
    """The owner's (or another engine's) figure for a stock, Rs lakh (tonnes for rice); None if it has none now."""
    if name == "money_reserves":
        sheet = _get(world, "rbk.sheet")                      # T-0056: from the v2 month the RBK sheet owns the reserves
        if sheet and sheet.get("active"):
            return float(sheet["reserves_lakh"])
    if name in ("money_notes", "money_reserves"):
        mo = _get(world, "money.month")
        key = "rbk_notes_crore" if name == "money_notes" else "rbk_reserves_crore"
        return None if mo is None or key not in mo else float(mo[key]) * 100.0
    if name == "econ_debt_dom":
        ey = _econ_year(world)
        if not ey or ey.get("debt_gdp_pct") is None or ey.get("gdp_crore") is None:
            return None
        return float(ey["debt_gdp_pct"]) / 100.0 * float(ey["gdp_crore"]) * 100.0
    if name == "econ_reserves":
        ey = _econ_year(world)
        return None if not ey or ey.get("reserves") is None else float(ey["reserves"]) * 100.0
    if name == "development_loans":
        dev = world.by_key.get("development")
        st = getattr(dev, "state", None)
        return None if not st else sum(float(l.get("outstanding", 0.0)) for l in st.get("loans", []))
    if name == "development_accounts":
        dev = world.by_key.get("development")
        st = getattr(dev, "state", None)
        return None if not st else {a: float(v) for a, v in st.get("accounts", {}).items()}
    if name == "commodities_fund":
        mo = _get(world, "commodities.month")
        return None if mo is None or mo.get("fund_total_lakh") is None else float(mo["fund_total_lakh"])
    if name == "agriculture_rice":
        food = _get(world, "agriculture.food")
        return None if food is None or food.get("stock_t") is None else float(food["stock_t"])
    raise KeyError(f"unknown stock getter {name!r}")


class LedgerEngine(BaseEngine):
    """Monthly stock-flow ledger engine (phase 'close').
    Reads world.month_record['posts'], posts physical accounts, checks invariants,
    and publishes ledger state and indicators.
    """

    key = "ledger"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("rbk",)                 # T-0056: the RBK sheet reads the month's reserves before the ledger closes it
    reads = ("agriculture.food", "~econ_m.sector_month", "~econ_m.inputs_applied")
    writes = ("ledger.month", "ledger.balances")
    posts = ("rebase:money_stock", "rebase:deposit_accounts")

    def __init__(self) -> None:
        self.ledger: Ledger | None = None
        self.opening_note = ""
        self.leg_spec: dict | None = None
        self.owners: dict | None = None

    def _specs(self) -> None:
        if self.leg_spec is None:
            self.leg_spec = load_leg_spec()
        if self.owners is None:
            self.owners = load_owners()
        if self.ledger is not None and not self.ledger.has_legs():
            self.ledger.set_legs(self.leg_spec)

    def _econ_m_inputs(self, world, year: int) -> dict:
        """The registry inputs econ_m applied this month (T-0051 item 4), for the month's record. Empty in shadow years: a
        native engine never reads a shadow engine's values."""
        if world.mode_of("econ_m", year) == "shadow":
            return {}
        try:
            got = world.get("~econ_m.inputs_applied", self.key)
        except KeyError:
            return {}
        return {"label": got.get("label"), "applied": got.get("applied", {}), "events": got.get("events", [])}

    def owner_conflicts(self, world) -> dict:
        """T-0052 item 5: each stock against its owner (the ledger must equal it) and against other engines that hold
        their own figure (listed, never corrected)."""
        L = self.ledger
        drift, others = {}, {}
        for name, spec in self.owners["stocks"].items():
            owner = _getter_values(world, spec["getter"])
            led = spec["ledger"]
            if spec.get("ledger_owner_from") and world.tick is not None and world.tick.year >= int(spec["ledger_owner_from"]):
                continue                                   # A-FL-5: the ledger is the owner; there is no other figure to drift from
            if owner is None:
                continue
            if "physical" in led:
                mine = float(L.physical(led["physical"])["stock"])
                pairs = {name: (mine, float(owner))}
            elif isinstance(owner, dict):
                pairs = {f"{name}:{a}": (L.balance("gov", "deposits", sub=a), v) for a, v in owner.items()}
            else:
                mine = abs(L.balance(led["institution"], led["instrument"], sub=led.get("sub")))
                pairs = {name: (mine, float(owner))}
            for k, (mine, theirs) in pairs.items():
                if abs(mine - theirs) > OWNER_TOL:
                    drift[k] = {"owner": spec["owner"], "ledger": round(mine, 3), "owner_value": round(theirs, 3),
                                "diff": round(mine - theirs, 3)}
        for row in self.owners.get("others", []):
            val = _getter_values(world, row["getter"])
            spec = self.owners["stocks"][row["stock"]]
            if val is None:
                continue
            led = spec["ledger"]
            mine = abs(L.balance(led["institution"], led["instrument"], sub=led.get("sub")))
            others[f"{row['stock']}|{row['engine']}"] = {"ledger": round(mine, 3), "other": round(float(val), 3),
                                                         "diff": round(mine - float(val), 3), "owner": spec["owner"]}
        return {"owner_drift": drift, "others": others}

    def init(self, world, tick: Tick) -> None:
        """Open the books from params/ledger_opening.yaml: the latest dated sheet at or before the first tick (none: stay shut)."""
        if self.ledger is not None:
            return
        raw = yamlcache.load(OPENING)["opening"]
        dates = sorted(d for d in raw if d <= tick.label)
        if not dates:
            return          # before the first sheet the books are not open: the engine stays inactive
        sheet = raw[dates[-1]]
        self.ledger = Ledger(opening=sheet["entries"])
        self._specs()
        for account, spec in sheet.get("physical", {}).items():
            self.ledger.open_physical(account, float(spec["stock_t"]))

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.ledger is None:
            self.init(world, tick)
        if self.ledger is not None:
            self._specs()
        if self.ledger is None:
            world.put("ledger.month", {"label": tick.label, "active": False}, self.key)
            world.put("ledger.balances", {}, self.key)
            return Result()

        posts = getattr(world, "month_record", {}).get("posts", [])
        # T-0096 (D15 phase 1 item 4, A-FL-3): once, in the declared month and only when the engine is native, the money stock is
        # re-based; the posts are applied with the month's and returned so the month record carries them.
        rebase: list[dict] = []
        rebase_block = None
        cfg = (self.leg_spec or {}).get("rebase")
        if cfg and tick.label == str(cfg["month"]) and world.mode_of(self.key, tick.year) == "native":
            rebase = rebase_posts(self.ledger, cfg)
            gaps_before = deposit_gaps(self.ledger)
            rebase = rebase + square_deposit_posts(self.ledger)
            accts = (("hh", "currency"), ("firm", "currency"), ("gov", "currency"), ("hh", "deposits"), ("firm", "deposits"))

            def _five() -> dict:
                return {f"{i}.{k}": round(self.ledger.balance(i, k, sub="main"), 6) for i, k in accts}
            before = _five()
            rebase_block = {"month": tick.label, "assumption": cfg.get("assumption"), "before": before}
        self.ledger.apply(list(posts) + rebase, label=tick.label)
        if rebase_block is not None:
            rebase_block["after"] = _five()
            rebase_block["deposit_gaps_before"] = gaps_before
            rebase_block["deposit_gaps_after"] = deposit_gaps(self.ledger)
            rebase_block["moved"] = [{"instrument": p.get("instrument") or "capital", "frm": p["frm"], "to": p["to"],
                                      "amount_lakh": p["amount_lakh"]} for p in rebase]

        food = world.get("agriculture.food", self.key)
        rice = self.ledger.physical("rice")
        if not rice["history"]:
            # First month on the books. The sheet's rice stock holds on the path it was taken from; on any other path
            # (a different run reaching this month) the physical stock is the World's own, and the month says so.
            # the flows of this month as the ledger posts them (T-0053: consumption, losses net of the handover adjustment)
            cons = float(food.get("consumption_t", food.get("need_t", 0.0)))
            loss = float(food.get("losses_t", 0.0)) - float(food.get("handover_t", 0.0))
            implied = (
                float(food.get("stock_t", 0.0)) - float(food.get("harvest_t", 0.0))
                - float(food.get("imports_t", 0.0)) + cons + loss
            )
            if abs(implied - rice["stock"]) > 1e-6 * max(1.0, abs(implied)):
                self.ledger.open_physical("rice", implied)
                self.opening_note = f"rice opened at the World's own stock {implied:.1f} t, not the sheet's {rice['stock']:.1f} t"
        self.ledger.post_physical(
            "rice",
            tick.label,
            harvest=food.get("harvest_t", 0.0),
            imports=food.get("imports_t", 0.0),
            consumption=food.get("consumption_t", food.get("need_t", 0.0)),     # T-0053: tapioca's substitute lowers rice consumed
            losses=food.get("losses_t", 0.0) - food.get("handover_t", 0.0),      # T-0053: the handling loss (A-FB4, 5%); the handover of
                                                                                 # the twin's stock is the adjustment of its month
            stock=food.get("stock_t", 0.0),
        )

        self.ledger.check(tick.label)
        strict = world.v2(self.key, tick.label)
        totals = check_totals(world, tick.label, ledger=self.ledger, strict=strict,
                              known=self.owners.get("known_conflicts", []))

        gov_nl = self.ledger.net_lending(tick.label).get("gov", 0.0)
        rbk_reserves = self.ledger.balance("rbk", "reserves", sub="main")
        fund_bal = self.ledger.balance("rbk", "fund", sub="stabilisation_fund")

        indicators = {
            "ledger_gov_net_lending_lakh": round(gov_nl, 2),
            "ledger_rbk_reserves_lakh": round(rbk_reserves, 2),
            "ledger_fund_lakh": round(fund_bal, 1),
        }

        ledger_month = {
            "label": tick.label,
            "net_lending": self.ledger.net_lending(tick.label),
            "opening_note": self.opening_note,
            "i3_gaps": {k: round(v, 6) for k, v in self.ledger.i3_gaps(tick.label).items()},
            "negative_stocks": self.ledger.negative_stocks(tick.label),
            "overdrafts": self.ledger.overdrafts(tick.label),
            "legs": self.ledger.leg_totals(tick.label),
            "missing_legs": self.ledger.missing_legs(tick.label),
            "owner_conflicts": self.owner_conflicts(world),
            "econ_m_inputs": self._econ_m_inputs(world, tick.year),
            "i5": totals["i5"],
            "i6": totals["i6"],
            "totals_failures": totals["failures"],
            "indicators": indicators,
            "rebase": rebase_block,
        }
        world.put("ledger.month", ledger_month, self.key)
        world.put("ledger.balances", self.ledger.to_plain()["balances"], self.key)

        return Result(indicators=indicators, posts=rebase)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put("ledger.month", {"label": tick.label, "active": False}, self.key)
        world.put("ledger.balances", {}, self.key)
        return Result()

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = self.ledger.to_plain() if self.ledger is not None else {}
        (folder / "ledger.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "ledger.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            if data:
                self.ledger = Ledger.from_plain(data)
                self._specs()
