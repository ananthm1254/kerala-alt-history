"""The annual-engines table for a year's `_year.md` (section "Annual engines"), read from the year's steering run and the year
before: population and vitals, literacy, the econ engine's year (GDP, real growth, income per head, poverty, budget balance,
trade), the rice harvest, plantations, capacity, development and sport. Prints Markdown; Claude adds the notes and the
comparison with the neighbours (skill year-annual).

Real growth here is total real GDP growth; income per head is GDP over the year's mean population, and real income per head
is real growth less population growth (A-EC-G1).

Usage:  python tools/year_annual.py YYYY [--run RUN_ID] [--prev RUN_ID]
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "sim" / "runs"


def steer_run(y: int) -> str:
    return f"world-{y}-01_{y}-12-steer-s{y}"


def load(run: str, year: int) -> dict | None:
    rdir = RUNS / run
    wj = rdir / "world" / "world.json"
    if not wj.is_file():
        return None
    S = json.loads(wj.read_text(encoding="utf-8"))["state"]
    rows = [r for r in csv.DictReader((rdir / "indicators.csv").open(encoding="utf-8")) if r["period"].startswith(str(year))]
    pops = [float(r["population_m"]) for r in rows if r.get("population_m")]
    e = (S.get("econ") or {}).get("year") or {}
    harv = (S.get("agriculture") or {}).get("harvests") or {}
    rice = {k.split("-")[0]: v["tonnes"] for k, v in harv.items() if v.get("season") == year}
    lit = [r for r in (S.get("society") or {}).get("rows", []) if r.get("year") == year]
    vit = (S.get("population") or {}).get("vitals") or {}
    cap = ((S.get("capacity") or {}).get("stocks") or {})
    plant = ((S.get("plantations") or {}).get("output") or {}).get("tonnes") or {}
    last = rows[-1] if rows else {}
    return {"pop_dec": pops[-1] if pops else None, "pop_mean": sum(pops) / len(pops) if pops else None,
            "cbr": vit.get("cbr"), "cdr": vit.get("cdr"), "births": vit.get("births"), "deaths": vit.get("deaths"),
            "literacy": (S.get("society") or {}).get("literacy"), "lit_rows": lit, "econ": e, "rice": rice,
            "urban": last.get("urban_share_pct"), "plant": plant, "cap": cap.get("stocks", {}),
            "pipeline": cap.get("pipeline", {}), "dev_projects": last.get("dev_projects_open"), "dev_jobs": last.get("dev_jobs"),
            "sport": S.get("sport") or {}}


def f(x, fmt="{:,.1f}", none="—"):
    return none if x in (None, "") else fmt.format(float(x))


def table(y: int, a: dict, b: dict | None) -> str:
    b = b or {}
    ea, eb = a["econ"], b.get("econ") or {}
    head_a = ea.get("gdp_crore") * 1e7 / (a["pop_mean"] * 1e6) if ea.get("gdp_crore") and a["pop_mean"] else None
    head_b = eb.get("gdp_crore") * 1e7 / (b["pop_mean"] * 1e6) if eb.get("gdp_crore") and b.get("pop_mean") else None
    popg = a["pop_mean"] / b["pop_mean"] - 1 if b.get("pop_mean") else None
    real_head = (1 + ea["real_growth_pct"] / 100) / (1 + popg) - 1 if popg is not None and ea.get("real_growth_pct") is not None else None
    rice_a, rice_b = sum(a["rice"].values()), sum((b.get("rice") or {}).values())
    lines = [f"| Engine | {y - 1} | {y} | Note |", "|---|---:|---:|---|",
             f"| Population, December (M) | {f(b.get('pop_dec'), '{:.2f}')} | **{f(a['pop_dec'], '{:.2f}')}** | mean for the year {f(a['pop_mean'], '{:.2f}')} M |",
             f"| Birth rate / death rate, per 1,000 | {f(b.get('cbr'))} / {f(b.get('cdr'))} | **{f(a['cbr'])} / {f(a['cdr'])}** | births {f(a['births'], '{:,.0f}')}, deaths {f(a['deaths'], '{:,.0f}')} |",
             f"| Adult literacy | {f((b.get('literacy') or 0) * 100 if b.get('literacy') else None)}% | **{f(a['literacy'] * 100 if a['literacy'] else None)}%** | "
             + ", ".join(f"{r['division'].title()} {r['lit_total'] * 100:.1f}%" for r in a["lit_rows"]) + " |",
             f"| Urban share | {f(b.get('urban'))}% | **{f(a['urban'])}%** | |",
             f"| GDP, current prices (Rs crore) | {f(eb.get('gdp_crore'))} | **{f(ea.get('gdp_crore'))}** | econ price level {f(eb.get('cpi'), '{:.3f}')} to {f(ea.get('cpi'), '{:.3f}')} |",
             f"| Real growth (total, chained) | {f(eb.get('real_growth_pct'), '{:.2f}')}% | **{f(ea.get('real_growth_pct'), '{:.2f}')}%** | |",
             f"| Real income per head | — | **{f(real_head * 100 if real_head is not None else None, '{:+.1f}')}%** | population growth {f(popg * 100 if popg is not None else None, '{:.2f}')}% |",
             f"| Income per head, current prices (Rs) | {f(head_b, '{:,.0f}')} | **{f(head_a, '{:,.0f}')}** | GDP over mean population |",
             f"| Poverty headcount | {f(eb.get('poverty_pct'))}% | **{f(ea.get('poverty_pct'))}%** | |",
             f"| Workers (thousand) | {f(eb.get('workers_k'), '{:,.0f}')} | **{f(ea.get('workers_k'), '{:,.0f}')}** | |",
             f"| Tax / GDP | {f(eb.get('tax_gdp_pct'), '{:.2f}')}% | **{f(ea.get('tax_gdp_pct'), '{:.2f}')}%** | |",
             f"| Overall budget balance / GDP | {f(eb.get('overall_gdp_pct'), '{:.2f}')}% | **{f(ea.get('overall_gdp_pct'), '{:.2f}')}%** | debt {f(ea.get('debt_gdp_pct'))}% of GDP |",
             f"| Exports / imports, % of GDP | {f(eb.get('exports_gdp_pct'))} / {f(eb.get('imports_gdp_pct'))} | **{f(ea.get('exports_gdp_pct'))} / {f(ea.get('imports_gdp_pct'))}** | current account {f(ea.get('ca_gdp_pct'), '{:.2f}')}% |",
             f"| Plantations, % of GDP | {f(eb.get('va_plantations'))} | **{f(ea.get('va_plantations'))}** | |",
             f"| Rice harvest (t) | {f(rice_b or None, '{:,.0f}')} | **{f(rice_a or None, '{:,.0f}')}** | "
             + ", ".join(f"{k} {v:,.0f}" for k, v in a["rice"].items()) + " |",
             f"| Rubber / tea / coffee output (t, December) | "
             + " / ".join(f((b.get('plant') or {}).get(c), '{:,.0f}') for c in ("rubber", "tea", "coffee")) + " | **"
             + " / ".join(f(a["plant"].get(c), "{:,.0f}") for c in ("rubber", "tea", "coffee")) + "** | |",
             f"| Teachers / hospital beds / road miles | "
             + " / ".join(f((b.get('cap') or {}).get(c), '{:,.0f}') for c in ("teachers", "beds", "roads")) + " | **"
             + " / ".join(f(a["cap"].get(c), "{:,.0f}") for c in ("teachers", "beds", "roads")) + "** | pipeline: "
             + ", ".join(f"{c} {v:,.0f}" for c, v in a["pipeline"].items()) + " |",
             f"| Development projects open / jobs | {f(b.get('dev_projects'), '{:.0f}')} / {f(b.get('dev_jobs'), '{:,.0f}')} | **{f(a['dev_projects'], '{:.0f}')} / {f(a['dev_jobs'], '{:,.0f}')}** | |"]
    sp = a["sport"]
    if sp:
        ch = sp.get("championship") or {}
        lg = sp.get("league") or {}
        top = (lg.get("table") or [[None]])[0][0]
        lines += ["", f"Sport (state at December): inter-division final {ch.get('final', '—')} at {ch.get('venue', '—')}; "
                      f"league {lg.get('season', '—')} led by {top or '—'}."]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("year", type=int)
    ap.add_argument("--run", default=None)
    ap.add_argument("--prev", default=None)
    a = ap.parse_args()
    cur = load(a.run or steer_run(a.year), a.year)
    if cur is None:
        raise SystemExit(f"no World at {a.run or steer_run(a.year)}")
    prev = load(a.prev or steer_run(a.year - 1), a.year - 1)
    print(f"Source: `{a.run or steer_run(a.year)}` against `{a.prev or steer_run(a.year - 1)}`\n")
    print(table(a.year, cur, prev))


if __name__ == "__main__":
    main()
