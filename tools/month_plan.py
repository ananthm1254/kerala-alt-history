"""Plan a simulated month or year from the calendar registry (sim/MONTHLY.md).

    python tools/month_plan.py 1948-07              # write timeline/1948/07.md (skeleton) and seed research/real/1948.md
    python tools/month_plan.py 1948-07 --dry-run    # print the skeleton instead
    python tools/month_plan.py --year 1948          # print the year's schedule; write timeline/1948/_year.md + research seed
    python tools/month_plan.py --year 1948 --dry-run --all   # include items hidden by memberships

The skeleton keeps only the template sections with something due (plus Headlines, World, Indicators, and Draws and
decisions, which every month has). Each due item becomes a `<!-- due: ... -->` task comment under its section.
Existing files are never overwritten.
"""
from __future__ import annotations

import argparse
import calendar as pycal
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))

from kerala_sim import calendar as cal  # noqa: E402
from kerala_sim import me_calendar  # noqa: E402

TEMPLATES = ROOT / "timeline" / "_templates"
ALWAYS = ("headlines", "world", "indicators", "draws")
EVERY_MONTH = ("M", "T")
FIRST_MONTH = (1947, 8, 15)           # monthly simulation starts on independence day; 1757-1947 are year files
SECTION_RE = re.compile(r"<!-- section:(\w+) -->\n")


def _task(d: cal.Due) -> str:
    extra = [f"{k}: {d.item[k]}" for k in ("engine", "research", "wiki") if d.item.get(k)]
    if d.item.get("notes"):
        extra.append(f"note: {d.item['notes']}")
    return f"<!-- due: {d.line()}" + (" · " + " · ".join(extra) if extra else "") + " -->"


def _indicator_table(period: str) -> str:
    with open(ROOT / "state" / "indicators.csv", encoding="utf-8", newline="") as fh:
        cols = [c for c in next(csv.reader(fh)) if c not in ("period", "source")]
    return ("| Indicator | " + period + " | Source |\n|---|---|---|\n"
            + "".join(f"| {c} | | |\n" for c in cols))


def month_skeleton(year: int, month: int, show_hidden: bool = False) -> str:
    text = (TEMPLATES / "month.md").read_text(encoding="utf-8")
    period, name = f"{year}-{month:02d}", pycal.month_name[month]
    text = text.replace("{period}", period).replace("{year}", str(year)).replace("{month_name}", name)
    text = text.replace("{me_span_ml}", me_calendar.span(year, month, "ml")).replace("{me_span}", me_calendar.span(year, month))
    head, *parts = SECTION_RE.split(text)
    if (year, month) == FIRST_MONTH[:2]:
        head += (f"<!-- This file covers {FIRST_MONTH[2]}–31 August 1947. Everything to independence day is in "
                 "timeline/1947.md. -->\n\n")
    blocks = dict(zip(parts[0::2], parts[1::2]))
    groups = cal.by_section(cal.due(year, month, show_hidden=show_hidden))
    out = [head]
    for key, body in blocks.items():
        dues = groups.get(key, [])
        if key not in ALWAYS and not dues:
            continue
        lines = []
        hazards = [d for d in dues if d.item["layer"] == "T"]
        if hazards:
            lines.append("<!-- due: hazards to draw (T): " + "; ".join(d.item["engine"] + ": " + d.item["title"]
                                                                       .removeprefix("Hazard: ") for d in hazards) + " -->")
        lines += [_task(d) for d in dues if d.item["layer"] != "T"]
        if key == "indicators":
            lines.append(_indicator_table(period))
        out.append(body.rstrip("\n") + "\n" + ("\n".join(lines) + "\n" if lines else "") + "\n")
    return "".join(out).rstrip() + "\n"


def schedule_lines(year: int, show_hidden: bool = False) -> tuple[list[str], list[str], list[str]]:
    """(schedule markdown lines, big events, decision points) for the year."""
    sched = cal.year_schedule(year, show_hidden=show_hidden)
    every = {}
    for dues in sched.values():
        for d in dues:
            if d.item["layer"] in EVERY_MONTH and d.item["rule"] in ("monthly", {"hazard": "monthly"}):
                every[d.item["id"]] = d
    lines = ["**Every month:** " + "; ".join(d.item["title"] for d in every.values() if d.item["layer"] == "M") + ".",
             "",
             "**Hazards drawn every month:** " + "; ".join(d.item["id"].removeprefix("hz-") for d in every.values()
                                                           if d.item["layer"] == "T") + ".", ""]
    big: dict[str, list[int]] = {}
    decide: list[str] = []
    for m, dues in sched.items():
        if m not in months_of(year):
            continue
        rest = [d for d in dues if d.item["id"] not in every]
        lines.append(f"**{pycal.month_name[m]}**")
        lines += [f"- {d.line()}" for d in rest] or ["- (heartbeat only)"]
        lines.append("")
        for d in rest:
            tag = d.item["title"] + (f" ({d.when})" if d.when else "")
            if d.item.get("importance") == "high" and d.item["layer"] in ("S", "D", "A"):
                big.setdefault(tag, []).append(m)
            if d.eligibility.startswith(cal.DECIDE) or d.item.get("status") == "proposed":
                why = d.eligibility if d.eligibility.startswith(cal.DECIDE) else "proposed canon choice"
                q = f"{d.item['title']}: {why}"
                if q not in decide:
                    decide.append(q)
    spans = [(f"{pycal.month_abbr[ms[0]]}" + (f"–{pycal.month_abbr[ms[-1]]}" if len(ms) > 1 else "") + f": {t}")
             for t, ms in big.items()]
    return lines, spans, decide


def months_of(year: int) -> range:
    """The simulated months of a year: from August in 1947 (the monthly simulation starts on independence day)."""
    return range(FIRST_MONTH[1] if year == FIRST_MONTH[0] else 1, 13)


def year_file(year: int, show_hidden: bool = False) -> str:
    text = (TEMPLATES / "year.md").read_text(encoding="utf-8").replace("{year}", str(year))
    lines, big, _ = schedule_lines(year, show_hidden)
    links = "\n".join(f"- [[{pycal.month_name[m]} {year}]]: timeline/{year}/{m:02d}.md" for m in range(1, 13))
    return (text.replace("{big_events}", "\n".join(f"- {b}" for b in big) or "- none scheduled")
            .replace("{month_links}", links).replace("{schedule}", "\n".join(lines)))


def research_seed(year: int) -> str:
    text = (TEMPLATES.parents[1] / "research" / "real" / "_template.md").read_text(encoding="utf-8")
    blocks = []
    for m in months_of(year):
        blocks.append(f"### {pycal.month_name[m]}\n- World:\n- India:\n- Neighbours (Ceylon/Sri Lanka, Pakistan, Burma, "
                      f"Maldives):\n- Real Kerala:\n- Sport, science and culture:\n- Prices and data:\n")
    return text.replace("{year}", str(year)).replace("{month_blocks}", "\n".join(blocks))


def _write(path: Path, text: str) -> None:
    if path.exists():
        print(f"exists, not overwritten: {path.relative_to(ROOT)}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("period", nargs="?", help="YYYY-MM")
    ap.add_argument("--year", type=int)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--all", action="store_true", help="include items hidden by memberships")
    a = ap.parse_args(argv)
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")
    if a.year:
        lines, big, decide = schedule_lines(a.year, a.all)
        print(f"# Schedule {a.year}\n")
        print("\n".join(lines))
        print("## Big events\n" + ("\n".join(f"- {b}" for b in big) or "- none"))
        print("\n## Decision points raised by the calendar\n" + ("\n".join(f"- {q}" for q in decide) or "- none"))
        if not a.dry_run:
            _write(ROOT / "timeline" / str(a.year) / "_year.md", year_file(a.year, a.all))
            _write(ROOT / "research" / "real" / f"{a.year}.md", research_seed(a.year))
        return
    if not a.period or not re.fullmatch(r"\d{4}-\d{2}", a.period):
        ap.error("give YYYY-MM or --year YYYY")
    y, m = int(a.period[:4]), int(a.period[5:])
    text = month_skeleton(y, m, a.all)
    if a.dry_run:
        print(text)
        return
    _write(ROOT / "timeline" / str(y) / f"{m:02d}.md", text)
    _write(ROOT / "research" / "real" / f"{y}.md", research_seed(y))


if __name__ == "__main__":
    main()
