"""The switch for the Rust engine `kerala_econ` (V3-285, V3-287; rust/kerala_econ/README.md). Lever `econ_rs.mode`, default 0.

Mode 0 (off, the default): nothing here runs and `kerala_econ` is never imported, so the legacy core v3 needs no Rust toolchain.
Mode 1 (shadow): v3 stays the engine of record. After the month the Rust engine ticks once on the full catalogue at Core v3's real 1961-12
  cutover (rust/kerala_econ/config/kerala_full, exported by tools/export_econ_rs_cutover.py), on v3's inputs: persons by cell (demography),
  the rain ratio, hartal days lost by sector, the public wage bill and remittances. Its headlines and a parity block (v3 against Rust) go in
  the month record under "econ_rs". Nothing flows back.
Mode 2 (live_econ; Milestone 9B, single owner): v3's economic cores do not run (tick.ECON_STEPS); the Rust engine ticks once, in the
  place of the first of them, as the sole owner of every economic flow, on the month's levers and the non-economic cores' feeds
  (econ_rs_bridge.py). Its month is written into V3State and sim.m for the cores that run after it (politics, elections, legislature,
  government, urban, ...): the cpi (v3's index level times Rust's), cover, unemployment, gdp, poverty, the fiscal month, the halt flags, the
  13 sectors' output, price, utilisation and employment, the cells' consumption, income, saving and wealth, and the 7x10 ledger in
  sc["econ_rs_ledger"]. v3's money ledger is frozen while mode 2 is on; the month's checks are the Rust engine's invariants.
The deprecated `econ_rs.on` 1 acts as mode 1.

The Rust state is kept as snapshot bytes on the Sim (`econ_rs_blob`), so a pickled year run resumes with it; the live engine object is a
cache that is not pickled. Directives for the Rust engine (an Act's SpawnCompany, UnlockPath, ...) can be queued in sim.econ_rs_directives."""
from __future__ import annotations

from pathlib import Path

import numpy as np

CONFIG = Path(__file__).resolve().parents[3] / "rust" / "kerala_econ" / "config" / "kerala_full"
POVERTY_V2_KEYS = ("poverty_v2_live", "poverty_annual_hcr", "poverty_annual_gap", "poverty_monthly_unadj_hcr", "poverty_line_rs", "poverty_basket_index",
                   "poverty_window_months", "poverty_by_division", "poverty_by_community", "poverty_by_settlement", "poverty_by_class",
                   "consumption_gini_rural", "consumption_gini_urban", "consumption_gini_total", "poverty_rural_below_070")
HEADLINES = ("year", "month", "nominal_gdp", "real_gdp", "cpi", "cpi_yoy", "poverty_headcount", "mean_sol", "fiscal_balance", "saving_rate",
             "unemp_total", "unemp_ed", "reserve_cover_months", "fx_reserves", "export_value", "import_value", "investment")
# Divisions: v3 (travancore, cochin, malabar, canara, islands) -> the engine's (Travancore, Cochin, South Malabar, North Malabar, South
# Canara); malabar splits by the engine's 1961 census shares (cells.toml div_share), islands joins South Canara (empty in 1961).
MALABAR_SOUTH = 0.2011 / (0.2011 + 0.1019)
# Milestone 7: v3 policy levers mirrored into the Rust engine's, as the ratio of v3's value to its 1961-12 value applied to the
# Rust lever's file default (the two engines carry different units). v3 lever -> Rust lever.
LEVER_MIRROR = {"ration.price": "ration.issue_price", "tax.sales_rate": "tax.sales_rate"}


def _rust_defaults() -> dict:
    import tomllib
    try:
        t = tomllib.loads((CONFIG / "policy_levers.toml").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    levers = t.get("levers", t)
    return {k: float(v["default"]) for k, v in levers.items() if isinstance(v, dict) and "default" in v}


def lever_patches(sim) -> list[dict]:
    """The month's mirrored levers (LEVER_MIRROR) as Rust lever patches; a lever v3 does not carry is skipped."""
    t = sim.levers.t
    rd = getattr(sim, "_econ_rs_defaults", None)
    if rd is None:
        rd = sim._econ_rs_defaults = _rust_defaults()
    out = []
    for v3_key, rs_key in LEVER_MIRROR.items():
        if v3_key not in t or rs_key not in rd:
            continue
        base = float(sim.levers.at(v3_key, "1961-12"))
        now = float(sim.L(v3_key))
        if base > 0.0 and now != base:
            out.append({"key": rs_key, "value": rd[rs_key] * now / base})
    return out


def mode(sim) -> int:
    """0, 1 or 2 this month. Approved pickles from before V3-285 or V3-287 carry lever tables without one or both switches."""
    t = sim.levers.t
    m = int(round(float(sim.L("econ_rs.mode")))) if "econ_rs.mode" in t else 0
    if "econ_rs.on" in t and float(sim.L("econ_rs.on")) > 0.0:
        m = max(m, 1)
    return m


def is_on(sim) -> bool:
    return mode(sim) > 0


def to_engine_cells(a) -> np.ndarray:
    """(5, 3, 5, 6) in v3's divisions -> the engine's 450 cells in its order (division, settlement, community, class)."""
    a = np.asarray(a, float)
    out = np.zeros_like(a)
    out[0], out[1] = a[0], a[1]
    out[2], out[3] = a[2] * MALABAR_SOUTH, a[2] * (1.0 - MALABAR_SOUTH)
    out[4] = a[3] + a[4]
    return out.ravel()


def to_v3_cells(v) -> np.ndarray:
    """The engine's 450 cells -> v3's (5, 3, 5, 6): South and North Malabar sum to malabar, South Canara is canara, islands is empty."""
    b = np.asarray(v, float).reshape(5, 3, 5, 6)
    out = np.zeros_like(b)
    out[0], out[1], out[2], out[3] = b[0], b[1], b[2] + b[3], b[4]
    return out


class _Cache:
    """Holds the live engine object between months; pickles as empty (the Sim keeps the snapshot bytes)."""

    def __init__(self):
        self.eng = None

    def __getstate__(self):
        return {}

    def __setstate__(self, _):
        self.eng = None


def _module():
    try:
        import kerala_econ
    except ImportError as e:
        raise RuntimeError("econ_rs.mode is 1 or 2 (or econ_rs.on is 1) but the module kerala_econ is not installed (rust/kerala_econ/README.md); "
                           "set econ_rs.mode to 0 (and econ_rs.on to 0) to run the legacy engine alone") from e
    return kerala_econ


CAL_CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "econ_rs_cal"


def _cal_cache_dir(kerala_econ) -> None:
    """Milestone 9B: the calibrated kerala_full opening is cached on disk (the engine's own process cache sits above it), in a folder
    named for the built module (its size and time), so a rebuilt engine never reads an older calibration. KERALA_ECON_CAL_DIR set by
    the caller wins; "off" disables the disk layer."""
    import hashlib
    import os
    if "KERALA_ECON_CAL_DIR" in os.environ:
        if os.environ["KERALA_ECON_CAL_DIR"] == "off":
            del os.environ["KERALA_ECON_CAL_DIR"]
            os.environ["KERALA_ECON_CAL_DIR_OFF"] = "1"
        return
    if os.environ.get("KERALA_ECON_CAL_DIR_OFF"):
        return
    files = sorted(Path(kerala_econ.__file__).parent.glob("kerala_econ*.pyd")) + sorted(Path(kerala_econ.__file__).parent.glob("kerala_econ*.so"))
    stamp = "|".join(f"{f.name}:{f.stat().st_size}:{f.stat().st_mtime_ns}" for f in files) or "unknown"
    os.environ["KERALA_ECON_CAL_DIR"] = str(CAL_CACHE / hashlib.sha1(stamp.encode()).hexdigest()[:16])


def _engine(sim):
    cache = getattr(sim, "_econ_rs_cache", None)
    if cache is None:
        cache = sim._econ_rs_cache = _Cache()
    if cache.eng is None:
        kerala_econ = _module()
        _cal_cache_dir(kerala_econ)
        eng = kerala_econ.Engine.from_config_dir(str(CONFIG), seed=int(sim.seed))
        blob = getattr(sim, "econ_rs_blob", None)
        if blob is not None:
            eng.restore_bytes(blob)
        cache.eng = eng
    return cache.eng


# Milestone 8: the directive kinds the Rust engine takes, with their required and optional fields.
DIRECTIVE_FIELDS = {
    "SpawnCompany": ({"toml"}, set()),
    "AddFacilityProject": ({"company_id", "recipe_id", "capex_lakh", "build_months"}, {"taluk_id"}),
    "Nationalise": ({"company_id", "target_state_share", "comp_share"}, set()),
    "UnlockRecipe": ({"recipe_id"}, set()),
    "UnlockPath": ({"path_name"}, set()),
    "UnlockGood": ({"good_id", "target_availability"}, {"ramp_months"}),
    "FundCompany": ({"company_id"}, {"equity_lakh", "loan_lakh"}),                 # A17 (V3-401, D-260)
    "SetLocation": ({"recipe_id", "shares"}, set()),
    "SetRecipeVariant": ({"recipe_id"}, {"variant"}),                              # A19 (V3-420, D-271)
    "SeedPoverty": ({"means", "cost", "urate"}, set()),                            # A11 warm start (V3-440, D-281)
    "AddEstate": ({"taluk_id", "tier"}, set()),                                    # A23 (V3-421, D-270)
    "DesignateCluster": ({"taluks"}, {"recipes"}),
    "SetSiteTaxHoliday": ({"taluks", "months"}, {"recipes"}),
    "AddSupplierProg": ({"taluk_id"}, {"recipes"}),
    "SetAnchor": ({"recipe_id", "taluk_id"}, {"mandate", "pref_lakh", "pref_months"}),
}


def directive(kind: str, **fields) -> dict:
    """A checked directive dict for sim.econ_rs_directives, e.g. directive("UnlockGood", good_id="consumer_electronics",
    target_availability=1.0, ramp_months=24)."""
    if kind not in DIRECTIVE_FIELDS:
        raise ValueError(f"unknown econ_rs directive {kind}")
    need, opt = DIRECTIVE_FIELDS[kind]
    missing, extra = need - set(fields), set(fields) - need - opt
    if missing or extra:
        raise ValueError(f"directive {kind}: missing {sorted(missing)}, unknown {sorted(extra)}")
    return {"kind": kind, **fields}


def queue_directive(sim, kind: str, **fields) -> None:
    """Queues a directive for the next Rust tick."""
    q = list(getattr(sim, "econ_rs_directives", None) or [])
    q.append(directive(kind, **fields))
    sim.econ_rs_directives = q


def _inputs(sim, eng) -> dict:
    st, m = sim.state, sim.m
    cat = eng.catalogue()
    src0 = np.asarray(st.cal["src0"], float)
    remit = float(m["income_sources"][3]) if "income_sources" in m else float(src0[3])
    lost = (m.get("hartals") or {}).get("lost")
    persons = np.maximum(to_engine_cells(st.cells.persons), 1.0)
    rain = m.get("rain_ratio")
    if rain is not None and "econ_rs.rain_season_weight" in sim.levers.t and float(sim.L("econ_rs.rain_weight_on")) > 0.0:
        # V3-363 (1963 builds A8): a month's rain matters to the crops in proportion to its share of the season's rain, so the dry months' swings are damped:
        # ratio_eff = 1 + w_month (ratio - 1), w from the IMD normals (econ_rs.rain_season_weight).
        w = float(np.asarray(sim.L("econ_rs.rain_season_weight"), float)[int(st.label[5:7]) - 1])
        rain = 1.0 + w * (np.asarray(rain, float) - 1.0)
    from . import cluster_firms
    queued = list(getattr(sim, "econ_rs_directives", None) or []) + cluster_firms.due(sim, st.label)   # A17: the steer's dated companies
    from . import pov_warm
    seed = pov_warm.seed_directive(sim)                                           # A11 (V3-440): the poverty rings from a replay of the last 12 months
    if seed is not None:
        queued.append(seed)
    sim.econ_rs_directives = []
    return {
        "rain_ratio": None if rain is None else float(np.mean(rain)),
        "public_wage_bill": float(m.get("W_pub", src0[1])),
        "cell_remittances": [remit * s for s in cat["remittance_shares"]],
        "sector_lost_days": [0.0] * 13 if lost is None else [float(x) for x in lost],
        "cell_persons": [float(x) for x in persons],
        "directives": queued,
        "lever_patches": lever_patches(sim),
    }


def _tick(sim) -> dict:
    eng = _engine(sim)
    out = eng.tick_month(_inputs(sim, eng))
    sim.econ_rs_blob = eng.snapshot_bytes()
    return out


def _parity(sim, out) -> dict:
    """v3's month against Rust's, on the same units (Rs lakh a month; shares; months of imports)."""
    m, st = sim.m, sim.state
    v3 = {"gdp": float(m["gdp"]), "cpi_rel": float(m["cpi"]) / float(st.sc["cpi0"]), "unemp": float(m["unemp_rate"]), "cover": float(m["cover"]),
          "poverty": float(m["poverty"]), "exports": float(np.sum(m["X_s"])), "imports": float(m["imports_total"])}
    rs = {"gdp": out["nominal_gdp"], "cpi_rel": out["cpi"], "unemp": out["unemp_total"], "cover": out["reserve_cover_months"],
          "poverty": out["poverty_headcount"], "exports": out["export_value"],
          # Milestone 7: the turnkey machinery construction projects pay abroad (D-88) is an import too, as in v3's machinery bill
          "imports": out["import_value"] + out.get("construction_fx", 0.0)}
    return {"v3": v3, "rs": rs}


def shadow(sim) -> dict:
    """Mode 1: tick the Rust engine one month after v3's and return its headlines and the parity block."""
    out = _tick(sim)
    rec = {k: out[k] for k in HEADLINES}
    rec["halt_flags"] = dict(out["halt_flags"])
    rec["parity"] = _parity(sim, out)
    return rec




FOOD_NEEDS = {"rice": (("staple_food",), ("paddy_rice", "wheat_grains", "tapioca_tubers")),
              "other": (("protein_fresh_food", "processed_food_bev"), ("meat_poultry", "milk_dairy", "marine_fish_fresh", "veg_fruits", "processed_food_spices", "copra_coconut_oil"))}


def _food_real(out: dict, cat: dict):
    """V3-385: households' real spending on staple food and on other food (Rs lakh at the cutover's prices), or None when the Rust month lacks
    the needs' spending shares. The staple is deflated by the mean price of rice, wheat and tapioca, the rest by the mean of its goods' prices."""
    sh = out.get("need_spend_share")
    if sh is None or not len(sh):
        return None
    needs, goods, gp = list(cat.get("needs", [])), list(cat.get("goods", [])), list(out.get("good_prices", []))
    spent = float(np.sum(out["cell_consumption"]))
    res = []
    for key in ("rice", "other"):
        ns, gs = FOOD_NEEDS[key]
        val = spent * sum(float(sh[needs.index(n)]) for n in ns if n in needs)
        px = [float(gp[goods.index(g)]) for g in gs if g in goods and goods.index(g) < len(gp)]
        res.append(val / max(float(np.mean(px)) if px else 1.0, 1e-9))
    return np.array(res)


# ---------------------------------------------------------------- Milestone 9B: mode 2, the Rust engine as the single owner
def _catalogue(sim, eng) -> dict:
    cache = sim._econ_rs_cache
    if getattr(cache, "cat", None) is None:
        cache.cat = dict(eng.catalogue())
    return cache.cat


def plan2(sim) -> None:
    """In the place of fiscal.plan: the public pay index on the Rust CPI, the payroll's six cadres (payroll.on) and, in January, the
    households' class mobility (hh.mobility.on). The base budget is the Rust engine's own: G_purch and transfers open at 0, so what the
    domain cores add to them (crop grants, hazard relief, forest guards, courts) is the deviation they pay, passed on as extra spending."""
    s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
    n = sim.n_month()
    ch = h["cpi_hist"]
    pi = float(np.log(ch[-1] / ch[-4]) / 3.0) if len(ch) >= 4 else 0.0
    h["pay_idx"] *= np.exp(float(sim.L("pub.pay_index")) * pi + float(sim.L("pub.pay_real")) / 12.0)
    h["wi_pae_idx"] = h["pay_idx"]
    m["W_pub"] = cal["W_pub0"] * h["pay_idx"] * (1.0 + float(sim.L("pub.emp_growth"))) ** (n / 12.0)
    if float(sim.L("payroll.on")) > 0.0:
        sim.payroll.plan(sim)
    # Milestone 9C (D-171, econ_rs.align.on): v3's baseline transfers (pensions and fund releases, fiscal.plan's T0 rule: the price
    # level, the July budget's real growth and the population) go to the Rust Treasury, which has no head of its own for them; the
    # purchases stay the Rust Plan envelope's (plan.scale). The domain cores add to both.
    if s.label[5:7] == "07":
        h["budget_factor"] *= 1.0 + float(sim.L("budget.real_growth"))
    align = "econ_rs.align.on" in sim.levers.t and float(sim.L("econ_rs.align.on")) > 0.0
    if align:
        px = (ch[-1] / cal["cpi_ref"]) ** float(sim.L("budget.indexation"))
        pop_idx = float(s.cells.persons.sum()) / float(s.marks["pop_total"])
        m["transfers"] = float(cal["T0"]) * px * float(h["budget_factor"]) * pop_idx
    else:
        m["transfers"] = 0.0
    m["transfers_base"] = m["transfers"]
    m["G_purch"] = 0.0
    m["pf"] = None
    m["plan_quality"] = float(sim.L("plan.quality"))
    if s.label[5:7] == "01" and float(sim.L("hh.mobility.on")) > 0.0:
        sim.households.january(sim)


def own(sim) -> None:
    """Mode 2: the Rust month, on the levers and the domain feeds; written into V3State and sim.m."""
    from . import econ_rs_bridge as bridge
    st, m, h = sim.state, sim.m, sim.state.hist
    eng = _engine(sim)
    cat = _catalogue(sim, eng)
    st.sc.setdefault("rs_plan_good", cat.get("plan_good", "svc_public_admin"))
    # Remittances on v3's rule (households.step): the cutover total at the month's exchange rate (the Rust rate of last month), growing
    # at remit.growth.
    remit = float(st.cal["Rtot0"]) * float(h.get("rs_fx", 1.0)) * (1.0 + float(sim.L("remit.growth"))) ** (sim.n_month() / 12.0)
    m["income_sources"] = np.array([0.0, 0.0, 0.0, remit, 0.0, 0.0])
    inp = _inputs(sim, eng)
    lost = bridge.lost_days(sim)                                                # Milestone 9C: last month's hartal losses (hartals runs after this)
    if lost is not None and len(lost) == 13:
        inp["sector_lost_days"] = lost
    patches, dirs, unmapped = bridge.lever_mirror(sim, cat)
    bridge.audit(sim, unmapped)
    inp["lever_patches"] = patches
    inp["directives"] = list(inp["directives"]) + dirs
    lab = bridge.labour_input(sim, eng, cat)
    if lab is not None:
        inp["labour"] = lab
    inp["recipe_cap_mult"] = bridge.recipe_caps(sim)
    inp["recipe_cap_mult"] += bridge.hydro_storage(sim, inp.get("rain_ratio"))
    inp["ext_tfp_mult"] = bridge.ext_tfp(sim)
    inp["abkari_excise_lakh"] = bridge.abkari_excise(sim)
    inp["gov_extra_spend"], inp["gov_transfers"] = bridge.spending(sim)
    mob = m.get("mobility")
    inp["cell_wealth_follows_persons"] = bool(mob) and any(float(v) != 0.0 for k, v in mob.items() if not k.startswith("g_"))
    m["econ_rs_input"] = {k: v for k, v in inp.items() if k not in ("cell_persons", "cell_remittances")}
    m["econ_rs_input_remit"] = inp["cell_remittances"]
    out = eng.tick_month(inp)
    sim.econ_rs_blob = eng.snapshot_bytes()
    _write(sim, eng, out)


def _write(sim, eng, out) -> None:
    st, m, h, cal = sim.state, sim.m, sim.state.hist, sim.state.cal
    sec = st.sec
    rec = {k: out[k] for k in HEADLINES}
    rec["halt_flags"] = dict(out["halt_flags"])
    cpi_rel = float(out["cpi"])
    m["cpi"] = float(st.sc["cpi0"]) * cpi_rel
    m["pi_lag"] = float(np.log(h["cpi_hist"][-1] / h["cpi_hist"][-4]) / 3.0) if len(h["cpi_hist"]) >= 4 else 0.0
    h["cpi_hist"].append(m["cpi"])
    del h["cpi_hist"][:-60]
    st.sc["cpi"] = m["cpi"]
    h["rs_cpi_rel"] = cpi_rel
    h["rs_fx"] = float(out["fx_rate"])
    m["E"] = float(out["fx_rate"])
    m["cover"] = float(out["reserve_cover_months"])
    ring = h.setdefault("rs_cover_ring", [])
    ring.append(m["cover"]); del ring[:-12]
    m["cover12"] = float(np.mean(ring))
    m["unemp_rate"] = float(out["unemp_total"])
    m["unemp_ed"] = float(out["unemp_ed"])
    h["rs_unemp_ed"] = m["unemp_ed"]                                               # 1965 builds A10 (R7): read by education_core next month
    m["gdp"] = float(out["nominal_gdp"])
    h["rs_gdp_last"] = m["gdp"]
    # 1964 builds A11 (V3-437): from `pov.v2_live_from` the published headline is the annual headcount of the poverty measure v2 (Rust); before it,
    # and always for politics and justice (m["pov_cell"], the cells' own deprivation), the legacy figure.
    m["poverty"] = float(out.get("poverty_headline", out["poverty_headcount"]))
    m["poverty_legacy"] = float(out["poverty_headcount"])
    if str(getattr(sim, "pov_warm", "")).startswith("unavailable") and float(out.get("poverty_window_months", 12)) < 12:
        m["poverty"] = m["poverty_legacy"]                                         # V3-440: no warm start: the legacy figure until the window holds 12 real months
    m["poverty_v2"] = {k: out[k] for k in POVERTY_V2_KEYS if k in out}
    flags = out["halt_flags"]
    m["halt"] = "devaluation" if flags["fx_cover_crisis"] else None
    m["licence_squeeze"] = bool(flags.get("fx_licence_squeeze", False))
    m["licence"] = [float(x) for x in out["fx_licence"]]
    m["lic"] = float(np.mean(m["licence"]))
    m["rs_halt_flags"] = dict(flags)
    # The 13 sectors.
    nom = np.asarray(out["sector_output_nom"], float)
    real = np.asarray(out["sector_output_real"], float)
    if nom.sum() > 0.0:
        sec.output[...] = nom * float(out["nominal_gdp"]) / nom.sum()
    sec.price[...] = np.asarray(out["sector_price"], float)
    sec.util[...] = np.asarray(out["sector_util"], float)
    q0 = np.asarray(st.sc.setdefault("rs_real0", [float(x) for x in real]), float)
    emp0 = np.asarray(st.sc.setdefault("rs_emp0", [float(x) for x in sec.employment]), float)
    # ASSUMPTION: employment by sector moves with the sector's real output against the first mode-2 month (the engine reports
    # employment by skill group, not by sector).
    sec.employment[...] = emp0 * np.where(q0 > 0.0, real / np.maximum(q0, 1e-12), 1.0)
    # Real output in v3's units: v3's cutover output times the Rust index on the first mode-2 month (politics' growth, the plan's index).
    m["q"] = np.asarray(cal["q0"], float) * np.where(q0 > 0.0, real / np.maximum(q0, 1e-12), 1.0)
    h["q"] = m["q"]
    # politics_core's v3 signal is overridden by the Rust cells' (econ_rs_cells); its v3 inputs are neutral.
    m["seasf"] = 1.0
    m["Pc"] = np.ones(np.asarray(cal["w0"]).shape[-1]) if "w0" in cal else 1.0
    # The cells.
    w = np.asarray(to_engine_cells(st.cells.persons), float).reshape(5, 3, 5, 6)
    ww = np.maximum(w[2] + w[3], 1e-12)

    def level(k):                                                                  # per-person levels: Malabar person-weighted
        v = np.asarray(out[k], float).reshape(5, 3, 5, 6)
        x = np.zeros_like(v)
        x[0], x[1], x[3] = v[0], v[1], v[4]
        x[2] = (v[2] * w[2] + v[3] * w[3]) / ww
        return x
    rs_cells = {"dsol": level("cell_dsol"), "sol": level("cell_sol"), "p_eff": level("cell_p_eff"), "deprived": level("cell_deprived")}
    m["econ_rs_cells"] = rs_cells
    st.cells.cons[...] = to_v3_cells(out["cell_consumption"])
    sav = to_v3_cells(out["cell_saving"])
    st.cells.income[...] = st.cells.cons + sav
    st.cells.deposits[...] = to_v3_cells(eng.cell_wealth())
    m["pov_cell"] = rs_cells["deprived"]
    m["P_floor"] = np.zeros_like(rs_cells["deprived"])
    m["C_total"] = float(np.sum(out["cell_consumption"]))
    # The Treasury, the BoP and money.
    led = [list(map(float, row)) for row in eng.ledger()]
    st.sc["econ_rs_ledger"] = led
    m["econ_rs_fiscal"] = {"revenue": float(out["fiscal_revenue"]), "expenditure": float(out["fiscal_expenditure"]),
                           "balance": float(out["fiscal_balance"]), "public_debt": float(out["public_debt"])}
    fy = h.setdefault("fy_rs", [])
    fy.append((float(out["fiscal_revenue"]), float(out["fiscal_expenditure"])))
    del fy[:-12]
    m["revenue"] = float(out["fiscal_revenue"])
    m["gov_need"] = max(0.0, -float(out["fiscal_balance"]))
    m["gov_deficit"] = -float(out["fiscal_balance"])
    if out.get("division_output_nom"):                                             # A36 (D-259, V3-400): the economy by place, reporting only
        m["rs_division_output"] = {"names": list(out["division_names"]), "output_nom": [float(x) for x in out["division_output_nom"]],
                                   "employment": [float(x) for x in out["division_employment"]],
                                   "taluk_output_nom": [float(x) for x in out["taluk_output_nom"]], "taluk_employment": [float(x) for x in out["taluk_employment"]]}
    if out.get("local_bodies"):                                                    # A1 (D-273): own revenue, grants, loans, debt service, spending, carved; cash, debt, arrears
        m["rs_local_bodies"] = [float(x) for x in out["local_bodies"]]
    m["bank_rate_rs"] = float(out["bank_rate"])
    m["bank_rate"] = m["bank_rate_rs"]
    if "econ_rs.rate_v3_base" in sim.levers.t and float(sim.L("econ_rs.rate_v3_base")) > 0.0:     # A24 (D-258, V3-399): the decided figure, on v3's base
        m["bank_rate"] -= float(_catalogue(sim, eng)["lever_defaults"]["rbk.bank_rate"]) - float(sim.levers.at("rbk.bank_rate", sim.cut))
    m["bank_capital"] = float(sum(b.get("equity", 0.0) for b in out.get("banks", [])))
    m["X_s"] = np.asarray(out["sector_output_nom"], float) * 0.0 + float(out["export_value"]) / 13.0
    rep = "econ_rs.report.on" in sim.levers.t and float(sim.L("econ_rs.report.on")) > 0.0     # V3-290: the 1962 reporting gaps filled
    # V3-291 (R3): v3's import bill counts the turnkey machinery that construction projects pay abroad (D-88), as the parity block does.
    m["imports_total"] = float(out["import_value"]) + (float(out.get("construction_fx", 0.0)) if rep else 0.0)
    m["I_hh"] = float(out["investment"])
    m["I_real"] = m["I_hh"] / max(cpi_rel, 1e-9)
    # The Plan in v3's units (education reads it against Plan0): v3's cutover Plan times the Rust Plan against its first mode-2 month.
    plan0 = float(st.sc.setdefault("rs_plan0", max(float(out["plan_purchases"]), 1e-9)))
    m["Plan"] = float(cal["Plan0"]) * float(out["plan_purchases"]) / plan0
    m["L_s"] = np.array(sec.employment, copy=True)
    m["out"] = np.array(sec.output, copy=True)
    # ASSUMPTION: real demand by sector (health's rice and food per head) moves with real output.
    m["D_real"] = np.array(m["q"], copy=True)
    # V3-385 (health.food_rs): what households eat, for the health core's nutrition index: (rice, other food) in real terms from the needs'
    # spending deflated by their goods' prices (the ration is read separately, through ration_frac).
    m["food_real"] = _food_real(out, _catalogue(sim, eng))
    m["bop_dR"] = 0.0
    m["Pg"] = np.asarray(out["sector_price"], float)
    m["assess"] = {"total": float(out["fiscal_revenue"])}
    m["tax_ind_cash"] = 0.0
    m["ration_sales"] = m["ration_subsidy"] = 0.0
    m["credit"] = None
    if rep:
        _report(sim, eng, out)
    m["income_sources"] = np.array([float(out["hh_wage_income"]), float(out["public_wage_bill"]), float(out["hh_property_income"]),
                                    float(np.sum(m["econ_rs_input_remit"])), 0.0, 0.0])
    m["econ_rs_out"] = {k: out[k] for k in ("ledger_max_row_err", "hh_reconciliation_err", "cum_hh_rounding_adj", "hh_class_recon_err", "monetised_this_month")}
    m["econ_rs_inv_min"] = float(min(out.get("good_supply") or [0.0]))
    m["econ_rs_recipe_output"] = [float(x) for x in out["recipe_output"]]
    rec["parity"] = {"rs": {"gdp": m["gdp"], "cpi_rel": cpi_rel, "unemp": m["unemp_rate"], "cover": m["cover"], "poverty": m["poverty"]}}
    m["econ_rs_rec"] = rec


def _fsc(sim, out) -> None:
    """1962 builds R1 (V3-292): the Food Security Corporation's month into `m["fsc"]` and the indicator extras `m["ind_extra"]`. The
    Treasury's ration subsidy line is the grant it pays the Corporation (0 by default); the loss the Corporation carries is `fsc_loss`.
    A halt when its debt passes `fsc.debt_ceiling_lakh`."""
    m = sim.m
    f = {k: float(out[k]) for k in ("fsc_cash", "fsc_debt", "fsc_result", "fsc_interest", "fsc_borrowed", "fsc_repaid", "fsc_grant", "fsc_takeover", "fsc_net_worth")}
    f["fsc_loss"] = m["ration_subsidy"]                                            # cost less sales, before this function turns it into the Treasury's line
    m["fsc"] = f
    m["ration_subsidy"] = f["fsc_grant"]
    ent = float(out["ration_entitled"])
    m["ind_extra"] = {**{k: v for k, v in f.items()}, "ration_sales_lakh": m["ration_sales"], "ration_cost_lakh": m["ration_cost"],
                      "ration_procurement_lakh": float(out["gov_procurement"]), "ration_stock_months": float(out["ration_stock"]) / ent if ent > 1e-12 else None}
    ceil = float(sim.L("fsc.debt_ceiling_lakh")) if "fsc.debt_ceiling_lakh" in sim.levers.t else 0.0
    if ceil > 0.0 and f["fsc_debt"] > ceil:
        m.setdefault("halts", []).append(("fsc_debt", f"the Food Security Corporation's debt Rs {f['fsc_debt']:,.0f} lakh is over its ceiling Rs {ceil:,.0f} lakh "
                                          f"(Treasury grant, debt takeover or a dearer ration price are the Government's answers)"))


def _report(sim, eng, out) -> None:
    """V3-290 (R2): the mode-2 reporting gaps. The Rust month's own figures in v3's names (m keys that stayed 0 or None in 9B):
    the ration (sales = the issue payments; cost = the units issued at the good's market price; subsidy = cost less sales, signed as in
    v3; procurement = the Treasury's cash purchases; stock cover in months), indirect tax cash (sales tax, abkari excise, tariff and the
    export duties), bank credit to firms, and the year-annual outputs the Rust month can own (trailing-12-month real growth (from month 24), between-cell Gini,
    rice tonnes, remittances, the current account). `m["annual_rs"]` holds the second group; a column with no owner is not written."""
    m, st, h = sim.m, sim.state, sim.state.hist
    m["revenue_lines"] = {k[4:]: float(out[k]) for k in ("rev_hh_tax", "rev_sales_tax", "rev_ration", "rev_tariff", "rev_corp_tax", "rev_soe_dividends", "rev_excise", "rev_resid")}
    m["ration_sales"] = float(out["rev_ration"])
    m["ration_cost"] = float(out["ration_cost"])
    m["ration_subsidy"] = m["ration_cost"] - m["ration_sales"]
    m["proc"], m["M_gov"] = float(out["gov_procurement"]), float(out["gov_inkind_paid"])
    paddy = _catalogue(sim, eng)["goods"].index("paddy_rice") if "paddy_rice" in _catalogue(sim, eng)["goods"] else None
    if paddy is not None:
        h["rs_ration_cost_rel"] = float(out["good_prices"][paddy]) / 1.0                # the ration good's base price is 1 (kerala_full goods.toml)
    ent = float(out["ration_entitled"])
    m["ration_stock_months"] = float(out["ration_stock"]) / ent if ent > 1e-12 else None
    if "fsc.on" in sim.levers.t and float(sim.L("fsc.on")) > 0.0:
        _fsc(sim, out)
    m["tax_ind_cash"] = float(out["rev_sales_tax"] + out["rev_excise"] + out.get("rev_resid", 0.0) + out["rev_tariff"] + out["export_duty_revenue"] + out["slide_duty_revenue"])
    banks = out.get("banks") or []
    loans = float(sum(b.get("loans", 0.0) for b in banks))
    m["credit"] = {"loans": loans, "new_wc": float(sum(b.get("new_wc", 0.0) for b in banks)), "new_term": float(sum(b.get("new_term", 0.0) for b in banks)),
                   "room": float(sum(b.get("credit_room", 0.0) for b in banks)), "wc_rate": float(np.mean([b.get("wc_rate", 0.0) for b in banks])) if banks else None,
                   "npl": float(np.mean([b.get("npl_ratio", 0.0) for b in banks])) if banks else None, "source": "rust"}
    ring = h.setdefault("rs_real_ring", [])
    ring.append(float(out["real_gdp"])); del ring[:-24]
    base = float(st.sc.setdefault("rs_real_gdp0", float(out["real_gdp"])))
    pers = np.asarray(st.cells.persons, float)
    pc = np.asarray(st.cells.cons, float)[pers > 0] / pers[pers > 0]
    wts = pers[pers > 0]
    o = np.argsort(pc)
    cw, cx = np.cumsum(wts[o]) / wts.sum(), np.cumsum(wts[o] * pc[o]) / max(float((wts * pc).sum()), 1e-12)
    gini = float(1.0 - np.sum((cw - np.concatenate(([0.0], cw[:-1]))) * (cx + np.concatenate(([0.0], cx[:-1])))))
    cat = _catalogue(sim, eng)
    paddy = cat["goods"].index("paddy_rice") if "paddy_rice" in cat["goods"] else None
    rice = float(sum(q for q, g in zip(out["recipe_output"], cat["recipe_output_good"]) if g == paddy)) * 100.0 if paddy is not None else None
    remit = float(np.sum(m["econ_rs_input_remit"]))
    m["annual_rs"] = {"real_gdp": float(out["real_gdp"]), "real_gdp_index": float(out["real_gdp"]) / max(base, 1e-12),
                      "real_growth_12m": float(sum(ring[-12:]) / sum(ring[:12]) - 1.0) if len(ring) == 24 else None,
                      "gini_between_cells": gini, "rice_tonnes": rice, "remittances_lakh": remit,
                      "rice_milled_t": None if rice is None else rice * float(sim.L("econ_rs.milling_ratio")) if "econ_rs.milling_ratio" in sim.levers.t else None,
                      "current_account_lakh": float(out["export_value"]) - m["imports_total"] + remit + float(out["ext_aid_grant"]) - float(out["ext_interest"])}


def checks(sim) -> dict:
    """Mode 2: the month's invariants are the Rust engine's (its 7x10 ledger, HH-3 and the HH-3 rounding put back)."""
    o = sim.m["econ_rs_out"]
    m = sim.m
    neg = any(not np.isfinite(v) for v in (m["gdp"], m["cpi"], m["cover"], m["unemp_rate"], m["poverty"]))
    return {"RS-ledger": float(o["ledger_max_row_err"]), "RS-HH-3": float(o["hh_reconciliation_err"]),
            "RS-rounding": float(o["cum_hh_rounding_adj"]), "RS-class": float(o["hh_class_recon_err"]),
            "negative": bool(neg or m["econ_rs_inv_min"] < 0.0)}


def record_mobility2(sim) -> None:
    """Mode 2, end of month: the January mobility's bookkeeping (households.record_mobility) on the Rust month: sector employment, the
    degree-level outturn and the cells in deprivation (Rust cell_deprived above one half counts as a month below the floor)."""
    if float(sim.L("hh.mobility.on")) <= 0.0:
        return
    h, m, s = sim.state.hist, sim.m, sim.state
    w = np.asarray(sim.L("hh.mobility.worker_sectors"), float)
    wc = np.asarray(sim.L("hh.mobility.white_sectors"), float)
    e = np.asarray(s.sec.employment, float)
    h.setdefault("mob_emp", []).append((float(e @ w), float(e @ wc)))
    gr = (m.get("education") or {}).get("grads") or {}
    h.setdefault("mob_grad", []).append(float(gr.get("q2", 0.0) + gr.get("q3", 0.0) + gr.get("q4", 0.0)))
    short = (m["econ_rs_cells"]["deprived"] > 0.5) & (s.cells.persons > 0)
    um = h.get("mob_unmet")
    h["mob_unmet"] = short.astype(float) if um is None else um + short
