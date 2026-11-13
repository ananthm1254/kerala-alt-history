"""D18 part A (D17 phase W4): India without Kerala, accounting only.

rest = India's record - the twin, series by series, for 1956 to the twin's last year, from the twin tables built by
``build_twin_year.py`` (which hold India's series beside the twin's, from the same research files, in the same units).
Rules (``sim/ENGINES.md``): A-IR-1 units made equal before subtraction (a pair that cannot be is a gap); A-IR-2 a fiscal
year counts as the calendar year it starts in, the same on both sides; A-IR-3 a difference takes the weaker grade of
its two parts and both rule ids; A-IR-4 the twin's share of India must lie in [0, 1] (an input error otherwise, never
clipped). Nothing in a run reads the output yet (shadow).

    python sim/data/build_india_rest.py          # writes processed/twin/india_rest_year.csv and india_rest_coverage.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
TWIN = HERE / "processed" / "twin"
GRADES = "ABCDE"

# name, twin source ("TERR" = the territory table, else (series, area)), factor to the India unit, India series, unit,
# scope of the twin side. Kerala-state-only rows understate the twin (Kanniyakumari, Dakshina Kannada and Udupi
# produce rubber, cashew and fish too): the scope column says so.
PAIRS = [
    ("population", "TERR:population", 1.0, "population_census", "persons", "territory"),
    ("gdp_current", "TERR:gsdp_cur_cr", 1.0, "gdp_mp_cur", "Rs crore", "territory"),
    ("remittances", "TERR:remittances_cr", 1.0, "remittances_india_annual", "Rs crore", "territory"),
    ("rubber_output", "rubber_output_kl:KL", 1000.0, "rubber_india_output_t", "t", "Kerala state"),
    ("pepper_output", "pepper_output_kl:KL", 1000.0, "pepper_india_output_t", "t", "Kerala state"),
    ("tea_output", "tea_output_kl:KL", 1000.0, "tea_india_output_t", "t", "Kerala state"),
    ("coffee_output", "coffee_output_kl:KL", 1.0, "coffee_india_output_t", "t", "Kerala state"),
    ("cardamom_output", "cardamom_output_kl:KL", 1000.0, "cardamom_nutmeg_mace_india_output_t", "t",
     "Kerala state (India side includes nutmeg and mace)"),
    ("fish_output", "fish_output_total_kl:KL", 1.0, "fish_output_total_india", "t", "Kerala state"),
    ("ilmenite_output", "ilmenite_output_kl:KL", 1.0, "ilmenite_output_india", "t", "Kerala state"),
]
GAPS = {
    "lok_sabha_seats": "the twin's seats outside Kerala state (Nagercoil, Mangalore, Udupi, part of Tenkasi) and India's total are not in the tables",
    "exports_by_good": "no yearly export series of the twin for most goods (W1: tea, coffee and fish only, India side in value)",
    "food_grain_allotment": "one benchmark only (rice_central_allotment_kt)",
    "central_taxes_raised_in_twin": "not in the research tables",
    "transfers_to_twin": "Kerala's central_taxes_and_grants_cr is in hand, India's total transfers are not",
}


def weaker(a: str, b: str) -> str:
    a, b = (a or "E")[:1], (b or "E")[:1]
    return max(a if a in GRADES else "E", b if b in GRADES else "E", key=GRADES.index)


def build(twin_dir: Path = TWIN) -> tuple[pd.DataFrame, list[str]]:
    ty = pd.read_csv(twin_dir / "twin_year.csv", keep_default_na=False)
    tt = pd.read_csv(twin_dir / "twin_territory_year.csv", keep_default_na=False)
    rows, problems = [], []
    for name, src, fac, ind, unit, scope in PAIRS:
        if src.startswith("TERR:"):
            tw = tt[tt.metric == src[5:]].rename(columns={"metric": "series"})
        else:
            s, a = src.split(":")
            tw = ty[(ty.series == s) & (ty.area == a)]
        ii = ty[(ty.series == ind) & (ty.area == "IN")]
        if tw.empty or ii.empty:
            problems.append(f"{name}: a side is missing")
            continue
        tb, ib = set(tw.basis), set(ii.basis)
        if tb != ib:
            problems.append(f"{name}: basis {sorted(tb)} against India's {sorted(ib)} (A-IR-2: kept, flagged)")
        iy = {int(r.year): r for r in ii.itertuples(index=False)}
        for r in tw.itertuples(index=False):
            y = int(r.year)
            if y not in iy or r.value in ("", None) or iy[y].value in ("", None):
                continue
            t, i = float(r.value) * fac, float(iy[y].value)
            share = t / i if i else float("nan")
            if not 0.0 <= share <= 1.0:
                problems.append(f"{name} {y}: twin share {share:.3f} outside [0, 1] (A-IR-4: an input error, not clipped)")
            rows.append({"series": name, "year": y, "unit": unit, "india": i, "twin": t, "rest": i - t,
                         "twin_share": round(share, 6), "grade": weaker(r.grade, iy[y].grade),
                         "rules": ";".join(x for x in (getattr(r, "rule", ""), iy[y].rule) if x), "scope": scope,
                         "basis": iy[y].basis})
    return pd.DataFrame(rows), problems


def main() -> None:
    d, problems = build()
    d.to_csv(TWIN / "india_rest_year.csv", index=False)
    lines = ["# India without Kerala: accounting coverage (D18 part A; built by build_india_rest.py)", "",
             f"{len(d)} rows, {d.series.nunique()} series. Grade of a row = the weaker of its two parts (A-IR-3).", "",
             "| Series | Years | Scope | Twin share 1956 / 1971 / 1991 / 2011 | Rows sourced (A-D) |", "|---|---|---|---|---|"]
    for s, g in d.groupby("series", sort=False):
        sh = {int(y): v for y, v in zip(g.year, g.twin_share)}
        pick = " / ".join(f"{100 * sh[y]:.1f}%" if y in sh else "-" for y in (1956, 1971, 1991, 2011))
        src = int((g.grade != "E").sum())
        lines.append(f"| {s} | {g.year.min()}-{g.year.max()} | {g.scope.iloc[0]} | {pick} | {src} of {len(g)} |")
    lines += ["", "## Gaps (not subtracted)"] + [f"- **{k}**: {v}" for k, v in GAPS.items()]
    lines += ["", "## Problems found"] + ([f"- {p}" for p in problems] or ["- none"])
    (TWIN / "india_rest_coverage.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"india_rest_year.csv: {len(d)} rows; {len(problems)} problems")
    for p in problems[:15]:
        print(" ", p)


if __name__ == "__main__":
    main()
