"""The annual-engines table for a year's `_year.md` (section "Annual engines"), read from the year's steering run and the year
before: population and vitals, literacy, the econ engine's year (GDP, real growth, income per head, poverty, budget balance,
trade), the rice harvest, plantations, capacity, development and sport. Prints Markdown; Claude adds the notes and the
comparison with the neighbours (skill year-annual).

Real growth here is total real GDP growth; income per head is GDP over the year's mean population, and real income per head
is real growth less population growth (A-EC-G1).

A second table, "National accounts", comes from the accounts engine (T-0094, D15 phase 0): the World's `accounts.year`
from 1956, and for an earlier year the same accounts rebuilt here from the run's `months.json` posts (flows only: no stocks
or welfare, which need the engine's channels). Where the econ engine holds its own figure for the same thing (reserves,
public debt, poverty, Gini) the note column shows it; the main table above still prints econ's figures until the user
decides the switch (D15 section 5).

Usage:  python tools/year_annual.py YYYY [--run RUN_ID] [--prev RUN_ID]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "sim" / "runs"
sys.path.insert(0, str(ROOT / "sim"))
from kerala_sim.world import accounts as natacc  # noqa: E402


def year_accounts(rdir: Path, S: dict, year: int) -> tuple[dict | None, str]:
    """The year's national accounts and where they came from: the World's `accounts.year`, else rebuilt from the posts."""
    got = (S.get("accounts") or {}).get("year")
    if got and str(got.get("label")) == str(year) and got.get("months") == 12:
        return got, "accounts.year"
    mj = rdir / "months.json"
    if not mj.is_file():
        return None, "none"
    data = json.loads(mj.read_text(encoding="utf-8"))
    months, prev = [], None
    for label in sorted(k for k in data if k.startswith(str(year))):
        rec = dict(data[label])
        rec["label"] = label
        months.append(natacc.month_accounts(rec, prev_reserves_lakh=prev))
        prev = (rec.get("indicators") or {}).get("ledger_rbk_reserves_lakh")
    if len(months) != 12:
        return None, "none"
    out = natacc.year_accounts(months)
    out["stocks"]["reserves_lakh"] = prev        # the ledger's December figure, from the month record
    return out, "months.json posts"


def steer_run(y: int) -> str:
    return f"v3-{y}-01_{y}-12-steer-s{y}" if y >= 1962 else f"world-{y}-01_{y}-12-steer-s{y}"       # 1962 on: Core v3 (python -m kerala_sim.core_v3.year)


def v3_months(rdir: Path, year: int) -> dict:
    """months.json of a v3 run, with the Rust month (`rs`) and `vitals` blocks. A run made before the year adapter wrote them (1962) is stepped again month by
    month from its own snapshots (`year.backfill_months`, V3-341: nothing is written into the run dir; about 5 s) when its snapshots are there."""
    mj = rdir / "months.json"
    if not mj.is_file():
        return {}
    data = json.loads(mj.read_text(encoding="utf-8"))
    mine = [k for k in data if k.startswith(str(year))]
    if mine and not all("rs" in data[k] and "vitals" in data[k] for k in mine) and (rdir / "snapshots").is_dir() and (rdir / "state.json").is_file():
        from kerala_sim.core_v3 import year as v3year
        data = v3year.backfill_months(rdir)
    return data


def rs_year(data: dict, year: int) -> dict | None:
    """The year's totals from the Rust months: Treasury, trade, debt, banks, prices (Rs lakh), or None when the months carry no Rust block."""
    ms = [data[k] for k in sorted(data) if k.startswith(str(year)) and "rs" in data[k]]
    if len(ms) != 12:
        return None
    o = lambda k: sum(m["rs"]["out"].get(k, 0.0) for m in ms)
    last = ms[-1]["rs"]
    ind = lambda k: sum(m["indicators"].get(k) or 0.0 for m in ms)
    remit = sum((m["rs"].get("annual_rs") or {}).get("remittances_lakh", 0.0) for m in ms)
    expo, impo, aid = ind("export_total_lakh"), o("import_value"), o("ext_aid_grant")
    ca = expo - (impo + o("construction_fx")) + remit + aid - o("ext_interest")      # as `annual_rs`: the turnkey machinery Plan projects pay abroad counts as imports (V3-291)
    return {"rev": o("fiscal_revenue"), "spend": o("fiscal_expenditure"), "bal": o("fiscal_balance"), "expo": expo, "impo": impo, "constr_fx": o("construction_fx"),
            "remit": remit, "ca": ca, "taxes": sum(o(k) for k in ("rev_hh_tax", "rev_sales_tax", "rev_tariff", "rev_corp_tax", "rev_excise", "rev_resid")),
            "public_debt": last["out"]["public_debt"], "ext_debt": last["out"]["ext_debt"], "reserves": last["out"]["fx_reserves"],
            "deposits": last["out"]["banks"].get("deposits"), "loans": last["out"]["banks"].get("loans"), "bank_equity": last["out"]["banks"].get("equity"),
            "real_gdp": o("real_gdp"), "cpi_rel_dec": last["out"]["cpi"], "gini": (last.get("annual_rs") or {}).get("gini_between_cells"),
            "rice_t": sum((m["rs"].get("annual_rs") or {}).get("rice_tonnes") or 0.0 for m in ms),
            "rice_milled_t": sum((m["rs"].get("annual_rs") or {}).get("rice_milled_t") or 0.0 for m in ms),
            "unemp_mean": 100.0 * sum(m["rs"]["out"]["unemp_total"] for m in ms) / 12.0, "poverty_mean": 100.0 * sum(m["rs"]["out"]["poverty_headcount"] for m in ms) / 12.0,
            "poverty_dec": 100.0 * ms[-1]["rs"]["out"]["poverty_headcount"]}


def rs_accounts(R: dict, b: dict | None, gdp_lakh: float | None) -> dict:
    """The national-accounts table's shape (`accounts_table`) filled from the Rust year; entries the Rust engine has no figure for stay absent."""
    return {"external": {"exports": R["expo"], "imports": R["impo"], "imports_incl_machinery": R["impo"] + R["constr_fx"], "trade_balance": R["expo"] - R["impo"], "remittances": R["remit"], "current_account": R["ca"]},
            "government": {"revenue_total": R["rev"], "spending_total": R["spend"], "net_lending": R["bal"]},
            "stocks": {"reserves_lakh": R["reserves"], "debt_domestic": R["public_debt"] - R["ext_debt"], "debt_external": R["ext_debt"], "bank_deposits": R["deposits"], "bank_loans": R["loans"]},
            "welfare": {"december": {"gini": R["gini"], "poverty_pct": R["poverty_dec"]}, "mean": {"unemployment_pct": R["unemp_mean"]}, "annual": {"poverty_pct": R["poverty_mean"]}}}


def load_v3(run: str, year: int) -> dict | None:
    """A Core v3 run dir (no world.json): indicators.csv, and under econ_rs.mode 2 the Rust month's outputs and v3's education and health reporters from
    months.json (V3-341, 1963 builds A13). A figure with no v3 owner shows as a dash."""
    rdir = RUNS / run
    if not (rdir / "indicators.csv").is_file():
        return None
    rows = [r for r in csv.DictReader((rdir / "indicators.csv").open(encoding="utf-8")) if r["period"].startswith(str(year))]
    num = lambda r, k: float(r[k]) if r.get(k) not in (None, "") else None
    pops = [num(r, "population_m") for r in rows if num(r, "population_m") is not None]
    out_lakh = sum(num(r, "econ_m_output_value_lakh") or 0.0 for r in rows)
    last = rows[-1] if rows else {}
    data = v3_months(rdir, year)
    R = rs_year(data, year)
    vit = [data[k]["vitals"] for k in sorted(data) if k.startswith(str(year)) and "vitals" in data[k]]
    full = len(rows) == 12
    gdp_crore = out_lakh / 100.0 if full else None
    econ = {"gdp_crore": gdp_crore, "poverty_pct": num(last, "hh_poverty_pct"), "unemployment_pct": num(last, "labour_unemployment_pct")}
    cpi_dec = num(last, "cpi_1939_100") if rows else None
    pm = sum(pops) / len(pops) if pops else None
    births = deaths = cbr = cdr = lit = urban = None
    lit_rows, plant, cap = [], {}, {}
    if len(vit) == 12:
        births, deaths = sum(v["births"] for v in vit), sum(v["deaths"] for v in vit)
        if pm:
            cbr, cdr = births / (pm * 1e6) * 1000.0, deaths / (pm * 1e6) * 1000.0
        v = vit[-1]
        lit = v.get("literacy")
        urban = 100.0 * v["urban_share"] if v.get("urban_share") is not None else None
        ed, he = v.get("education") or {}, v.get("health") or {}
        lit_rows = [{"division": "women 5+", "lit_total": ed["lit5_f"]}, {"division": "men 5+", "lit_total": ed["lit5_m"]}] if "lit5_f" in ed else []
        plant = {k: x for k, x in (v.get("plantations_t") or {}).items()}
        cap = {"teachers": sum((ed.get("teachers") or {}).values()) or None, "beds": he.get("beds"), "roads": None}
    if R and gdp_crore:
        g = gdp_crore * 100.0
        econ.update({"tax_gdp_pct": 100 * R["taxes"] / g, "overall_gdp_pct": 100 * R["bal"] / g, "debt_gdp_pct": 100 * R["public_debt"] / g,
                     "exports_gdp_pct": 100 * R["expo"] / g, "imports_gdp_pct": 100 * R["impo"] / g, "ca_gdp_pct": 100 * R["ca"] / g,
                     "reserves": R["reserves"] / 100.0, "gini": R["gini"], "cpi_note": f"consumer index December {cpi_dec:,.1f} (1939 = 100)" if cpi_dec else "", "poverty_pct": R["poverty_mean"], "unemployment_pct": R["unemp_mean"]})
    acc = rs_accounts(R, None, None) if R else None
    acc_src = "Rust month outputs (months.json rs)" if R else None
    if acc is None:
        acc, acc_src = year_accounts(rdir, {}, year)
    return {"acc": acc, "acc_src": acc_src, "rs": R, "pop_dec": pops[-1] if pops else None, "pop_mean": pm, "cbr": cbr, "cdr": cdr, "births": births, "deaths": deaths,
            "literacy": lit, "lit_rows": lit_rows, "econ": econ, "rice": ({"rice (Rust paddy x milling ratio, A6)": R["rice_milled_t"]} if R.get("rice_milled_t") else {"paddy (Rust; rice about two thirds, A6)": R["rice_t"]}) if R and R["rice_t"] else {}, "urban": urban if urban is not None else last.get("urban_share_pct"),
            "plant": plant, "cap": cap, "pipeline": {}, "dev_projects": None, "dev_jobs": None, "sport": {}, "vitals": vit}


def load(run: str, year: int) -> dict | None:
    rdir = RUNS / run
    if run.startswith("v3-"):
        return load_v3(run, year)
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
    dyl = (((S.get("demography") or {}).get("year_log") or {}).get(str(year)) or {})
    if vit.get("source") == "demography" and dyl.get("births") is not None and pops:     # A-DM2-12: the year's own totals from demography
        b, d = float(sum(dyl["births"])), float(sum(dyl["deaths"]))
        pm = sum(pops) / len(pops) * 1e6
        vit = {"cbr": b / pm * 1000.0, "cdr": d / pm * 1000.0, "births": b, "deaths": d}
    cap = ((S.get("capacity") or {}).get("stocks") or {})
    plant = ((S.get("plantations") or {}).get("output") or {}).get("tonnes") or {}
    last = rows[-1] if rows else {}
    acc, acc_src = year_accounts(rdir, S, year)
    return {"acc": acc, "acc_src": acc_src,
            "pop_dec": pops[-1] if pops else None, "pop_mean": sum(pops) / len(pops) if pops else None,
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
    nr = "no v3 owner under the Rust engine" if a.get("rs") else ""
    lines = [f"| Engine | {y - 1} | {y} | Note |", "|---|---:|---:|---|",
             f"| Population, December (M) | {f(b.get('pop_dec'), '{:.2f}')} | **{f(a['pop_dec'], '{:.2f}')}** | mean for the year {f(a['pop_mean'], '{:.2f}')} M |",
             f"| Birth rate / death rate, per 1,000 | {f(b.get('cbr'))} / {f(b.get('cdr'))} | **{f(a['cbr'])} / {f(a['cdr'])}** | births {f(a['births'], '{:,.0f}')}, deaths {f(a['deaths'], '{:,.0f}')} |",
             f"| Adult literacy | {f((b.get('literacy') or 0) * 100 if b.get('literacy') else None)}% | **{f(a['literacy'] * 100 if a['literacy'] else None)}%** | "
             + ", ".join(f"{r['division'].title()} {r['lit_total'] * 100:.1f}%" for r in a["lit_rows"]) + " |",
             f"| Urban share | {f(b.get('urban'))}% | **{f(a['urban'])}%** | |",
             f"| GDP, current prices (Rs crore) | {f(eb.get('gdp_crore'))} | **{f(ea.get('gdp_crore'))}** | {ea['cpi_note'] if ea.get('cpi_note') else 'econ price level ' + f(eb.get('cpi'), '{:.3f}') + ' to ' + f(ea.get('cpi'), '{:.3f}')} |",
             f"| Real growth (total, chained) | {f(eb.get('real_growth_pct'), '{:.2f}')}% | **{f(ea.get('real_growth_pct'), '{:.2f}')}%** | {ea.get('real_growth_note', '')} |",
             f"| Real income per head | — | **{f(real_head * 100 if real_head is not None else None, '{:+.1f}')}%** | population growth {f(popg * 100 if popg is not None else None, '{:.2f}')}% |",
             f"| Income per head, current prices (Rs) | {f(head_b, '{:,.0f}')} | **{f(head_a, '{:,.0f}')}** | GDP over mean population |",
             f"| Poverty headcount | {f(eb.get('poverty_pct'))}% | **{f(ea.get('poverty_pct'))}%** | |",
             f"| Workers (thousand) | {f(eb.get('workers_k'), '{:,.0f}')} | **{f(ea.get('workers_k'), '{:,.0f}')}** | {nr} |",
             f"| Tax / GDP | {f(eb.get('tax_gdp_pct'), '{:.2f}')}% | **{f(ea.get('tax_gdp_pct'), '{:.2f}')}%** | |",
             f"| Overall budget balance / GDP | {f(eb.get('overall_gdp_pct'), '{:.2f}')}% | **{f(ea.get('overall_gdp_pct'), '{:.2f}')}%** | debt {f(ea.get('debt_gdp_pct'))}% of GDP |",
             f"| Exports / imports, % of GDP | {f(eb.get('exports_gdp_pct'))} / {f(eb.get('imports_gdp_pct'))} | **{f(ea.get('exports_gdp_pct'))} / {f(ea.get('imports_gdp_pct'))}** | current account {f(ea.get('ca_gdp_pct'), '{:.2f}')}% |",
             f"| Plantations, % of GDP | {f(eb.get('va_plantations'))} | **{f(ea.get('va_plantations'))}** | {nr}; output in tonnes below |",
             f"| Rice harvest (t) | {f(rice_b or None, '{:,.0f}')} | **{f(rice_a or None, '{:,.0f}')}** | "
             + ", ".join(f"{k} {v:,.0f}" for k, v in a["rice"].items()) + " |",
             f"| Rubber / tea / coffee output (t, December) | "
             + " / ".join(f((b.get('plant') or {}).get(c), '{:,.0f}') for c in ("rubber", "tea", "coffee")) + " | **"
             + " / ".join(f(a["plant"].get(c), "{:,.0f}") for c in ("rubber", "tea", "coffee")) + "** | |",
             f"| Teachers / hospital beds / road miles | "
             + " / ".join(f((b.get('cap') or {}).get(c), '{:,.0f}') for c in ("teachers", "beds", "roads")) + " | **"
             + " / ".join(f(a["cap"].get(c), "{:,.0f}") for c in ("teachers", "beds", "roads")) + "** | pipeline: "
             + ", ".join(f"{c} {v:,.0f}" for c, v in a["pipeline"].items()) + " |",
             f"| Development projects open / jobs | {f(b.get('dev_projects'), '{:.0f}')} / {f(b.get('dev_jobs'), '{:,.0f}')} | **{f(a['dev_projects'], '{:.0f}')} / {f(a['dev_jobs'], '{:,.0f}')}** | {nr} |"]
    sp = a["sport"]
    if sp:
        ch = sp.get("championship") or {}
        lg = sp.get("league") or {}
        top = (lg.get("table") or [[None]])[0][0]
        lines += ["", f"Sport (state at December): inter-division final {ch.get('final', '—')} at {ch.get('venue', '—')}; "
                      f"league {lg.get('season', '—')} led by {top or '—'}."]
    return "\n".join(lines)


def accounts_table(y: int, a: dict, b: dict | None) -> str:
    """The national accounts of the year (Rs lakh), with the econ engine's own figure in the note where the two differ."""
    b = b or {}
    A, B = a.get("acc"), b.get("acc") or {}
    if not A:
        return ""
    ea = a["econ"]
    gdp_lakh = ea.get("gdp_crore") * 100 if ea.get("gdp_crore") else None

    def g(acc, *path):
        cur = acc
        for part in path:
            cur = cur.get(part) if isinstance(cur, dict) else None
        return cur

    def row(name, path, fmt="{:,.0f}", note=""):
        return f"| {name} | {f(g(B, *path), fmt)} | **{f(g(A, *path), fmt)}** | {note} |"

    def pct(x):
        return f"{f(100 * x / gdp_lakh, '{:.1f}')}% of GDP" if x is not None and gdp_lakh else ""

    debt = (g(A, "stocks", "debt_domestic") or 0) + (g(A, "stocks", "debt_external") or 0)
    lines = [f"National accounts (Rs lakh; {y}: {a.get('acc_src')}; {y - 1}: {b.get('acc_src', '—')})", "",
             f"| Account | {y - 1} | {y} | Note |", "|---|---:|---:|---|",
             row("Exports", ("external", "exports"), note=pct(g(A, "external", "exports"))),
             row("Imports", ("external", "imports"), note=pct(g(A, "external", "imports"))),
             row("Imports incl. Plan turnkey machinery", ("external", "imports_incl_machinery"), note="the current account's figure"),
             row("Trade balance", ("external", "trade_balance")),
             row("Remittances", ("external", "remittances")),
             row("Current account", ("external", "current_account"), note=f"owner: accounts; econ's planned figure {f(ea.get('ca_gdp_pct'), '{:.2f}')}% of GDP; realised {pct(g(A, 'external', 'current_account'))}"),
             row("Capital account", ("external", "capital_account"), note="v3 years: derived, the change in reserves less the current account (carries the cutover's reserve restatement)" if a.get("rs") else ""),
             row("Change in reserves", ("external", "reserves_change"), note="from the second month the accounts cover"),
             row("Government revenue", ("government", "revenue_total"), note=pct(g(A, "government", "revenue_total"))),
             row("Government spending", ("government", "spending_total"), note=pct(g(A, "government", "spending_total"))),
             row("Government net lending", ("government", "net_lending"), note=f"owner: accounts; econ's planned overall balance {f(ea.get('overall_gdp_pct'), '{:.2f}')}% of GDP; realised {pct(g(A, 'government', 'net_lending'))}"),
             row("Household balance (receipts less payments posted)", ("income", "household_balance"), note="no v3 owner under the Rust engine" if A.get("income") is None else "consumption is not posted (D15 phase 1)"),
             row("RBK reserves, December", ("stocks", "reserves_lakh"), note=f"owner: ledger; econ's own (synced each January from 1958): {f(ea.get('reserves') * 100 if ea.get('reserves') is not None else None, '{:,.0f}')}"),
             row("Public debt, domestic", ("stocks", "debt_domestic")),
             row("Public debt, external", ("stocks", "debt_external"), note=(f"total {pct(debt)}; econ: {f(ea.get('debt_gdp_pct'))}% of GDP" if debt else "")),
             row("Bank deposits / loans", ("stocks", "bank_deposits"), note=f"loans to firms, gross {f(g(A, 'stocks', 'bank_loans'), '{:,.0f}')}"),
             (row("Poverty, cells (12-month mean, %)", ("welfare", "annual", "poverty_pct"), "{:.1f}", f"December {f(g(A, 'welfare', 'december', 'poverty_pct'))}; series break from 1955 (the year page uses the mean); econ: {f(ea.get('poverty_pct'))}")
              if g(A, "welfare", "annual", "poverty_pct") is not None else
              row("Poverty, cells (December, %)", ("welfare", "december", "poverty_pct"), "{:.1f}", f"year mean {f(g(A, 'welfare', 'mean', 'poverty_pct'))}; econ: {f(ea.get('poverty_pct'))}")),
             row("Gini, cells (December)", ("welfare", "december", "gini"), "{:.3f}", f"econ: {f(ea.get('gini'), '{:.3f}')}"),
             row("Unemployment, labour engine (year mean, %)", ("welfare", "mean", "unemployment_pct"), "{:.1f}", f"econ: {f(ea.get('unemployment_pct'))}")]
    return "\n".join(lines)


def chain_rs(cur: dict, prev: dict | None) -> None:
    """Quantities that need last year's figure: real growth (the Rust real GDP, when both years are on the Rust engine), real income per head's note, and the
    balance-of-payments identity for the capital account (the change in reserves less the current account)."""
    R = cur.get("rs")
    if not R:
        return
    ea = cur["econ"]
    P = (prev or {}).get("rs")
    if P and P["real_gdp"] > 0:
        ea["real_growth_pct"] = 100.0 * (R["real_gdp"] / P["real_gdp"] - 1.0)
    else:
        ea["real_growth_note"] = "n/a: the cutover breaks the price index (World 1961 against v3 1962; run review R5, R6)"
    prev_res = (((prev or {}).get("acc") or {}).get("stocks") or {}).get("reserves_lakh")
    if prev_res is not None and cur.get("acc"):
        d = R["reserves"] - float(prev_res)
        cur["acc"]["external"]["reserves_change"] = d
        cur["acc"]["external"]["capital_account"] = d - R["ca"]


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
    chain_rs(cur, prev)
    print(f"Source: `{a.run or steer_run(a.year)}` against `{a.prev or steer_run(a.year - 1)}`\n")
    print(table(a.year, cur, prev))
    acc = accounts_table(a.year, cur, prev)
    if acc:
        print("\n" + acc)


if __name__ == "__main__":
    main()
