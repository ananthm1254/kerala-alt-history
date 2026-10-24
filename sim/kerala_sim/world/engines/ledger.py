from __future__ import annotations

import json
from pathlib import Path
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..ledger import Ledger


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
    after = ()

    def __init__(self) -> None:
        self.ledger: Ledger | None = None

    def init(self, world, tick: Tick) -> None:
        comm = world.state.get("commodities", {}).get("month", {})
        fund_now = float(comm.get("fund_total_lakh", 0.0))
        duty = float(comm.get("duty_total_lakh", 0.0))
        release = float(comm.get("release_total_lakh", 0.0))
        transfer = float(comm.get("transfer_total_lakh", 0.0))
        fund_amt = fund_now - duty + release + transfer

        money_dict = world.state.get("money", {}).get("month", {})
        notes_amt = float(money_dict.get("rbk_notes_crore", 0.0)) * 100.0
        reserves_amt = float(money_dict.get("rbk_reserves_crore", 0.0)) * 100.0
        dev_accounts = world.state.get("development", {}).get("month", {}).get("accounts", {})
        dev_debt = float(world.state.get("development", {}).get("month", {}).get("debt_outstanding_lakh", 0.0))

        food = world.state.get("agriculture", {}).get("food", {})
        if food and "stock_t" in food:
            rice_stock = (
                float(food["stock_t"])
                - float(food.get("harvest_t", 0.0))
                - float(food.get("imports_t", 0.0))
                + float(food.get("need_t", 0.0))
            )
        else:
            rice_stock = float(world.state.get("agriculture", {}).get("stock_t", 0.0))

        if fund_amt > 0 or notes_amt > 0:
            opening = [
                {"institution": "rbk", "sub": "main", "instrument": "currency", "amount_lakh": notes_amt, "side": "liability"},
                {"institution": "hh", "sub": "main", "instrument": "currency", "amount_lakh": notes_amt, "side": "asset"},
                {"institution": "rbk", "sub": "main", "instrument": "reserves", "amount_lakh": reserves_amt, "side": "asset"},
                {"institution": "row", "sub": "main", "instrument": "reserves", "amount_lakh": reserves_amt, "side": "liability"},
                {"institution": "rbk", "sub": "stabilisation_fund", "instrument": "fund", "amount_lakh": fund_amt, "side": "liability"},
                {"institution": "gov", "sub": "stabilisation_fund", "instrument": "fund", "amount_lakh": fund_amt, "side": "asset"},
            ]
            if dev_accounts:
                for acc, a_amt in dev_accounts.items():
                    opening.append({"institution": "gov", "sub": acc, "instrument": "deposits", "amount_lakh": float(a_amt), "side": "asset"})
                    opening.append({"institution": "bank", "sub": "development_fund", "instrument": "deposits", "amount_lakh": float(a_amt), "side": "liability"})
            if dev_debt > 0:
                opening.append({"institution": "gov", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": dev_debt, "side": "liability"})
                opening.append({"institution": "row", "sub": "main", "instrument": "gov_debt_ext", "amount_lakh": dev_debt, "side": "asset"})

            self.ledger = Ledger(opening=opening)
        else:
            op_path = paths.SIM / "params" / "ledger_opening.yaml"
            if op_path.is_file():
                raw = yaml.safe_load(op_path.read_text(encoding="utf-8"))
                self.ledger = Ledger(opening=raw)
            else:
                self.ledger = Ledger(opening=[])

        if rice_stock > 0:
            self.ledger._physical["rice"] = {"stock": rice_stock, "history": {}}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.ledger is None:
            self.init(world, tick)

        posts = getattr(world, "month_record", {}).get("posts", [])
        self.ledger.apply(posts, label=tick.label)

        food = world.get("agriculture.food", self.key)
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
            "i3_gaps": {k: round(v, 6) for k, v in self.ledger.i3_gaps(tick.label).items()},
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
