"""One-link check (2026-11-19): compare each pilot JSON in a folder with a base pilot JSON: canon indicators that move in any month, the first
month, the largest December moves, errors. Usage (from sim/): python tools/onelink_table.py <folder with links.txt and <link>.json> <base.json>.
Make the runs with `PILOT_EXACT=<lever>[,<lever>] python tools/pilot_run.py <folder>/<lever>.json <end year> all`."""
import json, sys, os
from pathlib import Path

D = Path(sys.argv[1]); OFF = json.load(open(sys.argv[2]))
off = {m: v for y in OFF["years"].values() for m, v in y["ind"].items()}
rows = []
for line in open(D / "links.txt", encoding="utf-8"):
    k = line.strip()
    if not k:
        continue
    f = D / f"{k}.json"
    if not f.exists():
        rows.append((k, "NO OUTPUT", 0, "")); continue
    r = json.load(open(f))
    if r["errors"]:
        rows.append((k, "ERROR " + r["errors"][0]["error"][:120], 0, "")); continue
    ind = {m: v for y in r["years"].values() for m, v in y["ind"].items()}
    first = None
    moved = set(); dec = []
    for m, row in ind.items():
        o = off.get(m) or {}
        for name, v in (row or {}).items():
            ov = o.get(name)
            if isinstance(v, (int, float)) and isinstance(ov, (int, float)) and not isinstance(v, bool):
                if abs(v - ov) > 1e-9 * max(1.0, abs(ov)):
                    moved.add(name)
                    first = m if first is None or m < first else first
    m = sorted(ind)[-1]
    for name in moved:
        a, o = ind[m].get(name), off[m].get(name)
        if isinstance(a, (int, float)) and isinstance(o, (int, float)):
            dec.append((abs(a - o) / (abs(o) + 1e-9), name, o, a))
    dec.sort(reverse=True)
    top = "; ".join(f"{n} {o:.4g}->{a:.4g}" for _, n, o, a in dec[:3])
    rows.append((k, "ok", len(moved), (f"from {first}: " if first else "") + top))
for k, st, n, top in rows:
    print(f"{n:4d}  {k:48s} {st if st != 'ok' else ''} {top}")
print("\nno effect:", sum(1 for r in rows if r[1] == "ok" and r[2] == 0), " errors:", sum(1 for r in rows if r[1] != "ok"))
