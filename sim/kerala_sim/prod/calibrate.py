"""The base year (D20 section 4): the opening establishments and the constants, pinned to the approved 1958 run.

Targets (econ.year of the approved December 1958): GDP (Rs crore), workers (thousand), value added and workers by
sector in percent, and the labour share beta by sector (econ_production.yaml A-EC14). The calibration guarantees:
    sum over a sector's goods of q0 x (value added per unit) = the sector's approved value added   (exact)
    sum over a sector's goods of workers                       = the sector's approved workers        (exact)
    sum over a sector's goods of wages                         = beta x value added                   (exact)
and that a step at base inputs reproduces the base year (A-PD-19: 1958 is a steady state; tested).
"""
from __future__ import annotations

import numpy as np
import yaml

from ..paths import SIM
from .catalog import SECTORS, Catalog
from .state import ProdState

# A-PD-20 (C): the owner of the opening bins by sector (named works carry their own owner).
OWNER_OF_SECTOR = {"modern_mfg": "domestic_group", "trade_transport_tourism": "household", "finance_realestate": "domestic_group",
                   "public_admin_edu_health": "state", "construction_utilities": "household"}
STATE_GOODS = ("electricity", "water_supply", "rail", "communications", "public_admin", "defence", "education", "shipping_ports")


def econ_betas() -> dict:
    p = yaml.safe_load((SIM / "params" / "econ_production.yaml").read_text(encoding="utf-8"))
    return {s: float(v[1]) for s, v in p["factor_shares"].items()}


def targets_from_econ_year(y: dict) -> dict:
    """econ.year (World channel) -> calibration targets."""
    return {"year": int(y["year"]), "gdp_crore": float(y["gdp_crore"]), "workers_k": float(y["workers_k"]),
            "va_pct": {s: float(y.get(f"va_{s}", 0.0)) for s in SECTORS},
            "emp_pct": {s: float(y.get(f"emp_{s}", 0.0)) for s in SECTORS}, "beta": econ_betas()}


def build(cat: Catalog, par: dict, tg: dict) -> ProdState:
    G, T = cat.G, cat.T
    b = cat.base.reindex(cat.goods)
    sec = cat.sector_of
    S = len(SECTORS)
    va_s = np.array([tg["gdp_crore"] * 100.0 * tg["va_pct"][s] / 100.0 for s in SECTORS])        # Rs lakh
    emp_s = np.array([tg["workers_k"] * tg["emp_pct"][s] / 100.0 for s in SECTORS])               # thousand
    sh = b["va_share"].to_numpy(float)
    tot = np.bincount(sec, weights=sh, minlength=S)
    sh = np.where(tot[sec] > 0, sh / np.where(tot[sec] > 0, tot[sec], 1.0), 0.0)
    va_g = va_s[sec] * sh
    base_t = np.array([cat.ti(f"{g}.base") for g in cat.goods])
    a_scale = np.ones(G)
    # A-PD-18: a non-tradable whose intermediate use at the base would exceed 90% of its output has all its input
    # coefficients scaled down to 90%, so the approved base is feasible (iterated with q0, which depends on A)
    for _ in range(6):
        A = cat.A[base_t] * a_scale[None, :]
        q0 = va_g / (1.0 - A.sum(axis=1))
        I0 = A.T @ q0
        over = (~cat.tradable) & (I0 > 0.9 * q0) & (I0 > 0)
        if not over.any():
            break
        a_scale[over] *= 0.9 * q0[over] / I0[over]
    s_m = b["import_share"].to_numpy(float)
    x = b["export_share"].to_numpy(float)
    fimp = b["final_import_lakh"].to_numpy(float)
    absorb = np.where(cat.tradable, np.where(s_m < 1.0, q0 * (1 - x) / np.maximum(1 - s_m, 1e-9), I0 + fimp), q0)
    f0 = absorb - I0
    absorb = np.where(f0 < 0, I0, absorb)
    f0 = np.maximum(f0, 0.0)
    fs = par["final_split"]
    split = {k: np.array([float((fs.get(g) or fs["default"]).get(k, 0.0)) for g in cat.goods]) for k in ("hh", "gov", "inv")}
    # labour, wages, capital
    lab_int = b["labour_int"].to_numpy(float)
    tw = np.array(par["tier_wage"], float)
    lw = np.bincount(sec, weights=q0 * lab_int, minlength=S)
    lab_unit = np.where(lw > 0, emp_s / np.where(lw > 0, lw, 1.0), 0.0)
    tierw = cat.tier @ tw
    wcost_base = np.bincount(sec, weights=q0 * lab_unit[sec] * lab_int * tierw[base_t], minlength=S)
    beta = np.array([tg["beta"].get(s, 0.6) for s in SECTORS])
    omega = np.where(wcost_base > 0, beta * va_s / np.where(wcost_base > 0, wcost_base, 1.0), 0.0)
    kap = np.array([float(par["capital_output"][s]) for s in SECTORS])
    dep = par["depreciation"]
    delta = np.array([float(dep.get(s, dep["default"])) for s in SECTORS])
    util0 = np.where(cat.tradable, par["base_util"], par["invest"]["target_util"])
    cap0 = q0 / util0
    labc0 = lab_unit[sec] * lab_int * tierw[base_t] * omega[sec]
    m0 = 1.0 - A.sum(axis=1) - labc0                      # base variable margin per unit of output, by good
    K0 = cap0 * kap[sec]
    prof0 = np.bincount(sec, weights=q0 * m0, minlength=S)
    Ks = np.bincount(sec, weights=K0, minlength=S)
    r0 = np.where(Ks > 0, prof0 / np.where(Ks > 0, Ks, 1.0) - delta, 0.0)
    r0_g = np.where(K0 > 0, q0 * m0 / np.where(K0 > 0, K0, 1.0) - delta[sec], r0[sec])   # A-PD-19: each good's 1958 return is its normal return

    owners = par["owners"]
    est = {k: np.zeros(0, int) for k in ("good", "tech", "div", "owner", "loss", "vint")}
    est.update({k: np.zeros(0) for k in ("n", "cap", "z")})
    est["name"] = []
    st = ProdState(year=int(tg["year"]), est=est, p=np.ones(G), W=1.0)
    dgood = par.get("division_good") or {}
    coop = par.get("coop_share") or {}
    for g in range(G):
        if cap0[g] <= 0:
            continue
        gname = cat.goods[g]
        dsh = np.array(dgood.get(gname, par["division_share"]), float)
        dsh = dsh / dsh.sum()
        own = "state" if gname in STATE_GOODS else OWNER_OF_SECTOR.get(SECTORS[sec[g]], "household")
        cs = float(coop.get(gname, 0.0))                      # A-PD-29
        for d in np.nonzero(dsh)[0]:
            if cs > 0:
                st.add(g, base_t[g], int(d), owners.index("cooperative"), 1.0, cap0[g] * dsh[d] * cs, 1.0, st.year)
            st.add(g, base_t[g], int(d), owners.index(own), 1.0, cap0[g] * dsh[d] * (1 - cs), 1.0, st.year)
    st.cum = np.zeros(T)
    st.cum[base_t] = q0 * float(par["learning"].get("base_history_years", 30))   # A-PD-11: 1958 practice has decades behind it
    st.cal = {"a_scale": a_scale, "q0": q0, "absorb0": absorb, "f0": f0, "hh0": f0 * split["hh"], "gov0": f0 * split["gov"],
              "inv0": f0 * split["inv"], "net0": q0 - absorb, "lab_int": lab_int, "lab_unit": lab_unit, "omega": omega,
              "kap": kap, "delta": delta, "m0": m0, "r0": r0, "r0_g": r0_g, "pull0": np.maximum(absorb, q0), "cap0": cap0, "util0": util0, "va_s": va_s, "emp_s": emp_s,
              "base_t": base_t, "va_real_s": np.bincount(sec, weights=q0 * (1.0 - A.sum(axis=1)), minlength=S)}
    st.hist = {"q": q0.copy(), "absorb": absorb.copy(), "cum_ref": st.cum.copy()}
    return st
