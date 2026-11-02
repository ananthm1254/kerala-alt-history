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


@functools.lru_cache(maxsize=1)
def table() -> pd.DataFrame:
    """All rows of the configured files, concatenated (paths relative to paths.SIM; read with encoding="utf-8").
    Add a column `kind`: "month" | "year" | "fiscal" (rule in Facts). Cache it (functools.lru_cache)."""
    cfg = config()
    files = cfg.get("files", [])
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


def points(series: str, unit: str, market: str | None = None) -> dict[str, float]:
    """Cached `_points` (2026-11-02 profiling): built once per series for the table in use, rebuilt if the table is reloaded; callers get a copy."""
    tbl = table()
    if tbl is not _POINTS_TBL[0]:
        _POINTS.clear()
        _POINTS_TBL[0] = tbl
    key = (series, unit, market)
    if key not in _POINTS:
        _POINTS[key] = _points(tbl, series, unit, market)
    return dict(_POINTS[key])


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

    pts_39 = points(w_cfg["series"], w_cfg["unit"])
    pts_39_post = {k: v for k, v in pts_39.items() if k > canon_end}

    ratio = rebase_ratio(cfg)
    pts_52 = points(w_cfg["series"], w_cfg["rebased_unit"])
    pts_52_post = {
        k: v * ratio
        for k, v in pts_52.items()
        if k > canon_end and k not in pts_39_post
    }

    combined = {**canon_pts, **pts_39_post, **pts_52_post}
    return dict(sorted(combined.items()))


def inr_usd(label: str, cfg: dict | None = None) -> float:
    """Step series: the value of the row with the latest period <= label, where a "year" row YYYY counts as
    f"{YYYY}-01"; before the first row, the first row's value."""
    if cfg is None:
        cfg = config()
    i_cfg = cfg["inr_usd"]
    tbl = table()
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
    pts = points(p_info["series"], p_info["unit"], p_info.get("market"))
    val = interp(pts, label)
    sp = p_info.get("splice")
    if sp and label >= str(sp["from"]):
        # A-DR5 (2026-11-01): from `from`, the price follows another unit/market of the series, ratio-linked at the month
        # before `from`, so the level is continuous and the months before `from` are untouched
        new_pts = points(sp.get("series", p_info["series"]), sp["unit"], sp.get("market", p_info.get("market")))
        y, m = int(str(sp["from"])[:4]), int(str(sp["from"])[5:7])
        anchor = f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"
        val = interp(pts, anchor) / interp(new_pts, anchor) * interp(new_pts, label)

    applied: list[str] = []
    for o in ovr:
        if o.get("name") == name and str(o.get("from", "")) <= label <= str(o.get("to", "")):
            val *= float(o["factor"])
            applied.append(str(o["id"]))

    return float(val), applied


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
