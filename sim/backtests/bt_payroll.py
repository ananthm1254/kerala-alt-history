"""D21 F4 backtest (band check): the payroll of a 1956-66 run against the real Kerala record (research/real-payroll-1950-1966.md).

A real-mode World is not available for the payroll (it is a World engine; the econ real mode has no posts), so the check is of the sovereign run's
payroll against real headcounts and pay costs, as bands: the kingdom need not match real Kerala (user: real records give bands, not targets).
Usage: python backtests/bt_payroll.py <run folder>   -> backtests/REPORT_payroll.md
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

# (label, indicator, period, real value, band low, band high, grade, source)
CHECKS = [
    ("teachers (government + aided), 1957", "payroll_teachers", "1957-12", 70000, 60000, 80000, "A",
     "1957-58 budget speech: pay unification benefits 'more than 65,000' primary teachers, 'more than 75,000' with other primary-level staff"),
    ("state employees incl. aided teachers, 1964", "payroll_employees", "1964-12", 235000, 200000, 270000, "A",
     "1964-65 budget speech para 72: the April 1964 DA covers about 2,35,000 employees"),
    ("public-sector employment, Sept 1961 (all public employers; the payroll is the state's share)", "payroll_employees", "1961-09", 209000, 120000, 209000, "C",
     "Lok Sabha answer, 2 May 1962 (search snippet): 2.09 lakh public sector, Kerala"),
]


def main(run: str) -> None:
    rows = {r["period"]: r for r in csv.DictReader(open(Path(run) / "indicators.csv"))}
    out = ["# Payroll backtest (D21 F4, band check)", "", f"Run: `{Path(run).name}`. Real record: research/real-payroll-1950-1966.md.", "",
           "| check | model | real | band | in band | grade | source |", "|---|---|---|---|---|---|---|"]
    for lab, ind, per, real, lo, hi, g, src in CHECKS:
        v = rows.get(per, {}).get(ind)
        v = float(v) if v not in (None, "") else None
        ok = "n/a" if v is None else ("yes" if lo <= v <= hi else "**no**")
        out.append(f"| {lab} | {v:,.0f} | {real:,} | {lo:,}-{hi:,} | {ok} | {g} | {src} |" if v is not None else f"| {lab} | - | {real:,} | {lo:,}-{hi:,} | n/a | {g} | {src} |")
    dpa = [(p, float(r["payroll_da_pct"]), float(r["cpi_1939_100"])) for p, r in sorted(rows.items()) if p.endswith("-12") and r.get("payroll_da_pct") not in (None, "")]
    if dpa:
        base = next((c for p, _, c in dpa if p.startswith("1958")), dpa[0][2])
        out += ["", "DA against prices (F2 test: the DA path follows the CPI, partly neutralised):", "", "| year | DA % of basic | CPI rise since 1958 % |", "|---|---|---|"]
        out += [f"| {p[:4]} | {d:.1f} | {100 * (c / base - 1):.1f} |" for p, d, c in dpa if p >= "1958"]
    (Path(__file__).parent / "REPORT_payroll.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
