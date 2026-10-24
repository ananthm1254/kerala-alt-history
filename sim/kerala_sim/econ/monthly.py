"""The arithmetic of the monthly block econ_m (T-0045, D2-ledger.md section 6): pure functions on a planned year.

    utilisation_m,s = seasonal_m,s x power x labour_days x damage x demand           (all 1.0 for now)
    output_m,s      = Y*_s / 12 x utilisation_m,s
    flow_m          = annual flow / 12 x scale_m,  scale_m = value-weighted utilisation of the month

`plan` is the Plan of Model.plan() (production core and budget); the annual flows are the ones the plan already fixes:
wages (labour's share of value added outside public administration), taxes, government purchases and other transfers.
Flat seasonality and unit multipliers give 12 equal months whose sums are the year's figures, so plan + months + close
reproduces the single-step year. Units: the model's own (Rs crore); `to_lakh` converts for ledger posts."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from ..paths import SIM
from .state import SECTORS

PATH = SIM / "params" / "econ_monthly.yaml"
PUBLIC = SECTORS.index("public_admin_edu_health")
LAKH_PER_CRORE = 100.0


def load(path: Path | None = None) -> dict:
    return yaml.safe_load(Path(path or PATH).read_text(encoding="utf-8")) or {}


def flat_profiles() -> np.ndarray:
    """(12, S) seasonal weights, all 1.0."""
    return np.ones((12, len(SECTORS)))


def agriculture_calendar_weights() -> np.ndarray:
    """(12,) weights averaging 1.0 from the three rice crops' harvest months and shares (economy_m.CROPS)."""
    from ..monthly import economy_m as eco
    w = np.zeros(12)
    for c in eco.CROPS.values():
        for mo in c["harvest"]:
            w[mo - 1] += c["share"] / len(c["harvest"])
    return 12.0 * w / w.sum()


def smooth(w: np.ndarray, k: int) -> np.ndarray:
    """Circular moving average over k months; keeps the mean at 1.0."""
    if k <= 1:
        return w
    kern = np.ones(k) / k
    ext = np.concatenate([w[-k:], w, w[:k]])
    out = np.convolve(ext, kern, mode="same")[k:-k]
    return out * (12.0 / out.sum())


def profiles_from(cfg: dict | None = None) -> np.ndarray:
    """(12, S) seasonal weights from econ_monthly.yaml: flat except the sectors the file names."""
    cfg = cfg if cfg is not None else load()
    prof = flat_profiles()
    for sector, spec in (cfg.get("profiles") or {}).items():
        if spec.get("from") == "agriculture_calendar":
            prof[:, SECTORS.index(sector)] = smooth(agriculture_calendar_weights(), int(cfg.get("smooth_months", 1)))
        elif "weights" in spec:
            w = np.asarray(spec["weights"], float)
            prof[:, SECTORS.index(sector)] = w * (12.0 / w.sum())
    return prof


def utilisation(season: np.ndarray, power=1.0, labour_days=1.0, damage=1.0, demand=1.0) -> np.ndarray:
    """(S,) utilisation of one month: seasonal x power x labour days x damage x demand (each scalar or (S,))."""
    return season * power * labour_days * damage * demand


def annual_flows(plan, model) -> dict[str, np.ndarray]:
    """The plan's annual flows by draw, (D,) each, in Rs crore: the ones the monthly block spreads over the year."""
    core, fs, cal = plan.core, plan.fs, model.cal
    mac = core.macro
    va = core.P * core.Y
    private = np.ones(len(SECTORS))
    private[PUBLIC] = 0.0
    Gc = np.asarray(mac["G"], float)
    fsvc = sum(fs.spend[k] for k in fs.spend if k in model.fcal.par["non_consumption"])
    other_tr = np.maximum(fs.rev_spend - Gc - fs.interest - fsvc, 0.0)
    lp = model.lpar["households"]["sales_tax_share_of_new_taxes"]
    t_ind = fs.head["customs, excise and stamps"] + lp * fs.head["income and sales taxes"]
    t_dir = fs.head["land revenue"] + (1 - lp) * fs.head["income and sales taxes"]
    gw = np.asarray(model.par["demand"]["govt_wage_share"] * Gc, float)
    return {
        "output_value": va.sum(axis=1),
        "wage": (cal.beta * va * private).sum(axis=1),
        "wage_public": gw,
        "tax_direct": np.asarray(t_dir, float),
        "tax_indirect": np.asarray(t_ind, float),
        "gov_purchase": Gc - gw,
        "transfer": np.asarray(other_tr, float),
    }


def month_step(plan, model, m: int, season: np.ndarray, mult: dict | None = None, flows: dict | None = None) -> dict:
    """One month (1..12) of the planned year. Returns {"month", "utilisation" (S,), "output" (D, S) real output,
    "value" (D, S), "scale" (D,), and the month's flows (D,) under the annual_flows keys}."""
    mult = mult or {}
    core = plan.core
    flows = flows if flows is not None else annual_flows(plan, model)
    util = utilisation(season[m - 1], mult.get("power", 1.0), mult.get("labour_days", 1.0),
                       mult.get("damage", 1.0), mult.get("demand", 1.0))
    output = core.Y / 12.0 * util
    value = core.P * output
    scale = value.sum(axis=1) * 12.0 / np.maximum(flows["output_value"], 1e-300)
    out = {"month": m, "utilisation": util, "output": output, "value": value, "scale": scale}
    for k, v in flows.items():
        out[k] = value.sum(axis=1) if k == "output_value" else v / 12.0 * scale
    return out


def run_year(plan, model, flat: bool = False, profiles: np.ndarray | None = None,
             mult: dict | None = None) -> list[dict]:
    """The twelve months of the planned year. `flat`: flat seasonality and unit multipliers (what advance() uses)."""
    season = flat_profiles() if flat else (profiles if profiles is not None else profiles_from())
    flows = annual_flows(plan, model)
    return [month_step(plan, model, m, season, None if flat else mult, flows) for m in range(1, 13)]


def year_totals(months: list[dict]) -> dict:
    """Sums over the twelve months (D-arrays kept as lists) for close(): output, value and the flows."""
    keys = [k for k in months[0] if k not in ("month", "utilisation", "scale")]
    return {k: np.sum([mo[k] for mo in months], axis=0).tolist() for k in keys}


def posts_for(month: dict, draw: int = 0) -> list[dict]:
    """Ledger posts of one month (Rs lakh), draw `draw`: wages firm -> hh, direct tax hh -> gov, indirect tax firm -> gov,
    government purchases gov -> firm, other transfers gov -> hh. Money legs, imports, exports, profits, interest and
    investment are not in the month's output: they are MISSING-FLOW (see collab/reports/T-0045.md)."""
    def amount(key):
        return float(month[key][draw]) * LAKH_PER_CRORE
    rows = [
        ("wage:private", "firm", "hh", "wage"),
        ("wage:public", "gov", "hh", "wage_public"),
        ("tax:direct", "hh", "gov", "tax_direct"),
        ("tax:indirect", "firm", "gov", "tax_indirect"),
        ("gov_purchase:budget", "gov", "firm", "gov_purchase"),
        ("transfer:other", "gov", "hh", "transfer"),
    ]
    return [{"kind": kind, "frm": frm, "to": to, "amount_lakh": amount(key)} for kind, frm, to, key in rows
            if amount(key) > 0.0]
