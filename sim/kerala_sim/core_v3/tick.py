"""The monthly loop of core v3: a fixed order of cores, a keyed RNG per (seed, year, channel) and the ledger invariants every month.
Order inside a month: world_boundary, finance (rates, interest), demography, fiscal plan, pricing, ration costs, production, households, demand (market
and trade), fiscal settle, finance post (execution of every post, financing, credit, notes, reserves, cover rule). Each core reads what the earlier ones
wrote this month and the lagged values of the later ones."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from kerala_sim.world.rng import stream

from . import econ_rs_core, mode2_links
from .crop_core import CropCore
from .demography import Demography
from .cuts import DEFAULT, apply_overlay, cache, cut_of, is_v3_cut, load_v3_cut, months_since
from .cuts import world as world_at
from .export import export_state
from .finance import Finance
from .fiscal import Fiscal
from .households import Households
from .informal import InformalCredit
from .portfolio import Portfolio
from .labour_core import LabourCore
from .culture_core import CultureCore
from .facades_core import FacadesCore
from .hazard_core import HazardCore
from .export_slide import ExportSlide
from .export_support import ExportSupport
from .ownership import Ownership
from .fdi_core import FdiCore
from .payroll_core import PayrollCore
from .hartals_core import HartalsCore
from .urban_core import UrbanCore
from .sport_core import SportCore
from .diffusion_core import DiffusionCore
from .education_core import EducationCore
from .health_core import HealthCore
from .statecap_core import StateCapCore
from .project_gate import ProjectGate
from .infra_core import InfraCore
from .capital_core import CapitalCore
from .works import Works
from .rer import RealRate
from .groups_core import GroupsCore
from .ledger import InvariantError, LedgerV3
from .levers import Levers
from .market_trade import DemandCore, PricingCore
from .politics_core import PoliticsCore
from .prod_core import ProdCore
from .legislature_core import LegislatureCore
from .government_core import GovernmentCore
from .land_society_core import LandCore, SocietyCore
from .india import IndiaCore
from .production import Production
from .state import V3State
from .world_boundary import WorldBoundary
from .world_prices_core import WorldPricesCore
from .abkari_core import AbkariCore
from .justice_core import JusticeCore; from .fisheries_core import FisheriesCore; from .environment_core import EnvironmentCore

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "state_1961-12.pkl"


# Milestone 9B: v3's economic cores, retired while econ_rs.mode is 2 (the Rust engine owns every economic flow). fiscal.plan gives way to
# econ_rs_core.plan2 (the pay index, the payroll's cadres, January mobility); the Rust month runs in the place of project_gate.
ECON_STEPS = ("wprices.step", "rer.pre", "finance.pre", "portfolio.pre", "slide.step", "support.step", "wprices.quota", "gate.step", "labour.step",
              "pricing.step", "fiscal.ration_costs", "works.step", "infra.step", "production.step", "rer.post", "households.step", "demand.step",
              "fiscal.settle", "finance.post", "capital.step", "informal.step", "growth.step", "fdi.after", "slide.after", "support.after",
              "wprices.after", "infra.after")


def next_label(label: str) -> str:
    y, m = int(label[:4]), int(label[5:7])
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return f"{y:04d}-{m:02d}"


class Sim:
    def __init__(self, state: V3State, levers: Levers, seed: int = 1962, shocks: bool = False, politics: bool = False, growth: bool = True, legislature: bool = False, government: bool = False, land: bool = False, society: bool = False):
        self.state, self.levers, self.seed, self.shocks = state, levers, int(seed), bool(shocks)
        self.cut = cut_of(state)                                                   # V3-73: the cutover label (1961-12 by default)
        self.cut_year = int(self.cut[:4])
        self.ledger = LedgerV3(state.ledger_pos, cash_share=float(levers.at("cash_share", self.cut)))
        self.m: dict = {"posts": []}
        self.history: list = []
        self.world = WorldBoundary(); self.crop = CropCore(); self.india = IndiaCore(); self.pricing = PricingCore(); self.production = Production(); self.households = Households()
        self.demand = DemandCore(); self.fiscal = Fiscal(); self.finance = Finance(); self.informal = InformalCredit(); self.portfolio = Portfolio(); self.gate = ProjectGate(); self.rer = RealRate(); self.groups = GroupsCore(); self.demography = Demography(); self.labour = LabourCore(); self.diffusion = DiffusionCore(); self.education = EducationCore(); self.health = HealthCore()
        self.works = Works()
        self.infra = InfraCore()                                                       # V3-104: the physical infrastructure stocks and what they constrain (infra.on)
        self.capital = CapitalCore()                                               # V3-268: the sector capital stock, the WIP pipeline and capacity = A M K / (12 nu) (cap.v2.on)
        self.urban = UrbanCore()                                                   # V3-204: urban reporter (urban.on)
        self.sport = SportCore()                                                   # V3-205: sport reporter (sport.on)
        self.hartals = HartalsCore()                                               # V3-255: strike reputation, hartal risk, lost days, hurdle premium, firm entry and exit (hartals.on)
        self.payroll = PayrollCore()                                               # V3-254: the public payroll by six cadres (payroll.on); called from fiscal.plan
        self.fdi = FdiCore()                                                       # V3-253: FDI that responds to conditions (fdi.endo.on); called from finance.pre
        self.ownership = Ownership()                                              # V3-239: who owns each sector's surplus; called from finance.pre (own.on)
        self.slide = ExportSlide()                                                 # V3-249: sliding-scale windfall export duty and the Commodity Stabilisation Fund (export.slide.on)
        self.wprices = WorldPricesCore()                                           # V3-257: world prices that respond to Kerala's supply and the rivals' (wp.on)
        self.abkari = AbkariCore()                                                 # V3-258: licensed and illicit liquor, prohibition by division, tappers, methanol (abkari.on)
        self.env = EnvironmentCore()                                               # V3-260: forest by district, Kuttanad salinity and the bund, sand, hazard multipliers (env.on)
        self.justice = JusticeCore()                                               # V3-261: crime, courts, prisons, firings, political killings (justice.on)
        self.fish = FisheriesCore()                                                # V3-259: Schaefer stocks, three fleets, cold chain (fish.on)
        self.support = ExportSupport()                                             # V3-250: export credit and the export promotion stock (export.credit.on, export.promo.on)
        self.hazards = HazardCore()                                                # V3-202: floods, landslides, cyclones (hazard.on)
        self.order = [self.world.step, self.wprices.step, self.env.step, self.diffusion.step, self.crop.step, self.india.step, self.rer.pre, self.finance.pre, self.portfolio.pre, self.education.step, self.health.rates, self.demography.step, self.education.after, self.health.after, self.fiscal.plan, self.crop.pay_grants, self.education.money, self.health.money, self.hazards.step, self.env.pay, self.justice.pay, self.slide.step, self.support.step, self.wprices.quota, self.abkari.step, self.fish.step, self.gate.step, self.labour.step, self.pricing.step, self.fiscal.ration_costs, self.works.step, self.infra.step,
                      self.production.step, self.rer.post, self.households.step, self.demand.step, self.fiscal.settle, self.finance.post, self.capital.step, self.informal.step]
        self.growth = ProdCore() if growth else None
        self.order.append(self.groups.step)
        if self.growth is not None:
            self.order.append(self.growth.step)
        self.politics = PoliticsCore() if politics else None
        if self.politics is not None:
            self.order.append(self.politics.step)
        self.legislature = LegislatureCore() if legislature else None
        if self.legislature is not None:
            self.order.insert(0, self.legislature.apply_due)
            self.order.append(self.legislature.step)
        self.government = GovernmentCore() if (government and legislature) else None
        if self.government is not None:
            self.order.append(self.government.step)
        self.ext_params: dict = {}
        self.land = LandCore() if land else None
        self.society = SocietyCore() if society else None
        for c in (self.land, self.society):
            if c is not None:
                self.order.append(c.step)
        self.statecap = StateCapCore()                                            # V3-69: a reporter (statecap.on), after every core it reads
        self.order.append(self.statecap.step)
        self.culture = CultureCore()                                              # V3-71: indicators only (culture.on), last
        self.order.append(self.culture.step)
        self.facades = FacadesCore()                                               # V3-200: community, identity and society_v2 facades (facades.on)
        self.order.append(self.facades.step)
        self.order.append(self.hartals.after)
        self.order.append(self.justice.step)
        self.order.append(self.urban.step)
        self.order.append(self.sport.step)
        self.order += [self.fdi.after, self.slide.after, self.support.after, self.wprices.after, self.infra.after, self.education.record, self.health.record]                  # V3-79: the drivers the health and education cores read next month (end of month)
        self._calibrate()
        self._year = {"out": 0.0, "sales": 0.0, "dinv": 0.0, "months": 0}
        self._rice_acct = float(state.sec.inventory[0])

    def mode2_order(self) -> list:
        """The month's cores under econ_rs.mode 2: the order without ECON_STEPS, econ_rs_core.plan2 for fiscal.plan and the Rust month
        (econ_rs_core.own) where project_gate stood."""
        def bound(name):
            obj, meth = name.split(".")
            o = getattr(self, obj, None)
            return None if o is None else getattr(o, meth)
        skip = [b for b in (bound(n) for n in ECON_STEPS) if b is not None]
        plan, gate = self.fiscal.plan, self.gate.step
        out = []
        for fn in self.order:
            if fn == plan:
                out.append(econ_rs_core.plan2)
            elif fn == gate:
                out.append(mode2_links.own_fed)
            elif fn not in skip:
                out.append(fn)
        return out

    # ---- levers and clocks
    def L(self, name: str, label: str | None = None):
        return self.levers.at(name, label or self.state.label)

    def n_month(self) -> int:
        return months_since(self.cut, self.state.label)

    def rng(self, channel: str, label: str | None = None):
        """Keyed generator: one stream per (seed, year, channel[:month])."""
        label = label or self.state.label
        return stream(self.seed, int(label[:4]), f"{channel}:{label[5:7]}")

    def _calibrate(self) -> None:
        self.m = {"posts": []}
        for c in (self.world, self.crop, self.india, self.pricing, self.production, self.households, self.demand, self.capital, self.fiscal, self.finance, self.informal, self.portfolio, self.gate, self.works, self.rer, self.groups, self.demography, self.labour, self.diffusion, self.education, self.health, self.infra, *([self.growth] if self.growth is not None else []), *([self.politics] if self.politics is not None else []), *([self.legislature] if self.legislature is not None else []), *([self.government] if self.government is not None else []), *([self.land] if self.land is not None else []), *([self.society] if self.society is not None else []), self.statecap, self.culture, self.facades, self.hazards, self.slide, self.support, self.wprices, self.abkari, self.fish, self.env, self.justice, self.urban, self.sport, self.ownership, self.fdi, self.payroll, self.hartals):
            c.calibrate(self)
        self.state.cal["calibrated"] = True

    # ---- the month
    def step(self) -> dict:
        s = self.state
        s.label = next_label(s.label)
        _rl = self.m.get("r_L_next") if float(self.L("fix.rate_carry.on")) > 0.0 else None     # V3-232: carry the lending rate set at last month's end
        self.m = {"posts": []}
        if _rl is not None:
            self.m["r_L"] = _rl
        econ_mode = econ_rs_core.mode(self)                                          # V3-287: 0 off, 1 shadow, 2 live_econ (econ_rs.mode)
        s.sc.pop("v3_scaffold", None)                                                # pre-9B pickles: the retired mode-2 scaffold copy
        if econ_mode == 2:                                                           # Milestone 9B: the Rust engine is the single economic owner
            for fn in self.mode2_order():
                fn(self)
            econ_rs_core.record_mobility2(self)
            chk = econ_rs_core.checks(self)
            rec = self.record_rs(chk)
            rec["econ_rs"] = self.m["econ_rs_rec"]
            self.history.append(rec)
            return rec
        self.ledger.begin_month()
        for fn in self.order:
            fn(self)
        m = self.m
        chk = self.ledger.check(s.label)
        # HH-3: the cells' money equals the ledger's household money (a constant memo gap from the cutover)
        gap = float(s.cells.deposits.sum() - s.sc["hh_money_gap"] - self.ledger.p("hh", "currency") - self.ledger.p("hh", "deposits") - self.ledger.p("inf", "deposits") - self.ledger.p("inf", "currency"))        # V3-53: the cells' money includes INF's deposits (moneylenders are households)
        chk["HH-3"] = gap
        # I-4: the rice account closes
        self._rice_acct += float(m["q"][0] + m["rice_imp_q"] - m["D_real"][0])
        chk["I-4"] = float(s.sec.inventory[0] - self._rice_acct) / max(1.0, abs(self._rice_acct))
        # BoP identity: the change in reserves is the sum of the abroad flows
        chk["BoP"] = float(m["bop_dR"] - m["bop_flows"])
        # I-6 accumulators: the 12 months of output plus stabilising rice imports equal sales plus the change in inventories
        y = self._year
        y["out"] += float((m["q"] * m["p"]).sum()) + float(m["rice_imp_q"] * m["p"][0]); y["sales"] += float(m["Nom"].sum()); y["dinv"] += m["dinv_val"]; y["months"] += 1
        if s.label[5:7] == "12":
            chk["I-6"] = (y["out"] - y["sales"] - y["dinv"]) / max(1.0, y["out"])
            self._year = {"out": 0.0, "sales": 0.0, "dinv": 0.0, "months": 0}
        s.ledger_pos = self.ledger.pos.copy()
        rec = self.record(chk)
        if econ_mode == 1:                                                             # V3-285: the Rust engine in shadow; reads only
            rec["econ_rs"] = econ_rs_core.shadow(self)
        self.history.append(rec)
        return rec

    def record(self, chk: dict) -> dict:
        s, m, L = self.state, self.m, self.ledger
        return {"label": s.label, "gdp": m["gdp"], "cpi": m["cpi"], "poverty": m["poverty"], "unemployment": m["unemp_rate"], "cover": m["cover"], "cover12": m["cover12"], "ration_sales": m["ration_sales"], "ration_subsidy": m["ration_subsidy"], "assess_sum": float(sum(m["assess"].values())), "gov_nl": float(L.nl[6]),
                "reserves": L.fx_reserves(), "loans": L.bank_loans(), "deposits": L.bank_deposits(), "revenue": m["revenue"], "C": m["C_total"],
                "I": m["I_hh"] + m.get("I_term", 0.0) + m["Plan"], "X": float(m["X_s"].sum()), "M": m["imports_total"], "hh_money": float(s.cells.deposits.sum()),
                "halt": m["halt"], "lic": m["lic"], "credit": m["credit"], "checks": chk, "notes": L.notes(), "bank_rate": m["bank_rate"], "inf": dict(m["inf"]) if "inf" in m else None, "gate": dict(m["gate"]) if "gate" in m else None, "rer": dict(m["rer"]) if "rer" in m else None,
                "gov_need": m["gov_need"], "ration_subsidy": m["ration_subsidy"], "Pg": m["Pg"].copy(), "births": m["births"],
                "pop": float(s.cells.persons.sum()), "cap": float(s.sec.cap.sum()), "inv_min": float(s.sec.inventory.min()),
                "firm_dep": L.p("firm", "deposits"), "firm_cur": L.p("firm", "currency"), "hh_cur": L.p("hh", "currency"),
                "gov_dep": L.p("gov", "deposits"), "assess": dict(m["assess"]), "tax_ind_cash": m["tax_ind_cash"], "sales_goods": m["cons_goods"].copy(),
                "negative": chk["negative"], "bop_dR": m["bop_dR"], "rain_ratio": m["rain_ratio"], "bank_capital": m["bank_capital"],
                "approval": m.get("approval"), "approval_class": m.get("approval_class"), "unrest": m.get("unrest"), "unemp_cell": m["unemp_rate"],
                "pov_cell": m["pov_cell"].copy() if self.keep_cells else None, "P_floor": m["P_floor"].copy() if self.keep_cells else None}

    def record_rs(self, chk: dict) -> dict:
        """Milestone 9B: the month's record under econ_rs.mode 2, `record`'s keys from the Rust month (the 7x10 ledger: rows Hh, Firm, Gov,
        Bank, Rbk, Inf, Row; columns Cur, Dep, Res, GovBond, Fx, WcLoan, TermLoan, SmallSav, InfClaim, ExtDebt; assets positive)."""
        s, m = self.state, self.m
        led = s.sc["econ_rs_ledger"]
        e = m["econ_rs_rec"]
        return {"label": s.label, "gdp": m["gdp"], "cpi": m["cpi"], "poverty": m["poverty"], "unemployment": m["unemp_rate"], "cover": m["cover"], "cover12": m["cover12"],
                "ration_sales": m["ration_sales"], "ration_subsidy": m["ration_subsidy"], "assess_sum": float(sum(m["assess"].values())), "gov_nl": float(e["fiscal_balance"]),
                "reserves": float(led[4][4]), "loans": float(led[3][5] + led[3][6]), "deposits": float(-led[3][1]), "revenue": m["revenue"], "C": m["C_total"],
                "I": m["I_hh"] + m["Plan"], "X": float(e["export_value"]), "M": m["imports_total"], "hh_money": float(led[0][0] + led[0][1]),
                "halt": m["halt"], "lic": m["lic"], "credit": m["credit"], "checks": chk, "notes": float(-led[4][0]), "bank_rate": m["bank_rate"], "inf": None, "gate": None, "rer": None,
                "gov_need": m["gov_need"], "Pg": m["Pg"].copy(), "births": m.get("births"), "pop": float(s.cells.persons.sum()), "cap": float(s.sec.cap.sum()),
                "inv_min": m["econ_rs_inv_min"], "firm_dep": float(led[1][1]), "firm_cur": float(led[1][0]), "hh_cur": float(led[0][0]), "gov_dep": float(led[2][1]),
                "assess": dict(m["assess"]), "tax_ind_cash": m["tax_ind_cash"], "sales_goods": None, "negative": chk["negative"], "bop_dR": 0.0, "rain_ratio": m.get("rain_ratio"),
                "annual_rs": m.get("annual_rs"), "ration_stock_months": m.get("ration_stock_months"),
                "bank_capital": m["bank_capital"], "approval": m.get("approval"), "approval_class": m.get("approval_class"), "unrest": m.get("unrest"),
                "unemp_cell": m["unemp_rate"], "pov_cell": m["pov_cell"].copy() if self.keep_cells else None, "P_floor": None}

    keep_cells = False

    def run(self, months: int) -> list:
        for _ in range(months):
            self.step()
        return self.history


def load_state(cut: str = DEFAULT) -> V3State:
    """The v3 state at the cut (V3-73), cached in core_v3_out/state_<cut>.pkl."""
    path = cache("state", cut, CACHE)
    if path.is_file():
        return V3State.load(path)
    st = export_state(cut=cut, world=None if cut == DEFAULT else world_at(cut))
    path.parent.mkdir(parents=True, exist_ok=True)
    st.save(path)
    return st


def build(seed: int = 1962, shocks: bool = False, levers: Levers | None = None, state: V3State | None = None, politics: bool = False, growth: bool = True, legislature: bool = False, government: bool = False, land: bool = False, society: bool = False, cut: str = DEFAULT) -> Sim:
    if is_v3_cut(cut):                                                             # V3-264: a year approved on v3: the whole Sim, as pickled at its December
        sim = load_v3_cut(cut); sim.seed, sim.shocks = int(seed), bool(shocks)
        return sim
    st = (state or load_state(cut)).copy()
    lv = levers or Levers.load()
    apply_overlay(lv, st)                                                          # V3-73: cut-specific calibration values (none at 1961-12)
    return Sim(st, lv, seed=seed, shocks=shocks, politics=politics, growth=growth, legislature=legislature, government=government, land=land, society=society)
