"""Commodities World engine v1 (B6-4): sliding-scale windfall duty and Commodity Stabilisation Fund.
A-M50d, A-CM1, A-CM2."""
from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..kits import commodity

MN = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Commodities(BaseEngine):
    key = "commodities"
    cadence = frozenset({"M"})
    reads = ("drivers.month",)
    writes = ("commodities.month",)
    posts = ("tax:export_duty", "fund", "fund_release", "transfer:fund_release", "interest:fund_reserve")

    def __init__(self) -> None:
        self.cfg: dict | None = None
        self.state: dict | None = None
        self.history: dict[str, dict] = {}

    def init(self, world, tick: Tick) -> None:
        self.cfg = commodity.load()
        self.state = commodity.new_state(self.cfg)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put("commodities.month", {"label": tick.label, "active": False}, self.key)
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        pass

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.cfg is None:
            self.init(world, tick)
        elif self.state is None:
            self.state = commodity.new_state(self.cfg)

        prices = world.get("drivers.month", self.key)["prices"]
        self.state, out = commodity.month_step(self.cfg, self.state, tick.label, prices)
        self.history[tick.label] = out
        world.put("commodities.month", out, self.key)

        if not out.get("active", False):
            return Result()

        duty_total = out["duty_total_lakh"]
        release_total = out["release_total_lakh"]
        fund_total = out["fund_total_lakh"]
        rel = out["rel"]

        indicators = {
            "windfall_duty_lakh": round(duty_total, 2),
            "fund_release_lakh": round(release_total, 2),
            "stabilisation_fund_lakh": round(fund_total, 1),
        }
        for c, val in rel.items():
            indicators[f"export_price_rel_{c}"] = round(val, 3)

        transfer_total = float(out.get("transfer_total_lakh", 0.0))
        if transfer_total > 0:
            indicators["fund_transfer_lakh"] = round(transfer_total, 2)

        events: list[dict] = []
        if tick.label == self.cfg.get("start", "1950-08"):
            priced = [c for c, c_info in self.cfg.get("commodities", {}).items() if c_info.get("price") is not None]
            if len(priced) == 1:
                names = priced[0]
            elif len(priced) == 2:
                names = f"{priced[0]} and {priced[1]}"
            elif len(priced) > 2:
                names = f"{', '.join(priced[:-1])} and {priced[-1]}"
            else:
                names = ""
            event_text = f"The export windfall duty and the Commodity Stabilisation Fund begin: half of the export price above the 1949 average on {names} is paid into the fund at the Reserve Bank of Kerala."
            if out.get("skipped"):
                event_text += f" ({', '.join(out['skipped'])}: no price series yet.)"

            events.append({
                "date": f"1 {MN[tick.month]}",
                "y": tick.year,
                "m": tick.month,
                "day": 1,
                "section": "economy",
                "marker": "S",
                "importance": "high",
                "text": event_text,
                "run_id": getattr(world, "run_id", ""),
                "engine": self.key,
            })

        for c in out.get("first_release", []):
            rel_amount = out["release_lakh"][c]
            events.append({
                "date": f"1 {MN[tick.month]}",
                "y": tick.year,
                "m": tick.month,
                "day": 1,
                "section": "economy",
                "marker": "S",
                "importance": "medium",
                "text": f"The Commodity Stabilisation Fund makes its first payment to {c} growers (Rs {rel_amount:.1f} lakh), after three months of prices below the 1949 average.",
                "run_id": getattr(world, "run_id", ""),
                "engine": self.key,
            })

        posts: list[dict] = []
        if duty_total > 0:
            posts.append({
                "kind": "tax:export_duty",
                "frm": "firm",
                "to": "gov",
                "amount_lakh": duty_total,
            })
        if duty_total > 0:
            posts.append({
                "kind": "fund",
                "frm": "gov",
                "to": "rbk",
                "amount_lakh": duty_total,
                "sub": {"frm_sub": "stabilisation_fund", "to_sub": "stabilisation_fund"},
                "instrument": "fund",
                "direction": "increase",
            })
        if release_total > 0:
            posts.append({
                "kind": "fund_release",
                "frm": "rbk",
                "to": "gov",
                "amount_lakh": release_total,
                "sub": {"frm_sub": "stabilisation_fund", "to_sub": "stabilisation_fund"},
                "instrument": "fund",
                "direction": "decrease",
            })
            # the payment to growers: the Fund's cash leaves gov as a current transfer to households (T-0048 item 5)
            posts.append({
                "kind": "transfer:fund_release",
                "frm": "gov",
                "to": "hh",
                "amount_lakh": release_total,
            })

        interest_total = float(out.get("interest_total_lakh", 0.0))
        if interest_total > 0:
            # reserve interest: paid by the RBK to the government (current), and held on in the fund (financial)
            posts.append({"kind": "interest:fund_reserve", "frm": "rbk", "to": "gov", "amount_lakh": interest_total})
            posts.append({
                "kind": "fund",
                "frm": "gov",
                "to": "rbk",
                "amount_lakh": interest_total,
                "sub": {"frm_sub": "stabilisation_fund", "to_sub": "stabilisation_fund"},
                "instrument": "fund",
                "direction": "increase",
                "ref": "interest",
            })

        return Result(indicators=indicators, events=events, assumptions=["A-M50d", "A-CM1", "A-CM2"], posts=posts)

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "state": self.state,
            "history": self.history,
        }
        (folder / "commodities.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "commodities.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.state = data.get("state")
            self.history = data.get("history", {})
        if self.cfg is None:
            self.cfg = commodity.load()
