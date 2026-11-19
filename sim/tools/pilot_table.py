import json, sys
r = json.load(open(sys.argv[1]))
E = ["gdp_crore", "real_growth_pct", "poverty_pct", "unemployment_pct", "cpi", "debt_gdp_pct", "remit_gdp_pct", "ca_gdp_pct", "investment_share", "gini"]
I = ["demog_pop_m", "bank_loans_lakh", "hh_poverty_pct_12m", "hh_food_share_pct", "cpi_yoy", "govt_approval_pct", "rbk_cover_months", "unrest", "bank_failures", "firms_hurdle", "exch_index", "labour_unemployment_pct", "rice_stock_months"]
print("year " + " ".join(f"{e[:9]:>9}" for e in E + I))
for y, v in r["years"].items():
    ey = v["dec"].get("econ.year", {})
    last = v["ind"][sorted(v["ind"])[-1]] or {}
    row = [ey.get(e) for e in E] + [last.get(i) for i in I]
    print(y, " ".join(f"{x:9.3g}" if isinstance(x, (int, float)) else f"{str(x)[:9]:>9}" for x in row), "halt" if v.get("halt") else "", len(v.get("forks", []) or []))
print("errors:", [(e["year"], e["error"][:160]) for e in r["errors"]])
print("timing:", r["timing"])
