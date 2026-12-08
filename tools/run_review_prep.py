"""Deterministic pre-filter for skill run-review: writes RUN/review_prep.md (about 80 lines) with only what needs a look.

    python tools/run_review_prep.py v3-1964-01_1964-12-steer-s1964

1 steer against December; 2 month-to-month jumps; 3 dated levers that fired; 4 Acts and engine flags; 5 cross-table parity.
Reads only (apart from the report). Run from the repo root.
"""
from __future__ import annotations

import argparse
import csv
import json
import pickle
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import audit_year_levers as audit  # noqa: E402

RUNS = audit.RUNS
MAX_PER_SECTION = 18


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(x) -> str:
    if x is None:
        return "-"
    return f"{x:,.0f}" if abs(x) >= 1000 else f"{x:,.3g}"


def cap(lines: list, n: int = MAX_PER_SECTION) -> list:
    return lines if len(lines) <= n else lines[:n] + [f"- ... and {len(lines) - n} more"]


def read_csv(p: Path) -> list:
    if not p.is_file():
        return []
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_pickle(p: Path):
    if not p.is_file():
        return None
    audit._sim_paths()
    with p.open("rb") as f:
        return pickle.load(f)


def same(a, b) -> bool:
    x, y = num(a), num(b)
    if x is not None and y is not None:
        return abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y))
    return a == b


# ---------------------------------------------------------------- 1. steer against December
def steer_check(steer: dict, sim, applied: list, year: int) -> tuple[list, int]:
    """Mismatches and unapplied items only, and the number of items checked."""
    bad, n = [], 0
    status = {r.get("id"): r for r in applied}
    dec = f"{year}-12"
    latest: dict = {}                                              # (lever, month read) -> the last directive that should hold then
    for d in sorted(steer.get("directives") or [], key=lambda d: str(d.get("from", ""))):
        did = d.get("id", "?")
        kind = next((k for k in ("set_param", "adopt_flag", "cancel_scheduled", "withdraw_bill") if k in d), None)
        if not kind:
            continue
        n += 1
        r = status.get(did)
        if r is None:
            bad.append(f"- `{did}` ({kind} {d[kind]}): not in the run's applied rows")
        elif r.get("status") != "applied":
            bad.append(f"- `{did}`: {r.get('status')}: {r.get('how')}")
        elif kind == "set_param" and "value" in d:
            frm = str(d.get("from") or dec)[:7]
            latest[(d[kind], max(frm, dec))] = d
    for (param, month), d in latest.items():
        if sim is None:
            break
        if param not in sim.levers.t:
            bad.append(f"- `{d.get('id')}`: no lever `{param}` in the run's table")
        elif not same(sim.levers.at(param, month), d["value"]):
            bad.append(f"- `{d.get('id')}`: `{param}` at {month} is {audit.short(sim.levers.at(param, month))}, the steer says {audit.short(d['value'])}")
    for sh in steer.get("shocks") or []:
        v = sh.get("value") or {}
        if v.get("type") != "pinned_bill":
            continue
        n += 1
        sid = sh.get("id", "?")
        if status.get(sid, {}).get("status") != "applied":
            bad.append(f"- `{sid}` (pinned_bill): not applied")
        elif sim is not None and str(v.get("pass_by", "9999")) <= dec:
            b = sim.legislature.leg.bills.get(f"pinned-{sid}") or sim.legislature.leg.bills.get(f"v3-{sid}")
            acts = [a for a in sim.legislature.leg.acts if a.get("bill") in (f"v3-{sid}", f"pinned-{sid}")]
            if not acts and (b is None or b.status != "act"):
                bad.append(f"- `{sid}`: pinned bill due by {v.get('pass_by')} is {'missing' if b is None else b.status}")
    return bad, n


# ---------------------------------------------------------------- 2. jumps
# name: (mode, floor for the 2.5-sigma rule, size that flags on its own); mode pct = % change, abs = difference
SERIES = {"births": ("pct", 1.5, 6), "deaths": ("pct", 3, 12), "CPI": ("pct", 0.6, 2), "GDP": ("pct", 5, 15), "bank loans": ("pct", 2.5, 6),
          "reserves": ("pct", 3, 9), "cover": ("pct", 4, 10), "approval %": ("abs", 1.0, 4), "urban_share": ("abs", 0.002, 0.005),
          "unemp_ed": ("abs", 0.004, 0.012), "food_level": ("abs", 0.1, 0.25), "strain": ("abs", 0.05, 0.15)}


def series_of(months: dict) -> dict:
    """{series: {month: value}} from months.json."""
    out: dict = {k: {} for k in SERIES}
    for m, x in months.items():
        v, ind, o = x.get("vitals") or {}, x.get("indicators") or {}, (x.get("rs") or {}).get("out") or {}
        for k, val in (("births", v.get("births")), ("deaths", v.get("deaths")), ("urban_share", v.get("urban_share")),
                       ("CPI", ind.get("cpi_1939_100")), ("approval %", ind.get("govt_approval_pct")), ("GDP", o.get("nominal_gdp")),
                       ("bank loans", (o.get("banks") or {}).get("loans")), ("reserves", o.get("fx_reserves")),
                       ("cover", o.get("reserve_cover_months")), ("unemp_ed", o.get("unemp_ed"))):
            if num(val) is not None:
                out[k][m] = float(val)
    return out


def jumps(series: dict, year: int) -> list:
    """A step into a month of `year` that is large on its own, or above the floor and more than 2.5 sigma from the other steps."""
    found = []
    for name, (mode, floor, sharp) in SERIES.items():
        pts = sorted((series.get(name) or {}).items())
        steps = []
        for (_, a), (m, b) in zip(pts, pts[1:]):
            if mode == "pct" and not a:
                continue
            steps.append((m, a, b, 100 * (b / a - 1) if mode == "pct" else b - a))
        for i, (m, a, b, d) in enumerate(steps):
            if not m.startswith(str(year)) or abs(d) < floor:
                continue
            rest = [s[3] for j, s in enumerate(steps) if j != i]
            sd = statistics.pstdev(rest) if len(rest) >= 5 else None
            z = abs(d - statistics.mean(rest)) / sd if sd else 0.0
            if abs(d) >= sharp or z > 2.5:
                size = f"{d:+.1f}%" if mode == "pct" else f"{d:+.3g}"
                why = f"{z:.1f} sigma" if z > 2.5 else "sharp"
                found.append((m, f"- {m} **{name}** {fmt(a)} -> {fmt(b)} ({size}, {why})"))
    return [t for _, t in sorted(found)]


# ---------------------------------------------------------------- 3. dated levers that fired
def fired(sim, year: int) -> list:
    settled = audit.steer_settled()
    steer_rows, pre = [], {"kingdom": [], "exogenous": [], "calibration": []}
    for k, v in sim.levers.t.items():
        prev = v.get("value")
        for c in sorted(v.get("changes") or [], key=lambda c: str(c["from"])):
            m = str(c["from"])[:7]
            if m.startswith(str(year)) and c["value"] != prev:
                text = f"{k} {m[5:]}: {audit.change_text(prev, c['value'])}"
                if (k, m) in settled:
                    steer_rows.append(f"{k} {m[5:]}")
                else:
                    pre[audit.classify(k, v.get("tier"))].append(text)
            prev = c["value"]
    out = [f"- steer-applied: {len(steer_rows)} changes (checked in section 1)",
           f"- pre-dated **Kingdom** changes ({len(pre['kingdom'])}): " + ("none" if not pre["kingdom"] else "was each one decided?")]
    out += cap([f"  - {t}" for t in sorted(pre["kingdom"])], 12)
    for b in ("exogenous", "calibration"):
        names = sorted({t.split(" ")[0] for t in pre[b]})
        out.append(f"- pre-dated {b} ({len(pre[b])}): {', '.join(names[:14]) or 'none'}{' ...' if len(names) > 14 else ''}")
    return out


# ---------------------------------------------------------------- 4. Acts and flags
ACT_RX = re.compile(r"assent to the (.+?) \(Act (\d+) of (\d{4})")


def acts_and_flags(months: dict, sim, year: int) -> list:
    acts = [(t, int(n), int(y)) for m in sorted(months) for e in months[m].get("events") or []
            if (g := ACT_RX.search(str(e.get("text", "")))) for t, n, y in [g.groups()]]
    titles = Counter(t for t, _, _ in acts)
    nos = Counter((n, y) for _, n, y in acts)
    own = sorted(n for _, n, y in acts if y == year)
    gaps = sorted(set(range(own[0], own[-1] + 1)) - set(own)) if own else []
    out = [f"- {len(acts)} Acts assented ({'Acts %d to %d' % (own[0], own[-1]) if own else 'none numbered'})"]
    out += [f"- duplicate title: {t} (x{c})" for t, c in titles.items() if c > 1]
    out += [f"- duplicate number: Act {n} of {y} (x{c})" for (n, y), c in nos.items() if c > 1]
    if gaps:
        out.append(f"- numbering gaps: {', '.join(map(str, gaps[:10]))}")
    flags = [f for f in ((sim.state.hist.get("gov_flags") or []) if sim is not None else []) if str(f.get("month", "")).startswith(str(year))]
    by: dict = {}
    for f in flags:
        by.setdefault(f.get("status", "open"), []).append(f)
    out.append(f"- engine flags: {len(flags)} (" + (", ".join(f"{s} {len(v)}" for s, v in sorted(by.items())) or "none") + "; open = pending, not adopted)")
    out += cap([f"  - {f.get('status')} {f.get('month')}: {str(f.get('title', f.get('id')))[:100]}" for v in by.values() for f in v], 10)
    return out


# ---------------------------------------------------------------- 5. parity
def parity(run: Path, months: dict, year: int, state_csv: Path | None = None) -> list:
    """The same figure from the run's indicators.csv, state/indicators.csv, months.json `rs` and tools/year_annual.py."""
    run_rows = [r for r in read_csv(run / "indicators.csv") if r.get("period", "").startswith(str(year))]
    st_rows = [r for r in read_csv(state_csv or ROOT / "state" / "indicators.csv") if r.get("period", "").startswith(str(year))]
    ms = [months[m] for m in sorted(months) if m.startswith(str(year)) and (months[m].get("rs") or {}).get("out")]
    if not run_rows or not ms:
        return ["- no indicator rows or Rust months to compare"]
    ya = None
    try:
        import year_annual
        year_annual.RUNS = run.parent
        ya = year_annual.load_v3(run.name, year)
    except Exception as e:
        print(f"year_annual failed: {type(e).__name__}: {e}", file=sys.stderr)
    R = (ya or {}).get("rs") or {}
    o = lambda m: m["rs"]["out"]
    agg = lambda vals, how: None if not (v := [x for x in map(num, vals) if x is not None]) else {"sum": sum(v), "last": v[-1], "mean": sum(v) / len(v)}[how]
    checks = [  # label, column, how, rs getter, year_annual value, note
        ("nominal GDP", "econ_m_output_value_lakh", "sum", lambda m: o(m)["nominal_gdp"], (ya or {}).get("econ", {}).get("gdp_crore") and ya["econ"]["gdp_crore"] * 100, ""),
        ("exports", "export_total_lakh", "sum", lambda m: o(m)["export_value"], R.get("expo"), ""),
        ("imports", "imports_total_lakh", "sum", lambda m: o(m)["import_value"], R.get("impo"), "indicators.csv adds Plan turnkey machinery (construction_fx)"),
        ("revenue", "revenue_total_lakh", "sum", lambda m: o(m)["fiscal_revenue"], R.get("rev"), ""),
        ("deficit", "gov_deficit_lakh", "sum", lambda m: -o(m)["fiscal_balance"], None if R.get("bal") is None else -R["bal"], ""),
        ("reserves (Dec)", "ledger_rbk_reserves_lakh", "last", lambda m: o(m)["fx_reserves"], R.get("reserves"), ""),
        ("bank loans (Dec)", "bank_loans_lakh", "last", lambda m: (o(m).get("banks") or {}).get("loans"), R.get("loans"), "indicators.csv is net of the Reserve Bank's development-credit refinance"),
        ("poverty % (year mean)", "hh_poverty_pct", "mean", lambda m: 100 * o(m)["poverty_headcount"], R.get("poverty_mean"), "indicators.csv is the headline annual measure (A11); rs/year_annual use the cell headcount"),
    ]
    how_note = []
    for label, col, how, get, annual, note in checks:
        vals = {"run csv": agg([r.get(col) for r in run_rows], how), "state csv": agg([r.get(col) for r in st_rows], how),
                "rs": agg([get(m) for m in ms], how), "year_annual": num(annual)}
        if vals["state csv"] is None and col == "ledger_rbk_reserves_lakh":      # state/indicators.csv holds reserves in crore
            c = agg([r.get("reserve_rs_crore") for r in st_rows], how)
            vals["state csv"] = None if c is None else c * 100
        have = {k: v for k, v in vals.items() if v is not None}
        if len(have) > 1 and max(have.values()) - min(have.values()) > 0.005 * max(abs(v) for v in have.values()):
            how_note.append(f"- **{label}**: " + "; ".join(f"{k} {v:,.0f}" if abs(v) >= 1000 else f"{k} {v:.2f}" for k, v in have.items())
                            + (f". {note}" if note else ""))
    return how_note or ["- all eight figures agree within 0.5%"]


# ---------------------------------------------------------------- the report
def report(run: Path) -> str:
    months = json.loads((run / "months.json").read_text(encoding="utf-8"))
    year = int(max(months)[:4])
    inputs = yaml.safe_load((run / "inputs.yaml").read_text(encoding="utf-8")) if (run / "inputs.yaml").is_file() else {}
    sp = ROOT / "sim" / "steer" / f"{year}.yaml"
    steer = yaml.safe_load(sp.read_text(encoding="utf-8")) if sp.is_file() else {}
    snaps = sorted((run / "snapshots").glob(f"{year}-*/sim.pkl"))
    sim = load_pickle(snaps[-1]) if snaps else None

    series = series_of(months)
    prev = run.parent / run.name.replace(str(year), str(year - 1))
    if (prev / "months.json").is_file():                            # last December, so a January jump shows
        p = series_of(json.loads((prev / "months.json").read_text(encoding="utf-8")))
        for k in series:
            series[k] = {**{m: v for m, v in p[k].items() if m >= f"{year - 1}-01"}, **series[k]}
    for s in snaps:
        h = load_pickle(s).state.hist
        if (z := h.get("food_agit")) is not None:
            series["food_level"][s.parent.name] = float(z.get("level", 0.0))
    if sim is not None:
        series["strain"] = {x["label"]: x["risk"] for x in (sim.state.hist.get("strain") or {}).get("series", [])}

    bad, n = steer_check(steer, sim, (inputs or {}).get("steer_rows") or [], year) if steer else (["- no steer file"], 0)
    L = [f"# Review prep: {run.name}", "", f"Investigate only what is listed. Months {min(months)} to {max(months)}.", "",
         f"## 1. Steer against December ({n} items checked)"] + (cap(bad) or ["- all applied and holding"])
    L += ["", "## 2. Month-to-month jumps"] + (cap(jumps(series, year), 20) or ["- none"])
    L += ["", "## 3. Dated levers that changed value"] + (fired(sim, year) if sim is not None else ["- no snapshot"])
    L += ["", "## 4. Acts and flags"] + acts_and_flags(months, sim, year)
    L += ["", "## 5. Parity (differences over 0.5%)"] + parity(run, months, year)
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", help="run id or path")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    run = (Path(a.run) if Path(a.run).is_dir() else RUNS / a.run).resolve()
    if not (run / "months.json").is_file():
        sys.exit(f"no months.json in {run}")
    text = report(run)
    (run / "review_prep.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)
    print(f"written: {run / 'review_prep.md'} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
