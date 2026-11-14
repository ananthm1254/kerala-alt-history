"""World-driver library (sim/BUILD-PLAN.md P2-3): one loader for every exogenous series. Real by default (the CSVs
named in sim/params/drivers.yaml), approved canon anchors to canon_end (A-DR1), gaps by A-DR2, the WPI base change by
A-DR3, alternate-world changes only through sim/params/driver_overrides.yaml (each use logged)."""
from __future__ import annotations

import functools
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

from .. import paths, yamlcache


def config(path: Path | None = None) -> dict:
    """drivers.yaml (default paths.SIM / "params" / "drivers.yaml")."""
    p = Path(path) if path is not None else paths.SIM / "params" / "drivers.yaml"
    return yamlcache.load(p) or {}


def overrides(path: Path | None = None) -> list[dict]:
    """driver_overrides.yaml -> its "overrides" list."""
    p = Path(path) if path is not None else paths.SIM / "params" / "driver_overrides.yaml"
    if not p.is_file():
        return []
    data = yamlcache.load(p) or {}
    return data.get("overrides", [])


def _classify_period(period: str, note: str) -> str:
    p = str(period).strip()
    if len(p) == 4 and p.isdigit():
        return "year"
    if len(p) == 7 and "-" in p:
        val = int(p[5:])
        num_kind = "fiscal" if val > 12 else "month"
        note_lower = str(note).lower() if pd.notna(note) else ""
        note_kind = None
        if "fiscal year" in note_lower:
            note_kind = "fiscal"
        elif "month" in note_lower:
            note_kind = "month"
        if note_kind is not None and note_kind != num_kind:
            raise ValueError(f"Note ({note_kind}) and period ({num_kind}) disagree for {p}: {note}")
        return num_kind
    raise ValueError(f"Unknown period format: {p}")


def extension_from(cfg: dict | None = None) -> str:
    """A-DR6 (T-0126, 2026-11-14): the first month that reads the `extension` files (the 1960-1980 series). Earlier
    months read only `files`, so approved and accepted months are unchanged (new pepper rows in the old unit would
    otherwise move its interpolation back to 1954). "9999-12" when there is no extension."""
    cfg = config() if cfg is None else cfg
    ext = cfg.get("extension") or {}
    return str(ext.get("from", "9999-12"))


def table(ext: bool = False) -> pd.DataFrame:
    """All rows of the configured files (`ext`: also the `extension` files), concatenated (paths relative to
    paths.SIM; read with encoding="utf-8"), with a column `kind`: "month" | "year" | "fiscal". Cached per file list."""
    cfg = config()
    files = list(cfg.get("files", []))
    if ext:
        files += list((cfg.get("extension") or {}).get("files", []))
    return _table(tuple(files))


def _cache_clear() -> None:
    _table.cache_clear()


table.cache_clear = _cache_clear     # callers and tests used table.cache_clear() when table was the cached function


@functools.lru_cache(maxsize=4)
def _table(files: tuple) -> pd.DataFrame:
    dfs = []
    for f in files:
        f_path = paths.SIM / f
        df = pd.read_csv(f_path, encoding="utf-8")
        dfs.append(df)
    if not dfs:
        return pd.DataFrame()
    full = pd.concat(dfs, ignore_index=True)
    full["kind"] = [_classify_period(r["period"], r.get("note", "")) for _, r in full.iterrows()]
    return full


_POINTS: dict[tuple, dict[str, float]] = {}
_POINTS_TBL: list = [None]


def points(series: str, unit: str, market: str | None = None, ext: bool = False) -> dict[str, float]:
    """Cached `_points` (2026-11-02 profiling): built once per series for the table in use, rebuilt if the table is reloaded; callers get a copy.
    `ext`: read the extension files too (A-DR6)."""
    base, full = table(), table(True)
    if _POINTS_TBL[0] is not base or (len(_POINTS_TBL) > 1 and _POINTS_TBL[1] is not full):
        _POINTS.clear()
        _POINTS_TBL[:] = [base, full]
    key = (series, unit, market, bool(ext))
    if key not in _POINTS:
        _POINTS[key] = _points(full if ext else base, series, unit, market)
    return dict(_POINTS[key])


def _period_value(series: str, unit: str, period: str, market: str | None = None, ext: bool = True) -> float:
    tbl = table(ext)
    sub = tbl[(tbl["series"] == series) & (tbl["unit"] == unit) & (tbl["period"].astype(str) == str(period))]
    if market is not None:
        sub = sub[sub["market"] == market]
    if sub.empty:
        raise ValueError(f"No overlap row for {series} '{unit}' at {period}")
    return float(sub["value"].iloc[0])


def chained_points(series: str, base_unit: str, chain: list[dict], market: str | None = None,
                   ext: bool = True) -> dict[str, float]:
    """A-DR3 generalised (A-DR6, T-0126): the base unit's points, then each later unit's points at labels not already
    covered, times the cumulative ratio (previous unit / this unit) at the link's `overlap` period, a row present in
    both units. Earlier units keep precedence, so nothing before a new unit's first point moves."""
    out = points(series, base_unit, market, ext)
    prev, factor = base_unit, 1.0
    for link in chain or []:
        unit, ov = link["unit"], str(link["overlap"])
        factor *= _period_value(series, prev, ov, market, ext) / _period_value(series, unit, ov, market, ext)
        for k, v in points(series, unit, market, ext).items():
            if k not in out:
                out[k] = v * factor
        prev = unit
    return dict(sorted(out.items()))


def _points(tbl: pd.DataFrame, series: str, unit: str, market: str | None = None) -> dict[str, float]:
    """The series' observations as {"YYYY-MM": value}, sorted by label. Rows filtered by series and unit (and market
    when given). Monthly rows at their label; "year" rows at f"{YYYY}-07" and "fiscal" rows at f"{YYYY}-10" (YYYY = the
    first year) **unless a monthly row exists at that label** (A-DR2). Raise ValueError if the filter matches no rows,
    or if two rows land on one label with different values."""
    sub = tbl[(tbl["series"] == series) & (tbl["unit"] == unit)]
    if market is not None:
        sub = sub[sub["market"] == market]
    if sub.empty:
        raise ValueError(f"No rows found for series='{series}', unit='{unit}', market='{market}'")

    m_pts: dict[str, float] = {}
    for _, r in sub[sub["kind"] == "month"].iterrows():
        lbl = str(r["period"])
        val = float(r["value"])
        if lbl in m_pts and m_pts[lbl] != val:
            raise ValueError(f"Conflicting values for monthly label '{lbl}': {m_pts[lbl]} vs {val}")
        m_pts[lbl] = val

    nm_pts: dict[str, float] = {}
    for _, r in sub[sub["kind"].isin(["year", "fiscal"])].iterrows():
        y = str(r["period"])[:4]
        lbl = f"{y}-07" if r["kind"] == "year" else f"{y}-10"
        if lbl in m_pts:
            continue
        val = float(r["value"])
        if lbl in nm_pts and nm_pts[lbl] != val:
            raise ValueError(f"Conflicting values for label '{lbl}': {nm_pts[lbl]} vs {val}")
        nm_pts[lbl] = val

    all_pts = {**m_pts, **nm_pts}
    return dict(sorted(all_pts.items()))


def interp(pts: dict[str, float], label: str) -> float:
    """np.interp over the month index (y * 12 + m - 1) of the sorted labels; flat beyond the ends (same as
    economy_m.wpi_india)."""
    if not pts:
        raise ValueError("pts dictionary cannot be empty for interp")
    t = lambda p: int(p[:4]) * 12 + int(p[5:]) - 1
    target = t(label)
    xs = sorted(pts.keys(), key=t)
    x_indices = [t(k) for k in xs]
    y_vals = [pts[k] for k in xs]
    return float(np.interp(target, x_indices, y_vals))


def rebase_ratio(cfg: dict | None = None) -> float:
    """The A-DR3 ratio used in wpi_anchors (for tests and the log)."""
    if cfg is None:
        cfg = config()
    w_cfg = cfg["wpi_india"]
    overlap = w_cfg["overlap"]
    tbl = table()
    r_base = tbl[(tbl["series"] == w_cfg["series"]) & (tbl["unit"] == w_cfg["unit"]) & (tbl["period"] == overlap)]
    r_rebased = tbl[(tbl["series"] == w_cfg["series"]) & (tbl["unit"] == w_cfg["rebased_unit"]) & (tbl["period"] == overlap)]
    if r_base.empty or r_rebased.empty:
        raise ValueError(f"Missing overlap rows for overlap='{overlap}'")
    return float(r_base["value"].iloc[0]) / float(r_rebased["value"].iloc[0])


def wpi_anchors(cfg: dict | None = None) -> dict[str, float]:
    """The anchors for economy_m.WPI_ANCHORS:
    1. every anchor in sim/params/wpi_anchors.yaml whose label <= canon_end, unchanged (A-DR1);
    2. points(india_wpi, "index 1939=100") with label > canon_end;
    3. points(india_wpi, "index 1952-53=100") with label > canon_end at labels not already in 2, times
       ratio = (1939-based 1956-57 fiscal value) / (1952-53-based 1956-57 fiscal value), read from the rows (A-DR3).
    Return a dict sorted by label."""
    if cfg is None:
        cfg = config()
    canon_end = cfg.get("canon_end", "1949-12")
    w_cfg = cfg["wpi_india"]

    p_anchors = paths.SIM / "params" / "wpi_anchors.yaml"
    canon_raw = yaml.safe_load(p_anchors.read_text(encoding="utf-8")) or {}
    canon_pts = {k: float(v) for k, v in canon_raw.items() if k <= canon_end}

    # A-DR3, and A-DR6 (T-0126): the later bases (1961-62=100, 1970-71=100) chained at their overlap fiscal years
    chain = [{"unit": w_cfg["rebased_unit"], "overlap": w_cfg["overlap"]}] + list(w_cfg.get("chain", []))
    pts = chained_points(w_cfg["series"], w_cfg["unit"], chain, ext=True)
    combined = {**canon_pts, **{k: v for k, v in pts.items() if k > canon_end}}
    return dict(sorted(combined.items()))


def inr_usd(label: str, cfg: dict | None = None) -> float:
    """Step series: the value of the row with the latest period <= label, where a "year" row YYYY counts as
    f"{YYYY}-01"; before the first row, the first row's value."""
    if cfg is None:
        cfg = config()
    i_cfg = cfg["inr_usd"]
    tbl = table(True)            # A-DR6: the extension's rows start 1960-04, after the last base row
    sub = tbl[(tbl["series"] == i_cfg["series"]) & (tbl["unit"] == i_cfg["unit"])]
    if sub.empty:
        raise ValueError(f"No rows found for inr_usd: series='{i_cfg['series']}', unit='{i_cfg['unit']}'")

    row_pts: list[tuple[str, float]] = []
    for _, r in sub.iterrows():
        p_str = str(r["period"]).strip()
        lbl = f"{p_str[:4]}-01" if r["kind"] == "year" else p_str
        row_pts.append((lbl, float(r["value"])))

    row_pts.sort(key=lambda x: x[0])
    if label < row_pts[0][0]:
        return row_pts[0][1]

    latest_val = row_pts[0][1]
    for r_lbl, val in row_pts:
        if r_lbl <= label:
            latest_val = val
        else:
            break
    return latest_val


def price(name: str, label: str, cfg: dict | None = None, ovr: list | None = None) -> tuple[float, list[str]]:
    """interp(points(...the `prices` entry...), label) times every override for `name` covering label.
    Returns (value, [override ids applied])."""
    if cfg is None:
        cfg = config()
    if ovr is None:
        ovr = overrides()

    p_info = cfg["prices"][name]
    val = _spliced(p_info, label, label >= extension_from(cfg))

    applied: list[str] = []
    for o in ovr:
        if o.get("name") == name and str(o.get("from", "")) <= label <= str(o.get("to", "")):
            val *= float(o["factor"])
            applied.append(str(o["id"]))

    return float(val), applied


def _spliced(p_info: dict, label: str, ext: bool) -> float:
    """A-DR5 (2026-11-01): from a splice's `from`, the price follows another unit/market of the series, ratio-linked at
    the month before `from`, so the level is continuous and the months before `from` are untouched. A-DR6 (T-0126):
    `splice` may be a list, applied in order (each linked to the chain before it); `ext` reads the extension files."""
    sps = p_info.get("splice") or []
    sps = [sps] if isinstance(sps, dict) else list(sps)
    base = points(p_info["series"], p_info["unit"], p_info.get("market"), ext)

    def value(lbl: str, n: int) -> float:
        val = interp(base, lbl)
        for k, sp in enumerate(sps[:n]):
            if lbl >= str(sp["from"]):
                new_pts = points(sp.get("series", p_info["series"]), sp["unit"], sp.get("market", p_info.get("market")), ext)
                y, m = int(str(sp["from"])[:4]), int(str(sp["from"])[5:7])
                anchor = f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"
                val = value(anchor, k) / interp(new_pts, anchor) * interp(new_pts, lbl)
        return val

    return value(label, len(sps))


def month(label: str, cfg: dict | None = None, ovr: list | None = None) -> dict:
    """{"label", "wpi_india": interp(wpi_anchors(), label) x overrides, "inr_usd": inr_usd(label) x overrides,
        "prices": {name: value for every `prices` entry}, "units": {name: unit}, "overrides": [ids applied]}."""
    if cfg is None:
        cfg = config()
    if ovr is None:
        ovr = overrides()

    applied_ids: list[str] = []

    # wpi_india
    w_val = interp(wpi_anchors(cfg), label)
    for o in ovr:
        if o.get("name") == "wpi_india" and str(o.get("from", "")) <= label <= str(o.get("to", "")):
            w_val *= float(o["factor"])
            applied_ids.append(str(o["id"]))

    # inr_usd
    r_val = inr_usd(label, cfg)
    for o in ovr:
        if o.get("name") == "inr_usd" and str(o.get("from", "")) <= label <= str(o.get("to", "")):
            r_val *= float(o["factor"])
            applied_ids.append(str(o["id"]))

    # prices
    prices_res: dict[str, float] = {}
    units_res: dict[str, str] = {}
    for p_name in cfg.get("prices", {}):
        pval, p_applied = price(p_name, label, cfg, ovr)
        prices_res[p_name] = pval
        units_res[p_name] = cfg["prices"][p_name]["unit"]
        applied_ids.extend(p_applied)

    unique_overrides = list(dict.fromkeys(applied_ids))

    return {
        "label": label,
        "wpi_india": float(w_val),
        "inr_usd": float(r_val),
        "prices": prices_res,
        "units": units_res,
        "overrides": unique_overrides,
    }
