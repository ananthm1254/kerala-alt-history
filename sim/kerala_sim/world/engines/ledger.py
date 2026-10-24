from __future__ import annotations

import json
from pathlib import Path
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..ledger import Ledger


OPENING = paths.SIM / "params" / "ledger_opening.yaml"


class LedgerEngine(BaseEngine):
    """Monthly stock-flow ledger engine (phase 'close').
    Reads world.month_record['posts'], posts physical accounts, checks invariants,
    and publishes ledger state and indicators.
    """

    key = "ledger"
    cadence = frozenset({"M"})
    phase = "close"
    reads = ("agriculture.food",)
    writes = ("ledger.month", "ledger.balances")
    posts = ()

    def __init__(self) -> None:
        self.ledger: Ledger | None = None
        self.opening_note = ""

    def init(self, world, tick: Tick) -> None:
        """Open the books from params/ledger_opening.yaml: the latest dated sheet at or before the first tick (none: stay shut)."""
        if self.ledger is not None:
            return
        raw = yaml.safe_load(OPENING.read_text(encoding="utf-8"))["opening"]
        dates = sorted(d for d in raw if d <= tick.label)
        if not dates:
            return          # before the first sheet the books are not open: the engine stays inactive
        sheet = raw[dates[-1]]
        self.ledger = Ledger(opening=sheet["entries"])
        for account, spec in sheet.get("physical", {}).items():
            self.ledger.open_physical(account, float(spec["stock_t"]))

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.ledger is None:
            self.init(world, tick)
        if self.ledger is None:
            world.put("ledger.month", {"label": tick.label, "active": False}, self.key)
            world.put("ledger.balances", {}, self.key)
            return Result()

        posts = getattr(world, "month_record", {}).get("posts", [])
        self.ledger.apply(posts, label=tick.label)

        food = world.get("agriculture.food", self.key)
        rice = self.ledger.physical("rice")
        if not rice["history"]:
            # First month on the books. The sheet's rice stock holds on the path it was taken from; on any other path
            # (a different run reaching this month) the physical stock is the World's own, and the month says so.
            implied = (
                float(food.get("stock_t", 0.0)) - float(food.get("harvest_t", 0.0))
                - float(food.get("imports_t", 0.0)) + float(food.get("need_t", 0.0))
            )
            if abs(implied - rice["stock"]) > 1e-6 * max(1.0, abs(implied)):
                self.ledger.open_physical("rice", implied)
                self.opening_note = f"rice opened at the World's own stock {implied:.1f} t, not the sheet's {rice['stock']:.1f} t"
        self.ledger.post_physical(
            "rice",
            tick.label,
            harvest=food.get("harvest_t", 0.0),
            imports=food.get("imports_t", 0.0),
            consumption=food.get("need_t", 0.0),
            stock=food.get("stock_t", 0.0),
        )

        self.ledger.check(tick.label)

        gov_nl = self.ledger.net_lending(tick.label).get("gov", 0.0)
        rbk_reserves = self.ledger.balance("rbk", "reserves")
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
            "indicators": indicators,
        }
        world.put("ledger.month", ledger_month, self.key)
        world.put("ledger.balances", self.ledger.to_plain()["balances"], self.key)

        return Result(indicators=indicators)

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
