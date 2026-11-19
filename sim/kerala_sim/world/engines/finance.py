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


def _plain(x):
    """numpy arrays to tagged lists for JSON (G4's cell arrays)."""
    import numpy as np
    if isinstance(x, np.ndarray):
        return {"__nd__": x.tolist()}
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_plain(v) for v in x]
    return x


def _unplain(x):
    import numpy as np
    if isinstance(x, dict):
        if set(x) == {"__nd__"}:
            return np.array(x["__nd__"], dtype=float)
        return {k: _unplain(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_unplain(v) for v in x]
    return x


def _add(d: dict, key: str, inst: str, amount: float) -> None:
    row = d.setdefault(key, {})
    row[inst] = row.get(inst, 0.0) + amount


class Finance(BaseEngine):
    key = "finance"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("ledger", "accounts")
    reads = ("ledger.balances", "~money.credit", "drivers.month",       # drivers.month: D42 O10, declared (finance.py:512)
             "~finance.rbk", "~finance.banks", "~finance.households", "~finance.companies")   # K3: its own channels, lagged, for the fin_links readers
    writes = ("finance.month", "finance.year", "finance.register", "finance.companies", "finance.banks", "finance.rbk", "finance.households",
              "finance.market", "finance.commodities", "finance.lifecycle")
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
        self.rbk: dict = {}                    # G5: the domestic block's instruments, history, tranches and year-ago figures
        self.life: dict = {}                   # G8: loss and negative-equity streaks, decisions applied, the event log
        self.cmd: dict = {}                    # G7: per commodity: price history, traders' stock, top trader share, scheme
        self.market: dict = {}                 # G6: the stock market book (world/stock_market.py)
        self.hh: dict = {}                     # G4: household balance sheets by cell (arrays as lists when saved) and the year's sums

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
        self.step_rbk(world, tick)
        self.step_households(world, tick)
        self.step_market(world, tick)
        self.step_commodities(world, tick)
        if tick.month == 12:
            self.step_lifecycle(world, tick)
        return Result()

    # ---------------------------------------------------------------------------------------------------- G8: lifecycles
    def life_levers(self, world, label: str) -> dict:
        L = lambda p: float(lever(world, p, label))       # noqa: E731
        return {"base": L("finance.life.merger_base"), "premium": L("finance.life.premium"), "cash_years": L("finance.life.cash_years"),
                "rescue": L("finance.life.rescue") > 0.5, "rescue_workers": L("finance.life.rescue_workers"),
                "wage": L("finance.life.wage_per_worker"), "recovery": L("finance.life.recovery"),
                "split_base": L("finance.life.split_base"), "foreign_cap": L("finance.life.foreign_cap"),
                "compensation": L("finance.life.compensation")}

    def step_lifecycle(self, world, tick: Tick) -> None:
        """D22 G8, each December after the year's accounts: nationalisation decisions, failures and rescues, acquisitions, successions and
        foreign dilution, on the register (append-only). Shadow: publishes `finance.lifecycle`; the register's changes reach only the
        other shadow phases."""
        import numpy as np
        from .. import finance_era
        from .. import lifecycle as lc
        from .. import register as rg
        from .. import stock_market as sm
        label = tick.label
        if self.register is None or not self.accounts:
            return
        par, lev = lc.load_params(), self.life_levers(world, label)
        rng = np.random.default_rng([int(getattr(world, "seed", 0) or 0), tick.year, 228])
        reg = self.register
        thr = (float(lever(world, "finance.control.threshold_listed", label)), float(lever(world, "finance.control.threshold_unlisted", label)))
        an = rg.analyse(reg, label, *thr)
        hist = lc.streaks(self.life.setdefault("streaks", {}), self.accounts)
        mv = {e: s["units"] * s["price"] for e, s in (self.market.get("shares") or {}).items() if e != sm.BASKET}
        events = []
        done = set(self.life.setdefault("decisions_done", []))
        for i, d in enumerate(par.get("decisions") or []):
            key = f"{i}:{d.get('from')}:{d.get('target')}"
            if key not in done and str(d.get("from")) <= label:
                events += lc.nationalise(reg, d, label, self.accounts, mv, lev["compensation"])
                done.add(key)
        self.life["decisions_done"] = sorted(done)
        workers = {e: float(a.get("wages", 0.0)) * 1e5 / max(lev["wage"], 1.0) for e, a in self.accounts.items()}
        events += lc.failures(reg, self.accounts, hist, workers, par, lev, label)
        an = rg.analyse(reg, label, *thr)
        cash = {o: lev["cash_years"] * sum(float((self.accounts.get(m) or {}).get("retained", 0.0)) for m in g.get("members", []))
                for o, g in self.groups.items()}
        events += lc.mergers(reg, an, self.accounts, hist, mv, cash, par, lev, rng, label)
        events += lc.succession(reg, label, par, lev, rng)
        if finance_era.gate_open("rule_foreign_ownership_dilution", label):
            events += lc.dilution(reg, label, par, lev, rng, rg.analyse(reg, label, *thr))
        self.life["log"] = (self.life.get("log", []) + events)[-200:]
        world.put("finance.lifecycle", {"label": label, "events": events, "n_entities": len(reg.entity_ids(label)),
                                        "n_owners": sum(1 for o in reg.owners.values() if not o.get("end")),
                                        "n_links": len(reg.links), "streaks": {e: h for e, h in hist.items() if h["loss"] or h["neg"]},
                                        "dilution_law": finance_era.gate_open("rule_foreign_ownership_dilution", label)}, self.key)

    # ---------------------------------------------------------------------------------------------------- G7: commodity markets
    def cmd_levers(self, world, label: str, good: str) -> dict:
        L = lambda p: float(lever(world, p, label))       # noqa: E731
        return {"depth": L("finance.cmd.depth"), "kappa": L("finance.cmd.kappa"), "waste": L("finance.cmd.waste"),
                "advance_rate": L("finance.cmd.advance_rate"), "storage_cost": L("finance.cmd.storage_cost"),
                "selective_margin": L("finance.cmd.selective_margin"), "corner_mult": L("finance.cmd.corner_mult"),
                "ban": L(f"finance.cmd.{good}.ban") > 0.5, "scheme": L(f"finance.cmd.{good}.scheme") > 0.5,
                "floor": L(f"finance.cmd.{good}.floor"), "ceiling": L(f"finance.cmd.{good}.ceiling"),
                "stock_months": L(f"finance.cmd.{good}.stock_months"), "fund": L(f"finance.cmd.{good}.fund")}

    def step_commodities(self, world, tick: Tick) -> None:
        """D22 G7, monthly: traders' stocks by competitive storage, futures positions and corners, buffer-stock schemes and Salant attacks,
        commodity credit and a speculation index. Shadow: the commodities kit's prices stay live; this publishes `finance.commodities`."""
        import numpy as np
        from .. import commodity_market as cm
        label = tick.label
        par = cm.load_params()
        drv = ((world.state.get("drivers") or {}).get("month") or {}).get("prices") or {}
        hedge = (world.state.get("exchanges") or {}).get("hedge") or {}
        base36 = ((world.state.get("commodities") or {}).get("month") or {}).get("base_price") or {}
        selective = float((self.rbk.get("instruments") or {}).get("selective", 0) or 0)
        rng = np.random.default_rng([int(getattr(world, "seed", 0) or 0), tick.year, tick.month, 227])
        out, events, credit, spec = {}, [], 0.0, 0.0
        for g, good in par["goods"].items():
            p = drv.get(good["price"])
            if p is None:
                continue
            p = float(p)
            h = hedge.get(good["price"]) or {}
            if h.get("damp"):                                  # the growers' hedged price (A-EX8), as the commodities kit applies it
                p = float(h["ref"]) + (p - float(h["ref"])) * (1.0 - float(h["damp"]))
            lev = self.cmd_levers(world, label, g)
            lev["carry"] = lev["advance_rate"] + lev["storage_cost"] + lev["selective_margin"] * selective
            st = self.cmd.setdefault(g, {"hist": [], "stock": 0.0, "top": float(par["futures"]["top_mean"]), "scheme": None,
                                         "suspended_until": None})
            st["hist"] = (st["hist"] + [p])[-12:]
            ref = sum(st["hist"]) / len(st["hist"])
            r = p / ref
            q = float(good["crop_t"]) / 12.0
            sto = cm.storage(st["stock"], r, q, lev, par)
            st["stock"] = sto["stock"]
            stock_value = sto["stock"] * good["value_per_t"] * sto["price"] / 1e5               # value per tonne is at the 12-month reference price
            credit += stock_value * float(par["storage"]["bank_share"])
            trend = (st["hist"][-1] / st["hist"][0] - 1.0) if len(st["hist"]) > 1 else 0.0
            susp = bool(st["suspended_until"] and label <= st["suspended_until"])
            fu = cm.futures(good, label, r, trend, sto["stock"] / q, lev["carry"], st["top"], lev, par,
                            float(rng.standard_normal()), float(rng.random()), susp)
            st["top"] = fu["top"]
            if fu["corner"]:
                y, m = tick.year + (tick.month // 12), tick.month % 12 + 1
                st["suspended_until"] = f"{y:04d}-{m:02d}"
                events.append({"label": label, "kind": "corner", "good": g,
                               "text": f"A corner in {g.replace('_', ' ')} futures on the Cochin Commodity Exchange: one operator holds "
                                       f"{100 * fu['top']:.0f}% of the speculative interest; the exchange suspends the contract and raises margins."})
            spec += fu["oi_speculators"] * good["value_per_t"] / 1e5
            # a scheme (A-FS-K4): base = the commodities kit's 36-month base where it publishes one, else the 12-month mean
            b36 = float(base36.get(g) or ref)
            sc_ev = {}
            if lev["scheme"]:
                if st["scheme"] is None:
                    st["scheme"] = cm.new_scheme(lev, q)
                    st["scheme"]["since"] = label
                rb = p / b36
                exp_b = rb * (1.0 + trend)                     # the market expects the 12-month trend to carry on a year
                sc_ev = cm.scheme_step(st["scheme"], rb, exp_b, q, good["value_per_t"], lev, par)
                if sc_ev:
                    sc_ev.update({"label": label, "good": g})
                    events.append(dict(sc_ev, text=f"The {g.replace('_', ' ')} buffer-stock scheme collapses ({sc_ev['kind'].replace('_', ' ')})."))
            out[g] = {"price_live": p, "ref_12m": ref, "rel": r, "storage_price_rel": sto["price"], "expected_rel": sto["expected"],
                      "stock_t": sto["stock"], "stock_months": sto["stock"] / q, "stockout": sto["stockout"],
                      "stock_value": stock_value, "carry": lev["carry"], "futures": fu, "scheme": st["scheme"]}
        world.put("finance.commodities", {"label": label, "unit": "Rs lakh; tonnes", "goods": out, "stock_credit": credit,
                                          "speculative_interest": spec, "selective_step": selective, "events": events}, self.key)

    # ---------------------------------------------------------------------------------------------------- G6: the stock market
    def mkt_levers(self, world, label: str) -> dict:
        L = lambda p: float(lever(world, p, label))       # noqa: E731
        return {"premium": L("finance.mkt.premium"), "growth": L("finance.mkt.growth"), "bond_yield": L("finance.mkt.bond_yield"),
                "mood": {"beta": L("finance.mkt.beta"), "sigma": L("finance.mkt.sigma")}, "crash_base": L("finance.mkt.crash_base"),
                "controller_discount": L("finance.mkt.controller_discount"), "turnover_base": L("finance.mkt.turnover_base"),
                "basket_float": L("finance.mkt.basket_float"), "scandal_base": L("finance.mkt.scandal_base")}

    def mkt_payouts(self, label: str) -> dict:
        """Each named listed company's Lintner target payout, by its ultimate controller's owner class (A-FS-C5; dispersed -> public)."""
        from .. import companies as co
        from .. import register as rg
        lint = co.load_params()["lintner"]
        an = rg.analyse(self.register, label)
        out = {}
        for e, v in self.register.entities.items():
            if v.get("listed"):
                by = (an["controller"].get(e) or {}).get("by")
                cls = self.register.owners.get(by, {}).get("class", "public") if by else "public"
                out[e] = float(lint.get(cls, lint["public"])["payout"])
        return out

    def step_market(self, world, tick: Tick) -> None:
        """D22 G6, monthly: prices (fundamental x mood), the chain-linked index, issues from the G2 accounts in December, float, holders,
        turnover and scandal hazards. Shadow: the exchanges kit's index stays the live one; this publishes `finance.market` only."""
        import numpy as np
        from .. import finance_era
        from .. import register as rg
        from .. import stock_market as sm
        label = tick.label
        if not finance_era.gate_open("stock_exchange_first", label) or self.register is None:
            return
        par, lev = sm.load_params(), self.mkt_levers(world, label)
        par = dict(par, crash=dict(par["crash"], base=lev["crash_base"]))
        rng = np.random.default_rng([int(getattr(world, "seed", 0) or 0), tick.year, tick.month, 226])
        kit = (world.state.get("exchanges") or {}).get("month") or {}
        kit_list = int(kit.get("listings") or 32)
        paper = ((world.state.get("finance") or {}).get("rbk") or {}).get("paper_market") or {}
        by = float(paper.get("yield") or lev["bond_yield"])
        if not self.market:
            opening = self.accounts
            if not opening:                                    # before G2's first December: the opening balance sheets (A-FS-M2)
                from .. import companies as co
                an0 = rg.analyse(self.register, label, float(lever(world, "finance.control.threshold_listed", label)),
                                 float(lever(world, "finance.control.threshold_unlisted", label)))
                opening = co.opening_accounts(self.register, an0, co.load_params(), self.co_levers(world, label))
            self.market = sm.open_book(self.register, opening, kit_list, float(kit.get("index") or 100.0), by, lev, par,
                                       self.mkt_payouts(label))
        book = self.market
        events, issues = [], []
        controlled = finance_era.gate_open("rule_capital_issues_control", label)
        if tick.month == 12 and self.accounts:
            for e in book["named"]:
                amt = float((self.accounts.get(e) or {}).get("issued") or 0.0)
                if amt > 0:
                    rec = sm.issue(book, e, amt, controlled, lev, par)
                    if rec:
                        issues.append(rec)
            sm.set_dividends(book, self.accounts, kit_list, par, self.mkt_payouts(label))
        rec = sm.month_step(book, by, lev, par, float(rng.standard_normal()), float(rng.random()), float(rng.random()))
        if rec["crash"]:
            events.append({"label": label, "kind": "crash", "text": f"Shares fall {100 * rec['fall']:.0f}% in a month on the Cochin Stock Exchange."})
        an = rg.analyse(self.register, label, float(lever(world, "finance.control.threshold_listed", label)),
                        float(lever(world, "finance.control.threshold_unlisted", label)))
        integ = {}
        for i, o in enumerate(an["owners"]):
            for k, e in enumerate(an["entities"]):
                if e in book["shares"] and an["U"][i, k] > 1e-9:
                    integ.setdefault(e, {})[o] = float(an["U"][i, k])
        floats = sm.float_shares(integ, par, lev["basket_float"])
        to = sm.turnover(book, floats, lev["turnover_base"], float(par["turnover"]["k"]))
        book["turnover_12m"] = (book["turnover_12m"] + [to])[-12:]
        # scandal or corner (A-FS-M7): monthly hazard; the company is the named share with the largest float turnover x wedge
        haz = lev["scandal_base"] / 12.0 * (1.0 + 3.0 * book["mood"]["n_c"])
        if rng.random() < haz:
            named = [e for e in book["named"] if e in book["shares"]]
            w = np.array([book["shares"][e]["units"] * book["shares"][e]["price"] * (floats.get(e, 0.0) + 0.05)
                          * (1.0 + float((an["wedge"].get(e) or 0.0) if isinstance(an.get("wedge"), dict) else 0.0)) for e in named])
            e = named[int(rng.choice(len(named), p=w / w.sum()))] if w.sum() > 0 else None
            if e:
                events.append({"label": label, "kind": "scandal", "entity": e,
                               "text": f"A cornering of {book['shares'][e]['name']} shares is alleged on the Cochin exchange; the RBK opens an inquiry."})
        book["events"] = (book["events"] + events)[-24:]
        gdp = sum(float(v) for v in ((world.state.get("accounts") or {}).get("year") or {}).get("output", {}).get("by_sector", {}).values())
        cap = rec["value"]
        n_list = len(book["named"]) + book["shares"][sm.BASKET]["listings"]
        world.put("finance.market", {
            "label": label, "unit": "Rs lakh", "index": round(rec["index"], 4), "kit_index": kit.get("index"),
            "cap": round(cap, 3), "cap_gdp": round(cap / gdp, 5) if gdp else None, "listings": n_list, "kit_listings": kit_list,
            "bond_yield": by, "dividend_yield": round(sum(s["dividend"] for s in book["shares"].values()) / max(cap, 1e-9), 5),
            "mood": {"x": round(rec["x"], 5), "trend_share": round(rec["n_c"], 4), "crash_hazard": round(rec["hazard"], 5)},
            "drawdown_12m": round(sm.drawdown_12m(book["hist"]), 4),
            "turnover_month": round(to, 3), "turnover_ratio_12m": round(sum(book["turnover_12m"]) / max(cap, 1e-9), 4),
            "shares": {e: {"name": s["name"], "price": round(s["price"], 5), "value": round(s["units"] * s["price"], 3),
                           "dividend": round(s["dividend"], 3), "float": round(floats.get(e, 0.0), 4)} for e, s in book["shares"].items()},
            "holders": {k: round(v, 3) for k, v in sm.holders(book, integ, par, lev["basket_float"]).items()},
            "issues": issues, "controlled_issues": controlled, "events": events}, self.key)

    # ---------------------------------------------------------------------------------------------------- G4: households
    def hh_levers(self, world, label: str) -> dict:
        names = {"repay": "finance.hh.repay", "reach_el": "finance.hh.reach_elasticity", "offices_ref": "finance.hh.offices_ref",
                 "coop_reach0": "finance.hh.coop_reach0", "own_draw": "finance.hh.own_draw", "debt_line": "finance.hh.debt_line",
                 "ltv": "finance.hh.ltv", "beta": "finance.hh.beta", "d0": "finance.inf.d0", "c0": "finance.inf.c0", "m0": "finance.inf.m0",
                 "r_opp": "finance.inf.r_opp", "inf_cap": "finance.inf.cap", "kuri_share": "finance.kuri.share",
                 "kuri_kappa": "finance.kuri.kappa", "kuri_cap": "finance.kuri.cap", "kuri_firms": "finance.kuri.firms",
                 "kuri_fail": "finance.kuri.fail", "kuri_fail_slope": "finance.kuri.fail_slope", "kuri_firm_size": "finance.kuri.firm_size",
                 "usd_oz": "finance.gold.usd_oz", "gold_duty": "finance.gold.duty", "land_el": "finance.land.credit_elasticity",
                 "rent_yield": "finance.land.rent_yield"}
        return {k: float(lever(world, p, label)) for k, p in names.items()}

    def offices_by_division(self, P) -> "np.ndarray":
        import numpy as np
        from .. import hh_finance as hf
        divs = hf.load_params()["divisions"]
        pop = P.sum(axis=(1, 2, 3))
        out = np.zeros(len(divs))
        for x in (self.bank_book or {"banks": {}})["banks"].values():
            if not x.get("alive"):
                continue
            if x["division"] in divs:
                out[divs.index(x["division"])] += x["branches"]
            else:                                              # the small-bank bin: spread by population
                out += x["branches"] * pop / max(pop.sum(), 1e-9)
        return out / np.maximum(pop / 1e5, 1e-9)

    def step_households(self, world, tick: Tick) -> None:
        """D22 G4. Monthly: sum the year's household saving, unmet need (with its cells) and income. December: the balance-sheet year."""
        import numpy as np
        from .. import finance_era
        from .. import hh_finance as hf
        he = getattr(world, "by_key", {}).get("households")
        cv = getattr(he, "cells_view", None)
        hm = (world.state.get("households", {}) or {}).get("month")
        led = getattr(getattr(world, "by_key", {}).get("ledger"), "ledger", None)
        if cv is None or not hm or led is None or getattr(he, "dep", None) is None:
            return
        P, Y = np.asarray(cv[0], float), np.asarray(cv[1], float)
        par = hf.load_params()
        st = self.hh
        if "acc" not in st:
            st["acc"] = {"saving": 0.0, "need": 0.0, "need_w": np.zeros_like(P), "income": np.zeros_like(P)}
        acc = st["acc"]
        acc["saving"] += float((hm.get("flows") or {}).get("saving_lakh", 0.0))
        acc["need"] += float(hm.get("unmet_need_lakh", 0.0) or 0.0)
        acc["need_w"] = acc["need_w"] + np.asarray(he.unmet_months, float) * P
        acc["income"] = acc["income"] + Y
        if "sheet" not in st:
            st["sheet"] = hf.open_sheet(P, Y, par, np.asarray(he.dep, float), led.balance("hh", "deposits", sub="coop"),
                                        led.balance("hh", "loans", sub="coop"))
            st["gold_price"] = None
        if tick.month != 12:
            return
        self.hh_year(world, tick, P, par, led, he, st)
        st["acc"] = {"saving": 0.0, "need": 0.0, "need_w": np.zeros_like(P), "income": np.zeros_like(P)}

    def hh_year(self, world, tick, P, par, led, he, st) -> None:
        import numpy as np
        from .. import drivers, finance_era
        from .. import hh_finance as hf
        label, lev = tick.label, self.hh_levers(world, tick.label)
        rng = np.random.default_rng([int(getattr(world, "seed", 0) or 0), tick.year, 224])   # private stream
        sh, acc = st["sheet"], st["acc"]
        a, d = sh["assets"], sh["debt"]
        sh["H"] = hf.households(P, par)
        Yy = acc["income"]
        # 1. revaluation: gold at the world price and the peg; land by farm output and formal credit
        try:
            inr = float(world.get("drivers.month", self.key)["inr_usd"])
        except Exception:
            inr = drivers.inr_usd(label)
        gp = lev["usd_oz"] * inr * (1.0 + lev["gold_duty"])
        g_ret = (gp / st["gold_price"] - 1.0) if st.get("gold_price") else 0.0
        a["gold"] *= (1.0 + g_ret)
        st["gold_price"] = gp
        out = (world.state.get("accounts", {}).get("year") or {}).get("output", {}).get("by_sector", {})
        farm = float(sum(out.get(k, 0.0) for k in ("rice_food", "plantations", "coconut_coir")))
        credit = led.balance("bank", "loans") + led.balance("coop", "loans")
        if st.get("farm_prev") and st.get("credit_prev"):
            l_ret = (farm / st["farm_prev"]) * (credit / st["credit_prev"]) ** lev["land_el"] - 1.0
            farm_fall = max(0.0, 1.0 - farm / st["farm_prev"])
        else:
            l_ret, farm_fall = 0.0, 0.0
        st["farm_prev"], st["credit_prev"] = farm, credit
        a["land"] *= (1.0 + l_ret)
        from . import land as _ld                             # K1 (D26 L-U7, A-LD-34): one land price, while land.links.finance_price is live
        _lm = _ld.read(world, tick.label, "finance_price")
        if _lm and _lm.get("price"):
            li = float(np.mean(_lm["price"]["index"][:4]))
            if st.get("land_k1_prev"):
                l_ret = li / st["land_k1_prev"] - 1.0
            st["land_k1_prev"] = li
        st["land_index"] = st.get("land_index", 100.0) * (1.0 + l_ret)
        # reach by division
        offices = self.offices_by_division(P)
        bank_reach = hf.access(offices, lev["offices_ref"])
        coop_loans = led.balance("coop", "loans")
        st.setdefault("coop_loans0", coop_loans or 1.0)
        coop_reach = np.full(len(par["divisions"]), min(1.0, lev["coop_reach0"] * coop_loans / st["coop_loans0"]))
        st.setdefault("bank_reach0", bank_reach.tolist())
        st.setdefault("coop_reach0", coop_reach.tolist())
        split = hf.source_split(par, bank_reach, coop_reach, np.array(st["bank_reach0"]), np.array(st["coop_reach0"]), lev["reach_el"])
        # 2. informal rates by division (Hoff-Stiglitz) and kuris
        lit = float((world.state.get("society", {}) or {}).get("literacy", 0.5) or 0.5)
        dflt = np.full(len(par["divisions"]), lev["d0"] * (1.0 + 3.0 * farm_fall))
        cap = lev["inf_cap"] if finance_era.gate_open("rule_moneylenders_act", label) else None
        r_mkt = hf.informal_rate(lev["r_opp"], dflt, np.full_like(dflt, lev["c0"] * (1.0 - lit)), lev["m0"] / (1.0 + 2.0 * bank_reach))
        r_inf = np.minimum(r_mkt, cap) if cap is not None else r_mkt
        kcap = lev["kuri_cap"] if finance_era.gate_open("rule_chitties_act", label) else None
        ku = hf.kuri(Yy, lev["r_opp"], r_inf, lev, rng, kcap)
        # 3. debt: run-down, routine re-lending in step with income, distress in D22 9.3's order
        inc_g = (Yy.sum() / st["income_prev"]) if st.get("income_prev") else 1.0
        st["income_prev"] = float(Yy.sum())
        routine = lev["repay"] * sum(d.values()) * inc_g        # by cell (pawn included: it is re-lent as the sources' mix)
        need = acc["need"] * acc["need_w"] / max(acc["need_w"].sum(), 1e-12) if acc["need_w"].sum() > 0 else np.zeros_like(P)
        land_frac = np.divide(a["land"], sum(a[k] for k in hf.REAL), out=np.zeros_like(P), where=sum(a[k] for k in hf.REAL) > 0)
        reach_cell = ((bank_reach + coop_reach) / 2.0)[:, None, None, None] * np.where(land_frac > 0.2, 1.0, 0.5)
        ds = hf.distress(need, sh, reach_cell, {"own_draw": lev["own_draw"], "debt_line": lev["debt_line"], "ltv": lev["ltv"]})
        interest = {}
        rates = {"government": 0.05, "coop": 0.06, "bank": float(((world.state.get("money", {}) or {}).get("credit") or {}).get("lending_rate", 0.06)),
                 "landlord": None, "agri_ml": None, "prof_ml": None, "trader": None, "relatives": 0.0, "kuri_others": None, "pawn": None}
        for src in list(d.keys()):
            r = rates.get(src)
            r_cell = (r_inf[:, None, None, None] * (0.8 if src == "landlord" else 1.0)) if r is None else r
            if src == "kuri_others":
                r_cell = ku["discount"][:, None, None, None]
            interest[src] = float((d[src] * r_cell).sum())
            d[src] = d[src] * (1.0 - lev["repay"])
            sp = split.get(src)
            if sp is not None:
                d[src] = d[src] + routine * sp[:, None, None, None]   # each cell re-borrows in step with its income, split by its division's reach
        f_share = {"bank": bank_reach / np.maximum(bank_reach + coop_reach, 1e-9), "coop": coop_reach / np.maximum(bank_reach + coop_reach, 1e-9)}
        for k in ("bank", "coop"):
            d[k] = d[k] + ds["formal"] * f_share[k][:, None, None, None]
        inf_w = {k: split[k] for k in hf.INFORMAL}
        iw = sum(inf_w.values())
        for k in hf.INFORMAL:
            d[k] = d[k] + ds["informal"] * (inf_w[k] / np.maximum(iw, 1e-9))[:, None, None, None]
        d["pawn"] = d.get("pawn", np.zeros_like(P)) * (1.0 - lev["repay"]) + ds["pawn"]
        a["land"] = a["land"] - ds["land_sold"]
        owner_k = par["classes"].index("owner")
        buyers = a["land"][:, :, :, owner_k]
        for di in range(P.shape[0]):
            sold = ds["land_sold"][di].sum()
            if sold > 0 and buyers[di].sum() > 0:
                a["land"][di, :, :, owner_k] += sold * buyers[di] / buyers[di].sum()
        # 4. portfolio of the year's saving (deposits are the households engine's memo; the flow is reported against it)
        pi = float(st.get("cpi_g", 0.0))
        mm = (world.state.get("money", {}) or {}).get("month") or {}
        cpi = float(mm.get("cpi_kerala", 0.0) or 0.0)
        if st.get("cpi_prev"):
            pi = cpi / st["cpi_prev"] - 1.0
        st["cpi_prev"], st["cpi_g"] = cpi, pi
        rr = {"deposits": lev["r_opp"] - pi, "coop": 0.05 - pi, "small_savings": 0.04 - pi, "chit": float(ku["discount"].mean()) - pi,
              "gold": g_ret, "land": l_ret + lev["rent_yield"], "lending": float(r_inf.mean()) - lev["d0"] - pi, "shares": 0.06 - pi}
        gates = {"deposits": float(bank_reach.mean()) / max(float(np.mean(st["bank_reach0"])), 1e-9), "coop": float(coop_reach.mean()) / max(float(np.mean(st["coop_reach0"])), 1e-9)}
        T = hf.portfolio_targets(par, rr, lev["beta"], gates)
        w = np.maximum(Yy, 0.0) ** 1.5
        S_cell = acc["saving"] * w / max(w.sum(), 1e-12)
        alloc = {}
        for j, inst in enumerate(hf.PORT):
            flow = S_cell * T[:, j][None, None, None, :]
            alloc[inst] = float(flow.sum())
            if inst in ("small_savings", "chit", "gold", "land", "coop", "shares"):
                a[inst] = a[inst] + flow
        a["deposits"] = np.asarray(he.dep, float).copy()
        a["lending"] = hf.lender_holdings(sh, par)
        # 5. outputs
        debt_tot = sum(d.values())
        assets_tot = sum(a[k] for k in hf.REAL + hf.FIN)
        net = assets_tot - debt_tot
        ws = hf.wealth_stats(np.maximum(net, 0.0), sh["H"], float(par["sigma_w"]))
        dsum = {k: float(v.sum()) for k, v in d.items()}
        dt = sum(dsum.values())
        informal_hh = sum(dsum[k] for k in hf.INFORMAL if par["sources"][k]["lender"] != "institution") + dsum.get("pawn", 0.0)
        H = sh["H"]
        world.put("finance.households", {
            "label": label, "unit": "Rs lakh", "households": float(H.sum()),
            "assets": {k: float(a[k].sum()) for k in hf.REAL + hf.FIN}, "debt_by_source": dsum,
            "debt_shares": {k: v / dt for k, v in dsum.items()} if dt else {},
            "by_class": {"households": hf.by_class(H), "assets": hf.by_class(assets_tot), "debt": hf.by_class(debt_tot),
                         "net_worth": hf.by_class(net), "debt_to_assets": [x / y if y else None for x, y in zip(hf.by_class(debt_tot), hf.by_class(assets_tot))]},
            "debt_per_household_rs": dt * 1e5 / max(float(H.sum()), 1e-9),
            "wealth": ws, "interest_paid": interest, "informal_claims": {"lent": float(a["lending"].sum()), "owed": informal_hh},
            "rates": {"informal_by_division": r_inf.tolist(), "informal_uncapped": r_mkt.tolist(), "kuri_discount": ku["discount"].tolist(), "moneylender_cap": cap},
            "kuri": {"turnover": ku["turnover"].tolist(), "failures": ku["failures"].tolist(), "subscriber_loss": float(ku["subscriber_loss"].sum())},
            "reach": {"bank": bank_reach.tolist(), "coop": coop_reach.tolist(), "offices_per_lakh": offices.tolist()},
            "distress": {k: float(v.sum()) for k, v in ds.items()}, "portfolio": alloc, "real_returns": rr,
            "gold": {"price_rs_oz": gp, "return": g_ret}, "land": {"index": st["land_index"], "return": l_ret},
            "ledger_gaps": {"coop_loans": led.balance("hh", "loans", sub="coop") - dsum.get("coop", 0.0),
                            "saving_vs_deposit_flow": alloc.get("deposits", 0.0)}}, self.key)

    # ---------------------------------------------------------------------------------------------------- G5: the RBK and the state's paper
    def rbk_levers(self, world, label: str) -> dict:
        L = lambda p: float(lever(world, p, label))       # noqa: E731
        return {"rule": L("finance.rbk.rule"), "target": L("finance.rbk.inflation_target"), "cover_target": L("finance.rbk.cover_target"),
                "stance": L("finance.rbk.stance"), "inspect_years": L("finance.rbk.inspect_years"), "detect_p": L("finance.rbk.detect_p"),
                "conn_line": L("finance.rbk.conn_line"), "min_capital": L("finance.rbk.min_capital"),
                "foreign_yield": L("finance.rbk.foreign_yield"), "cost_share": L("finance.rbk.cost_share"),
                "lolr_penalty": L("finance.rbk.lolr_penalty"), "coop_stat": L("finance.paper.coop_stat"),
                "ins_pf_flow": L("finance.paper.ins_pf_flow"), "small_savings": L("finance.paper.small_savings"),
                "v_bank": L("finance.paper.v_bank"), "v_hh": L("finance.paper.v_hh"),
                "yield_elasticity": L("finance.paper.yield_elasticity"), "omo": L("finance.paper.omo")}

    def step_rbk(self, world, tick: Tick) -> None:
        """D22 G5. Monthly: keep the year-ago figures. Quarterly: the domestic block's move. December: supervision, the paper market,
        repression revenue, the RBK's income statement and the external lenders. Shadow: publishes `finance.rbk` each quarter."""
        import numpy as np
        from .. import rbk_block as rb
        led = getattr(getattr(world, "by_key", {}).get("ledger"), "ledger", None)
        mm = (world.state.get("money", {}) or {}).get("month")
        sheet = (world.state.get("rbk", {}) or {}).get("sheet")
        if led is None or not mm or not sheet:
            return
        label, par, lev = tick.label, rb.load_params(), self.rbk_levers(world, tick.label)
        st = self.rbk
        if not st:
            ext0 = led.balance("gov", "gov_debt_ext")
            st.update({"inst": dict(par["opening"]), "hist": [], "moves": [], "last_paper": None,
                       "tranches": [{"lender": "row:legacy", "year": tick.year - 1, "amount": ext0, "outstanding": ext0, "rate": 0.045,
                                     "years": 25, "grace": 0, "grant": False}] if ext0 > 0 else []})
        # shadow: each quarter's move is a recommendation against the live settings (the RBK engine's bank rate); nothing accumulates,
        # because the World does not answer a shadow move (A-FS-R3)
        st["inst"]["bank_rate"] = float(mm.get("bank_rate", st["inst"]["bank_rate"]))
        out_now = (world.state.get("accounts", {}).get("year") or {}).get("output", {}).get("by_sector", {})
        snap = {"label": label, "cpi": float(mm["cpi_kerala"]), "loans": led.balance("bank", "loans"),
                "deposits": led.balance("bank", "deposits"), "coop_deposits": led.balance("coop", "deposits"),
                "output": float(sum(out_now.values())) if out_now else None}
        st["hist"] = (st["hist"] + [snap])[-13:]
        if tick.month % 3:
            return
        ago = st["hist"][0] if len(st["hist"]) == 13 else None
        infl = (snap["cpi"] / ago["cpi"] - 1.0) if ago else 0.0
        outs = [h["output"] for h in st["hist"] if h["output"]]
        out_g = (outs[-1] / outs[0] - 1.0) if len(outs) >= 2 and outs[0] and outs[-1] != outs[0] else st.get("out_g", 0.0)
        st["out_g"] = out_g
        credit_g = (snap["loans"] / ago["loans"] - 1.0) if ago and ago["loans"] else 0.0
        bb = self.bank_book or {"banks": {}}
        dep = sum(x["deposits"] for x in bb["banks"].values() if x.get("alive")) or 1.0
        hz = sum(x.get("hazard", 0.0) * 12 * x["deposits"] for x in bb["banks"].values() if x.get("alive")) / dep
        gb = (world.state.get("government", {}) or {}).get("budget") or {}
        mix = (gb.get("financing") or {}).get("mix") or {}
        monetised = float(mix.get("monetised", 0.0)) + float(mix.get("ways_and_means", 0.0))
        x = {"inflation": infl, "cover": float(sheet.get("cover_months", 0.0)), "credit_gap": credit_g - out_g,
             "stress": min(1.0, hz / 0.05), "financing": (st["last_paper"] or {}).get("shortfall_share", 0.0), "speculation": 0.0}
        gaps = rb.gaps_from(x, lev["target"], lev["cover_target"])
        options = rb.menu(par, st["inst"], label)
        w = rb.weights(par, monetised, lev["stance"])
        if lev["rule"] >= 0.5:
            move, scored = rb.choose_loss(gaps, options, par, w)
        else:
            move, scored = rb.choose_ladder(x, gaps, options, par), []
        year_moves = [m for m in st["moves"] if m["label"][:4] == label[:4]]
        fork = rb.is_fork(move, [m["move"] for m in year_moves])
        recommended = rb.apply(st["inst"], move)
        st["moves"] = (st["moves"] + [{"label": label, "move": move, "fork": fork}])[-40:]
        pub = {"label": label, "rule": "loss" if lev["rule"] >= 0.5 else "ladder", "inputs": x, "gaps": gaps, "weights": w,
               "menu": [m["id"] for m in options], "scored": scored, "move": move["id"], "fork": fork, "instruments": st["inst"],
               "recommended": recommended}
        if tick.month == 12:
            pub.update(self.rbk_december(world, tick, led, sheet, gb, mix, x, lev, par, st, ago))
        st["last_pub"] = pub
        world.put("finance.rbk", pub, self.key)

    def rbk_december(self, world, tick, led, sheet, gb, mix, x, lev, par, st, ago) -> dict:
        import numpy as np
        from .. import rbk_block as rb
        label = tick.label
        rng = np.random.default_rng([int(getattr(world, "seed", 0) or 0), tick.year, 225])     # private stream
        sup = rb.supervise(self.bank_book, lev, rng, tick.year) if self.bank_book else []
        output = float(sum(((world.state.get("accounts", {}).get("year") or {}).get("output", {}).get("by_sector", {})).values()) or 0.0)
        lend = float(((world.state.get("money", {}) or {}).get("credit") or {}).get("lending_rate", 0.06))
        coupon = float((gb.get("financing") or {}).get("rate", 0.04))
        hist0 = ago or st["hist"][0]
        f = {"ask": float(mix.get("market", 0.0)), "coupon": coupon, "yield": lend, "bank_deposits": led.balance("bank", "deposits"),
             "d_bank_deposits": led.balance("bank", "deposits") - hist0["deposits"], "bank_paper": led.balance("bank", "gov_debt_dom"),
             "d_coop_deposits": led.balance("coop", "deposits") - hist0["coop_deposits"], "output": output,
             "deficit": float(gb.get("deficit_lakh", 0.0) or 0.0)}
        paper = rb.paper_market(f, lev, st["inst"], label)
        gov = (world.state.get("accounts", {}).get("year") or {}).get("government", {})
        paper["actual"] = {"borrowing": gov.get("borrowing"), "monetised_in_budget": float(mix.get("monetised", 0.0))}
        st["last_paper"] = paper
        revenue = float(sum(v for v in (gov.get("revenue") or {}).values() if isinstance(v, (int, float))))
        rep = rb.repression({"yield": lend, "coupon": coupon, "paper_outside_rbk": led.balance("bank", "gov_debt_dom"),
                             "bank_reserves": led.balance("bank", "reserves"), "inflation": x["inflation"],
                             "currency": led.balance("rbk", "currency"), "revenue": revenue, "output": output})
        lolr = sum(b.get("lolr", 0.0) for b in (self.bank_book or {"banks": {}})["banks"].values())
        inc = rb.rbk_income({"coupon": coupon, "rbk_paper": led.balance("rbk", "gov_debt_dom"), "rbk_reserves": led.balance("rbk", "reserves"),
                             "lolr": lolr}, lev)
        rel = (world.state.get("foreign", {}) or {}).get("relations") or {}
        draw = float((gov.get("borrowing") or {}).get("row", 0.0) or 0.0)       # the year's realised foreign borrowing (accounts)
        ext = rb.external_year(st["tranches"], par, draw, rel, tick.year)
        ext["budget_external"] = float(mix.get("external", 0.0))
        ext["ledger_gap"] = led.balance("gov", "gov_debt_ext") - ext["outstanding"]
        plan = (gb.get("annual_plan") or {}).get("T")
        ext["plan_share_abroad"] = (ext["draw"] / float(plan)) if plan else None
        return {"supervision": sup, "paper_market": paper, "repression": rep, "rbk_income": inc, "external": ext}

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
                                    "coop": self.cdfi.get("coop"), "dfi": self.cdfi.get("dfi"),
                                    "failures_12m": self._failures_12m(label)}, self.key)

    def _failures_12m(self, label: str) -> list:
        """K3 F2, F8: tier-A failures (merged or liquidated) in the twelve months to `label`, with the bank's division and deposits."""
        y, m = int(label[:4]), int(label[5:7])
        ago = f"{y - 1:04d}-{m:02d}"
        banks = (self.bank_book or {}).get("banks") or {}
        return [{"label": e["label"], "bank": e.get("bank"), "division": (banks.get(e.get("bank")) or {}).get("division"),
                 "deposits": float(e.get("deposits") or 0.0), "kind": e["kind"]}
                for e in (self.bank_book or {}).get("events", []) if isinstance(e, dict) and e.get("kind") in ("merged", "liquidated")
                and str(e.get("label", "")) > ago]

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
                                                              "groups": self.groups, "bank_book": self.bank_book, "cdfi": self.cdfi,
                                                              "rbk": self.rbk, "hh": _plain(self.hh), "market": self.market, "cmd": self.cmd, "life": self.life}),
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
            self.rbk = d.get("rbk", {})
            self.market = d.get("market", {})
            self.cmd = d.get("cmd", {})
            self.life = d.get("life", {})
            self.hh = _unplain(d.get("hh", {}))
