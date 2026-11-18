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
from kerala_sim import yamlcache

# A-PD-20 (C): the owner of the opening bins by sector (named works carry their own owner).
OWNER_OF_SECTOR = {"modern_mfg": "domestic_group", "trade_transport_tourism": "household", "finance_realestate": "domestic_group",
                   "public_admin_edu_health": "state", "construction_utilities": "household"}
STATE_GOODS = ("electricity", "water_supply", "rail", "communications", "public_admin", "defence", "education", "shipping_ports")


def econ_betas() -> dict:
    p = yamlcache.load((SIM / "params" / "econ_production.yaml"))
    return {s: float(v[1]) for s, v in p["factor_shares"].items()}


def targets_from_econ_year(y: dict) -> dict:
    """econ.year (World channel) -> calibration targets."""
    return {"year": int(y["year"]), "gdp_crore": float(y["gdp_crore"]), "workers_k": float(y["workers_k"]),
            "va_pct": {s: float(y.get(f"va_{s}", 0.0)) for s in SECTORS},
            "emp_pct": {s: float(y.get(f"emp_{s}", 0.0)) for s in SECTORS}, "beta": econ_betas()}


def build(cat: Catalog, par: dict, tg: dict) -> ProdState:
    """A-PD-40: a good whose base wage bill would leave it less than min_base_margin of its value added pays its workers
    less than the sector's level (household and small-unit trades: the 1958 Census of Manufactures has textile wages per
    worker at under half of chemicals'), until every good opens with at least that margin. Workers stay where they are;
    the sector's wage bill stays beta x value added, so the other goods' wage level rises to match. A good whose level
    falls below min_wage_factor (0.4, about the census ratio of textile to chemical wages a worker) is listed in
    cal wfac_flag: its stylised worker count is likely too high and needs data (lowering it in the calibration does not
    converge when such goods dominate their sector)."""
    floor = float(par.get("min_base_margin", 0.0))
    mult = np.ones(cat.G)
    memo: dict = {}                                       # 2026-11-18: lookups the wage loop does not change, made once per build
    st = _build(cat, par, tg, mult, memo)
    for _ in range(80):
        c = st.cal
        va_u = 1.0 - (cat.A[c["base_t"]] * c["a_scale"][None, :]).sum(axis=1)
        labc = va_u - c["m0"]                                                 # wage cost per unit
        short = (c["q0"] > 0) & (c["m0"] < floor * va_u)
        if floor <= 0 or not short.any():
            break
        mult = np.where(short, mult * np.clip((1.0 - floor) * va_u / np.maximum(labc, 1e-12), 0.5, 1.0), mult)
        st = _build(cat, par, tg, mult, memo)
    st.cal["wfac"] = mult.copy()
    wmin = float(par.get("min_wage_factor", 0.4))
    st.cal["wfac_flag"] = [cat.goods[g] for g in range(cat.G) if st.cal["q0"][g] > 0 and mult[g] < wmin]
    st.cal["wfac"] = mult.copy()
    return st


def _build(cat: Catalog, par: dict, tg: dict, mult: np.ndarray | None = None, memo: dict | None = None) -> ProdState:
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
    wf = np.ones(G) if mult is None else mult                 # A-PD-40: wage level by good (1 = the sector's)
    wcost_base = np.bincount(sec, weights=q0 * lab_unit[sec] * lab_int * tierw[base_t] * wf, minlength=S)
    beta = np.array([tg["beta"].get(s, 0.6) for s in SECTORS])
    omega = np.where(wcost_base > 0, beta * va_s / np.where(wcost_base > 0, wcost_base, 1.0), 0.0)
    kap = np.array([float(par["capital_output"][s]) for s in SECTORS])
    dep = par["depreciation"]
    delta = np.array([float(dep.get(s, dep["default"])) for s in SECTORS])
    util0 = np.where(cat.tradable, par["base_util"], par["invest"]["target_util"])
    cap0 = q0 / util0
    labc0 = lab_unit[sec] * lab_int * tierw[base_t] * omega[sec] * wf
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
    coop = par.get("coop_share") or {}
    wk = q0 * lab_unit[sec] * lab_int
    key = ("division_table", wk.tobytes())                   # the workers do not depend on the wage factor: the same table every round
    if memo is None or key not in memo:
        dtab = division_table(cat, par, wk)                  # D23 A-LK-2b
        if memo is not None:
            memo[key] = dtab
    dtab = memo[key].copy() if memo is not None else dtab
    for g in range(G):
        if cap0[g] <= 0:
            continue
        gname = cat.goods[g]
        dsh = dtab[g]
        own = "state" if gname in STATE_GOODS else OWNER_OF_SECTOR.get(SECTORS[sec[g]], "household")
        cs = float(coop.get(gname, 0.0))                      # A-PD-29
        for d in np.nonzero(dsh)[0]:
            if cs > 0:
                st.add(g, base_t[g], int(d), owners.index("cooperative"), 1.0, cap0[g] * dsh[d] * cs, 1.0, st.year)
            st.add(g, base_t[g], int(d), owners.index(own), 1.0, cap0[g] * dsh[d] * (1 - cs), 1.0, st.year)
    st.cum = np.zeros(T)
    st.cum[base_t] = q0 * float(par["learning"].get("base_history_years", 30))   # A-PD-11: 1958 practice has decades behind it
    st.cal = {"a_scale": a_scale, "q0": q0, "absorb0": absorb, "f0": f0, "hh0": f0 * split["hh"], "gov0": f0 * split["gov"],
              "inv0": f0 * split["inv"], "net0": q0 - absorb, "lab_int": lab_int, "lab_unit": lab_unit, "omega": omega, "wfac": wf.copy(),
              "kap": kap, "delta": delta, "m0": m0, "r0": r0, "r0_g": r0_g, "pull0": np.maximum(absorb, q0), "cap0": cap0, "util0": util0, "va_s": va_s, "emp_s": emp_s,
              "base_t": base_t, "va_real_s": np.bincount(sec, weights=q0 * (1.0 - A.sum(axis=1)), minlength=S)}
    st.hist = {"q": q0.copy(), "absorb": absorb.copy(), "cum_ref": st.cum.copy()}
    carve_works(st, cat, par, sec, lab_unit, lab_int, memo)
    return st


def division_table(cat, par: dict, workers: np.ndarray, iters: int = 50) -> np.ndarray:
    """(G, 5) opening division shares by good. Each good starts from its own split (division_good, A-PD-28) or the default
    (division_share). D23 A-LK-2b: where params/prod/prod.yaml `division_target` is "households", every sector in the
    households engine's user-accepted table (households.yaml sector_division, A-HH-1: 1950s persons by district) is fitted to
    it by iterative proportional fitting over its goods weighted by their 1958 workers, so production and households open
    with the same map; goods keep their relative geography. Sectors not in that table keep their goods' own splits."""
    dgood = par.get("division_good") or {}
    base = np.array([np.array(dgood.get(g, par["division_share"]), float) for g in cat.goods])
    base = base / base.sum(axis=1, keepdims=True)
    if par.get("division_target") != "households":
        return base
    import yaml
    from .. import paths
    tgt = (yamlcache.load((paths.SIM / "params" / "households.yaml")) or {}).get("sector_division") or {}
    out = base.copy()
    for s, row in tgt.items():
        if s not in SECTORS:
            continue
        gs = np.nonzero((cat.sector_of == SECTORS.index(s)) & (workers > 0))[0]
        if len(gs) == 0:
            continue
        t = np.array(row, float)
        t = t / t.sum()
        x = out[gs] * workers[gs, None]
        for _ in range(iters):
            col = x.sum(axis=0)
            f = np.where(col > 0, t * x.sum() / np.where(col > 0, col, 1.0), 0.0)
            x = x * f[None, :]
            x = x / x.sum(axis=1, keepdims=True) * workers[gs, None]
        out[gs] = x / workers[gs, None]
    return out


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
    labc = c["lab_unit"][s] * lab_int * tierw * c["omega"][s] * c.get("wfac", np.ones(cat.G))[gs]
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


def carve_works(st: ProdState, cat: Catalog, par: dict, sec, lab_unit, lab_int, memo: dict | None = None) -> list:
    """A-PD-38: named works at the base year carved out of their good's bins in their division."""
    import pandas as pd
    from .catalog import PDIR
    p = PDIR / "works.csv"
    if not p.is_file():
        return []
    w = pd.read_csv(p)
    w = w[w.good.isin(cat.goods) & (w.founded.isna() | (w.founded <= st.year))]
    divs = [d.lower() for d in par["divisions"]]
    key = ("taluk_division", st.year)                     # build()'s wage rounds share the geography of the year
    if memo is not None and key in memo:
        tdiv = memo[key]
    else:
        try:                                               # the division of a work is its taluk's in the geography of the year
            from ..econ import regions
            tk = regions.build(st.year).taluks
            tdiv = dict(zip(tk.taluk, tk.division))
        except Exception:                                  # noqa: BLE001 - geography unavailable: the CSV's division
            tdiv = {}
        if memo is not None:
            memo[key] = tdiv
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
            emp_good = vol * par["base_util"] * lab_unit[sec[gi]] * lab_int[gi] * 1000.0     # the good's workers
            if pd.notna(r.workers) and emp_good > 0:
                share = float(r.workers) / emp_good             # a work's share = its staff / the good's workers
            else:
                share = float(par.get("works_share", 0.6)) / len(grp)
            share = min(share, float(par.get("works_cap", 0.9)), max(0.0, 1.0 - share_taken.get(gi, 0.0)))
            share_taken[gi] = share_taken.get(gi, 0.0) + share
            if pd.notna(r.workers):
                check.append({"work": r.work_id, "workers_model": round(emp_good * share), "workers_source": int(r.workers)})
            take = vol * share
            left = float((e["cap"][k] * e["n"][k] * e["z"][k]).sum())
            e["cap"][k] *= 1.0 - take / max(left, 1e-12)
            st.add(gi, int(e["tech"][k[0]]), d, owners.index(r.owner), 1.0, take, 1.0, int(r.founded) if pd.notna(r.founded) else st.year, name=r.work_id)
            e = st.est
            made.append(r.work_id)
    st.cal["works"] = {r.work_id: str(r.taluk) for _, r in w.iterrows()}
    st.cal["works_check"] = check            # model workers against the source's: a test of base_1958's split by good
    return made


def fit_labour(cat: Catalog, par: dict, tg: dict, path=None, rounds: int = 8) -> dict:
    """A-PD-39: rescale base_1958.csv labour_int so each good in labour_targets_1958 has that many workers at the base
    (the sector total stays econ's, so the other goods take up the difference). Writes the file; returns the result."""
    import pandas as pd
    from .catalog import PDIR, load
    path = path or PDIR / "base_1958.csv"
    tgt = par.get("labour_targets_1958") or {}
    for _ in range(rounds):
        c = load(par)
        st = build(c, par, tg)
        k = st.cal
        b = pd.read_csv(path)
        for g, n in tgt.items():
            j = c.gi(g)
            m = float(k["q0"][j] * k["lab_unit"][c.sector_of[j]] * k["lab_int"][j] * 1000.0)
            if m > 0:
                b.loc[b.good == g, "labour_int"] = b.loc[b.good == g, "labour_int"] * float(n) / m
        b.to_csv(path, index=False)
    b = pd.read_csv(path)
    for g in tgt:
        b.loc[b.good == g, "labour_int"] = b.loc[b.good == g, "labour_int"].round(5)
        note = b.loc[b.good == g, "note"].fillna("").astype(str)
        b.loc[b.good == g, "note"] = note.where(note.str.contains("A-PD-39"), (note + "; ").str.lstrip("; ") + "labour_int fitted to 1958 workers (A-PD-39)")
    b.to_csv(path, index=False)
    c = load(par)
    k = build(c, par, tg).cal
    return {g: round(float(k["q0"][c.gi(g)] * k["lab_unit"][c.sector_of[c.gi(g)]] * k["lab_int"][c.gi(g)] * 1000.0)) for g in tgt}
