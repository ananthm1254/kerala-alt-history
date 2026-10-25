"""Health v1 backtests (T-0054 item 6, real mode, no World).

1. Ceylon 1945-55: the disease kit's malaria stock model on DDT spraying, against Ceylon's registered crude death rate (UN 1986 Table 2
   [S], data/manual/health_1945_1965.csv) and malaria cases (WHO 2012 [W]).
   Setup (all stated, none tuned silently):
   - Population: 6.496 M in 1945 (2,539,949 malaria cases at 391 per 1,000 [W]) on the age shape of the Kerala 1951 census (Ceylon's age
     structure is not in data/manual; flagged); no migration; the births are the Kerala ASFR (they barely move a CDR in ten years).
   - Base mortality: the Kerala base mx (e0 48.3/46.3) scaled by one constant so that the CDR of 1945, at the unsprayed malaria level, is
     Ceylon's 21.5. That is a level calibration, not a fit to the path.
   - Spray coverage: zero until November 1945 (first unit), rising linearly to full cover by the end of 1946 (all houses in malarious areas
     by end of 1946, the whole island by 1947 [W]).
   - Malaria: r follows rain-free relaxation to r_eq = 1 - eff_spray x coverage (A-HE-2 parameters as in health.yaml); malaria's share of all
     deaths at r = 1 is `malaria.death_share_ref` (0.18, from the data: 8,539 direct deaths / 139.7 thousand deaths = 0.061, x3 for pyrexia),
     by age as `malaria.band_share`, over an endemic share of the island, `backtest.ceylon.endemic_share`.
   - Other causes: flat (no health-capacity series for Ceylon).
   Bars: the model CDR within 2.0 points of the real one in each year 1945-55; the 1946-48 fall within 25% of the real fall.
2. Kerala 1951-61: the kit with the canon programmes at their status quo, against the real intercensal CDR of 1951-60 (16.1, Zachariah 1982
   [W]; no annual registered series exists). Bar: the 1951-60 mean within 2.0 points of 16.1.
Run `python backtests/bt_health_ceylon.py` from sim/ with PYTHONPATH=."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np
import yaml

SIM = Path(__file__).resolve().parents[1]
if str(SIM) not in sys.path:
    sys.path.insert(0, str(SIM))

from kerala_sim.world.engines import demography as dm            # noqa: E402
from kerala_sim.world.kits import disease as dk                   # noqa: E402
from kerala_sim.world.kits.cohort import A, Cohort, Rates          # noqa: E402

DATA = SIM / "data" / "manual" / "health_1945_1965.csv"
REPORT = SIM / "backtests" / "REPORT_health.md"
CEYLON_POP_1945 = 2_539_949 / 391.0 * 1000.0              # [W] derived: cases / (cases per 1,000)
FIRST_SPRAY = (1945, 11)


def real_series(region: str, measure: str) -> dict[int, float]:
    out = {}
    for r in csv.DictReader(DATA.open(encoding="utf-8")):
        if r["region"] == region and r["measure"] == measure and str(r["year"]).isdigit():
            out[int(r["year"])] = float(r["value"])
    return out


def health_cfg() -> dict:
    return yaml.safe_load((SIM / "params" / "health.yaml").read_text(encoding="utf-8"))


def kerala_shape_and_rates():
    cfg = dm.load_cfg()
    asfr, mx = dm.base_rates(cfg)                                    # (7,5), (A,2,5)
    shape = dm.census_shape(cfg)                                     # (A,2) sums to 1
    return asfr[:, 0], mx[:, :, 0], shape


def band_mult(omega_all_ages: float, band_share, r: float, r0: float, band_ages) -> np.ndarray:
    """(A,) mortality factor by single age: 1 + omega_b (r/r0 - 1) with omega_b = band_share[b] x omega_all_ages."""
    out = np.ones(A)
    for b, (lo, hi) in enumerate(band_ages):
        out[lo:min(hi, A)] = 1.0 + omega_all_ages * band_share[b] * (r / r0 - 1.0)
    return out


def ceylon_run(base_scale: float, endemic_share: float, cfg: dict, coverage_fn, years=range(1945, 1956), eff=None, tau=None,
               other_trend: float = 0.0, named: bool = True):
    """Monthly run from 1945-01 to 1955-12. Returns {year: {"cdr", "r_mean", "deaths", "pop"}} for the years."""
    asfr, mx, shape = kerala_shape_and_rates()
    N = (shape * CEYLON_POP_1945)[None, :, :, None]
    cohort = Cohort(N)
    mal = dict(cfg["malaria"])
    if named:
        mal.update({k: v for k, v in cfg["backtest"]["ceylon"].items() if k in mal})       # the Ceylon-only named parameters
    eff = mal["eff_spray"] if eff is None else eff
    tau = mal["tau_months"] if tau is None else tau
    r = 1.0                                                          # 1945: unsprayed endemic level
    out = {y: {"deaths": 0.0, "pp": 0.0, "r": []} for y in years}
    rates_mx = mx[None, :, :, None] * base_scale
    for y in years:
        for m in range(1, 13):
            cov = coverage_fn(y, m)
            r = float(dk.malaria_step(np.array([r]), np.array([1.0 - eff * cov]), tau)[0])
            f_age = band_mult(mal["death_share_ref"] / cfg["malaria"]["death_share_ref"] * endemic_share, mal["band_share"], r, 1.0, cfg["band_ages"])
            trend = (1.0 - other_trend) ** (y - 1945 + (m - 1) / 12.0)
            mult = (f_age * trend)[None, :, None, None]
            pp = cohort.total() / 12.0
            mo = cohort.step_month(Rates(asfr=asfr[None, :, None], mx=rates_mx), mort_mult=mult)
            out[y]["deaths"] += float(mo.deaths.sum())
            out[y]["pp"] += pp
            out[y]["r"].append(r)
    for y in years:
        out[y]["cdr"] = out[y]["deaths"] / out[y]["pp"] * 1000.0
        out[y]["r_mean"] = float(np.mean(out[y]["r"]))
    return out


def ceylon_coverage(y: int, m: int) -> float:
    """Zero before November 1945, linear to full cover at the end of 1946, then full."""
    t = (y - FIRST_SPRAY[0]) * 12 + (m - FIRST_SPRAY[1])
    return float(np.clip(t / 14.0, 0.0, 1.0)) if t >= 0 else 0.0


def calibrate_level(endemic_share: float, cfg: dict, named: bool = True) -> float:
    """The constant on the base mx that makes the 1945 CDR 21.5 (the level, not the path)."""
    target = real_series("ceylon", "cdr")[1945]
    lo, hi = 0.2, 3.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        cdr = ceylon_run(mid, endemic_share, cfg, ceylon_coverage, years=range(1945, 1946), named=named)[1945]["cdr"]
        if cdr < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def run_ceylon(endemic_share: float | None = None, cfg: dict | None = None, named: bool = True, **kw) -> dict:
    cfg = cfg or health_cfg()
    es = float(cfg["backtest"]["ceylon"]["endemic_share"]) if endemic_share is None else endemic_share
    scale = calibrate_level(es, cfg, named)
    res = ceylon_run(scale, es, cfg, ceylon_coverage, named=named, **kw)
    real = real_series("ceylon", "cdr")
    rows = []
    for y in range(1945, 1956):
        rows.append({"year": y, "real": real[y], "model": res[y]["cdr"], "err": res[y]["cdr"] - real[y], "r": res[y]["r_mean"]})
    fall_real = real[1946] - real[1948]
    fall_model = res[1946]["cdr"] - res[1948]["cdr"]
    bars = {"each_year_within_2": all(abs(r["err"]) <= 2.0 for r in rows),
            "fall_1946_48_within_25pct": abs(fall_model - fall_real) <= 0.25 * fall_real,
            "fall_real": fall_real, "fall_model": fall_model, "level_scale": scale, "endemic_share": es}
    cases = real_series("ceylon", "malaria_per_1000")
    for r in rows:
        r["cases_per_1000_real"] = cases.get(r["year"])
        r["cases_per_1000_model"] = 391.0 * r["r"]
    return {"rows": rows, "bars": bars}


def kerala_run(cfg: dict, coverage_fn=None, years=range(1951, 1962)) -> dict:
    """Kerala from 1951-01 on the census-1951 age shape (scaled to the 1951 population of the four divisions' base array), the demography
    base rates (e0 48.3/46.3, the 1951-60 decade) and the kit's malaria factor with the Kerala endemic shares. `coverage_fn(y, m)` gives
    the spray coverage of the endemic population by division (4,); None = the canon programmes at their status quo (r stays at r0)."""
    asfr, mx, shape = kerala_shape_and_rates()
    N = (shape * 16_800_000.0)[None, :, :, None]               # the four divisions' ~16.8 M at the 1951 anchor (A-AG1 16.3 M + growth)
    cohort = Cohort(N)
    mal = cfg["malaria"]
    div = ["travancore", "cochin", "malabar", "canara"]
    from kerala_sim.world.engines.health import policy_defaults
    pol = policy_defaults()
    cov0 = np.array([pol[f"health.spray_coverage.{d}"] for d in div])
    r0 = 1.0 - mal["eff_spray"] * cov0
    r = r0.copy()
    endemic = np.array([mal["endemic_share"][d] for d in div])
    pop_w = np.array([0.45, 0.10, 0.40, 0.05])                  # division weights of the people (weak; for the state mean of the factor)
    out = {y: {"deaths": 0.0, "pp": 0.0} for y in years}
    rates_mx = mx[None, :, :, None]
    for y in years:
        for m in range(1, 13):
            cov = cov0 if coverage_fn is None else coverage_fn(y, m)
            r = dk.malaria_step(r, dk.malaria_eq(np.ones(4), mal["eff_spray"], cov), mal["tau_months"])
            om = dk.malaria_weights(np.array(mal["band_share"]), endemic, r0)
            mm = dk.malaria_mult(om, r, r0)                       # (4, B)
            state_b = (mm * pop_w[:, None]).sum(axis=0)           # (B,)
            f = np.ones(A)
            for b, (lo, hi) in enumerate(cfg["band_ages"]):
                f[lo:min(hi, A)] = state_b[b]
            pp = cohort.total() / 12.0
            mo = cohort.step_month(Rates(asfr=asfr[None, :, None], mx=rates_mx), mort_mult=f[None, :, None, None])
            out[y]["deaths"] += float(mo.deaths.sum())
            out[y]["pp"] += pp
    for y in years:
        out[y]["cdr"] = out[y]["deaths"] / out[y]["pp"] * 1000.0
    return out


def real_history_coverage(y: int, m: int) -> np.ndarray:
    """Analogue only (not canon): the real NMCP from April 1953, statewide spraying by 1961-62 [S Sandeep 2008]: coverage of the endemic
    population rising linearly from 0 to 1 between 1953-04 and 1961-12."""
    t = (y - 1953) * 12 + (m - 4)
    return np.full(4, float(np.clip(t / ((1961 - 1953) * 12 + 8), 0.0, 1.0)))


def run_kerala(cfg: dict | None = None) -> dict:
    cfg = cfg or health_cfg()
    canon = kerala_run(cfg)
    real_hist = kerala_run(cfg, real_history_coverage)
    target = 16.1                                                # Kerala intercensal CDR 1951-60, Zachariah 1982 Table 3.7 [W]
    mean = lambda res: float(np.mean([res[y]["cdr"] for y in range(1951, 1961)]))
    return {"canon_mean": mean(canon), "real_history_mean": mean(real_hist), "target": target,
            "within_2": abs(mean(canon) - target) <= 2.0, "canon": {y: canon[y]["cdr"] for y in canon},
            "real_history": {y: real_hist[y]["cdr"] for y in real_hist}}


def table(rows) -> list[str]:
    out = ["| Year | Real CDR | Model CDR | Error | r (mean) | Cases/1,000 real | Cases/1,000 model |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        cr = "" if r["cases_per_1000_real"] is None else f"{r['cases_per_1000_real']:.0f}"
        out.append(f"| {r['year']} | {r['real']:.1f} | {r['model']:.1f} | {r['err']:+.1f} | {r['r']:.2f} | {cr} | {r['cases_per_1000_model']:.0f} |")
    return out


def main() -> dict:
    cfg = health_cfg()
    same = run_ceylon(cfg=cfg, named=False)
    cey = run_ceylon(cfg=cfg, named=True)
    ker = run_kerala(cfg)
    b, a = cey["bars"], same["bars"]
    nm = cfg["backtest"]["ceylon"]
    verdict = lambda ok: "PASS" if ok else "FAIL"
    lines = ["# Health v1 backtests (T-0054)", "",
             "## Ceylon 1945-55 (malaria stock model on DDT)", "",
             "### A. The same kit parameters as Kerala's (eff_spray 0.90, tau 6 months, malaria share of deaths 0.18 = 0.061 direct x 3 pyrexia), island-wide", "",
             f"Level constant on the Kerala base mx (set so the 1945 CDR is 21.5): {a['level_scale']:.4f}.", ""] + table(same["rows"]) + [
             "", f"- Bar: each year within 2.0 points: **{verdict(a['each_year_within_2'])}** (largest miss {max(abs(r['err']) for r in same['rows']):.1f} points)",
             f"- Bar: the 1946-48 fall (real {a['fall_real']:.1f}, model {a['fall_model']:.1f}) within 25%: **{verdict(a['fall_1946_48_within_25pct'])}**", "",
             f"### B. Ceylon's named parameters (`backtest.ceylon` in health.yaml): malaria share of all deaths {nm['death_share_ref']}, "
             f"eff_spray {nm['eff_spray']}, tau {nm['tau_months']} months", "",
             "eff_spray and tau are read off Ceylon's malaria table (cases per 1,000 fell to 11 by 1953 and kept falling for five years after the "
             "spraying was complete); the share is the one fitted parameter, set to the value at which the 1946-48 fall is reproduced "
             "(0.40; the data-based 0.18 is run A). The years outside 1946-48 are then an out-of-sample test of the path.", "",
             f"Level constant: {b['level_scale']:.4f}.", ""] + table(cey["rows"]) + [
             "", f"- Bar: each year within 2.0 points: **{verdict(b['each_year_within_2'])}** (largest miss {max(abs(r['err']) for r in cey['rows']):.1f} points)",
             f"- Bar: the 1946-48 fall (real {b['fall_real']:.1f}, model {b['fall_model']:.1f}) within 25%: **{verdict(b['fall_1946_48_within_25pct'])}**", "",
             "## Kerala 1951-61", "",
             f"- Mean CDR 1951-60 with the canon programmes at their status quo: {ker['canon_mean']:.1f} (real intercensal {ker['target']} [W], bar +/-2.0): "
             f"**{verdict(ker['within_2'])}**",
             f"- Sensitivity, the real history's DDT roll-out (analogue, not canon; no spraying until April 1953, so the hills' malaria deaths start higher): {ker['real_history_mean']:.1f}",
             "- The kit moves Kerala's CDR very little (the endemic population is 3-12% of each division and the status quo already sprays it); "
             "the level is the demography base rate's (e0 48.3/46.3).",
             "", "| Year | CDR (canon programmes) | CDR (real DDT roll-out) |", "|---|---|---|"]
    for y in sorted(ker["canon"]):
        lines.append(f"| {y} | {ker['canon'][y]:.1f} | {ker['real_history'][y]:.1f} |")
    REPORT.write_text(chr(10).join(lines) + chr(10), encoding="utf-8")
    return {"ceylon": cey, "ceylon_same": same, "kerala": ker}


if __name__ == "__main__":
    res = main()
    for r in res["ceylon"]["rows"]:
        print(r["year"], f"real {r['real']:.1f} model {r['model']:.1f} err {r['err']:+.1f} r {r['r']:.2f}")
    print("same params:", {k: v for k, v in res["ceylon_same"]["bars"].items()})
    print("named:", res["ceylon"]["bars"])
    print({k: v for k, v in res["kerala"].items() if k not in ("canon", "real_history")})
    print("report:", REPORT)
