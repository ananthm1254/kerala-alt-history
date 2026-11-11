"""Generated views of the entity registry (T-0110 step 3, D14 section 7): data files only, never wiki pages or state/.

    python tools/entities_views.py WORLD_FOLDER OUT_FOLDER

Reads WORLD_FOLDER/entities/*.jsonl and writes OUT_FOLDER/{firms,institutions,agencies,orgs,people}.csv and
OUT_FOLDER/infobox/<slug>.json (the infobox fields and the dated History list) for each entity that has a wiki page.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
from kerala_sim.world.entities import Registry   # noqa: E402

COLS = ["id", "name", "subtype", "tier", "source", "marker", "canon", "start", "end", "end_reason", "seat", "sector", "community", "page", "workers"]
FILES = {"firm": "firms.csv", "institution": "institutions.csv", "agency": "agencies.csv", "org": "orgs.csv", "person": "people.csv"}


def write(reg: Registry, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    n = {}
    for kind, fname in FILES.items():
        rows = reg.by_kind(kind)
        with (out / fname).open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(COLS)
            for e in rows:
                d = e.to_dict()
                d["workers"] = (e.state or {}).get("workers")
                w.writerow([d.get(c) if d.get(c) is not None else "" for c in COLS])
        n[kind] = len(rows)
    ib = out / "infobox"
    ib.mkdir(exist_ok=True)
    pages = 0
    for e in reg:
        if e.page:
            data = {k: getattr(e, k) for k in ("id", "kind", "subtype", "name", "source", "marker", "start", "end", "end_reason", "seat", "sector")}
            data["links"] = e.links
            data["history"] = e.history
            (ib / (e.page.split("/")[-1] + ".json")).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            pages += 1
    n["infobox"] = pages
    return n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(write(Registry.load(Path(sys.argv[1])), Path(sys.argv[2])))
