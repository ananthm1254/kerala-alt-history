"""The national accounts engine (T-0094, D15 phase 0, section 6): publishes one set of accounts from the month's posts.

Phase `close`, after the `ledger`. It posts nothing and changes no other engine's state: it reads the month's posts and
the five published channels, calls `world.accounts.month_accounts`, and writes `accounts.month` every month and
`accounts.year` in December. Native from 1956-01 (params/world_modes.yaml), so approved replays to 1955 are untouched.

`ledger.balances` and `rbk.sheet` are written earlier in the same phase, so they are read unlagged. The month record's
indicators are not complete while the month is running (the ledger returns after this engine's `after` order but the
record's indicators are merged later), so the reserves come from `rbk.sheet["reserves_lakh"]` and last month's value is
kept on the engine for `reserves_change`.

It uses no random draw (the `rng` argument is ignored) and writes nothing outside `accounts.*`.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..accounts import month_accounts, year_accounts
from ..contract import BaseEngine, Result, Tick

CHANNELS = ("econ_m.sector_month", "households.month", "labour.month", "rbk.sheet", "ledger.balances", "agriculture.food", "plantations.output", "investment.month")


class Accounts(BaseEngine):
    key = "accounts"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("ledger",)
    reads = CHANNELS
    writes = ("accounts.month", "accounts.year")
    posts = ()

    def __init__(self) -> None:
        self.months: list[dict] = []          # this year's month_accounts results, in order (cleared each December)
        self.prev_reserves_lakh: float | None = None

    def load_canon(self, world, tick: Tick, canon) -> Result:
        """An import year: the approved record has no accounts; the engine is off before 1956 (world_modes.yaml)."""
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        record = dict(getattr(world, "month_record", None) or {})
        channels: dict = {}
        for path in self.reads:
            try:
                channels[path] = world.get(path, self.key)
            except KeyError:
                pass                                   # a channel absent this month is simply left out
        sheet = channels.get("rbk.sheet") or {}
        reserves = sheet.get("reserves_lakh")
        if reserves is not None:
            # The month record's indicators are not complete while the month is running; the sheet holds the reserves.
            indicators = dict(record.get("indicators") or {})
            indicators["ledger_rbk_reserves_lakh"] = reserves
            record["indicators"] = indicators
        record["label"] = tick.label

        acc = month_accounts(record, channels=channels, prev_reserves_lakh=self.prev_reserves_lakh)
        world.put("accounts.month", acc, self.key)
        self.months.append(acc)
        if reserves is not None:
            self.prev_reserves_lakh = float(reserves)

        external = acc["external"]
        indicators = {
            "acc_trade_balance_lakh": round(external["trade_balance"], 2),
            "acc_current_account_lakh": round(external["current_account"], 2),
            "acc_gov_net_lending_lakh": round(acc["government"]["net_lending"], 2),
            "acc_hh_balance_lakh": round(acc["income"]["household_balance"], 2),
        }
        if external["residual"] is not None:
            indicators["acc_bop_residual_lakh"] = round(external["residual"], 2)
        if tick.month == 12:
            world.put("accounts.year", year_accounts(self.months), self.key)
            self.months = []
        return Result(indicators=indicators)

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "accounts.json").write_text(
            json.dumps({"months": self.months, "prev_reserves_lakh": self.prev_reserves_lakh}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "accounts.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.months = list(data.get("months", []))
            self.prev_reserves_lakh = data.get("prev_reserves_lakh")
