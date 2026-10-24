from __future__ import annotations

import json
import math
from pathlib import Path
import pandas as pd


def load_run(folder: Path, shadow: str | None = None) -> dict:
    """{"months": dict, "indicators": pd.DataFrame | None}. With shadow=key, months come from
    folder/"shadow"/key/"months.json" and indicators from those records' "indicators" dicts."""
    folder = Path(folder)
    if shadow:
        months_path = folder / "shadow" / shadow / "months.json"
        if months_path.is_file():
            months = json.loads(months_path.read_text(encoding="utf-8"))
        else:
            months = {}
        rows = []
        for label, rec in months.items():
            ind = rec.get("indicators")
            if isinstance(ind, dict) and ind:
                row = dict(ind)
                if "period" not in row:
                    row["period"] = label
                rows.append(row)
        indicators = pd.DataFrame(rows) if rows else None
    else:
        months_path = folder / "months.json"
        if months_path.is_file():
            months = json.loads(months_path.read_text(encoding="utf-8"))
        else:
            months = {}
        csv_path = folder / "indicators.csv"
        if csv_path.is_file():
            indicators = pd.read_csv(csv_path)
        else:
            indicators = None
    return {"months": months, "indicators": indicators}


def event_key(ev: dict, label: str) -> tuple:
    """(y, m, day, section, text) with y, m from the label when missing."""
    parts = label.split("-")[:2]
    label_y = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else 0
    label_m = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0

    y = ev.get("y")
    if y is None:
        y = label_y
    else:
        try:
            y = int(y)
        except (ValueError, TypeError):
            y = label_y

    m = ev.get("m")
    if m is None:
        m = label_m
    else:
        try:
            m = int(m)
        except (ValueError, TypeError):
            m = label_m

    day = ev.get("day")
    section = ev.get("section")
    text = ev.get("text")
    return (y, m, day, section, text)


def diff(a: Path, b: Path, tol: float = 1e-9, shadow: str | None = None) -> dict:
    """Compare run a with run b (b may be read from its shadow folder). Returns
    {"only_a": [labels], "only_b": [labels],
     "indicators": [{"label", "column", "a", "b"}],     # numeric |a-b| > tol, or non-numeric a != b, or present in one only
     "events_added": [{"label", "event"}],              # in b not a, by event_key
     "events_removed": [{"label", "event"}],            # in a not b
     "draws_changed": [{"label", "index", "a", "b"}]}   # by position in the month's draws list: kind, draw or fired differ;
                                                         # a list-length difference is reported as extra positions
    Compare indicators from the months.json records (record["indicators"]), not from the csv."""
    run_a = load_run(a)
    run_b = load_run(b, shadow=shadow)

    months_a = run_a["months"]
    months_b = run_b["months"]

    labels_a = sorted(months_a.keys())
    labels_b = sorted(months_b.keys())

    only_a = [lbl for lbl in labels_a if lbl not in months_b]
    only_b = [lbl for lbl in labels_b if lbl not in months_a]
    common = [lbl for lbl in labels_a if lbl in months_b]

    indicator_diffs = []
    events_added = []
    events_removed = []
    draws_changed = []

    for label in common:
        rec_a = months_a[label]
        rec_b = months_b[label]

        # Indicators
        ind_a = rec_a.get("indicators") or {}
        ind_b = rec_b.get("indicators") or {}
        all_cols = sorted(set(ind_a.keys()) | set(ind_b.keys()))

        for col in all_cols:
            has_a = col in ind_a
            has_b = col in ind_b
            if has_a and not has_b:
                indicator_diffs.append({"label": label, "column": col, "a": ind_a[col], "b": None})
            elif has_b and not has_a:
                indicator_diffs.append({"label": label, "column": col, "a": None, "b": ind_b[col]})
            else:
                va = ind_a[col]
                vb = ind_b[col]
                differs = False
                is_num_a = isinstance(va, (int, float)) and not isinstance(va, bool)
                is_num_b = isinstance(vb, (int, float)) and not isinstance(vb, bool)
                if is_num_a and is_num_b:
                    if math.isnan(va) and math.isnan(vb):
                        differs = False
                    elif math.isnan(va) or math.isnan(vb):
                        differs = True
                    elif abs(va - vb) > tol:
                        differs = True
                else:
                    if va != vb:
                        differs = True
                if differs:
                    indicator_diffs.append({"label": label, "column": col, "a": va, "b": vb})

        # Events
        evs_a = rec_a.get("events") or []
        evs_b = rec_b.get("events") or []
        matched_a = set()
        for ev_b in evs_b:
            kb = event_key(ev_b, label)
            found = False
            for idx, ev_a in enumerate(evs_a):
                if idx not in matched_a and event_key(ev_a, label) == kb:
                    matched_a.add(idx)
                    found = True
                    break
            if not found:
                events_added.append({"label": label, "event": ev_b})
        for idx, ev_a in enumerate(evs_a):
            if idx not in matched_a:
                events_removed.append({"label": label, "event": ev_a})

        # Draws
        dr_a = rec_a.get("draws") or []
        dr_b = rec_b.get("draws") or []
        max_dr = max(len(dr_a), len(dr_b))
        for i in range(max_dr):
            if i >= len(dr_a):
                draws_changed.append({"label": label, "index": i, "a": None, "b": dr_b[i]})
            elif i >= len(dr_b):
                draws_changed.append({"label": label, "index": i, "a": dr_a[i], "b": None})
            else:
                da = dr_a[i]
                db = dr_b[i]
                differs = False
                if da.get("kind") != db.get("kind"):
                    differs = True
                elif da.get("fired") != db.get("fired"):
                    differs = True
                else:
                    val_a = da.get("draw")
                    val_b = db.get("draw")
                    is_n_a = isinstance(val_a, (int, float)) and not isinstance(val_a, bool)
                    is_n_b = isinstance(val_b, (int, float)) and not isinstance(val_b, bool)
                    if is_n_a and is_n_b:
                        if abs(val_a - val_b) > tol:
                            differs = True
                    elif val_a != val_b:
                        differs = True
                if differs:
                    draws_changed.append({"label": label, "index": i, "a": da, "b": db})

    return {
        "only_a": only_a,
        "only_b": only_b,
        "indicators": indicator_diffs,
        "events_added": events_added,
        "events_removed": events_removed,
        "draws_changed": draws_changed,
    }


def _format_draw(dr: dict | None) -> str:
    if dr is None:
        return "None"
    parts = []
    if "kind" in dr:
        parts.append(f"kind={dr['kind']}")
    title = dr.get("title") or dr.get("hazard")
    if title:
        parts.append(f"title='{title}'")
    if "draw" in dr:
        val = dr["draw"]
        parts.append(f"draw={val:.4f}" if isinstance(val, float) else f"draw={val}")
    if "fired" in dr:
        parts.append(f"fired={dr['fired']}")
    return "; ".join(parts) if parts else str(dr)


def report_md(d: dict, a_name: str, b_name: str) -> str:
    """Markdown: a header line with counts, then one section per non-empty list (tables for indicators and draws,
    bullet lists for events with the event text). Empty diff -> the single line 'No differences.'"""
    has_diff = any(
        d.get(k) for k in ("only_a", "only_b", "indicators", "events_added", "events_removed", "draws_changed")
    )
    if not has_diff:
        return "No differences.\n"

    counts = (
        f"{len(d['only_a'])} only-a, {len(d['only_b'])} only-b, "
        f"{len(d['indicators'])} indicators, {len(d['events_added'])} events added, "
        f"{len(d['events_removed'])} removed, {len(d['draws_changed'])} draws"
    )
    lines = [f"# Diff {a_name} -> {b_name}: {counts}", ""]

    if d["only_a"]:
        lines.append(f"## Only in {a_name}")
        for lbl in d["only_a"]:
            lines.append(f"- {lbl}")
        lines.append("")

    if d["only_b"]:
        lines.append(f"## Only in {b_name}")
        for lbl in d["only_b"]:
            lines.append(f"- {lbl}")
        lines.append("")

    if d["indicators"]:
        lines.append("## Indicators")
        lines.append(f"| Month | Column | {a_name} | {b_name} |")
        lines.append("|---|---|---|---|")
        for item in d["indicators"]:
            va = item["a"]
            vb = item["b"]
            lines.append(f"| {item['label']} | {item['column']} | {va} | {vb} |")
        lines.append("")

    if d["events_added"]:
        lines.append("## Events Added")
        for item in d["events_added"]:
            text = item["event"].get("text", "")
            lines.append(f"- [{item['label']}] {text}")
        lines.append("")

    if d["events_removed"]:
        lines.append("## Events Removed")
        for item in d["events_removed"]:
            text = item["event"].get("text", "")
            lines.append(f"- [{item['label']}] {text}")
        lines.append("")

    if d["draws_changed"]:
        lines.append("## Draws Changed")
        lines.append(f"| Month | Index | {a_name} | {b_name} |")
        lines.append("|---|---|---|---|")
        for item in d["draws_changed"]:
            sa = _format_draw(item["a"])
            sb = _format_draw(item["b"])
            lines.append(f"| {item['label']} | {item['index']} | {sa} | {sb} |")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
