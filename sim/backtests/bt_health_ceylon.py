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
               other_trend: float = 0.0, named=True):
    """Monthly run from 1945-01 to 1955-12. Returns {year: {"cdr", "r_mean", "deaths", "pop"}} for the years."""
    asfr, mx, shape = kerala_shape_and_rates()
    N = (shape * CEYLON_POP_1945)[None, :, :, None]
    cohort = Cohort(N)
    mal = dict(cfg["malaria"])
    ov = {}
    if named:                                   # True / "B" = run B, "C" = run C: the Ceylon-only named parameters
        ov = cfg["backtest"]["ceylon"]["run_" + ("b" if named is True else str(named).lower())]
        mal.update({k: v for k, v in ov.items() if k in mal})
        if not other_trend:
            other_trend = ov.get("other_trend", 0.0)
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


def calibrate_level(endemic_share: float, cfg: dict, named=True) -> float:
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


def run_ceylon(endemic_share: float | None = None, cfg: dict | None = None, named=True, **kw) -> dict:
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
    pop_w = np.array([cfg["fallback_population"]["share"][d] for d in div])     # the division weights of health.yaml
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


def fit_trend(cfg: dict) -> float:
    """Run C's named parameter: the annual fractional fall of the non-malaria mortality that makes the 1946-48 CDR fall equal the real one."""
    real = real_series("ceylon", "cdr")
    target = real[1946] - real[1948]
    lo, hi = 0.0, 0.25
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        res = run_ceylon(cfg=cfg, named="C", other_trend=mid)
        by = {r["year"]: r["model"] for r in res["rows"]}
        if by[1946] - by[1948] < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def spray_stop_sensitivity(cfg: dict, shares=(0.18, 0.25, 0.40)) -> list[dict]:
    """Kerala: if all spraying stopped from 1952, the rise of the CDR (points) and of deaths a year in 1956, for three values of malaria's
    share of deaths in an endemic population (the band shares scale with it)."""
    out = []
    base_total = cfg["malaria"]["death_share_ref"]
    for sh in shares:
        c = dict(cfg)
        c["malaria"] = dict(cfg["malaria"])
        c["malaria"]["band_share"] = [b * sh / base_total for b in cfg["malaria"]["band_share"]]
        c["malaria"]["death_share_ref"] = sh
        yrs = range(1951, 1957)
        a = kerala_run(c, years=yrs)
        b = kerala_run(c, lambda y, m: np.zeros(4) if y >= 1952 else np.ones(4), years=yrs)
        out.append({"share": sh, "cdr_rise": b[1956]["cdr"] - a[1956]["cdr"], "extra_deaths": b[1956]["deaths"] - a[1956]["deaths"]})
    return out


def main() -> dict:
    cfg = health_cfg()
    same = run_ceylon(cfg=cfg, named=False)
    cey = run_ceylon(cfg=cfg, named=True)
    trend = fit_trend(cfg)
    runc = run_ceylon(cfg=cfg, named="C", other_trend=trend)
    ker = run_kerala(cfg)
    sens = spray_stop_sensitivity(cfg)
    b, a, c = cey["bars"], same["bars"], runc["bars"]
    nm = cfg["backtest"]["ceylon"]
    verdict = lambda ok: "PASS" if ok else "FAIL"
    mx = lambda res: max(abs(r["err"]) for r in res["rows"])
    L = ["# Health v1 backtests (T-0054)", "",
         "## Ceylon 1945-55 (malaria stock model on DDT)", "",
         f"### A. The kit's own parameters (eff_spray {cfg['malaria']['eff_spray']}, tau {cfg['malaria']['tau_months']} months, malaria share of deaths in an endemic population {cfg['malaria']['death_share_ref']}), island-wide", "",
         f"Level constant on the Kerala base mx (set so the 1945 CDR is 21.5): {a['level_scale']:.4f}.", ""] + table(same["rows"]) + [
         "", f"- Bar: each year within 2.0 points: **{verdict(a['each_year_within_2'])}** (largest miss {mx(same):.1f} points)",
         f"- Bar: the 1946-48 fall (real {a['fall_real']:.1f}, model {a['fall_model']:.1f}) within 25%: **{verdict(a['fall_1946_48_within_25pct'])}**", "",
         f"### B. Named parameters `backtest.ceylon.run_b`: malaria share of deaths {nm['run_b']['death_share_ref']} (FITTED to the 1946-48 fall), "
         f"eff_spray {nm['run_b']['eff_spray']}, tau {nm['run_b']['tau_months']} months (read off Ceylon's malaria table)", "",
         "The share is fitted to the 1946-48 fall, so that bar is met by construction. The path in the other years is a check on the shape, not an out-of-sample test: "
         "the prevalence this run gives falls 3-5 times faster than Ceylon's case data after 1948 (31 against 100 cases per 1,000 in 1949, 13 against 34 in 1952).", "",
         f"Level constant: {b['level_scale']:.4f}.", ""] + table(cey["rows"]) + [
         "", f"- Bar: each year within 2.0 points: **{verdict(b['each_year_within_2'])}** (largest miss {mx(cey):.1f} points)",
         f"- Bar: the 1946-48 fall (real {b['fall_real']:.1f}, model {b['fall_model']:.1f}) within 25%: **{verdict(b['fall_1946_48_within_25pct'])}**", "",
         f"### C. The kit's share {nm['run_c']['death_share_ref']} with the non-malaria trend as the fitted named parameter (`backtest.ceylon.run_c.other_trend` = {trend:.4f} a year, "
         "fitted to the 1946-48 fall); eff_spray and tau as in B", "",
         "The trend stands for everything that cut Ceylon's mortality besides malaria (food, drugs, services). It is a free parameter here and is not used for Kerala.", "",
         f"Level constant: {c['level_scale']:.4f}.", ""] + table(runc["rows"]) + [
         "", f"- Bar: each year within 2.0 points: **{verdict(c['each_year_within_2'])}** (largest miss {mx(runc):.1f} points)",
         f"- Bar: the 1946-48 fall (real {c['fall_real']:.1f}, model {c['fall_model']:.1f}) within 25%: **{verdict(c['fall_1946_48_within_25pct'])}**", "",
         "## Kerala 1951-61 (circular)", "",
         "The level of this run is the demography base rate (e0 48.3/46.3 for 1951-60), set from the same decade's death rate, so the test cannot fail on the kit. It checks only that the kit does not move the level.", "",
         f"- Mean CDR 1951-60 with the canon programmes at their status quo: {ker['canon_mean']:.1f} (real intercensal {ker['target']} [W], bar +/-2.0): **{verdict(ker['within_2'])}**",
         f"- Sensitivity, the real history's DDT roll-out (analogue, not canon; no spraying until April 1953, so the hills' malaria deaths start higher): {ker['real_history_mean']:.1f}",
         "- A-HE-7: demography's real 1951-60 base rate already contains the real DDT roll-out, so canon's earlier spraying gains about 0.2 points of CDR less than it should (the gap between the two columns in 1951-55).",
         "", "| Year | CDR (canon programmes) | CDR (real DDT roll-out) |", "|---|---|---|"]
    for y in sorted(ker["canon"]):
        L.append(f"| {y} | {ker['canon'][y]:.1f} | {ker['real_history'][y]:.1f} |")
    L += ["", "## Sensitivity: all spraying stops in 1952 (Kerala, 1956)", "",
          "| Malaria share of deaths in an endemic population | CDR rise (points) | Extra deaths a year |", "|---|---|---|"]
    for r in sens:
        L.append(f"| {r['share']} | {r['cdr_rise']:.3f} | {r['extra_deaths']:.0f} |")
    REPORT.write_text(chr(10).join(L) + chr(10), encoding="utf-8")
    return {"ceylon": cey, "ceylon_same": same, "ceylon_c": runc, "trend": trend, "kerala": ker, "sens": sens}


if __name__ == "__main__":
    res = main()
    for r in res["ceylon"]["rows"]:
        print(r["year"], f"real {r['real']:.1f} model {r['model']:.1f} err {r['err']:+.1f} r {r['r']:.2f}")
    print("same params:", {k: v for k, v in res["ceylon_same"]["bars"].items()})
    print("named:", res["ceylon"]["bars"])
    print("run C trend", res["trend"], res["ceylon_c"]["bars"])
    print("sens", res["sens"])
    print({k: v for k, v in res["kerala"].items() if k not in ("canon", "real_history")})
    print("report:", REPORT)
