"""D22 G4: household balance sheets by cell (9.1), portfolio choice (9.2), credit access and the distress order (9.3), land and gold
(9.4, 8.4), wealth outputs (9.5), informal credit (8.2) and kuris (8.3). Pure: arrays in, arrays out; the finance engine passes the
households engine's cells (persons and income), the ledger's balances, G3's branches and a private rng.

Cells: (D, U, C, K) = division x settlement x community x class (450). Stocks per cell, Rs lakh: assets by kind (land, buildings, livestock,
implements, gold, durables, deposits [the households engine's memo, the ledger's truth], coop, small_savings, chit, lending, shares) and
debt by source (params/finance/households.yaml). Informal lending between households is held by the lender class's cells in the same
division in proportion to their wealth, so household-to-household claims sum to zero across cells (relatives inside the cell) (A-FS-H3).

Annual step (December):
  1. revalue land (land price index) and gold (gold price);
  2. debt: each source runs down by its repayment rate and is re-lent at a level that keeps debt in step with income; distress borrowing
     (the year's unmet need) follows the order own money -> formal (where the cell has access) -> informal -> gold pawned -> land sold;
     the new lending's split by source moves with access (bank and co-op reach), so branches crowd out the moneylender;
  3. the year's financial saving is allocated by class targets tilted by real returns and gated by access;
  4. informal rates by division (Hoff-Stiglitz), kuri discount and turnover, kuri-firm failures;
  5. wealth outputs: net worth by class, household-level Gini and top-10% share (cells x a within-cell lognormal), debt shares by source.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from .. import paths
from kerala_sim import yamlcache

PARAMS_PATH = paths.SIM / "params" / "finance" / "households.yaml"
REAL = ("land", "buildings", "livestock", "implements", "gold", "durables")
FIN = ("deposits", "coop", "small_savings", "chit", "lending", "shares")
PORT = ("deposits", "coop", "small_savings", "chit", "gold", "land", "lending", "shares")
FORMAL = ("government", "coop", "bank")
INFORMAL = ("landlord", "agri_ml", "prof_ml", "trader", "relatives", "kuri_others")


def load_params(path: Path = PARAMS_PATH) -> dict:
    return yamlcache.load(Path(path))


def class_vec(par: dict, table: str) -> np.ndarray:
    return np.array([float(par[table][k]) for k in par["classes"]])


def households(P: np.ndarray, par: dict) -> np.ndarray:
    return P / float(par["hh_size"])


def open_sheet(P: np.ndarray, Y_month: np.ndarray, par: dict, deposits: np.ndarray, coop_dep: float, coop_loans: float) -> dict:
    """Opening balance sheet by cell (A-FS-H1, H2, H3). P persons, Y_month income Rs lakh a month, deposits the memo (Rs lakh)."""
    H = households(P, par)
    Y = Y_month * 12.0
    yph = np.divide(Y, H, out=np.zeros_like(Y), where=H > 0)
    mean = Y.sum() / max(H.sum(), 1e-9)
    rel = np.where(yph > 0, (yph / mean) ** (float(par["eta"]) - 1.0), 0.0)
    real_total = float(par["wealth_income"]) * Y * rel
    comp = par["composition"]
    land_mult = class_vec(par, "land_by_class")[None, None, None, :]
    w = {k: comp[k] * real_total for k in REAL}
    w["land"] = w["land"] * land_mult
    w["land"] *= (comp["land"] * real_total.sum()) / max(w["land"].sum(), 1e-9)   # same total land, re-spread by class
    a = dict(w)
    a["deposits"] = deposits.copy()
    a["coop"] = coop_dep * Y / max(Y.sum(), 1e-9)
    for k in ("small_savings", "chit", "shares"):
        a[k] = np.zeros_like(Y)
    # debt (A-FS-H2): Rs per household x households x incidence-free average (the average is over all households)
    dph = class_vec(par, "debt_per_hh")[None, None, None, :] * np.array([1.0, par["urban_debt_mult"], par["urban_debt_mult"]])[None, :, None, None]
    total = dph * H / 1e5                                       # Rs lakh
    shares = {k: float(v["share"]) for k, v in par["sources"].items()}
    t = sum(shares.values())
    d = {k: total * v / t for k, v in shares.items()}
    sh = {"assets": a, "debt": d, "H": H}
    sh["assets"]["lending"] = lender_holdings(sh, par)
    sh["ledger_coop_loans"] = coop_loans
    return sh


def lender_holdings(sh: dict, par: dict) -> np.ndarray:
    """Informal household-to-household claims as assets of the lending classes' cells in the same division, by wealth (A-FS-H3)."""
    K = par["classes"]
    a, d = sh["assets"], sh["debt"]
    wealth = sum(a[k] for k in REAL)
    out = np.zeros_like(wealth)
    specs = dict(par["sources"])
    if "pawn" in d:
        specs["pawn"] = {"lender": "business"}                 # pawnbrokers and gold-loan houses (D22 8.4)
    for src, spec in specs.items():
        lender = spec["lender"]
        if lender in ("institution", "cell"):
            if lender == "cell":
                out += d[src]                                  # relatives: inside the cell
            continue
        k = K.index(lender)
        for di in range(wealth.shape[0]):
            owed = d[src][di].sum()
            wk = wealth[di, :, :, k]
            if wk.sum() > 0:
                out[di, :, :, k] += owed * wk / wk.sum()
            else:                                              # no lender cells in the division: the division's lender class anywhere
                wk = wealth[:, :, :, k]
                out[:, :, :, k] += owed * wk / max(wk.sum(), 1e-12)
    return out


def informal_rate(r_opp: float, d: np.ndarray, c: np.ndarray, m: np.ndarray, cap: float | None = None) -> np.ndarray:
    """Hoff-Stiglitz (D22 8.2): r = (1 + r_opp) / (1 - d) - 1 + c + m, capped by a money-lenders act if one is in force."""
    r = (1.0 + r_opp) / (1.0 - d) - 1.0 + c + m
    return np.minimum(r, cap) if cap is not None else r


def access(offices_per_lakh: np.ndarray, ref: float) -> np.ndarray:
    """Formal reach by division, 0..1: offices per lakh of people against a reference density (A-FS-H5)."""
    return np.clip(offices_per_lakh / ref, 0.0, 1.0)


def source_split(par: dict, bank_reach: np.ndarray, coop_reach: np.ndarray, base_bank_reach: np.ndarray,
                 base_coop_reach: np.ndarray, elasticity: float) -> dict:
    """Shares of new lending by source and division: the formal shares scale with reach relative to the opening; the informal shares
    absorb the change in proportion (D22 8.2's Burgess-Pande channel)."""
    base = {k: float(v["share"]) for k, v in par["sources"].items()}
    t = sum(base.values())
    base = {k: v / t for k, v in base.items()}
    out = {}
    rb = np.where(base_bank_reach > 0, bank_reach / np.maximum(base_bank_reach, 1e-9), 1.0) ** elasticity
    rc = np.where(base_coop_reach > 0, coop_reach / np.maximum(base_coop_reach, 1e-9), 1.0) ** elasticity
    out["bank"] = base["bank"] * rb
    out["coop"] = base["coop"] * rc
    out["government"] = np.full_like(rb, base["government"])
    formal = out["bank"] + out["coop"] + out["government"]
    inf_base = sum(base[k] for k in INFORMAL)
    scale = np.clip((1.0 - formal) / inf_base, 0.0, None)
    for k in INFORMAL:
        out[k] = base[k] * scale
    return out


def distress(need: np.ndarray, sh: dict, formal_ok: np.ndarray, lev: dict) -> dict:
    """D22 9.3's order for a shortfall, by cell: own money (deposits), formal credit (share formal_ok of the rest, where the cell has access),
    informal credit up to a debt-to-assets line, gold pawned (loan-to-value), then land sold. Returns the amounts by step."""
    a = sh["assets"]
    own = np.minimum(need, a["deposits"] * lev["own_draw"])
    rest = need - own
    formal = rest * formal_ok
    rest = rest - formal
    assets = sum(a[k] for k in REAL + FIN)
    debt = sum(sh["debt"].values())
    room = np.maximum(0.0, lev["debt_line"] * assets - debt - formal)
    informal = np.minimum(rest, room)
    rest = rest - informal
    pawn = np.minimum(rest, a["gold"] * lev["ltv"])
    rest = rest - pawn
    land = np.minimum(rest, a["land"])
    unmet = rest - land
    return {"own": own, "formal": formal, "informal": informal, "pawn": pawn, "land_sold": land, "unmet": unmet}


def portfolio_targets(par: dict, real_returns: dict, beta: float, gates: dict) -> np.ndarray:
    """Target shares of new financial saving, class x instrument (D22 9.2): base x exp(beta (r - mean r)), gated, normalised."""
    K = par["classes"]
    T = np.zeros((len(K), len(PORT)))
    rbar = np.mean([real_returns[j] for j in PORT])
    for i, k in enumerate(K):
        for j, inst in enumerate(PORT):
            T[i, j] = float(par["portfolio"][k][inst]) * np.exp(beta * (real_returns[inst] - rbar)) * gates.get(inst, 1.0)
        T[i] /= max(T[i].sum(), 1e-12)
    return T


def wealth_stats(net: np.ndarray, H: np.ndarray, sigma_w: float, n: int = 15) -> dict:
    """Household-level Gini and top-10% share from cells: each cell's households are a lognormal with the cell mean and sigma_w, read on
    n quantile points (deterministic)."""
    from math import exp
    from scipy.stats import norm
    q = (np.arange(n) + 0.5) / n
    z = norm.ppf(q)
    mult = np.exp(sigma_w * z - 0.5 * sigma_w ** 2)
    mult = mult / mult.mean()
    h = H.ravel()
    mean = np.divide(net.ravel(), h, out=np.zeros_like(h), where=h > 0)
    vals = (mean[:, None] * mult[None, :]).ravel()
    wts = (h[:, None] / n * np.ones((1, n))).ravel()
    o = np.argsort(vals)
    v, w = vals[o], wts[o]
    cw = np.cumsum(w) / w.sum()
    cv = np.cumsum(v * w) / max((v * w).sum(), 1e-12)
    gini = 1.0 - np.sum((cv[1:] + cv[:-1]) * np.diff(cw)) - cv[0] * cw[0]
    top10 = 1.0 - float(np.interp(0.9, cw, cv))
    return {"gini": float(gini), "top10": top10, "bottom30": float(np.interp(0.3, cw, cv))}


def by_class(x: np.ndarray) -> list[float]:
    return [float(v) for v in x.sum(axis=(0, 1, 2))]


def kuri(income_year: np.ndarray, r_dep: float, r_inf: np.ndarray, lev: dict, rng, cap: float | None) -> dict:
    """Kuris by division (D22 8.3): turnover a share of income; the discount between the deposit rate and the informal rate; registered
    kuri firms fail with a hazard rising with the discount (A-FS-H7)."""
    turnover = lev["kuri_share"] * income_year.sum(axis=(1, 2, 3))
    disc = r_dep + lev["kuri_kappa"] * (r_inf - r_dep)
    if cap is not None:
        disc = np.minimum(disc, cap)
    haz = lev["kuri_fail"] * np.exp(lev["kuri_fail_slope"] * (disc - 0.12))
    firms = lev["kuri_firms"] * turnover / max(turnover.sum(), 1e-9)
    fails = rng.poisson(firms * haz)
    loss = fails * lev["kuri_firm_size"]
    return {"turnover": turnover, "discount": disc, "hazard": haz, "failures": fails, "subscriber_loss": loss}
