"""Production (DESIGN section 4, packet E1-1): capacity, catch-up TFP, factor movement, tradable supply, non-tradable
demand and the yearly fixed point. Arrays are (D, S); one region in E1-1 (regions are downscaled later, E1-6).

Capacity (A-EC14):    Y*_s = B_s A_s K_s^alpha_s L_s^beta_s            (land fixed, folded into B_s)
TFP (A-EC16):         dlnA_s = g_F m_s + lambda (-gap_s)(1 + theta_h h_gap) open^omega infra^psi rho + eps_s
                      gap_s += dlnA_s - g_F m_s                       (gap_s = ln A_s / A_F, frontier India)
Factors (A-EC17):     L_s = L sh_s,  sh_s(t) ~ sh_s(t-1) (v_s / v0_s)^mu_L,  v_s = VMP_s / mean VMP
                      K_s(t) = (1 - delta) K_s(t-1) + I_s(t-1),  I_s ~ K_s (r_s / r0_s)^mu_K
Closure (DESIGN 1):   tradables Y_s = Y*_s at their outside price (prices.traded);
                      non-tradables are demand-set:  D_s = w_s(y) C + g_s G + i_s I + m_s (goods value added) + f_s Yn,
                      C = Yn (1 + remittances - current account) - G - I,  G and I shares of Yn (A-EC18);
                      price and output from prices.nontraded. Iterated until |dYn| / Yn < tol.
Base (A-EC21):        real Kerala 1960-61 (NSDP at current prices, Census 1961 workers); every price = 1.
"""
from __future__ import annotations

import functools

from dataclasses import dataclass

import numpy as np
import yaml

from ..paths import SIM
from . import benchmark, inputs, prices
from .drivers import Drivers, drivers
from .state import SECTORS, Dims, EconState
from kerala_sim import yamlcache

PARAMS = SIM / "params" / "econ_production.yaml"
S = len(SECTORS)
IX = {s: j for j, s in enumerate(SECTORS)}
CONSUMER_TRADABLES = ("rice_food", "fisheries", "coconut_coir", "other_traditional", "modern_mfg")


def load_params() -> dict:
    return yamlcache.load(PARAMS)


def _vec(d: dict, default: float = 0.0) -> np.ndarray:
    return np.array([float(d.get(s, d.get("default", default))) for s in SECTORS])


# ---------------------------------------------------------------- base year (real mode)
def manufacturing_mix() -> dict:
    """Shares of manufacturing value added by engine sector, from the 1948 benchmark mix (A-EC21)."""
    bp, bc = benchmark._p(), benchmark.canon()
    si = bp["state_income_1950_51"]
    emp = {k: bc["modern_emp"][k] for k in benchmark.FACTORY}
    mix = dict.fromkeys(SECTORS, 0.0)
    for k, e in emp.items():
        mix[benchmark.FACTORY[k]] += si["factory"] * e / sum(emp.values())
    mix["coconut_coir"] += si["small_enterprises"] * bp["small_enterprises_coir_share"]
    mix["other_traditional"] += si["small_enterprises"] * (1 - bp["small_enterprises_coir_share"])
    tot = sum(mix.values())
    return {k: v / tot for k, v in mix.items() if v > 0}


def base_va(year: int, par: dict) -> tuple[np.ndarray, dict]:
    """(S,) value added, Rs crore at current prices, and the parts used to split the workforce."""
    n = lambda h: float(inputs.series(f"nsdp_current:{h}", "KERALA")[year]) / 100     # noqa: E731  lakh -> crore
    v = np.zeros(S)
    agri = n("Agriculture")
    lv = agri * par["base_1960"]["livestock_share_of_agriculture"]
    crops = benchmark.crop_split(benchmark._p())
    crop_va = {k: (agri - lv) * sh for k, sh in crops.items()}
    for k, x in crop_va.items():
        v[IX[k]] += x
    v[IX["rice_food"]] += lv
    v[IX["fisheries"]] += n("Fishing")
    v[IX["forestry_mining"]] += n("Forestry and logging") + n("Mining and quarrying")
    mix = manufacturing_mix()
    for k, sh in mix.items():
        v[IX[k]] += n("Manufacturing") * sh
    v[IX["construction_utilities"]] += n("Construction") + n("Electricity, gas, water supply")
    trade = n("Trade, hotels and restaurants") + n("Transport, storage and communication")
    v[IX["trade_transport_tourism"]] += trade
    bank = n("Banking and insurance")
    v[IX["finance_realestate"]] += bank + n("Real estate and ownership of dwellings")
    v[IX["public_admin_edu_health"]] += n("Public administration") + n("Other services")
    return v, {"crop_va": crop_va, "livestock": lv, "mix": mix, "bank_of_trade": bank / (trade + bank),
               "construction": n("Construction")}


def base_workers(year: int, total: float, parts: dict, va: np.ndarray) -> np.ndarray:
    """(S,) workers, thousand, from Census shares (the census year nearest the base year)."""
    cy = 1961 if year < 1966 else 1971 if year < 1976 else 1981
    w = lambda k: float(inputs.series(f"workers_share:{k}", "KERALA")[cy]) / 100 * total   # noqa: E731
    e = np.zeros(S)
    farm = w("cultivators") + w("agricultural labourers")
    cv = parts["crop_va"]
    for k, x in cv.items():
        e[IX[k]] += farm * x / sum(cv.values())
    other = {"plantations": va[IX["plantations"]], "fisheries": va[IX["fisheries"]],
             "forestry_mining": va[IX["forestry_mining"]], "rice_food": parts["livestock"]}
    rest = w("primary") - farm
    for k, x in other.items():
        e[IX[k]] += rest * x / sum(other.values())
    coir = benchmark._p()["small_enterprises_coir_share"]
    e[IX["coconut_coir"]] += w("household industry") * coir
    e[IX["other_traditional"]] += w("household industry") * (1 - coir)
    for k, sh in parts["mix"].items():
        e[IX[k]] += w("manufacturing other than household") * sh
    e[IX["construction_utilities"]] += w("construction")
    tt = w("trade and commerce") + w("transport storage communication")
    e[IX["finance_realestate"]] += tt * parts["bank_of_trade"]
    e[IX["trade_transport_tourism"]] += tt * (1 - parts["bank_of_trade"])
    e[IX["public_admin_edu_health"]] += w("other services")
    return e


@dataclass
class Calib:
    year: int
    va0: np.ndarray
    alpha: np.ndarray
    beta: np.ndarray
    scale: np.ndarray
    active: np.ndarray
    nt: np.ndarray
    v0: np.ndarray        # VMP relative to mean, base
    r0: np.ndarray        # rental rate relative to mean, base
    w0: np.ndarray        # consumer budget shares, base
    eps: np.ndarray       # Engel elasticities
    extra: np.ndarray     # coefficients of the non-consumption demand terms (see demand_extra())
    ic: float             # construction value added per unit of investment
    y0: float             # real GDP per head, base
    base: Drivers
    drv_fn: object = None  # year -> Drivers (the pipeline injects sovereign overrides here)
    mode: str = "real"     # selects the border-price pass-through (prices.traded)


@dataclass
class Core:
    year: int
    K: np.ndarray
    L: np.ndarray
    lnA: np.ndarray
    gap: np.ndarray
    P: np.ndarray
    Y: np.ndarray
    Ystar: np.ndarray
    v: np.ndarray
    r: np.ndarray
    I_s: np.ndarray
    macro: dict


def calibrate(year: int, D: int, par: dict) -> tuple[Calib, Core]:
    """Real mode: Kerala at ``year`` (1960 = 1960-61) from the DES state accounts and Census shares."""
    ypl = par["tfp"]["years_per_lit"]
    base = drivers(year, par, ypl)
    va, parts = base_va(year, par)
    Ltot = base.pop * base.wpr / 100
    L = base_workers(year, Ltot, parts, va)
    dm = par["demand"]
    Yn = va.sum()
    G = base.govt_share * dm["govt_consumption_of_revenue_spending"] * Yn
    I = base.invest_share * Yn
    return _finish(year, D, par, va, L, base, G, I, parts["construction"], functools.partial(drivers, params=par, years_per_lit=ypl))   # picklable (resume)


def calibrate_benchmark(D: int, par: dict, bm=None, over: dict | None = None) -> tuple[Calib, Core]:
    """Sovereign mode: the approved 1948 benchmark (E0-5). ``over`` = driver overrides held for every year
    (pop, wpr ...); the pipeline adds per-year ones through ``Calib.drv_fn``."""
    bm = bm or benchmark.build()
    ypl = par["tfp"]["years_per_lit"]
    pop = sum(bm.canon["pop"].values()) / 1e3
    over = {"pop": pop, **(over or {})}
    base = drivers(1948, par, ypl, over)
    va, L = bm.state["gva_nat"][0], bm.emp_nat
    m = bm.state.meta
    constr = float(va[IX["construction_utilities"]])
    cal, core = _finish(1948, D, par, va, L, base, m["Gc"], m["I"], constr,
                        functools.partial(drivers, params=par, years_per_lit=ypl, over=over))      # picklable (resume)
    cal.mode = "sovereign"
    return cal, core


def _finish(year, D, par, va, L, base, G, I, construction_va, drv_fn) -> tuple[Calib, Core]:
    fs = par["factor_shares"]
    alpha = np.array([fs[s][0] for s in SECTORS])
    beta = np.array([fs[s][1] for s in SECTORS])
    active = (va > 0) & (L > 0)
    nt = np.array([s in par["non_tradable"] for s in SECTORS])
    ky = float(inputs.series("rnna", "IND")[year if year >= 1950 else 1950] /
               inputs.series("rgdpna", "IND")[year if year >= 1950 else 1950])
    abar = np.average(alpha[active], weights=va[active])
    K = np.where(active, ky * va * alpha / abar, 0.0)
    scale = np.where(active, va / np.maximum(K, 1e-12) ** alpha / np.maximum(L, 1e-12) ** beta, 0.0)
    vmp = np.where(active, beta * va / np.maximum(L, 1e-12), 0.0)
    v0 = np.where(active, vmp / (vmp @ L / L.sum()), 1.0)
    rr = np.where(active, alpha * va / np.maximum(K, 1e-12), 0.0)
    r0 = np.where(active, rr / (rr @ K / K.sum()), 1.0)
    # demand at base: G, I, margins; consumption shares of non-tradables are the residual
    dm = par["demand"]
    Yn = va.sum()
    C = Yn * (1 + dm["remittances_gdp"] - dm["current_account_gdp"]) - G - I
    extra = np.zeros(S)
    extra[IX["public_admin_edu_health"]] = dm["govt_wage_share"]
    ic = dm["construction_share_of_investment"]
    ic = construction_va / I if ic == "calibrate" else float(ic)
    extra[IX["construction_utilities"]] = ic
    extra[IX["trade_transport_tourism"]] = dm["trade_margin_on_goods"]
    extra[IX["finance_realestate"]] = dm["finance_share_of_gdp_intermediate"]
    goods = va[~nt].sum()
    other = demand_extra(extra, G, I, goods, Yn)
    cN = (va - other) * nt / C
    if (cN < 0).any():
        bad = [SECTORS[j] for j in np.flatnonzero(cN < 0)]
        raise ValueError(f"base demand exceeds value added for {bad}; lower their A-EC18 coefficients")
    w0 = cN.copy()
    ct = np.array([s in CONSUMER_TRADABLES for s in SECTORS])
    w0[ct] = (1 - cN.sum()) * va[ct] / va[ct].sum()
    eps = _vec(par["engel"], 1.0)
    cal = Calib(year, va, alpha, beta, scale, active, nt, v0, r0, w0, eps, extra, ic, va.sum() / base.pop, base, drv_fn)
    t = lambda x: np.tile(x, (D, 1))          # noqa: E731
    I_s = t(I * K / K.sum())                  # base investment, spread on capital (P_I = 1)
    Ltot = float(L.sum())
    core = Core(year, t(K), t(L), np.zeros((D, S)), t(np.where(active, par["tfp"]["gap0"], 0.0)), np.ones((D, S)),
                t(va), t(va), t(v0), t(r0), I_s,
                {"Yn": np.full(D, Yn), "G": np.full(D, G), "I": np.full(D, I), "C": np.full(D, C),
                 "pop": base.pop, "Ltot": Ltot})
    return cal, core


def demand_extra(extra: np.ndarray, G, I, goods, Yn) -> np.ndarray:
    """Non-consumption nominal demand for each non-tradable: wages in G, construction in I, margins, finance."""
    G, I, goods, Yn = np.broadcast_arrays(*(np.asarray(x, dtype=float) for x in (G, I, goods, Yn)))
    out = np.zeros(G.shape + (S,))
    for k, base in (("public_admin_edu_health", G), ("construction_utilities", I),
                    ("trade_transport_tourism", goods), ("finance_realestate", Yn)):
        out[..., IX[k]] = extra[IX[k]] * base
    return out


# ---------------------------------------------------------------- one year
def step(core: Core, cal: Calib, par: dict, rng: np.random.Generator, drv: Drivers | None = None) -> Core:
    year = core.year + 1
    drv = drv or cal.drv_fn(year)
    D = core.K.shape[0]
    tp, mob, dm = par["tfp"], par["mobility"], par["demand"]
    act = cal.active
    # TFP: frontier growth plus catch-up
    gF = np.where(np.array(SECTORS) == "it_business", drv.g_world, drv.g_india) * _vec(tp["frontier_mult"], 1.0)
    conv = tp["lambda"] * np.maximum(0.0, -core.gap) * (1 + tp["theta_h"] * drv.school_gap) * tp["rho"]   # no negative catch-up above the frontier
    eps = rng.normal(0.0, tp["sigma"], (D, S))
    eps[0] = 0.0
    add = float(tp.get("trend_add", 0.0)) if year >= int(tp.get("trend_add_from", 9999)) else 0.0      # A-EC-G3 (T-0087 B5): a refit of the pre-plan trend from 1954, zero before
    for y0, v in tp.get("trend_add_steps") or []:                                                       # A-EC-G4: the refit with the smoothed frontier, from its year
        if year >= int(y0):
            add = float(v)
    rd = getattr(drv, "research_dlnA", None)                    # D24 E5 (A-RS-9): research above or below its base level; it closes the gap like any
    rd = np.zeros(S) if rd is None else np.asarray(rd, float)    # domestic gain, so catch-up slows as it does
    dlnA = np.where(act, gF + conv + eps + add + rd[None, :], 0.0)
    off = getattr(drv, "trend_add_off", None)                    # D20 (b), A-PD-L2: the retired sectors' addition leaves output (lnA), not the prices below
    dlnA_out = dlnA if off is None else np.where(act, dlnA - add * np.asarray(off, float)[None, :], 0.0)
    lnA, gap = core.lnA + dlnA_out, core.gap + np.where(act, conv + eps + rd[None, :], 0.0)
    # factors
    Ltot = drv.pop * drv.wpr / 100
    sh = np.where(act, core.L * (core.v / cal.v0) ** mob["labour_mu"], 0.0)
    L = Ltot * sh / sh.sum(axis=1, keepdims=True)
    K = (1 - mob["delta"]) * core.K + core.I_s
    Ystar = np.where(act, cal.scale * np.exp(lnA) * K ** cal.alpha * np.maximum(L, 1e-12) ** cal.beta, 0.0)
    # prices of tradables and the cost push on non-tradables
    PT = prices.traded(drv, cal.base, par, cal.mode)
    T = act & ~cal.nt
    wT = cal.va0 * T
    pT_prev = (core.P * wT).sum(axis=1) / wT.sum()
    pT_now = np.nansum(PT * wT) / wT.sum()
    dlnA_T = (dlnA * wT).sum(axis=1) / wT.sum()
    Pc = core.P * np.exp(np.log(pT_now / pT_prev)[:, None] + dlnA_T[:, None] - dlnA)
    P = np.where(cal.nt, Pc, np.nan_to_num(PT)[None, :])
    Y = np.where(cal.nt, core.Y, Ystar)
    # fixed point on nominal income
    fp = par["fixed_point"]
    remit = drv.remit_gdp if drv.remit_gdp is not None else dm["remittances_gdp"]
    ca = drv.ca_gdp if drv.ca_gdp is not None else dm["current_account_gdp"]
    Yn = (P * Y).sum(axis=1)
    for it in range(fp["max_iter"]):
        yrel = Y.sum(axis=1) / drv.pop / cal.y0
        G = (drv.g_cons_share if drv.g_cons_share is not None
             else drv.govt_share * dm["govt_consumption_of_revenue_spending"]) * Yn
        I = drv.invest_share * Yn
        C = Yn * (1 + remit - ca) - G - I
        w = prices.budget_shares(cal.w0, cal.eps, yrel)
        dem = w * C[:, None] + demand_extra(cal.extra, G, I, (P * Y * T).sum(axis=1), Yn)
        pN, yN = prices.nontraded(Pc, dem, Ystar, par["prices"]["kappa"])
        P = np.where(cal.nt & act, pN, P)
        Y = np.where(cal.nt & act, yN, Y)
        Yn_new = (P * Y).sum(axis=1)
        done = np.max(np.abs(Yn_new - Yn) / Yn_new) < fp["tol"]
        Yn = Yn_new
        if done:
            break
    else:
        raise RuntimeError(f"{year}: fixed point did not converge in {fp['max_iter']} iterations")
    link = getattr(drv, "cpi_link", None)                       # T-0128: the price level has one owner (the World's consumer prices); relative prices stay econ's
    if link is not None:
        g_own = float(prices.cpi(P, cal.w0, cal.eps, yrel)[0] / prices.cpi(core.P, cal.w0, cal.eps, np.asarray(core.macro.get("yrel", np.ones(D))))[0])
        f = float(link) / g_own
        P, Yn, G, I, C = P * f, Yn * f, G * f, I * f, C * f
    # marginal products for next year's factor movement, and investment by sector
    VA = P * Y
    vmp = np.where(act, cal.beta * VA / np.maximum(L, 1e-12), 0.0)
    v = np.where(act, vmp / ((vmp * L).sum(axis=1, keepdims=True) / L.sum(axis=1, keepdims=True)), 1.0)
    ic = cal.ic
    P_I = ic * P[:, IX["construction_utilities"]] + (1 - ic) * P[:, IX["modern_mfg"]]
    rr = np.where(act, cal.alpha * VA / (P_I[:, None] * np.maximum(K, 1e-12)), 0.0)
    r = np.where(act, rr / ((rr * K).sum(axis=1, keepdims=True) / K.sum(axis=1, keepdims=True)), 1.0)
    wI = np.where(act, K * (r / cal.r0) ** mob["capital_mu"], 0.0)
    wts = getattr(drv, "invest_weights", None)
    if wts is not None and np.asarray(wts, float).sum() > 0:           # D16 4.3 (A-IN-10): from phase 5 live the register's asset-sector shares replace the spread K x (r/r0)^mu
        wI = np.where(act, np.broadcast_to(np.asarray(wts, float), K.shape), 0.0)
        ks = float(getattr(drv, "invest_k_share", 1.0))
    else:
        ks = 1.0
    I_s = (I * ks / P_I)[:, None] * wI / np.maximum(wI.sum(axis=1, keepdims=True), 1e-300)
    macro = {"Yn": Yn, "G": G, "I": I, "C": C, "pop": drv.pop, "Ltot": Ltot, "iter": it + 1,
             "P_I": P_I, "yrel": yrel, "drv": drv}
    return Core(year, K, L, lnA, gap, P, Y, Ystar, v, r, I_s, macro)


# ---------------------------------------------------------------- state
def to_state(core: Core, cal: Calib, par: dict) -> EconState:
    D = core.K.shape[0]
    s = EconState.zeros(core.year, Dims(D=D, R=1), mode="real", base_year=cal.year)
    r = lambda x: x[:, None, :]          # noqa: E731
    va = core.P * core.Y
    for k, x in {"gva": r(va), "employment": r(core.L), "capital": r(core.K), "tfp": r(np.exp(core.lnA)),
                 "output_real": r(core.Y), "capacity": r(core.Ystar), "tfp_gap": r(core.gap),
                 "vmp_ratio": r(core.v), "rent_ratio": r(core.r), "invest_real": r(core.I_s)}.items():
        s[k] = x
    s["gva_nat"], s["price"] = va, core.P
    m = core.macro
    s["gdp"], s["consumption"], s["govt_consumption"], s["investment_total"] = m["Yn"], m["C"], m["G"], m["I"]
    yrel = np.asarray(m.get("yrel", np.ones(D)))
    s["cpi"] = prices.cpi(core.P, cal.w0, cal.eps, yrel)[:, None]
    q = prices.cpi_by_quintile(core.P, cal.w0, cal.eps, yrel, par["prices"]["quintile_sigma"])
    s["cpi_cell"] = np.repeat(q, 3, axis=1)[:, None, :]           # cell h = quintile * 3 + community
    s["rer_tn"] = prices.rer_internal(core.P, cal.va0 * cal.active, cal.nt & cal.active)[:, None]
    return s


# ---------------------------------------------------------------- run
def run(start: int, end: int, D: int = 1, seed: int = 0, par: dict | None = None):
    """Real mode: calibrate on ``start`` (1960 = 1960-61) and step to ``end``. Returns (states by year, Calib)."""
    par = par or load_params()
    rng = np.random.default_rng(seed)
    cal, core = calibrate(start, D, par)
    states = {start: to_state(core, cal, par)}
    for _ in range(start, end):
        core = step(core, cal, par, rng)
        states[core.year] = to_state(core, cal, par)
    return states, cal


def annual(states: dict) -> "pd.DataFrame":
    """One row a year, means over draws: GDP, real growth (chained), prices, sector and worker shares (percent)."""
    import pandas as pd
    rows, prev = [], None
    for y, s in sorted(states.items()):
        va, P, Y = s["gva_nat"], s["price"], s["output_real"][:, 0]
        L = s["employment"][:, 0]
        g = np.nan if prev is None else float(np.mean((prev["price"] * Y).sum(1) / prev["gva_nat"].sum(1)) - 1)
        row = {"year": y, "gdp_crore": float(va.sum(1).mean()), "real_growth_pct": 100 * g,
               "workers_k": float(L.sum(1).mean()), "cpi": float(s["cpi"].mean()),
               "cpi_q1": float(s["cpi_cell"][:, 0, 0].mean()), "cpi_q5": float(s["cpi_cell"][:, 0, 12].mean()),
               "rer_tn": float(s["rer_tn"].mean()), "investment_share": float((s["investment_total"] / va.sum(1)).mean())}
        for j, k in enumerate(SECTORS):
            row[f"va_{k}"] = float((100 * va[:, j] / va.sum(1)).mean())
            row[f"emp_{k}"] = float((100 * L[:, j] / L.sum(1)).mean())
        rows.append(row)
        prev = s
    return pd.DataFrame(rows)
