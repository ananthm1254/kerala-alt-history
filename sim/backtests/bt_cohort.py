"""Real-Kerala cohort demography backtest 1951-2011 (T-0039, phase A-5a).

Tests the K5 cohort demographic kit (kerala_sim/world/kits/cohort.py) against real Kerala
decennial census data from 1 March 1951 to 1 March 2011.

Assumptions registered in docstring (A-CO5 through A-CO11):
- A-CO5: 1951 baseline age-sex shape from the Census 1951 10% sample table for Travancore-Cochin +
         Malabar in sim/data/manual/kerala_census_age.csv, with 10-year groups split evenly into single
         years 0..100, scaled to Kerala's 1951 population on its 1961 territory, 13,549,118 (KERALA_1951).
         Review correction (Claude, 2026-10-24): the first version scaled to the TC + Malabar total
         (14,039,650), which includes the taluks that went to Madras in 1956 and omits Kasaragod, and so
         started 3.6% high; the 1961 match then hid a 1951-61 growth of 20% against the real 24.76%.
- A-CO6: ASFR schedules when unobserved (inter-quinquennial years 1971-2011) are scaled from
         the nearest observed ASFR quinquennial schedule to match that year's SRS TFR.
         Before 1971 the 1971 ASFR shape is used, scaled by A-CO11.
- A-CO11: Review addition (Claude, 2026-10-24). Before 1971 (no SRS), one fertility factor per decade
         (calendar years 1951-60 and 1961-70) multiplies the 1971 ASFR so that the decade's simulated
         crude birth rate equals the census decade estimate in kerala_vital_rates.csv (1951-60: 38.9,
         1961-70: 37.5), found by bisection. Holding the 1971 schedule (TFR 4.1) instead gave a 1950s CBR
         near 34 and too few women of childbearing age after 1971.
- A-CO7: Central death rates mx when unobserved (1951-1970) are scaled from the 1971 ASDR standard
         by life expectancy at birth e0 via mx_from_e0(). Decadal actuarial e0 values are anchored
         at decade midpoints (1945.5 for 1941-50, 1955.5 for 1951-60, 1965.5 for 1961-70).
- A-CO8: Vital rates are linearly interpolated between anchor years. Before the earliest anchor,
         earliest values are held.
- A-CO9: Net emigration from the Kerala Migration Survey (KMS) stock uses an age profile of
         70% aged 20-34 and 30% aged 35-49, with male share 0.85 (weak [W]).
- A-CO10: Net emigration is zero before 1971.

Bars:
- B1: Total population within 3% at every census (1961..2011).
- B2: 0-14 age share within 2 percentage points at every census where reliable age data exist
      (1971..2001; 1961 is [W] and 2011 is not in age dataset).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import numpy as np
import pandas as pd

from kerala_sim.world.kits.cohort import (
    A,
    Cohort,
    Rates,
    asfr_from_tfr,
    life_expectancy,
    mx_from_e0,
)

DATA_MANUAL = ROOT_DIR / "data" / "manual"
POLITICS_GEO = ROOT_DIR / "data" / "politics" / "geography"
REPORT_PATH = Path(__file__).resolve().parent / "REPORT_cohort.md"

# A-CO5: Kerala 1951 on its 1961 territory. Source [W]: en.wikipedia.org/wiki/Demographics_of_Kerala, table row
# "13,549,118" (1951); it agrees with the census 1961 total and growth (16,903,715 / 13,549,118 = 1.2476, the
# published 24.76%). A census primary for this figure is still wanted (T-0043 data note).
KERALA_1951 = 13549118.0
# A-CO11: census decade CBR (kerala_vital_rates.csv rows "1951-60" and "1961-70"), applied by calendar year
CBR_DECADES = {(1951, 1960): "1951-60", (1961, 1970): "1961-70"}

# Decennial Census targets
# Year -> (Target Total, Target 0-14 share % or None if skipped)
TARGETS = {
    1961: (16903715, None),   # 1961 age groups are [W], skip 0-14 bar
    1971: (21347375, 40.26),  # 8,595,262 / 21,347,375
    1981: (25453680, 34.97),  # 8,900,757 / 25,453,680
    1991: (29098518, 29.72),  # 8,647,726 / 29,098,518
    2001: (31841374, 26.06),  # 8,296,545 / 31,841,374
    2011: (33406061, None),   # Sum of 63 Kerala taluks in taluks_base.csv; skip 0-14 bar
}


def load_initial_population(data_dir: Path | None = None) -> np.ndarray:
    """Reconstruct 1951-03 Kerala population array of shape (1, 101, 2, 1) (A-CO5)."""
    p = (data_dir or DATA_MANUAL) / "kerala_census_age.csv"
    df_age = pd.read_csv(p)
    k1951 = df_age[(df_age.year == 1951) & (df_age.region == "kerala")]

    N = np.zeros((1, A, 2, 1), dtype=np.float64)
    group_map = [
        ("0-4", 0, 5),
        ("5-9", 5, 10),
        ("10-14", 10, 15),
        ("15-24", 15, 25),
        ("25-34", 25, 35),
        ("35-44", 35, 45),
        ("45-54", 45, 55),
        ("55-64", 55, 65),
        ("65-74", 65, 75),
        ("75+", 75, 101),
    ]

    for grp, s, e in group_map:
        pm = float(k1951[(k1951.age_group == grp) & (k1951.sex == "m")]["persons"].iloc[0])
        pf = float(k1951[(k1951.age_group == grp) & (k1951.sex == "f")]["persons"].iloc[0])
        width = e - s
        N[0, s:e, 1, 0] = pm / width
        N[0, s:e, 0, 0] = pf / width

    # Age not stated (44 males, 34 females) distributed uniformly
    p_ns_m = float(k1951[(k1951.age_group == "Age not stated") & (k1951.sex == "m")]["persons"].iloc[0])
    p_ns_f = float(k1951[(k1951.age_group == "Age not stated") & (k1951.sex == "f")]["persons"].iloc[0])
    N[0, :, 1, 0] += p_ns_m / float(A)
    N[0, :, 0, 0] += p_ns_f / float(A)

    # A-CO5: the sample's shape, scaled to Kerala's 1951 total on its 1961 territory
    N *= KERALA_1951 / N.sum()
    return N


def build_vital_rate_schedules(data_dir: Path | None = None) -> tuple[dict[int, np.ndarray], dict[float, np.ndarray]]:
    """Build ASFR (P=1, 7, C=1) and mx (P=1, A, 2, C=1) anchor schedules for 1951-2011."""
    p = (data_dir or DATA_MANUAL) / "kerala_vital_rates.csv"
    df_vr = pd.read_csv(p)
    k = df_vr[df_vr.region == "kerala"]

    # 1. ASFR schedules
    asfr_df = k[k.measure == "asfr"]
    asfr_years = [1971, 1976, 1981, 1986, 1991, 1996, 2001, 2006, 2011]
    asfr_groups = ["15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49"]
    asfr_anchors = {}
    for yr in asfr_years:
        sub = asfr_df[asfr_df.year == str(yr)]
        vals = [float(sub[sub.age_group == grp]["value"].iloc[0]) / 1000.0 for grp in asfr_groups]
        asfr_anchors[yr] = np.array(vals, dtype=np.float64)

    tfr_df = k[k.measure == "tfr"].set_index("year")
    asfr_by_year: dict[int, np.ndarray] = {}
    for y in range(1951, 2012):
        if y <= 1971:
            asfr_by_year[y] = asfr_anchors[1971].reshape((1, 7, 1))
        elif y in asfr_anchors:
            asfr_by_year[y] = asfr_anchors[y].reshape((1, 7, 1))
        else:
            y_near = min(asfr_years, key=lambda x: abs(x - y))
            tfr_val = float(tfr_df.loc[str(y), "value"])
            scaled = asfr_from_tfr(tfr_val, asfr_anchors[y_near])
            asfr_by_year[y] = scaled.reshape((1, 7, 1))

    # 2. mx schedules
    asdr_df = k[k.measure == "asdr"]
    asdr_groups = [
        "0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39",
        "40-44", "45-49", "50-54", "55-59", "60-64", "65-69", "70+"
    ]
    mx_anchors: dict[float, np.ndarray] = {}
    for yr in asfr_years:
        mx_yr = np.zeros((A, 2), dtype=np.float64)
        for s_idx, s_code in enumerate(["f", "m"]):
            for i, grp in enumerate(asdr_groups):
                v = float(asdr_df[(asdr_df.year == str(yr)) & (asdr_df.sex == s_code) & (asdr_df.age_group == grp)]["value"].iloc[0]) / 1000.0
                st = 5 * i
                en = 5 * (i + 1) if i < 14 else 101
                mx_yr[st:en, s_idx] = v
        mx_anchors[float(yr)] = mx_yr

    # Standard mx for pre-1971 scaling is 1971 ASDR
    std_mx = mx_anchors[1971.0]

    def make_mx_from_e0(e0_m: float, e0_f: float) -> np.ndarray:
        m = np.zeros((A, 2), dtype=np.float64)
        m[:, 0] = mx_from_e0(e0_f, 0, std_mx[:, 0])
        m[:, 1] = mx_from_e0(e0_m, 1, std_mx[:, 1])
        return m

    # Pre-SRS decadal e0: 1941-50 TC (39.9, 42.3), 1951-60 (48.3, 46.3), 1961-70 (60.5, 61.2)
    mx_anchors[1945.5] = make_mx_from_e0(39.9, 42.3)
    mx_anchors[1955.5] = make_mx_from_e0(48.3, 46.3)
    mx_anchors[1965.5] = make_mx_from_e0(60.5, 61.2)

    return asfr_by_year, mx_anchors


def decade_cbr(data_dir: Path | None = None) -> dict[tuple[int, int], float]:
    """The census decade CBR per calendar-year span (A-CO11)."""
    vr = pd.read_csv((data_dir or DATA_MANUAL) / "kerala_vital_rates.csv")
    k = vr[(vr.region == "kerala") & (vr.measure == "cbr")]
    return {span: float(k[k.year == lbl]["value"].iloc[0]) for span, lbl in CBR_DECADES.items()}


def calibrate_pre1971_fertility(N_init: np.ndarray, asfr_by_year: dict, mx_anchors: dict,
                                data_dir: Path | None = None) -> dict[int, float]:
    """A-CO11: a fertility factor per pre-1971 decade so the decade's simulated CBR equals the census estimate.
    Decades are solved in order, each starting from the population the previous one produced."""
    targets = decade_cbr(data_dir)
    factors: dict[int, float] = {}
    start = Cohort(N_init)
    y0, m0 = 1951, 3
    for (a, b), cbr in sorted(targets.items()):

        def run_decade(f: float) -> tuple[float, Cohort]:
            c = Cohort(start.N)
            births = pyears = 0.0
            y, m = y0, m0
            while y <= b:
                rates = Rates(asfr=asfr_by_year[y], mx=interpolate_mx(y + (m - 1) / 12.0, mx_anchors))
                pyears += c.total() / 12.0
                births += c.step_month(rates, fert_mult=f).births.sum()
                m += 1
                if m > 12:
                    m, y = 1, y + 1
            return 1000.0 * births / pyears, c

        lo, hi = 0.5, 3.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if run_decade(mid)[0] < cbr:
                lo = mid
            else:
                hi = mid
        f = 0.5 * (lo + hi)
        for y in range(a, b + 1):
            factors[y] = f
        start = run_decade(f)[1]
        y0, m0 = b + 1, 1
    return factors


def interpolate_mx(year_float: float, mx_anchors: dict[float, np.ndarray]) -> np.ndarray:
    """Linearly interpolate mx schedule (1, A, 2, 1) for a fractional year."""
    anchor_years = sorted(mx_anchors.keys())
    if year_float <= anchor_years[0]:
        base = mx_anchors[anchor_years[0]]
    elif year_float >= anchor_years[-1]:
        base = mx_anchors[anchor_years[-1]]
    else:
        for i in range(len(anchor_years) - 1):
            y0, y1 = anchor_years[i], anchor_years[i + 1]
            if y0 <= year_float <= y1:
                w = (year_float - y0) / (y1 - y0)
                base = (1.0 - w) * mx_anchors[y0] + w * mx_anchors[y1]
                break
    return base.reshape((1, A, 2, 1))


def get_monthly_emigration(year: int, data_dir: Path | None = None) -> float:
    """Monthly net emigrants leaving Kerala based on KMS stock series (A-CO9, A-CO10)."""
    if year < 1971:
        return 0.0
    elif year < 1998:
        # 1971-03 to 1998-03: 27 years = 324 months; stock 0 -> 1,361,919
        return 1361919.0 / (27.0 * 12.0)
    elif year < 2003:
        # 1998-03 to 2003-03: 5 years = 60 months; stock 1,361,919 -> 1,838,478
        return (1838478.0 - 1361919.0) / (5.0 * 12.0)
    elif year < 2008:
        # 2003-03 to 2008-03: 5 years = 60 months; stock 1,838,478 -> 2,193,412
        return (2193412.0 - 1838478.0) / (5.0 * 12.0)
    else:
        # 2008-03 to 2013-03: 5 years = 60 months; stock 2,193,412 -> 2,400,375
        return (2400375.0 - 2193412.0) / (5.0 * 12.0)


def build_emigration_out_rate(emig_monthly: float, N: np.ndarray) -> np.ndarray | None:
    """Construct annual out_rate array (1, A, 2, 1) removing emig_monthly persons (A-CO9)."""
    if emig_monthly <= 0.0:
        return None

    # Age profile: 70% 20-34 (15 ages), 30% 35-49 (15 ages); male share 0.85
    E = np.zeros((1, A, 2, 1), dtype=np.float64)

    # 20-34
    e_20_34 = emig_monthly * 0.70 / 15.0
    E[0, 20:35, 1, 0] = e_20_34 * 0.85  # males
    E[0, 20:35, 0, 0] = e_20_34 * 0.15  # females

    # 35-49
    e_35_49 = emig_monthly * 0.30 / 15.0
    E[0, 35:50, 1, 0] = e_35_49 * 0.85  # males
    E[0, 35:50, 0, 0] = e_35_49 * 0.15  # females

    # Convert persons E to annual rate out_rate: out = N * (1 - exp(-out_rate/12)) = E
    # 1 - exp(-out_rate/12) = E / N  =>  out_rate = -12 * ln(1 - E / N)
    ratio = np.clip(E / np.maximum(N, 1.0), 0.0, 0.999999)
    out_rate = -12.0 * np.log(1.0 - ratio)
    return out_rate


def run_simulation(
    end_year: int = 2011,
    with_migration: bool = True,
    data_dir: Path | None = None,
) -> tuple[dict[int, dict], Cohort]:
    """Step Kerala population monthly from 1951-03 to end_year-03."""
    N_init = load_initial_population(data_dir=data_dir)
    cohort = Cohort(N_init)
    asfr_by_year, mx_anchors = build_vital_rate_schedules(data_dir=data_dir)
    fert = calibrate_pre1971_fertility(N_init, asfr_by_year, mx_anchors, data_dir=data_dir)

    results: dict[int, dict] = {}
    yearly: dict[int, list[float]] = {}         # year -> [births, deaths, person-years], for the CBR/CDR check
    curr_y = 1951
    curr_m = 3

    total_months = (end_year - 1951) * 12

    for _ in range(total_months + 1):
        # Record census comparison at March (curr_m == 3)
        if curr_m == 3 and curr_y in TARGETS:
            tot = cohort.total()
            s014 = cohort.share_0_14() * 100.0
            target_tot, target_s014 = TARGETS[curr_y]
            err_tot = (tot - target_tot) / target_tot * 100.0
            err_s014 = (s014 - target_s014) if target_s014 is not None else None
            results[curr_y] = {
                "sim_total": tot,
                "target_total": target_tot,
                "error_total_pct": err_tot,
                "sim_0_14": s014,
                "target_0_14": target_s014,
                "error_0_14_points": err_s014,
            }

        if curr_y == end_year and curr_m == 3:
            break

        # Step month
        year_float = curr_y + (curr_m - 1) / 12.0
        mx_curr = interpolate_mx(year_float, mx_anchors)
        asfr_curr = asfr_by_year[curr_y]

        rates = Rates(asfr=asfr_curr, mx=mx_curr)

        if with_migration:
            emig_m = get_monthly_emigration(curr_y, data_dir=data_dir)
            out_rate = build_emigration_out_rate(emig_m, cohort.N)
        else:
            out_rate = None

        acc = yearly.setdefault(curr_y, [0.0, 0.0, 0.0])
        acc[2] += cohort.total() / 12.0
        mo = cohort.step_month(rates, fert_mult=fert.get(curr_y, 1.0), out_rate=out_rate)
        acc[0] += mo.births.sum()
        acc[1] += mo.deaths.sum()

        curr_m += 1
        if curr_m > 12:
            curr_m = 1
            curr_y += 1

    results["_yearly"] = yearly
    results["_fert"] = fert
    return results, cohort


def srs_rates(data_dir: Path | None = None) -> dict[int, tuple[float, float]]:
    """SRS Kerala CBR and CDR by year (persons, all ages)."""
    vr = pd.read_csv((data_dir or DATA_MANUAL) / "kerala_vital_rates.csv")
    k = vr[(vr.region == "kerala") & (vr.sex == "t") & (vr.age_group == "all") & vr.year.astype(str).str.isdigit()]
    out: dict[int, tuple[float, float]] = {}
    for meas, i in (("cbr", 0), ("cdr", 1)):
        for r in k[k.measure == meas].itertuples():
            v = list(out.get(int(r.year), (float("nan"), float("nan"))))
            v[i] = float(r.value)
            out[int(r.year)] = tuple(v)
    return out


def run(quick: bool = False, write_report: bool = True) -> dict:
    """Run the backtest. If quick=True, runs 1951-1961 only."""
    end_year = 1961 if quick else 2011
    results_mig, _ = run_simulation(end_year=end_year, with_migration=True)
    yearly = results_mig.pop("_yearly")
    fert = results_mig.pop("_fert")

    # Check bars
    # B1: total within 3% at every census
    b1_checks = [abs(r["error_total_pct"]) <= 3.0 for r in results_mig.values()]
    b1_pass = all(b1_checks)

    # B2: 0-14 share within 2 points at every census where target exists
    b2_checks = [
        abs(r["error_0_14_points"]) <= 2.0
        for r in results_mig.values()
        if r["error_0_14_points"] is not None
    ]
    b2_pass = all(b2_checks) if b2_checks else True

    out = {
        "B1": b1_pass,
        "B2": b2_pass,
        "summary": results_mig,
    }

    if not quick:
        results_no_mig, _ = run_simulation(end_year=2011, with_migration=False)
        results_no_mig.pop("_yearly")
        results_no_mig.pop("_fert")
        out["sensitivity_no_mig"] = results_no_mig
        out["yearly"] = yearly
        out["fert"] = fert

        if write_report:
            generate_report(results_mig, results_no_mig, b1_pass, b2_pass, yearly=yearly, fert=fert)

    return out


def generate_report(
    results_mig: dict[int, dict],
    results_no_mig: dict[int, dict],
    b1_pass: bool,
    b2_pass: bool,
    path: Path | None = None,
    yearly: dict | None = None,
    fert: dict | None = None,
) -> None:
    """Write REPORT_cohort.md."""
    target_path = path or REPORT_PATH
    lines = [
        "# K5 Cohort Kit: Real-Kerala Backtest 1951–2011",
        "",
        "Generated by `sim/backtests/bt_cohort.py`.",
        "",
        "## Summary of Acceptance Bars",
        "",
        f"- **B1 (Total Population within 3% at every census 1961–2011)**: **{'PASS' if b1_pass else 'FAIL'}**",
        f"- **B2 (0–14 Age Share within 2 percentage points at every census 1971–2001)**: **{'PASS' if b2_pass else 'FAIL'}**",
        "",
        "## Main Decennial Census Trajectory (With KMS Net Emigration)",
        "",
        "| Census Year | Simulated Total | Census Target | Total Error (%) | Sim 0–14 (%) | Target 0–14 (%) | 0–14 Diff (pts) | Status |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for yr in sorted(results_mig):
        r = results_mig[yr]
        s_tot = f"{r['sim_total']:,.0f}"
        t_tot = f"{r['target_total']:,.0f}"
        err_t = f"{r['error_total_pct']:+.2f}%"
        s_014 = f"{r['sim_0_14']:.2f}%"
        t_014 = f"{r['target_0_14']:.2f}%" if r['target_0_14'] is not None else "— (skip)"
        err_014 = f"{r['error_0_14_points']:+.2f}" if r['error_0_14_points'] is not None else "—"

        tot_ok = abs(r["error_total_pct"]) <= 3.0
        s014_ok = abs(r["error_0_14_points"]) <= 2.0 if r["error_0_14_points"] is not None else True
        yr_ok = tot_ok and s014_ok
        status = "PASS" if yr_ok else "FAIL"

        lines.append(f"| {yr} | {s_tot} | {t_tot} | {err_t} | {s_014} | {t_014} | {err_014} | {status} |")

    lines.extend([
        "",
        "## Sensitivity Analysis: Migration Off",
        "",
        "| Census Year | Baseline Sim Total | No-Migration Sim Total | Difference (%) | Baseline 0–14 (%) | No-Migration 0–14 (%) |",
        "|---|---|---|---|---|---|",
    ])

    for yr in sorted(results_mig):
        rm = results_mig[yr]
        rnm = results_no_mig[yr]
        diff_pct = (rnm["sim_total"] - rm["sim_total"]) / rm["sim_total"] * 100.0
        lines.append(
            f"| {yr} | {rm['sim_total']:,.0f} | {rnm['sim_total']:,.0f} | {diff_pct:+.2f}% | {rm['sim_0_14']:.2f}% | {rnm['sim_0_14']:.2f}% |"
        )

    lines.extend([
        "",
        "## Simulated crude rates against SRS (with migration)",
        "",
        "Births and deaths per 1,000 person-years in each calendar year. Before 1971 the census decade CBR is an",
        "input (A-CO11), so only the CDR there is a test.",
        "",
        "| Year | Sim CBR | SRS CBR | Sim CDR | SRS CDR |",
        "|---|---|---|---|---|",
    ])
    srs = srs_rates()
    fmt = lambda v: "—" if v != v else f"{v:.1f}"
    for yr in (1952, 1956, 1960, 1965, 1970, 1971, 1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010):
        if yearly and yr in yearly:
            b, d, py = yearly[yr]
            sc, sd = srs.get(yr, (float("nan"), float("nan")))
            lines.append(f"| {yr} | {1000 * b / py:.1f} | {fmt(sc)} | {1000 * d / py:.1f} | {fmt(sd)} |")
    if fert:
        lines.extend(["", "Pre-1971 fertility factors on the 1971 ASFR (A-CO11): "
                      + ", ".join(f"{a}-{b}: {fert[a]:.3f}" for a, b in CBR_DECADES)])
    lines.extend([
        "",
        "## List of Assumptions Used",
        "",
        "- **A-CO1**: Male birth share is fixed at 1.05 / 2.05 (~0.512195).",
        "- **A-CO2**: Monthly sequence: deaths -> births -> out-migration -> in-migration -> ageing.",
        "- **A-CO3**: Uniform age distribution within year; 1/12 of ages 0..98 advances to next year; 1/12 of 99 into 100+.",
        "- **A-CO4**: Life table for mx_from_e0 uses Chiang/Greville linear separation (a0 = 0.3, ax = 0.5 for ages 1..99, open interval 100+ at 1/mx).",
        "- **A-CO5**: 1951 age-sex shape from the Census 1951 10% sample (TC + Malabar), scaled to Kerala's 1951 total on its 1961 territory, 13,549,118 ([W], see the module docstring).",
        "- **A-CO6**: ASFR schedules unobserved in inter-quinquennial years are scaled from the nearest observed ASFR by annual SRS TFR; before 1971 the 1971 shape, scaled by A-CO11.",
        "- **A-CO7**: Central death rates mx before 1971 are scaled from the 1971 ASDR standard via mx_from_e0 using decadal actuarial e0 values.",
        "- **A-CO8**: Linear interpolation between anchor years; earliest observed values held prior to earliest anchor.",
        "- **A-CO9**: Net emigrant age profile from KMS stock is 70% 20–34, 30% 35–49, male share 0.85 (weak [W]).",
        "- **A-CO10**: Net emigration is zero before 1971.",
        "- **A-CO11**: Before 1971, one fertility factor per decade on the 1971 ASFR, set so the simulated decade CBR equals the census decade estimate (38.9 for 1951-60, 37.5 for 1961-70).",
        "",
    ])

    target_path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    print("Running Real-Kerala Cohort Backtest 1951-2011...")
    res = run(quick=False, write_report=True)
    print("\nResults:")
    for yr, d in res["summary"].items():
        err_014 = f"{d['error_0_14_points']:+.2f}" if d["error_0_14_points"] is not None else "N/A"
        print(
            f"Census {yr}: Sim={d['sim_total']:,.0f}, Target={d['target_total']:,.0f}, "
            f"ErrTot={d['error_total_pct']:+.2f}% | Sim0-14={d['sim_0_14']:.2f}%, Err0-14={err_014}"
        )
    print(f"\nBar B1 (Total within 3%): {'PASS' if res['B1'] else 'FAIL'}")
    print(f"Bar B2 (0-14 within 2 pts): {'PASS' if res['B2'] else 'FAIL'}")
    print(f"Report written to: {REPORT_PATH}")
