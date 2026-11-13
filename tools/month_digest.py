"""Month digests for the writers: one Markdown file per month of a run, with that month's events, government decisions,
draws, proposals and key indicators, so a writer drafting `timeline/YYYY/MM.md` reads one small file, not months.json.

Hidden items (the covert actors, J2) are left out: they never appear on month pages until exposed. An exposure
(kind ``covert_exposed``) is public and is kept, with its draw p where the run recorded it (T-0115, 1956 decision 6).

Usage:  python tools/month_digest.py <run id> [--out collab/scratch/YYYY-months]
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "sim" / "runs"
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
HIDDEN = ("covert",)
PUBLIC = ("covert_exposed",)          # T-0115: once exposed an item is news
KEY_INDICATORS = [
    ("rain_mm", "Rain, mm"), ("rain_pct_normal", "Rain, % of normal"), ("cpi_1939_100", "Consumer index (Aug 1939 = 100)"),
    ("govt_approval_pct", "Government approval, %"), ("intention_ksc", "Vote intention, KSC"), ("intention_cpk", "Vote intention, CPK"),
    ("labour_unemployment_pct", "Unemployment, %"), ("rice_stock_months", "Rice stock, months"), ("rice_imports_t", "Rice imports, t"),
    ("ration_subsidy_lakh", "Ration subsidy, Rs lakh (month)"), ("equalisation_account_lakh", "Food price-equalisation account, Rs lakh"),
    ("rbk_cover_months", "Reserve cover, months of imports"), ("ksc_majority_risk", "Congress majority risk (January)"),
    ("mov_tamil_taluk_sup", "Tamil-taluk movement support"), ("mov_tamil_taluk_demand", "Tamil-taluk movement demand"),
    ("mov_canara_sup", "Canara movement support"), ("mov_canara_demand", "Canara movement demand"),
]


def _hidden(x: dict) -> bool:
    if str(x.get("kind", "")).lower() in PUBLIC:
        return False
    s = json.dumps(x, default=str).lower()
    return any(h in str(x.get("kind", "")).lower() or f'"{h}' in s for h in HIDDEN)


def digest(run: str, out: Path) -> list[Path]:
    rdir = RUNS / run
    months = json.loads((rdir / "months.json").read_text(encoding="utf-8"))
    ind = {r["period"]: r for r in csv.DictReader((rdir / "indicators.csv").open(encoding="utf-8"))}
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for label, v in months.items():
        mon = MONTHS[int(label[5:7]) - 1]
        lines = [f"# Run data for {label} (run {run}; cite as (S: {run}, {mon}))", "", "## Events (engine order; marker in brackets)"]
        for e in v.get("events", []):
            if _hidden(e):
                continue
            lines.append(f"- [{e.get('marker', '')}] {e.get('date', '')} ({e.get('section', '')}): {e.get('text', '')}")
        bus = [b for b in v.get("bus", []) if not _hidden(b)]
        if bus:
            lines += ["", "## Government decisions this month (event bus)"]
            for b in bus:
                extra = {k: b[k] for k in ("size", "title", "outlay_by_sector_lakh", "sponsor", "funded") if b.get(k)}
                lines.append(f"- {b.get('kind')}: {b.get('policy') or b.get('title') or ''} {json.dumps(extra, ensure_ascii=False)}")
        draws = [d for d in v.get("draws", []) if not _hidden(d)]
        if draws:
            lines += ["", "## Draws"] + [f"- {json.dumps(d, ensure_ascii=False, default=str)}" for d in draws]
        props = [p for p in v.get("proposals", []) if not _hidden(p)]
        if props:
            lines += ["", "## Proposals for the user"] + [f"- {p.get('kind')} ({p.get('id')}): {p.get('text', '')}"
                                                         + (f" (exposure hazard that month p = {p['event']['p']})" if (p.get("event") or {}).get("p") is not None else "")
                                                         for p in props]
        row = ind.get(label, {})
        vals = [(name, row.get(k)) for k, name in KEY_INDICATORS if row.get(k) not in (None, "")]
        if vals:
            lines += ["", "## Key indicators", "| Indicator | Value |", "|---|---|"] + [f"| {n} | {x} |" for n, x in vals]
        p = out / f"{label}.md"
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written.append(p)
    return written


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    year = a.run.split("-")[1] if a.run.startswith("world-") else a.run[:4]
    out = Path(a.out) if a.out else ROOT / "collab" / "scratch" / f"{year}-months"
    for p in digest(a.run, out):
        print(p.relative_to(ROOT))


if __name__ == "__main__":
    main()
