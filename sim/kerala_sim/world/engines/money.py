"""Monthly money engine wrapper around kerala_sim.monthly.economy_m.

Loads WPI anchors from the world-driver library (BUILD-PLAN P2-3) into the global
eco.WPI_ANCHORS dictionary.
"""
from __future__ import annotations

import json
from pathlib import Path
import yaml

from ... import paths
from ...econ import monthly
import numpy as np

from .. import drivers
from .. import fx
from ..contract import BaseEngine, Result, Tick, labels, parse_label
from ..events import make_event
from .. import amendments, phase567
from ..kits import banking as bk
from ...monthly import economy_m as eco
from .agriculture import prev_label
from .money_v2 import price_month
from .labour import canon_cpi
from ..canon import CanonSource

MN = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Money(BaseEngine):
    key = "money"
    cadence = frozenset({"M"})
    reads = ("~rbk_policy.policy", "agriculture.food", "drivers.month", "effects.facts", "~ledger.balances", "~econ_m.sector_month", "~labour.month", "~investment.month")
    writes = ("money.month", "money.credit")
    posts = ("currency", "repay", "currency_firm", "repay_firm", "bank_credit", "bank_repay", "bank_failure_loss", "interest:bank_loans", "interest:bank_deposits")
    handles = ("bank_failed", "bank_run")                  # T-0056: v2 only; the legacy path ignores them
    FX_PATH: Path | None = None

    def __init__(self) -> None:
        self.ms = eco.MoneyState()
        self.cpi_history: list[float] = []
        self.fx: dict | None = None
        self.par_usd: float | None = None
        self.par_label: str | None = None
        self.resets: list[dict] = []
        self.v2: dict | None = None                        # T-0056: the v2 state (base prices, notes, bank book), plain, saved with ms.json
        self.pending: list[list] = []                      # bus bank_failed / bank_run items handled this month: [kind, size or None]
        self.twin_wedge: float | None = None
        self._tick: Tick | None = None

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

        if hasattr(world, "v2") and world.v2(self.key, tick.label):      # a stub World without the switch is a legacy month
            return self._step_v2(world, tick, rng, inr_per_krs, food, events, event_val)

        prev_notes = self.ms.notes_kerala_crore
        mo = eco.money_month(self.ms, tick.year, tick.month, food["open_market_premium"], inr_per_krs=inr_per_krs)
        am = amendments.money_month(tick.label)
        if am is not None:                       # A-CA-1: an amended canon month (the 1951 boom); the state carries it on
            mo["wpi_india"], mo["cpi_kerala"] = am["wpi_india"] / inr_per_krs, am["cpi_kerala"]
            self.ms.cpi, self.ms.wpi_prev = mo["cpi_kerala"], mo["wpi_india"]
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

    # ------------------------------------------------------------------------------------------------ v2 (T-0056)
    def _fx_peg(self, world, label: str) -> float:
        """A-TD-3b (D36 TD03, trade link `fx_prices`): while the link is live the price block reads the RBK's effective peg (`~rbk_policy.policy`,
        the month before, the value trade.fx publishes; money runs before trade, so it reads the RBK directly). 1.0 while the link is off."""
        from . import trade
        if not trade.live(world, "fx_prices", label):
            return 1.0
        try:
            return float((world.get("~rbk_policy.policy", self.key) or {}).get("peg_rate", 1.0) or 1.0)
        except KeyError:
            return 1.0

    def _inr_for(self, label: str) -> float:
        """A-MO6: Indian rupees per Kerala rupee at `label` (1.0 until the par is declared)."""
        if self.par_usd is None or self.fx is None:
            return 1.0
        return self.par_usd / fx.anchor_usd(self.fx, "INR", label)

    def _portfolio(self, world, tick, cfg, v) -> list:
        """A-BK-13 (params/money_v2.yaml portfolio): households and firms each move `speed` of the gap between their notes and their own
        opening share of notes plus deposits, swapping notes for deposits. The share is fixed in the month before `from` (plus drift_year)."""
        pc = cfg.get("portfolio") or {}
        if not pc or tick.label < str(pc.get("from", "9999-99")):
            return []
        sh0 = v.setdefault("c_share0", {})
        out = []
        for who, up, down in (("hh", "currency", "repay"), ("firm", "currency_firm", "repay_firm")):
            c, d = self._ledger_bal(world, who, "currency"), self._ledger_bal(world, who, "deposits")
            tot = c + d
            if tot <= 0.0:
                continue
            if who not in sh0:
                sh0[who] = [c / tot, tick.year]
            share = min(0.95, max(0.0, float(sh0[who][0]) + float((pc.get("drift_year") or {}).get(who, 0.0)) * (tick.year - int(sh0[who][1]))))
            move = float(pc.get("speed", 0.25)) * (share * tot - c)
            if move > 1e-6:
                out.append({"kind": up, "frm": "rbk", "to": who, "amount_lakh": move, "instrument": "currency", "direction": "increase",
                            "ref": "portfolio"})
            elif move < -1e-6:
                out.append({"kind": down, "frm": "rbk", "to": who, "amount_lakh": -move, "instrument": "currency", "direction": "decrease",
                            "ref": "portfolio"})
        return out

    def _ledger_bal(self, world, inst: str, instrument: str, sub: str = "main") -> float:
        """The ledger's balance at the last close (`~ledger.balances`; the engine's own books on a World whose lag store is empty)."""
        try:
            b = world.get("~ledger.balances", self.key)
            if b:
                return float(b.get(inst, {}).get(sub, {}).get(instrument, 0.0))
        except KeyError:
            pass
        led = world.by_key.get("ledger")
        if led is not None and getattr(led, "ledger", None) is None and self._tick is not None:
            led.init(world, self._tick)                    # January 1952: the ledger engine has not stepped yet; it opens its books from the sheet
        L = getattr(led, "ledger", None)
        return 0.0 if L is None else float(L.balance(inst, instrument, sub=sub))

    def _get_lag(self, world, path: str):
        try:
            return world.get(path, self.key)
        except KeyError:
            return None

    def _bank_rate(self, label: str, cfg: dict) -> float:
        rate = float(self.ms.bank_rate)
        for row in cfg.get("bank_rate", []):
            if str(row["from"]) <= label:
                rate = float(row["rate"])
        return rate

    def _india_growth_factor(self, label: str, cfg: dict) -> float:
        """WD01: (1 + g) / (1 + g_ref), g = India's real net national output over the year to `label`, g_ref its trend (money_v2.yaml)."""
        c = cfg["india_growth"]
        pts = drivers.chained_points(c["series"], c["unit"], c.get("chain", []))   # A-DR6: chained past 1958-59
        y, m = int(label[:4]), int(label[5:])
        prev = f"{y - 1}-{m:02d}"
        g = drivers.interp(pts, label) / drivers.interp(pts, prev) - 1.0
        a, b = c["ref_from"], c["ref_to"]
        months = (int(b[:4]) - int(a[:4])) * 12 + int(b[5:]) - int(a[5:])
        g_ref = (drivers.interp(pts, b) / drivers.interp(pts, a)) ** (12.0 / months) - 1.0
        return (1.0 + g) / (1.0 + g_ref)

    def _init_v2(self, world, tick: Tick, cfg: dict, bcfg: dict) -> dict:
        """The base of the price block and the bank book at the handover: the drivers' previous month, the legacy engine's premium, CPI
        and notes (canon's end-1951 values), the ledger's deposits and loans. The same on a World the twin never ran on."""
        prev = prev_label(tick.label)
        m = drivers.month(prev)
        inr_prev = self._inr_for(prev)
        base = {"wpi": float(m["wpi_india"]) / inr_prev, "inr_usd": float(m["inr_usd"]), "prices": dict(m["prices"]),
                "premium": float(self.ms.premium_prev)}
        dep, loans = self._ledger_bal(world, "bank", "deposits"), self._ledger_bal(world, "bank", "loans")
        book = bk.opening_book(bcfg, dep, loans)
        # T-0065 item 7: the CPI base is the approved series' value at the handover (canon's end-1951 CPI), so a fresh run and the loaded approved
        # World hand over the same number; a fresh run's own legacy CPI differs from it (the legacy engine loads the drivers' anchors, T-0056 finding 2).
        approved = canon_cpi(CanonSource(), prev)
        cpi_base = float(approved) if approved is not None else float(self.ms.cpi)
        rate0 = self._bank_rate(prev, cfg)
        lend0 = bk.lending_rate(rate0, bcfg)
        return {"base": base, "cpi0": cpi_base, "notes0": float(self.ms.notes_kerala_crore), "run_out_crore": 0.0,
                "book": book.to_plain(), "ucc": [lend0, lend0, lend0], "lend0": lend0, "q": [cpi_base] * 5,
                "dep": dep, "loans": loans, "cpi_prev": cpi_base}

    def _step_v2(self, world, tick: Tick, rng, inr_per_krs: float, food: dict, events: list, event_val) -> Result:
        """The v2 month (D11 R2): prices from econ_m's basket (item 4), notes by the price level (A-BK-7), the banks' credit book, failures and
        runs (items 2-3), India's growth (WD01). Money still publishes `money.month` with its legacy keys."""
        cfg, bcfg = monthly.money_config(), bk.load()
        self._tick = tick
        if self.v2 is None:
            self.v2 = self._init_v2(world, tick, cfg, bcfg)
        v = self.v2
        label = tick.label
        premium = float(food["open_market_premium"])

        # prices
        peg = self._fx_peg(world, label)                   # A-TD-3b: 1.0 unless trade's fx_prices link is live
        out = price_month(world, self.key, tick, v["base"], premium, inr_per_krs, peg=peg)
        if out is None:                                    # no plan for the year (not expected): the price level holds
            cpi, quint = float(self.ms.cpi), list(v["q"])
            now_wpi = float(self.ms.wpi_prev)
        else:
            cpi = v["cpi0"] * out["head"]
            quint = [v["cpi0"] * float(x) for x in out["quintile"]]
            now_wpi = out["now"]["wpi"]
        self.ms.cpi, self.ms.wpi_prev, self.ms.premium_prev = cpi, now_wpi, premium
        v["q"] = quint

        # the rate
        rate = self._bank_rate(label, cfg)
        try:                                                  # A-RB-2 (T-0105): the Reserve Bank's tightening adds to the bank rate
            rate += float(world.get("~rbk_policy.policy", self.key).get("bank_rate_add", 0.0)) / 100.0
        except (KeyError, AttributeError):
            pass
        from .. import fin_links as fl                        # K3 F1 (A-FL-1): the RBK's recommended bank rate, within bounds, while F1 is live
        rb = fl.read(world, "finance.rbk", label, "F1")
        if rb and (rb.get("recommended") or {}).get("bank_rate") is not None:
            if rb.get("label") != v.get("f1_label"):
                v["f1_label"], v["f1_rate"] = rb.get("label"), float(rb["recommended"]["bank_rate"])
        if v.get("f1_rate") is not None and fl.live(world, "F1", label):
            b1 = fl.par(world, label)["F1"]
            rate = min(max(float(v["f1_rate"]), float(b1["min_rate"])), float(b1["max_rate"]))
        self.ms.bank_rate = rate
        lend, dep_rate = bk.lending_rate(rate, bcfg), bk.deposit_rate(rate, bcfg)
        v["ucc"].append(lend)

        # the banks
        book = bk.BankBook.from_plain(v["book"])
        # A-BK-9 (weak): the deposit base follows prices with elasticity `deposit_elasticity`; the ledger's own deposit stock is not used for the
        # rule because the households' spending is not posted yet (MISSING-FLOW: it sums firms' overdrafts against households' balances). The
        # loans are the ledger's (money posts every change to them).
        D = v["dep"] * (cpi / v["cpi_prev"]) ** float(cfg["deposit_elasticity"]["value"])
        dfl = cfg.get("deposit_from_ledger") or {}
        if tick.year >= int(dfl.get("from", 9999)):               # A-BK-9b: the ledger's flows, not the price rule
            led_dep = self._ledger_bal(world, "hh", "deposits") + self._ledger_bal(world, "firm", "deposits")
            prev_dep = v.get("ledger_dep_prev")
            D = v["dep"] + (0.0 if prev_dep is None else led_dep - float(prev_dep))
            v["ledger_dep_prev"] = led_dep
        L = v["loans"]
        Ds = D                                                  # the deposit scale of failures, runs, panic and interest
        led_scale = tick.year >= int((cfg.get("deposits_ledger_scale") or {}).get("from", 9999))
        if led_scale:                                           # A-D42-O06: the ledger's deposits (hh + firm), one owner
            Ds = max(0.0, self._ledger_bal(world, "hh", "deposits") + self._ledger_bal(world, "firm", "deposits"))
        bk.decay_panic(book, bcfg)
        sb = bcfg["small_banks"]
        small_loans = L * bk.share(book, bcfg)
        p_fail = bk.failure_prob_month(bcfg, bk.capital_ratio(book, small_loans))
        n_own = int(rng.binomial(book.n_small_open, p_fail)) if book.n_small_open > 0 else 0
        draws = [{"kind": "bank_failure", "p": round(p_fail, 6), "n_open": book.n_small_open, "n_fail": n_own}]
        failures: list[tuple[float, bool]] = []            # (liabilities, own)
        runs: list[tuple[float, bool]] = []
        for kind, size in self.pending:
            if kind == "failed":
                failures.append((float(size) if size is not None else bk.mean_small_liabilities(bcfg, Ds, book), False))
            else:
                runs.append((float(size) if size is not None else float(sb["run_share_default"]) * Ds, False))
        self.pending = []
        for _ in range(n_own):
            liab = bk.mean_small_liabilities(bcfg, Ds, book)
            if tick.year >= 1952:                     # A-BK-5f (weak, Claude 2026-11-01): sizes vary, lognormal with sigma 0.6 and mean 1 (they were all the mean)
                liab *= float(np.exp(0.6 * float(rng.standard_normal()) - 0.18))
            failures.append((liab, True))
        bus, ev_lines, posts = [], [], []
        loss_total = 0.0
        for liab, own in failures:
            loss = float(sb["loss_rate"]["value"]) * liab
            loss_total += loss
            bk.fail_banks(book, bcfg, 1)                   # the survivors keep their own capital and share (T-0065 item 1)
            book.failed_total += 1
            book.lost_total_lakh += loss
            bk.add_panic(book, bcfg, liab / max(Ds, 1e-9))
            if own:
                bus.append(make_event("bank_failed", self.key, tick, day=15, size={"liabilities_lakh": round(liab, 2)}))
                ev_lines.append(self._event(tick, f"A small bank fails: Rs {liab:,.1f} lakh of liabilities; depositors lose Rs {loss:,.1f} lakh.", "low"))
                if float(rng.random()) < float(sb["run_prob_after_failure"]["value"]):     # a failure sets off a run on the neighbours (A-BK-5d, weak)
                    runs.append((float(sb["run_share_default"]) * Ds, True))
        run_total = 0.0
        for amount, own in runs:
            run_total += amount
            bk.add_panic(book, bcfg, amount / max(Ds, 1e-9))
            if own:
                bus.append(make_event("bank_run", self.key, tick, day=20, size={"deposits_withdrawn_lakh": round(amount, 2)}))
                ev_lines.append(self._event(tick, f"A run on the banks: Rs {amount:,.0f} lakh of deposits withdrawn; the Reserve Bank of Kerala meets it."))
        D_eff = max(0.0, D - loss_total)
        Ds_eff = max(0.0, Ds - loss_total) if led_scale else D_eff       # A-D42-O06: the deposits interest is paid on and money.credit publishes
        if loss_total > 0.0:
            posts.append({"kind": "bank_failure_loss", "frm": "bank", "to": "hh", "amount_lakh": loss_total, "instrument": "deposits", "direction": "decrease"})
            posts.append({"kind": "bank_failure_loss", "frm": "hh", "to": "bank", "amount_lakh": loss_total, "capital": True})
        lfd = cfg.get("loans_follow_deposits") or {}
        fill = None
        if phase567.live("phase5", tick.year):                    # D16 4.2 (A-BK-12): banks answer demand; replaces A-BK-9c from this month
            fin = phase567.block("phase5")["finance"]
            sm = (self._get_lag(world, "~econ_m.sector_month") or {}).get("sectors") or {}
            out_ann = 12.0 * sum(float(s.get("value_lakh", 0.0)) for k, s in sm.items() if k != "public_admin_edu_health")
            im = self._get_lag(world, "~investment.month") or {}
            v["term"] = bk.next_term_stock(float(v.get("term", 0.0)), float((im.get("finance") or {}).get("bank_credit", 0.0)), fin)
            demand = bk.loan_demand(fin, out_ann, v["term"], lend)
            paper = self._ledger_bal(world, "bank", "gov_debt_dom")
            dep_led = max(0.0, self._ledger_bal(world, "hh", "deposits") + self._ledger_bal(world, "firm", "deposits") - loss_total)      # the ledger's deposit stock: what the banks can lend against (the engine's D is a base of its own, 4,500 against 8,200)
            supply = bk.loan_supply(fin, bcfg, dep_led, book.panic, bk.share(book, bcfg), bk.capital_ratio(book, L * bk.share(book, bcfg)), rate, paper,
                                  room_scaled=tick.label >= str(cfg.get("credit_room_from", "9999-99")))
            tgt = min(demand, supply)
            L1 = L + float(fin["speed"]) * (tgt - L)
            fill = 1.0 if demand <= 0.0 else min(1.0, L1 / demand)
            v["p5"] = {"demand": demand, "supply": supply, "paper": paper, "dep_ledger": dep_led, "term": v["term"], "out_ann": out_ann}
        elif tick.year >= int(lfd.get("from", 9999)):               # A-BK-9c (T-0105 8c): loans follow LAST month's deposits toward the opening loan-deposit ratio
            if v.get("cd_ref") is None:
                v["cd_ref"] = float(L) / max(float(v["dep"]), 1e-9)               # the engine's own ratio at the turn of 1955-56
            tgt = float(v["cd_ref"]) * float(v["dep"]) * max(0.0, 1.0 - float(bcfg["panic_k"]["value"]) * book.panic)
            L1 = L + float(lfd.get("speed", bcfg["adjust_per_month"]["value"])) * (tgt - L)
        else:
            L1 = bk.next_loans(L, D_eff, bcfg, book.panic)
        if L1 - L > 1e-9:
            posts.append({"kind": "bank_credit", "frm": "bank", "to": "firm", "amount_lakh": L1 - L, "instrument": "loans", "direction": "increase"})
        elif L - L1 > 1e-9:
            posts.append({"kind": "bank_repay", "frm": "bank", "to": "firm", "amount_lakh": L - L1, "instrument": "loans", "direction": "decrease"})
        if L > 0.0:
            posts.append({"kind": "interest:bank_loans", "frm": "firm", "to": "bank", "amount_lakh": L * lend / 12.0})
        if Ds_eff > 0.0:
            posts.append({"kind": "interest:bank_deposits", "frm": "bank", "to": "hh", "amount_lakh": Ds_eff * dep_rate / 12.0})
        bk.step_capital(book, bcfg, L * bk.share(book, bcfg), lend)      # the depositors' loss is not charged to the survivors' capital
        ci = bk.credit_index(L1, D_eff, bcfg)
        if fill is not None:
            ci = fill                                              # live: the credit index is the fill ratio, loans over what the firms ask (1 = not rationed)

        # notes: the price level (A-BK-7), and cash out in a run until it comes back the next month
        prev_notes = float(self.ms.notes_kerala_crore)
        e = float(cfg["note_elasticity"]["value"])
        target = v["notes0"] * (cpi / v["cpi0"]) ** e
        prev_run = float(v.get("run_out_crore", 0.0))
        v["run_out_crore"] = run_total / 100.0
        notes = target + v["run_out_crore"]
        self.ms.notes_kerala_crore = notes
        delta_lakh = (notes - prev_notes) * 100.0
        _L = getattr(world.by_key.get("ledger"), "ledger", None)
        if _L is not None and _L.currency_board(tick.label):      # A-RB-4 (T-0105 8b): notes in issue have one owner, the RBK's ledger currency; no price-level rule
            notes = self._ledger_bal(world, "rbk", "currency") / 100.0
            self.ms.notes_kerala_crore = notes
            delta_lakh = (v["run_out_crore"] - prev_run) * 100.0   # the only issue the engine still makes: the cash a run takes out, and its return
        elif _L is not None and _L._cash_via_rbk(tick.label):       # A-RB-3 (T-0105): notes in issue are the Reserve Bank's own figure, the ledger's: the public holds what the price level asks, so the
            delta_lakh = notes * 100.0 - self._ledger_bal(world, "rbk", "currency")      # notes the treasury's receipts retire are issued again to the public
        if abs(delta_lakh) > 1e-9:
            posts.append({"kind": "currency" if delta_lakh > 0 else "repay", "frm": "rbk", "to": "hh", "amount_lakh": abs(delta_lakh),
                          "instrument": "currency", "direction": "increase" if delta_lakh > 0 else "decrease"})
        posts.extend(self._portfolio(world, tick, cfg, v))           # A-BK-13: surplus notes go back to the banks
        v["book"] = book.to_plain()
        v["dep"], v["loans"], v["cpi_prev"] = D_eff, L1, cpi

        # channels (M02, M03, WD01)
        ucc_lag3 = float(v["ucc"][-4]) if len(v["ucc"]) >= 4 else float(v["ucc"][0])
        gf = self._india_growth_factor(label, cfg)
        world.put("money.credit", {"label": label, "user_cost_lag3": ucc_lag3, "lending_rate": lend, "credit_index": ci,
                                   "india_growth_factor": gf, "bank_loans_lakh": L1, "bank_deposits_lakh": Ds_eff,
                                   "small_open": book.n_small_open, "panic": book.panic, "failed_total": book.failed_total,
                                   "deposit_loss_lakh": loss_total,                       # K3 F6: households spread it over the cells
                                   **({"credit_fill": fill, **{"p5_" + k: x for k, x in v["p5"].items()}} if fill is not None else {})}, self.key)
        reserves = self._ledger_bal(world, "rbk", "reserves")
        mo = {"wpi_india": now_wpi, "cpi_kerala": cpi, "bank_rate": rate, "peg_inr_per_krs": round(1.0 / peg, 6), "rbk_notes_crore": notes,
              "rbk_reserves_crore": reserves / 100.0, "cpi_quintile": quint}
        from .. import prices_link
        if prices_link.live(tick.year):                     # A-D42-O03: the deflator for readers of econ.year's annual figures
            mo["cpi_year_mean_of"], mo["cpi_year_mean"] = prices_link.closed_year_mean(self.cpi_history, tick.year, tick.month, cpi)
        world.put("money.month", mo, self.key)

        try:
            inr_usd_val = world.get("drivers.month", self.key)["inr_usd"]
        except KeyError:
            inr_usd_val = drivers.inr_usd(label)
        indicators = {"cpi_1939_100": round(cpi, 1), "wpi_india_1939_100": round(now_wpi, 1), "inr_per_krs": 1.0,
                      "usd_per_krs": round(1.0 / inr_usd_val, 5), "rbk_notes_crore": round(notes, 1),
                      "cpi_q1_1939_100": round(quint[0], 1), "cpi_q5_1939_100": round(quint[4], 1),
                      "bank_loans_lakh": round(L1, 1), "bank_credit_index": round(ci, 4), "bank_failures": len(failures)}
        if self.par_usd is not None:
            indicators["usd_per_krs"] = round(self.par_usd, 5)
            indicators["inr_per_krs"] = round(inr_per_krs / peg, 4)
            indicators["krs_par_usd_cents"] = round(100 * self.par_usd, 3)
            cur_shares = fx.reserve_shares(self.fx, label, self.par_label)
            indicators["rbk_reserves_inr_share"] = round(cur_shares.get("INR", 0.0), 3)
            indicators["rbk_reserves_gbp_share"] = round(cur_shares.get("GBP", 0.0), 3)
            indicators["rbk_reserves_usd_share"] = round(cur_shares.get("USD", 0.0), 3)
            indicators["rbk_fx_valuation_crore"] = round(event_val, 3) if event_val is not None else 0.0
        indicators["cpi_yoy"] = round(cpi / self.cpi_history[-12] - 1, 3) if len(self.cpi_history) >= 12 else None
        self.cpi_history.append(cpi)
        assumptions = ["A-BK-1", "A-BK-3", "A-BK-6", "A-BK-6b", "A-BK-7", "A-BK-8"] + (["A-MO6", "A-MO7", "A-MO8"] if self.par_usd is not None else [])
        return Result(indicators=indicators, events=events + ev_lines, draws=draws, assumptions=assumptions, posts=posts, bus=bus)

    def _event(self, tick: Tick, text: str, importance: str = "medium") -> dict:
        return {"date": f"15 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 15, "section": "economy", "marker": "S",
                "text": text, "importance": importance, "engine": self.key}

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """T-0056: a bus bank_failed or bank_run (the hazards engine's, or another's) reaches the banks' book in the month's step. The engine's
        own items (source money) are already in the book and are ignored. The legacy path ignores all of them."""
        if not world.v2(self.key, tick.label) or event.get("source") == self.key:
            return Result()
        size = event.get("size") or {}
        if event.get("kind") == "bank_failed":
            self.pending.append(["failed", size.get("liabilities_lakh")])
        elif event.get("kind") == "bank_run":
            self.pending.append(["run", size.get("deposits_withdrawn_lakh")])
        return Result()

    def import_v2_state(self, state: dict) -> None:
        """The handover from the twin (T-0050): the last wedge, for the record. The main engine builds its own base (see `_init_v2`)."""
        if state:
            self.twin_wedge = state.get("last_wedge")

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
            "pending": list(self.pending),
        }
        if self.v2 is not None:                          # absent until the first v2 month: the approved World's ms.json is unchanged (parity)
            data["v2"] = self.v2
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
            self.v2 = data.get("v2")
            self.pending = list(data.get("pending", []))
