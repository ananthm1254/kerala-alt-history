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

from kerala_sim import yamlcache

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
    """Sums over the twelve months (D-arrays kept as lists) for close(): output, value and the flows. ``months`` is how many
    months the sums cover (A-EC-G5, T-0091: close() scales the crop sectors only on a full year)."""
    keys = [k for k in months[0] if k not in ("month", "utilisation", "scale")]
    out = {k: np.sum([mo[k] for mo in months], axis=0).tolist() for k in keys}
    out["months"] = len(months)
    return out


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


# ------------------------------------------------------------------------------------------------ native, by sector (T-0051)
# From 1952 econ_m runs this path (World.v2("econ_m", label)). Flows are by sector and month:
#   wage_s    = beta_s x value_s,m                       (private sectors only; public administration pays public wages)
#   tax head  = annual head x base_m / base_annual        (the head's own base in econ_fiscal.yaml `bases`)
#   government purchases, public wages, transfers = annual / 12 x budget release weight of the month (A-EM3)
#   exports_s = export share_s x value_s,m; remittances and imports (the part that is not rice) = annual / 12
# With flat inputs and flat release weights the twelve months add up to the annual flows exactly.
PRIVATE_HEADS = {"indirect": ("customs, excise and stamps", "income and sales taxes"),
                 "direct": ("land revenue", "income and sales taxes")}


def release_weights(cfg: dict | None = None) -> np.ndarray:
    """(12,) budget release weights averaging 1.0, from econ_monthly.yaml `budget_release` (A-EM3: flat)."""
    cfg = cfg if cfg is not None else load()
    w = np.asarray((cfg.get("budget_release") or {}).get("weights") or np.ones(12), float)
    return w * (12.0 / w.sum())


def _head_flows(plan, model) -> dict[str, np.ndarray]:
    fs = plan.fs
    return {h: np.asarray(v, float) for h, v in fs.head.items()}


def sector_month(plan, model, m: int, season: np.ndarray, mult: dict | None = None, release: np.ndarray | None = None,
                 rice_import_lakh: float = 0.0, flows: dict | None = None, overrides: dict | None = None,
                 export_factor: np.ndarray | None = None, extra_value: dict | None = None, wage_factor: np.ndarray | None = None,
                 extra_export: np.ndarray | None = None) -> dict:
    """One month (1..12) of the planned year, by sector. `extra_value` {sector index: Rs crore} adds output of firms the plan does not hold (T-0109 phase 4);
    `extra_export` (C, P) adds the new works' exports (T-0125); `wage_factor` (S,) scales the sector's wage bill to employment x wage over beta x value (phase 4). `mult` maps a multiplier name (power, labour_days, damage,
    demand) to a scalar or an (S,) array. Returns arrays (D, S) 'utilisation', 'output', 'value', 'wage' and the flows
    (D,) 'wage_public', 'tax_direct', 'tax_indirect', 'gov_purchase', 'transfer', 'export', 'import_other', 'remittance'
    in Rs crore, 'export_by_commodity' (D, C), and 'output_value' (D,)."""
    from . import external, fiscal
    mult = mult or {}
    release = release if release is not None else np.ones(12)
    core, cal = plan.core, model.cal
    flows = flows if flows is not None else annual_flows(plan, model)
    util = utilisation(season[m - 1], mult.get("power", 1.0), mult.get("labour_days", 1.0),
                       mult.get("damage", 1.0), mult.get("demand", 1.0))
    output = core.Y / 12.0 * util
    value = core.P * output
    for j, v in (overrides or {}).items():                  # T-0053 item 5 (A02, the output_from form): the month's value of a sector
        output[:, j] = np.where(core.P[:, j] > 0, float(v) / np.maximum(core.P[:, j], 1e-300), 0.0)
        value[:, j] = core.P[:, j] * output[:, j]
    for j, v in (extra_value or {}).items():                 # T-0109 phase 4: light units and large firms added since the opening count
        output[:, j] = output[:, j] + np.where(core.P[:, j] > 0, float(v) / np.maximum(core.P[:, j], 1e-300), 0.0)
        value[:, j] = core.P[:, j] * output[:, j]
    private = np.ones(len(SECTORS))
    private[PUBLIC] = 0.0
    out = {"month": m, "utilisation": util, "output": output, "value": value, "output_value": value.sum(axis=1)}
    out["wage_s"] = cal.beta * value * private * (1.0 if wage_factor is None else np.asarray(wage_factor, float)[None, :])                                    # (D, S)
    out["wage"] = out["wage_s"].sum(axis=1)                                         # (D,), the annual_flows key
    # taxes on their own bases
    fpar = model.fcal.par
    va = core.P * core.Y
    base_m, base_y = fiscal.bases(fpar, value * 12.0), fiscal.bases(fpar, va)       # monthly value x 12 against the year's
    lp = model.lpar["households"]["sales_tax_share_of_new_taxes"]
    head = _head_flows(plan, model)

    def share(h):
        return head[h] * base_m[h] / np.maximum(base_y[h], 1e-300) / 12.0

    out["tax_indirect"] = share("customs, excise and stamps") + lp * share("income and sales taxes")
    out["tax_direct"] = share("land revenue") + (1 - lp) * share("income and sales taxes")
    rel = float(release[m - 1])
    for k in ("wage_public", "gov_purchase", "transfer"):
        out[k] = flows[k] / 12.0 * rel
    hf = int((load() or {}).get("heads_in_full_from", 9999))
    if plan.year >= hf:                                    # A-FL-7 (T-0105 step 9): the budget's consumption heads are posted in full, wages and purchases in the model's own split
        nc = set(model.fcal.par["non_consumption"])
        heads_c = sum(np.maximum(np.asarray(v, float), 0.0) for k, v in plan.fs.spend.items() if k not in nc and not k.startswith("Ration"))
        gsh = float(model.par["demand"]["govt_wage_share"])
        out["wage_public"] = gsh * heads_c / 12.0 * rel
        out["gov_purchase"] = (1.0 - gsh) * heads_c / 12.0 * rel
        out["soe_receipts"] = (np.asarray(plan.fs.head[fiscal.SOE], float) + np.asarray(plan.fs.head.get(fiscal.LEASE, 0.0), float)) / 12.0     # A-FL-8: the state enterprises' surplus and the lease, revenue heads that had no post
    fs_from = int((load() or {}).get("foreign_service_from", 9999))          # A-FL-4 (T-0104): the foreign service head, posted to the rest of the world
    if plan.year >= fs_from:
        out["foreign_service"] = sum(np.asarray(v, float) for k, v in plan.fs.spend.items() if k.startswith("foreign service")) / 12.0 * rel
    # trade and remittances
    ecal = model.ecal
    ex = external.exports(ecal, value * 12.0, plan.year) / 12.0                      # (D, C); the year: A-EC-G6 lines from 1956
    if export_factor is not None:                                                   # A-TR-1 (T-0105): the month's price and volume against the plan's, by commodity
        ex = ex * np.asarray(export_factor, float)[None, :]
        out["export_by_cp"] = ex[:, :, None] * external.partners_for(ecal, plan.year)[None, :, :]       # (D, C, P)
        out["export_sector_idx"] = [int(j) for j in ecal.sector]
    if extra_export is not None and "export_by_cp" in out:      # T-0125 (G2): the new works' exports by commodity line and partner, Rs crore a month, on top of the structural line
        ee = np.asarray(extra_export, float)
        ex = ex + ee.sum(axis=1)[None, :]
        out["export_by_cp"] = out["export_by_cp"] + ee[None, :, :]
    if plan.year >= int((load() or {}).get("imports_by_good_from", 9999)):
        out["imports_by_good"] = True                                             # A-TR-3: the imports engine posts the non-rice imports from here on
    out["export_by_commodity"] = ex
    out["export"] = ex.sum(axis=1)
    by_sector = np.zeros_like(value)
    for c, j in enumerate(ecal.sector):
        by_sector[:, j] += ex[:, c]
    out["export_by_sector"] = by_sector
    mac = core.macro
    X_year = external.exports(ecal, va, plan.year).sum(axis=1)
    M_year = X_year + (np.asarray(mac["C"]) + np.asarray(mac["G"]) + np.asarray(mac["I"])) - np.asarray(mac["Yn"])
    drv = mac.get("drv")
    remit_year = np.asarray(drv.remit_gdp) * np.asarray(mac["Yn"]) if drv is not None and drv.remit_gdp is not None else np.zeros_like(M_year)
    out["import_total"] = M_year / 12.0
    out["import_other"] = np.maximum(M_year / 12.0 - rice_import_lakh / LAKH_PER_CRORE, 0.0)
    out["remittance"] = remit_year / 12.0
    return out


def sector_posts(mo: dict, draw: int = 0) -> list[dict]:
    """Ledger posts (Rs lakh) of a sector_month: wages by sector (firm to hh), indirect and direct tax, public wages,
    government purchases and transfers as before, exports by sector (row to firm), the non-rice imports (firm to row)
    and remittances (row to hh). Each post that is by sector carries "sector"."""
    rows: list[dict] = []

    def add(kind, frm, to, crore, **extra):
        amt = float(crore) * LAKH_PER_CRORE
        if amt > 0.0:
            rows.append({"kind": kind, "frm": frm, "to": to, "amount_lakh": amt, **extra})

    for j, s in enumerate(SECTORS):
        add("wage:private", "firm", "hh", mo["wage_s"][draw][j], sector=s)
    add("wage:public", "gov", "hh", mo["wage_public"][draw])
    add("tax:direct", "hh", "gov", mo["tax_direct"][draw])
    add("tax:indirect", "firm", "gov", mo["tax_indirect"][draw])
    add("gov_purchase:budget", "gov", "firm", mo["gov_purchase"][draw])
    if "soe_receipts" in mo:
        add("tax:state_enterprises", "firm", "gov", mo["soe_receipts"][draw])               # A-FL-8
    add("transfer:other", "gov", "hh", mo["transfer"][draw])
    if "foreign_service" in mo:
        add("services:foreign", "gov", "row", mo["foreign_service"][draw])          # A-FL-4: a current payment for services, in foreign exchange (ledger_legs: services:)
    if "export_by_cp" in mo:                              # from 1956: one post per commodity and partner (A-TR-1)
        from .state import COMMODITIES, PARTNERS
        for c, g in enumerate(COMMODITIES):
            for p, partner in enumerate(PARTNERS):
                add("export", "row", "firm", mo["export_by_cp"][draw][c][p], sector=SECTORS[mo["export_sector_idx"][c]], good=g, partner=partner)
    else:
        for j, s in enumerate(SECTORS):
            add("export", "row", "firm", mo["export_by_sector"][draw][j], sector=s)
    if not mo.get("imports_by_good"):
        add("import", "firm", "row", mo["import_other"][draw])
    add("transfer:remittance", "row", "hh", mo["remittance"][draw])
    return rows


def paddy_share(cfg: dict | None = None) -> float:
    """A-EM2b: the paddy share of the rice_food sector, from the A-EC9 benchmark crop areas (econ_monthly.yaml)."""
    cfg = cfg if cfg is not None else load()
    spec = (cfg.get("rice_food_paddy_share") or {})
    if not spec:
        return 1.0
    bench = yaml.safe_load((SIM / "params" / "econ_benchmark_1948.yaml").read_text(encoding="utf-8"))["crops_1961"]
    area = {c: float(bench[c][1]) for c in spec["crops"]}
    return area[spec["paddy"]] / sum(area.values())


def profiles_v2(cfg: dict | None = None) -> np.ndarray:
    """(12, S) seasonal weights for the native path: as profiles_from, but the rice_food calendar applies to its paddy share
    only and the rest of the sector is flat (A-EM2b, F12), so no month's value falls to zero. Each column still averages 1."""
    cfg = cfg if cfg is not None else load()
    prof = profiles_from(cfg)
    j = SECTORS.index("rice_food")
    k = paddy_share(cfg)
    prof[:, j] = k * prof[:, j] + (1.0 - k)
    return prof


# ---- the input registry (T-0051 item 4): forms ------------------------------------------------------------------------
def _form_identity(value, params, ctx):
    return float(value)


def _form_shortfall(value, params, ctx):
    return 1.0 - float(value)


def _form_power(value, params, ctx):
    """T-0058 (W02, A-EM-W02): 1 - shortfall x the sector class's power intensity, from the dict development.power publishes."""
    return max(0.0, 1.0 - float(value["shortfall"]) * float(params["intensity"]))


FORMS = {"identity": _form_identity, "shortfall_share": _form_shortfall, "power_shortfall": _form_power}      # channel inputs: value read -> multiplier


def _form_persons_days(event: dict, params: dict, employment_persons: float, total_employment: float = 0.0) -> float:
    """A-EM4: the share of the month's labour days lost: persons x days / (employment x days_per_month), capped at 1.
    Returns the multiplier (1 - share)."""
    size = event.get("size", {})
    persons, days = size.get("persons"), size.get("days")
    if persons is None or days is None or employment_persons <= 0.0:
        return 1.0
    lost = float(persons) * float(days) / (float(employment_persons) * float(params.get("days_per_month", 25)))
    return 1.0 - min(1.0, max(0.0, lost))


def _form_share_days(event: dict, params: dict, employment_persons: float, total_employment: float = 0.0) -> float:
    """O01 (A-EM5, weak): the share of the month's labour days lost to a disorder: days x the place's share of the state's work / the working days of
    the month. `days` is the event's size when it has one, else the kind's default (a hartal's length is not always known)."""
    days = (event.get("size") or {}).get("days")
    days = float(params["default_days"]) if days is None else float(days)
    lost = days * float(params["place_share"]) / float(params.get("days_per_month", 25))
    return 1.0 - min(1.0, max(0.0, lost))


def _form_sick_days(event: dict, params: dict, employment_persons: float, total_employment: float = 0.0) -> float:
    """H02 (A-EM6, weak): an outbreak's cases x the working days each loses, over the state's workers' days of the month (every sector alike)."""
    cases = (event.get("size") or {}).get("cases")
    if cases is None or total_employment <= 0.0:
        return 1.0
    lost = float(cases) * float(params["sick_days"]) / (float(total_employment) * float(params.get("days_per_month", 25)))
    return 1.0 - min(1.0, max(0.0, lost))


def _form_damage_share(event: dict, params: dict, employment_persons: float, total_employment: float = 0.0) -> float:
    """X01 (A-DS-8): the share of the month's output a disaster stops: the event's `output_share` (a flood's, from the taluks under water and the
    downtime), else the kind's default (none recorded for a landslide or a cyclone, R-B-DS)."""
    share = event.get("output_share")
    share = float(params.get("default_share", 0.0)) if share is None else float(share)
    return 1.0 - min(1.0, max(0.0, share))


EVENT_FORMS = {"persons_days": _form_persons_days, "share_days": _form_share_days, "sick_days": _form_sick_days, "damage_share": _form_damage_share}


# ---- T-0056: credit forms (M02, M03, WD01) and the price block (item 4) ------------------------------------------------------
def _form_relative_gap(value, params, ctx):
    """Factor = 1 + elasticity x (value / ref - 1), clamped to [lo, hi] (A-BK-4, A-BK-5, A-BK-8): the multiplier of a channel whose value
    is read against a reference (the lending rate against its handover level, the credit index against 1, India's growth against its trend)."""
    ref = float(params.get("ref", 1.0))
    factor = 1.0 + float(params["elasticity"]) * (float(value) / ref - 1.0)
    return min(float(params.get("hi", 1.5)), max(float(params.get("lo", 0.5)), factor))


FORMS["relative_gap"] = _form_relative_gap


def _form_io_demand(value, params, ctx):
    """T-0062 (G-6, A-IO-2): the supplier's demand multiplier from its users' utilisation of the month before (value = econ_m.sector_month)."""
    from . import io
    util = {s: float((row or {}).get("utilisation", 1.0)) for s, row in ((value or {}).get("sectors") or {}).items()}
    return io.demand_factor(params["sector"], util)


FORMS["io_demand"] = _form_io_demand


def _form_promo_sector(value, params, ctx):
    """T-0079 J4 (A-J4d): the export-promotion demand multiplier of one sector, from commodities.export_promotion (1.0 if the sector has none)."""
    return float(((value or {}).get("mult") or {}).get(params["sector"], 1.0))


FORMS["promo_sector"] = _form_promo_sector

MONEY_PATH = SIM / "params" / "money_v2.yaml"


def money_config(path: Path | None = None) -> dict:
    return yamlcache.load(Path(path or MONEY_PATH)) or {}


def border_index(source: dict, base: dict, now: dict, border_map: dict) -> float | None:
    """Border price index of a sector priced on world series (A-EC15, A-EC50): the weighted mean of price_now / price_base over the series
    that `drivers.month` has (`border_map` names each econ series' driver), times the INR/USD rate over its base. None if no series is mapped."""
    num = den = 0.0
    for name, wt in source.items():
        key = border_map.get(name)
        if key is None or key not in now["prices"] or base["prices"].get(key, 0.0) <= 0.0:
            continue
        num += float(wt) * float(now["prices"][key]) / float(base["prices"][key])
        den += float(wt)
    if den <= 0.0:
        return None
    return num / den * float(now["inr_usd"]) / float(base["inr_usd"])


def sector_prices(par: dict, nt: np.ndarray, now: dict, base: dict, premium_rel: float, demand: np.ndarray, cfg: dict,
                  exposure: dict | None = None, push: np.ndarray | None = None, dom: float | None = None) -> np.ndarray:
    """(S,) price of each sector relative to the handover month (T-0056 item 4, D2 section 6.2).

    India-priced sectors follow India's wholesale index in Kerala rupees with the consumer pass-through `dom_passthrough` (A-BK-6b, weak):
    dom = (wpi_now / wpi_base) ^ lambda. rice_food adds the open-market premium (A-MO2's food channel kept for rice). World-priced
    sectors follow A-EC50: P = (1 - x) dom + x dom^(1 - phi) border^phi, x the share sold to the rest of the world, phi the pass-through of
    the sovereign mode. Non-tradables: dom x demand ^ kappa (kappa = 0.3, A-EC20 monthly; demand is econ_m's `demand` multiplier, 1 = none)."""
    from . import prices as pr
    exposure = exposure if exposure is not None else pr.world_exposure(par)
    phi = float(par.get("passthrough", {}).get(cfg.get("passthrough_mode", "sovereign"), 1.0))
    lam = float(cfg["dom_passthrough"]["value"])
    kappa = float(cfg["kappa"])
    if dom is None:                                                               # A-EC-P2 (T-0121): the caller may pass the chained index
        dom = (float(now["wpi"]) / float(base["wpi"])) ** lam
    out = np.ones(len(SECTORS))
    for j, s in enumerate(SECTORS):
        src = par["price_source"].get(s)
        if bool(nt[j]):
            out[j] = dom * max(float(demand[j]), 1e-6) ** kappa
            if push is not None:                                                  # T-0057 (L02, A-LB-10): the cost push of wage settlements
                out[j] *= float(push[j])
        elif isinstance(src, dict):
            b = border_index(src, base, now, cfg.get("border_map", {}))
            if b is None:
                out[j] = dom
            else:
                xs = float(exposure.get(s, 1.0))
                out[j] = (1.0 - xs) * dom + xs * dom ** (1.0 - phi) * b ** phi
        else:
            out[j] = dom
        if s == "rice_food":
            out[j] *= float(premium_rel)
    return out


def cpi_relative(P: np.ndarray, cal, par: dict) -> tuple[float, np.ndarray]:
    """(headline, (5,) by income quintile) CPI relative to the handover month: the plan's base budget shares w0 and Engel elasticities,
    the lognormal quintile means (A-EC19, A-EC20). Weights are the model's base-year shares (a Laspeyres chain from the handover)."""
    from . import prices as pr
    P1 = np.asarray(P, float)[None, :]
    one = np.ones(1)
    head = float(pr.cpi(P1, cal.w0, cal.eps, one)[0])
    q = pr.cpi_by_quintile(P1, cal.w0, cal.eps, one, par["prices"]["quintile_sigma"])[0]
    return head, np.asarray(q, float)
