"""Fiscal block (DESIGN section 4, packet E1-2): revenue heads, spending, debt and the budget document.

Revenue (A-EC23, A-EC24):  head_h(t) = head_h(t-1) (base_h(t) / base_h(t-1))^eps_h (effort_t / effort_{t-1}),
    base_h = sum_s w_hs VA_s (yaml ``bases``). Rates are calibrated at the calibration year (head / base), so that year's
    budget is reproduced exactly. Tax effort follows a gap-closing rule (yaml ``effort``).
Spending (A-EC25):  sovereign: head_k(t) = head_k(t-1) (nominal GDP_t / GDP_{t-1})^eps_k (1 + policy_k), with austerity
    above the debt ceiling; real: total revenue spending = Kerala's data share of NSDP, split by ``real_shares``.
    Interest = rate x debt(t-1) (A-EC26). Capital = committed canon items + a share of GDP.
Central transfers (A-EC27): none in sovereign mode (named switch ``sovereign.central_transfers``); in real mode
    f x India's nominal GDP x (Kerala pop / India pop) x (India income per head / Kerala income per head)^theta.
Debt: D(t) = D(t-1) + revenue spending + capital - revenue (everything the state borrows, nothing is hidden).
Budget document: ``Budget.inputs()`` is the dict ``legislature.Legislature.set_fiscal`` takes (lakh).
All arrays are (D,); money in Rs crore except in the document.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import yaml

from ..paths import SIM
from . import benchmark, inputs
from .. import me_calendar
from .state import SECTORS
from kerala_sim import yamlcache

PARAMS = SIM / "params" / "econ_fiscal.yaml"
IX = {s: j for j, s in enumerate(SECTORS)}
TAX = ("land revenue", "customs, excise and stamps", "income and sales taxes")
SOE = "state enterprises"
LEASE = "Periyar lease"


def load_params() -> dict:
    return yamlcache.load(PARAMS)


def bases(par: dict, va: np.ndarray, state_share: float = 1.0) -> dict:
    """{head: (D,)} tax base from value added (D, S), current prices."""
    out = {}
    for h, w in par["bases"].items():
        wv = np.zeros(len(SECTORS))
        for s, x in w.items():
            wv[IX[s]] = x
        out[h] = va @ wv * (state_share if h == SOE else 1.0)
    return out


@dataclass
class FiscalCal:
    mode: str
    par: dict
    year: int
    base0: dict                      # head -> (D,) base at calibration
    head0: dict                      # head -> (D,) revenue at calibration (crore)
    spend0: dict                     # spending head -> crore (sovereign)
    debt0: float
    rate0: float
    gdp0: float
    state_share: float
    ct_f: float = 0.0                # real-mode transfer pool factor
    ct_theta: float = 1.0


@dataclass
class FiscalState:
    year: int
    head: dict                       # revenue head -> (D,)
    spend: dict                      # spending head -> (D,)
    interest: np.ndarray
    capital: np.ndarray
    capital_items: dict
    debt: np.ndarray
    effort: np.ndarray
    base: dict
    ct: np.ndarray
    gap: np.ndarray
    gdp: np.ndarray
    notes: dict = field(default_factory=dict)

    @property
    def tax(self):
        return sum(self.head[h] for h in TAX)

    @property
    def revenue(self):
        return self.tax + self.head[SOE] + self.head.get(LEASE, 0.0) + self.ct

    @property
    def rev_spend(self):
        return sum(self.spend.values()) + self.interest

    @property
    def overall(self):
        """Overall balance (surplus +), after capital."""
        return self.revenue - self.rev_spend - self.capital

    def gov_consumption(self, par):
        nc = set(par["non_consumption"])
        return sum(v for k, v in self.spend.items() if k not in nc)


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _committed(par: dict, year: int) -> dict:
    """Committed capital items for ``year``; "(1st of 10 instalments)" counts up from the item's first year."""
    out = {}
    for k, v in par["capital"]["committed"].items():
        if v["from"] <= year <= v["to"]:
            out[k.replace("1st", _ordinal(year - v["from"] + 1))] = v["crore"]
    return out


# ------------------------------------------------------------------------------------------- calibration
def calibrate_sovereign(bm=None, par: dict | None = None, D: int = 1) -> tuple[FiscalCal, FiscalState]:
    """Calibrated on the approved ME 1124 budget (benchmark canon). Reproduces it exactly in ``budget(1948)``."""
    par = par or load_params()
    bm = bm or benchmark.build()
    b = bm.canon["budget"]
    lakh = lambda d: {k: v / 100 for k, v in d.items()}           # noqa: E731
    rev, exp = lakh(b["revenue"]), lakh(b["expenditure"])
    va = np.tile(bm.state["gva_nat"][0], (D, 1))
    sh = par["sovereign"]["state_enterprise_share"]
    base0 = bases(par, va, sh)
    head0 = {h: np.full(D, rev[h]) for h in (*TAX, SOE, LEASE)}
    spend = {k: np.full(D, v) for k, v in exp.items() if k != "interest"}
    debt0 = par["debt"]["sovereign_start_crore"]
    rate0 = exp["interest"] / debt0
    cap_items = {k: np.full(D, v / 100) for k, v in b["capital"].items()}
    gdp0 = np.full(D, float(va[0].sum()))
    cal = FiscalCal("sovereign", par, 1948, base0, head0, {k: v[0] for k, v in spend.items()}, debt0, rate0, gdp0[0], sh)
    fs = FiscalState(1948, head0, spend, np.full(D, exp["interest"]), np.full(D, sum(cap_items.values())), cap_items,
                     np.full(D, debt0), np.ones(D), base0, np.zeros(D), np.zeros(D), gdp0)
    fs.gap = (fs.rev_spend + fs.capital - fs.revenue) / fs.revenue
    return cal, fs


def india_pop(year: int) -> float:
    from .drivers import _interp
    return _interp(inputs.series("SP.POP.TOTL", "IND"), year) / 1e3          # thousand


def india_gdp_crore(year: int) -> float:
    """India's nominal GDP, Rs crore (WDI US$ x INR/USD)."""
    from .drivers import _fx, _interp
    return _interp(inputs.series("NY.GDP.MKTP.CD", "IND"), year) * _fx(year) / 1e7


def transfer_pool(par: dict, year: int, pop_k: float, gdp_k: float) -> float:
    """Unscaled central transfer pool for Kerala (A-EC27): India GDP x pop share x income-gap^theta."""
    r = par["real"]
    gdp_i = india_gdp_crore(year)
    pc_i, pc_k = gdp_i / india_pop(year), gdp_k / pop_k
    return gdp_i * (pop_k / india_pop(year)) * max(0.3, pc_i / pc_k) ** r["transfer_theta"]


def calibrate_real(year: int, va: np.ndarray, pop: float, par: dict | None = None, D: int = 1,
                   govt_total: float | None = None) -> tuple[FiscalCal, FiscalState]:
    """Real Kerala at ``year`` (1960-61): the tax total, non-tax revenue and revenue spending are the digest's."""
    par = par or load_params()
    r = par["real"]
    tax = float(inputs.series("state_total_tax_revenue", "KERALA")[year])
    nontax = float(inputs.series("state_non_tax_revenue", "KERALA")[year])
    rexp = float(inputs.series("state_revenue_expenditure", "KERALA")[year]) if govt_total is None else govt_total
    gdp0 = float(va.sum())
    sh = r["state_enterprise_share"]
    base0 = bases(par, np.tile(va, (D, 1)), sh)
    own_nt = nontax * r["own_nontax_share"]
    head0 = {h: np.full(D, tax * r["tax_split"][h]) for h in TAX}
    head0[SOE] = np.full(D, own_nt)
    ct0 = nontax - own_nt
    pool = transfer_pool(par, year, pop, gdp0)
    f = ct0 / pool
    debt0 = par["debt"]["real_start_share_of_nsdp"] * gdp0
    rate0 = real_rate(par, year)
    interest = rate0 * debt0
    rs = par["real_shares"]
    tot_sh = sum(rs.values())
    spend = {k: np.full(D, (rexp - interest) * v / tot_sh) for k, v in rs.items()}
    cap = par["capital"]["real_ratio_of_gdp"] * gdp0
    cal = FiscalCal("real", par, year, base0, head0, {k: v[0] for k, v in spend.items()}, debt0, rate0, gdp0, sh, f,
                    r["transfer_theta"])
    fs = FiscalState(year, head0, spend, np.full(D, interest), np.full(D, cap), {"capital outlay": np.full(D, cap)},
                     np.full(D, debt0), np.ones(D), base0, np.full(D, ct0), np.zeros(D), np.full(D, gdp0))
    fs.gap = (fs.rev_spend + fs.capital - fs.revenue) / fs.revenue
    return cal, fs


def real_rate(par: dict, year: int) -> float:
    from .drivers import _interp
    d = par["debt"]
    lend = _interp(inputs.series("FR.INR.LEND", "IND"), max(year, 1960)) / 100
    lo, hi = d["real_rate_clip"]
    return float(np.clip(d["real_rate_mult"] * lend, lo, hi))


# ------------------------------------------------------------------------------------------- one year
def step(cal: FiscalCal, fs: FiscalState, year: int, va: np.ndarray, pop: float, rev_spend_total: np.ndarray | None = None,
         policy: dict | None = None, soe_return: np.ndarray | None = None, state_share: float | None = None,
         gov_consumption: np.ndarray | None = None) -> FiscalState:
    """Advance one year. ``va`` (D, S) current-price value added this year. ``rev_spend_total`` (D,) in real mode
    (the data share x GDP). ``policy``: ``tax_mult`` {head: x}, ``spend_growth`` {head: share}, ``capital_extra`` crore."""
    par, pol = cal.par, policy or {}
    gdp = va.sum(axis=1)
    g = gdp / fs.gdp
    # tax effort (from last year's gap)
    ef = par["effort"]
    ms = ef["max_step"]
    effort = fs.effort * np.clip(1 + ef["phi"] * np.clip(fs.gap, -0.2, 0.2), 1 - ms, 1 + ms)
    base = bases(par, va, cal.state_share if state_share is None else state_share)
    head = {}
    for h in (*TAX, SOE):
        eps = par["buoyancy"][h]
        step_ = (base[h] / fs.base[h]) ** eps
        head[h] = fs.head[h] * step_ * ((effort / fs.effort) if h in TAX else 1.0) * pol.get("tax_mult", {}).get(h, 1.0)
    if soe_return is not None:
        head[SOE] = soe_return
    if LEASE in fs.head:
        head[LEASE] = fs.head[LEASE]
    # debt, interest
    d = par["debt"]
    if cal.mode == "sovereign":
        rate = min(d["sovereign_rate_cap"], cal.rate0 + d["sovereign_rate_drift"] * (year - cal.year))
    else:
        rate = real_rate(par, year)
    interest = rate * fs.debt
    if pol.get("interest_crore") is not None:                      # A-FL-5b (T-0104): the government's planned debt service, one owner
        interest = np.full_like(gdp, float(pol["interest_crore"]))
    # spending
    spend = {}
    if cal.mode == "real":
        rs = par["real_shares"]
        tot = sum(rs.values())
        for k, v in rs.items():
            spend[k] = (rev_spend_total - interest) * v / tot
        ct = cal.ct_f * np.array([transfer_pool(par, year, pop, float(x)) for x in gdp])
    else:
        over = fs.debt / gdp > par["debt_ceiling"]
        W = pol.get("wages")                                          # D21 F4 (A-PF-7): the payroll's wage bill by head, Rs crore, live
        Wp = pol.get("wages_prev") or W
        for k, v in fs.spend.items():
            eps = par["spend_eps"].get(k, 1.0)
            if year >= int(par.get("spend_eps_scale_from", 9999)):      # T-0076 item 4 (A-FI-eps): refit against the approved ME 1126-1127 heads, native years only (the approved years must not move)
                eps *= float(par.get("spend_eps_scale", 1.0))
            gr = g ** eps * (1 + pol.get("spend_growth", {}).get(k, 0.0)) * np.where(over, 1 - par["austerity"], 1.0)
            if W and k in W:                                          # A-PF-7: head = this year's wage bill + last year's non-wage part grown as the head grew
                nw = np.maximum(v - float(Wp.get(k, W[k])), float(pol.get("nonwage_floor", 0.1)) * v)
                spend[k] = float(W[k]) + nw * gr * float((pol.get("nonwage_mult") or {}).get(k, 1.0))     # A-PF-10: a sub-head lever's change this year
            else:
                spend[k] = v * gr
        if gov_consumption is not None and not W:                     # A-PF-7: with live wages the budget sets G (next year's share, as the ledger does: A-LG3)
            nc = set(par["non_consumption"])
            cons = sum(v for k, v in spend.items() if k not in nc)
            for k in spend:
                if k not in nc:
                    spend[k] = spend[k] * gov_consumption / cons
        ct = np.zeros_like(gdp) if not par["sovereign"]["central_transfers"] else fs.ct * g
    # capital
    items = {}
    if cal.mode == "sovereign":
        for k, v in _committed(par, year).items():
            items[k] = np.full_like(gdp, v)
        items["public capital outlay"] = par["capital"]["ratio_of_gdp"] * gdp
    else:
        items["capital outlay"] = par["capital"]["real_ratio_of_gdp"] * gdp
    if pol.get("capital_extra"):
        items["policy capital"] = np.full_like(gdp, pol["capital_extra"])
    capital = sum(items.values())
    new = FiscalState(year, head, spend, interest, capital, items, fs.debt, effort, base, ct, fs.gap, gdp)
    deficit = -new.overall
    new.debt = fs.debt + deficit
    new.gap = (new.rev_spend + new.capital - new.revenue) / new.revenue
    return new


# ------------------------------------------------------------------------------------------- document
@dataclass
class Budget:
    year: int
    label: str
    revenue: dict          # head -> Rs lakh
    expenditure: dict
    capital: dict
    notes: str = ""

    @property
    def revenue_total(self):
        return sum(self.revenue.values())

    @property
    def expenditure_total(self):
        return sum(self.expenditure.values())

    @property
    def capital_total(self):
        return sum(self.capital.values())

    @property
    def surplus_revenue_account(self):
        return self.revenue_total - self.expenditure_total

    @property
    def overall(self):
        return self.surplus_revenue_account - self.capital_total

    def inputs(self) -> dict:
        """The dict ``Legislature.set_fiscal(year, inputs)`` takes (unit lakh)."""
        return {"label": self.label, "revenue": self.revenue_total, "expenditure": self.expenditure_total,
                "heads": dict(self.revenue), "unit": "lakh", "source": f"econ engine {self.label}"}

    def to_json(self) -> dict:
        return {"year": self.year, "label": self.label, "revenue": self.revenue, "expenditure": self.expenditure,
                "capital": self.capital, "revenue_total": self.revenue_total, "expenditure_total": self.expenditure_total,
                "capital_total": self.capital_total, "surplus_revenue_account": self.surplus_revenue_account,
                "overall": self.overall}

    def text(self) -> str:
        rows = [f"Kerala budget {self.label} (Rs lakh)", "Revenue"]
        rows += [f"  {k:<58}{v:>10,.1f}" for k, v in self.revenue.items()]
        rows += [f"  {'total':<58}{self.revenue_total:>10,.1f}", "Revenue expenditure"]
        rows += [f"  {k:<58}{v:>10,.1f}" for k, v in self.expenditure.items()]
        rows += [f"  {'total':<58}{self.expenditure_total:>10,.1f}", "Capital"]
        rows += [f"  {k:<58}{v:>10,.1f}" for k, v in self.capital.items()]
        rows += [f"  {'total':<58}{self.capital_total:>10,.1f}",
                 f"Surplus on revenue account {self.surplus_revenue_account:,.1f}; overall {self.overall:+,.1f}"]
        return "\n".join(rows)


def budget(fs: FiscalState, draw: int = 0) -> Budget:
    """The budget document from a fiscal state (draw ``draw``), in Rs lakh. Label = Malayalam Era year of the budget."""
    L = lambda x: float(np.asarray(x)[draw]) * 100          # noqa: E731
    rev = {h: L(v) for h, v in fs.head.items()}
    if float(np.asarray(fs.ct)[draw]) > 0:
        rev["central transfers"] = L(fs.ct)
    exp = {k: L(v) for k, v in fs.spend.items()}
    exp["interest"] = L(fs.interest)
    cap = {k: L(v) for k, v in fs.capital_items.items()}
    return Budget(fs.year, me_calendar.fiscal_label(fs.year), rev, exp, cap)    # = f"ME {year - 824}" (T-0080)
