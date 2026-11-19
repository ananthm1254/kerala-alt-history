"""Public sentiment: grievances, approval, issue salience, ideology and party loyalty, cell by cell.

One step of length dt (years; a session may run monthly or weekly steps):

1. **Grievances** (one stock per issue, the society engine's accumulate-and-decay form, A-PO-S4)::

       G_i <- G_i exp(-decay dt) + hurt_i(inputs, policies, events) (1 - exp(-decay dt))

   so a steady hurt h settles at G = h. Hurts come from the economy (growth, inflation, food prices, educated
   unemployment), tenancy burden, the literacy gap of the former slave castes, the minority-language status,
   years of one government (corruption), and from enacted policies and events (``politics_policies.yaml``, shocks).
2. **Approval of the government** (0-1) relaxes toward
   ``base + economic voting (class-weighted growth, inflation, food, jobs) + policy and event effects
   + loyalty of the government's partisans - cost of ruling x years in office`` (A-PO-S1..S3).
3. **Salience** of each axis = baseline + the grievances that load on it (normalised).
4. **Ideology** moves by (a) grievance pushes along each issue's direction, (b) movements pulling their members,
   (c) cue-taking from the parties people identify with, (d) bounded-confidence averaging with the seat and with
   the community across the kingdom (Hegselmann-Krause, eps A-PO-S7), (e) the national media mean, weighted by media
   reach (press, radio, TV, internet; A-PO-S11), (f) generational replacement toward the cohort's structural prior
   (community, class, literacy), (g) noise.
5. **Party identification** decays with education (dealignment); elections update it (running tally, world.py).
"""
from __future__ import annotations

import numpy as np

from .params import AXES, CLASSES, COMMUNITIES, ISSUES, interp

# issue -> direction on AXES (NaN = not loaded)
ISSUE_DIR = {
    "land": [1.0, np.nan, np.nan, np.nan, np.nan, np.nan],
    "wages": [1.0, np.nan, np.nan, -0.3, np.nan, -0.3],
    "prices": [0.5, np.nan, np.nan, np.nan, np.nan, np.nan],
    "jobs": [0.3, np.nan, np.nan, np.nan, np.nan, np.nan],
    "caste": [np.nan, 1.0, -0.3, np.nan, np.nan, np.nan],
    "language": [np.nan, np.nan, -1.0, np.nan, np.nan, np.nan],
    "religion": [np.nan, -1.0, -0.5, np.nan, np.nan, np.nan],
    "corruption": [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
    "crown": [np.nan, np.nan, np.nan, -1.0, np.nan, np.nan],
    "india": [np.nan, np.nan, np.nan, np.nan, 1.0, np.nan],
}
POOR = np.array([0.4, 0.8, 1.0, 0.9, 0.6, 0.3])          # exposure to prices by class
ECON_W = np.array([0.8, 0.9, 1.0, 1.1, 1.0, 1.2])        # sensitivity of approval to growth by class


def filt(st, target: dict | None) -> np.ndarray:
    """Mask (S, C, K, L) for a target {community: [...], class: [...], division: [...], language: [...]}."""
    S, C, K, L, _ = st.X.shape
    m = np.ones((S, C, K, L))
    if not target:
        return m
    from .params import DIVS
    if target.get("community"):
        m *= np.isin(np.array(COMMUNITIES), target["community"])[None, :, None, None]
    if target.get("class"):
        m *= np.isin(np.array(CLASSES), target["class"])[None, None, :, None]
    if target.get("division"):
        m *= np.isin(st.E.div, [DIVS.index(d) for d in target["division"]])[:, None, None, None]
    if target.get("language"):
        m *= np.isin(np.array(["malayalam", "other"]), target["language"])[None, None, None, :]
    if target.get("seats"):
        m *= np.isin(st.E.seats.name.to_numpy(), target["seats"])[:, None, None, None]
    if target.get("kannada"):                                      # 1956 E2: Kannada speakers only, a fraction of Canara's other-language cell (A-RG19)
        from . import regional
        ks = float(regional.cfg()["movements"]["canara"].get("kannada_share", 1.0))
        m = m * np.where(np.arange(L) == 1, ks, 0.0)[None, None, None, :]
    if target.get("age") or "literate" in target:                  # T-0089 item 2 (A-PO-C5): cells carry no age, so a weight, not a 0/1 mask
        m = m * age_literacy_weight(st, target)
    return m


def young_share(P: dict | None = None) -> float:
    """A-PO-C5 (weak): the share of the adult electorate that is young (the cohort inside its first ten years of political life). The cells carry no
    age; the generational replacement of step 4(f) (``replacement`` = A-PO-S8, 2.8% of adults a year, a ~35-year political life) renews exactly this
    cohort, so the young share is replacement x 10 years = 0.28 (Kerala 1951: aged 21-30 about 0.27 of those 21+). Read from params/politics_1955.yaml."""
    from .params import c_params
    return float(c_params()["c5"]["young_share"])


def age_literacy_weight(st, target: dict) -> np.ndarray:
    """T-0089 item 2 (A-PO-C5): the (S, C, K, L) weight of the target ``{age: young, literate: true}``. ``age: young`` weights a cell by the young share
    of its adults; ``literate: true`` by the cell's literacy (``literate: false`` by 1 - literacy). An event of size x on 'young literate' then moves a
    cell's mean by x times (young share x literacy), the share of the cell's adults it reaches."""
    w = np.ones(st.E.lit.shape)
    if target.get("age"):
        w = w * (young_share() if target["age"] == "young" else 1.0 - young_share())
    if "literate" in target:
        w = w * (st.E.lit if target["literate"] else 1.0 - st.E.lit)
    return w


def hurts(st, inp: dict, P: dict) -> dict:
    S, C, K, L, _ = st.X.shape
    z = lambda: np.zeros((S, C, K, L))
    h = {i: z() for i in ISSUES}
    ci = {c: i for i, c in enumerate(COMMUNITIES)}
    ki = {k: i for i, k in enumerate(CLASSES)}
    g0 = inp.get("growth_neutral", 0.02)                      # A-EC-G1: 0 for per-head growth (World from 1954), 0.02 before
    growth, infl = inp.get("growth", g0), inp.get("inflation", 0.04)
    food, unemp = inp.get("food", 0.0), inp.get("unemployment", 0.10)
    union = inp.get("union", 0.3)
    burden = inp.get("tenancy_burden", {"travancore": 0.30, "cochin": 0.35, "malabar": 0.60, "canara": 0.45})
    from .params import DIVS
    b = np.array([burden.get(DIVS[d], 0.3) for d in st.E.div])[:, None, None]
    h["land"][:, :, ki["tenant"], :] = b
    h["land"][:, :, ki["labourer"], :] = 0.6 * b
    w = np.clip(0.25 + 4 * (g0 - growth) + 3 * max(0.0, infl - 0.05), 0, 1) * (0.5 + union)
    h["wages"][:, :, ki["worker"], :] = w
    h["wages"][:, :, ki["labourer"], :] = 0.8 * w
    pr = np.clip(6 * max(0.0, infl - 0.03) + 2 * max(food, 0.0), 0, 1)
    h["prices"] += pr * POOR[None, None, :, None]
    h["jobs"] += unemp * st.E.lit * np.array([0.6, 0.6, 0.6, 0.8, 1.2, 0.6])[None, None, :, None]
    if inp.get("edu_unemp"):                                   # T-0089 item 3 (A-PO-C1): educated unemployment, in young literate cells only
        h["jobs"] += float(inp["edu_unemp"]) * age_literacy_weight(st, {"age": "young", "literate": True})
    gap = inp.get("lit_gap", 0.2)
    caste = inp.get("caste_discrimination", 0.25)
    h["caste"][:, ci["bonded"]] += 0.6 * gap + caste
    h["caste"][:, ci["avarna"]] += 0.3 * gap + 0.4 * caste
    h["language"][..., 1] += 0.6 * (1 - inp.get("lang_status", 0.5))
    h["corruption"] += min(0.4, 0.02 * st.years_in_power)
    h["crown"][:, :, ki["worker"], :] += inp.get("republican_base", 0.06)
    h["crown"][:, :, ki["labourer"], :] += inp.get("republican_base", 0.06) * 0.7
    h["religion"] += 0.02
    if inp.get("boom_gap"):                                    # T-0079 J1: the boom-inequality grievance (zero, and so absent, before 1952)
        for iss, v in boom_hurts(st, float(inp["boom_gap"])).items():
            h[iss] += v
    if inp.get("bust_distress"):                               # T-0079 J1 (A-J1l..n): the same class grievance, from the bust in the export sectors' wages
        for iss, v in bust_hurts(st, float(inp["bust_distress"])).items():
            h[iss] += v
    if inp.get("deprivation") is not None:                    # T-0084 (D13, A-HH-10): hardship from the household cells, by division x community x class
        for iss, v in deprivation_hurts(st, inp["deprivation"]).items():
            h[iss] += v
    if inp.get("fin_hurt") is not None:                       # K3 F8 (A-FL-8): bank failures and debt, on the economic-distress issue
        h["prices"] += fin_hurts(st, inp["fin_hurt"])
    if inp.get("land_hurt") is not None:                      # K1 (A-LD-31): the land engine's tenure grievance, by division x community x class
        h["land"] += land_hurts(st, inp["land_hurt"])
    for ev in inp.get("events", []):
        m = filt(st, ev.get("target"))
        for iss, size in ev.get("grievance", {}).items():
            h[iss] += size * m
    for pol in inp.get("policy_effects", []):
        m = filt(st, pol.get("target"))
        for iss, size in pol.get("grievance", {}).items():
            h[iss] += size * m
    return {i: np.clip(v, 0, 2) for i, v in h.items()}


def boom_hurts(st, gap: float) -> dict:
    """T-0079 J1 (A-J1b): the class grievance of the boom's inequality, as wages and land hurts on workers, labourers, smallholders and
    tenants, proportional to the gap (0..1)."""
    from .leaders import cfg
    c = cfg()["gap"]
    S, C, K, L, _ = st.X.shape
    ki = {k: i for i, k in enumerate(CLASSES)}
    w, l = np.zeros((S, C, K, L)), np.zeros((S, C, K, L))
    w[:, :, ki["worker"], :] = c["k_wages"] * gap
    w[:, :, ki["labourer"], :] = 0.8 * c["k_wages"] * gap
    w[:, :, ki["owner"], :] = c["k_small"] * gap
    l[:, :, ki["tenant"], :] = c["k_land"] * gap
    l[:, :, ki["labourer"], :] = 0.6 * c["k_land"] * gap
    return {"wages": w, "land": l}


def bust_hurts(st, distress: float) -> dict:
    """T-0079 J1 (A-J1m, A-J1n): the fall in the export sectors' wage bill hurts workers and labourers on wages and jobs, smallholders a little on wages."""
    from .leaders import cfg
    c = cfg()["bust"]
    S, C, K, L, _ = st.X.shape
    ki = {k: i for i, k in enumerate(CLASSES)}
    w, j = np.zeros((S, C, K, L)), np.zeros((S, C, K, L))
    w[:, :, ki["worker"], :] = c["k_wages"] * distress
    w[:, :, ki["labourer"], :] = 0.8 * c["k_wages"] * distress
    w[:, :, ki["owner"], :] = c["k_small"] * distress
    j[:, :, ki["worker"], :] = c["k_jobs"] * distress
    j[:, :, ki["labourer"], :] = c["k_jobs"] * distress
    return {"wages": w, "jobs": j}


def deprivation_hurts(st, dep) -> dict:
    """T-0084 (D13, A-HH-10): ``dep`` is the deprived share above its baseline, (division, community, class), from the household cells. It hurts on the
    same lines as the bust distress it replaces from 1954-01 (workers and labourers on wages and jobs, smallholders a little on wages), cell by cell,
    plus `prices` and `land` terms whose coefficients are 0 until set (params/households.yaml politics)."""
    from ..world.engines.households import config
    c = config()["politics"]
    S, C, K, L, _ = st.X.shape
    d = np.asarray(dep, float)[st.E.div] * float(c["gain"])           # (S, C, K)
    ki = {k: i for i, k in enumerate(CLASSES)}
    w, j, pr, ld = (np.zeros((S, C, K, L)) for _ in range(4))
    def put(arr, cls, coef):
        arr[:, :, ki[cls], :] += (coef * d[:, :, ki[cls]])[..., None]
    put(w, "worker", c["k_wages"]); put(w, "labourer", 0.8 * c["k_wages"]); put(w, "owner", c["k_small"])
    put(j, "worker", c["k_jobs"]); put(j, "labourer", c["k_jobs"])
    for cls in ("labourer", "worker", "tenant"):
        put(pr, cls, c["k_prices"])
    for cls in ("owner", "tenant"):
        put(ld, cls, c["k_land"])
    return {"wages": w, "jobs": j, "prices": pr, "land": ld}


def land_hurts(st, lh: dict) -> np.ndarray:
    """K1 (A-LD-31): hurt on the land issue from land.month's grievance (D, C, K; divisions 0-3 map to politics' divisions), tenants and
    labourers at k_land, owners (landlords) at k_landlord."""
    g = np.asarray(lh["grievance"], float)[:4][st.E.div]                  # (S, C, K)
    ki = {k: i for i, k in enumerate(CLASSES)}
    out = np.zeros(st.X.shape[:4])
    for cls, k in (("tenant", lh["k_land"]), ("labourer", lh["k_land"]), ("owner", lh["k_landlord"])):
        out[:, :, ki[cls], :] += (k * g[:, :, ki[cls]])[..., None]
    return out


def fin_hurts(st, fh: dict) -> np.ndarray:
    """K3 F8 (A-FL-8): k_fail x the deposit share lost to failures in a division over the last year (every class there), plus
    k_debt x a class's debt-to-assets above debt_ref (every division)."""
    out = np.zeros(st.X.shape[:4])
    fail = np.asarray(fh.get("fail") or [0.0] * 4, float)[:4][st.E.div]                # (S,)
    out += (fh["k_fail"] * fail)[:, None, None, None]
    dta = np.asarray(fh.get("debt_to_assets") or [], float)
    for k in range(min(len(dta), out.shape[2])):
        out[:, :, k, :] += fh["k_debt"] * max(0.0, dta[k] - fh["debt_ref"])
    return out


def salience(st, P: dict, events: list | None = None) -> np.ndarray:
    """Axis salience: baseline + the grievances that load on each axis (+ event salience), normalised per cell."""
    sal = np.broadcast_to(np.array(P["salience0"], float), st.X.shape).copy()
    for i, d in ISSUE_DIR.items():
        dd = np.nan_to_num(np.abs(np.array(d, float)))
        if dd.any():
            sal = sal + 0.5 * st.griev[i][..., None] * dd
    for src in events or []:
        for ax, size in src.get("salience", {}).items():
            sal[..., AXES.index(ax)] += size * src.get("mult", 1.0) * filt(st, src.get("target"))
    return sal / sal.sum(-1, keepdims=True)


def step(st, dt: float, inp: dict, P: dict, rng):
    year = st.year
    # 1. grievances
    hu = hurts(st, inp, P)
    a = 1 - np.exp(-P["griev_decay"] * dt)
    for i in ISSUES:
        st.griev[i] = st.griev[i] + (hu[i] - st.griev[i]) * a
    # 2. approval
    g0 = inp.get("growth_neutral", 0.02)
    growth, infl = inp.get("growth", g0), inp.get("inflation", 0.04)
    tgt = (P["approval_base"] + P["econ_growth_w"] * (growth - g0) * ECON_W[None, None, :, None]
           - P["inflation_w"] * (infl - 0.04) * POOR[None, None, :, None] - P["food_w"] * max(inp.get("food", 0.0), 0)
           - P["jobs_w"] * (inp.get("unemployment", 0.1) - 0.1) * st.E.lit
           - P["cost_of_ruling"] * st.years_in_power - 0.15 * st.griev["corruption"])
    gov = [p.key for p in st.parties if p.in_gov]
    if gov:
        pid_gov = sum(st.PID.get(k, 0.0) for k in gov)
        tgt = tgt + 0.35 * (pid_gov - 0.3)
    if inp.get("plan_term"):                                   # T-0079 J3
        tgt = tgt + float(inp["plan_term"])
    if inp.get("press_tone"):                                  # T-0079 J2: friendly and hostile papers (zero before 1952)
        tgt = tgt + float(inp["press_tone"])
    direct = int(year) >= int(P.get("news_direct_from", 9999))       # A-PO-S1b
    news = np.zeros_like(st.G)
    for src in inp.get("events", []):
        if "approval" in src:
            if direct and not src.get("legacy"):
                news = news + src["approval"] * src.get("direct_scale", 1.0) * src.get("mult", 1.0) * filt(st, src.get("target"))   # T-0111 (A-PO-K2): campaign news counts mult times
            else:
                tgt = tgt + src["approval"] * src.get("mult", 1.0) * filt(st, src.get("target"))
    for src in inp.get("policy_effects", []):
        if "approval" in src:
            tgt = tgt + src["approval"] * filt(st, src.get("target"))
    for m in st.movements:
        if m.active and m.repression > 0:
            tgt = tgt - 0.3 * m.repression * m.support
    tgt = np.clip(tgt, 0.02, 0.98)
    N = getattr(st, "N", None)
    if direct or N is not None:
        N = np.zeros_like(st.G) if N is None else N
        months = dt * 12.0
        rise = 1 - (1 - P["news_rate_m"]) ** months
        fade = 1 - 0.5 ** (months / P["news_halflife_m"])
        live = (news != 0) & (np.abs(news) >= np.abs(N) * (np.sign(news) == np.sign(N)))
        N_new = N + (news - N) * np.where(live, rise, fade)
        base = st.G - N
        base = base + (tgt - base) * (1 - P["approval_rho"] ** dt)
        st.G = np.clip(base + N_new, 0.0, 1.0)
        st.N = N_new
    else:
        st.G = st.G + (tgt - st.G) * (1 - P["approval_rho"] ** dt)
    # 3. salience
    st.sal = salience(st, P, inp.get("events", []))
    # 4. ideology
    X = st.X
    dX = np.zeros_like(X)
    for i, d in ISSUE_DIR.items():
        d = np.array(d, float)
        ok = ~np.isnan(d)
        if ok.any():
            dX[..., ok] += P["griev_push"] * st.griev[i][..., None] * (np.sign(d[ok]) - X[..., ok]) * np.abs(d[ok])
    for m in st.movements:
        if m.active:
            ok = ~np.isnan(m.pos)
            dX[..., ok] += P["mov_pull"] * m.support[..., None] * (m.pos[ok] - X[..., ok])
    for p in st.parties:
        if p.pos is not None and p.active:
            dX += P["cue_rate"] * st.PID.get(p.key, 0.0)[..., None] * (p.pos - X)
    W = st.E.W[..., None]
    eps = P["hk_eps"] * (1 - interp(P["polarisation_social_media"], year))
    xs = (X * W).sum((1, 2, 3), keepdims=True) / np.maximum(W.sum((1, 2, 3), keepdims=True), 1e-9)
    xc = (X * W).sum((0, 2, 3), keepdims=True) / np.maximum(W.sum((0, 2, 3), keepdims=True), 1e-9)
    xn = (X * W).sum((0, 1, 2, 3)) / W.sum()
    for ref in (xs, xc):
        dX += P["hk_rate"] * (np.abs(ref - X) < eps) * (ref - X)
    reach = interp(P["media_reach"], year)
    dX += P["media_rate"] * reach * (np.abs(xn - X) < eps) * (xn - X)
    prior = st.prior()
    dX += P["replacement"] * (0.4 * (prior - X))
    X = X + dX * dt + rng.normal(0, P["noise"] * np.sqrt(dt), X.shape)
    st.X = np.clip(X, -1, 1)
    # 5. dealignment
    for k in st.PID:
        st.PID[k] = st.PID[k] * (1 - P["pid_decay"] * st.E.lit * dt)
