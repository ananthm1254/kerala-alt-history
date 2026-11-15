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
    carve_works(st, cat, par, sec, lab_unit, lab_int)
    return st


def enter(st: ProdState, cat: Catalog, par: dict, s: int, va_real: float, workers_k: float, beta: float, p_level: float) -> list:
    """A-PD-36: a sector with nothing at the base (it_business in 1958) enters the first year econ gives it value added.
    Its goods are calibrated then, as build() does for the base year: real value added `va_real` (Rs lakh, 1958 prices)
    split by prod.yaml entry_split, `workers_k` workers, labour share `beta`, a steady state at entry; the price of each
    good starts at `p_level` (the price level of the year). Returns the goods entered."""
    c = st.cal
    split = par.get("entry_split", {})
    gs = [g for g in range(cat.G) if cat.sector_of[g] == s and float(split.get(cat.goods[g], 0.0)) > 0]
    if not gs or va_real <= 0:
        return []
    A = cat.A * c["a_scale"][None, :]
    sh = np.array([float(split[cat.goods[g]]) for g in gs])
    sh = sh / sh.sum()
    bt = c["base_t"][gs]
    va_unit = 1.0 - A[bt].sum(axis=1)
    q0 = va_real * sh / va_unit
    lab_int = c["lab_int"][gs]
    c["lab_unit"][s] = workers_k / max(float((q0 * lab_int).sum()), 1e-12)
    tierw = cat.tier[bt] @ np.array(par["tier_wage"], float)
    wcost = float((q0 * c["lab_unit"][s] * lab_int * tierw).sum())
    c["omega"][s] = beta * va_real / max(wcost, 1e-12)
    util0 = np.where(cat.tradable[gs], par["base_util"], par["invest"]["target_util"])
    cap0 = q0 / util0
    labc = c["lab_unit"][s] * lab_int * tierw * c["omega"][s]
    m0 = va_unit - labc
    K0 = cap0 * c["kap"][s]
    r0g = q0 * m0 / np.maximum(K0, 1e-12) - c["delta"][s]
    fs = par["final_split"]
    for k, g in enumerate(gs):
        sp = fs.get(cat.goods[g]) or fs["default"]
        x = float(cat.base.loc[cat.goods[g], "export_share"]) if cat.tradable[g] else 0.0
        c["q0"][g], c["cap0"][g], c["util0"][g], c["m0"][g], c["r0_g"][g] = q0[k], cap0[k], util0[k], m0[k], r0g[k]
        c["absorb0"][g] = q0[k] * (1 - x)
        c["f0"][g] = c["absorb0"][g]
        c["net0"][g] = q0[k] * x
        for key in ("hh", "gov", "inv"):
            c[f"{key}0"][g] = c["f0"][g] * float(sp.get(key, 0.0))
        c["pull0"][g] = max(c["absorb0"][g], q0[k])
        st.p[g] = p_level
        dsh = np.array(par["division_share"], float)
        own = par["owners"].index(OWNER_OF_SECTOR.get(SECTORS[s], "household"))
        for d in np.nonzero(dsh)[0]:
            st.add(g, int(bt[k]), int(d), own, 1.0, cap0[k] * dsh[d] / dsh.sum(), 1.0, st.year)
    c["va_s"][s] = va_real
    c["emp_s"][s] = workers_k
    c["va_real_s"][s] = va_real
    c.setdefault("entry", {})[SECTORS[s]] = {"year": st.year, "real_index": None}
    return [cat.goods[g] for g in gs]


def carve_works(st: ProdState, cat: Catalog, par: dict, sec, lab_unit, lab_int) -> list:
    """A-PD-38: named works at the base year carved out of their good's bins in their division."""
    import pandas as pd
    from .catalog import PDIR
    p = PDIR / "works.csv"
    if not p.is_file():
        return []
    w = pd.read_csv(p)
    w = w[w.good.isin(cat.goods) & (w.founded.isna() | (w.founded <= st.year))]
    divs = [d.lower() for d in par["divisions"]]
    try:                                                   # the division of a work is its taluk's in the geography of the year
        from ..econ import regions
        tk = regions.build(st.year).taluks
        tdiv = dict(zip(tk.taluk, tk.division))
    except Exception:                                      # noqa: BLE001 - geography unavailable: the CSV's division
        tdiv = {}
    owners = par["owners"]
    e = st.est
    made, check, share_taken = [], [], {}
    for g, grp in w.groupby("good"):
        gi = cat.gi(g)
        for _, r in grp.iterrows():
            d = divs.index(str(tdiv.get(str(r.taluk), r.division)).lower())
            k = np.nonzero((e["good"] == gi) & np.array([x == "" for x in e["name"]]))[0]     # every division: the work is the industry
            if len(k) == 0:
                continue
            vol = float((e["cap"][k] * e["n"][k] * e["z"][k]).sum()) / max(1.0 - share_taken.get(gi, 0.0), 1e-9)
            share = min(float(par.get("works_share", 0.6)) / len(grp), float(par.get("works_cap", 0.9)))
            share_taken[gi] = share_taken.get(gi, 0.0) + share
            emp = vol * share * par["base_util"] * lab_unit[sec[gi]] * lab_int[gi] * 1000.0
            if pd.notna(r.workers):
                check.append({"work": r.work_id, "workers_model": round(emp), "workers_source": int(r.workers)})
            take = vol * share
            left = float((e["cap"][k] * e["n"][k] * e["z"][k]).sum())
            e["cap"][k] *= 1.0 - take / max(left, 1e-12)
            st.add(gi, int(e["tech"][k[0]]), d, owners.index(r.owner), 1.0, take, 1.0, int(r.founded) if pd.notna(r.founded) else st.year, name=r.work_id)
            e = st.est
            made.append(r.work_id)
    st.cal["works"] = {r.work_id: str(r.taluk) for _, r in w.iterrows()}
    st.cal["works_check"] = check            # model workers against the source's: a test of base_1958's split by good
    return made
