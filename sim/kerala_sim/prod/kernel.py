"""The production layer's annual step (D20 section 3). Pure: (state, catalogue, params, inputs) -> (state, outputs).

Inputs (dict; every key optional, a missing key leaves the base value):
    year           the year being made (state.year + 1)
    hh_growth      {household category: real factor against the base year}; "all" for goods with no category
    income_pc      real income per head against the base year (Engel shift within a category, A-PD-6)
    gov_growth, inv_growth   real factors against the base year
    export_growth  (G,) or float: real world-demand factor for exports (a capacity pull for tradables)
    p_border       (G,) tradable price index against the base year (default: unchanged)
    wage_index     nominal earnings index against the base year (default 1)
    militancy      (S,) 0..1 union militancy by sector (labour engine)
    power_ok       0..1 share of power demand met (development engine)
    hurdle_rel     (S,) the hurdle against its base value (firms engine); default 1
    mode           "sovereign" | "real" (technique availability, A-PD-10)
    frozen         True: no switches, no learning, entrants keep the base technique (the twin)
    setups         list of active setup dicts (P6)
Deterministic (canon draw); an ensemble adds noise outside the kernel.
"""
from __future__ import annotations

import numpy as np

from .catalog import SECTORS, Catalog
from .state import ProdState

S = len(SECTORS)


def _vec(x, n, default):
    if x is None:
        return np.full(n, default, float)
    a = np.asarray(x, float)
    return np.full(n, float(a)) if a.ndim == 0 else a


def demand(st: ProdState, cat: Catalog, inp: dict) -> np.ndarray:
    """(G,) domestic final demand in volume."""
    c = st.cal
    hg = inp.get("hh_growth") or {}
    allg = float(hg.get("all", 1.0))
    cat_g = np.array([float(hg.get(l, allg)) if l else allg for l in cat.les])
    y = float(inp.get("income_pc", 1.0))
    eng = y ** (cat.elast - 1.0)
    hh0 = c["hh0"]
    # renormalise the Engel shift within each category so a category's total follows its own growth
    keys = [l or "_" for l in cat.les]
    norm = np.ones(cat.G)
    for k in set(keys):
        m = np.array([x == k for x in keys])
        den = (hh0[m] * eng[m]).sum()
        if den > 0:
            norm[m] = hh0[m].sum() / den
    return hh0 * cat_g * eng * norm + c["gov0"] * float(inp.get("gov_growth", 1.0)) + c["inv0"] * float(inp.get("inv_growth", 1.0))


def commission(st: ProdState, cat: Catalog, par: dict, new: list, close: list, year: int) -> None:
    """A-PD-38: decisions on named works. `new`: [{work_id, good, division, owner, capacity (Rs lakh of output a year at
    1958 prices), tech (optional, else the cheapest available now)}]; `close`: [work_id]. A commissioned work's
    capacity is its own (it does not come out of the bins); a closed work keeps its row with no capacity."""
    e = st.est
    for w in new:
        if w["work_id"] in e["name"]:
            continue
        g = cat.gi(w["good"])
        t = cat.ti(w["tech"]) if w.get("tech") else int(st.cal["base_t"][g])
        if not w.get("tech"):
            avail = cat.available(year, w.get("mode", "sovereign"), par) & (cat.good_of == g)
            if avail.any():
                ix = np.nonzero(avail)[0]
                t = int(ix[np.argmin(cat.cap_rel[ix] * cat.lab_rel[ix])])     # the newest practice: least capital and labour
        d = [x.lower() for x in par["divisions"]].index(str(w.get("division", "travancore")).lower())
        st.add(g, t, d, par["owners"].index(w.get("owner", "state")), 1.0, float(w["capacity"]) / st.cal["util0"][g], 1.0, year,
               name=w["work_id"])
        e = st.est
        if w.get("taluk"):
            st.cal.setdefault("works", {})[w["work_id"]] = w["taluk"]
    for wid in close:
        if wid in e["name"]:
            e["cap"][e["name"].index(wid)] = 0.0


def enter_sectors(st: ProdState, cat: Catalog, par: dict, inp: dict) -> list:
    """A-PD-36: sectors with no capacity that econ now gives value added enter (calibrate.enter), and their base
    demand is rescaled so this year's demand equals their output at entry."""
    es = inp.get("econ_sector")
    if not es:
        return []
    from . import calibrate
    c = st.cal
    out = []
    for j in range(S):
        has = np.isin(st.est["good"], np.nonzero(cat.sector_of == j)[0]).any()
        if has or float(es["va_real"][j]) <= 0 or float(es["workers"][j]) <= 0:
            continue
        gs = calibrate.enter(st, cat, par, j, float(es["va_real"][j]), float(es["workers"][j]), float(es["beta"][j]), float(es["p_level"]))
        if not gs:
            continue
        ix = [cat.gi(g) for g in gs]
        f_now = demand(st, cat, inp)[ix]
        for key, grow in (("hh0", None), ("gov0", float(inp.get("gov_growth", 1.0))), ("inv0", float(inp.get("inv_growth", 1.0)))):
            if grow is not None:
                c[key][ix] = c[key][ix] / max(grow, 1e-9)
        f_new = demand(st, cat, inp)[ix]
        # one more pass for the household part (the Engel renormalisation depends on hh0): scale hh0 so f = f0
        hh_part = f_new - c["gov0"][ix] * float(inp.get("gov_growth", 1.0)) - c["inv0"][ix] * float(inp.get("inv_growth", 1.0))
        want = c["f0"][ix] - c["gov0"][ix] * float(inp.get("gov_growth", 1.0)) - c["inv0"][ix] * float(inp.get("inv_growth", 1.0))
        c["hh0"][ix] = np.where(hh_part > 0, c["hh0"][ix] * want / np.maximum(hh_part, 1e-12), c["hh0"][ix])
        c["pull0"][ix] = c["pull0"][ix] * np.maximum(demand(st, cat, inp)[ix], 1e-12) / np.maximum(c["f0"][ix], 1e-12)
        out += gs
    return out


def unit_costs(st: ProdState, cat: Catalog, par: dict, W: float, A: np.ndarray, lu: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Per establishment: variable cost and labour (thousand workers) per unit of output. `lu` = workers per unit by
    sector after the productivity drift (A-PD-33); the calibrated lab_unit when None."""
    c, e = st.cal, st.est
    t, g = e["tech"], e["good"]
    s = cat.sector_of[g]
    tw = np.array(par["tier_wage"], float)
    lu = c["lab_unit"] if lu is None else lu
    lab = lu[s] * c["lab_int"][g] * cat.lab_rel[t] / e["z"]
    labc = lab * (cat.tier[t] @ tw) * c["omega"][s] * W * c.get("wfac", np.ones(cat.G))[g]       # A-PD-40
    mat = A[t] @ st.p
    return mat + labc, lab


def place(vol: float, d0: int, P, frac: float) -> list[tuple[int, float]]:
    """D23 L5 (A-LK-14): an addition of `vol` from a unit in division d0: (1 - frac) stays in d0, frac is spread over the divisions by P
    (expected shares, no draws). Without P or with frac 0 everything stays in place."""
    if P is None or frac <= 0:
        return [(d0, vol)]
    P = np.asarray(P, float)
    P = P / max(P.sum(), 1e-12)
    out = {d0: vol * (1.0 - frac)}
    for d in np.nonzero(P > 0)[0]:
        out[int(d)] = out.get(int(d), 0.0) + vol * frac * float(P[d])
    return [(d, v) for d, v in out.items() if v > 0]


def location_probs(beta: dict, wage_d, unemp_d, power_d, port_dg, cluster_dg, travel_d=None, policy_dg=None) -> np.ndarray:
    """D23 L5 (A-LK-15): (5, G) logit placement probabilities over divisions for each good:
    a = b_w ln(wage) + b_u unemp + b_pow ln(power) + b_port port + b_t travel + b_c ln(cluster) + policy."""
    D, G = np.asarray(cluster_dg).shape
    a = (float(beta.get("wage", 0.0)) * np.log(np.maximum(np.asarray(wage_d, float), 1e-9))[:, None]
         + float(beta.get("unemp", 0.0)) * np.asarray(unemp_d, float)[:, None]
         + float(beta.get("power", 0.0)) * np.log(np.maximum(np.asarray(power_d, float), 1e-9))[:, None]
         + float(beta.get("port", 0.0)) * np.asarray(port_dg, float)
         + float(beta.get("travel", 0.0)) * (np.zeros(D) if travel_d is None else np.asarray(travel_d, float))[:, None]
         + float(beta.get("cluster", 0.0)) * np.log(np.maximum(np.asarray(cluster_dg, float), 1e-3)))
    if policy_dg is not None:
        a = a + np.asarray(policy_dg, float)
    a = a - a.max(axis=0, keepdims=True)
    w = np.exp(a)
    return w / w.sum(axis=0, keepdims=True)


def step(st0: ProdState, cat: Catalog, par: dict, inp: dict) -> tuple[ProdState, dict]:
    entered = []
    if inp.get("econ_sector"):
        st0 = st0.copy()
        st0.p = np.where(cat.tradable, _vec(inp.get("p_border"), cat.G, 1.0), st0.p)
        entered = enter_sectors(st0, cat, par, inp)      # A-PD-36, before the year so the new bins take part in it
    if inp.get("commission") or inp.get("close"):
        st0 = st0.copy()
        commission(st0, cat, par, inp.get("commission") or [], inp.get("close") or [], int(inp.get("year", st0.year + 1)))
    st = st0.copy()
    year = int(inp.get("year", st.year + 1))
    c, e = st.cal, st.est
    frozen = bool(inp.get("frozen", False))
    mode = inp.get("mode", "sovereign")
    A = cat.A * c["a_scale"][None, :]
    W = float(inp.get("wage_index", 1.0))
    # A-PD-33: labour productivity drift by sector, common to every technique and to the frozen twin (so the technique
    # index still measures techniques alone): the sector's output per worker against the base, from econ (lab_prod)
    lu = c["lab_unit"] / np.maximum(_vec(inp.get("lab_prod"), S, 1.0), 1e-9)
    mk, iv, ad = par["market"], par["invest"], par["adopt"]
    # prices of tradables
    pb = _vec(inp.get("p_border"), cat.G, 1.0)
    st.p = np.where(cat.tradable, pb, st.p)
    f = demand(st, cat, inp)
    cap = st.capacity()
    g_of = e["good"]
    Cg = np.bincount(g_of, weights=cap, minlength=cat.G)
    vc, lab = unit_costs(st, cat, par, W, A, lu)
    pe = st.p[g_of]
    m = (pe - vc) / np.maximum(pe, 1e-12)
    m0 = c["m0"][g_of]
    trd = cat.tradable[g_of]
    u_T = np.clip(c["util0"][g_of] + mk["util_slope"] * (m - m0), 0.3, mk["util_max"])
    mat_e = (A[e["tech"]] @ st.p)
    u_T = np.where(pe < mat_e, 0.0, u_T)                  # a unit stops only when the price does not cover its materials: household
                                                          # producers (coir spinning, handloom) keep working below a full wage (A-PD-22)
    # fixed point: non-tradables meet demand (final + intermediate) up to util_max
    q_e = np.where(trd, cap * u_T, cap * c["util0"][g_of])
    for _ in range(60):
        I = (A[e["tech"]] * q_e[:, None]).sum(axis=0)
        D = f + I
        ratio = np.where(Cg > 0, D / np.where(Cg > 0, Cg, 1.0), 0.0)
        qn = np.where(trd, q_e, cap * np.minimum(ratio[g_of], mk["util_max"]))
        if np.max(np.abs(qn - q_e)) < 1e-9 * max(1.0, q_e.sum()):
            q_e = qn
            break
        q_e = qn
    I = (A[e["tech"]] * q_e[:, None]).sum(axis=0)
    D = f + I
    q = np.bincount(g_of, weights=q_e, minlength=cat.G)
    unmet = np.where(~cat.tradable, np.maximum(D - q, 0.0), 0.0)
    net = np.where(cat.tradable, q - D, 0.0)              # net exports by good (negative = imports)
    # non-tradable prices: cost plus the base margin, times demand pressure, adjusted partly (A-PD-7)
    vc_g = np.bincount(g_of, weights=vc * q_e, minlength=cat.G) / np.maximum(q, 1e-12)
    vc_g = np.where(q > 0, vc_g, st.p)
    press = np.where(Cg > 0, (D / np.maximum(Cg * c["util0"], 1e-12)), 1.0) ** (1.0 / mk["nontradable_price_elasticity"])
    p_target = (vc_g + c["m0"] * W) * np.clip(press, 0.5, 2.0)   # A-PD-7b: cost plus the base margin, the margin moving with earnings
    p_target = np.where(q > 0, p_target, st.p)             # a good nobody makes keeps its price
    st.p = np.where(cat.tradable, st.p, st.p + mk["price_adjust"] * (p_target - st.p))
    # profits and returns
    s_e = cat.sector_of[g_of]
    inv0 = c["inv0"]
    pK = float((inv0 * st.p).sum() / max(inv0.sum(), 1e-12))     # price of capital goods (the investment basket)
    K_e = cap * c["kap"][s_e] * cat.cap_rel[e["tech"]] / e["z"]
    prof = q_e * (st.p[g_of] - vc)
    r_e = np.where(K_e > 0, prof / np.maximum(K_e * pK, 1e-12) - c["delta"][s_e], 0.0)
    h = c["r0_g"][g_of] * _vec(inp.get("hurdle_rel"), S, 1.0)[s_e]
    # ---- investment: replacement and growth go to the cheapest available technique (vintage turnover)
    avail = np.ones(cat.T, bool) if not frozen else np.isin(np.arange(cat.T), c["base_t"])
    if not frozen:
        avail = cat.available(year, mode, par) & cat.prereq_ok(inp.get("prereq_ok"))     # power, port, irrigation, licence (P6 setups)
        avail &= ~banned_mask(cat, {**(par.get("banned") or {}), **(inp.get("banned") or {})}, year)      # A-PD-30
        avail |= np.isin(np.arange(cat.T), c["base_t"])
    militancy = _vec(inp.get("militancy"), S, 0.0)
    power_ok = float(inp.get("power_ok", 1.0))
    fc_t = full_cost_by_tech(st, cat, par, W, A, avail, power_ok, cat.cap_rel_at(year, mode, par), lu)
    # A-PD-35: epidemic diffusion (Griliches 1957, Mansfield 1961). A new technique's share of its good's capacity is
    # capped by a logistic in the years since it first became available in Kerala; new and converted capacity beyond
    # the cap stays with the incumbent technique. diffusion_speed (by sector, input) scales the slope: extension services.
    headroom = Headroom(st, cat, par, year, mode, _vec(inp.get("diffusion_speed"), S, 1.0)) if not frozen else None
    exp_g = _vec(inp.get("export_growth"), cat.G, 1.0)
    pull_D = np.where(cat.tradable, np.maximum(D, 0.0) + np.maximum(c["q0"] - c["absorb0"], 0.0) * exp_g, D)
    pull = np.where(Cg > 0, c["cap0"] * pull_D / np.maximum(c["pull0"], 1e-12) / np.maximum(Cg, 1e-12) - 1.0, 0.0)   # market growth since 1958
    invest = 0.0
    adds = []
    loc = inp.get("location") if not frozen else None    # D23 L5: {"P": (5, G) placement probabilities, "mobile_share"}; None = in place
    mob_frac: dict = {}
    moved_d = np.zeros((5, 5))                            # D23 L5: from division x to division, Rs lakh of output capacity
    land = par.get("land_goods") or {}
    named = np.array([x != "" for x in e["name"]])
    for i in range(len(q_e)):
        if named[i]:
            continue                                       # named works: capacity changes only by decision (A-PD-8)
        gr = iv["expand_k"] * (r_e[i] - h[i]) + (pull[g_of[i]] / iv["pull_years"] if r_e[i] > 0.5 * h[i] else 0.0)
        gr = float(np.clip(gr, -c["delta"][s_e[i]], iv["max_growth"]))
        lg = land.get(cat.goods[g_of[i]])
        if lg is not None:
            gr = min(gr, float(lg))                        # A-PD-26: land, trees and fish stocks
        dep = c["delta"][s_e[i]] * cap[i]
        gross = max(0.0, dep + gr * cap[i])
        e["cap"][i] = max(cap[i] - dep, 0.0) / max(e["n"][i] * e["z"][i], 1e-12)       # scrap the year's depreciation
        if gross > 0:
            adds.append((i, gross))
            if loc is not None and lg is None:              # D23 L5 (A-LK-14): the mobile part of growth (replacement and land-tied goods stay)
                mob_frac[i] = float(loc["mobile_share"]) * max(gr, 0.0) * cap[i] / gross
    # loss years and exit
    e["loss"] = np.where(prof < 0, e["loss"] + 1, 0)
    ex = (e["loss"] >= iv["exit_after_loss_years"]) & ~named
    e["cap"] = np.where(ex, e["cap"] * (1 - iv["exit_share"]), e["cap"])
    # adoption: conversion of existing capacity (D20 step 7)
    conv_log = []
    displaced = np.zeros(S)
    displaced_d = np.zeros((5, S))                      # D23 L1 (A-LK-6): by division too
    if not frozen:
        for i in range(len(q_e)):
            if named[i] or e["cap"][i] <= 0:
                continue
            t = e["tech"][i]
            best = best_tech(cat, fc_t, avail, g_of[i])
            if best is None or best == t:
                continue
            G_ = (fc_t[t] - fc_t[best]) / max(fc_t[t], 1e-12)
            s = ad["s_max"] / (1.0 + np.exp(-ad["k"] * (G_ - ad["g0"])))
            F = 1.0 - ad["union_weight"] * militancy[s_e[i]] if cat.labour_saving[best] else 1.0
            share = float(np.clip(s * F, 0.0, 1.0))
            if share <= 1e-6:
                continue
            moved = e["cap"][i] * share
            vol_n = e["n"][i] * e["z"][i]
            moved = min(moved, headroom.room(best, t) / max(vol_n, 1e-12))
            if moved <= 0:
                continue
            headroom.use(best, t, moved * vol_n)
            e["cap"][i] -= moved
            yld = cat.land_rel[t] / cat.land_rel[best]     # same land, higher yield (A-PD-26)
            vol = moved * e["n"][i] * e["z"][i]
            lab_old = lu[s_e[i]] * c["lab_int"][g_of[i]] * cat.lab_rel[t] / e["z"][i]
            lab_new = lu[s_e[i]] * c["lab_int"][g_of[i]] * cat.lab_rel[best]
            _dk = max(0.0, vol * c["util0"][g_of[i]] * (lab_old - lab_new * yld))
            displaced[s_e[i]] += _dk
            displaced_d[int(e["div"][i]), s_e[i]] += _dk
            adds.append((("conv", i, best), moved * e["n"][i] * e["z"][i] * yld))
            conv_log.append({"good": cat.goods[g_of[i]], "from": cat.tech_ids[t], "to": cat.tech_ids[best], "share": round(share, 4)})
    # place new capacity
    for key, vol in adds:
        if isinstance(key, tuple):
            _, i, t_new = key
        else:
            i = key
            t_new = best_tech(cat, fc_t, avail, g_of[i]) if not frozen else e["tech"][i]
            t_new = e["tech"][i] if t_new is None else t_new
            if not frozen and t_new != e["tech"][i] and headroom is not None:
                t_old = int(e["tech"][i])
                v_new = min(vol, headroom.room(t_new, t_old))     # A-PD-35: beyond the diffusion cap, the incumbent technique
                if v_new < vol:
                    j0 = i
                    e["cap"][j0] += (vol - v_new) / max(e["n"][j0] * e["z"][j0], 1e-12)
                    invest += (vol - v_new) * c["kap"][cat.sector_of[g_of[i]]] * cat.cap_rel[int(e["tech"][j0])]
                    vol = v_new
                headroom.use(t_new, t_old, vol)
                if vol <= 0:
                    continue
            if (not frozen and par.get("entrant_friction") and t_new != e["tech"][i] and cat.labour_saving[t_new]):
                keep = float(np.clip(ad["union_weight"] * militancy[cat.sector_of[g_of[i]]], 0.0, 1.0))   # A-PD-31
                if keep > 0:
                    j0 = i
                    e["cap"][j0] += vol * keep / max(e["n"][j0] * e["z"][j0], 1e-12)
                    invest += vol * keep * c["kap"][cat.sector_of[g_of[i]]] * cat.cap_rel[int(e["tech"][j0])]
                    vol = vol * (1 - keep)
        d0 = int(e["div"][i])
        fm = mob_frac.get(i, 0.0) if not isinstance(key, tuple) else 0.0
        for d, v in place(vol, d0, loc["P"][:, g_of[i]] if fm > 0 else None, fm):
            j = st.find_bin(int(g_of[i]), int(t_new), d, int(e["owner"][i]))
            if j < 0:
                j = st.add(int(g_of[i]), int(t_new), d, int(e["owner"][i]), 1.0, 0.0, 1.0, year)
                e = st.est
            e["cap"][j] += v / max(e["n"][j] * e["z"][j], 1e-12)
            if d != d0:
                moved_d[d0, d] += v
        invest += vol * c["kap"][cat.sector_of[g_of[i]]] * cat.cap_rel[int(t_new)]
    # learning by doing (A-PD-11)
    t_e = st0.est["tech"]
    out_t = np.bincount(t_e, weights=q_e, minlength=cat.T)
    ref = st.hist.get("cum_ref", np.where(np.isin(np.arange(cat.T), c["base_t"]), st.cum, 0.0)).copy()
    newly = (ref <= 0) & (out_t > 0)
    st.cum = st.cum + out_t
    ref = np.where(newly, out_t, ref)
    if not frozen:                                       # A-PD-11: z of a technique = (cumulative / first year's output)^b, capped
        zt = np.where(ref > 0, np.clip((np.maximum(st.cum, 1e-12) / np.maximum(ref, 1e-12)) ** par["learning"]["b"], 1.0, par["learning"]["cap"]), 1.0)
        e = st.est
        old = e["z"].copy()
        e["z"] = np.maximum(old, zt[e["tech"]])           # z never falls; capacity per unit is rescaled so the volume is kept
        e["cap"] = e["cap"] * old / e["z"]
    st.compact()
    st.year = year
    st.W = W
    out = aggregate(st0, cat, par, q_e, vc, lab, prof, K_e, A, D, q, net, unmet, f)
    if loc is not None:
        out["location_moved"] = moved_d
    out.update({"year": year, "entered": entered, "conversions": conv_log, "investment_lakh": float(invest), "displaced_k": displaced, "displaced_ds": displaced_d})
    st.hist = {"q": q, "absorb": D, "cum_ref": ref}
    return st, out


def full_cost_by_tech(st, cat, par, W, A, avail, power_ok, cap_rel=None, lu=None) -> np.ndarray:
    """(T,) full unit cost of new capacity with technique t at current prices: inputs + labour + capital charge."""
    c = st.cal
    s = cat.sector_of[cat.good_of]
    tw = np.array(par["tier_wage"], float)
    lu = c["lab_unit"] if lu is None else lu
    lab = lu[s] * c["lab_int"][cat.good_of] * cat.lab_rel
    labc = lab * (cat.tier @ tw) * c["omega"][s] * W * c.get("wfac", np.ones(cat.G))[cat.good_of]
    cap_rel = cat.cap_rel if cap_rel is None else cap_rel
    kchg = c["kap"][s] * cap_rel * (np.maximum(c["r0"][s], 0.02) + c["delta"][s]) / c["util0"][cat.good_of]
    pw = A[:, cat.goods.index("electricity")] if "electricity" in cat.goods else 0.0
    shortage = (1.0 - power_ok) * pw * 5.0              # A-PD-21 (C): an unreliable grid weighs on power-hungry techniques
    # A-PD-34 (C): land, trees and fish stocks are scarce, so a technique's choice also weighs their rent: for a good in
    # land_goods, land_rent_share of the base technique's value added per unit, valued at the good's price, x land_rel
    lg = par.get("land_goods") or {}
    rent = np.array([float(par.get("land_rent_share", 0.0)) if cat.goods[g] in lg else 0.0 for g in cat.good_of])
    va_b = 1.0 - A[c["base_t"]].sum(axis=1)
    rentc = rent * va_b[cat.good_of] * st.p[cat.good_of] * cat.land_rel
    fc = A @ st.p + labc + kchg + shortage + rentc
    return np.where(avail, fc, np.inf)


def banned_mask(cat: Catalog, banned: dict, year: int) -> np.ndarray:
    m = np.zeros(cat.T, bool)
    for tid, rule in banned.items():
        if isinstance(rule, (int, float)):                                # lever prod.banned.<tech> = 1: banned while it is set
            rule = {"from": 0} if rule else {"from": 99999}
        if tid in cat.tech_ids and int(rule.get("from", 0)) <= year <= int(rule.get("until", 99999)):
            m[cat.ti(tid)] = True
    return m


def diffusion_cap(cat: Catalog, par: dict, year: int, mode: str, speed: np.ndarray | None = None) -> np.ndarray:
    """(T,) the most of its good's capacity a technique may hold in `year` (A-PD-35). Base techniques and techniques
    available from the start (first year 0) are not capped."""
    d = par.get("diffusion") or {}
    if not d:
        return np.ones(cat.T)
    fy = cat.first_year(mode, par)
    k = float(d["k"]) * (np.ones(cat.T) if speed is None else speed[cat.sector_of[cat.good_of]])
    t = year - fy
    cap = 1.0 / (1.0 + np.exp(-k * (t - float(d["mid"]))))
    return np.where((fy == 0) | (fy >= 99999), np.where(fy == 0, 1.0, 0.0), np.where(t >= 0, cap, 0.0))


class Headroom:
    """Capacity volume each technique chain may still take this year (A-PD-35): the cap of a technique covers it and
    every technique built on it (HYV with tillers and combines on HYV land), so capacity cannot pass a cap by a child."""

    def __init__(self, st: ProdState, cat: Catalog, par: dict, year: int, mode: str, speed=None):
        e = st.est
        vol = e["cap"] * e["n"] * e["z"]
        capT = np.bincount(e["tech"], weights=vol, minlength=cat.T)
        chain = np.zeros(cat.T)
        for t in np.nonzero(capT)[0]:
            for a in cat.ancestors[t]:
                chain[a] += capT[t]
        Cg = np.bincount(e["good"], weights=vol, minlength=cat.G)
        self.hr = diffusion_cap(cat, par, year, mode, speed) * Cg[cat.good_of] - chain
        self.anc = cat.ancestors

    def room(self, t_to: int, t_from: int) -> float:
        new = [a for a in self.anc[t_to] if a not in self.anc[t_from]]
        return max(0.0, min((self.hr[a] for a in new), default=np.inf))

    def use(self, t_to: int, t_from: int, v: float) -> None:
        for a in self.anc[t_to]:
            if a not in self.anc[t_from]:
                self.hr[a] -= v


def best_tech(cat: Catalog, fc_t: np.ndarray, avail: np.ndarray, g: int):
    idx = np.where((cat.good_of == g) & avail & np.isfinite(fc_t))[0]
    if len(idx) == 0:
        return None
    return int(idx[np.argmin(fc_t[idx])])


def aggregate(st0, cat, par, q_e, vc, lab, prof, K_e, A, D, q, net, unmet, f) -> dict:
    e = st0.est
    g_of = e["good"]
    s_e = cat.sector_of[g_of]
    va_real_e = q_e * (1.0 - A[e["tech"]].sum(axis=1))
    emp_e = q_e * lab
    tw = np.array(par["tier_wage"], float)
    tiers = (emp_e[:, None] * cat.tier[e["tech"]])
    out = {
        "va_real_s": np.bincount(s_e, weights=va_real_e, minlength=S),
        "emp_s": np.bincount(s_e, weights=emp_e, minlength=S),
        "emp_tier": tiers.sum(axis=0),
        "emp_tier_s": np.vstack([np.bincount(s_e, weights=tiers[:, k], minlength=S) for k in range(tiers.shape[1])]).T,
        "capital_s": np.bincount(s_e, weights=K_e, minlength=S),
        "profit_s": np.bincount(s_e, weights=prof, minlength=S),
        "q": q, "D": D, "net": net, "unmet": unmet, "f": f,
        "co2_t": float((cat.co2[e["tech"]] * q_e).sum()), "biomass_t": float((cat.biomass[e["tech"]] * q_e).sum()),
        "power_lakh": float((A[e["tech"], cat.goods.index("electricity")] * q_e).sum()),
        "tech_share": tech_shares(cat, e["tech"], q_e),
    }
    # by division x good, for the taluk downscaling (prod/taluks.py)
    k = e["div"] * cat.G + g_of
    n = 5 * cat.G
    out["q_dg"] = np.bincount(k, weights=q_e, minlength=n).reshape(5, cat.G)
    out["emp_dg"] = np.bincount(k, weights=emp_e, minlength=n).reshape(5, cat.G)
    out["va_dg"] = np.bincount(k, weights=va_real_e, minlength=n).reshape(5, cat.G)
    # D23 L1 (A-LK-2..5): wage bill (tier-weighted workers, relative units), workers by tier, and operating surplus by owner type, each by
    # division x sector, for households and labour (prod.dist). Shares only: econ keeps the totals.
    ds = e["div"] * S + s_e
    wage_e = emp_e * (cat.tier[e["tech"]] @ tw)
    out["wage_ds"] = np.bincount(ds, weights=wage_e, minlength=5 * S).reshape(5, S)
    out["emp_ds"] = np.bincount(ds, weights=emp_e, minlength=5 * S).reshape(5, S)
    out["tier_dsk"] = np.stack([np.bincount(ds, weights=tiers[:, k], minlength=5 * S).reshape(5, S) for k in range(tiers.shape[1])], axis=2)
    no = len(par.get("owners") or ["household", "domestic_group", "state", "foreign", "cooperative"])
    dso = (e["div"] * S + s_e) * no + e["owner"]
    out["surplus_dso"] = np.bincount(dso, weights=np.maximum(prof, 0.0), minlength=5 * S * no).reshape(5, S, no)
    out["works"] = {nm: {"good": int(g_of[i]), "div": int(e["div"][i]), "q": float(q_e[i]), "emp": float(emp_e[i]),
                         "va": float(va_real_e[i])} for i, nm in enumerate(e["name"]) if nm}       # A-PD-38
    return out


def tech_shares(cat, t_e, q_e) -> dict:
    out_t = np.bincount(t_e, weights=q_e, minlength=cat.T)
    tot = np.bincount(cat.good_of, weights=out_t, minlength=cat.G)
    res = {}
    for t in np.nonzero(out_t)[0]:
        g = cat.good_of[t]
        if tot[g] > 0 and not cat.tech_ids[t].endswith(".base"):
            res[cat.tech_ids[t]] = float(out_t[t] / tot[g])
    return res
