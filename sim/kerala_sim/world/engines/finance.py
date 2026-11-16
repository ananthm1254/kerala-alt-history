"""The finance engine, phase G0 (D22 4.4, section 19): publishes the four yearly matrices of the flow of funds.

Phase `close`, after the `ledger` and `accounts`. It posts nothing, draws nothing and writes only `finance.month` (every month) and
`finance.year` (December). It reads the ledger's balances and the month's posts (the posts the ledger applied, with their financial
legs) and keeps the months' post totals in its own state for the year (as `investment.py` keeps `roll`). Native from 1959-01
(params/world_modes.yaml), so approved replays to 1958 are untouched; with the engine disabled the run's other channels are identical.

The four matrices, all Rs lakh, stored unrounded:
  balance_sheet   instrument x institution at December: assets +, liabilities -, each instrument row summing to zero (I-2); below it
                  the net financial assets of each institution, its non-financial assets and its net worth.
  transactions    the year's current flows by kind x institution, capital transfers, and the financial legs as each institution's net
                  acquisition of each instrument (liabilities issued count negative). Each flow and each instrument row sums to zero
                  across institutions. Each column closes when its net lending plus capital transfers equals its net acquisition of
                  financial assets (I-3): `column_gap` is that difference, and a non-zero value is a missing leg, reported, never balanced.
  revaluation     holding gains by instrument x institution (A-FS-2; zero while nothing calls `Ledger.revalue`), financial rows summing to zero.
  flow_of_funds   per institution: saving (net lending plus its `investment:` outlay), investment, net lending, capital transfers and the
                  net acquisition of each instrument.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..ledger import INSTITUTIONS, INSTRUMENTS
from ..fin_levers import lever


def rg_links_valid(reg, label: str) -> list[dict]:
    from ..register import valid_at
    return [ln for ln in reg.links if valid_at(ln, label)]


def _add(d: dict, key: str, inst: str, amount: float) -> None:
    row = d.setdefault(key, {})
    row[inst] = row.get(inst, 0.0) + amount


class Finance(BaseEngine):
    key = "finance"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("ledger", "accounts")
    reads = ("ledger.balances", "~money.credit")
    writes = ("finance.month", "finance.year", "finance.register", "finance.companies", "finance.banks")
    posts = ()

    def __init__(self) -> None:
        self.months: list[dict] = []           # this year's month summaries, in order (cleared each December)
        self.register = None                   # G1: world.register.Register, opened at the first native month (D22 6.4)
        self.bins: dict = {}                   # G1: the unnamed remainder, sector x owner class, Rs lakh
        self.offsets: dict = {}                # G1: the logged conditioning offsets of the opening (D7)
        self.accounts: dict = {}               # G2: entity id -> accounts (world/companies.py)
        self.prev_output: dict = {}            # G2: last year's nominal output by accounts sector (the activity index)
        self.floor: float | None = None        # G2: the bins' Pareto floor, fitted once at the opening
        self.groups: dict = {}                 # G2: last December's group accounts (G3 reads the groups' distress)
        self.bank_book: dict | None = None     # G3: world/banks.py book, opened at the first native month
        self.cdfi: dict = {}                   # G3: co-operative aggregate and DFI books

    def load_canon(self, world, tick: Tick, canon) -> Result:
        """An import year: nothing is published; the engine is off before 1959 (params/world_modes.yaml)."""
        return Result()

    # ---------------------------------------------------------------------------------------------------- one month
    @staticmethod
    def month_summary(ledger, label: str) -> dict:
        """The month's current flows by kind, capital transfers, net acquisition by instrument and investment outlay, by institution."""
        flows: dict[str, dict[str, float]] = {}
        capital: dict[str, dict[str, float]] = {}
        fin: dict[str, dict[str, float]] = {}
        invest: dict[str, float] = {}
        for p in ledger.posts_for(label):
            frm, to, amt, instr = p["frm"], p["to"], float(p["amount_lakh"]), p.get("instrument")
            if not instr:
                if p.get("capital"):
                    _add(capital, p["kind"], to, amt)
                    _add(capital, p["kind"], frm, -amt)
                else:
                    _add(flows, p["kind"], to, amt)
                    _add(flows, p["kind"], frm, -amt)
                    if p["kind"].startswith("investment:"):
                        invest[frm] = invest.get(frm, 0.0) + amt        # outlay of the payer; the seller's receipt nets against it
                        invest[to] = invest.get(to, 0.0) - amt
                continue
            fs, ts = ledger.sub_pair(p)
            side_frm, side_to = ledger.side(frm, fs, instr), ledger.side(to, ts, instr)
            direction = p.get("direction") or ("transfer" if side_frm == side_to else "increase")
            d_frm = {"transfer": -amt, "increase": amt, "decrease": -amt}[direction]
            d_to = {"transfer": amt, "increase": amt, "decrease": -amt}[direction]
            _add(fin, instr, frm, d_frm if side_frm == "asset" else -d_frm)
            _add(fin, instr, to, d_to if side_to == "asset" else -d_to)
        return {"label": label, "flows": flows, "capital": capital, "fin": fin, "investment": invest,
                "reval": ledger.revaluation(label)}

    @staticmethod
    def sector_table(ledger) -> dict[str, dict[str, float]]:
        """instrument -> institution -> signed balance (assets +, liabilities -), summed over every sub-account (A-FS-1)."""
        table: dict[str, dict[str, float]] = {}
        for inst in INSTITUTIONS:
            for sub in ledger.subs(inst):
                for instr in INSTRUMENTS:
                    amt = ledger.balance(inst, instr, sub=sub)
                    if amt == 0.0:
                        continue
                    sign = 1.0 if ledger.side(inst, sub, instr) == "asset" else -1.0
                    _add(table, instr, inst, sign * amt)
        return table

    # ---------------------------------------------------------------------------------------------------- the year
    @staticmethod
    def year_matrices(ledger, months: list[dict], label: str) -> dict:
        insts = list(INSTITUTIONS)
        # balance sheet
        table = Finance.sector_table(ledger)
        bs_rows = {i: {k: table.get(i, {}).get(k, 0.0) for k in insts} for i in INSTRUMENTS}
        nfa = {k: sum(bs_rows[i][k] for i in INSTRUMENTS) for k in insts}
        nonfin = {k: sum(ledger.nonfin(k).values()) for k in insts}
        balance_sheet = {"rows": bs_rows, "net_financial_assets": nfa, "nonfinancial_assets": nonfin,
                         "net_worth": {k: nfa[k] + nonfin[k] for k in insts},
                         "row_sums": {i: sum(r.values()) for i, r in bs_rows.items()}}
        # transactions
        cur: dict[str, dict[str, float]] = {}
        cap: dict[str, dict[str, float]] = {}
        fin: dict[str, dict[str, float]] = {}
        inv: dict[str, float] = {}
        rev: dict[str, dict[str, float]] = {}
        for m in months:
            for src, dst in ((m["flows"], cur), (m["capital"], cap), (m["fin"], fin)):
                for kind, row in src.items():
                    for inst, v in row.items():
                        _add(dst, kind, inst, v)
            for inst, v in m["investment"].items():
                inv[inst] = inv.get(inst, 0.0) + v
            for inst, row in m["reval"].items():
                for instr, v in row.items():
                    _add(rev, instr, inst, v)
        net_lending = {k: sum(r.get(k, 0.0) for r in cur.values()) for k in insts}
        cap_tr = {k: sum(r.get(k, 0.0) for r in cap.values()) for k in insts}
        nafa = {k: sum(r.get(k, 0.0) for r in fin.values()) for k in insts}
        full = lambda d: {kind: {k: row.get(k, 0.0) for k in insts} for kind, row in sorted(d.items())}   # noqa: E731
        transactions = {"current": full(cur), "capital": full(cap), "financial": full(fin), "net_lending": net_lending,
                        "capital_transfers": cap_tr, "net_acquisition": nafa,
                        "column_gap": {k: net_lending[k] + cap_tr[k] - nafa[k] for k in insts},
                        "row_sums": {"current": {kd: sum(r.values()) for kd, r in full(cur).items()},
                                     "capital": {kd: sum(r.values()) for kd, r in full(cap).items()},
                                     "financial": {kd: sum(r.values()) for kd, r in full(fin).items()}}}
        # revaluation: financial instruments by instrument x institution; non-financial assets listed apart
        fin_rev = {i: {k: rev.get(i, {}).get(k, 0.0) for k in insts} for i in INSTRUMENTS}
        other = {a: {k: v for k, v in row.items()} for a, row in rev.items() if a not in INSTRUMENTS}
        revaluation = {"financial": fin_rev, "nonfinancial": other,
                       "total": {k: sum(fin_rev[i][k] for i in INSTRUMENTS) + sum(r.get(k, 0.0) for r in other.values()) for k in insts},
                       "row_sums": {i: sum(r.values()) for i, r in fin_rev.items()}}
        # flow of funds
        fof = {}
        for k in insts:
            invest = inv.get(k, 0.0)
            fof[k] = {"saving": net_lending[k] + invest, "investment": invest, "net_lending": net_lending[k],
                      "capital_transfers": cap_tr[k], "net_acquisition_total": nafa[k],
                      "net_acquisition": {kd: row.get(k, 0.0) for kd, row in sorted(fin.items())}}
        return {"label": label, "months": [m["label"] for m in months], "unit": "Rs lakh",
                "balance_sheet": balance_sheet, "transactions": transactions, "revaluation": revaluation, "flow_of_funds": fof}

    # ---------------------------------------------------------------------------------------------------- the step
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        eng = getattr(world, "by_key", {}).get("ledger")
        ledger = getattr(eng, "ledger", None)
        if ledger is None:
            world.put("finance.month", {"label": tick.label, "active": False}, self.key)
            return Result()
        summary = self.month_summary(ledger, tick.label)
        self.months.append(summary)
        table = self.sector_table(ledger)
        world.put("finance.month", {"label": tick.label, "active": True,
                                    "sector_balances": {i: {k: round(v, 6) for k, v in row.items()} for i, row in table.items()}}, self.key)
        if tick.month == 12:
            world.put("finance.year", self.year_matrices(ledger, self.months, tick.label), self.key)
            self.months = []
        self.step_register(world, tick)
        if tick.month == 12:
            self.step_companies(world, tick)
        self.step_banks(world, tick)
        return Result()

    # ---------------------------------------------------------------------------------------------------- G3: banks
    def bank_levers(self, world, label: str) -> dict:
        L = lambda p: float(lever(world, p, label))       # noqa: E731
        return {"k_trust": L("finance.bank.k_trust"), "trust_recovery": L("finance.bank.trust_recovery"), "deposit_cost": L("finance.bank.deposit_cost"),
                "r_paper": L("finance.bank.r_paper"), "opex": L("finance.bank.opex"), "lgd": L("finance.bank.lgd"),
                "cap_req": L("finance.bank.cap_req"), "b0": L("finance.bank.hazard.b0"), "b_cap": L("finance.bank.hazard.b_cap"),
                "b_conn": L("finance.bank.hazard.b_conn"), "b_bad": L("finance.bank.hazard.b_bad"), "b_panic": L("finance.bank.hazard.b_panic"),
                "contagion": L("finance.bank.contagion"), "run_share": L("finance.bank.run_share"),
                "lolr_solvent": L("finance.rbk.lolr_solvent"), "lolr_insolvent": L("finance.rbk.lolr_insolvent"),
                "lolr_penalty": L("finance.rbk.lolr_penalty"), "resolution_merge": L("finance.bank.resolution_merge"),
                "branch_growth": L("finance.branch.growth"), "rural_new": L("finance.branch.rural_new"),
                "coop_dep_ratio": L("finance.coop.deposit_ratio"), "coop_overdue": L("finance.coop.overdue"),
                "dfi_repay": L("finance.dfi.repay"), "r_ref": L("finance.bank.distress_r_ref")}

    @staticmethod
    def credit_aggregate(world) -> dict | None:
        """The bank aggregate G3 splits (A-FS-B1): the ledger's bank and co-operative balances (the accounting truth, A-FS-1), with the
        money kit's small-bank count, panic and lending rate. Without a ledger, the money kit's own deposits, loans and paper."""
        c = (world.state.get("money", {}) or {}).get("credit")
        if not c:
            return None
        agg = {"deposits": float(c.get("bank_deposits_lakh", 0.0)), "loans": float(c.get("bank_loans_lakh", 0.0)),
               "paper": float(c.get("p5_paper", 0.0) or 0.0), "small_open": c.get("small_open"), "panic": float(c.get("panic", 0.0) or 0.0),
               "lending_rate": float(c.get("lending_rate", 0.06)), "source": "money.credit"}
        led = getattr(getattr(world, "by_key", {}).get("ledger"), "ledger", None)
        if led is not None:
            agg.update({"deposits": led.balance("bank", "deposits"), "loans": led.balance("bank", "loans"),
                        "paper": led.balance("bank", "gov_debt_dom"), "coop_deposits": led.balance("coop", "deposits"),
                        "coop_loans": led.balance("coop", "loans"), "source": "ledger"})
        return agg

    def step_banks(self, world, tick: Tick) -> None:
        """D22 G3, monthly: split the money engine's bank aggregate across the bank register; hazard, runs, resolution; co-ops, DFIs."""
        import numpy as np
        from .. import banks as bk
        agg = self.credit_aggregate(world)
        if agg is None:
            return
        label, lev, par = tick.label, self.bank_levers(world, tick.label), bk.load_params()
        rng = np.random.default_rng([int(getattr(world, "seed", 0) or 0), tick.year, tick.month, 223])   # private stream
        if self.bank_book is None:
            self.bank_book = bk.open_book(par, agg)
        events = bk.month_step(self.bank_book, agg, lev, bk.distress_from_groups(self.groups, lev["r_ref"]), rng, label)
        if tick.month == 12:
            events += bk.december(self.bank_book, lev, tick.year)
        self.bank_book["events"] = (self.bank_book.get("events", []) + events)[-200:]
        bk.coop_dfi_step(self.cdfi, par, lev, agg, tick.year, tick.month)
        world.put("finance.banks", {"label": label, "unit": "Rs lakh", "aggregate": agg, "sums": bk.sums(self.bank_book),
                                    "banks": self.bank_book["banks"], "failed": self.bank_book["failed"], "events": events,
                                    "coop": self.cdfi.get("coop"), "dfi": self.cdfi.get("dfi")}, self.key)

    # ---------------------------------------------------------------------------------------------------- G2: company accounts
    def co_levers(self, world, label: str) -> dict:
        L = lambda p: float(lever(world, p, label))       # noqa: E731
        return {"delta": L("finance.co.delta"), "r_loan": L("finance.co.r_loan"), "r_debenture": L("finance.co.r_debenture"),
                "tax": L("finance.co.tax"), "leverage_cap": L("finance.co.leverage_cap"), "issue_cap": L("finance.co.issue_cap"),
                "parent_share": L("finance.co.parent_share"), "capex_growth_cap": L("finance.co.capex_growth_cap"),
                "fee_share": L("finance.agency.fee_share"), "line": L("finance.named.capital_line"),
                "max_new": L("finance.named.max_new_per_bin")}

    def step_companies(self, world, tick: Tick) -> None:
        """D22 G2, each December: accounts, dividends, finance of investment, consolidation, promotion and naming. Shadow."""
        import numpy as np
        from .. import companies as co
        from .. import finance_era
        from .. import register as rg
        label = tick.label
        par, lev = co.load_params(), self.co_levers(world, label)
        reg = self.register
        rng = np.random.default_rng([int(getattr(world, "seed", 0) or 0), tick.year, 22])   # private: no shared stream is drawn
        namer = co.Namer(reg, par)
        events = []
        if self.floor is None:
            self.floor = co.bin_floor(self.bins, par)
            events += co.name_pending_houses(reg, rng, namer)
        an = rg.analyse(reg, label, float(lever(world, "finance.control.threshold_listed", label)),
                        float(lever(world, "finance.control.threshold_unlisted", label)))
        for eid, a in co.opening_accounts(reg, an, par, lev).items():
            self.accounts.setdefault(eid, a)
        out = (world.state.get("accounts", {}).get("year") or {}).get("output", {}).get("by_sector", {})
        activity = {}
        for sec, sp in par["sectors"].items():
            now, prev = out.get(sp["acct"]), self.prev_output.get(sp["acct"])
            activity[sec] = (float(now) / float(prev)) if now and prev else 1.0
        self.prev_output = {k: float(v) for k, v in out.items()}
        market = finance_era.gate_open("stock_exchange_first", label)
        res = co.year_step(reg, an, self.accounts, par, lev, activity, market, tick.year)
        events += res["events"]
        groups = co.consolidate(reg, an, self.accounts, label)
        self.groups = groups
        events += co.promote(reg, self.bins, par, lev, rng, tick.year, self.floor, namer)
        world.put("finance.companies", {"label": label, "unit": "Rs lakh", "activity": activity, "market_open": market,
                                        "accounts": self.accounts, "groups": groups, "dividends": res["dividends_paid"],
                                        "events": events, "floor": self.floor}, self.key)

    # ---------------------------------------------------------------------------------------------------- G1: the register
    def open_register(self) -> None:
        from .. import register_opening
        op = register_opening.build()
        self.register, self.bins, self.offsets = op["register"], op["bins"], op["offsets"]

    def step_register(self, world, tick: Tick) -> None:
        """Open the register at the first native month; publish `finance.register` each January (D22 5, G1). Shadow: read by nobody."""
        if self.register is None:
            self.open_register()
        elif tick.month != 1:
            return
        world.put("finance.register", self.register_view(tick.label, world), self.key)

    def register_view(self, label: str, world=None) -> dict:
        from .. import register as rg
        reg = self.register
        an = rg.analyse(reg, label, float(lever(world, "finance.control.threshold_listed", label)),
                        float(lever(world, "finance.control.threshold_unlisted", label)))
        conc = rg.concentration(reg, label, an, self.bins)
        U = {}
        for i, o in enumerate(an["owners"]):
            for k, e in enumerate(an["entities"]):
                if an["U"][i, k] > 1e-6:
                    U.setdefault(e, {})[o] = round(float(an["U"][i, k]), 6)
        return {"label": label, "unit": reg.meta.get("unit"), "scale": reg.meta.get("scale"),
                "n_owners": len(reg.owners), "n_entities": len(an["entities"]),
                "links": rg_links_valid(reg, label), "integrated": U, "controller": an["controller"],
                "groups": an["groups"], "wedge": an["wedge"], "concentration": conc,
                "bins": self.bins, "offsets": self.offsets}

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "finance.json").write_text(json.dumps({"months": self.months}), encoding="utf-8")
        if self.register is not None:
            (folder / "register.json").write_text(json.dumps({"register": self.register.to_plain(), "bins": self.bins,
                                                              "offsets": self.offsets, "accounts": self.accounts,
                                                              "prev_output": self.prev_output, "floor": self.floor,
                                                              "groups": self.groups, "bank_book": self.bank_book, "cdfi": self.cdfi}),
                                                  encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "finance.json"
        if p.is_file():
            self.months = list(json.loads(p.read_text(encoding="utf-8")).get("months", []))
        r = Path(folder) / "register.json"
        if r.is_file():
            from ..register import Register
            d = json.loads(r.read_text(encoding="utf-8"))
            self.register = Register.from_plain(d["register"])
            self.bins, self.offsets = d.get("bins", {}), d.get("offsets", {})
            self.accounts, self.prev_output, self.floor = d.get("accounts", {}), d.get("prev_output", {}), d.get("floor")
            self.groups, self.bank_book, self.cdfi = d.get("groups", {}), d.get("bank_book"), d.get("cdfi", {})
