"""Real-mode backtest of the production layer, 1960-1990 (D20 P3/P7).

The econ engine runs in real mode from 1960 (pipeline.run); the production layer is calibrated on its 1960 row (exact
by sector, A-PD-19) and stepped each year 1961-1990 with inputs built from econ's annual rows the same way the World
adapter builds them (A-PD-27), real mode (techniques arrive at India's year, A-PD-10), the nominal wage from econ's
mean wage. Then:

  PC1  consistency: each sector's real value added growth 1960-90 against econ's own (bar 1.5 pts a year). The two
       models are built differently (econ: supply side and catch-up TFP; prod: demand, prices and techniques), so a
       large gap is a finding, not something to tune away (CLAUDE.md: change a logged assumption, never the output).
  PB1  real GSDP growth by decade against the State accounts (econ's BT1 targets), on prod's real value added.
  PB2  output shares primary / secondary / tertiary 1970, 1980 (econ's BT2 targets and coconut split).
  PB9  workers shares 1971, 1981 Census (econ's BT9).
  PD1  HYV share of Kerala's rice area, 1970 (prod_tech_diffusion.csv) against paddy.hyv's output share x yield.
  PD2  first use: a technique with a known first Kerala year (techniques.csv kerala_first) has output within 3 years.
Writes REPORT_backtest.md next to this file when run as a script. Failures are reported, not hidden.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from ..econ import backtest as ebt
from ..econ import pipeline
from ..econ.state import SECTORS as ESECTORS
from ..paths import MANUAL
from ..world.engines.prod import world_inputs
from . import calibrate, catalog, kernel
from .catalog import PDIR, SECTORS

HERE = Path(__file__).parent


def econ_real(start: int = 1960, end: int = 1990) -> tuple[pd.DataFrame, object]:
    m = pipeline.run("real", start, end)
    a = pipeline.annual(m.states)
    extra = pd.DataFrame([{"year": y, **{f"re_{k}": float(100 * (s["output_real"][:, 0, j] / s["output_real"][:, 0].sum(1)).mean())
                                         for j, k in enumerate(ESECTORS)},
                           **{f"rl_{k}": float(s["output_real"][:, 0, j].mean()) for j, k in enumerate(ESECTORS)}}
                          for y, s in sorted(m.states.items())])
    return a.merge(extra, on="year"), m


def run_prod(annual: pd.DataFrame, cat=None, par=None, mode: str = "real", shocks: dict | None = None, world_prices: bool = True):
    """Calibrate on the first row, step every later row. Returns (rows by year, final state, outputs by year)."""
    par = par or catalog.load_params()
    cat = cat or catalog.load(par)
    rows = annual.sort_values("year").to_dict("records")
    y0 = rows[0]
    st = calibrate.build(cat, par, calibrate.targets_from_econ_year(y0))
    base = {k: y0[k] for k in ("year", "workers_k", "investment_share", "rev_spend_gdp_pct", "cpi")}
    base.update({k: v for k, v in y0.items() if k.startswith(("va_", "emp_"))})
    base["_real_index"] = 1.0
    ri = 1.0
    outs = {}
    pb = None
    if world_prices:                                       # A-PD-37
        from .prices import border_index
        cpi = annual.set_index("year").cpi
        pb = border_index(cat, int(y0["year"]), range(int(y0["year"]), int(rows[-1]["year"]) + 1), cpi)
    for y in rows[1:]:
        ri *= 1.0 + float(y.get("real_growth_pct") or 0.0) / 100.0
        inp = world_inputs({**y, "_real_index": ri}, base, None, None, None, mode)
        inp["wage_index"] = float(y["wage_mean"]) / float(y0["wage_mean"])
        if pb is not None:
            inp["p_border"] = pb[int(y["year"])]
        if shocks and int(y["year"]) in shocks:
            inp.update(shocks[int(y["year"])])
        st, out = kernel.step(st, cat, par, inp)
        outs[int(y["year"])] = out
    return outs, st, cat, par


def prod_annual(outs: dict, st) -> pd.DataFrame:
    rows = []
    first = {"va_real_s": st.cal["va_real_s"], "emp_s": st.cal["emp_s"]}
    for y, o in [(min(outs) - 1, first)] + sorted(outs.items()):
        va, emp = o["va_real_s"], o["emp_s"]
        r = {"year": y, "va_real_total": float(va.sum())}
        r.update({f"re_{s}": 100 * float(va[j] / va.sum()) for j, s in enumerate(SECTORS)})
        r.update({f"emp_{s}": 100 * float(emp[j] / emp.sum()) for j, s in enumerate(SECTORS)})
        r.update({f"rl_{s}": float(va[j]) for j, s in enumerate(SECTORS)})
        rows.append(r)
    return pd.DataFrame(rows)


def cagr(a: float, b: float, n: int) -> float:
    return 100 * ((b / a) ** (1 / n) - 1) if a > 0 and b > 0 else float("nan")


def tests(annual: pd.DataFrame, pa: pd.DataFrame, outs: dict, st, cat, par) -> pd.DataFrame:
    rows = []
    va0 = st.cal["va_real_s"]
    e = annual.set_index("year")
    p = pa.set_index("year")
    end = int(p.index.max())
    # PC1: sector growth against econ
    for j, s in enumerate(SECTORS):
        if va0[j] <= 0:
            continue                                      # a sector with nothing at the base (it_business in 1960)
        eg = cagr(float(e.loc[1960, f"rl_{s}"]), float(e.loc[end, f"rl_{s}"]), end - 1960)
        pg = cagr(float(va0[j]), float(p.loc[end, f"rl_{s}"]), end - 1960)
        rows.append(("PC1", f"{s} real VA growth 1960-{end} vs econ", eg, pg, 1.5, "pts/yr"))
    # PB1: decade growth against the State accounts
    tg = ebt.targets()
    tot = {1960: float(va0.sum()), **{int(y): float(v) for y, v in p.va_real_total.items()}}
    for a, b in ((1960, 1970), (1970, 1980), (1980, 1990)):
        tid = f"KL_SDP_G_{a}-{str(a + 1)[2:]}/{b}-{str(b + 1)[2:]}"
        if tid in tg.index and b <= end:
            rows.append(("PB1", f"real GSDP growth {a}-{b}", float(tg.loc[tid, "value"]), cagr(tot[a], tot[b], b - a), 1.0, "pts/yr"))
    # PB2 / PB9: shares, through econ's own functions on prod's columns
    epar = ebt.production.load_params()
    pa2 = pa.copy()
    for r in ebt.bt2(pa2, tg, epar):
        if "1960-61" not in r[1]:
            rows.append(("PB2",) + tuple(r[1:]))
    for r in ebt.bt9(pa2, epar):
        rows.append(("PB9",) + tuple(r[1:]))
    # PD1: HYV share of rice area 1970
    dif = pd.read_csv(MANUAL / "prod_tech_diffusion.csv")
    h = dif[(dif.tech_id == "paddy_hyv_irri") & (dif.region == "Kerala") & (dif.year == 1970)]
    if len(h) and 1970 in outs:
        t = cat.ti("paddy.hyv")
        fam = [cat.tech_ids[k] for k in range(cat.T) if t in cat.ancestors[k]]       # HYV and what is built on it
        sh = {k: outs[1970]["tech_share"].get(k, 0.0) for k in fam}
        area_new = sum(v * cat.land_rel[cat.ti(k)] for k, v in sh.items())
        area = area_new / max(area_new + (1 - sum(sh.values())) * cat.land_rel[cat.ti("paddy.base")], 1e-12)
        rows.append(("PD1", "HYV share of Kerala rice area 1970 (in-sample: sets A-PD-35)", float(h.value.iloc[0]), 100 * area, 10.0, "pts"))
    # PD2: first use in Kerala
    tx = pd.read_csv(PDIR / "techniques.csv")
    fy = cat.first_year("real", par)
    for _, r in tx[tx.kerala_first.notna()].iterrows():
        kf = int(r.kerala_first)
        if kf + 3 > end or kf < 1961:
            continue
        t = cat.ti(r.tech_id)
        used = next((y for y in sorted(outs) if outs[y]["tech_share"].get(r.tech_id, 0.0) > 0), None)
        rows.append(("PD2", f"first use {r.tech_id} (Kerala {kf}; available {int(fy[t]) if fy[t] < 99999 else 'never'})", float(kf),
                     float(used) if used else float("nan"), 3.0, "year"))
    df = pd.DataFrame(rows, columns=["bt", "test", "target", "model", "bar", "unit"])
    df["error"] = df.model - df.target
    df["pass"] = df.error.abs() <= df.bar
    return df


def report(df: pd.DataFrame, pa: pd.DataFrame, annual: pd.DataFrame, notes: str = "") -> str:
    lines = ["# Production layer (D20): real-mode backtest", "",
             "Econ real mode 1960-1990 drives the production layer (calibrated exactly on 1960, real-mode technique years). "
             "Bars were set before the run and not moved. Generated by `python -m kerala_sim.prod.backtest`.", ""]
    for bt, g in df.groupby("bt", sort=False):
        lines.append(f"## {bt}: {int(g['pass'].sum())} of {len(g)} pass")
        lines.append("")
        lines.append("| test | target | model | error | bar | unit | pass |")
        lines.append("|---|---|---|---|---|---|---|")
        for r in g.itertuples():
            f = lambda v: "n/a" if pd.isna(v) else f"{v:.2f}"      # noqa: E731
            lines.append(f"| {r.test} | {f(r.target)} | {f(r.model)} | {f(r.error)} | {r.bar} | {r.unit} | {'✓' if r._8 else '✗'} |")
        lines.append("")
    if notes:
        lines += ["## Reading", "", notes, ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    annual, _ = econ_real()
    outs, st, cat, par = run_prod(annual)
    pa = prod_annual(outs, st)
    df = tests(annual, pa, outs, st, cat, par)
    pd.set_option("display.width", 200)
    print(df.to_string())
    notes = Path(argv[0]).read_text(encoding="utf-8") if argv else ""
    (HERE / "REPORT_backtest.md").write_text(report(df, pa, annual, notes), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
