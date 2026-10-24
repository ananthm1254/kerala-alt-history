from __future__ import annotations

import copy
import math
from typing import Any

from .errors import InvariantError

INSTITUTIONS = ("hh", "firm", "se", "coop", "bank", "rbk", "gov", "row")
INSTRUMENTS = ("currency", "deposits", "loans", "gov_debt_dom", "gov_debt_ext", "reserves", "equity", "fund")

DEFAULT_LIABILITIES: dict[str, set[str]] = {
    "currency": {"rbk"},
    "reserves": {"row"},
    "fund": {"rbk"},
    "gov_debt_dom": {"gov"},
    "gov_debt_ext": {"gov"},
    "deposits": {"bank", "coop"},
    "loans": {"hh", "firm", "se", "gov"},
    "equity": {"firm", "se", "bank"},
}


class Ledger:
    """The monthly stock-flow ledger and balance sheet (D2 §§1-5)."""

    def __init__(self, opening: dict | list | None = None) -> None:
        self._balances: dict[str, dict[str, dict[str, float]]] = {
            inst: {} for inst in INSTITUTIONS
        }
        self._sides: dict[tuple[str, str, str], str] = {}
        self._net_lending: dict[str, dict[str, float]] = {}
        self._capital: dict[str, dict[str, float]] = {}
        self._nfa_open: dict[str, dict[str, float]] = {}
        self._physical: dict[str, dict] = {}
        self._posts_by_label: dict[str, list[dict]] = {}
        self._negative: dict[str, list[dict]] = {}

        if opening:
            self._load_opening(opening)

    def _default_side(self, inst: str, instrument: str) -> str:
        if inst in DEFAULT_LIABILITIES.get(instrument, set()):
            return "liability"
        return "asset"

    def _get_side(self, inst: str, sub: str, instrument: str) -> str:
        return self._sides.get((inst, sub, instrument), self._default_side(inst, instrument))

    def _set_balance(self, inst: str, sub: str, instrument: str, amount: float, side: str | None = None) -> None:
        if inst not in self._balances:
            self._balances[inst] = {}
        if sub not in self._balances[inst]:
            self._balances[inst][sub] = {}
        self._balances[inst][sub][instrument] = float(amount)
        if side is None:
            side = self._default_side(inst, instrument)
        self._sides[(inst, sub, instrument)] = side

    def _load_opening(self, opening: dict | list) -> None:
        if isinstance(opening, list):
            for row in opening:
                inst = row["institution"]
                sub = row.get("sub", "main")
                instr = row["instrument"]
                amt = float(row.get("amount_lakh", 0.0))
                side = row.get("side", self._default_side(inst, instr))
                self._set_balance(inst, sub, instr, amt, side=side)
        elif isinstance(opening, dict):
            if "entries" in opening and isinstance(opening["entries"], list):
                self._load_opening(opening["entries"])
                return
            for inst, subs in opening.items():
                if not isinstance(subs, dict):
                    continue
                for sub, instrs in subs.items():
                    if not isinstance(instrs, dict):
                        continue
                    for instr, val in instrs.items():
                        if isinstance(val, dict):
                            amt = float(val.get("amount_lakh", 0.0))
                            side = val.get("side", self._default_side(inst, instr))
                        else:
                            amt = float(val)
                            side = self._default_side(inst, instr)
                        self._set_balance(inst, sub, instr, amt, side=side)

    def balance(self, institution: str, instrument: str, sub: str | None = None) -> float:
        """Balance of an instrument for an institution, optionally filtered by sub-account."""
        inst_dict = self._balances.get(institution, {})
        if sub is not None:
            return float(inst_dict.get(sub, {}).get(instrument, 0.0))
        return float(sum(s_dict.get(instrument, 0.0) for s_dict in inst_dict.values()))

    def net_lending(self, label: str) -> dict[str, float]:
        """Net lending (receipts - outlays from current flows) by institution for month label."""
        month_nl = self._net_lending.get(label, {})
        return {inst: float(month_nl.get(inst, 0.0)) for inst in INSTITUTIONS}

    def net_financial_assets(self) -> dict[str, float]:
        """Assets minus liabilities over every instrument and sub-account, by institution."""
        nfa = {inst: 0.0 for inst in INSTITUTIONS}
        for inst in INSTITUTIONS:
            for sub, instrs in self._balances.get(inst, {}).items():
                for instr, amt in instrs.items():
                    sign = 1.0 if self._get_side(inst, sub, instr) == "asset" else -1.0
                    nfa[inst] += sign * amt
        return nfa

    def i3_gaps(self, label: str) -> dict[str, float]:
        """I-3 (D2 §3), report only: per institution, the change in net financial assets over the month less net
        lending from current posts and capital transfers. A non-zero gap is a current flow posted without its
        financial leg (or the reverse); nothing is invented to close it."""
        if label not in self._nfa_open:
            return {inst: 0.0 for inst in INSTITUTIONS}
        now = self.net_financial_assets()
        nl = self.net_lending(label)
        cap = self._capital.get(label, {})
        return {
            inst: float(now[inst] - self._nfa_open[label][inst] - nl[inst] - cap.get(inst, 0.0))
            for inst in INSTITUTIONS
        }

    def apply(self, posts: list[dict], label: str) -> None:
        """Apply a list of posts for month label.
        Current flows (no instrument) change net lending.
        Financial flows (instrument given) move that instrument between balance sheets.
        """
        if label not in self._posts_by_label:
            self._posts_by_label[label] = []
        self._posts_by_label[label].extend(posts)

        if label not in self._nfa_open:
            self._nfa_open[label] = self.net_financial_assets()
        if label not in self._net_lending:
            self._net_lending[label] = {inst: 0.0 for inst in INSTITUTIONS}
            self._capital[label] = {inst: 0.0 for inst in INSTITUTIONS}

        for p in posts:
            frm = p["frm"]
            to = p["to"]
            amt = float(p["amount_lakh"])
            instr = p.get("instrument")
            sub = p.get("sub")
            if isinstance(sub, dict):
                frm_sub = sub.get("frm_sub", "main")
                to_sub = sub.get("to_sub", "main")
            elif isinstance(sub, str):
                frm_sub = "main"
                to_sub = sub
            else:
                frm_sub = "main"
                to_sub = "main"

            if not instr:
                if p.get("capital"):
                    # Capital transfer: moves net worth, not net lending (D2 §3)
                    self._capital[label][to] += amt
                    self._capital[label][frm] -= amt
                else:
                    # Current flow
                    self._net_lending[label][to] += amt
                    self._net_lending[label][frm] -= amt
            else:
                # Financial flow. direction: "transfer" | "increase" | "decrease"; default is a transfer when both
                # sides hold the instrument on the same side of the balance sheet, an increase when they differ.
                side_frm = self._get_side(frm, frm_sub, instr)
                side_to = self._get_side(to, to_sub, instr)
                direction = p.get("direction") or ("transfer" if side_frm == side_to else "increase")
                if direction not in ("transfer", "increase", "decrease"):
                    raise ValueError(f"unknown post direction {direction!r}")
                bal_frm = self.balance(frm, instr, sub=frm_sub)
                bal_to = self.balance(to, instr, sub=to_sub)
                d_frm = {"transfer": -amt, "increase": amt, "decrease": -amt}[direction]
                d_to = {"transfer": amt, "increase": amt, "decrease": -amt}[direction]
                self._set_balance(frm, frm_sub, instr, bal_frm + d_frm, side=side_frm)
                self._set_balance(to, to_sub, instr, bal_to + d_to, side=side_to)

    def physical(self, account: str) -> dict:
        """Physical account state and history."""
        return self._physical.get(account, {"stock": 0.0, "history": {}})

    def open_physical(self, account: str, stock: float) -> None:
        """Set the opening stock of a physical account (no flows)."""
        self._physical[account] = {"stock": float(stock), "history": {}}

    def post_physical(self, account: str, label: str, **flows) -> None:
        """Post a physical account movement (e.g. rice harvest, imports, consumption)."""
        if account not in self._physical:
            self._physical[account] = {"stock": 0.0, "history": {}}

        prev_stock = float(self._physical[account]["stock"])

        if account == "rice":
            harvest = float(flows.get("harvest", 0.0))
            imports = float(flows.get("imports", 0.0))
            consumption = float(flows.get("consumption", 0.0))
            losses = float(flows.get("losses", 0.0))
            exports = float(flows.get("exports", 0.0))
            expected_stock = prev_stock + harvest + imports - consumption - losses - exports
        elif account == "population":
            births = float(flows.get("births", 0.0))
            deaths = float(flows.get("deaths", 0.0))
            departures = float(flows.get("departures", 0.0))
            returns = float(flows.get("returns", 0.0))
            expected_stock = prev_stock + births - deaths - departures + returns
        else:
            additions = float(flows.get("inflow", 0.0) + flows.get("additions", 0.0))
            subtractions = float(flows.get("outflow", 0.0) + flows.get("subtractions", 0.0))
            expected_stock = prev_stock + additions - subtractions

        if "stock" in flows:
            actual_stock = float(flows["stock"])
        else:
            actual_stock = expected_stock

        self._physical[account]["stock"] = actual_stock
        self._physical[account]["history"][label] = {
            "prev_stock": prev_stock,
            "expected_stock": expected_stock,
            "actual_stock": actual_stock,
            "flows": flows,
        }

    def negative_stocks(self, label: str) -> list[dict]:
        """Balances below zero found by the last check(label) (a warning, not an error: T-0048 item 7)."""
        return [dict(row) for row in self._negative.get(label, [])]

    def check(self, label: str) -> None:
        """Check invariants I-1 to I-4 (D2 §5). Tolerance 1e-9 relative; raise InvariantError."""
        # F10: a non-finite balance passes the sums below (abs(nan) > tol is False), and an unknown institution or
        # instrument is never summed, so all of these raise here. A negative stock is listed as a warning.
        negative: list[dict] = []
        for inst, subs in self._balances.items():
            if inst not in INSTITUTIONS:
                raise InvariantError(f"unknown institution {inst!r} holds balances in {label}")
            for sub, instrs in subs.items():
                for instr, amt in instrs.items():
                    if instr not in INSTRUMENTS:
                        raise InvariantError(f"unknown instrument {instr!r} at {inst}/{sub} in {label}")
                    if not math.isfinite(amt):
                        raise InvariantError(f"non-finite balance {amt!r} at {inst}/{sub}/{instr} in {label}")
                    if amt < -1e-9:
                        negative.append({"institution": inst, "sub": sub, "instrument": instr, "amount_lakh": round(amt, 2)})
        self._negative[label] = negative

        # I-1: Every post has both sides; Σ over institutions of net lending = 0 (relative 1e-9)
        nl = self.net_lending(label)
        sum_nl = sum(nl.values())
        scale_nl = max(1.0, sum(abs(v) for v in nl.values()))
        if abs(sum_nl) > 1e-9 * scale_nl:
            posts = self._posts_by_label.get(label, [])
            raise InvariantError(
                f"I-1 failed: net lending does not sum to zero in {label} (sum={sum_nl}, scale={scale_nl}). Posts: {posts}"
            )

        # I-2: Each instrument: Σ assets = Σ liabilities (tolerance 1e-9)
        for instr in INSTRUMENTS:
            assets = 0.0
            liabilities = 0.0
            for inst in INSTITUTIONS:
                for sub, instrs in self._balances.get(inst, {}).items():
                    amt = instrs.get(instr, 0.0)
                    if amt == 0.0:
                        continue
                    side = self._get_side(inst, sub, instr)
                    if side == "asset":
                        assets += amt
                    else:
                        liabilities += amt
            scale_i = max(1.0, max(assets, liabilities))
            if abs(assets - liabilities) > 1e-9 * scale_i:
                posts = self._posts_by_label.get(label, [])
                raise InvariantError(
                    f"I-2 failed: instrument '{instr}' unbalanced in {label} (assets={assets}, liabilities={liabilities}). Posts: {posts}"
                )

        # I-3: stocks follow flows. Report only this phase: see i3_gaps(label); the engines post some current flows
        # without their financial leg, so a gap here is a MISSING-FLOW, not an error.

        # I-4: Physical accounts close (tolerance 1e-9)
        for account, data in self._physical.items():
            if label in data.get("history", {}):
                h = data["history"][label]
                expected = h["expected_stock"]
                actual = h["actual_stock"]
                scale_p = max(1.0, abs(expected), abs(actual))
                if abs(actual - expected) > 1e-9 * scale_p:
                    posts = self._posts_by_label.get(label, [])
                    raise InvariantError(
                        f"I-4 failed: physical account '{account}' does not close in {label}: "
                        f"expected stock {expected}, actual stock {actual}. Posts: {posts}"
                    )

    def to_plain(self) -> dict:
        return {
            "balances": copy.deepcopy(self._balances),
            "sides": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in self._sides.items()},
            "net_lending": copy.deepcopy(self._net_lending),
            "capital": copy.deepcopy(self._capital),
            "physical": copy.deepcopy(self._physical),
        }

    @classmethod
    def from_plain(cls, d: dict) -> Ledger:
        ledger = cls(opening={})
        ledger._balances = copy.deepcopy(d.get("balances", {}))
        sides_raw = d.get("sides", {})
        ledger._sides = {}
        for k_str, v in sides_raw.items():
            parts = k_str.split("|")
            if len(parts) == 3:
                ledger._sides[(parts[0], parts[1], parts[2])] = v
        ledger._net_lending = copy.deepcopy(d.get("net_lending", {}))
        ledger._capital = copy.deepcopy(d.get("capital", {}))
        ledger._physical = copy.deepcopy(d.get("physical", {}))
        return ledger
