"""Index of the engine levers and links in sim/policy/params/*.yaml, for halt cards and proposals.

Read-only. Prints a markdown table: lever, unit, value in force at a month, the next dated change, whether an engine reads it
(sim/policy/readers.yaml), and the note. Links are the `*.links.<name>.live_from` keys: a link is live from the year its value
names (9999 = never; the year counts from that January), shadow before.

  python tools/lever_index.py --month 1960-01 --grep fiscal.plan      # the Annual Plan levers in force in January 1960
  python tools/lever_index.py --links --month 1960-01                  # every link and whether it is live
  python tools/lever_index.py --file tax_labour_food --month 1960-01   # one params file
  python tools/lever_index.py --changed 1959                           # levers with a dated change in 1959
  python tools/lever_index.py --run world-1959-01_1959-12-steer-s1959 --changed 1959   # with the run's own changes

Without --run it reads the base files only. A run's steer directives, forced catalogue measures and acts write dated changes
into the World's own tree (`world_approved/params/tree.json`, else `world/params/tree.json`); --run reads that tree instead,
so the values are the ones in force in canon (e.g. the 1959 sales tax of 3% and the agricultural income tax step).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARAMS = os.path.join(ROOT, "sim", "policy", "params")
READERS = os.path.join(ROOT, "sim", "policy", "readers.yaml")


def load_params(only_file: str | None = None) -> dict:
    out = {}
    for f in sorted(glob.glob(os.path.join(PARAMS, "*.yaml"))):
        stem = os.path.splitext(os.path.basename(f))[0]
        if only_file and stem != only_file:
            continue
        with open(f, encoding="utf-8") as fh:
            d = yaml.safe_load(fh) or {}
        if stem.startswith("core_v3") and isinstance(d.get("levers"), dict):    # Core v3 (from 1962): levers nested under `levers:`, `value` for the default, read by the v3 engine
            d = {k: dict(v, default=v.get("value"), _v3=True) for k, v in d["levers"].items() if isinstance(v, dict)}
        for k, v in d.items():
            if isinstance(v, dict):
                out[k] = dict(v, _file=stem)
    return out


def load_run_tree(run: str) -> dict:
    base = run if os.path.isdir(run) else os.path.join(ROOT, "sim", "runs", run)
    for sub in ("world_approved", "world"):
        f = os.path.join(base, sub, "params", "tree.json")
        if os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                d = json.load(fh)
            return {k: dict(v, _file="run:" + sub) for k, v in d.items() if isinstance(v, dict)}
    raise SystemExit(f"no params/tree.json under {base}")


def load_readers() -> tuple[set, list]:
    try:
        with open(READERS, encoding="utf-8") as fh:
            r = yaml.safe_load(fh) or {}
    except OSError:
        return set(), []
    paths, prefixes = set(), []
    for e in (r.get("engines") or {}).values():
        paths.update(e.get("paths") or [])
        prefixes.extend(e.get("prefixes") or [])
    prefixes.extend((r.get("overlay") or {}).keys())
    return paths, prefixes


def value_at(p: dict, month: str):
    val, nxt = p.get("default"), None
    for c in sorted(p.get("changes") or [], key=lambda c: str(c.get("from"))):
        if str(c.get("from")) <= month:
            val = c.get("value")
        elif nxt is None:
            nxt = c
    return val, nxt


def is_read(path: str, paths: set, prefixes: list) -> str:
    if path in paths or any(path.startswith(px.rstrip(".") + ".") or path.startswith(px) for px in prefixes):
        return "yes"
    if ".links." in path or path.startswith("links."):
        return "link"
    return "?"


def link_state(val, month: str) -> str:
    try:
        y = int(val)
    except (TypeError, ValueError):
        return str(val)
    if y >= 9999:
        return "off (9999)"
    return "live" if int(month[:4]) >= y else f"shadow until {y}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--month", default="9999-12", help="YYYY-MM: show the value in force then (default: the latest)")
    ap.add_argument("--grep", help="regex on the lever path")
    ap.add_argument("--file", help="one params file (stem, e.g. public_finance)")
    ap.add_argument("--links", action="store_true", help="only the links (*.live_from) with their live state at --month")
    ap.add_argument("--changed", help="YYYY: only levers with a dated change in that year")
    ap.add_argument("--run", help="a run id or folder: read its World's param tree (the values in force in canon)")
    ap.add_argument("--notes", type=int, default=90, help="characters of the note to print (0: none)")
    a = ap.parse_args(argv)

    params = load_run_tree(a.run) if a.run else load_params(a.file)
    paths, prefixes = load_readers()
    rx = re.compile(a.grep) if a.grep else None
    rows = []
    for k, p in params.items():
        if rx and not rx.search(k):
            continue
        if a.links and not k.endswith(".live_from"):
            continue
        if a.changed and not any(str(c.get("from", "")).startswith(a.changed) for c in p.get("changes") or []):
            continue
        val, nxt = value_at(p, a.month)
        state = link_state(val, a.month) if k.endswith(".live_from") else ""
        nx = f"{nxt.get('from')}: {nxt.get('value')}" if nxt else ""
        note = str(p.get("note") or "").replace("|", "/").replace("\n", " ")
        rows.append((k, p["_file"], str(p.get("unit", "")), repr(val) if not isinstance(val, (int, float, str)) else str(val),
                     state, nx, "v3" if p.get("_v3") else is_read(k, paths, prefixes), note[: a.notes] if a.notes else ""))
    if not rows:
        print("no lever matches", file=sys.stderr)
        return 1
    print(f"Levers in force at {a.month if a.month != '9999-12' else 'the latest date'} ({len(rows)} of {len(params)})\n")
    print("| Lever | File | Unit | Value | Link | Next change | Read | Note |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(x if len(x) < 60 or i == 7 else x[:57] + "..." for i, x in enumerate(r)) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
