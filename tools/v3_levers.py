"""Look up Core v3 levers (sim/policy/params/core_v3.yaml): value in force at a month, tier, unit, dated changes, note, and the
modules that name the lever. For halt cards and proposals (tools/lever_index.py reads the World's params files, not this one).

    python tools/v3_levers.py "^lewis\\."                   # every lewis.* lever, latest value
    python tools/v3_levers.py "^fdi\\.ftz" --month 1963-01  # value in force in January 1963
    python tools/v3_levers.py "^tax\\." --tier policy       # policy levers only
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
YAML = ROOT / "sim" / "policy" / "params" / "core_v3.yaml"
CORE = ROOT / "sim" / "kerala_sim" / "core_v3"


def short(v, n) -> str:
    s = str(v).replace("\n", " ").replace("|", "/")
    return s if len(s) <= n else s[: n - 3] + "..."


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("regex", help="regex on the lever name")
    ap.add_argument("--month", default="9999-12", help="YYYY-MM: the value in force then (default: the latest)")
    ap.add_argument("--tier", choices=("policy", "calibration"))
    ap.add_argument("--notes", type=int, default=120, help="characters of the note (0: none)")
    a = ap.parse_args()
    d = yaml.safe_load(YAML.read_text(encoding="utf-8"))["levers"]
    rx = re.compile(a.regex)
    src = {p.stem: p.read_text(encoding="utf-8") for p in CORE.glob("*.py")}
    rows = []
    for k in sorted(d):
        v = d[k]
        if not rx.search(k) or (a.tier and v.get("tier") != a.tier):
            continue
        val = v["value"]
        for c in sorted(v.get("changes") or [], key=lambda c: c["from"]):
            if c["from"] <= a.month:
                val = c["value"]
        ch = "; ".join(f"{c['from']}: {short(c['value'], 20)}" for c in (v.get("changes") or [])[:4])
        readers = ", ".join(s for s, t in src.items() if f'"{k}"' in t or f"'{k}'" in t) or "-"
        rows.append(f"| `{k}` | {short(val, 40)} | {short(v.get('unit', ''), 20)} | {v.get('tier')} | {ch} | {readers} |"
                    + (f" {short(v.get('note', ''), a.notes)} |" if a.notes else ""))
    print(f"{len(rows)} levers at {a.month}\n")
    print("| Lever | Value | Unit | Tier | Dated changes | Read by |" + (" Note |" if a.notes else ""))
    print("|---|---|---|---|---|---|" + ("---|" if a.notes else ""))
    print("\n".join(rows))


if __name__ == "__main__":
    main()
