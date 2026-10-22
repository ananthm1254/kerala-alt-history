"""Monthly money engine wrapper around kerala_sim.monthly.economy_m.

Loads WPI anchors from the world-driver library (BUILD-PLAN P2-3) into the global
eco.WPI_ANCHORS dictionary.
"""
from __future__ import annotations

import json
from pathlib import Path
import yaml

from ... import paths
from .. import drivers
from ..contract import BaseEngine, Result, Tick, labels, parse_label
from ...monthly import economy_m as eco
from .agriculture import prev_label


class Money(BaseEngine):
    key = "money"
    cadence = frozenset({"M"})
    reads = ("agriculture.food", "drivers.month")
    writes = ("money.month",)

    def __init__(self) -> None:
        self.ms = eco.MoneyState()
        self.cpi_history: list[float] = []

    def init(self, world, tick: Tick) -> None:
        eco.WPI_ANCHORS.update(drivers.wpi_anchors())

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if (tick.year, tick.month) >= (1948, 1):
            self.ms.rbk_open = True
        food = world.get("agriculture.food", self.key)
        mo = eco.money_month(self.ms, tick.year, tick.month, food["open_market_premium"])
        world.put("money.month", mo, self.key)

        try:
            inr_usd_val = world.get("drivers.month", self.key)["inr_usd"]
        except KeyError:
            inr_usd_val = drivers.inr_usd(tick.label)

        indicators = {
            "cpi_1939_100": round(mo["cpi_kerala"], 1),
            "wpi_india_1939_100": round(mo["wpi_india"], 1),
            "inr_per_krs": 1.0,
            "usd_per_krs": round(1.0 / inr_usd_val, 5),
            "rbk_notes_crore": round(mo["rbk_notes_crore"], 1),
        }
        if len(self.cpi_history) >= 12:
            indicators["cpi_yoy"] = round(mo["cpi_kerala"] / self.cpi_history[-12] - 1, 3)
        else:
            indicators["cpi_yoy"] = None

        self.cpi_history.append(mo["cpi_kerala"])
        return Result(indicators=indicators)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        rec = canon.month(tick.label).record
        world.put("money.month", rec["money"], self.key)
        self.cpi_history.append(rec["money"]["cpi_kerala"])
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        rec = canon.month(prev).record
        money = rec["money"]
        food = rec["food"]
        y_prev, m_prev = parse_label(prev)
        self.ms = eco.MoneyState(
            cpi=money["cpi_kerala"],
            wpi_prev=money["wpi_india"],
            premium_prev=food["open_market_premium"],
            bank_rate=money["bank_rate"],
            notes_kerala_crore=money["rbk_notes_crore"],
            rbk_open=((y_prev, m_prev) >= (1948, 1)),
        )
        if not self.cpi_history:
            for lbl in labels(canon.first_label(), prev):
                if canon.covers(lbl):
                    self.cpi_history.append(canon.month(lbl).record["money"]["cpi_kerala"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "cpi": self.ms.cpi,
            "wpi_prev": self.ms.wpi_prev,
            "premium_prev": self.ms.premium_prev,
            "bank_rate": self.ms.bank_rate,
            "notes_kerala_crore": self.ms.notes_kerala_crore,
            "currency_need_crore": self.ms.currency_need_crore,
            "rbk_open": self.ms.rbk_open,
            "cpi_history": list(self.cpi_history),
        }
        (folder / "ms.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "ms.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.ms = eco.MoneyState(
                cpi=data["cpi"],
                wpi_prev=data["wpi_prev"],
                premium_prev=data["premium_prev"],
                bank_rate=data["bank_rate"],
                notes_kerala_crore=data["notes_kerala_crore"],
                currency_need_crore=data.get("currency_need_crore", 49.0),
                rbk_open=data["rbk_open"],
            )
            self.cpi_history = list(data.get("cpi_history", []))
