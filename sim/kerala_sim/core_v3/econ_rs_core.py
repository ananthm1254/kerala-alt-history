"""The switch for the Rust engine `kerala_econ` (V3-285, V3-287; rust/kerala_econ/README.md). Lever `econ_rs.mode`, default 0.

Mode 0 (off, the default): nothing here runs and `kerala_econ` is never imported, so the legacy core v3 needs no Rust toolchain.
Mode 1 (shadow): v3 stays the engine of record. After the month the Rust engine ticks once on the full catalogue at Core v3's real 1961-12
  cutover (rust/kerala_econ/config/kerala_full, exported by tools/export_econ_rs_cutover.py), on v3's inputs: persons by cell (demography),
  the rain ratio, hartal days lost by sector, the public wage bill and remittances. Its headlines and a parity block (v3 against Rust) go in
  the month record under "econ_rs". Nothing flows back.
Mode 2 (live_econ): the Rust engine ticks right after v3's economic cores and becomes of record for the economy the rest of v3 reads: the
  month's cpi (v3's index level times Rust's), cover, unemp_rate, unemp_ed, gdp and poverty, the devaluation halt, the 13 sectors' output and
  price and the cells' consumption in V3State, and its 7x10 ledger in sc["econ_rs_ledger"]. v3's economic cores keep running as the month's
  scaffolding on their own copy of the sector and cell figures (restored before they run), and v3's money ledger keeps its books.
The deprecated `econ_rs.on` 1 acts as mode 1.

The Rust state is kept as snapshot bytes on the Sim (`econ_rs_blob`), so a pickled year run resumes with it; the live engine object is a
cache that is not pickled. Directives for the Rust engine (an Act's SpawnCompany, UnlockPath, ...) can be queued in sim.econ_rs_directives."""
from __future__ import annotations

from pathlib import Path

import numpy as np

CONFIG = Path(__file__).resolve().parents[3] / "rust" / "kerala_econ" / "config" / "kerala_full"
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


def _engine(sim):
    cache = getattr(sim, "_econ_rs_cache", None)
    if cache is None:
        cache = sim._econ_rs_cache = _Cache()
    if cache.eng is None:
        kerala_econ = _module()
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
    queued = list(getattr(sim, "econ_rs_directives", None) or [])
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


def restore_v3_scaffold(sim) -> None:
    """Mode 2, start of the month: v3's economic cores run on their own copy of the sector and cell figures."""
    keep = sim.state.sc.get("v3_scaffold")
    if keep is None:
        return
    for name, v in keep["sec"].items():
        getattr(sim.state.sec, name)[...] = v
    sim.state.cells.cons[...] = keep["cons"]


def live(sim) -> None:
    """Mode 2, after v3's economic cores: the Rust month becomes of record for what the rest of v3 reads."""
    st, m = sim.state, sim.m
    sec = st.sec
    st.sc["v3_scaffold"] = {"sec": {n: np.array(getattr(sec, n), copy=True) for n in ("output", "price")},
                            "cons": np.array(st.cells.cons, copy=True)}
    v3 = {"gdp": float(m["gdp"]), "cpi_rel": float(m["cpi"]) / float(st.sc["cpi0"]), "unemp": float(m["unemp_rate"]), "cover": float(m["cover"]),
          "poverty": float(m["poverty"])}
    m["v3_econ"] = dict(v3, halt=m.get("halt"))
    out = _tick(sim)
    rec = {k: out[k] for k in HEADLINES}
    rec["halt_flags"] = dict(out["halt_flags"])
    m["cpi"] = float(st.sc["cpi0"]) * float(out["cpi"])
    m["cover"] = float(out["reserve_cover_months"])
    m["unemp_rate"] = float(out["unemp_total"])
    m["unemp_ed"] = float(out["unemp_ed"])
    m["gdp"] = float(out["nominal_gdp"])
    m["poverty"] = float(out["poverty_headcount"])
    m["halt"] = "devaluation" if out["halt_flags"]["fx_cover_crisis"] else None
    # Milestone 7.5 (D-118): the Rust licence squeeze, a halt of its own in year.detect_halts.
    m["licence_squeeze"] = bool(out["halt_flags"].get("fx_licence_squeeze", False))
    m["licence"] = [float(x) for x in out["fx_licence"]]
    nom = np.asarray(out["sector_output_nom"], float)
    if nom.sum() > 0.0:
        sec.output[...] = nom * float(out["nominal_gdp"]) / nom.sum()
    sec.price[...] = np.asarray(out["sector_price"], float)
    st.cells.cons[...] = to_v3_cells(out["cell_consumption"])
    st.sc["econ_rs_ledger"] = [list(map(float, row)) for row in _engine(sim).ledger()]
    # Milestone 7: the Rust cells' living standard, its month-on-trailing-year change and price level, and the deprived share,
    # for politics_core; the Treasury's month for government_core (v3 shapes; poverty and SoL as levels, not sums).
    rs_cells = {}
    for k_out, k in (("dsol", "cell_dsol"), ("sol", "cell_sol"), ("p_eff", "cell_p_eff"), ("deprived", "cell_deprived")):
        v = np.asarray(out[k], float).reshape(5, 3, 5, 6)
        x = np.zeros_like(v)
        w = np.asarray(to_engine_cells(st.cells.persons), float).reshape(5, 3, 5, 6)
        x[0], x[1], x[3] = v[0], v[1], v[4]
        ww = np.maximum(w[2] + w[3], 1e-12)
        x[2] = (v[2] * w[2] + v[3] * w[3]) / ww                       # South and North Malabar, person-weighted
        x[4] = v[4]
        rs_cells[k_out] = x
    m["econ_rs_cells"] = rs_cells
    m["econ_rs_fiscal"] = {"revenue": float(out["fiscal_revenue"]), "expenditure": float(out["fiscal_expenditure"]),
                           "balance": float(out["fiscal_balance"]), "public_debt": float(out["public_debt"])}
    fy = st.hist.setdefault("fy_rs", [])
    fy.append((float(out["fiscal_revenue"]), float(out["fiscal_expenditure"])))
    del fy[:-12]
    rec["parity"] = {"v3": v3, "rs": {"gdp": m["gdp"], "cpi_rel": float(out["cpi"]), "unemp": m["unemp_rate"], "cover": m["cover"], "poverty": m["poverty"]}}
    m["econ_rs_rec"] = rec
