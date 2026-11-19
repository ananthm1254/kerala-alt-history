"""Long-run comparison (2026-11-20): headline December indicators of pilot runs at chosen years, and automatic flags (errors, halts, NaN,
negative stocks, a December value moving more than a factor 2 in a year). Usage (from sim/):
  python tools/longrun_table.py <a.json> <b.json> ... --years 1963,1968,1978
"""
import json, math, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
years = next((a.split("=", 1)[1] if "=" in a else sys.argv[sys.argv.index(a) + 1] for a in sys.argv[1:] if a.startswith("--years")), "1963,1968,1978")
years = [y for y in years.split(",")]
args = [a for a in args if a != ",".join(years)]
KEYS = [("econ.year", "gdp_crore"), ("econ.year", "real_growth_pct"), ("ind", "econ_growth_per_head"), ("ind", "population_m"),
        ("ind", "cpi_1939_100"), ("ind", "hh_food_share_pct"), ("ind", "hh_deprived_pct"), ("econ.year", "poverty_pct"),
        ("ind", "labour_unemployment_pct"), ("ind", "hh_saving_lakh"), ("ind", "inv_total_lakh"), ("ind", "bank_loans_lakh"),
        ("ind", "rbk_cover_months"), ("ind", "acc_current_account_lakh"), ("ind", "rice_imports_t"), ("econ.year", "remit_gdp_pct"),
        ("ind", "cap_state_mean"), ("ind", "approval"), ("ind", "politics_approval"), ("ind", "leg_acts")]
STOCKS = ("bank_loans_lakh", "rbk_cover_months", "population_m", "inv_total_lakh", "gdp_crore")


def dec(r, y, src, k):
    yr = r["years"].get(y)
    if not yr:
        return None
    if src == "ind":
        i = yr["ind"]
        return (i[sorted(i)[-1]] or {}).get(k)
    return (yr["dec"].get(src) or {}).get(k)


runs = {a.rsplit("/", 1)[-1].replace(".json", ""): json.load(open(a)) for a in args}
print("runs:", ", ".join(f"{n} ({len(r['years'])} years, errors {len(r['errors'])})" for n, r in runs.items()))
for n, r in runs.items():
    for e in r["errors"]:
        print(f"  ERROR {n} {e['year']}: {e['error'][:200]}")
    for y, v in r["years"].items():
        if v.get("halt"):
            print(f"  HALT {n} {y}: {str(v['halt'])[:160]}")
hdr = f"{'indicator':28s}" + "".join(f"{n[:9]+' '+y:>16s}" for y in years for n in runs)
print(hdr)
for src, k in KEYS:
    vals = [dec(r, y, src, k) for y in years for r in runs.values()]
    if all(v is None for v in vals):
        continue
    print(f"{k:28s}" + "".join(f"{(v if isinstance(v, (int, float)) else float('nan')):16.4g}" for v in vals))
print("\nflags:")
for n, r in runs.items():
    ys = sorted(r["years"])
    for src, k in KEYS:
        prev = None
        for y in ys:
            v = dec(r, y, src, k)
            if isinstance(v, (int, float)):
                if math.isnan(v) or math.isinf(v):
                    print(f"  {n} {y} {k}: not a number")
                elif k in STOCKS and v < 0:
                    print(f"  {n} {y} {k}: negative ({v:.4g})")
                elif prev and prev > 0 and v > 0 and (v / prev > 2 or prev / v > 2) and k not in ("real_growth_pct", "econ_growth_per_head", "acc_current_account_lakh", "leg_acts"):
                    print(f"  {n} {y} {k}: {prev:.4g} -> {v:.4g}")
                prev = v
