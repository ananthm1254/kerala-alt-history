"""Engine data pack for the Gemini narrative chat (1964 builds D2; user 2026-12-07).

From 1964 Gemini writes the year's narrative (storylines, events, possible Acts) from the engine data the user pastes into its chat at
the year's opening, at each halt and at the year's close. This tool writes that pack as one compact Markdown file, with the reply
format Claude needs to map Gemini's answer onto steer items.

    python tools/gemini_pack.py open 1964                 # before the kickoff: state, trends, levers, storylines, flags
    python tools/gemini_pack.py halt 1964 --month 1964-06 # at a halt: the halt card, the months since January, flags
    python tools/gemini_pack.py close 1964                # after the run review: the year's figures, review, chronology

Output: collab/core-v3/gemini/packs/YYYY-<kind>[-MM].md (and the path is printed). Run from the repo root.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = Path(os.environ.get("KSIM_RUNS", ROOT / "sim" / "runs"))
OUT = ROOT / "collab" / "core-v3" / "gemini" / "packs"

# Indicator columns shown in the trend tables: (column, label, how to aggregate over a year: mean | last | sum)
COLS = [
    ("econ_m_output_value_lakh", "Output, month (Rs lakh)", "sum"),
    ("cpi_1939_100", "Consumer prices (1939=100)", "last"),
    ("labour_unemployment_pct", "Unemployment %", "mean"),
    ("hh_poverty_pct", "Poverty %", "mean"),
    ("population_m", "Population (M)", "last"),
    ("ledger_rbk_reserves_lakh", "Reserves (Rs lakh)", "last"),
    ("rbk_cover_months", "Reserve cover (months)", "last"),
    ("export_total_lakh", "Exports (Rs lakh)", "sum"),
    ("imports_goods_lakh", "Imports (Rs lakh)", "sum"),
    ("imports_total_lakh", "Imports incl. Plan turnkey machinery (Rs lakh)", "sum"),
    ("revenue_total_lakh", "Revenue (Rs lakh)", "sum"),
    ("gov_deficit_lakh", "Deficit (Rs lakh)", "sum"),
    ("bank_loans_gross_lakh", "Bank loans to firms, gross (Rs lakh)", "last"),
    ("bank_refi_lakh", "of which funded by Reserve Bank development-credit refinance (Rs lakh)", "last"),
    ("fsc_cash", "Food Corporation cash (Rs lakh)", "last"),
    ("fsc_debt", "Food Corporation debt (Rs lakh)", "last"),
    ("govt_approval_pct", "Government approval %", "last"),
    ("intention_kerala_state_congress", "Intention KSC %", "last"),
    ("intention_communist_party", "Intention CPK %", "last"),
    ("adult_literacy", "Adult literacy", "last"),
    # state/indicators.csv columns (years before the v3 runs)
    ("reserve_rs_crore", "Reserves (Rs crore)", "last"),
    ("debt_rs_crore", "Public debt (Rs crore)", "last"),
    ("rice_rs_per_kg", "Rice price (Rs/kg)", "last"),
]

# Levers whose values in force head the open pack (grep patterns for tools/lever_index.py)
KEY_LEVERS = r"^(tax\.sales\.rate|tax\.pit_scale|import\.tariff_default|finance\.pf_rate|plan\.target_gdp_share|rbk\.bank_rate|bank\.slr|fx\.rs_regime|credit\.dfi\.lakh_pa|education\.(campaign|fee|seat_growth)|food\.ration\.issue_price|fsc\.debt_ceiling_lakh|gov\.flag_only|cluster\.on)$"

REPLY_FORMAT = """## How to answer (so Claude can run it)
Answer in these sections, short and concrete. Mark each event (R) real, (◇) real but altered, (◆) alternate. Say "unsure" rather than
state a real-world fact you cannot source.

1. **Storyline**: the period's narrative by domain (politics, economy, society, abroad), 5-15 lines.
2. **Events**: a table `| date | event | marker | cause in the data | effect wanted (direction, size) |`. Claude maps each to an
   engine shock or a news event; the engine decides the size of its consequences.
3. **Acts and decisions**: a table `| title | timing (session or month) | contents in plain words | the quantities it moves (rate, sum,
   date) | lever if known |`. Options (a)/(b) where the choice is the user's. Claude checks each against the law in force and the
   levers; anything the engines cannot express goes to the next builds file.
4. **The engine's flags and draws**: for each, adopt / drop / alter, with a reason.
5. **Questions for the engines**: what you want Claude to test or report at the next feed (a look-ahead, a figure).

The engines own every number: do not set an outcome (a vote, a growth rate, a price); set the policy and the cause, and the engines give
the result. Canon is the user's decision.
"""


HALT_FORMAT = """## How to answer (delta only: no full-year recap)
1. **Situation update**: 4-6 lines.
2. **New or altered events only**: `| date | event | marker (R, ◇, ◆) | cause in the data | effect wanted |`. Leave out events already
   scheduled unless their timing or details changed.
3. **Decisions due at this halt only**, with options (a)/(b) where the choice is the user's.
4. **New engine flags since the last halt**: adopt / drop / alter, with a reason.
5. **Questions for the engines**: 2-3 sharp ones.
6. **steer-delta**: one fenced block with exactly this shape (empty lists allowed), mapped straight into `sim/steer/YYYY.yaml`:

```yaml
# steer-delta
adopt: []        # engine flag ids
drop: []         # engine flag ids
set_param: []    # {param: x.y, value: 1.0, from: "YYYY-MM", why: ""}
pinned_bill: []  # {title: "", introduce: "YYYY-MM", pass_by: "YYYY-MM", commence: "YYYY-MM", effects: []}
news_add: []     # {date: "YYYY-MM", text: "", marker: ""}
```

The engines own every number: set the policy and the cause, never the outcome. Canon is the user's decision.
"""

CLOSE_FORMAT = """## How to answer (the close of {year} only)
1. **Narrative polish notes** on {year} for the year page, and the canon choices (C1, C2, ...) with options.
2. **Anomalies** you see in the figures, to queue in `BUILDS-BEFORE-{next}.md`.
3. **Do not write {next}'s opening storyline.** It follows in the `{next}-open` pack, after the builds.

The engines own every number. Canon is the user's decision.
"""


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(x) -> str:
    if x is None:
        return "-"
    a = abs(x)
    return f"{x:,.0f}" if a >= 1000 else (f"{x:,.1f}" if a >= 10 else f"{x:,.2f}")


def agg(rows: list[dict], col: str, how: str):
    vals = [num(r.get(col)) for r in rows]
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return {"sum": sum(vals), "mean": sum(vals) / len(vals), "last": vals[-1]}[how]


def years_table(rows: list[dict], years: list[int]) -> str:
    """One column per year from state/indicators.csv rows (period YYYY-MM)."""
    by = {y: [r for r in rows if str(r.get("period", "")).startswith(f"{y}-")] for y in years}
    years = [y for y in years if by[y]]
    if not years:
        return "_(no indicator rows)_\n"
    out = ["| Figure | " + " | ".join(str(y) for y in years) + " |", "|---|" + "---:|" * len(years)]
    for col, label, how in COLS:
        cells = [fmt(agg(by[y], col, how)) for y in years]
        if all(c == "-" for c in cells):
            continue
        tag = {"sum": "year total", "mean": "year mean", "last": "December"}[how]
        out.append(f"| {label} ({tag}) | " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def months_table(rows: list[dict]) -> str:
    """Month by month for a run's indicators.csv."""
    if not rows:
        return "_(no months)_\n"
    cols = [(c, l) for c, l, _ in COLS if any(num(r.get(c)) is not None for r in rows)]
    out = ["| Month | " + " | ".join(l for _, l in cols) + " |", "|---|" + "---:|" * len(cols)]
    for r in rows:
        out.append(f"| {r.get('period')} | " + " | ".join(fmt(num(r.get(c))) for c, _ in cols) + " |")
    return "\n".join(out) + "\n"


def rs_money(x: dict) -> dict:
    """The one source for imports and bank loans in every table: a month of months.json (`rs`), with indicators.csv's net loan figure.
    indicators.csv `imports_total_lakh` includes the Plan's turnkey machinery and `bank_loans_lakh` is net of the Reserve Bank refinance."""
    o = (x.get("rs") or {}).get("out") or {}
    gross = num((o.get("banks") or {}).get("loans"))
    net = num((x.get("indicators") or {}).get("bank_loans_lakh"))
    goods = num(o.get("import_value"))
    return {"imports_goods_lakh": goods,
            "imports_total_lakh": None if goods is None else goods + (num(o.get("construction_fx")) or 0.0),
            "bank_loans_gross_lakh": gross,
            "bank_refi_lakh": None if gross is None or net is None else gross - net}


def with_rs(rows: list[dict], run_dirs: list) -> list[dict]:
    """Rows with the imports and loan columns taken from the runs' Rust months; a row with no Rust month keeps its own figure."""
    src: dict = {}
    for d in run_dirs:
        if d and (d / "months.json").exists():
            for m, x in year_months(d).items():
                if (x.get("rs") or {}).get("out"):
                    src[m] = rs_money(x)
    out = []
    for r in rows:
        r = dict(r)
        if r.get("period") in src:
            r.update(src[r["period"]])
        else:
            r.setdefault("imports_goods_lakh", r.get("imports_total_lakh"))
            r.setdefault("bank_loans_gross_lakh", r.get("bank_loans_lakh"))
        out.append(r)
    return out


def year_months(run_dir: Path) -> dict:
    """months.json with the Rust blocks (a 1962 run is stepped again from its snapshots, as tools/year_annual.py does)."""
    M = months_of(run_dir)
    y = re.match(r"v3-(\d{4})-", run_dir.name)
    if y and M and not all("rs" in x for x in M.values()):
        try:
            sys.path.insert(0, str(ROOT / "tools"))
            from year_annual import v3_months
            M = v3_months(run_dir, int(y.group(1)))
        except Exception:
            pass
    return M


def section(text: str, heading_rx: str) -> str:
    """The Markdown section whose '## ' heading matches heading_rx, up to the next '## '."""
    m = re.search(rf"^## {heading_rx}.*?$", text, re.M)
    if not m:
        return ""
    nxt = re.search(r"^## ", text[m.end():], re.M)
    return text[m.start(): m.end() + (nxt.start() if nxt else len(text) - m.end())].strip() + "\n"


def open_storylines(year: int, limit_chars: int = 420) -> str:
    """Open rows of state/storylines.md: the name and the latest entry (its last year's text), trimmed."""
    p = ROOT / "state" / "storylines.md"
    if not p.exists():
        return ""
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or not line.rstrip().endswith("| open |"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        name, body = cells[0], cells[2]
        parts = re.split(r"\*\*(1[89]\d\d|20\d\d):\*\*", body)
        start = int(cells[1][:4]) if cells[1][:4].isdigit() else 0
        if len(parts) >= 3:
            if int(parts[-2]) < year - 6:
                continue
            latest = f"{parts[-2]}: {parts[-1].strip()}"
        elif start >= 1945 or name.startswith("Long-range"):
            latest = body
        else:
            continue
        if len(latest) > limit_chars:
            latest = latest[:limit_chars].rsplit(" ", 1)[0] + " ..."
        out.append(f"- **{name}** ({latest})")
    return "\n".join(out) + "\n"


def load_sim(pkl: Path):
    sys.path[:0] = [str(ROOT / "sim"), str(ROOT / "rust" / "kerala_econ" / "target" / "pymodule")]
    import pickle
    with pkl.open("rb") as f:
        return pickle.load(f)


def lever_values(pkl: Path, month: str) -> str:
    """Key levers in force at a month, from the pickled sim's own table (it carries the steer's changes)."""
    try:
        sim = load_sim(pkl)
        lv = sim.levers
        rx = re.compile(KEY_LEVERS)
        rows = []
        for k in sorted(lv.t):
            if rx.search(k):
                v = lv.at(k, month)
                rows.append(f"| `{k}` | {v} | {lv.t[k].get('unit', '')} |")
        return ("| Lever | Value | Unit |\n|---|---|---|\n" + "\n".join(rows) + "\n") if rows else "_(none matched)_\n"
    except Exception as e:
        return f"_(could not read levers: {type(e).__name__}: {str(e)[:160]})_\n"


def engine_flags(pkl: Path, year: int | None = None, since: str | None = None) -> str:
    """The government agent's flags (1964 builds A27: hist['gov_flags']) from a pickled sim, if any."""
    if not pkl.exists():
        return "_(no pickle)_\n"
    try:
        sim = load_sim(pkl)
        hist = getattr(getattr(sim, "state", sim), "hist", None) or getattr(sim, "hist", {}) or {}
        flags = hist.get("gov_flags") or []
    except Exception as e:
        return f"_(could not read flags: {type(e).__name__}: {str(e)[:160]})_\n"
    if year is not None:
        flags = [f for f in flags if str(f.get("month", "")).startswith(str(year))] or flags
    if not flags:
        return "_(none)_\n"
    out = ["| Month | Flag | Reason | Salience |", "|---|---|---|---:|"]
    for f in flags:
        new = "**new** " if since and str(f.get("month", "")) > since else ""
        out.append(f"| {f.get('month', '')} | {new}{f.get('title', f.get('id', ''))} | {str(f.get('reason', ''))[:160]} | "
                   f"{fmt(num(f.get('salience')))} |")
    return "\n".join(out) + "\n"


def builds_status(year: int) -> str:
    p = ROOT / "collab" / f"BUILDS-BEFORE-{year}.md"
    if not p.exists():
        return ""
    return section(p.read_text(encoding="utf-8"), "Status") or ""


def trend_rows(years: list[int]) -> list[dict]:
    """state/indicators.csv, with each year's own v3 steering run rows added (they carry the engines' fuller columns)."""
    rows = read_csv(ROOT / "state" / "indicators.csv")
    for y in years:
        runs = sorted(RUNS.glob(f"v3-{y}-01_{y}-12-steer-s*"))
        if runs:
            extra = read_csv(runs[-1] / "indicators.csv")
            by = {r.get("period"): r for r in extra}
            for r in rows:
                if r.get("period") in by:
                    r.update({k: v for k, v in by[r["period"]].items() if v not in ("", None)})
    return with_rs(rows, [prev_run(y) for y in years])


SECTOR_LABELS = {
    "rice_food": "Rice and food crops", "plantations": "Plantations", "coconut_coir": "Coconut and coir", "cashew": "Cashew",
    "fisheries": "Fisheries", "forestry_mining": "Forestry and mining", "other_traditional": "Other traditional industry",
    "modern_mfg": "Modern manufacturing", "construction_utilities": "Construction and utilities",
    "trade_transport_tourism": "Trade, transport, tourism", "finance_realestate": "Finance and real estate",
    "public_admin_edu_health": "Public administration, education, health", "it_business": "IT and business services",
}
REV = [("rev_tariff", "Customs tariff"), ("rev_sales_tax", "Sales tax"), ("rev_hh_tax", "Income tax (households)"),
       ("rev_corp_tax", "Corporation tax"), ("rev_excise", "Excise"), ("rev_soe_dividends", "Public enterprises' dividends"),
       ("rev_resid", "Other heads"), ("export_duty_revenue", "Export duties")]
SPEND = [("public_wage_bill", "Salaries"), ("gov_goods", "Goods and services"), ("gov_works", "Public works"),
         ("gov_transfers", "Transfers (pensions, welfare)"), ("gov_subsidies", "Subsidies"), ("gov_grants", "Grants"),
         ("gov_interest", "Interest"), ("plan_purchases", "Plan purchases"), ("plan_project_grants", "Plan project grants"),
         ("export_subsidy_paid", "Export subsidies")]


def months_of(run_dir: Path) -> dict:
    p = run_dir / "months.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def sector_output(run_dir: Path, months: list[str]) -> dict | None:
    """Nominal output by the 13 sectors, summed over the months' snapshots (Rs lakh)."""
    try:
        from kerala_sim.core_v3.state import SECTORS
    except Exception:
        sys.path[:0] = [str(ROOT / "sim")]
        from kerala_sim.core_v3.state import SECTORS
    tot = None
    for m in months:
        pkl = run_dir / "snapshots" / m / "sim.pkl"
        if not pkl.exists():
            continue
        try:
            out = [float(x) for x in load_sim(pkl).state.sec.output]
        except Exception:
            continue
        tot = out if tot is None else [a + b for a, b in zip(tot, out)]
    return dict(zip(SECTORS, tot)) if tot else None


def by_division(M: dict, ms: list[str]) -> str:
    """Output (sum) and plant jobs (last month) by the engine's five divisions, with the two Malabars merged as v3's Malabar (A36)."""
    names, tot, jobs = None, None, None
    for m in ms:
        bp = (M[m].get("rs") or {}).get("by_place") or {}
        if not bp.get("output_nom"):
            continue
        names = bp["names"]
        o = [float(x) for x in bp["output_nom"]]
        tot = o if tot is None else [a + b for a, b in zip(tot, o)]
        jobs = [float(x) for x in bp.get("employment") or []]
    if not tot:
        return "Output by division: not in this run's output (from 1964, builds A36); population by division is below.\n"
    s = sum(tot) or 1.0
    rows = ["| Division | Gross output (sum) | Share | Plant jobs (last month) |", "|---|---:|---:|---:|"]
    for i, n in enumerate(names):
        rows.append(f"| {str(n).replace('_', ' ').title()} | {fmt(tot[i])} | {100 * tot[i] / s:.1f}% | {fmt(jobs[i] if i < len(jobs) else None)} |")
    mal = [i for i, n in enumerate(names) if "malabar" in str(n)]
    if len(mal) > 1:
        rows.append(f"| (Malabar, both parts) | {fmt(sum(tot[i] for i in mal))} | {100 * sum(tot[i] for i in mal) / s:.1f}% | "
                    f"{fmt(sum(jobs[i] for i in mal if i < len(jobs)))} |")
    return "Output by division (gross output at the month's prices, by plant location; jobs are plant jobs, not public posts):\n\n" + "\n".join(rows) + "\n"


def rs_sum(M: dict, key: str) -> float | None:
    v = [num((M[m].get("rs") or {}).get("out", {}).get(key)) for m in M]
    v = [x for x in v if x is not None]
    return sum(v) if v else None


def rs_last(M: dict, key: str):
    for m in sorted(M, reverse=True):
        v = M[m].get("rs", {}).get("out", {}).get(key)
        if v is not None:
            return v
    return None


def pct(a, b) -> str:
    return "-" if a is None or not b else f"{100 * (a / b - 1):+.1f}%"


def year_detail(run_dir: Path, prev_dir: Path | None, label: str, upto: str = "9999-12") -> str:
    """The budget, GDP by sector, other economic figures and social indicators of a run (whole or part year)."""
    M, P = months_of(run_dir), (months_of(prev_dir) if prev_dir else {})
    M = {m: x for m, x in M.items() if (x.get("rs") or {}).get("out") and m <= upto}
    P = {m: x for m, x in P.items() if (x.get("rs") or {}).get("out")}
    if len(P) < 12:
        P = {}  # the previous year is not wholly on the Rust books (1962: only November-December): no comparison
    if not M:
        return "_(no months.json)_\n"
    ms = sorted(M)
    span = f"{ms[0]} to {ms[-1]}"
    out = [f"### {label}: {span} ({len(ms)} months; the Rust engine's books, Rs lakh)\n"]
    gdp, gdp0 = rs_sum(M, "nominal_gdp"), rs_sum(P, "nominal_gdp")
    # Budget
    rev = [(l, rs_sum(M, k), rs_sum(P, k)) for k, l in REV]
    spd = [(l, rs_sum(M, k), rs_sum(P, k)) for k, l in SPEND]
    out += ["**The Treasury (calendar months above; the previous year for comparison)**\n",
            "| Revenue head | This period | Previous year | Share of GDP |", "|---|---:|---:|---:|"]
    out += [f"| {l} | {fmt(a)} | {fmt(b)} | {fmt(100 * a / gdp) + '%' if a and gdp else '-'} |" for l, a, b in rev if a or b]
    out += [f"| **Total revenue** | {fmt(rs_sum(M, 'fiscal_revenue'))} | {fmt(rs_sum(P, 'fiscal_revenue'))} | "
            f"{fmt(100 * (rs_sum(M, 'fiscal_revenue') or 0) / gdp) + '%' if gdp else '-'} |", "",
            "| Spending head | This period | Previous year | Share of GDP |", "|---|---:|---:|---:|"]
    out += [f"| {l} | {fmt(a)} | {fmt(b)} | {fmt(100 * a / gdp) + '%' if a and gdp else '-'} |" for l, a, b in spd if a or b]
    bal = rs_sum(M, "fiscal_balance")
    out += [f"| **Total spending** | {fmt(rs_sum(M, 'fiscal_expenditure'))} | {fmt(rs_sum(P, 'fiscal_expenditure'))} | |",
            f"| **Balance** | {fmt(bal)} | {fmt(rs_sum(P, 'fiscal_balance'))} | {fmt(100 * bal / gdp) + '%' if bal and gdp else '-'} |", "",
            f"Public debt at the end {fmt(num(rs_last(M, 'public_debt')))} (external {fmt(num(rs_last(M, 'ext_debt')))}; "
            f"Provident Fund {fmt(num(rs_last(M, 'pf_fund')))}); monetised in the period {fmt(rs_sum(M, 'monetised_this_month'))}; "
            f"external aid loans drawn {fmt(rs_sum(M, 'ext_aid_loan'))}, debt service {fmt(rs_sum(M, 'ext_debt_service'))}.\n"]
    for b in sorted((run_dir / "halts").glob("*-budget.json")) if (run_dir / "halts").exists() else []:
        d = json.loads(b.read_text(encoding="utf-8"))
        out += [f"**The draft budget at the {b.stem[:7]} halt** (12 months from {d.get('start')}): revenue {fmt(d.get('revenue'))} "
                "(" + ", ".join(f"{k.replace('rev_', '')} {fmt(v)}" for k, v in (d.get("revenue_heads") or {}).items()) + "); "
                f"spending {fmt(d.get('spending'))} (" + ", ".join(f"{k} {fmt(v)}" for k, v in (d.get("spending_heads") or {}).items())
                + f", other {fmt(d.get('spending_other'))}); deficit {fmt(d.get('deficit'))}; Plan purchases {fmt(d.get('plan_purchases'))}; "
                f"aid loans {fmt(d.get('ext_aid_loan'))}; the ration off budget {fmt(d.get('ration_sales_offbudget'))}; "
                f"cover at the end {fmt(d.get('cover_end'))} months.\n"]
    # GDP by sector
    s = sector_output(run_dir, ms)
    s0 = sector_output(prev_dir, [f"{int(ms[0][:4]) - 1}-{i:02d}" for i in range(1, 13)]) if prev_dir else None
    a = (M[ms[-1]].get("rs") or {}).get("annual_rs") or {}
    asum = lambda k: sum(num(((M[m].get("rs") or {}).get("annual_rs") or {}).get(k)) or 0.0 for m in ms)
    out += [f"**Output** at current prices {fmt(gdp)} ({pct(gdp, gdp0) if len(ms) == 12 and gdp0 else ('part year' if len(ms) < 12 else 'no comparison')} on the previous year); "
            f"real growth over 12 months {fmt(100 * num(a.get('real_growth_12m'))) + '%' if num(a.get('real_growth_12m')) is not None else '-'}; "
            f"rice {fmt(asum('rice_milled_t') or asum('rice_tonnes'))} t; remittances {fmt(asum('remittances_lakh'))}; "
            f"current account {fmt(asum('current_account_lakh'))}; inequality between cells (Gini) {fmt(num(a.get('gini_between_cells')))}.\n"]
    if s:
        tot = sum(s.values())
        out += ["| Sector | Output | Share | Change on the previous year |", "|---|---:|---:|---:|"]
        out += [f"| {SECTOR_LABELS.get(k, k)} | {fmt(v)} | {100 * v / tot:.1f}% | {pct(v, (s0 or {}).get(k)) if len(ms) == 12 else '-'} |"
                for k, v in s.items()]
        out.append("")
    out.append(by_division(M, ms))
    # Other economic figures
    o = lambda k: num(rs_last(M, k))
    out += ["**Money, prices, trade, investment (end of period unless a sum)**\n",
            "| Figure | Value |", "|---|---:|",
            f"| Consumer prices, 12-month change | {fmt(100 * o('cpi_yoy')) + '%' if o('cpi_yoy') is not None else '-'} |",
            f"| Wage index | {fmt(o('wage_index'))} |",
            f"| Bank Rate (the RBK's decided rate; Rust's internal base is one point higher) | {fmt(100 * (o('bank_rate') - 0.01)) + '%' if o('bank_rate') is not None and o('bank_rate') < 1 else fmt(o('bank_rate'))} |",
            f"| Deposit rate | {fmt(100 * o('deposit_rate')) + '%' if o('deposit_rate') is not None and o('deposit_rate') < 1 else fmt(o('deposit_rate'))} |",
            f"| Household saving rate, December | {fmt(100 * o('saving_rate')) + '%' if o('saving_rate') is not None and o('saving_rate') < 1 else fmt(o('saving_rate'))} |",
            f"| Investment (sum) | {fmt(rs_sum(M, 'investment'))} |",
            f"| Exports (sum) | {fmt(rs_sum(M, 'export_value'))} |", f"| Imports (sum) | {fmt(rs_sum(M, 'import_value'))} |",
            f"| Imports incl. Plan turnkey machinery (sum) | {fmt((rs_sum(M, 'import_value') or 0) + (rs_sum(M, 'construction_fx') or 0))} |",
            f"| Bank loans to firms, gross | {fmt(rs_money(M[ms[-1]])['bank_loans_gross_lakh'])} |",
            f"| of which funded by Reserve Bank development-credit refinance | {fmt(rs_money(M[ms[-1]])['bank_refi_lakh'])} |",
            f"| Foreign investment disbursed (sum) | {fmt(rs_sum(M, 'fdi_disbursed'))} |",
            f"| Reserves | {fmt(o('fx_reserves'))} |", f"| Reserve cover (months) | {fmt(o('reserve_cover_months'))} |",
            f"| Kerala rupees per Indian rupee | {fmt(o('fx_rate'))} |",
            f"| Unemployment %: total / educated / general | {fmt(100 * (o('unemp_total') or 0))} / {fmt(100 * (o('unemp_ed') or 0))} / {fmt(100 * (o('unemp_gen') or 0))} |",
            f"| Poverty headcount %, annual measure (A11) at the last month | {fmt(100 * (o('poverty_headline') or o('poverty_headcount') or 0))} |",
            f"| Plan projects active / stalled / mothballed | {fmt(o('projects_active'))} / {fmt(o('projects_stalled'))} / {fmt(o('projects_mothballed'))} |",
            f"| Plan additions (sum): MW / road km / school seats / hospital beds / irrigated ha | {fmt(rs_sum(M, 'plan_mw_added'))} / "
            f"{fmt(rs_sum(M, 'plan_road_km_added'))} / {fmt(rs_sum(M, 'plan_school_seats_added'))} / {fmt(rs_sum(M, 'plan_hospital_beds_added'))} / "
            f"{fmt(rs_sum(M, 'plan_irrigated_ha_added'))} |", ""]
    # Social indicators
    v = M[ms[-1]].get("vitals") or {}
    h, ed = v.get("health") or {}, v.get("education") or {}
    births = sum(num((M[m].get("vitals") or {}).get("births")) or 0 for m in ms)
    deaths = sum(num((M[m].get("vitals") or {}).get("deaths")) or 0 for m in ms)
    dp = v.get("division_pop") or {}
    ger = ed.get("ger") or {}
    out += ["**Society (end of period)**\n", "| Indicator | Value |", "|---|---:|",
            f"| Births / deaths (sum) | {fmt(births)} / {fmt(deaths)} |",
            f"| Birth rate / death rate per 1,000 | {fmt(num(h.get('cbr')))} / {fmt(num(h.get('cdr')))} |",
            f"| Infant mortality per 1,000 births / maternal per 100,000 | {fmt(num(h.get('imr')))} / {fmt(num(h.get('mmr')))} |",
            f"| Fertility (TFR) | {fmt(num(h.get('tfr')))} |",
            f"| Life expectancy men / women | {fmt(num(h.get('e0_m')))} / {fmt(num(h.get('e0_f')))} |",
            f"| Hospital beds | {fmt(num(h.get('beds')))} |",
            f"| Adult literacy | {fmt(100 * (num(v.get('literacy')) or 0))}% |",
            f"| Literacy 5+: all / women / men | {fmt(100 * (num(ed.get('lit5')) or 0))}% / {fmt(100 * (num(ed.get('lit5_f')) or 0))}% / {fmt(100 * (num(ed.get('lit5_m')) or 0))}% |",
            "| Gross enrolment, girls / boys: lower primary, upper primary, high school | " + "; ".join(
                f"{lvl} {fmt(100 * (num((ger.get(lvl) or {}).get('f')) or 0))}% / {fmt(100 * (num((ger.get(lvl) or {}).get('m')) or 0))}%"
                for lvl in ("lp", "up", "hs")) + " |",
            "| Pupils / teachers (lp, up, hs) | " + "; ".join(
                f"{fmt(num((ed.get('enrol') or {}).get(l)))} / {fmt(num((ed.get('teachers') or {}).get(l)))}" for l in ("lp", "up", "hs")) + " |",
            f"| Urban share | {fmt(100 * (num(v.get('urban_share')) or 0))}% |",
            "| Population by division (M) | " + ", ".join(f"{k.title()} {fmt((num(x) or 0) / 1e6)}" for k, x in dp.items() if num(x)) + " |",
            "| Plantations, month (t): " + ", ".join(f"{k} {fmt(num(x))}" for k, x in (v.get("plantations_t") or {}).items()) + " | |", ""]
    return "\n".join(out)


def prev_run(year: int) -> Path | None:
    c = sorted(RUNS.glob(f"v3-{year}-01_{year}-12-steer-s*"))
    return c[-1] if c else None


def last_approved(year: int) -> tuple[str | None, Path]:
    d = RUNS / "v3-approved" / f"{year - 1}-12"
    run = None
    if (d / "approved.json").exists():
        run = json.loads((d / "approved.json").read_text(encoding="utf-8")).get("run")
    return run, d / "sim.pkl"


def dated_levers(year: int) -> str:
    """Every Kingdom policy change the lever table dates in the year or next January, for the user to settle at Year Open."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import audit_year_levers as audit
        rows = [r for r in audit.audit_year_levers(year) if r["bucket"] == "kingdom" and r["status"] != "no change"]
    except Exception as e:
        return f"_(audit failed: {type(e).__name__}: {str(e)[:160]})_\n"
    if not rows:
        return "_(none)_\n"
    out = ["These are the Kingdom's own decisions dated in advance. None is canon until the user confirms or holds it (OPEN = undecided).", "",
           "| Month | Lever | Old -> new | Status |", "|---|---|---|---|"]
    out += [f"| {r['month']} | `{r['lever']}` | {audit.change_text(r['old'], r['new'])} | {r['status']} |" for r in rows]
    return "\n".join(out) + "\n"


def month_add(month: str, n: int) -> str:
    k = int(month[:4]) * 12 + int(month[5:7]) - 1 + n
    return f"{k // 12}-{k % 12 + 1:02d}"


def decisions_due(pkl: Path, start: str) -> str:
    """B3: every dated change of a `decision: user` lever in the 12 months from `start`, on the pickled table."""
    try:
        sim = load_sim(pkl)
        from kerala_sim.core_v3 import year as Y
        sys.path.insert(0, str(ROOT / "tools"))
        import audit_year_levers as audit
        Y.sync_levers(sim)
        sim.levers.hold_unconfirmed(Y.settled_before(int(start[:4])))
        settled, lv, end = audit.steer_settled(), sim.levers, month_add(start, 11)
        rows = []
        for name, v in lv.t.items():
            if v.get("decision") != "user":
                continue
            for c in v["changes"]:
                m = str(c["from"])[:7]
                if not start <= m <= end:
                    continue
                before = lv.at(name, month_add(m, -1))
                if (name, m) in settled:
                    new, status = settled[(name, m)][1], f"confirmed in steer {settled[(name, m)][0]}"
                elif c["value"] == before:
                    continue
                else:
                    new, status = c["value"], "OPEN: held until the steer sets it" if c.get("held") else "OPEN: fires unless the steer holds it"
                rows.append((m, name, audit.change_text(before, new), status))
    except Exception as e:
        return f"_(could not read the decisions: {type(e).__name__}: {str(e)[:160]})_\n"
    if not rows:
        return "_(none due)_\n"
    out = ["| Month | Lever | In force -> scheduled | Status |", "|---|---|---|---|"]
    out += [f"| {m} | `{n}` | {t} | {s} |" for m, n, t, s in sorted(rows)]
    return "\n".join(out) + "\n"


def local_polls(pkl: Path, year: int) -> str:
    """B1: the year's local-body poll (hist['local_polls']); empty when there is none."""
    try:
        p = (load_sim(pkl).state.hist.get("local_polls") or {}).get(str(year))
    except Exception as e:
        return f"_(could not read the local polls: {type(e).__name__}: {str(e)[:160]})_\n"
    if not p:
        return ""
    if not p.get("held"):
        return f"Local-body poll of {p.get('label')}: not held.\n"
    councils = ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in sorted((p.get("councils") or {}).items(), key=lambda kv: -kv[1]))
    return (f"Local-body poll of {p.get('label')}: {p.get('bodies')} bodies, {p.get('wards')} wards, turnout {100 * p.get('turnout', 0):.1f}%; "
            f"councils by party: {councils}; without a majority {p.get('no_majority')}."
            + (f"\n\n{p['text']}" if p.get("text") else "") + "\n")


def company_capacity(pkl: Path) -> dict:
    """{company id: (capacity, work in progress)} in the month after a snapshot (one Rust tick on a throwaway copy)."""
    sim = load_sim(pkl)
    from kerala_sim.core_v3 import econ_rs_core
    got: dict = {}
    orig = econ_rs_core._write

    def wrapped(s, eng, out):
        orig(s, eng, out)
        got.update({c["id"]: (float(c["capacity"]), float(c["wip"])) for c in out.get("companies") or []})
    econ_rs_core._write = wrapped
    try:
        sim.step()
    finally:
        econ_rs_core._write = orig
    return got


def completions(run_dir: Path, year: int, upto: str = "9999-12") -> str:
    """E5: what the Plan ledger commissioned in the year (to `upto`) and the companies whose installed capacity rose."""
    M = {m: x for m, x in months_of(run_dir).items() if (x.get("rs") or {}).get("out") and m.startswith(f"{year}-") and m <= upto}
    if not M:
        return "_(no months)_\n"
    ms = sorted(M)
    rows = ["| Plan asset commissioned, " + f"{ms[0]} to {ms[-1]}" + " | Amount |", "|---|---:|"]
    for k, label in (("plan_mw_added", "Power (MW)"), ("plan_road_km_added", "Roads (km)"), ("plan_school_seats_added", "School seats"),
                     ("plan_hospital_beds_added", "Hospital beds"), ("plan_irrigated_ha_added", "Irrigated land (ha)"),
                     ("plan_port_kt_added", "Port capacity (kt a year)"), ("plan_commissioned_real", "Capital commissioned (Rs lakh, cutover prices)")):
        rows.append(f"| {label} | {fmt(rs_sum(M, k))} |")
    out = "\n".join(rows) + "\n"
    snaps = run_dir / "snapshots"
    first, last = snaps / ms[0] / "sim.pkl", snaps / month_add(ms[-1], -1) / "sim.pkl"
    try:
        if not (first.exists() and last.exists()):
            return out + "\n_(company plant: snapshots missing)_\n"
        a, b = company_capacity(first), company_capacity(last)
    except Exception as e:
        return out + f"\n_(company plant: {type(e).__name__}: {str(e)[:160]})_\n"
    new = [(c, a.get(c, (0.0, 0.0))[0], v[0], v[1]) for c, v in sorted(b.items()) if v[0] > a.get(c, (0.0, 0.0))[0] * 1.005]
    if not new:
        return out + "\n_(no company's installed capacity rose)_\n"
    out += ("\nCompany plant commissioned (Rust ledger; installed capacity in each company's own units, from the second month of the span):\n\n"
            "| Company | Capacity at the start | At the end | Still in work |\n|---|---:|---:|---:|\n")
    return out + "".join(f"| {c} | {fmt(x)} | {fmt(y)} | {fmt(w)} |\n" for c, x, y, w in new)


def pack_open(year: int) -> str:
    run, pkl = last_approved(year)
    ws = (ROOT / "state" / "world-state.md").read_text(encoding="utf-8")
    state = section(ws, rf"State at 1 January {year}\b")
    ind = trend_rows(list(range(year - 4, year)))
    kick = RUNS / f"v3-kickoff-{year}-s{year}" / "summary.md"
    parts = [
        f"# Engine data pack: the opening of {year}\n",
        f"*Written by `tools/gemini_pack.py` from the approved December {year - 1} state (run `{run}`). Figures are the engines' "
        "(the Rust engine for the economy); canon is the user's.*\n",
        state.replace(f"## State at 1 January {year}", f"## 1. State at 1 January {year} (approved canon)", 1) if state else
        f"## 1. State at 1 January {year}\n_(not written yet)_\n",
        f"## 2. Trends, {year - 4} to {year - 1} (state/indicators.csv)\n", years_table(ind, list(range(year - 4, year))),
        f"## 3. Main levers in force, {year}-01\n", lever_values(pkl, f"{year}-01"),
        f"## 4. Open storylines (latest entry; touched since {year - 6}, long-range, or opened since 1945)\n", open_storylines(year),
        "## 5. The engine's flags waiting for a decision\n", engine_flags(pkl),
        f"## 5A. Scheduled Dated Levers in {year} (from audit_year_levers.py)\n", dated_levers(year),
        f"## 5B. Kingdom decisions due in the 12 months from {year}-01 (decision: user)\n", decisions_due(pkl, f"{year}-01"),
        *([f"## 5C. Third Plan & Cluster Completions, {year - 1}\n", completions(prev_run(year - 1), year - 1)] if prev_run(year - 1) else []),
        f"## 6. The economy and society in {year - 1} in detail\n",
        year_detail(prev_run(year - 1), prev_run(year - 2), str(year - 1)) if prev_run(year - 1) else "_(no run)_\n",
        f"## 7. Builds done before {year}\n", builds_status(year) or "_(see the builds file)_\n",
    ]
    opts = ROOT / "collab" / "core-v3" / "gemini" / f"options-{year}.md"
    if opts.exists():
        parts += [f"## 7A. Options for {year}, with Claude's recommendations\n", opts.read_text(encoding="utf-8") + "\n"]
    if kick.exists():
        parts += [f"## 8. The kickoff ensemble ({kick.parent.name})\n", kick.read_text(encoding="utf-8")[:4000] + "\n"]
    parts.append(REPLY_FORMAT.replace("the period's", f"{year}'s"))
    return "\n".join(parts)


def find_run(year: int) -> Path:
    cands = sorted(RUNS.glob(f"v3-{year}-01_{year}-12-steer-s*"))
    if not cands:
        sys.exit(f"no steering run for {year} in {RUNS}")
    return cands[-1]


def halt_summary(year: int, month: str, run_dir: Path, ind: list[dict], pkl: Path) -> str:
    """Section 1 of every halt pack, engine halt or planned stop: why, strain, food, the Food Corporation, open bills."""
    card = run_dir / "halts" / f"{month}.md"
    fired = section(card.read_text(encoding="utf-8"), "What fired") if card.exists() else ""
    why = [l for l in fired.splitlines() if l.startswith("- ")] or [f"- **planned stop** at {month}: no engine halt fired this month"]
    out = ["**Why the run stopped**", *why, ""]
    try:
        sim = load_sim(pkl)
        hist = sim.state.hist
        series = [x for x in (hist.get("strain") or {}).get("series", []) if x["label"] <= month]
        if series:
            s = series[-1]
            top = sorted(s["g"].items(), key=lambda kv: -kv[1])[:3]
            out.append(f"- Coalition strain risk {s['risk']:.2f} ({s['label']}; about {s['expected_revolts']:.1f} backbench revolts a division); "
                       "top grievances: " + ", ".join(f"{k} {v:.2f}" for k, v in top))
        else:
            out.append("- Coalition strain: not computed")
        food = hist.get("food_agit")
        out.append(f"- Food agitation level {food['level']:.2f}" if food else "- Food agitation level: not computed")
        from kerala_sim.core_v3.year import open_bills
        bills = [f"{t} ({kind}, {stage})" for _, t, kind, stage, _ in open_bills(sim)]
    except Exception as e:
        out.append(f"- _(could not read the sim: {type(e).__name__}: {str(e)[:120]})_")
        bills = None
    last = ind[-1] if ind else {}
    out.append(f"- Food Security Corporation: cash Rs {fmt(num(last.get('fsc_cash')))} lakh, debt Rs {fmt(num(last.get('fsc_debt')))} lakh")
    if bills is not None:
        out.append("- Open bills: " + ("; ".join(bills) or "none"))
    text = "\n".join(out) + "\n"
    if card.exists():
        text += "\n### The halt card\n\n" + re.sub(r"^#", "###", card.read_text(encoding="utf-8"), flags=re.M)
    return text


def pack_halt(year: int, month: str, run_dir: Path) -> str:
    ind = with_rs([r for r in read_csv(run_dir / "indicators.csv") if str(r.get("period", "")) <= month], [run_dir])
    snap = run_dir / "snapshots" / month / "sim.pkl"
    pkl = snap if snap.exists() else run_dir / "pause.pkl"
    earlier = [p.stem for p in (run_dir / "halts").glob("*.md") if p.stem < month]
    since = max(earlier) if earlier else None
    return "\n".join([
        f"# Engine data pack: the halt of {month}\n",
        f"*Run `{run_dir.name}`, halted at {month}. Figures are the engines'; nothing here is canon until the user answers.*\n",
        "## 1. The halt\n", halt_summary(year, month, run_dir, ind, pkl),
        f"## 2. Month by month since January {year}\n", months_table(ind),
        f"## 3. The engine's flags this year" + (f" (new since the {since} halt are marked)" if since else "") + "\n",
        engine_flags(pkl, year, since),
        "## 3A. Kingdom decisions due in the next 12 months (decision: user)\n", decisions_due(pkl, month_add(month, 1)),
        *([f"## 3B. Local-body polls\n", lp] if (lp := local_polls(pkl, year)) else []),
        "## 3C. Third Plan & Cluster Completions\n", completions(run_dir, year, month),
        f"## 4. The year so far in detail\n", year_detail(run_dir, prev_run(year - 1), f"{year} to the halt", upto=month),
        *([f"## 5. Options for this halt, with Claude's recommendation\n", opts.read_text(encoding="utf-8") + "\n"] if (opts := ROOT / "collab" / "core-v3" / "gemini" / f"options-{month}.md").exists() else []),
        HALT_FORMAT,
    ])


def pack_close(year: int, run_dir: Path) -> str:
    run_ind = with_rs(read_csv(run_dir / "indicators.csv"), [run_dir])
    try:
        ann = subprocess.run([sys.executable, str(ROOT / "tools" / "year_annual.py"), str(year)], capture_output=True, text=True,
                             encoding="utf-8", cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=600).stdout
    except Exception as e:
        ann = f"(year_annual failed: {e})"
    review = ROOT / "collab" / f"{year}-run-review.md"
    page = ROOT / "timeline" / str(year) / "_year.md"
    page_txt = page.read_text(encoding="utf-8") if page.exists() else ""
    # state/indicators.csv for the earlier years, the year's own run rows for the year (each period once)
    rows = [r for r in trend_rows(list(range(year - 3, year))) if not r.get("period", "").startswith(f"{year}-")] + run_ind
    return "\n".join([
        f"# Engine data pack: the close of {year}\n",
        f"*Run `{run_dir.name}`. Figures are the engines'; the year is canon once the user approves it.*\n",
        f"## 1. The year against the years before\n", years_table(rows, list(range(year - 3, year + 1))),
        "## 2. The year's annual table (tools/year_annual.py)\n", "```\n" + (ann or "")[:9000] + "\n```\n",
        "## 3. The run review\n", review.read_text(encoding="utf-8")[:12000] + "\n" if review.exists() else "_(not written yet)_\n",
        "## 4. The chronology\n", section(page_txt, "Chronology") or "_(not written yet)_\n",
        "## 5. The engine's flags this year\n", engine_flags(run_dir / "snapshots" / f"{year}-12" / "sim.pkl", year),
        *([f"## 5A. Local-body polls\n", lp] if (lp := local_polls(run_dir / "snapshots" / f"{year}-12" / "sim.pkl", year)) else []),
        "## 5B. Third Plan & Cluster Completions\n", completions(run_dir, year),
        "## 6. The economy and society in detail\n", year_detail(run_dir, prev_run(year - 1), str(year)),
        *([f"## 6A. Answers to Gemini's last questions, and Claude's options\n", opts.read_text(encoding="utf-8") + "\n"] if (opts := ROOT / "collab" / "core-v3" / "gemini" / f"options-{year}-12.md").exists() else []),
        CLOSE_FORMAT.format(year=year, next=year + 1),
    ])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["open", "halt", "close"])
    ap.add_argument("year", type=int)
    ap.add_argument("--month", help="halt month YYYY-MM (halt packs)")
    ap.add_argument("--run", help="run id or path (default: the year's steering run)")
    a = ap.parse_args()
    run_dir = None
    if a.kind != "open":
        run_dir = Path(a.run) if a.run and Path(a.run).exists() else (RUNS / a.run if a.run else find_run(a.year))
    if a.kind == "open":
        txt, name = pack_open(a.year), f"{a.year}-open.md"
    elif a.kind == "halt":
        if not a.month:
            sys.exit("--month YYYY-MM is required for a halt pack")
        txt, name = pack_halt(a.year, a.month, run_dir), f"{a.year}-halt-{a.month[5:]}.md"
    else:
        txt, name = pack_close(a.year, run_dir), f"{a.year}-close.md"
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / name
    out.write_text(txt, encoding="utf-8", newline="\n")
    print(f"{out.relative_to(ROOT)}  ({len(txt):,} chars)")


if __name__ == "__main__":
    main()
