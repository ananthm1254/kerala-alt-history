from __future__ import annotations

import json
from pathlib import Path
import yaml

from .. import paths


def load_rules(path: Path | None = None) -> list[dict]:
    if path is None:
        path = paths.SIM / "params" / "checks.yaml"
    path = Path(path)
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else []


def _extract_terms(offices_data: dict) -> list[dict]:
    terms = []
    if not isinstance(offices_data, dict):
        return terms
    for key, val in offices_data.items():
        if isinstance(val, dict):
            office_title = val.get("title", key)
            holders = val.get("holders")
            if isinstance(holders, list):
                for h in holders:
                    if isinstance(h, dict):
                        terms.append({
                            "office": office_title,
                            "name": h.get("name") or h.get("person", ""),
                            "from": str(h.get("from", "")),
                            "to": str(h.get("to", "")) if h.get("to") is not None else None,
                            "death_date": h.get("died") or h.get("death") or h.get("death_date"),
                        })
        elif isinstance(val, list):
            for h in val:
                if isinstance(h, dict):
                    terms.append({
                        "office": h.get("office", key),
                        "name": h.get("name") or h.get("person", ""),
                        "from": str(h.get("from", "")),
                        "to": str(h.get("to", "")) if h.get("to") is not None else None,
                        "death_date": h.get("died") or h.get("death") or h.get("death_date"),
                    })
    return terms


def check(run_folder: Path, rules: list[dict] | None = None, offices_path: Path | None = None) -> list[dict]:
    """Apply every rule to the run's indicators (taken from months.json records, in label order). Each finding:
    {"id", "severity", "label", "message", "values"}.
    continuity: |x_t / x_{t-1} - 1| > max_rel_change (skip when either value is None or 0)
    range:      x < lo or x > hi (for each listed column)
    sum:        the sum of all columns starting with `prefix` > at_most (skip months with none of them)
    agree:      both columns present and |a/b - 1| > rel_tol
    registry:   for each office term in offices_path (default paths.STATE / "registries" / "offices.yaml") whose
                holder has a death date (look at the file's real structure; if it has no death dates at all, return a
                single finding with severity "warn" and message "registry has no death dates; rule skipped"), a term
                that is open during a month of the run after the holder's death is an error. Also apply the run's own
                registry updates (record["registry"] items with "kind": "death", "person", "date") if any exist.
    Missing columns -> the rule is skipped silently."""
    if rules is None:
        rules = load_rules()

    run_folder = Path(run_folder)
    months_path = run_folder / "months.json"
    if not months_path.is_file():
        return []

    months = json.loads(months_path.read_text(encoding="utf-8"))
    labels_sorted = sorted(months.keys())

    findings: list[dict] = []

    for rule in rules:
        kind = rule.get("kind")
        rule_id = rule.get("id", "check")
        severity = rule.get("severity", "error")

        if kind == "continuity":
            col = rule.get("column")
            max_rel = rule.get("max_rel_change", 0.0)
            x_prev = None
            for label in labels_sorted:
                ind = months[label].get("indicators") or {}
                if col not in ind:
                    continue
                val = ind[col]
                if val is None:
                    continue
                try:
                    x_curr = float(val)
                except (ValueError, TypeError):
                    continue

                if x_prev is not None and x_prev != 0 and x_curr != 0:
                    rel_change = abs(x_curr / x_prev - 1.0)
                    if rel_change > max_rel:
                        findings.append({
                            "id": rule_id,
                            "severity": severity,
                            "label": label,
                            "message": f"{col} changed by {rel_change:.2%} (max {max_rel:.2%})",
                            "values": {"prev": x_prev, "curr": x_curr, "rel_change": rel_change},
                        })
                x_prev = x_curr

        elif kind == "range":
            cols = rule.get("columns")
            if not cols:
                cols = [rule["column"]] if "column" in rule else []
            lo = rule.get("lo")
            hi = rule.get("hi")
            for label in labels_sorted:
                ind = months[label].get("indicators") or {}
                for col in cols:
                    if col in ind and ind[col] is not None:
                        try:
                            val = float(ind[col])
                        except (ValueError, TypeError):
                            continue
                        if (lo is not None and val < lo) or (hi is not None and val > hi):
                            findings.append({
                                "id": rule_id,
                                "severity": severity,
                                "label": label,
                                "message": f"{col} = {val} outside [{lo}, {hi}]",
                                "values": {"column": col, "value": val, "lo": lo, "hi": hi},
                            })

        elif kind == "sum":
            prefix = rule.get("prefix", "")
            at_most = rule.get("at_most", 1.0)
            for label in labels_sorted:
                ind = months[label].get("indicators") or {}
                matching = []
                for k, v in ind.items():
                    if k.startswith(prefix) and v is not None:
                        try:
                            matching.append((k, float(v)))
                        except (ValueError, TypeError):
                            pass
                if not matching:
                    continue
                total = sum(v for _, v in matching)
                if total > at_most:
                    findings.append({
                        "id": rule_id,
                        "severity": severity,
                        "label": label,
                        "message": f"sum of {prefix}* = {total} > {at_most}",
                        "values": {"sum": total, "columns": [k for k, _ in matching], "at_most": at_most},
                    })

        elif kind == "agree":
            col_a = rule.get("a")
            col_b = rule.get("b")
            rel_tol = rule.get("rel_tol", 0.0)
            for label in labels_sorted:
                ind = months[label].get("indicators") or {}
                if col_a in ind and col_b in ind and ind[col_a] is not None and ind[col_b] is not None:
                    try:
                        va = float(ind[col_a])
                        vb = float(ind[col_b])
                    except (ValueError, TypeError):
                        continue
                    if vb == 0:
                        if va != 0:
                            findings.append({
                                "id": rule_id,
                                "severity": severity,
                                "label": label,
                                "message": f"{col_a} ({va}) and {col_b} ({vb}) disagree",
                                "values": {"a": va, "b": vb},
                            })
                    else:
                        rel_diff = abs(va / vb - 1.0)
                        if rel_diff > rel_tol:
                            findings.append({
                                "id": rule_id,
                                "severity": severity,
                                "label": label,
                                "message": f"{col_a} ({va}) and {col_b} ({vb}) differ by {rel_diff:.4f} > {rel_tol}",
                                "values": {"a": va, "b": vb, "rel_diff": rel_diff},
                            })

        elif kind == "registry":
            offices_file = offices_path if offices_path is not None else (paths.STATE / "registries" / "offices.yaml")
            terms = []
            if offices_file.is_file():
                offices_data = yaml.safe_load(offices_file.read_text(encoding="utf-8"))
                terms = _extract_terms(offices_data)

            person_deaths: dict[str, str] = {}
            for t in terms:
                if t["name"] and t["death_date"]:
                    person_deaths[t["name"]] = str(t["death_date"])

            for label in labels_sorted:
                rec = months[label]
                for item in rec.get("registry") or []:
                    if isinstance(item, dict) and item.get("kind") == "death":
                        p = item.get("person") or item.get("name")
                        d = item.get("date") or item.get("died") or item.get("death")
                        if p and d:
                            person_deaths[str(p)] = str(d)

            if not person_deaths:
                findings.append({
                    "id": rule_id,
                    "severity": "warn",
                    "label": "",
                    "message": "registry has no death dates; rule skipped",
                    "values": {},
                })
            else:
                for t in terms:
                    name = t["name"]
                    if name not in person_deaths:
                        continue
                    death_date = person_deaths[name]
                    death_month = death_date[:7] if len(death_date) >= 7 else f"{death_date}-12"
                    term_from = t["from"]
                    term_to = t["to"]
                    for label in labels_sorted:
                        if label > death_month:
                            started = False
                            if len(term_from) == 4:
                                started = (term_from <= label[:4])
                            elif len(term_from) >= 7:
                                started = (term_from[:7] <= label)
                            else:
                                started = True

                            if started:
                                closed = False
                                if term_to:
                                    if len(term_to) == 4:
                                        closed = (term_to < label[:4])
                                    elif len(term_to) >= 7:
                                        closed = (term_to[:7] < label)
                                if not closed:
                                    findings.append({
                                        "id": rule_id,
                                        "severity": severity,
                                        "label": label,
                                        "message": f"Holder '{name}' died on {death_date} but term for '{t['office']}' is open in {label}",
                                        "values": {
                                            "person": name,
                                            "office": t["office"],
                                            "death_date": death_date,
                                            "term_from": term_from,
                                            "term_to": term_to,
                                        },
                                    })

    return findings


def report_md(findings: list[dict], run_name: str) -> str:
    """'All checks passed.' or a table: severity, id, label, message."""
    if not findings:
        return "All checks passed.\n"

    lines = [
        f"# Consistency checks: {run_name}",
        "",
        "| Severity | Rule ID | Label | Message |",
        "|---|---|---|---|",
    ]
    for f in findings:
        sev = f.get("severity", "")
        rid = f.get("id", "")
        lbl = f.get("label", "")
        msg = f.get("message", "")
        lines.append(f"| {sev} | {rid} | {lbl} | {msg} |")
    return "\n".join(lines) + "\n"
