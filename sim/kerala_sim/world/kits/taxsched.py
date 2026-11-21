"""D43 A1: tax schedules, bases and pricing, pure (no World). Used by engines/tax.py and by the halt card's look-ahead (`price_schedule`).

Everything is in Rs lakh a year unless a name says otherwise. A tax's yield is the schedule integrated over a lognormal income
distribution (closed form), or a rate over a base. The engine multiplies by a fitted compliance (A-TXE-9); nothing here does.

  base     the year's frozen base (built by `build_base` from last December's channels)
  levers   {lever path: value} for every `tax.*` path in policy/params/taxation.yaml (and the three old levers)
  cfg      params/taxation.yaml
"""
from __future__ import annotations

import math

import numpy as np
from scipy.special import ndtr

ACRES_PER_HA = 2.47105
TAXES = ("pit", "cit", "ait", "st", "lt", "pt")
HEAD = {"pit": "income and sales taxes", "cit": "income and sales taxes", "ait": "income and sales taxes",
        "st": "income and sales taxes", "lt": "land revenue", "pt": "land revenue"}
# the levers each tax depends on (a change of any of them is priced on that tax)
DEPENDS = {
    "pit": ("tax.pit.",), "cit": ("tax.cit.",),
    "ait": ("tax.ait.", "tax.agri_income.schedule"),
    "st": ("tax.sales.",), "lt": ("tax.land.",),
    "pt": ("tax.plantation.",),
}


def depends(tax: str, path: str) -> bool:
    return any(path == d or (d.endswith(".") and path.startswith(d)) for d in DEPENDS[tax])


# ------------------------------------------------------------------ lognormal pieces
def call(m, s: float, k: float):
    """E[(Y - k)^+] for Y lognormal with mean m and log-sd s (m scalar or array); k <= 0 gives m - k."""
    m = np.asarray(m, float)
    if k <= 0:
        return np.maximum(m - k, 0.0)
    mm = np.maximum(m, 1e-300)
    mu = np.log(mm) - 0.5 * s * s
    d2 = (mu - math.log(k)) / s
    out = mm * ndtr(d2 + s) - k * ndtr(d2)
    return np.where(m > 0, np.maximum(out, 0.0), 0.0)


def above(m, s: float, k: float):
    """P(Y > k) for the same lognormal."""
    m = np.asarray(m, float)
    if k <= 0:
        return np.where(m > 0, 1.0, 0.0)
    mu = np.log(np.maximum(m, 1e-300)) - 0.5 * s * s
    return np.where(m > 0, ndtr((mu - math.log(k)) / s), 0.0)


def schedule(exempt: float, bands: list[tuple[float, float]], top: float) -> list[tuple[float, float, float]]:
    """Marginal bands [(lo, hi, rate)] from the exemption: `bands` = [(upto, rate)] ascending; the last band runs to infinity at `top`."""
    out, lo = [], max(float(exempt), 0.0)
    for upto, rate in bands:
        hi = float(upto)
        if hi > lo:
            out.append((lo, hi, float(rate)))
            lo = hi
    out.append((lo, math.inf, float(top)))
    return out


def uplift(bands: list[tuple[float, float]], top: float, slabs: int) -> tuple[list[tuple[float, float]], float]:
    """Act 2 of 1959 s.3: each slab pays the rate of the slab `slabs` places higher, the top slab(s) the top rate."""
    n = int(slabs)
    if n <= 0:
        return list(bands), top
    rates = [r for _, r in bands] + [top]
    new = [(u, rates[min(i + n, len(rates) - 1)]) for i, (u, _) in enumerate(bands)]
    return new, top


def tax_mean(m, s: float, sched: list[tuple[float, float, float]]):
    """Mean tax of a lognormal income (mean m, log-sd s) under the marginal bands."""
    t = 0.0
    for lo, hi, r in sched:
        if r == 0.0:
            continue
        t = t + r * (call(m, s, lo) - (call(m, s, hi) if math.isfinite(hi) else 0.0))
    return t


def tax_at(y: float, sched) -> float:
    """The tax on one income y (hand arithmetic)."""
    return sum(r * (min(y, hi) - lo) for lo, hi, r in sched if y > lo)


# ------------------------------------------------------------------ holdings
def hold_above(table: list[dict], acres: float) -> tuple[float, float]:
    """(share of holding households, share of area) in holdings of at least `acres`; linear within a size band (A-TXE-6)."""
    hh = ar = 0.0
    for b in table:
        lo, hi = float(b["lo"]), float(b["hi"])
        if acres <= lo:
            f = 1.0
        elif acres >= hi:
            f = 0.0
        else:
            f = (hi - acres) / (hi - lo)
        hh += f * float(b["hh"])
        ar += f * float(b["area"])
    return hh, ar


# ------------------------------------------------------------------ the base
def build_base(cfg: dict, hm: dict, c1: dict, farm: dict, area: dict, year: int, area_acres: float | None = None) -> dict | None:
    """The year's base from last December's channels (A-TXE-1): class incomes and persons, consumption groups, plantation incomes and areas.
    hm households.month; c1 households.c1; farm plantations.farm_income; area plantations.area. None when the households are silent."""
    if not hm or not hm.get("income_head_by_class") or not hm.get("class_pop_share"):
        return None
    persons = float(hm["persons"])
    inc = hm.get("income_by_source_lakh") or {}
    tot = float(hm.get("income_lakh") or 0.0)
    surplus_share = float(inc.get("surplus", 0.0)) / tot if tot > 0 else 0.4
    base = {"year": int(year), "persons": persons, "class_share": [float(x) for x in hm["class_pop_share"]],
            "income_head": [float(x) for x in hm["income_head_by_class"]],           # Rs a head a month
            "surplus_share": surplus_share, "groups": {}, "group_class": {}, "plant": {},
            "land_acres": float(area_acres or cfg["land"]["area_acres"])}
    if c1 and c1.get("groups") and c1.get("group_lakh"):
        for g in c1["groups"]:
            base["groups"][g] = float(c1["group_lakh"].get(g, 0.0)) * 12.0                # Rs lakh a year
        sgc = c1.get("spend_group_class_lakh")
        if sgc:
            for i, g in enumerate(c1["groups"]):
                row = [float(x) * 12.0 for x in sgc[i]]
                base["group_class"][g] = row
    for crop, rec in ((farm or {}).get("by_crop") or {}).items():
        ha = float(((area or {}).get(crop) or {}).get("planted_ha", 0.0))
        gross = float(rec.get("estate_gross", 0.0))
        est_ratio = max(float(rec.get("estate_surplus", 0.0)) / gross, 0.0) if gross > 0 else 0.0
        tot_g = float(rec.get("small", 0.0)) + float(rec.get("medium", 0.0)) + gross
        base["plant"][crop] = {
            "acres": ha * ACRES_PER_HA, "margin": est_ratio,
            "share": {k: (float(v) / tot_g if tot_g > 0 else 0.0) for k, v in (("small", rec.get("small", 0.0)), ("medium", rec.get("medium", 0.0)), ("estate", gross))},
            "gross": {"small": float(rec.get("small", 0.0)) * 12.0, "medium": float(rec.get("medium", 0.0)) * 12.0, "estate": gross * 12.0},
            "estate_surplus": max(float(rec.get("estate_surplus", 0.0)), 0.0) * 12.0}
    return base


# ------------------------------------------------------------------ the taxes
def _bands(levers: dict, tax: str, n: int) -> tuple[float, list[tuple[float, float]], float]:
    ex = float(levers[f"tax.{tax}.exempt_rs"])
    bands = [(float(levers[f"tax.{tax}.b{i}.upto_rs"]), float(levers[f"tax.{tax}.b{i}.rate"])) for i in range(1, n + 1)]
    return ex, bands, float(levers[f"tax.{tax}.top_rate"])


def pit(base: dict, levers: dict, cfg: dict) -> dict:
    ex, bands, top = _bands(levers, "pit", 6)
    sched = schedule(ex, bands, top)
    p = cfg["pit"]
    hh_size, ss = float(p["hh_size"]), base["surplus_share"]
    by_class, payers, hh_tot = [], 0.0, 0.0
    for k, cls in enumerate(cfg["classes"]):
        n = base["persons"] * base["class_share"][k] / hh_size
        agri = ss if cls in p["agri_classes"] else 0.0
        m = base["income_head"][k] * 12.0 * hh_size * (1.0 - agri)                      # Rs a household a year, non-agricultural
        s = float(p["sigma"][cls])
        by_class.append(float(n * tax_mean(m, s, sched)) / 1e5)
        payers += float(n * above(m, s, ex))
        hh_tot += n
    return {"yield_lakh": sum(by_class), "by_class_lakh": by_class, "payers": payers, "households": hh_tot, "sched": sched}


def cit(base: dict, levers: dict, cfg: dict) -> dict:
    k = cfg["classes"].index("business")
    inc = base["persons"] * base["class_share"][k] * base["income_head"][k] * 12.0 / 1e5
    prof = inc * base["surplus_share"] * float(cfg["cit"]["incorporated_share"])
    y = prof * float(levers["tax.cit.rate"])
    by_class = [0.0] * len(cfg["classes"])
    by_class[k] = y
    return {"yield_lakh": y, "by_class_lakh": by_class, "base_lakh": prof}


def _ait_levers(levers: dict):
    ex, bands, top = _bands(levers, "ait", 5)
    mult = float(levers["tax.agri_income.schedule"])
    return ex, bands, top, mult, int(float(levers["tax.ait.uplift_slabs"])), float(levers["tax.ait.uplift_acres"])


def ait(base: dict, levers: dict, cfg: dict) -> dict:
    ex, bands, top, mult, slabs, u_acres = _ait_levers(levers)
    c = cfg["ait"]
    s = float(c["sigma"])
    up_bands, up_top = uplift(bands, top, slabs)
    sch_n, sch_u = schedule(ex, bands, top), schedule(ex, up_bands, up_top)
    total = assessees = holders = 0.0
    by_class = [0.0] * len(cfg["classes"])
    ib, io = cfg["classes"].index("business"), cfg["classes"].index("owner")
    # (b) other agricultural income of owners, by holding size (A-TXE-4)
    E = float(levers["tax.ait.exempt_acres"])
    n_o = base["persons"] * base["class_share"][io] / float(cfg["pit"]["hh_size"])
    inc_o = base["persons"] * base["class_share"][io] * base["income_head"][io] * 12.0 * base["surplus_share"]       # Rs, owners' land income a year
    tab = cfg["holdings"]
    lo_cuts = sorted({E, max(E, u_acres)} if slabs > 0 else {E})
    cuts = lo_cuts + [math.inf]
    for a, b in zip(cuts[:-1], cuts[1:]):
        h_lo, a_lo = hold_above(tab, a)
        h_hi, a_hi = hold_above(tab, b) if math.isfinite(b) else (0.0, 0.0)
        n, share = n_o * (h_lo - h_hi), a_lo - a_hi
        if n <= 0 or share <= 0:
            continue
        m = inc_o * share / n
        sched = sch_u if (slabs > 0 and a >= u_acres) else sch_n
        t = float(n * tax_mean(m, s, sched)) * mult / 1e5
        total += t
        by_class[io] += t
        assessees += float(n * above(m, s, ex))
        holders += n
    # (a) plantations: estate and medium incomes (small only if the lever is 1); companies pay the flat rate (A-TXE-4)
    cs, cr = float(c["estate_company_share"]), float(levers["tax.ait.company_rate"])
    avg = cfg["plantations"]["avg_acres"]
    company = 0.0
    for crop, pl in base["plant"].items():
        for size in ("estate", "medium", "small"):
            if size == "small" and not int(float(levers["tax.ait.small_plantations"])):
                continue
            acres = pl["acres"] * pl["share"][size]
            n = acres / float(avg[size])
            if n <= 0:
                continue
            inc = pl["estate_surplus"] if size == "estate" else pl["gross"][size] * pl["margin"]
            if size == "estate":
                comp = inc * cs
                company += comp * cr * mult
                inc -= comp
            m = inc * 1e5 / n
            sched = sch_u if (slabs > 0 and float(avg[size]) >= u_acres) else sch_n
            t = float(n * tax_mean(m, s, sched)) * mult / 1e5
            total += t
            by_class[ib] += t
            assessees += float(n * above(m, s, ex))
            holders += n
    total += company
    by_class[ib] += company
    return {"yield_lakh": total, "by_class_lakh": by_class, "assessees": assessees, "holdings": holders, "company_lakh": company}


def st(base: dict, levers: dict, cfg: dict) -> dict:
    c = cfg["st"]
    gen = float(levers["tax.sales.rate"])
    lux = float(levers["tax.sales.luxury_rate"])
    lux = gen if lux < 0 else lux
    fg = float(levers["tax.sales.food_grain_rate"])
    rate = {"general": gen, "luxury": lux, "food_grain": fg, "exempt": 0.0}
    thr = max(float(levers["tax.sales.dealer_threshold_rs"]), 1.0)
    dealer = min(float(c["small_dealer_share"]) * (thr / float(c["dealer_threshold_ref_rs"])) ** float(c["dealer_exponent"]), 0.9)
    keep = (1.0 - dealer) * float(c["cascade"])
    total, by_class = 0.0, [0.0] * len(cfg["classes"])
    by_rate = {k: 0.0 for k in rate}
    for g, lakh in base["groups"].items():
        kind = c["groups"].get(g, "exempt")
        y = lakh * keep * rate[kind]
        total += y
        by_rate[kind] += y
        row = base["group_class"].get(g)
        if row and lakh > 0:
            for i, v in enumerate(row):
                by_class[i] += y * v / lakh
    return {"yield_lakh": total, "by_class_lakh": by_class, "by_kind_lakh": by_rate, "rates": rate, "dealer_share": dealer}


def lt(base: dict, levers: dict, cfg: dict) -> dict:
    E = float(levers["tax.land.exempt_acres"])
    _, a = hold_above(cfg["holdings"], E)
    y = float(levers["tax.land.rs_per_acre"]) * base["land_acres"] * a / 1e5
    by_class = [0.0] * len(cfg["classes"])
    by_class[cfg["classes"].index("owner")] = y
    return {"yield_lakh": y, "by_class_lakh": by_class, "taxed_acres": base["land_acres"] * a}


def pt(base: dict, levers: dict, cfg: dict) -> dict:
    rate = float(levers["tax.plantation.rs_per_acre"])
    mn, free = float(levers["tax.plantation.min_acres"]), float(levers["tax.plantation.free_acres"])
    avg = cfg["plantations"]["avg_acres"]
    acres = 0.0
    for pl in base["plant"].values():
        for size in ("small", "medium", "estate"):
            a_size = pl["acres"] * pl["share"][size]
            av = float(avg[size])
            if a_size <= 0 or av < mn:
                continue
            acres += max(a_size - free * a_size / av, 0.0)
    y = rate * acres / 1e5
    by_class = [0.0] * len(cfg["classes"])
    by_class[cfg["classes"].index("business")] = y
    return {"yield_lakh": y, "by_class_lakh": by_class, "taxed_acres": acres}


FUNCS = {"pit": pit, "cit": cit, "ait": ait, "st": st, "lt": lt, "pt": pt}


def model(base: dict, levers: dict, cfg: dict, only: tuple[str, ...] = TAXES) -> dict:
    """The modelled (pre-compliance) result of each tax."""
    return {t: FUNCS[t](base, levers, cfg) for t in only}


def price_schedule(base: dict, levers: dict, cfg: dict, override: dict, compliance: dict | None = None) -> dict:
    """The halt card's look-ahead: yield and incidence by class of each tax at `levers` updated by `override`, and the change against `levers`."""
    new = {**levers, **override}
    a, b = model(base, levers, cfg), model(base, new, cfg)
    c = compliance or {}
    return {t: {"yield_lakh": b[t]["yield_lakh"] * c.get(t, 1.0), "change_lakh": (b[t]["yield_lakh"] - a[t]["yield_lakh"]) * c.get(t, 1.0),
                "by_class_lakh": [x * c.get(t, 1.0) for x in b[t]["by_class_lakh"]]} for t in TAXES}


# ------------------------------------------------------------------ calibration and deciles
def targets(revenue_lakh: float, levers: dict, gcfg: dict) -> dict:
    """Go-live targets (A-TXE-9) from the old readers' pricing (A-TX1, A-TX2, A-TX4): ST = the income-and-sales head x 0.5; AIT = 218 x the schedule
    lever; PT = 6.56 x the rate; PIT + CIT = the rest of the income-and-sales head; LT = the land revenue head less PT."""
    shares = gcfg["tax_head_share"]
    rd = gcfg["tax_readers"]
    head_is = float(revenue_lakh) * float(shares["income and sales taxes"])
    head_lr = float(revenue_lakh) * float(shares["land revenue"])
    t_st = head_is * float(rd["tax.sales.rate"]["share"])
    t_ait = float(rd["tax.agri_income.schedule"]["lakh_per_unit"]) * float(levers["tax.agri_income.schedule"])
    t_pt = float(rd["tax.plantation.rs_per_acre"]["lakh_per_unit"]) * float(levers["tax.plantation.rs_per_acre"])
    return {"st": t_st, "ait": t_ait, "pt": t_pt, "pit_cit": max(head_is - t_st - t_ait, 0.0), "lt": max(head_lr - t_pt, 0.0)}


def fit(mod: dict, tg: dict, cfg: dict) -> dict:
    """Compliance by tax so that the modelled yields equal the targets; PIT and CIT share one factor; a tax whose model is zero keeps 1."""
    mx = cfg["calibration"].get("compliance_max") or {}

    def ratio(key, target, m):
        r = target / m if m > 1e-12 else 1.0
        cap = mx.get(key)
        return min(r, float(cap)) if cap is not None else r
    c = ratio("pit", tg["pit_cit"], mod["pit"]["yield_lakh"] + mod["cit"]["yield_lakh"])
    return {"st": ratio("st", tg["st"], mod["st"]["yield_lakh"]), "ait": ratio("ait", tg["ait"], mod["ait"]["yield_lakh"]),
            "pt": ratio("pt", tg["pt"], mod["pt"]["yield_lakh"]), "lt": ratio("lt", tg["lt"], mod["lt"]["yield_lakh"]), "pit": c, "cit": c}


def deciles(base: dict, levers: dict, cfg: dict, n: int = 10) -> dict:
    """PIT by decile of household income, from the mixture of the class lognormals (A-TXE-2): income share and PIT share of each decile."""
    ex, bands, top = _bands(levers, "pit", 6)
    sched = schedule(ex, bands, top)
    p = cfg["pit"]
    hh = float(p["hh_size"])
    ss = base["surplus_share"]
    ms, ss_, ws = [], [], []
    for k, cls in enumerate(cfg["classes"]):
        agri = ss if cls in p["agri_classes"] else 0.0
        ms.append(base["income_head"][k] * 12.0 * hh * (1.0 - agri))
        ss_.append(float(p["sigma"][cls]))
        ws.append(base["class_share"][k])
    ws = np.asarray(ws) / sum(ws)
    grid = np.exp(np.linspace(math.log(5.0), math.log(2e6), 4000))
    cdf = np.zeros_like(grid)
    for m, s, w in zip(ms, ss_, ws):
        mu = math.log(max(m, 1e-9)) - 0.5 * s * s
        cdf += w * ndtr((np.log(grid) - mu) / s)
    edges = [float(np.interp(q, cdf, grid)) for q in np.linspace(0, 1, n + 1)[1:-1]]
    inc_d, tax_d = np.zeros(n), np.zeros(n)
    idx = np.searchsorted(edges, grid)
    dy = np.gradient(grid)
    for m, s, w in zip(ms, ss_, ws):
        mu = math.log(max(m, 1e-9)) - 0.5 * s * s
        f = w * np.exp(-0.5 * ((np.log(grid) - mu) / s) ** 2) / (grid * s * math.sqrt(2 * math.pi))
        T = sum(r * (np.clip(grid, lo, hi if math.isfinite(hi) else grid[-1] * 2) - lo).clip(min=0) for lo, hi, r in sched)
        np.add.at(inc_d, idx, f * grid * dy)
        np.add.at(tax_d, idx, f * T * dy)
    return {"edges_rs": [round(e, 1) for e in edges], "income_share": [round(float(x / inc_d.sum()), 4) for x in inc_d],
            "pit_share": [round(float(x / tax_d.sum()), 4) if tax_d.sum() > 0 else 0.0 for x in tax_d]}
