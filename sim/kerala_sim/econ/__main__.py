"""Economic engine CLI. Run from ``sim/``:  ``../.venv/Scripts/python -m kerala_sim.econ <command>``

  run --real --from 1960 --to 1990 [--draws N] [--seed S] [--log]    real mode: Kerala inside India, base 1960-61 (backtests)
  run --sovereign --to Y [--draws N] [--seed S] [--log]             sovereign mode from the approved 1948 benchmark (canon pipeline)
  run --zero [--from Y]                                              check the E0 framework on a zero state
  ensemble --draws N [--real | --sovereign] [--to Y]                 Monte Carlo bands (5/50/95 percent) of the headline series
  backtest [--ids BT1,BT2] [--draws N] [--write]                     real-mode backtests BT1-3, 6, 9; --write refreshes REPORT_econ.md
  report [--year Y] [--real]                                         yearly economy table (sovereign by default)
  budget --year Y [--seed S]                                         the budget document for the July session of year Y (lakh)
  legacy                                                             reproduce the 1947-48 monthly economy via legacy.py (E0-4)
  benchmark [--write] [--log]                                        the 1948 benchmark balanced to canon (E0-5)

Runs are logged through ``kerala_sim.runlog.Run`` (engine id ``econ``) only when ``--log`` is given.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from ..runlog import Run
from . import accounts
from .state import Dims, EconState

HEAD = ["year", "gdp_crore", "real_growth_pct", "cpi", "tax_gdp_pct", "rev_spend_gdp_pct", "debt_gdp_pct", "exports_gdp_pct",
        "remit_gdp_pct", "reserves", "unemployment_pct", "poverty_pct", "gini"]


def _run_model(a, mode: str):
    from . import pipeline
    start = a.start if mode == "real" else 1948
    return pipeline.run(mode, start, a.to, D=a.draws, seed=a.seed)


def cmd_run(a) -> int:
    if a.zero:
        s = EconState.zeros(a.start, Dims(D=a.draws))
        accounts.check_all(s)
        print(f"zero state {a.start}: draws={a.draws}, fields={len(s.a)}, invariants hold")
        return 0
    if not (a.real or a.sovereign):
        print("run: use --real, --sovereign or --zero")
        return 2
    from . import pipeline
    mode = "real" if a.real else "sovereign"
    m = _run_model(a, mode)
    df = pipeline.annual(m.states)
    print(df[df.year % 5 == 0][HEAD].round(2).to_string(index=False) if mode == "real" else df[HEAD].round(2).to_string(index=False))
    for p in m.proposals:
        print("PROPOSAL (needs the user's approval):", p)
    if a.log:
        start = a.start if mode == "real" else 1948
        with Run(engine="econ", period=f"{start}-{a.to}", seed=a.seed, tag=f"{mode}-e1", overwrite=True,
                 inputs={"draws": a.draws, "mode": mode, "params": ["econ_production", "econ_fiscal", "econ_external",
                                                                      "econ_labour_households", "econ_firms_migration",
                                                                      "econ_pipeline"]}) as run:
            run.summary = f"E1 {mode} mode {start}-{a.to}, {a.draws} draw(s): all blocks joined (pipeline.py)"
            df.to_csv(run.dir / "annual.csv", index=False)
            m.states[a.to].save(run.dir / "state")
    return 0


def cmd_ensemble(a) -> int:
    from . import pipeline
    mode = "sovereign" if a.sovereign else "real"
    m = _run_model(a, mode)
    s = m.states[a.to]
    rows = {"gdp (Rs crore)": s["gdp"], "debt (Rs crore)": s["debt"], "cpi": s["cpi"][:, 0], "poverty (%)": s["poverty"][:, 0],
            "reserves (Rs crore)": s["reserves"], "unemployed (thousand)": s["unemployed"][:, 0]}
    print(f"{mode} {a.to}, {a.draws} draws (5th / 50th / 95th percentile)")
    for k, v in rows.items():
        p = np.percentile(v, [5, 50, 95])
        print(f"  {k:<24}{p[0]:>12,.2f}{p[1]:>12,.2f}{p[2]:>12,.2f}")
    return 0


def cmd_backtest(a) -> int:
    from . import backtest
    df, annual, _ = backtest.run_all(D=a.draws)
    if a.ids:
        df = df[df.bt.isin(a.ids.split(","))]
    print(df.round(2).to_string(index=False))
    main = df[~df.bt.str.endswith("x") & ~df.test.str.contains("1960-61")]
    print(f"\n{int(main['pass'].sum())} of {len(main)} pass")
    if a.write:
        out = Path(__file__).with_name("REPORT_econ.md")
        head, sep, tail = (out.read_text(encoding="utf-8") if out.exists() else "").partition("<!-- notes -->")
        out.write_text(backtest.report(df, annual) + "\n\n<!-- notes -->" + (tail if sep else "\n"), encoding="utf-8")
    return 0


def cmd_report(a) -> int:
    from . import pipeline
    mode = "real" if a.real else "sovereign"
    a.to = a.year or (1990 if a.real else 1955)
    m = _run_model(a, mode)
    df = pipeline.annual(m.states)
    print(df[df.year == a.year][HEAD].round(2).to_string(index=False) if a.year else df[HEAD].round(2).to_string(index=False))
    return 0


def cmd_budget(a) -> int:
    from . import feeds
    if not a.year:
        print("budget: --year Y is required")
        return 2
    m = feeds.run_canon(a.year, seed=a.seed)
    print(feeds.budget_document(m, a.year).text())
    return 0


def cmd_legacy(a) -> int:
    from . import legacy
    res = legacy.run_1947_48(seed=a.seed)
    print(res.summary())
    return 0


def cmd_benchmark(a) -> int:
    from . import benchmark
    bm = benchmark.build()
    tab = benchmark.table(bm)
    print(tab)
    if a.write:
        out = Path(__file__).with_name("BENCHMARK_1948.md")
        head, sep, _ = out.read_text(encoding="utf-8").partition("<!-- tables -->")
        out.write_text(head + sep + "\n" + tab + "\n", encoding="utf-8")
    if a.log:
        with Run(engine="econ", period="1948", seed=0, tag="benchmark", overwrite=True,
                 inputs={"params": "params/econ_benchmark_1948.yaml"}) as run:
            run.summary = "1948 benchmark (E0-5), approved by the user 2026-10-21"
            bm.state.save(run.dir / "state")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m kerala_sim.econ", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("run", "ensemble", "backtest", "report", "budget"):
        q = sub.add_parser(name)
        q.add_argument("--from", dest="start", type=int, default=1960)
        q.add_argument("--to", type=int, default=1990)
        q.add_argument("--draws", type=int, default=1)
        q.add_argument("--seed", type=int, default=1948 if name == "budget" else 0)
        q.add_argument("--year", type=int)
        q.add_argument("--ids")
        q.add_argument("--zero", action="store_true")
        q.add_argument("--real", action="store_true")
        q.add_argument("--sovereign", action="store_true")
        q.add_argument("--log", action="store_true")
        q.add_argument("--write", action="store_true")
    lg = sub.add_parser("legacy")
    lg.add_argument("--seed", type=int, default=1948)
    bmp = sub.add_parser("benchmark")
    bmp.add_argument("--write", action="store_true")
    bmp.add_argument("--log", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "run" and a.sovereign and "--to" not in (argv or sys.argv):
        a.to = 1949
    return {"run": cmd_run, "ensemble": cmd_ensemble, "backtest": cmd_backtest, "report": cmd_report, "budget": cmd_budget,
            "legacy": cmd_legacy, "benchmark": cmd_benchmark}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
