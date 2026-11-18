"""The yearly loop that joins the economic engine's blocks (packets E1-1 to E1-6):

    production (capacity, TFP, prices, the closure)  ->  fiscal (budget, debt)  ->  migration (remittances)
    ->  external (trade, balance of payments, reserves)  ->  labour  ->  households  ->  accounts (SAM-lite, stock-flow)

Two modes (DESIGN section 1). ``real``: Kerala inside India, calibrated on 1960-61, drivers are the real paths, used for
backtests. ``sovereign``: the approved 1948 benchmark, no central transfers, the Reserve Bank of Kerala's peg; fiscal
spending, investment, remittances and the external financing feed back into production through the ``Drivers``
overrides, one year late (a year's decisions are set by the year before). Every identity of ``accounts.py`` is checked
every year; a broken one raises.

Draws: production, fiscal, external, labour and households run on all D draws (arrays with D first). The firms engine
and the household communities run once (draw 0) and are broadcast (A-EC39).
"""
from __future__ import annotations

import copy
import dataclasses
import json
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import yaml

from ..paths import SIM
from . import accounts, benchmark, external, firms2, fiscal, households, inputs, labour, migration, production, world_link
from . import ledger as ledger_mod
from .drivers import _ser, _trend, drivers
from .state import SECTORS, EconState
from kerala_sim import yamlcache

PARAMS = SIM / "params" / "econ_pipeline.yaml"
IX = {s: j for j, s in enumerate(SECTORS)}
H, F, SE, B, G, W = range(6)
FSVC = "foreign service, dues, Reserve Bank (5 missions)"
CROP_SECTORS = ("rice_food", "cashew", "coconut_coir")   # A-EC-G5 (T-0091): the sectors econ_m's harvest index moves


class PlanError(Exception):
    """plan() was called while the previous planned year was never closed (T-0051 item 2)."""


def load_params() -> dict:
    return yamlcache.load(PARAMS)


def literacy(mode: str, year: int, pp: dict, par: dict) -> float:
    """Kerala literacy as a fraction (data from 1961; the sovereign path is linear from its 1948 value to the 1961 data)."""
    lit = float(_trend(_ser("literacy_rate_persons", "KERALA"), max(year, 1961), 95.0)) / 100
    if mode == "sovereign" and year < 1961:
        a = pp["literacy"]["sov_1948"]
        return a + (float(_trend(_ser("literacy_rate_persons", "KERALA"), 1961, 95.0)) / 100 - a) * (year - 1948) / 13
    return min(lit, pp["literacy"]["real_cap"])


def canon_pop_growth() -> float:
    k = json.loads(benchmark.KICKOFF.read_text(encoding="utf-8"))
    j = json.loads((benchmark.DEMOG / "jan1948.json").read_text(encoding="utf-8"))
    return sum(k["demography"]["jan1949"][d] for d in benchmark.DIVS) / sum(j[d] for d in benchmark.DIVS) - 1


def build_sam(f: dict) -> tuple[np.ndarray, np.ndarray]:
    """SAM-lite (D, 6, 6) and pre-routing net lending (D, 6) from the year's flows (Rs crore, arrays of shape (D,))."""
    D = len(f["Y"])
    sam = np.zeros((D, 6, 6))
    flows = [
        (F, H, f["C"] + f["T_ind"]), (G, H, f["T_dir"]),
        (H, F, f["Y"] - f["g_wages"] - f["rp"] - f["soe"]), (G, F, f["T_ind"] + f["soe"]),
        (W, F, f["M"]), (F, W, f["X"]),
        (H, G, f["g_wages"]), (F, G, f["Gc"] - f["g_wages"] + f["K_g"]),
        (B, G, f["interest"] - f["fi"]), (W, G, f["fi"] + f["fsvc"]), (H, B, f["interest"] - f["fi"]),
        (H, G, f["other_tr"]), (G, W, f["lease"] + f["ct"]), (H, W, f["remit"]),
    ]
    for i, j, v in flows:
        sam[:, i, j] += v
    nl = sam.sum(axis=2) - sam.sum(axis=1)
    for i in (H, F, SE, G, W):
        pos = np.maximum(nl[:, i], 0.0)
        sam[:, B, i] += pos
        sam[:, i, B] += np.maximum(-nl[:, i], 0.0)
    return sam, nl


@dataclass
class Plan:
    """What plan() hands to the monthly block and to close(): the planned year's production core and budget."""
    year: int
    core0: object
    core: object
    fs: object
    fr: object
    Y: object
    pop: object


@dataclass
class Model:
    mode: str
    D: int
    seed: int
    policy: dict
    par: dict
    pp: dict
    cal: object
    core: object
    fcal: object
    fs: object
    ecal: object
    ex: object
    lab: object = None
    hh: object = None
    mig: object = None
    mpar: dict = None
    firm: dict = None
    firm_row: dict = None
    ov: dict = field(default_factory=dict)
    static_over: dict = field(default_factory=dict)
    nfa: np.ndarray = None
    prev_state: EconState = None
    community: np.ndarray = None
    states: dict = field(default_factory=dict)
    proposals: list = field(default_factory=list)
    lpar: dict = None
    rng: np.random.Generator = None
    rng_f: np.random.Generator = None
    gdp_real_lakh: float = 0.0
    p_hist: list = field(default_factory=list)
    base_Y: float = 0.0
    pop0: float = 0.0
    priv0: float = 0.0
    survey: float = 1.0
    ledger: list = field(default_factory=list)
    ledger_notes: dict = field(default_factory=dict)
    last_plan: object = None

    # ------------------------------------------------------------------ construction
    @classmethod
    def new(cls, mode: str = "real", start: int | None = None, D: int = 1, seed: int = 0, policy: dict | None = None,
            par: dict | None = None, ledger: list | None = None) -> "Model":
        par = par or production.load_params()
        pp = load_params()
        if mode == "sovereign":
            import copy
            par = copy.deepcopy(par)
            par["mobility"]["delta"], par["tfp"]["gap0"] = pp["sovereign"]["delta"], pp["sovereign"]["gap0"]
        policy = policy or {}
        fpar, lpar = fiscal.load_params(), labour.load_params()
        rng = np.random.default_rng(seed)
        if mode == "real":
            start = start or 1960
            cal, core = production.calibrate(start, D, par)
            va = core.P * core.Y
            fcal, fs = fiscal.calibrate_real(start, va[0], core.macro["pop"], fpar, D)
            static = {}
        else:
            start = 1948
            bm = benchmark.build()
            g = canon_pop_growth() if pp["sovereign"]["pop_growth"] == "canon" else float(pp["sovereign"]["pop_growth"])
            pop0 = sum(bm.canon["pop"].values()) / 1e3
            static = {"pop_path": (pop0, g)}
            cal, core = production.calibrate_benchmark(D, par, bm)
            va = core.P * core.Y
            fcal, fs = fiscal.calibrate_sovereign(bm, fpar, D)
        m = cls(mode, D, seed, policy, par, pp, cal, core, fcal, fs, external.calibrate(mode), None, lpar=lpar, rng=rng,
                rng_f=np.random.default_rng(seed + 1))
        m.ledger = list(ledger or [])
        m.ext_labour = {}      # year -> {pop (thousand), wpr (%), literacy}: supplied by the World's demography (T-0051 item 7)
        m.static_over = static
        base_fn = cal.drv_fn
        _base_pw = dict(cal.base.pw)
        _flat_defl = float(cal.base.deflator_india)        # WDI's 1960 level, held for every year before 1960

        cal.drv_fn = _SovereignDrivers(m, base_fn, _base_pw, _flat_defl)   # a class, not a closure, so a World pickles (resume)
        m.pop0 = core.macro["pop"]
        m.base_Y = float(core.macro["Yn"][0])
        m._init_base(va)
        return m

    def _init_base(self, va):
        core, par = self.core, self.par
        D = self.D
        Y = core.macro["Yn"]
        self.ex = external.initial(self.ecal, va, Y)
        if self.mode == "real":
            c0, p0 = float(core.macro["C"][0]), core.macro["pop"]
        else:
            cr, kr = production.calibrate(1960, 1, par)
            c0, p0 = float(kr.macro["C"][0]), kr.macro["pop"]
        self.survey = households.survey_ratio(c0 * 1e7 / (p0 * 1e3))
        self.community = households.community_shares(
            self.mode, self.lpar, self._canon_community())
        base_lit = literacy(self.mode, core.year, self.pp, par)
        self.lab = labour.step(self.lpar, None, core.year, core.L, va, self.cal.beta, core.Y, core.Ystar, self.cal.nt, base_lit)
        if self.mode == "sovereign":
            c = benchmark.canon()
            self.priv0 = c["invest_share"] - float(self.fs.capital[0]) / c["Y"]
            self.mpar = migration.load_params()
            rw = (self.lab.wage * core.L).sum(axis=1) / core.L.sum(axis=1)
            self.mig = migration.initial(self.mpar, D, Y, core.macro["pop"], rw)
            self.firm = firms2.seed_1948(self.seed + 1948)
            self.firm_row = firms2.totals(self.firm)
            self.gdp_real_lakh = float(firms2.canon_row_1947().gdp_real)
        self.nfa = np.zeros((D, 6))
        self.nfa[:, G], self.nfa[:, H] = -self.fs.debt, self.fs.debt
        if self.mode == "sovereign":
            self.ov["remit_gdp"] = self.mig.remittances / Y
        self.states[core.year] = self._assemble(core, self.fs, hold=True)
        if self.pp["feedback"]["external_to_production"]:
            self.ov["ca_gdp"] = self._ex_last.ca_next
        if self.mode == "sovereign" and self.pp["feedback"]["fiscal_to_production"]:
            self.ov["g_cons_share"] = core.macro["G"] / Y
            self.ov["invest_share"] = core.macro["I"] / Y

    def _lit(self, year: int) -> float:
        """Literacy of the year: demography's (T-0051 item 7) when the World supplied it, else the engine's own path."""
        ext = getattr(self, "ext_labour", {}).get(year)
        if ext and ext.get("literacy") is not None:
            return float(ext["literacy"])
        return literacy(self.mode, year, self.pp, self.par)

    def _canon_community(self):
        if self.mode == "real":
            return None
        c = benchmark.canon()
        w = np.array([c["pop"][d] for d in benchmark.DIVS])
        return (np.array([c["community"][d] for d in benchmark.DIVS]) * w[:, None]).sum(axis=0) / w.sum()

    # ------------------------------------------------------------------ one year
    def _assemble(self, core, fs, hold: bool = False, firm_row: dict | None = None) -> EconState:
        """Run external, labour and households on the year's production and fiscal results, post the accounts, and
        return the state. ``hold``: base year (reserves fixed at the canon figure; no stock-flow check)."""
        cal, par = self.cal, self.par
        mac = core.macro
        Y, C, Gc, I = mac["Yn"], mac["C"], mac["G"], mac["I"]
        if self.ledger and self.mode == "sovereign" and not hold:
            # A-LG6 (Claude): a ledger cut to a consumption head after production fixed this year's G (a set_head below
            # the head's grown value) leaves consumption heads under G; the year's G is the heads and C (the demand
            # residual) takes the difference, the mirror of A-LG3's added amounts booked as other transfers
            cut = np.maximum(Gc - fs.gov_consumption(self.fcal.par), 0.0)
            Gc, C = Gc - cut, C + cut
        drv = mac.get("drv")
        va = core.P * core.Y
        pop = mac["pop"]
        remit = np.zeros(self.D)
        if drv is not None and drv.remit_gdp is not None:
            remit = np.asarray(drv.remit_gdp) * Y
        fsvc = sum(fs.spend[k] for k in fs.spend if k in self.fcal.par["non_consumption"])
        lease = fs.head.get(fiscal.LEASE, np.zeros(self.D))
        deficit = -fs.overall
        ctx = {"va": va, "Y": Y, "C": C, "G": Gc, "I": I, "remit": remit, "ct": fs.ct, "deficit": deficit,
               "interest": fs.interest, "other_net": lease - fsvc}
        ex_prev = self.ex
        ex = external.step(self.ecal, ex_prev, core.year, ctx, self.rng, hold_reserves=hold)
        if not hold:
            if external.bop_identity(ex, ex_prev) >= 1e-9:
                raise accounts.InvariantError("balance of payments identity broken")
        # labour, households
        lit = self._lit(core.year)
        lab = labour.step(self.lpar, self.lab, core.year, core.L, va, cal.beta, core.Y, core.Ystar, cal.nt, lit)
        T_ind = fs.head["customs, excise and stamps"] + (1 - self.lpar["households"]["sales_tax_share_of_new_taxes"]) * 0 + \
            self.lpar["households"]["sales_tax_share_of_new_taxes"] * fs.head["income and sales taxes"]
        T_dir = fs.head["land revenue"] + (1 - self.lpar["households"]["sales_tax_share_of_new_taxes"]) * fs.head["income and sales taxes"]
        other_tr = fs.rev_spend - Gc - fs.interest - fsvc
        if not (other_tr > -1e-6).all():
            raise accounts.InvariantError(f"{core.year}: government consumption exceeds revenue spending net of interest")
        other_tr = np.maximum(other_tr, 0.0)
        cpi = prices_cpi(core, cal)
        gw = self.par["demand"]["govt_wage_share"] * Gc
        rp = self.lpar["households"]["retained_profit_share"] * (Y - gw)
        hh = households.step(self.lpar, self.mode, core.year, {
            "Y": Y, "C": C, "pop": pop, "cpi": cpi, "direct_tax": T_dir + T_ind, "retained": rp + fs.head[fiscal.SOE], "remit": remit,
            "interest": fs.interest - ex.fi + other_tr, "v": core.v, "L": core.L,
            "queue_share": lab.unemployed_educated / lab.labour_force, "community": self.community,
            "policy_dsigma": self.policy.get("dsigma", 0.0), "survey_ratio": self.survey}, self.hh)
        # accounts
        soe = fs.head[fiscal.SOE]
        flow = {"Y": Y, "C": C, "Gc": Gc, "g_wages": gw, "T_ind": T_ind, "T_dir": T_dir, "soe": soe,
                "rp": rp, "M": ex.M, "X": ex.X,
                "interest": fs.interest, "fi": ex.fi, "fsvc": fsvc, "lease": lease, "ct": fs.ct, "remit": remit,
                "other_tr": other_tr, "K_g": fs.capital}
        sam, nl = build_sam(flow)
        inv = np.zeros((self.D, 6))
        inv[:, G] = fs.capital
        inv[:, F] = I - fs.capital
        saving = nl + inv
        saving[:, B] = nl[:, B] = 0.0
        nfa = self.nfa.copy() if hold else self.nfa + nl
        s = production.to_state(core, cal, par)
        s["sam"], s["saving"], s["investment"], s["nfa"] = sam, saving, inv, nfa
        s["revenue"], s["tax_revenue"], s["central_transfers"] = fs.revenue, fs.tax, fs.ct
        s["rev_spend"], s["interest"], s["capital_spend"], s["overall_balance"], s["debt"] = (
            fs.rev_spend, fs.interest, fs.capital, fs.overall, fs.debt)
        s["imports"], s["exports_total"], s["remittances"] = ex.M, ex.X, remit
        s["current_account"], s["capital_account"], s["reserves"], s["notes"] = ex.CA, ex.KA, ex.reserves, ex.notes
        s["exports"], s["exports_partner"] = ex.exports, ex.exports_partner
        s["labour_force"], s["unemployed"], s["unemployed_educated"] = (
            lab.labour_force[:, None], lab.unemployed[:, None], lab.unemployed_educated[:, None])
        s["wage"] = lab.wage[:, None, :]
        s["poverty"], s["gini"] = hh.poverty[:, None], hh.gini[:, None]
        pc = np.zeros((self.D, 1, 15))
        pc[:, 0, :] = hh.income
        s["hh_income"] = pc
        pop_cells = np.zeros((self.D, 1, 15))
        pop_cells[:, 0, :] = (np.tile(self.community, 5) / 5)[None, :] * pop
        s["population"] = pop_cells
        if self.mig is not None:
            s["emigrant_stock"] = self.mig.stock.sum(axis=1)
        fr = firm_row or self.firm_row
        if fr:
            s["firms_state_share"] = np.full(self.D, fr["state_share"])
            s["firms_groups"] = np.full(self.D, fr["n_groups"])
        s.meta.update({"mode": self.mode, "proposals": ex.proposals, "edu_share": float(lab.edu_share[0])})
        accounts.check_sam(s)
        accounts.check_regions(s)
        accounts.check_nfa_closed(s)
        if not np.allclose(nfa[:, G], -fs.debt, atol=1e-8):
            raise accounts.InvariantError("government net financial assets differ from minus the public debt")
        if not hold and self.prev_state is not None:
            accounts.check_stocks(self.prev_state, s)
        self.ex, self.lab, self.hh, self.nfa, self.prev_state = ex, lab, hh, nfa, s
        self.proposals += ex.proposals
        self._ex_last = ex
        return s

    def plan(self) -> Plan:
        """January: the year's capacity and prices (production), the firms row, the budget (fiscal) and the ledger's
        entries. Sets self.fs and self.core to the planned year and returns what close() needs."""
        if getattr(self, "_open_plan", None) is not None:
            raise PlanError(f"plan() for {self.core.year + 1} but the plan of {self._open_plan} was never closed")
        core0 = self.core
        year = core0.year + 1
        core = production.step(core0, self.cal, self.par, self.rng)
        mac = core.macro
        drv = mac["drv"]
        va = core.P * core.Y
        pop = mac["pop"]
        Y = mac["Yn"]
        fr = None
        if self.mode == "sovereign":
            # firms engine (draw 0, units lakh Rs 1913): real GDP follows the production block's real output
            self.gdp_real_lakh = self.gdp_real_lakh * float(core.Y[0].sum() / core0.Y[0].sum())
            self.p_hist.append(float(core.P[0, [IX["plantations"], IX["coconut_coir"]]].mean()))
            tot = min(1.0, self.p_hist[-1] / max(self.p_hist[-5:]))
            fr = firms2.step(self.firm, year, self.gdp_real_lakh, self._lit(year), tot,
                             self.rng_f, self.policy.get("firms"))
            fr = {**fr, **firms2.totals(self.firm)}
            share = fr["state_share"]
        else:
            share = None
        rst = None
        if self.mode == "real":
            rst = np.asarray(drv.govt_share) * Y
        fs = fiscal.step(self.fcal, self.fs, year, va, pop, rev_spend_total=rst, policy=self.policy.get("fiscal"),
                         state_share=share, gov_consumption=mac["G"] if self.mode == "sovereign" else None)
        if self.ledger and self.mode == "sovereign":
            todo = [e for e in ledger_mod.entries_for(self.ledger, year) if e.kind != "drop_head"]   # drops: A-LG4
            self.ledger_notes[year] = self.ledger_notes.get(year, []) + ledger_mod.apply(fs, year, todo)
            nc = self.fcal.par["non_consumption"]          # a renamed head keeps its consumption class (A-LG3)
            for e in todo:
                if e.rename_to and e.head in nc:
                    nc[nc.index(e.head)] = e.rename_to
        self.fs, self.core = fs, core
        # T-0048 item 9: the plan carries its own copy of the fiscal state, so close()'s drops (A-LG4, applied to
        # self.fs for the next year) cannot change what the monthly block reads from the plan
        self.last_plan = Plan(year=year, core0=core0, core=core, fs=copy.deepcopy(fs), fr=fr, Y=Y, pop=pop)
        self._open_plan = year
        return self.last_plan

    def _crop_scaled(self, core, realised: dict, year: int):
        """A-EC-G5 (T-0091): the year's realised farm output scales the planned real output of the crop sectors.

        ``realised`` is econ_m's ``year_totals`` of the months that were posted: ``output`` is (D, S) real output in the
        plan's own units. For each crop sector  ratio_s = realised output_s / planned output_s  and the sector's Y is
        multiplied by it. The other sectors, TFP, capital, prices and the planned budget are left alone. Nominal income
        moves by the crop value added, and the demand residual C with it (the plan's own closure: C = Yn (1 + remittances
        - current account) - G - I), so GDP, real growth, income per head and poverty follow the harvest and next year is
        measured from the realised level. Returns (core, Yn); the plan is returned unchanged when the realised sums do
        not match the plan's shape or do not cover the twelve months."""
        Y = np.array(core.Y, dtype=float, copy=True)
        try:
            real = np.asarray(realised["output"], dtype=float)
        except (KeyError, TypeError, ValueError):
            return core, np.asarray(core.macro["Yn"], float)
        store = getattr(self, "crop_ratio", None)
        secs = tuple(SECTORS) if year >= int(self.pp.get("realised_all_from", 9999)) else CROP_SECTORS     # A-EC-P3-5 (T-0109): all 13 sectors from realised_all_from
        if store is not None and year in store:            # a year replayed after a World load: its ratios as realised (A-EC-G5b)
            ratio = np.asarray(store[year], float)
            secs = tuple(SECTORS) if ratio.shape[1] == len(SECTORS) else CROP_SECTORS
        else:
            if real.shape != Y.shape or int(np.asarray(realised.get("months", 12), float).max()) < 12:
                return core, np.asarray(core.macro["Yn"], float)
            ratio = np.ones((Y.shape[0], len(secs)))
            for k, s in enumerate(secs):
                j = IX[s]
                ok = Y[:, j] > 0.0
                ratio[ok, k] = np.maximum(real[ok, j], 0.0) / Y[ok, j]
            if store is not None:
                store[year] = ratio.tolist()
        for k, s in enumerate(secs):
            Y[:, IX[s]] *= ratio[:, k]
        d = (core.P * (Y - core.Y)).sum(axis=1)
        if not np.any(d):
            return core, np.asarray(core.macro["Yn"], float)
        mac = dict(core.macro)
        dm = self.par["demand"]
        drv = mac.get("drv")
        remit = getattr(drv, "remit_gdp", None) if drv is not None else None
        ca = getattr(drv, "ca_gdp", None) if drv is not None else None
        remit = dm["remittances_gdp"] if remit is None else remit
        ca = dm["current_account_gdp"] if ca is None else ca
        mac["Yn"] = np.asarray(mac["Yn"], float) + d
        mac["C"] = np.asarray(mac["C"], float) + (1.0 + remit - ca) * d
        mac["yrel"] = Y.sum(axis=1) / np.asarray(mac["pop"], float) / self.cal.y0
        return dataclasses.replace(core, Y=Y, macro=mac), mac["Yn"]

    def close(self, plan: Plan, realised: dict | None = None) -> EconState:
        """December: the year's accounts (external, labour, households, SAM and stock-flow checks), then the overrides
        for next year. `realised` (from econ.monthly.year_totals) is kept in the state's meta; from model year
        `realised_from` (params/econ_pipeline.yaml; A-EC-G5, 1956 in the World) its crop sector output also scales the
        year's volumes, so the annual accounts follow the harvest. Before that year (the default 9999) the annual
        accounts use the planned year."""
        core, fs, fr, year, Y, pop = plan.core, plan.fs, plan.fr, plan.year, plan.Y, plan.pop
        mac = core.macro
        self._open_plan = None
        if realised is not None and year >= int(self.pp.get("realised_from", 9999)):
            core, Y = self._crop_scaled(core, realised, year)
            mac = core.macro
        s = self._assemble(core, fs, firm_row=fr)
        if fr:
            self.firm_row = fr
        # overrides for next year
        ex = self._ex_last
        if self.pp["feedback"]["external_to_production"]:
            self.ov["ca_gdp"] = ex.ca_next
        if self.mode == "sovereign":
            self.mig = migration.step(self.mpar, self.mig, year, Y, pop,
                                      (self.lab.wage * core.L).sum(axis=1) / core.L.sum(axis=1) / s["cpi"][:, 0])
            self.ov["remit_gdp"] = self.mig.remittances / Y
            if self.pp["feedback"]["fiscal_to_production"]:
                sv = self.pp["sovereign"]
                priv = np.clip(self.priv0 + sv["invest_private_slope"] * np.log(np.maximum(mac["yrel"], 1e-6)),
                               sv["invest_private_floor"], sv["invest_private_cap"])
                self.ov["g_cons_share"] = mac["G"] / Y
                if self.ledger_notes.get(year) or (self.policy.get("fiscal") or {}).get("wages"):   # ledger spending (A-LG3) and live wages (A-PF-7) stay in next year's G share
                    self.ov["g_cons_share"] = fs.gov_consumption(self.fcal.par) / Y
                self.ov["invest_share"] = priv + fs.capital / Y
        inv = getattr(self, "reg_invest", None)
        if inv:                                                    # D16 4.3 (A-IN-10, phase 5 live): next year's investment and its sector weights are the register's
            self.ov["invest_weights"] = np.asarray(inv["weights"], float)
            self.ov["invest_k_share"] = float(inv["k_share"])
            self.ov["invest_share"] = float(inv["total_crore"]) / Y
        else:
            self.ov.pop("invest_weights", None)
            self.ov.pop("invest_k_share", None)
        if self.ledger and self.mode == "sovereign":
            # A-LG4: a head dropped in year t leaves the state before year t is simulated (no debt effect; the
            # consumption share for t is taken without it)
            drops = [e for e in ledger_mod.entries_for(self.ledger, year + 1) if e.kind == "drop_head"]
            if drops:
                # the drop is for the model's own fiscal state (the next year's starting point), not the plan's copy
                self.ledger_notes[year + 1] = ledger_mod.drop_before_year(self.fs, drops)
                if "g_cons_share" in self.ov:
                    self.ov["g_cons_share"] = self.fs.gov_consumption(self.fcal.par) / Y
        if realised is not None:
            s.meta["realised"] = realised
        self.states[year] = s
        return s

    def advance(self) -> EconState:
        """plan + twelve flat months + close (D2 section 6); equal to the old single-step advance (advance_direct)."""
        plan = self.plan()
        from . import monthly
        return self.close(plan, monthly.year_totals(monthly.run_year(plan, self, flat=True)))

    def advance_direct(self) -> EconState:
        """The single-step year, kept so tests can check plan + months + close against it (T-0045 constraint a)."""
        plan = self.plan()
        return self.close(plan)

    def run(self, end: int) -> dict:
        while self.core.year < end:
            self.advance()
        return self.states


def prices_cpi(core, cal) -> np.ndarray:
    from . import prices
    return prices.cpi(core.P, cal.w0, cal.eps, np.asarray(core.macro.get("yrel", np.ones(core.P.shape[0]))))


def run(mode: str = "real", start: int | None = None, end: int = 1990, D: int = 1, seed: int = 0,
        policy: dict | None = None, ledger: list | None = None) -> Model:
    m = Model.new(mode, start, D, seed, policy, ledger=ledger)
    m.run(end)
    return m


def annual(states: dict) -> pd.DataFrame:
    """One row a year, means over draws (percent where named)."""
    base = production.annual(states)
    rows = []
    for y, s in sorted(states.items()):
        gdp = s["gdp"]
        rows.append({
            "year": y, "tax_gdp_pct": float((100 * s["tax_revenue"] / gdp).mean()),
            "revenue_gdp_pct": float((100 * s["revenue"] / gdp).mean()),
            "rev_spend_gdp_pct": float((100 * s["rev_spend"] / gdp).mean()),
            "ct_pct_rev_spend": float((100 * s["central_transfers"] / s["rev_spend"]).mean()),
            "debt_gdp_pct": float((100 * s["debt"] / gdp).mean()),
            "overall_gdp_pct": float((100 * s["overall_balance"] / gdp).mean()),
            "exports_gdp_pct": float((100 * s["exports_total"] / gdp).mean()),
            "imports_gdp_pct": float((100 * s["imports"] / gdp).mean()),
            "remit_gdp_pct": float((100 * s["remittances"] / gdp).mean()),
            "ca_gdp_pct": float((100 * s["current_account"] / gdp).mean()),
            "reserves": float(s["reserves"].mean()),
            "unemployment_pct": float((100 * s["unemployed"][:, 0] / s["labour_force"][:, 0]).mean()),
            "educated_unemployed_k": float(s["unemployed_educated"].mean()),
            "poverty_pct": float(s["poverty"].mean()), "gini": float(s["gini"].mean()),
            "wage_mean": float(((s["wage"][:, 0] * s["employment"][:, 0]).sum(1) / s["employment"][:, 0].sum(1)).mean()),
        })
    return base.merge(pd.DataFrame(rows), on="year")


class _SovereignDrivers:
    """year -> Drivers for a Model: the calibration's drivers with the model's overrides (population and work rate from demography, world and
    India prices). Was a closure in Model.new; a class so the World can be pickled for pause and resume (runner.resume_steer)."""

    def __init__(self, m, base_fn, base_pw, flat_defl):
        self._m, self._base, self._base_pw, self._flat_defl = m, base_fn, base_pw, flat_defl

    def __call__(self, y):
        _m = self._m
        over = dict(_m.ov)
        if "pop_path" in _m.static_over:
            p0, g_ = _m.static_over["pop_path"]
            over["pop"] = p0 * (1 + g_) ** (y - 1948)
        ypl = _m.par["tfp"]["years_per_lit"]
        ext = getattr(_m, "ext_labour", {}).get(y)       # T-0051 item 7: pop and wpr from demography, from 1952
        if ext:
            over["pop"], over["wpr"] = ext["pop"], ext["wpr"]
        d = drivers(y, _m.par, ypl, over)
        if _m.mode == "sovereign" and _m.pp.get("sovereign", {}).get("real_world_prices_from") is not None:
            world_link.apply(d, self._base_pw, y, int(_m.pp["sovereign"]["real_world_prices_from"]))
        ip = _m.pp.get("sovereign", {}).get("india_prices") or {}          # A-EC-P1 (T-0116): India's prices move from 1957
        if _m.mode == "sovereign" and y >= int(ip.get("from", 9999)):
            from .drivers import india_deflator_chained
            d.deflator_india = india_deflator_chained(y, self._flat_defl, ip)
        return d
