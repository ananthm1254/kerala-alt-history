"""D17 W1: make the `twin_year` table from the sourced research rows (T-0118) and fill the gaps (design D17 section 4.2, A-WD13).

Input   sim/data/manual/twin_year.csv, sim/data/manual/twin_persons.csv, sim/params/twin_fill.yaml
Output  sim/data/processed/twin/twin_year.csv         every series, every year from first_year to last_year (plus the sourced benchmarks before)
        sim/data/processed/twin/twin_territory_year.csv   the Kingdom's territory (Kerala + Kanniyakumari + Shenkottai + Dakshina Kannada + Udupi + Lakshadweep)
        sim/data/processed/twin/twin_year_dropped.csv    each row left out, with the reason
        sim/data/processed/twin/twin_persons.csv         the persons list with a territory flag
        sim/data/processed/twin/twin_coverage.md         the coverage report
Grades: A, B, C = a figure read from a source (kept as the research graded it); D = arithmetic on sourced figures (a share times a national total);
E = estimate, always with the id of the rule that made it (A-WD-* in sim/ENGINES.md). Run: python sim/data/build_twin_year.py
"""
from __future__ import annotations

import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
import yaml

SIM = Path(__file__).resolve().parents[1]
SRC = SIM / "data" / "manual" / "twin_year.csv"
PERSONS = SIM / "data" / "manual" / "twin_persons.csv"
CFG_PATH = SIM / "params" / "twin_fill.yaml"
OUT = SIM / "data" / "processed" / "twin"
RANK = {"A": 0, "B": 1, "C": 2, "D": 1.5}
CONV = {("ha", "'000 ha"): 1e-3, ("t", "'000 t"): 1e-3, ("Rs crore", "Rs lakh"): 100.0, ("Rs lakh", "Rs crore"): 0.01,
        ("per cent of GSDP", "per cent"): 1.0, ("per cent", "per cent of GSDP"): 1.0, ("percent", "per cent"): 1.0,
        ("percent of India merchandise exports", "percent of India exports"): 1.0, ("percent of India exports", "percent of India merchandise exports"): 1.0}


def cfg() -> dict:
    return yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))


def parse_label(label: str, c: dict):
    """(year or None, basis, rule). A-WD-L1 labels; a fiscal label 'YYYY-YY' stands for the year it starts (A-WD-S2)."""
    s = str(label).strip()
    m = re.fullmatch(r"(\d{4})-(\d{2}|\d{4})", s)
    if m:
        return int(m.group(1)), "fy", ""
    if re.fullmatch(r"\d{4}", s):
        return int(s), "cy", ""
    if s in c["labels"]:
        y = c["labels"][s]
        return (None if y is None else int(y)), "cy", "A-WD-L1"
    return None, "cy", ""


def edition(source: str) -> int:
    m = re.search(r"es(\d{4}|\d{2})-", source or "")
    if not m:
        return 0
    n = int(m.group(1))
    return n if n > 1000 else (1900 + n if n >= 50 else 2000 + n)


def base_year(note: str):
    m = re.search(r"[Bb]ase:? ?(?:year )?(\d{4})-\d{2,4}", note or "")
    return int(m.group(1)) if m else None


# ------------------------------------------------------------------ cleaning
def clean(c: dict):
    raw = pd.read_csv(SRC, dtype=str, keep_default_na=False)
    raw["idx"] = range(len(raw))
    dropped: list[dict] = []
    last = int(c["last_year"])

    def drop(r, why):
        dropped.append({"series": r["series"], "area": r["area"], "year": r["year"], "value": r["value"], "reason": why})

    keep = []
    for r in raw.to_dict("records"):
        if r["series"] in c["drop_series"]:
            drop(r, "not a yearly number (text range or period total)")
            continue
        if any(d["series"] == r["series"] and d["year"] == r["year"] and d["value"] == r["value"] for d in c["drop"]):
            drop(r, "printing error on the source page (T-0118 review)")
            continue
        y, basis, lrule = parse_label(r["year"], c)
        if y is None:
            drop(r, "label with no year")
            continue
        if y > last:
            drop(r, f"after the last year ({last})")
            continue
        try:
            v = float(r["value"])
        except ValueError:
            drop(r, "value is not a number")
            continue
        r.update(y=y, basis=basis, lrule=lrule, v=v)
        keep.append(r)
    # units: one canonical unit per series and area (the commonest); convert by an exact factor (A-WD-U1)
    units: dict = defaultdict(Counter)
    for r in keep:
        units[(r["series"], r["area"])][r["unit"]] += 1
    out = []
    for r in keep:
        canon = units[(r["series"], r["area"])].most_common(1)[0][0]
        if r["unit"] != canon:
            f = CONV.get((r["unit"], canon))
            if f is None:
                drop(r, f"unit {r['unit']!r} against {canon!r}: no conversion")
                continue
            r["v"] *= f
            r["urule"] = "A-WD-U1"
            r["unit"] = canon
        out.append(r)
    return out, dropped


def dedupe(rows: list[dict], c: dict, dropped: list[dict], keyfn):
    groups: dict = defaultdict(list)
    for r in rows:
        groups[keyfn(r)].append(r)
    res = []
    for k, g in groups.items():
        pref = [p for p in c["prefer"] if p["series"] == g[0]["series"] and str(p["year"]) == str(g[0]["y"])]
        if pref and pref[0].get("drop"):
            for r in g:
                dropped.append({"series": r["series"], "area": r["area"], "year": r["year"], "value": r["value"], "reason": "conflicting source not taken (choice)"})
            continue
        if len(g) > 1 and pref:
            hit = [r for r in g if pref[0]["contains"] in r["source"]]
            g = hit + [r for r in g if r not in hit]
            best = g[0]
        else:
            best = sorted(g, key=lambda r: (RANK.get(r["grade"], 3), -edition(r["source"]), -r["idx"]))[0] if len(g) > 1 else g[0]
        for r in g:
            if r is not best:
                dropped.append({"series": r["series"], "area": r["area"], "year": r["year"], "value": r["value"],
                                "reason": "duplicate key, other row kept (A-WD-D1)" + ("" if abs(r["v"] - best["v"]) < 1e-9 else f"; kept value {best['v']:g}")})
        res.append(best)
    return res


# ------------------------------------------------------------------ chaining of constant-price bases
def chain(rows: list[dict], c: dict):
    """rows of one chained series and area, with 'base' set. Returns rows on the latest base."""
    bases = sorted({r["base"] for r in rows})
    byb = {b: {r["y"]: r for r in rows if r["base"] == b} for b in bases}
    cur = {y: dict(r, rule=r.get("lrule", "")) for y, r in byb[bases[-1]].items()}
    for b in reversed(bases[:-1]):
        old = byb[b]
        ov = sorted(y for y in old if y in cur and old[y]["v"] > 0)
        if ov:
            ratios = sorted(cur[y]["v"] / old[y]["v"] for y in ov)
            ratio, rule, grade = ratios[len(ratios) // 2], "A-WD-C1", None
        else:
            first_new = min(cur)
            lastold = max(old)
            g = (cur[first_new + 1]["v"] / cur[first_new]["v"]) if (first_new + 1) in cur else 1.0
            ratio = cur[first_new]["v"] / (g ** (first_new - lastold)) / old[lastold]["v"]
            rule, grade = "A-WD-C2", "E"
        for y, r in old.items():
            if y in cur:
                continue
            cur[y] = dict(r, v=r["v"] * ratio, rule=rule, grade=grade or r["grade"], note=(r.get("note", "") + f" [rebased to base {bases[-1]} x{ratio:.5g}]").strip())
    return list(cur.values())


# ------------------------------------------------------------------ filling
def interp(bm: dict, y: int, method: str, extrap: int, ref=None):
    """Value and rule id for year y not in bm, or None."""
    ys = sorted(bm)
    if method == "none" or not ys or (len(ys) < 2 and method != "hold"):
        return None
    lo = [k for k in ys if k < y]
    hi = [k for k in ys if k > y]
    lo, hi = (lo[-1] if lo else None), (hi[0] if hi else None)
    if method == "step":
        return (bm[lo], "A-WD-F5") if lo is not None else None
    if method == "hold":
        k = lo if lo is not None and (hi is None or y - lo <= hi - y) else hi
        return bm[k], "A-WD-F4"
    if method == "ratio" and ref is not None:
        rb = {k: bm[k] / ref(k) for k in ys if ref(k) and ref(k) > 0}
        if len(rb) >= 2 and ref(y):
            t = interp(rb, y, "lin", extrap)
            if t is not None:
                rule = "A-WD-F2" if (min(rb) < y < max(rb)) else "A-WD-F4"
                return t[0] * ref(y), rule
        method = "loglin"
    pos = all(v > 0 for v in bm.values())
    if lo is not None and hi is not None:
        a, b = bm[lo], bm[hi]
        w = (y - lo) / (hi - lo)
        if method == "loglin" and pos:
            return math.exp(math.log(a) * (1 - w) + math.log(b) * w), "A-WD-F1"
        return a * (1 - w) + b * w, "A-WD-F1"
    edge, nxt = (lo, ys[:-1]) if lo is not None else (hi, ys[1:])
    ev = bm[edge]
    if method == "loglin" and pos:
        others = [k for k in ys if k != edge]
        far = [k for k in others if abs(k - edge) >= 3]
        near = min(far or others, key=lambda k: abs(k - edge))
        g = (math.log(bm[edge]) - math.log(bm[near])) / (edge - near)
        dy = abs(y - edge)
        if dy <= extrap:
            return ev * math.exp(g * (y - edge)), "A-WD-F3"
        return ev * math.exp(g * (extrap if y > edge else -extrap)), "A-WD-F4"
    return ev, "A-WD-F4"


def pick_rule(series: str, rules: list[dict]):
    for r in rules:
        if re.search(r["match"], series):
            return r
    return {"method": "loglin"}


# ------------------------------------------------------------------ main build
def build():
    c = cfg()
    first, last = int(c["first_year"]), int(c["last_year"])
    rows, dropped = clean(c)
    for r in rows:
        r["base"] = base_year(r.get("note", "")) if r["series"] in c["chain"] else None
    # duplicates (the same series, area, year, and base)
    rows = dedupe(rows, c, dropped, lambda r: (r["series"], r["area"], r["y"], r["base"]))
    # chaining
    final: list[dict] = []
    pairs: dict = defaultdict(list)
    for r in rows:
        pairs[(r["series"], r["area"])].append(r)
    for (s, a), g in pairs.items():
        if s in c["chain"] and len({r["base"] for r in g}) > 1 and all(r["base"] for r in g):
            final.extend(chain(g, c))
        else:
            final.extend(dict(r, rule=r.get("lrule", "") or r.get("urule", "")) for r in g)
    # series-level basis (fiscal if most rows are)
    tab: dict = defaultdict(dict)       # (series, area) -> year -> row
    for r in final:
        tab[(r["series"], r["area"])][r["y"]] = r
    meta = {k: (Counter(v["basis"] for v in d.values()).most_common(1)[0][0], next(iter(d.values()))["unit"]) for k, d in tab.items()}

    # composite benchmarks (derived from sourced numbers)
    def add_series(name, area, bm: dict, unit, basis):
        tab[(name, area)] = bm
        meta[(name, area)] = (basis, unit)

    filled: dict = {}      # (series, area) -> {year: (value, grade, rule)}

    def run_fill(key, ref_key=None):
        s, a = key
        bmrows = tab[key]
        bm = {y: r["v"] for y, r in bmrows.items()}
        rl = pick_rule(s, c["rules"])
        method = rl["method"]
        extrap = int(rl.get("extrap", c["extrap_years"]))
        ref = None
        if method == "ratio":
            rk = ("gdp_mp_cur" if rl["ref"] == "gdp_mp_cur" else rl["ref"], "IN")
            rf = filled.get(rk, {})
            ref = lambda k, rf=rf: (rf.get(k) or (None,))[0]
        res = {}
        for y, r in bmrows.items():
            res[y] = (r["v"], r["grade"], r.get("rule", ""))
        for y in range(first, last + 1):
            if y in res:
                continue
            got = interp(bm, y, method, extrap, ref)
            if got is not None:
                res[y] = (got[0], "E", got[1])
        filled[key] = res

    order = sorted(tab, key=lambda k: (k[1] != "IN", k))
    for k in order:
        if k[0] in ("gdp_mp_cur", "gdp_mp_const") and k[1] == "IN":
            run_fill(k)
    # headline gross state product at current prices: the MoSPI series (2011-24) over the share of India's GDP times India's GDP
    cur_in = filled[("gdp_mp_cur", "IN")]
    bm = {}
    share = tab.get(("share_india_gdp_pct", "KL"), {})
    for y, r in share.items():
        if y in cur_in:
            bm[y] = dict(r, v=r["v"] / 100.0 * cur_in[y][0], grade="D", rule="A-WD-M1", unit="Rs crore", note="share of India's GDP times India's GDP at market prices; " + r.get("note", ""))
    for y, r in tab.get(("gsdp_mp_cur", "KL"), {}).items():
        bm[y] = dict(r, v=r["v"] * 0.01, unit="Rs crore", rule="A-WD-U1", note="Rs lakh converted to Rs crore")
    add_series("gsdp_cur_cr", "KL", bm, "Rs crore", "fy")
    for k in sorted(tab, key=lambda k: (k[1] != "IN", k)):
        if k not in filled:
            run_fill(k)

    # ---- derived and headline series (E: stated rules)
    def getf(s, a, y):
        v = filled.get((s, a), {}).get(y)
        return v[0] if v else None

    derived: dict = {}

    def put(name, area, unit, basis, y, v, grade, rule, src=""):
        derived.setdefault((name, area), {"unit": unit, "basis": basis, "rows": {}})["rows"][y] = (v, grade, rule, src)

    # A-WD-R1: the Gulf file's share of GSDP is scaled once so that it meets the RBI's yearly series at the first year of that series
    _pct = filled.get(("remittances_pct_gsdp_gulffile", "KL"), {})
    _ann = tab.get(("remittances_kerala_annual", "KL"), {})
    _y0 = min(_ann) if _ann else None
    _gs0 = (filled.get(("gsdp_cur_cr", "KL"), {}).get(_y0) or (None,))[0] if _y0 else None
    k_rem = (_ann[_y0]["v"] / (_pct[_y0][0] / 100 * _gs0)) if (_y0 and _gs0 and _y0 in _pct) else 1.0
    for y in range(first, last + 1):
        # A-WD-X1: Kerala's exports of a good = India's export value x Kerala's share of India's output (area for coffee)
        t_out, t_ind, t_val = getf("tea_output_kl", "KL", y), getf("tea_india_output_t", "IN", y), getf("tea_india_export_value_rscr", "IN", y)
        if t_out and t_ind and t_val:
            put("export_value_lakh_tea", "KL", "Rs lakh", "fy", y, t_val * 100 * min(1.0, t_out * 1000 / t_ind), "E", "A-WD-X1")
        cf_sh, cf_val = getf("coffee_kl_share_of_india_area_pct", "KL", y), getf("coffee_india_export_value_rscr", "IN", y)
        if cf_sh and cf_val:
            put("export_value_lakh_coffee", "KL", "Rs lakh", "fy", y, cf_val * 100 * cf_sh / 100, "E", "A-WD-X1")
        fs_sh, fs_val = getf("fish_kl_marine_share_of_india_marine_pct", "KL", y), getf("marine_india_export_value_rscr", "IN", y)
        if fs_sh and fs_val:
            put("export_value_lakh_fish", "KL", "Rs lakh", "fy", y, fs_val * 100 * fs_sh / 100, "E", "A-WD-X1")
        # A-WD-R1/R2: remittances = share of GSDP (1980 on; ramp from 0 at remittance_ramp_start) where the yearly RBI series (2000-) does not reach
        gs = getf("gsdp_cur_cr", "KL", y)
        pct = filled.get(("remittances_pct_gsdp_gulffile", "KL"), {})
        ann = tab.get(("remittances_kerala_annual", "KL"), {}).get(y)
        kms = tab.get(("remittances_kerala_kms", "KL"), {}).get(y)
        if ann:
            put("remittances_cr", "KL", "Rs crore", "fy", y, ann["v"], ann["grade"], "", ann["source"])
        elif kms:
            put("remittances_cr", "KL", "Rs crore", "fy", y, kms["v"], kms["grade"], "", kms["source"])
        elif gs and pct:
            y0 = min(k for k, v in pct.items() if v[1] != "E")
            if y >= y0 and y in pct:
                put("remittances_cr", "KL", "Rs crore", "fy", y, pct[y][0] / 100 * gs * (k_rem if y < (_y0 or 0) else 1.0), "E", "A-WD-R1")
            elif y < y0:
                ys = int(c["remittance_ramp_start"])
                w = 0.0 if y <= ys else (y - ys) / (y0 - ys)
                floor = float(c["remittance_floor_pct"])
                put("remittances_cr", "KL", "Rs crore", "fy", y, (floor + (pct[y0][0] * k_rem - floor) * w) / 100 * gs, "E", "A-WD-R2")
    # emigrants: the survey totals first, the early estimates for the years they lack
    em = {y: (r["v"], r["grade"], r["source"]) for y, r in tab.get(("emigrants_total_early_est", "KL"), {}).items()}
    em.update({y: (r["v"], r["grade"], r["source"]) for y, r in tab.get(("emigrants_total", "KL"), {}).items()})
    ebm = {y: v[0] for y, v in em.items()}
    for y in range(first, last + 1):
        if y in em:
            put("emigrants_stock", "KL", "persons", "cy", y, em[y][0], em[y][1], "", em[y][2])
        else:
            got = interp(ebm, y, "loglin", int(c["extrap_years"]))
            if got and not (got[1] == "A-WD-F4" and y < min(ebm)):      # no flat guess before the first estimate: a named gap
                put("emigrants_stock", "KL", "persons", "cy", y, got[0], "E", got[1])

    # ---- territory table (A-WD-T1, T2)
    pop = {k: filled[("population_census", k)] for k in ("KL", "KK", "LD") if ("population_census", k) in filled}
    for k in ("D575", "D569", "D628"):
        pop[k] = filled[("population_census_district", k)]
    d628_2011 = tab[("population_census_district", "D628")][2011]["v"]
    sh = float(c["shenkottai_pop_2011"]) / d628_2011
    terr_rows = []
    rel = float(c["rel_income_non_kl"])
    tpop: dict = {}
    for y in range(first, last + 1):
        parts = {k: pop[k].get(y) for k in ("KL", "KK", "LD", "D575", "D569")}
        d = pop["D628"].get(y)
        if all(parts.values()) and d:
            tot = sum(v[0] for v in parts.values()) + sh * d[0]
            tpop[y] = (tot, parts["KL"][0])
            terr_rows.append(("population", y, tot, "persons", "cy", "E", "A-WD-T2", parts["KL"][0], parts["KL"][1]))
    for name, key in (("gsdp_cur_cr", ("gsdp_cur_cr", "KL")), ("remittances_cr", ("remittances_cr", "KL")), ("emigrants_stock", ("emigrants_stock", "KL"))):
        src = filled.get(key) or {y: v for y, v in derived.get(key, {"rows": {}})["rows"].items()}
        for y, v in sorted(src.items()):
            if first <= y <= last and y in tpop:
                f = tpop[y][0] / tpop[y][1]
                unit = meta[key][1] if key in meta else derived[key]["unit"]
                terr_rows.append((name, y, v[0] * (1 + (f - 1) * rel), unit, meta[key][0] if key in meta else derived[key]["basis"], "E", "A-WD-T1", v[0], v[1]))

    # ---- write
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for (s, a), res in filled.items():
        basis, unit = meta[(s, a)]
        for y, (v, g, rule) in sorted(res.items()):
            r = tab[(s, a)].get(y)
            scope = "context" if a in ("IN", "WORLD", "TN", "KA") else "twin"
            out.append((s, a, y, v, unit, g, rule, scope, basis, (r["source"][:140] if r and g != "E" else ""), (r.get("note", "")[:160] if r and g != "E" else "")))
    for (s, a), d in derived.items():
        for y, (v, g, rule, src) in sorted(d["rows"].items()):
            out.append((s, a, y, v, d["unit"], g, rule, "twin", d["basis"], "" if g == "E" else src[:140], "derived (rule " + rule + ")" if g == "E" else "headline series merged from the sourced one"))
    cols = ["series", "area", "year", "value", "unit", "grade", "rule", "scope", "basis", "source", "note"]
    df = pd.DataFrame(out, columns=cols).sort_values(["series", "area", "year"])
    df["value"] = df["value"].map(lambda v: float(f"{v:.10g}"))
    df.to_csv(OUT / "twin_year.csv", index=False, lineterminator="\n")
    tdf = pd.DataFrame(terr_rows, columns=["metric", "year", "value", "unit", "basis", "grade", "rule", "kl_value", "kl_grade"])
    tdf["value"] = tdf["value"].map(lambda v: float(f"{v:.10g}"))
    tdf.to_csv(OUT / "twin_territory_year.csv", index=False, lineterminator="\n")
    pd.DataFrame(dropped).to_csv(OUT / "twin_year_dropped.csv", index=False, lineterminator="\n")
    persons = pd.read_csv(PERSONS, dtype=str, keep_default_na=False)
    persons["territory"] = persons["born_place"].map(territory_flag)
    persons.to_csv(OUT / "twin_persons.csv", index=False, lineterminator="\n")
    report(df, tdf, dropped, tab, filled, c)
    return df, tdf


def territory_flag(place: str) -> str:
    p = place.lower()
    if "unverified" in p:
        return "unverified"
    if re.search(r"udupi|kawdoor|kundapura", p):
        return "udupi"
    if re.search(r"kerala|travancore|cochin|malabar|south canara|dakshina kannada|kanyakumari|kanniyakumari|nagercoil|palghat|thalassery", p):
        return "yes"
    return "no"


def report(df, tdf, dropped, tab, filled, c):
    n_pairs = df[["series", "area"]].drop_duplicates().shape[0]
    n_names = df["series"].nunique()
    yr = df[(df.year >= c["first_year"]) & (df.scope == "twin")]
    g = Counter(yr["grade"])
    tot = sum(g.values())
    src = sum(g[k] for k in "ABCD")
    lines = ["# Twin coverage (sim/data/build_twin_year.py)", "",
             f"Series names {n_names}; series by area {n_pairs}; years {c['first_year']}-{c['last_year']}.", "",
             f"Rows in the window for twin areas: {tot}. Sourced (A, B, C) {g['A'] + g['B'] + g['C']} ({100 * (g['A'] + g['B'] + g['C']) / tot:.1f}%); derived from sourced figures (D) {g['D']}; estimates (E) {g['E']} ({100 * g['E'] / tot:.1f}%).", "",
             "Grades: " + ", ".join(f"{k} {v}" for k, v in sorted(g.items())), "",
             "## Estimates by rule", ""]
    for rule, n in Counter(yr[yr.grade == "E"]["rule"]).most_common():
        lines.append(f"- {rule}: {n}")
    lines += ["", "## Series not filled (fewer than two benchmark years, or no rule): benchmarks only", ""]
    unf = sorted({k for k, v in filled.items() if all(x[1] != "E" for x in v.values()) and len(v) <= 3})
    lines.append(", ".join(f"{s}[{a}]" for s, a in unf) if unf else "none")
    lines += ["", f"({len(unf)} series by area.)", "", "## Rows left out", ""]
    for reason, n in Counter(d["reason"].split(";")[0] for d in dropped).most_common():
        lines.append(f"- {n} rows: {reason}")
    lines += ["", "## Territory table", "", f"{len(tdf)} rows; metrics: " + ", ".join(sorted(set(tdf.metric))), ""]
    (OUT / "twin_coverage.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    d, t = build()
    print(len(d), "rows;", t.shape[0], "territory rows")
    print((OUT / "twin_coverage.md").read_text(encoding="utf-8")[:1800])
