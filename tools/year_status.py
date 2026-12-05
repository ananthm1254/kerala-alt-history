"""Where a year stands in the year cycle (skill `simulate`), read from the files, so any session can resume it.

Checks, in cycle order: the previous year's approved World; the steering file; the year skeletons and real-world research;
the kickoff ensembles and the proposal; the builds board; the steering run and its archives; by-elections; month digests;
month pages (before 1960) or the chronology; the batch overview; approval (world_approved, indicators, "State at 1 January", the seated
by-election winners). Prints each check and the next phase.

Usage:  python tools/year_status.py YYYY
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "sim" / "runs"


def front(p: Path) -> dict:
    t = p.read_text(encoding="utf-8")
    m = re.match(r"---\s*\n(.*?)\n---", t, re.S)
    out = {}
    for ln in (m.group(1).splitlines() if m else []):
        if ":" in ln and not ln.startswith(" "):
            k, v = ln.split(":", 1)
            out[k.strip()] = v.split("#")[0].strip().strip('"')
    return out


V3_FROM = 1962                                  # from 1962 the year runs on Core v3 (python -m kerala_sim.core_v3.year); 1961 and earlier on the World


def status(y: int) -> list[tuple[str, bool, str]]:
    v3 = y >= V3_FROM
    run = f"v3-{y}-01_{y}-12-steer-s{y}" if v3 else f"world-{y}-01_{y}-12-steer-s{y}"
    if y - 1 >= V3_FROM:
        prev = RUNS / "v3-approved" / f"{y - 1}-12"                     # the approved Sim pickle (core_v3.year approve)
    else:
        prev = RUNS / f"world-{y - 1}-01_{y - 1}-12-steer-s{y - 1}" / "world_approved"
    steer = ROOT / "sim" / "steer" / f"{y}.yaml"
    year_md = ROOT / "timeline" / str(y) / "_year.md"
    real = ROOT / "research" / "real" / f"{y}.md"
    yt = year_md.read_text(encoding="utf-8") if year_md.is_file() else ""
    st = re.search(r"^status:\s*(\w+)", steer.read_text(encoding="utf-8"), re.M) if steer.is_file() else None
    rs = front(real).get("status", "") if real.is_file() else ""
    months = sorted((ROOT / "timeline" / str(y)).glob("[01][0-9].md"))
    mstat = [front(p).get("status", "?") for p in months]
    ind = [r["period"] for r in csv.DictReader((ROOT / "state" / "indicators.csv").open(encoding="utf-8"))
           if r["period"].startswith(str(y))]
    ws = (ROOT / "state" / "world-state.md").read_text(encoding="utf-8")
    archives = sorted(p.name for p in RUNS.glob(f"_archive_world-{y}-steer-s{y}-r*"))
    digests = sorted((ROOT / "collab" / "scratch" / f"{y}-months").glob(f"{y}-[01][0-9].md"))
    dead = []
    wa = RUNS / run / "world_approved" / "politics"
    if v3:
        ck = RUNS / run / "check.md"                                    # v3: dead office-holders are a check.md row (office-dead)
        dead = re.findall(r"\| (?:error|warn) \| office-dead \| ([^|]*)\|", ck.read_text(encoding="utf-8")) if ck.is_file() else []
        dead = [d.strip() for d in dead if d.strip()]
    elif wa.is_dir():
        reg = {r["pid"]: r for r in csv.DictReader((wa / "politicians.csv").open(encoding="utf-8"))}
        mem = json.loads((wa / "state.json").read_text(encoding="utf-8"))["members"]
        dead = [s for s, m in mem.items() if str(reg.get(m["pid"], {}).get("status", "")).startswith("died")]
        vacant = {v["seat"] for r in RUNS.glob(f"elec-{y}-byelections-s*/result.json")       # seats left vacant under Art. 50 (1955)
                  for v in json.loads(r.read_text(encoding="utf-8")).get("vacant", [])}
        dead = [s for s in dead if s not in vacant]
    return [
        ("previous year approved (world_approved)", prev.is_dir(), str(prev.relative_to(ROOT))),
        ("steering file", steer.is_file(), f"status {st.group(1) if st else '-'}"),
        ("year page", year_md.is_file(), ""),
        ("real-world research", real.is_file(), f"status {rs or '-'}"),
        ("kickoff ensemble", (RUNS / (f"v3-kickoff-{y}-s{y}" if v3 else f"kickoff-{y}-s{y}")).is_dir(), "v3-kickoff" if v3 else f"kickoff-{y}-s{y}"),
        ("proposal part 1 written", f"Year proposal {y}, part 1" in yt, ""),
        ("proposal approved", bool(re.search(r"Approved[^\n]{0,40}by the user", yt)), ""),
        ("steering run", ((RUNS / run / "months.json").is_file() and (RUNS / run / "state.json").is_file()) if v3
         else (RUNS / run / "world" / "world.json").is_file(), f"{run}; archives: {', '.join(archives) or 'none'}"),
        ("by-election runs", (RUNS / f"elec-{y}-byelections-s{y}").is_dir(), "only if the run drew a death"),
        ("month digests", len(digests) == 12, f"{len(digests)} of 12"),
        # no month pages from 1960 (user, 2026-11-21): the year page's "## Chronology" instead
        ("month pages drafted", len(months) == 12 and all(s in ("draft", "approved") for s in mstat), f"{mstat.count('draft')} draft, "
         f"{mstat.count('approved')} approved, {len(months)} files") if y < 1960 else
        ("chronology written", "## Chronology" in yt, "timeline/YYYY/_year.md"),
        ("annual engines filled", "## Annual engines" in yt and "| Engine |" in yt, "tools/year_annual.py"),
        ("batch overview", f"The {y} month batch" in yt or f"The {y} batch" in yt, ""),
        ("batch approved", (f"The {y} month batch (approved)" in yt and mstat.count("approved") == 12) if y < 1960
         else f"The {y} batch (approved)" in yt, ""),
        ("world_approved", (RUNS / "v3-approved" / f"{y}-12" / "approved.json").is_file() if v3
         else (RUNS / run / "world_approved" / "world.json").is_file(), "v3: sim/runs/v3-approved" if v3 else ""),
        ("by-election winners seated", (RUNS / run / "state.json").is_file() and not dead if v3 else wa.is_dir() and not dead, f"dead members still seated: {', '.join(dead) or 'none'}"),
        ("indicators appended", len(ind) == 12, f"{len(ind)} rows"),
        (f"State at 1 January {y + 1}", f"## State at 1 January {y + 1}" in ws, ""),
    ]


NEXT = [
    ("previous year approved (world_approved)", "approve the previous year first (skill year-approve)"),
    ("steering file", "phase 1, kickoff: draft the steering file and skeletons"),
    ("real-world research", "phase 1: research the real year (skill year-research)"),
    ("kickoff ensemble", "phase 1: run the kickoff ensemble and the preview"),
    ("proposal part 1 written", "phase 2: write proposal part 1 (skill year-proposal), then stop for the user"),
    ("proposal approved", "waiting for the user's decisions on the proposal"),
    ("steering run", "phase 4: the builds, then the steering run (1962 on: python -m kerala_sim.core_v3.year run YYYY)"),
    ("month digests", "phase 4: review the run (skill run-review), then the digests"),
    ("month pages drafted", "phase 5: draft the month pages (years before 1960)"),
    ("chronology written", "phase 5: the year page's Chronology (skill simulate, phase 5)"),
    ("annual engines filled", "phase 5: the annual engines and neighbours (skill year-annual)"),
    ("batch overview", "phase 6: wiki pages and the batch overview, then stop for the user"),
    ("batch approved", "waiting for the user's batch approval, then phase 7 (skill year-approve)"),
    ("world_approved", "phase 7: world approve (skill year-approve)"),
    ("by-election winners seated", "phase 7: periods/seat_byelections.py YEAR"),
    ("indicators appended", "phase 7: append indicators"),
]


def main():
    y = int(sys.argv[1])
    rows = status(y)
    for name, ok, note in rows:
        print(f"[{'x' if ok else ' '}] {name}{'  (' + note + ')' if note else ''}")
    done = {n for n, ok, _ in rows if ok}
    present = {n for n, _, _ in rows}
    nxt = next((msg for n, msg in NEXT if n in present and n not in done), None)
    if nxt is None and f"State at 1 January {y + 1}" not in done:
        nxt = "phase 7: write the State at 1 January section and commit"
    print(f"\nNext: {nxt or f'{y} is complete; start {y + 1} (phase 1)'}")


if __name__ == "__main__":
    main()
