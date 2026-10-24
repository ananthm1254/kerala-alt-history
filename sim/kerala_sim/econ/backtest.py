"""Real-mode backtests (DESIGN section 5, packet E1-7): BT1, BT2, BT3, BT6, BT9 on 1960-61 to 1990-91.

Pass bars are fixed in DESIGN section 5 and are not moved:
  BT1 real GSDP growth by decade within 1.0 point          BT2 sector shares (primary, secondary, tertiary) within 5 points
  BT3 CPI inflation by decade within 1.5 points            BT6 own tax / GSDP within 2 points, debt / GSDP within 5 points
                                                            (the committed-spending share has no 1960-90 target in hand)
  BT9 workforce shares within 5 points
Targets come from ``research/04_backtest_targets.csv`` (ids KL_SDP_G, KL_SH_*, KL_TAX_SDP, KL_DEBT_GSDP) and the digest
(Census worker shares; Kerala CPI for agricultural and industrial workers, observed 1970, 1976, 1981, 1986, 1988; India CPI for the 1960s, a proxy).
Model year t stands for fiscal year t-t+1 (1960 = 1960-61). Failures are reported as failures.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import inputs, pipeline, production
from .state import SECTORS

TARGETS = Path(__file__).with_name("research") / "04_backtest_targets.csv"
IX = {s: j for j, s in enumerate(SECTORS)}
PRIMARY = ("rice_food", "plantations", "coconut_coir", "fisheries", "forestry_mining")
SECONDARY = ("cashew", "other_traditional", "modern_mfg", "construction_utilities")
TERTIARY = ("trade_transport_tourism", "finance_realestate", "public_admin_edu_health", "it_business")


def targets() -> pd.DataFrame:
    return pd.read_csv(TARGETS).set_index("target_id")


def _fy(label: str) -> int:
    return int(str(label)[:4])


def _shares(annual: pd.DataFrame, prefix: str, y: int, coconut_primary: float) -> dict:
    r = annual[annual.year == y].iloc[0]
    col = lambda s: float(r[f"{prefix}_{s}"])          # noqa: E731
    pri = sum(col(s) for s in PRIMARY if s != "coconut_coir") + coconut_primary * col("coconut_coir")
    sec = sum(col(s) for s in SECONDARY) + (1 - coconut_primary) * col("coconut_coir")
    ter = sum(col(s) for s in TERTIARY)
    return {"primary": pri, "secondary": sec, "tertiary": ter}


def coconut_primary_share(par: dict) -> float:
    """Share of the coconut-and-coir sector that the Census/State accounts class as primary at the base year (nuts, not coir)."""
    va, parts = production.base_va(1960, par)
    return float(parts["crop_va"]["coconut_coir"] / va[production.IX["coconut_coir"]])


def real_series(states: dict) -> pd.Series:
    """Real GDP at 1960-61 prices (sum of output_real), mean over draws."""
    return pd.Series({y: float(s["output_real"].sum(axis=(1, 2)).mean()) for y, s in states.items()})


def cagr(s: pd.Series, a: int, b: int) -> float:
    return 100 * ((s[b] / s[a]) ** (1 / (b - a)) - 1)


def bt1(states: dict, tg: pd.DataFrame) -> list:
    s = real_series(states)
    out = []
    for a, b in ((1960, 1970), (1970, 1980), (1980, 1990)):
        tid = f"KL_SDP_G_{a}-{str(a + 1)[2:]}/{b}-{str(b + 1)[2:]}"
        if tid in tg.index and b <= max(states):
            out.append(("BT1", f"real GSDP growth {a}-{b}", float(tg.loc[tid, "value"]), cagr(s, a, b), 1.0, "pts/yr"))
    return out


def bt2(annual: pd.DataFrame, tg: pd.DataFrame, par: dict) -> list:
    cp = coconut_primary_share(par)
    out = []
    for y in (1960, 1970, 1980):
        sh = _shares(annual, "re", y, cp)
        for k, lab in (("primary", "PRI"), ("secondary", "SEC"), ("tertiary", "TER")):
            tid = f"KL_SH_{lab}_{y}-{str(y + 1)[2:]}"
            if tid in tg.index and y <= annual.year.max():
                out.append(("BT2", f"{k} share {y}-{str(y + 1)[2:]}", float(tg.loc[tid, "value"]), sh[k], 5.0, "pts"))
    return out


def _cpi_target(a: int, b: int) -> tuple[float, str]:
    """(inflation % a year between model years a and b, source). Kerala AIW CPI 1970-88; India CPI for the 1960s (proxy)."""
    k = inputs.series("cpi_agri_and_industrial_workers_kerala_1970_100", "KERALA")
    if a >= 1970 and b <= int(k.index.max()):
        return 100 * ((k[b] / k[a]) ** (1 / (b - a)) - 1), "Kerala CPI-AIW"
    i = inputs.series("FP.CPI.TOTL", "IND")
    return 100 * ((i[b] / i[a]) ** (1 / (b - a)) - 1), "India CPI (proxy)"


def bt3(annual: pd.DataFrame) -> list:
    cpi = annual.set_index("year").cpi
    out = []
    for a, b in ((1960, 1970), (1970, 1981), (1981, 1988)):
        t, src = _cpi_target(a, b)
        out.append(("BT3", f"CPI inflation {a}-{b} [{src}]", t, 100 * ((cpi[b] / cpi[a]) ** (1 / (b - a)) - 1), 1.5, "pts/yr"))
    return out


def bt6(annual: pd.DataFrame, tg: pd.DataFrame) -> list:
    a = annual.set_index("year")
    out = []
    for y in (1975, 1980, 1985, 1989):
        tid = f"KL_TAX_SDP_{y}-{str(y + 1)[2:]}"
        if tid in tg.index and y in a.index:
            out.append(("BT6", f"own tax / GSDP {y}-{str(y + 1)[2:]}", float(tg.loc[tid, "value"]), float(a.loc[y, "tax_gdp_pct"]), 2.0, "pts"))
    for y in (1985, 1990):
        tid = f"KL_DEBT_GSDP_{y}-{str(y + 1)[2:]}"
        if tid in tg.index and y in a.index:
            out.append(("BT6", f"debt / GSDP {y}-{str(y + 1)[2:]}", float(tg.loc[tid, "value"]), float(a.loc[y, "debt_gdp_pct"]), 5.0, "pts"))
    for y in (1980, 1985):
        tid = f"KL_CT_REVEXP_{y}-{str(y + 1)[2:]}"
        if tid in tg.index and y in a.index:
            out.append(("BT6x", f"central transfers / revenue spending {y}-{str(y + 1)[2:]} (extra)", float(tg.loc[tid, "value"]),
                        float(a.loc[y, "ct_pct_rev_spend"]), 10.0, "pts"))
    return out


def coconut_primary_workers(par: dict) -> float:
    """Share of the coconut-and-coir sector's base-year WORKERS that are farm workers (nuts); the rest are household coir."""
    va, parts = production.base_va(1960, par)
    _, core = production.calibrate(1960, 1, par)
    tot = float(core.L[0].sum())
    w = lambda k: float(inputs.series(f"workers_share:{k}", "KERALA")[1961]) / 100 * tot      # noqa: E731
    cv = parts["crop_va"]
    farm = (w("cultivators") + w("agricultural labourers")) * cv["coconut_coir"] / sum(cv.values())
    return farm / float(core.L[0, production.IX["coconut_coir"]])


def bt9(annual: pd.DataFrame, par: dict) -> list:
    """Census 1971 and 1981 are taken in March, so they are compared with model years 1970 and 1980 (fiscal 1970-71, 1980-81).
    The coconut sector is split by its base-year worker mix, not its value-added mix. The Census changed its worker
    definition between 1961 and 1971, which affects the targets and the model's labour input alike."""
    cp = coconut_primary_workers(par)
    out = []
    for cy in (1971, 1981):
        sh = _shares(annual, "emp", cy - 1, cp)
        for k in ("primary", "secondary", "tertiary"):
            t = float(inputs.series(f"workers_share:{k}", "KERALA")[cy])
            out.append(("BT9", f"workers in {k} {cy}", t, sh[k], 5.0, "pts"))
    return out


def bt_extra(states: dict, annual: pd.DataFrame) -> list:
    """Informational (not in the pass count): nominal GDP level against DES NSDP, and the volatility of annual inflation."""
    n = inputs.series("nsdp_current:Net State Domestic Product", "KERALA") / 100
    out = []
    for y in (1970, 1980, 1990):
        if y in states:
            out.append(("BT0x", f"nominal GDP {y} (Rs crore, bar = 15% of target)", float(n[y]), float(annual.set_index("year").gdp_crore[y]),
                        0.15 * float(n[y]), "Rs crore"))
    cpi = annual.set_index("year").cpi
    infl = 100 * (cpi / cpi.shift(1) - 1).dropna()
    ind = inputs.series("FP.CPI.TOTL", "IND")
    ti = 100 * (ind / ind.shift(1) - 1).loc[1961:1990]
    out.append(("BT3x", "sd of annual CPI inflation 1961-90 (India CPI as proxy)", float(ti.std()), float(infl.loc[1961:1990].std()), 3.0, "pts"))
    out.append(("BT3x", "largest one-year CPI fall 1961-90 (India CPI as proxy)", float(ti.min()), float(infl.loc[1961:1990].min()), 3.0, "pts"))
    return out


def run_all(D: int = 1, seed: int = 0, end: int = 1990):
    par = production.load_params()
    m = pipeline.run("real", 1960, end, D=D, seed=seed)
    annual = pipeline.annual(m.states)
    re = pd.DataFrame([{"year": y, **{f"re_{k}": float(100 * (s["output_real"][:, 0, j] / s["output_real"][:, 0].sum(1)).mean())
                                        for j, k in enumerate(SECTORS)}} for y, s in sorted(m.states.items())])
    annual = annual.merge(re, on="year")
    tg = targets()
    rows = bt1(m.states, tg) + bt2(annual, tg, par) + bt3(annual) + bt6(annual, tg) + bt9(annual, par) + bt_extra(m.states, annual)
    df = pd.DataFrame(rows, columns=["bt", "test", "target", "model", "bar", "unit"])
    df["error"] = df.model - df.target
    df["pass"] = df.error.abs() <= df.bar
    return df, annual, m


def report(df: pd.DataFrame, annual: pd.DataFrame, notes: str = "") -> str:
    main = df[~df.bt.str.endswith("x") & ~df.test.str.contains("1960-61")]       # extras and the calibration year are not counted
    lines = ["# Economic engine: real-mode backtest (E1-7)", "",
             "Real mode, base 1960-61, run to 1990-91, one central draw. Bars are DESIGN section 5's and were not moved. "
             f"**{int(main['pass'].sum())} of {len(main)} tests pass.**", "",
             "| Test | Target | Model | Error | Bar | Result |", "|---|---|---|---|---|---|"]
    for _, r in df.iterrows():
        lines.append(f"| {r.bt} {r.test} | {r.target:.2f} | {r.model:.2f} | {r.error:+.2f} | ±{r.bar:g} {r.unit} | "
                     f"{'pass' if r['pass'] else '**FAIL**'} |")
    if notes:
        lines += ["", notes]
    return "\n".join(lines)
