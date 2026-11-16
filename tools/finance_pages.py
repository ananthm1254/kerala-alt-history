"""D22 G9 (T-0142): draft pages, indicators and band checks from the finance engines (D22 18, 17).

Runs the World from an approved World to the end of YEAR, keeping the `finance` state each month of YEAR, and writes drafts (nothing is
published without the year's approval; the engines are in shadow until D22 17's switch, so every figure here is a shadow figure):

  rbk_annual_report.md      the Reserve Bank of Kerala's Annual Report for YEAR: the economy as the Board saw it, each quarter's decision
                            with the loss terms behind it, banking (failures, inspections, branches), government borrowing, the external
                            position, the RBK's accounts, the outlook;
  largest_companies.md      the named companies by capital employed, with owners, sales, profit, listed or not;
  banks.md                  the banks with owner, seat, branches, deposits, advances, capital, and failures;
  stock_exchange.md         the Cochin Stock Exchange: the month index beside the kit's, the shares, holders, issues, crashes;
  commodity_exchange.md     the Cochin Commodity Exchange: prices against their means, stocks, open interest, corners, schemes;
  flow_of_funds.md          the year's flow-of-funds table (finance.year);
  indicators.json           the D22 18 indicators for state/indicators.csv (appended only at approval, by skill year-approve);
  bands.md                  each measure against its real band (D22 17), in, out (with the gap) or not comparable.

Usage:  python tools/finance_pages.py YYYY [--from WORLD_DIR] [--out DIR] [--fin JSON]
  --fin  a JSON dump of one month's w.state["finance"] (skips the run; the year-only pages are drafted from that month).
Default WORLD_DIR is the approved 1958 World; default OUT is sim/runs/scratch/finance-pages/YYYY (not committed).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))

DEFAULT_FROM = ROOT / "sim" / "runs" / "world-1958-01_1958-12-steer-s1958" / "world_approved"
DIVS = ["Travancore", "Cochin", "Malabar", "Canara", "the islands"]
TAG = "> **ALTERNATE HISTORY. Draft: shadow simulation output, not approved canon.** Figures are (S) from the finance engines (D22)."


# --------------------------------------------------------------------------------------------------------- collecting
def collect(year: int, world_dir: Path, start: int = 1959) -> tuple[list[dict], dict]:
    """Run the World to YEAR-12; return the 12 monthly `finance` snapshots of YEAR and the last state's other channels we read."""
    from kerala_sim import paths
    from kerala_sim.world.modes import Modes
    from kerala_sim.world.registry import load_engines
    from kerala_sim.world.runner import run as wrun
    from kerala_sim.world.state import World
    eng = [e for e in load_engines(paths.SIM / "params" / "engines.yaml") if e.key != "worldtrade"]
    w = World.load(world_dir, engines=eng, modes=Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml"))
    if year > start:
        wrun(w, f"{start}-01", f"{year - 1}-12")
    snaps = []
    for m in range(1, 13):
        lab = f"{year}-{m:02d}"
        wrun(w, lab, lab)
        snaps.append(json.loads(json.dumps(w.state.get("finance") or {}, default=float)))
    other = {"accounts_year": (w.state.get("accounts") or {}).get("year") or {}}
    return snaps, other


def last(snaps: list[dict], key: str) -> dict:
    for s in reversed(snaps):
        if s.get(key):
            return s[key]
    return {}


def gdp(other: dict) -> float:
    return sum(float(v) for v in (other.get("accounts_year", {}).get("output", {}).get("by_sector", {}) or {}).values())


# --------------------------------------------------------------------------------------------------------- indicators
def indicators(snaps: list[dict], other: dict) -> dict:
    """D22 18's indicators for the year (December values unless named)."""
    bk, hh, mk, reg, rbk = last(snaps, "banks"), last(snaps, "households"), last(snaps, "market"), last(snaps, "register"), last(snaps, "rbk")
    Y = gdp(other)
    agg = bk.get("aggregate", {})
    dep, loans = float(agg.get("deposits", 0)), float(agg.get("loans", 0))
    branches = float(bk.get("sums", {}).get("branches", 0))
    ds = hh.get("debt_shares", {})
    conc = reg.get("concentration", {})
    sbc = conc.get("share_by_class", {})
    out = {
        "fin_deposits_gdp": dep / Y if Y else None,
        "fin_credit_gdp": loans / Y if Y else None,
        "fin_credit_deposit": loans / dep if dep else None,
        "fin_bank_offices": branches,
        "fin_people_per_office": (float(hh.get("households", 0)) * 5.7 / branches) if branches and hh.get("households") else None,
        "fin_formal_share_rural_debt": sum(float(ds.get(k, 0)) for k in ("government", "coop", "bank")),
        "fin_moneylender_rate_uncapped": dict(zip(DIVS, (hh.get("rates") or {}).get("informal_uncapped", []))),
        "fin_kuri_discount": dict(zip(DIVS, (hh.get("rates") or {}).get("kuri_discount", []))),
        "fin_share_index": mk.get("index"),
        "fin_market_cap_gdp": mk.get("cap_gdp"),
        "fin_listings": mk.get("listings"),
        "fin_top10_owned": (conc.get("top_owned") or {}).get("10"),
        "fin_capital_state": sbc.get("state"),
        "fin_capital_foreign": sum(float(v) for k, v in sbc.items() if k.startswith("foreign")),
        "fin_capital_kerala_private": sbc.get("kerala_private"),
        "fin_wealth_gini": (hh.get("wealth") or {}).get("gini"),
        "fin_repression_revenue": (rbk.get("repression") or {}).get("total"),
    }
    return {k: (round(v, 5) if isinstance(v, float) else v) for k, v in out.items()}


# --------------------------------------------------------------------------------------------------------- bands (D22 17)
def bands(snaps: list[dict], other: dict, ind: dict) -> list[dict]:
    bk, hh, mk, rbk = last(snaps, "banks"), last(snaps, "households"), last(snaps, "market"), last(snaps, "rbk")
    rows = []

    def row(measure, value, lo, hi, band, source, note=""):
        if value is None:
            verdict = "not comparable"
        elif lo <= value <= hi:
            verdict = "in"
        else:
            verdict = f"out ({value - (lo if value < lo else hi):+.3g})"
        rows.append({"measure": measure, "value": value, "band": band, "verdict": verdict, "source": source, "note": note})

    row("credit-deposit ratio", ind["fin_credit_deposit"], 0.50, 0.79, "India 50-60% (1950-51) to 71-79% (1960-61); Kerala probably lower",
        "R-B1, R-BK", "the ledger's deposits and loans")
    fails = sum(1 for s in snaps for e in ((s.get("banks") or {}).get("events") or []) if e.get("kind") in ("failure", "merger", "liquidation"))
    row("bank failures in the year", float(fails), 2, 12, "canon 1952-58: 2-3 a year (10 in 1957); real Kerala 1960: 10 fewer banks", "CS, R-BK",
        "tier-A banks only: the small banks are an aggregate")
    ds = hh.get("debt_shares", {})
    row("moneylenders' share of rural debt", float(ds.get("agri_ml", 0)) + float(ds.get("prof_ml", 0)), 0.16, 0.25,
        "AIDIS Kerala 21.8% (1961-62), 16.1% (1971-72)", "R-BK")
    row("co-operatives' share of rural debt", float(ds.get("coop", 0)), 0.07, 0.26, "AIDIS Kerala 9.1% (1961-62), 25.3% (1971-72)", "R-BK")
    row("banks' share of rural debt", float(ds.get("bank", 0)), 0.03, 0.14, "AIDIS Kerala 4.0% (1961-62), 13.2% (1971-72)", "R-BK")
    row("top 10% wealth share", (hh.get("wealth") or {}).get("top10"), 0.45, 0.65, "AIRDIS 1961-62 54.6%", "R-HH-3")
    row("debt per rural household (Rs)", hh.get("debt_per_household_rs"), 200, 400, "AIRDIS 1961-62 Kerala Rs 248; R-HH-3 Rs 282", "R-HH-3")
    row("dividend yield", mk.get("dividend_yield"), 0.046, 0.056, "India 5.6% (1956) to 4.6% (1962)", "R-MK")
    row("market value / output", mk.get("cap_gdp"), 0.0, 0.065, "India about 6.5% of GNP (1980-87), lower before", "R-MK")
    dd = max((float((s.get("market") or {}).get("drawdown_12m") or 0) for s in snaps), default=None)
    row("largest 12-month fall in the index", dd, 0.0, 0.26, "RBI index -26% (1956-57), -17% (1962-63)", "R-MK", "a fall over 0.26 is out")
    br = (rbk.get("instruments") or {}).get("bank_rate")
    row("bank rate (live)", br, 0.03, 0.045, "India 3.5% (1951), 4% (1957), 4.5% (1963); Ceylon 2.5% (1950), 4% (1960)", "R-CB A1")
    pm = rbk.get("paper_market") or {}
    act = (pm.get("actual") or {}).get("borrowing") or {}
    tot = sum(float(v) for v in act.values()) if act else 0.0
    row("external share of government borrowing", float(act.get("row", 0)) / tot if tot else None, 0.096, 0.282,
        "India's Plans: 9.6% (First), 23.7% (Second), 28.2% (Third)", "R-CB C")
    return rows


# --------------------------------------------------------------------------------------------------------- pages
def fmt(x, nd=0):
    if x is None:
        return "—"
    return f"{x:,.{nd}f}"


def page_rbk(year: int, snaps: list[dict], other: dict, ind: dict) -> str:
    quarters = [s.get("rbk") for i, s in enumerate(snaps) if s.get("rbk") and (i + 1) % 3 == 0]
    rbk = last(snaps, "rbk")
    bk = last(snaps, "banks")
    L = [f"# Reserve Bank of Kerala: Annual Report for {year}", "", TAG, "",
         f"*Submitted to the Minister of Finance under the Reserve Bank of Kerala Act. Draft from run data; the Governor's name and the"
         f" Board's members are taken from canon when the page is written.*", "", "## 1. The economy as the Board saw it", ""]
    inp = rbk.get("inputs") or {}
    L += [f"- Inflation over the year: {100 * float(inp.get('inflation', 0)):.1f}%.",
          f"- Foreign exchange cover: {float(inp.get('cover', 0)):.1f} months of imports (the Board's target "
          f"{float(inp.get('cover', 0)) - float((rbk.get('gaps') or {}).get('cover', 0)):.0f}).",
          f"- Bank credit grew {100 * float(inp.get('credit_gap', 0)):+.1f} points against its trend; the banking stress index stood at"
          f" {float(inp.get('stress', 0)):.2f}.",
          f"- The government's borrowing left {100 * float(inp.get('financing', 0)):.0f}% of its deficit to the Bank.", "",
          "## 2. Decisions of the Board", "",
          "| quarter | instruments | the staff's recommendation | loss of holding | loss of the recommendation |", "|---|---|---|---|---|"]
    for q in quarters:
        sc = {d["move"]: d["loss"] for d in q.get("scored", [])}
        ins = q.get("instruments", {})
        L.append(f"| {q.get('label')} | bank rate {100 * float(ins.get('bank_rate', 0)):.1f}%, reserve ratio {100 * float(ins.get('reserve_ratio', 0)):.1f}%"
                 f" | {q.get('move', '').replace('_', ' ')} | {fmt(sc.get('hold'), 2)} | {fmt(sc.get(q.get('move')), 2)} |")
    L += ["", "The recommendations are the staff's, scored under the Act's mandate (A-FS-R1, A-FS-R2); the Board held its instruments"
          " (the finance engines are in shadow: the moves are not carried out).", "", "## 3. Banking", ""]
    agg, sums = bk.get("aggregate", {}), bk.get("sums", {})
    L += [f"- Deposits of the commercial banks: Rs {fmt(agg.get('deposits'))} lakh; advances Rs {fmt(agg.get('loans'))} lakh "
          f"(credit-deposit ratio {100 * (ind.get('fin_credit_deposit') or 0):.0f}%); holdings of government paper Rs {fmt(agg.get('paper'))} lakh.",
          f"- Offices: {fmt(sums.get('branches'))}. Banks' capital Rs {fmt(sums.get('capital'))} lakh; bad loans Rs {fmt(sums.get('bad'))} lakh.",
          f"- Small banks outside the tier: {agg.get('small_open', '—')}."]
    evs = [e for s in snaps for e in ((s.get("banks") or {}).get("events") or []) if e.get("kind") != "branches"]
    for e in evs:
        L.append(f"- {e.get('label')}: {e.get('text') or e.get('kind')} ({e.get('bank', '')}).")
    sup = [d for q in quarters for d in (q.get("supervision") or [])]
    if sup:
        L += ["", "Inspections and orders:", ""]
        for d in sup:
            what = {"inspection": "inspected", "order_connected_lending": "ordered to cut lending to its owners' companies",
                    "prompt_action": "placed under prompt corrective action"}.get(d.get("kind"), d.get("kind"))
            L.append(f"- {d.get('label')}: {d.get('bank')} {what}" + (f" ({', '.join(d['measures'])})" if d.get("measures") else "") + ".")
    pm = rbk.get("paper_market") or {}
    L += ["", "## 4. Government borrowing", "",
          f"- The government asked the market for Rs {fmt(pm.get('ask'))} lakh at a {100 * float(pm.get('coupon', 0)):.1f}% coupon"
          f" (yield {100 * float(pm.get('yield', 0)):.1f}%). The market took Rs {fmt(pm.get('raised'))} lakh; the Bank took up"
          f" Rs {fmt(pm.get('devolvement'))} lakh.",
          f"- Financial repression revenue: Rs {fmt((rbk.get('repression') or {}).get('total'))} lakh"
          f" ({100 * float((rbk.get('repression') or {}).get('share_revenue', 0)):.1f}% of revenue).", "",
          "## 5. The external position", ""]
    ext = rbk.get("external") or {}
    for lid, d in (ext.get("by_lender") or {}).items():
        if float(d.get("outstanding", 0)) > 0.5:
            L.append(f"- {lid.replace('row:', '')}: outstanding Rs {fmt(d.get('outstanding'))} lakh; interest Rs {fmt(d.get('interest'), 1)} lakh.")
    inc = rbk.get("rbk_income") or {}
    L += ["", "## 6. The Bank's accounts", "",
          f"Income from securities Rs {fmt((inc.get('income') or {}).get('securities'))} lakh and from foreign reserves"
          f" Rs {fmt((inc.get('income') or {}).get('reserves'))} lakh; costs Rs {fmt(inc.get('costs'))} lakh; surplus paid to the Treasury"
          f" Rs {fmt(inc.get('surplus_to_treasury'))} lakh.", "", "## 7. Outlook", "",
          "*To be drafted from the next year's proposal.*", ""]
    return "\n".join(L)


def page_companies(year: int, snaps: list[dict]) -> str:
    co, reg = last(snaps, "companies"), last(snaps, "register")
    acc = co.get("accounts") or {}
    integ = reg.get("integrated") or {}
    ctrl = reg.get("controller") or {}
    rows = sorted(((float(a.get("fixed", 0)) + float(a.get("working", 0)), e, a) for e, a in acc.items() if e.startswith("firm:")), reverse=True)
    L = [f"# List of the largest companies in Kerala ({year})", "", TAG, "",
         "| rank | company | controlled by | owners (cash-flow shares) | capital employed (Rs lakh) | sales | profit | dividend |", "|---|---|---|---|---|---|---|---|"]
    for i, (cap, e, a) in enumerate(rows[:40], 1):
        own = ", ".join(f"{o.split(':', 1)[1]} {100 * v:.0f}%" for o, v in sorted(integ.get(e, {}).items(), key=lambda x: -x[1]))
        by = (ctrl.get(e) or {}).get("by") or "dispersed"
        L.append(f"| {i} | [[{e.split(':', 1)[1].replace('-', ' ').title()}]] | {by.split(':', 1)[-1]} | {own} | {fmt(cap)} | {fmt(a.get('sales'))}"
                 f" | {fmt(a.get('profit'), 1)} | {fmt(a.get('dividend'), 1)} |")
    L += ["", "Names in the first column are the register's ids; the writer uses each company's canon name."]
    return "\n".join(L)


def page_banks(year: int, snaps: list[dict]) -> str:
    bk = last(snaps, "banks")
    L = [f"# List of banks in Kerala ({year})", "", TAG, "",
         "| bank | owner | division | founded | offices | deposits (Rs lakh) | advances | capital | status |", "|---|---|---|---|---|---|---|---|---|"]
    for b in sorted((bk.get("banks") or {}).values(), key=lambda x: -float(x.get("deposits", 0))):
        L.append(f"| [[{b.get('name')}]] | {str(b.get('owner', '')).split(':', 1)[-1]} | {b.get('division')} | {b.get('founded', '—')}"
                 f" | {fmt(b.get('branches'))} | {fmt(b.get('deposits'))} | {fmt(b.get('loans'))} | {fmt(b.get('capital'), 1)}"
                 f" | {'open' if b.get('alive') else 'closed'}{' (prompt action)' if b.get('prompt_action') else ''} |")
    agg = bk.get("aggregate", {})
    L += ["", f"Besides these, {agg.get('small_open', '—')} small non-scheduled banks. Co-operative deposits Rs "
          f"{fmt(agg.get('coop_deposits'))} lakh, loans Rs {fmt(agg.get('coop_loans'))} lakh."]
    return "\n".join(L)


def page_exchange(year: int, snaps: list[dict]) -> str:
    L = [f"# Cochin Stock Exchange in {year}", "", TAG, "", "| month | index | kit index | market value (Rs lakh) | trend-followers | turnover |",
         "|---|---|---|---|---|---|"]
    for s in snaps:
        m = s.get("market") or {}
        if m:
            L.append(f"| {m['label']} | {fmt(m.get('index'), 1)} | {fmt(m.get('kit_index'), 1)} | {fmt(m.get('cap'))}"
                     f" | {100 * float((m.get('mood') or {}).get('trend_share', 0)):.0f}% | {fmt(m.get('turnover_month'), 1)} |")
    m = last(snaps, "market")
    L += ["", "## Shares at the year's end", "", "| share | price (opening = 1) | market value | dividend | Cochin float |", "|---|---|---|---|---|"]
    for e, s in sorted((m.get("shares") or {}).items(), key=lambda x: -x[1]["value"]):
        L.append(f"| {s['name']} | {s['price']:.3f} | {fmt(s['value'])} | {fmt(s['dividend'], 1)} | {100 * s['float']:.0f}% |")
    L += ["", "## Holders", ""] + [f"- {k.replace('_', ' ')}: Rs {fmt(v)} lakh" for k, v in sorted((m.get("holders") or {}).items(), key=lambda x: -x[1])]
    evs = [e for s in snaps for e in ((s.get("market") or {}).get("events") or [])] + \
          [dict(i, text=f"{i['name']} raises Rs {i['raised']:.0f} lakh, oversubscribed {i['oversubscription']:.1f} times.")
           for s in snaps for i in ((s.get("market") or {}).get("issues") or [])]
    if evs:
        L += ["", "## Events", ""] + [f"- {e.get('label', '')}: {e['text']}" for e in evs]
    return "\n".join(L)


def page_commodities(year: int, snaps: list[dict]) -> str:
    L = [f"# Cochin Commodity Exchange in {year}", "", TAG, "",
         "| month | good | price / 12-month mean | traders' stock (t) | hedgers (t) | speculators (t) | top trader | open |", "|---|---|---|---|---|---|---|---|"]
    for s in snaps:
        c = s.get("commodities") or {}
        for g, v in (c.get("goods") or {}).items():
            f = v.get("futures") or {}
            L.append(f"| {c['label']} | {g.replace('_', ' ')} | {v['rel']:.2f} | {fmt(v['stock_t'])} | {fmt(f.get('oi_hedgers'))}"
                     f" | {fmt(f.get('oi_speculators'))} | {100 * float(f.get('top', 0)):.0f}% | {'yes' if f.get('open') else 'no'} |")
    evs = [e for s in snaps for e in ((s.get("commodities") or {}).get("events") or [])]
    if evs:
        L += ["", "## Events", ""] + [f"- {e['label']}: {e['text']}" for e in evs]
    return "\n".join(L)


def page_fof(year: int, snaps: list[dict]) -> str:
    y = last(snaps, "year")
    fof = y.get("flow_of_funds") or {}
    insts = sorted({k for v in fof.values() for k in (v.get("net_acquisition") or {})})
    L = [f"# Flow of funds, {year} (Rs lakh)", "", TAG, "", "| sector | saving | investment | net lending | " + " | ".join(insts) + " |",
         "|---|---|---|---|" + "---|" * len(insts)]
    for sec, v in fof.items():
        na = v.get("net_acquisition") or {}
        L.append(f"| {sec} | {fmt(v.get('saving'))} | {fmt(v.get('investment'))} | {fmt(v.get('net_lending'))} | "
                 + " | ".join(fmt(na.get(i)) for i in insts) + " |")
    return "\n".join(L)


def lint(text: str) -> list[str]:
    """page_lint's meta phrases (tools/page_lint.py META) in a draft's prose, outside the tag line and tables' id columns."""
    sys.path.insert(0, str(ROOT / "tools"))
    from page_lint import META, blank
    hits = []
    for line in text.splitlines():
        if line.startswith(">") or line.startswith("|"):
            continue
        b = blank(line)
        for rx, name in META:
            if rx.search(b):
                hits.append(f"{name}: {line[:80]}")
    return hits


def page_bands(year: int, rows: list[dict]) -> str:
    L = [f"# Finance bands, {year} (D22 17)", "", "| measure | value | verdict | band | source | note |", "|---|---|---|---|---|---|"]
    for r in rows:
        v = r["value"]
        L.append(f"| {r['measure']} | {v if v is None else round(v, 4)} | {r['verdict']} | {r['band']} | {r['source']} | {r['note']} |")
    return "\n".join(L)


def write_all(year: int, snaps: list[dict], other: dict, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    ind = indicators(snaps, other)
    rows = bands(snaps, other, ind)
    pages = {"rbk_annual_report.md": page_rbk(year, snaps, other, ind), "largest_companies.md": page_companies(year, snaps),
             "banks.md": page_banks(year, snaps), "stock_exchange.md": page_exchange(year, snaps),
             "commodity_exchange.md": page_commodities(year, snaps), "flow_of_funds.md": page_fof(year, snaps),
             "bands.md": page_bands(year, rows)}
    lints = {}
    for name, text in pages.items():
        (out / name).write_text(text + "\n", encoding="utf-8")
        if name != "bands.md":
            lints[name] = lint(text)
    (out / "indicators.json").write_text(json.dumps(ind, indent=1), encoding="utf-8")
    return {"indicators": ind, "bands": rows, "pages": sorted(pages), "lint": lints}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("year", type=int)
    ap.add_argument("--from", dest="world", default=str(DEFAULT_FROM))
    ap.add_argument("--out", default=None)
    ap.add_argument("--fin", default=None)
    ap.add_argument("--start", type=int, default=1959, help="the first year the World runs (the year after WORLD_DIR's)")
    a = ap.parse_args()
    out = Path(a.out) if a.out else ROOT / "sim" / "runs" / "scratch" / "finance-pages" / str(a.year)
    if a.fin:
        snaps, other = [json.loads(Path(a.fin).read_text(encoding="utf-8"))], {}
    else:
        snaps, other = collect(a.year, Path(a.world), a.start)
    res = write_all(a.year, snaps, other, out)
    print(f"wrote {len(res['pages'])} pages and indicators.json to {out}")
    for name, hits in res["lint"].items():
        for h in hits:
            print(f"  lint {name}: {h}")
    for r in res["bands"]:
        print(f"  {r['verdict']:<16} {r['measure']}")


if __name__ == "__main__":
    main()
