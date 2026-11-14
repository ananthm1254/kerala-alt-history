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
    reads = ("drivers.month", "~development.export_paid", "~exchanges.hedge", "~econ_m.exports")
    writes = ("commodities.month", "commodities.export_promotion")
    posts = ("tax:export_duty", "fund", "fund_release", "transfer:fund_release", "interest:fund_reserve")

    def __init__(self) -> None:
        self.cfg: dict | None = None
        self.state: dict | None = None
        self.history: dict[str, dict] = {}
        self.promo_stock: float = 0.0          # T-0079 J4: the export-promotion stock (Rs lakh), built once the Export Promotion Board is in force
        self.promo_on: bool = False

    def _promo(self, world, tick: Tick) -> dict:
        """J4: with the board in force, last month's payment (from the Development Fund's industry account) builds the stock; this month's multipliers and
        price premia are published as commodities.export_promotion, with the spend the board asks of the Fund. Returns the price premia."""
        from ..kits import export_promo as xp
        pc = xp.cfg_at(tick.label)
        gov = getattr(world, "by_key", {}).get("government")
        if tick.year < 1952 or gov is None or pc["board"] not in getattr(gov, "in_force", ()):
            return {}
        try:
            paid = (world.get("~development.export_paid", self.key) or {}).get("paid_lakh")
        except KeyError:
            paid = None
        self.promo_on = True
        self.promo_stock = xp.step(self.promo_stock, float(paid or 0.0), pc)
        out = xp.multipliers(self.promo_stock, pc)
        out["spend_lakh"] = round(xp.monthly_spend(pc), 4)
        world.put("commodities.export_promotion", out, self.key)
        return out["premium"]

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

        prices = dict(world.get("drivers.month", self.key)["prices"])
        if tick.year >= 1955:      # T-0089 C2 (A-EX8): hedging on the Cochin exchanges damps the price move around its 12-month mean
            from .exchanges import damp_prices
            prices = damp_prices(world, prices, self.key)
        for c_, prem in self._promo(world, tick).items():
            if c_ in prices:
                prices[c_] = prices[c_] * (1.0 + prem)
        trade = None
        if tick.year >= 1956:                                         # A-TR-1: last month's exports by commodity from econ_m (econ_m.exports)
            try:
                te = world.get("~econ_m.exports", self.key)
                trade = {g: l["lakh"] for g, l in te["lines"].items()} if te else None
            except KeyError:
                trade = None
        self.state, out = commodity.month_step(self.cfg, self.state, tick.label, prices, trade_lakh=trade)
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
                "text": f"The Commodity Stabilisation Fund makes its first payment to {c} growers (Rs {rel_amount:.1f} lakh), after three months of prices below {'their 36-month average' if out.get('base_kind') == 'moving' else 'the 1949 average'}.",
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
        if self.promo_on:
            data["promo_stock"] = self.promo_stock
        (folder / "commodities.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "commodities.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.state = data.get("state")
            self.history = data.get("history", {})
            if "promo_stock" in data:
                self.promo_stock, self.promo_on = float(data["promo_stock"]), True
        if self.cfg is None:
            self.cfg = commodity.load()
