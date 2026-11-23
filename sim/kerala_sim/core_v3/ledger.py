"""One balance sheet for core v3: signed positions (institution x instrument), assets positive, liabilities negative, so that
each instrument sums to zero over institutions by construction (I-2). Every payment is a post settled in a medium (bank deposit,
treasury deposit, foreign exchange, notes between private holders); the settlement legs move reserves when money crosses
media (bank system <-> treasury <-> abroad). Invariants of D2 section 5 ported: I-1 (net lending sums to zero), I-2 (instruments
balance), I-3 (stocks follow flows: change in net financial assets = net lending), I-4 (physical rice account closes),
I-6 (the 12 months add up to the closed year, see tick.annual_close)."""
from __future__ import annotations

import numpy as np

from .state import INSTITUTIONS, INSTRUMENTS

II = {k: i for i, k in enumerate(INSTITUTIONS)}
IN = {k: i for i, k in enumerate(INSTRUMENTS)}
MEDIUM = {"hh": "bd", "firm": "bd", "se": "bd", "coop": "bd", "bank": "bank", "gov": "td", "rbk": "td", "row": "fx", "inf": "bd"}
PRIVATE = ("hh", "firm", "se", "coop")


class InvariantError(RuntimeError):
    pass


class LedgerV3:
    def __init__(self, pos: np.ndarray, cash_share: float = 0.6079):
        pos = np.array(pos, float)
        full = np.zeros((len(INSTITUTIONS), len(INSTRUMENTS)))                 # V3-53: a state saved before the informal sector is padded with empty rows and columns
        full[:pos.shape[0], :pos.shape[1]] = pos
        self.pos = full
        self.cash_share = float(cash_share)
        self.begin_month()

    # ---------------------------------------------------------------- month bookkeeping
    def begin_month(self) -> None:
        self.nl = np.zeros(len(INSTITUTIONS))
        self.nfa0 = self.pos.sum(axis=1).copy()
        self.posts: list = []
        self.by_kind: dict = {}

    def p(self, inst: str, instr: str) -> float:
        return float(self.pos[II[inst], IN[instr]])

    def _add(self, inst: str, instr: str, v: float) -> None:
        self.pos[II[inst], IN[instr]] += v

    # ---------------------------------------------------------------- settlement
    def _out(self, inst: str, a: float) -> None:
        m = MEDIUM[inst]
        if m == "bd":
            self._add(inst, "deposits", -a); self._add("bank", "deposits", a)
        elif m == "td" and inst == "gov":
            self._add("gov", "deposits", -a); self._add("rbk", "deposits", a)

    def _in(self, inst: str, a: float) -> None:
        m = MEDIUM[inst]
        if m == "bd":
            self._add(inst, "deposits", a); self._add("bank", "deposits", -a)
        elif m == "td" and inst == "gov":
            self._add("gov", "deposits", a); self._add("rbk", "deposits", -a)

    def pay(self, frm: str, to: str, a: float, cash: bool = True) -> None:
        """Settle a payment of `a` lakh from `frm` to `to` (no net-lending entry: see flow)."""
        if a < 0:
            frm, to, a = to, frm, -a
        if a == 0.0 or frm == to:
            return
        mp, my = MEDIUM[frm], MEDIUM[to]
        a_cash = self.cash_share * a if (cash and mp == "bd" and my == "bd") else 0.0
        a_dep = a - a_cash
        if a_cash:
            self._add(frm, "currency", -a_cash); self._add(to, "currency", a_cash)
        if a_dep:
            self._out(frm, a_dep); self._in(to, a_dep)
        bk = ("bd", "bank")
        if a_dep:
            if mp in bk and my not in bk:           # the banks hand over reserves (or foreign exchange)
                self._add("bank", "reserves", -a_dep); self._add("rbk", "reserves", a_dep)
            elif mp not in bk and my in bk:
                self._add("bank", "reserves", a_dep); self._add("rbk", "reserves", -a_dep)
            if my == "fx":                          # the RBK pays out foreign exchange
                self._add("rbk", "reserves", -a_dep); self._add("row", "reserves", a_dep)
            elif mp == "fx":
                self._add("rbk", "reserves", a_dep); self._add("row", "reserves", -a_dep)

    def flow(self, kind: str, frm: str, to: str, a: float, cash: bool = True) -> None:
        """A current (non-financial) post: settles the payment and enters net lending of both parties."""
        if a < 0:
            frm, to, a = to, frm, -a
        if a == 0.0 or frm == to:
            return
        self.pay(frm, to, a, cash)
        self.nl[II[frm]] -= a
        self.nl[II[to]] += a
        self.by_kind[kind] = self.by_kind.get(kind, 0.0) + a
        self.posts.append((kind, frm, to, a))

    # ---------------------------------------------------------------- financial operations (net financial assets unchanged)
    def loan(self, lender: str, borrower: str, a: float) -> None:
        """New loan (a < 0: repayment); a new deposit is created for the borrower."""
        if a >= 0:
            self.pay(lender, borrower, a, cash=False)
        else:
            self.pay(borrower, lender, -a, cash=False)
        self._add(lender, "loans", a); self._add(borrower, "loans", -a)

    def bond(self, holder: str, a: float, ext: bool = False) -> None:
        """Government sells debt to `holder` (a < 0: redemption)."""
        instr = "gov_debt_ext" if ext else "gov_debt_dom"
        if a >= 0:
            self.pay(holder, "gov", a, cash=False)
        else:
            self.pay("gov", holder, -a, cash=False)
        self._add(holder, instr, a); self._add("gov", instr, -a)

    def fund_move(self, a: float) -> None:
        """V3-249: the treasury puts `a` into (a < 0: takes out of) its Commodity Stabilisation Fund account at the RBK: deposits become the fund claim; net financial assets unchanged."""
        self._add("gov", "deposits", -a); self._add("rbk", "deposits", a)
        self._add("gov", "fund", a); self._add("rbk", "fund", -a)

    def to_currency(self, holder: str, a: float) -> None:
        """Holder converts deposits into notes (a < 0: notes into deposits); banks pay or receive reserves."""
        self._add(holder, "deposits", -a); self._add("bank", "deposits", a)
        self._add(holder, "currency", a); self._add("rbk", "currency", -a)
        self._add("bank", "reserves", -a); self._add("rbk", "reserves", a)

    # ---------------------------------------------------------------- derived quantities
    def bank_reserves(self) -> float:
        return self.p("bank", "reserves")

    def fx_reserves(self) -> float:
        return -self.p("row", "reserves")

    def notes(self) -> float:
        return -self.p("rbk", "currency")

    def bank_deposits(self) -> float:
        return -self.p("bank", "deposits")

    def bank_loans(self) -> float:
        return self.p("bank", "loans")

    # ---------------------------------------------------------------- invariants
    def check(self, label: str, tol: float = 1e-9) -> dict:
        out = {}
        scale = max(1.0, float(np.abs(self.nl).sum()))
        out["I-1"] = float(self.nl.sum()) / scale
        if abs(out["I-1"]) > tol:
            raise InvariantError(f"{label}: I-1 net lending sums to {self.nl.sum()}")
        gaps = {}
        for j, instr in enumerate(INSTRUMENTS):
            col = self.pos[:, j]
            sc = max(1.0, float(np.abs(col).sum()))
            gaps[instr] = float(col.sum()) / sc
            if abs(gaps[instr]) > tol:
                raise InvariantError(f"{label}: I-2 instrument {instr} unbalanced by {col.sum()}")
        out["I-2"] = max(abs(v) for v in gaps.values())
        d_nfa = self.pos.sum(axis=1) - self.nfa0
        out["I-3"] = float(np.max(np.abs(d_nfa - self.nl))) / scale
        if out["I-3"] > tol:
            raise InvariantError(f"{label}: I-3 change in net financial assets differs from net lending: {d_nfa - self.nl}")
        neg = []
        for inst in PRIVATE:
            for instr in ("deposits", "currency"):
                v = self.p(inst, instr)
                if v < -1e-6 and not (inst in ("coop",)):
                    neg.append((inst, instr, v))
        if self.bank_reserves() < -1e-6 or self.fx_reserves() < -1e-6 or self.p("gov", "deposits") < -1e-6:
            neg.append(("reserves/treasury", self.bank_reserves(), self.fx_reserves(), self.p("gov", "deposits")))
        out["negative"] = neg
        if not np.all(np.isfinite(self.pos)):
            raise InvariantError(f"{label}: non-finite balance")
        return out
