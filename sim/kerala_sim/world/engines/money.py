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
from .. import fx
from ..contract import BaseEngine, Result, Tick, labels, parse_label
from ...monthly import economy_m as eco
from .agriculture import prev_label

MN = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Money(BaseEngine):
    key = "money"
    cadence = frozenset({"M"})
    reads = ("agriculture.food", "drivers.month", "effects.facts")
    writes = ("money.month",)
    posts = ("currency",)
    FX_PATH: Path | None = None

    def __init__(self) -> None:
        self.ms = eco.MoneyState()
        self.cpi_history: list[float] = []
        self.fx: dict | None = None
        self.par_usd: float | None = None
        self.par_label: str | None = None
        self.resets: list[dict] = []

    def init(self, world, tick: Tick) -> None:
        eco.WPI_ANCHORS.update(drivers.wpi_anchors())
        self.fx = fx.load(self.FX_PATH)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if (tick.year, tick.month) >= (1948, 1):
            self.ms.rbk_open = True
        food = world.get("agriculture.food", self.key)

        if self.fx is None:
            self.fx = fx.load(self.FX_PATH)

        try:
            facts = world.get("effects.facts", self.key)
        except KeyError:
            facts = {}

        events = []
        event_val: float | None = None
        start = fx.par_start(self.fx, facts)
        if self.par_usd is None and tick.label >= start:
            self.par_usd, self.par_label = float(self.fx["par_usd"]), tick.label          # the par is declared
        if self.par_usd is not None:
            prev = prev_label(tick.label)
            if tick.label in fx.events(self.fx, prev, tick.label):                         # a parity event this month
                old = {c: fx.anchor_usd(self.fx, c, prev) for c in self.fx["basket"]}
                new = {c: fx.anchor_usd(self.fx, c, tick.label) for c in self.fx["basket"]}
                par_new = fx.basket_reset(self.par_usd, old, new, self.fx["basket"])
                shares = fx.reserve_shares(self.fx, prev, self.par_label)
                try:
                    prev_money = world.get("money.month", self.key)
                    reserves = float(prev_money["rbk_reserves_crore"])
                except Exception:
                    reserves = float(self.ms.notes_kerala_crore)
                val = fx.valuation(reserves, shares, old, new, self.par_usd, par_new)
                event_val = val
                self.resets.append({"label": tick.label, "old_par": self.par_usd, "new_par": par_new, "valuation_crore": val})
                events.append({
                    "date": f"1 {MN[tick.month]}",
                    "y": tick.year,
                    "m": tick.month,
                    "day": 1,
                    "section": "economy",
                    "marker": "S",
                    "text": f"Under the Reserve Bank of Kerala Act's basket rule the Kerala rupee's par moves from {round(100 * self.par_usd, 3)} to {round(100 * par_new, 3)} US cents (India / Britain / the US changed parity).",
                    "importance": "high",
                    "run_id": getattr(world, "run_id", ""),
                    "engine": "money",
                })
                self.par_usd = par_new
            inr_per_krs = self.par_usd / fx.anchor_usd(self.fx, "INR", tick.label)
        else:
            inr_per_krs = 1.0

        prev_notes = self.ms.notes_kerala_crore
        mo = eco.money_month(self.ms, tick.year, tick.month, food["open_market_premium"], inr_per_krs=inr_per_krs)
        world.put("money.month", mo, self.key)

        delta_crore = mo["rbk_notes_crore"] - prev_notes
        delta_lakh = delta_crore * 100.0
        posts: list[dict] = []
        if delta_lakh != 0:
            posts.append({
                "kind": "currency" if delta_lakh > 0 else "repay",
                "frm": "rbk",
                "to": "hh",
                "amount_lakh": abs(delta_lakh),
                "instrument": "currency",
                "direction": "increase" if delta_lakh > 0 else "decrease",
            })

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

        if self.par_usd is not None:
            indicators["usd_per_krs"] = round(self.par_usd, 5)
            indicators["inr_per_krs"] = round(inr_per_krs, 4)
            indicators["krs_par_usd_cents"] = round(100 * self.par_usd, 3)
            cur_shares = fx.reserve_shares(self.fx, tick.label, self.par_label)
            indicators["rbk_reserves_inr_share"] = round(cur_shares.get("INR", 0.0), 3)
            indicators["rbk_reserves_gbp_share"] = round(cur_shares.get("GBP", 0.0), 3)
            indicators["rbk_reserves_usd_share"] = round(cur_shares.get("USD", 0.0), 3)
            indicators["rbk_fx_valuation_crore"] = round(event_val, 3) if event_val is not None else 0.0

        if len(self.cpi_history) >= 12:
            indicators["cpi_yoy"] = round(mo["cpi_kerala"] / self.cpi_history[-12] - 1, 3)
        else:
            indicators["cpi_yoy"] = None

        self.cpi_history.append(mo["cpi_kerala"])
        assumptions = ["A-MO6", "A-MO7", "A-MO8"] if self.par_usd is not None else []
        return Result(indicators=indicators, events=events, assumptions=assumptions, posts=posts)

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
            "par_usd": self.par_usd,
            "par_label": self.par_label,
            "resets": list(self.resets),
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
            self.par_usd = data.get("par_usd")
            self.par_label = data.get("par_label")
            self.resets = list(data.get("resets", []))
