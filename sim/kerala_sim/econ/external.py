"""External block (DESIGN section 4, packet E1-3): trade, balance of payments, reserves under the peg, the Reserve Bank
of Kerala balance sheet and the crisis proposal.

Exports (A-EC28, A-EC29): X_c = sector_share_c x export_share_c x VA_s, split over four partners by fixed shares.
    A-EC-G6 (T-0092): lines listed under `extra_commodities` are zero before their `active_from` model year (1956), so
    1948-55 is unchanged; the manufactures line carries the `manufactured_export` hook (a multiplier and a linear
    export-share ramp), off in the canon.
Imports (A-EC32): the residual that closes absorption in production.py:  M = X + (C + G + I) - Y   (a small open economy
    imports what it absorbs beyond its income; with remittances and capital inflows absorption exceeds income).
Balance of payments:   CA = X - M + remittances + central transfers - foreign interest
                       KA = external borrowing + FDI
                       dR = CA + KA                      (sovereign: reserves follow the balance; real mode: reserves are
                                                          not tracked, the balance is settled with India's banks)
Reserve Bank of Kerala (A-EC31): a currency board in the canon (notes = reserves); a fiduciary issue is behind a
    switch. Next year's CA surplus / GDP = -(financing inflow) / Y + kappa (target reserves - reserves) / Y, which is the
    driver ``ca_gdp`` production.py uses.
Crisis: months of import cover below the floor raises a hazard; a crisis is only ever a PROPOSAL (``proposals``), never
    applied, because canon belongs to the user.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

import numpy as np
import yaml

from ..paths import SIM
from . import benchmark
from .state import COMMODITIES, PARTNERS, SECTORS
from kerala_sim import yamlcache

PARAMS = SIM / "params" / "econ_external.yaml"
IX = {s: j for j, s in enumerate(SECTORS)}


def load_params() -> dict:
    return yamlcache.load(PARAMS)


@dataclass
class ExternalCal:
    mode: str
    par: dict
    year: int
    share: np.ndarray            # (C,) value share of the sector's VA
    sector: np.ndarray           # (C,) sector index
    partner: np.ndarray          # (C, P)
    active_from: np.ndarray      # (C,) first model year the line exports (0 = always; A-EC-G6)
    slope: np.ndarray            # (C,) export-share ramp per year after active_from (0 = flat)
    mult: np.ndarray             # (C,) policy multiplier on the export share (1 = off)
    late_from: np.ndarray = None   # (C,) A-EC-G6b: from this model year a line takes its `late` export share and partners
    share_late: np.ndarray = None  # (C,)
    partner_late: np.ndarray = None  # (C, P)


@dataclass
class ExternalState:
    year: int
    reserves: np.ndarray
    notes: np.ndarray
    exports: np.ndarray          # (D, C)
    exports_partner: np.ndarray  # (D, P)
    X: np.ndarray
    M: np.ndarray
    remit: np.ndarray
    ct: np.ndarray
    fi: np.ndarray
    CA: np.ndarray
    KA: np.ndarray
    dR: np.ndarray
    settlement: np.ndarray
    cover_months: np.ndarray
    hazard: np.ndarray
    crisis: np.ndarray
    ca_next: np.ndarray          # next year's CA surplus / GDP (driver for production.py)
    proposals: list = field(default_factory=list)
    need: np.ndarray = None      # -F / Y: the current account the year's financing inflows need (A-RB-1, T-0105)
    Mc: np.ndarray = None        # the imports the reserves must cover (outside India from 1956, A-EC-G7)
    Y: np.ndarray = None         # nominal GDP of the year, Rs crore
    Y_prev: np.ndarray = None    # and of the year before


def calibrate(mode: str, par: dict | None = None) -> ExternalCal:
    par = par or load_params()
    c = {**par["commodities"], **(par.get("extra_commodities") or {})}
    p = {**par["partners"], **(par.get("partners_extra") or {})}
    missing = [k for k in COMMODITIES if k not in c]
    unknown = [k for k in c if k not in COMMODITIES]
    if missing or unknown:
        raise ValueError(f"econ_external.yaml commodities do not match COMMODITIES: missing {missing}, unknown {unknown}")
    pol = par.get("manufactured_export") or {}

    def policy(k: str) -> bool:
        return c[k].get("policy") == "manufactured_export"

    share = np.array([c[k]["sector_share"] * c[k]["export_share"] for k in COMMODITIES])
    sector = np.array([IX[c[k]["sector"]] for k in COMMODITIES])
    partner = np.array([p[k] for k in COMMODITIES], dtype=float)
    active_from = np.array([int(c[k].get("active_from", 0) or 0) for k in COMMODITIES])
    slope = np.array([float(c[k]["export_share_slope"]) if "export_share_slope" in c[k]
                      else (float(pol.get("export_share_slope", 0.0)) if policy(k) else 0.0)
                      for k in COMMODITIES])
    mult = np.array([float(pol.get("multiplier", 1.0)) if policy(k) else 1.0 for k in COMMODITIES])
    assert np.allclose(partner.sum(axis=1), 1.0), "partner shares must sum to 1 for every commodity"
    late = par.get("late") or {}                       # A-EC-G6b: {commodity: {from, export_share, partners}}; old rows untouched
    late_from = np.array([int(late[k]["from"]) if k in late else 9999 for k in COMMODITIES])
    share_late = np.array([float(late[k].get("sector_share", c[k]["sector_share"])) * float(late[k]["export_share"]) if k in late else share[i]
                           for i, k in enumerate(COMMODITIES)])
    partner_late = np.array([late[k]["partners"] if k in late else partner[i] for i, k in enumerate(COMMODITIES)], dtype=float)
    assert np.allclose(partner_late.sum(axis=1), 1.0), "late partner shares must sum to 1"
    return ExternalCal(mode, par, 1948 if mode == "sovereign" else 1960, share, sector, partner,
                       active_from, slope, mult, late_from, share_late, partner_late)


def partners_for(cal: ExternalCal, year: int | None = None) -> np.ndarray:
    """(C, P) partner shares in `year` (A-EC-G6b: a `late` row's partners from its `from` year)."""
    yr = int(cal.year if year is None else year)
    if cal.late_from is None:
        return cal.partner
    return np.where((yr >= cal.late_from)[:, None], cal.partner_late, cal.partner)


def exports(cal: ExternalCal, va: np.ndarray, year: int | None = None) -> np.ndarray:
    """(D, C) export value, Rs crore, from sector value added (D, S).

    A line is zero before its ``active_from`` year (A-EC-G6), and its policy multiplier and ramp apply from then.
    ``year`` defaults to the calibration year (1948 sovereign, 1960 real), which is what the base year needs; a caller
    stepping a year should pass it, and ``step`` does.
    """
    yr = int(cal.year if year is None else year)
    live = np.maximum(yr - cal.active_from, 0)
    factor = np.where(yr >= cal.active_from, cal.mult * (1.0 + cal.slope * live), 0.0)
    share = cal.share if cal.late_from is None else np.where(yr >= cal.late_from, cal.share_late, cal.share)
    return va[:, cal.sector] * share * factor


def reserves_1948() -> float:
    """Canon Reserve Bank of Kerala reserves at the end of 1948 (month run: notes = reserves)."""
    m = json.loads((benchmark.RUNS / "month-1947-1948-s1948" / "months.json").read_text(encoding="utf-8"))
    return float(m["1948-12"]["money"]["rbk_reserves_crore"])


def initial(cal: ExternalCal, va: np.ndarray, y: np.ndarray) -> ExternalState:
    """State at the calibration year. Sovereign: canon reserves. Imports at the base close the benchmark's identity."""
    D = va.shape[0]
    z = np.zeros(D)
    ex = exports(cal, va)
    R = np.full(D, reserves_1948() if cal.mode == "sovereign" else 0.0)
    X = ex.sum(axis=1)
    return ExternalState(cal.year, R, R.copy(), ex, ex @ cal.partner, X, X.copy(), z, z.copy(), z.copy(), z.copy(), z.copy(),
                         z.copy(), z.copy(), np.full(D, np.inf), z.copy(), np.zeros(D, bool), z.copy())


def step(cal: ExternalCal, prev: ExternalState, year: int, ctx: dict, rng: np.random.Generator,
         hold_reserves: bool = False) -> ExternalState:
    """``ctx``: va (D,S), Y, C, G, I (D,), remit (D, Rs crore), ct (D,), deficit (D, fiscal overall deficit, +),
    interest (D,), other_net (D, Periyar lease less foreign service and dues: other current transfers).
    ``hold_reserves``: base year, whose reserves are the canon figure."""
    par = cal.par
    fin = par["finance"][cal.mode]
    peg = par["peg"]
    ex = exports(cal, ctx["va"], year)
    X = ex.sum(axis=1)
    M = X + (ctx["C"] + ctx["G"] + ctx["I"]) - ctx["Y"]
    fi = fin["interest_external_share"] * ctx["interest"]
    borrow = fin["borrow_external_share"] * np.maximum(ctx["deficit"], 0.0)
    fdi = fin["fdi_share_of_gdp"] * ctx["Y"]
    CA = X - M + ctx["remit"] + ctx["ct"] + ctx["other_net"] - fi
    KA = borrow + fdi
    bal = CA + KA
    if cal.mode == "sovereign":
        dR, settle = bal, np.zeros_like(bal)
        R = prev.reserves + (0.0 if hold_reserves else dR)
        N = prev.notes + (0.0 if hold_reserves else dR)       # currency board: notes follow reserves (fiduciary 0)
        if hold_reserves:
            dR = np.zeros_like(bal)
            settle = bal
    else:
        dR, settle = np.zeros_like(bal), bal
        R, N = prev.reserves, prev.notes
    xp = ex @ partners_for(cal, year)
    Mc = M                                                   # the imports the reserves must cover
    cb = peg.get("cover_basis") or {}
    if year >= int(cb.get("from", 9999)):                    # A-EC-G7: trade with India is in rupees at the 1:1 peg; imports
        Mc = np.maximum(M - xp[:, PARTNERS.index("india")], 0.0)   # from India taken as equal to exports to India
    cover = np.where(Mc > 0, R / np.maximum(Mc / 12, 1e-9), np.inf) if cal.mode == "sovereign" else np.full_like(bal, np.inf)
    hz = np.where(cover < peg["hazard_floor_months"],
                  np.minimum(0.9, peg["hazard_base"] + peg["hazard_slope"] * (peg["hazard_floor_months"] - cover)), 0.0)
    crisis = cover < peg["crisis_cover_months"]
    if len(crisis) > 1:
        crisis[1:] = rng.random(len(crisis) - 1) < hz[1:]
    proposals = []
    if crisis[0]:
        proposals.append({"year": year, "type": "balance_of_payments_crisis", "status": "proposed (canon: user approval needed)",
                          "reserves_crore": float(R[0]), "import_cover_months": float(cover[0]),
                          "options": ["devalue the rupee-peg", "import compression and tariffs", "borrow from India or an "
                                      "international lender on conditions", "let reserves fall and issue fiduciary notes"]})
    F = ctx["ct"] + ctx["other_net"] + borrow + fdi - fi
    ca_next = -F / np.maximum(ctx["Y"], 1e-9)
    if cal.mode == "sovereign":
        target = peg["cover_target_months"] * Mc / 12
        ca_next = ca_next + peg["kappa"] * (target - R) / np.maximum(ctx["Y"], 1e-9)
    return ExternalState(year, R, N, ex, xp, X, M, ctx["remit"], ctx["ct"], fi, CA, KA, dR, settle, cover, hz,
                         crisis, ca_next, proposals, need=-F / np.maximum(ctx["Y"], 1e-9), Mc=Mc, Y=ctx["Y"],
                         Y_prev=prev.Y if getattr(prev, "Y", None) is not None else ctx["Y"])


def closure_ca(state: ExternalState, reserves_crore: float, pol: dict, year: int) -> np.ndarray:
    """A-RB-1 (T-0105 step 6): next year's planned current account / GDP under the currency-board rule, with the Reserve Bank's own reserves
    (the RBK sheet at the December close) in place of the annual model's:
        ca = -F/Y + (money-demand growth + cover build) / Y
    money-demand growth = k x the change of nominal GDP (the public wants more notes as incomes grow: a wish to run a surplus the RBK must back with
    foreign exchange); cover build = kappa x (target - reserves), the target being `target_months` of the imports the reserves must cover, limited to
    plus or minus `cap_share_gdp` of GDP. `state` is the annual model's external state of the year just closed."""
    c = pol["closure"]
    months = float(c["target_months_from_1961"] if year >= 1961 else c["target_months"])
    Y = np.maximum(np.asarray(state.Y, float), 1e-9)
    target = months * np.asarray(state.Mc, float) / 12.0
    cap = float(c["cap_share_gdp"]) * Y
    build = np.clip(float(c["kappa"]) * (target - float(reserves_crore)), -cap, cap)
    dmoney = float(c["money_income_k"]) * (Y - np.asarray(state.Y_prev, float))
    return np.asarray(state.need, float) + (dmoney + build) / Y


def bop_identity(s: ExternalState, prev: ExternalState) -> float:
    """max |(R_t - R_{t-1}) + settlement - (CA + KA)|; zero when reserves follow the balance."""
    return float(np.abs((s.reserves - prev.reserves) + s.settlement - (s.CA + s.KA)).max())
