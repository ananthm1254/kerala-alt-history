"""Table of the growth probe (tools/miracle_probe.py). Run from sim/: python tools/miracle_table.py backtests/miracle-1960-66 B L T LT"""
import json, sys
from pathlib import Path
d, scens = Path(sys.argv[1]), sys.argv[2:]
ROWS = [("real growth %", "econ.year", "real_growth_pct"), ("GDP Rs crore", "econ.year", "gdp_crore"),
        ("investment % GDP", "econ.year", "investment_share"), ("revenue % GDP", "econ.year", "revenue_gdp_pct"),
        ("tax % GDP", "econ.year", "tax_gdp_pct"), ("overall balance % GDP", "econ.year", "overall_gdp_pct"),
        ("debt % GDP", "econ.year", "debt_gdp_pct"), ("exports % GDP", "econ.year", "exports_gdp_pct"),
        ("current account % GDP", "econ.year", "ca_gdp_pct"), ("modern mfg VA", "econ.year", "va_modern_mfg"),
        ("CPI", "econ.year", "cpi"), ("unemployment % (econ)", "econ.year", "unemployment_pct"),
        ("unemployment (labour)", "labour.month", "unemployment_rate"), ("poverty % (econ)", "econ.year", "poverty_pct"),
        ("poverty % (cells, Dec)", "households.month", "poverty_pct"), ("hh income Rs lakh/m", "households.month", "income_lakh"),
        ("hh consumption Rs lakh/m", "households.month", "consumption_lakh"), ("RBK cover months", "rbk.sheet", "cover_months"),
        ("RBK reserves Rs lakh", "rbk.sheet", "reserves_lakh"), ("bank deposits", "finance.banks.sums", "deposits"),
        ("bank loans", "finance.banks.sums", "loans"), ("approval", "politics.approval", "approval")]
data = {}
for s in scens:
    p = d / f"{s}.json"
    if p.is_file():
        data[s] = json.load(open(p))
years = sorted({int(y) for r in data.values() for y in r["years"]})
for s, r in data.items():
    if r.get("errors"):
        print(f"{s}: ERROR {r['errors'][0]['year']}: {r['errors'][0]['error'][:300]}")
for lab, ch, k in ROWS:
    print(f"\n{lab}")
    print("| scen | " + " | ".join(str(y) for y in years) + " |")
    for s, r in data.items():
        vals = []
        for y in years:
            v = (((r["years"].get(str(y)) or {}).get("dec") or {}).get(ch) or {}).get(k)
            if isinstance(v, (int, float)):
                v = v * 100 if (k == "investment_share" or (k == "unemployment_rate" and v < 1)) else v
                vals.append(f"{v:,.1f}" if abs(v) < 1e5 else f"{v:,.0f}")
            else:
                vals.append("-")
        print(f"| {s} | " + " | ".join(vals) + " |")
