"""Economic engine CLI (stub until E1). Run from ``sim/``:  ``../.venv/Scripts/python -m kerala_sim.econ <command>``

  run --from Y --to Y [--draws N] [--seed S] [--zero] [--log]   --zero: check the E0 framework on a zero state
  run --real --from 1960 --to 1990 [--draws N] [--log]          real mode (E1-1): base 1960-61, production and prices
  ensemble --draws N                                          Monte Carlo draws (E1)
  backtest [--ids BT1,BT2]                                    real-mode backtests (E1-7)
  report [--year Y]                                           yearly economy tables (E1-6)
  budget --year Y                                             budget document for legislature/money.py (E1-2)
  legacy                                                      reproduce the 1947-48 monthly economy via legacy.py (E0-4)
  benchmark [--write] [--log]                                 the 1948 benchmark balanced to canon (E0-5); --write updates BENCHMARK_1948.md

Runs are logged through ``kerala_sim.runlog.Run`` (engine id ``econ``) only when ``--log`` is given.
"""
from __future__ import annotations

import argparse
import sys

from ..runlog import Run
from . import accounts
from .state import Dims, EconState

PENDING = {"ensemble": "E1", "backtest": "E1-7", "report": "E1-6", "budget": "E1-2"}


def cmd_real(a) -> int:
    from . import production
    states, _ = production.run(a.start, a.to, D=a.draws, seed=a.seed)
    for s in states.values():
        accounts.check_all(s)
    df = production.annual(states)
    cols = ["year", "gdp_crore", "real_growth_pct", "cpi", "rer_tn", "va_rice_food", "va_public_admin_edu_health",
            "emp_rice_food", "emp_trade_transport_tourism"]
    print(df[df.year % 5 == 0][cols].round(2).to_string(index=False))
    if a.log:
        with Run(engine="econ", period=f"{a.start}-{a.to}", seed=a.seed, tag="real", overwrite=True,
                 inputs={"draws": a.draws, "mode": "real", "params": "params/econ_production.yaml"}) as run:
            run.summary = (f"E1-1 real mode {a.start}-{a.to}, {a.draws} draw(s): production and prices only "
                           "(no remittances, fiscal or external modules yet)")
            df.to_csv(run.dir / "annual.csv", index=False)
            states[a.to].save(run.dir / "state")
    return 0


def cmd_run(a) -> int:
    if a.real:
        return cmd_real(a)
    if not a.zero:
        print("run: use --real (E1-1 real mode) or --zero (E0 framework check); sovereign mode arrives with E1-6")
        return 2
    s = EconState.zeros(a.start, Dims(D=a.draws))
    accounts.check_all(s)
    print(f"zero state {a.start}: draws={a.draws}, fields={len(s.a)}, invariants hold")
    if a.log:
        with Run(engine="econ", period=f"{a.start}-{a.to}", seed=a.seed, tag="zero", overwrite=True,
                 inputs={"draws": a.draws, "zero": True}) as run:
            run.summary = f"E0 zero-state check, {a.draws} draw(s); invariants hold"
            s.save(run.dir / "state")
    return 0


def cmd_legacy(a) -> int:
    from . import legacy
    res = legacy.run_1947_48(seed=a.seed)
    print(res.summary())
    return 0


def cmd_benchmark(a) -> int:
    from pathlib import Path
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
    r = sub.add_parser("run")
    r.add_argument("--from", dest="start", type=int, default=1948)
    r.add_argument("--to", type=int, default=1949)
    r.add_argument("--draws", type=int, default=1)
    r.add_argument("--seed", type=int, default=1948)
    r.add_argument("--zero", action="store_true")
    r.add_argument("--real", action="store_true")
    r.add_argument("--log", action="store_true")
    for name in PENDING:
        q = sub.add_parser(name)
        q.add_argument("--draws", type=int, default=1)
        q.add_argument("--year", type=int)
        q.add_argument("--ids")
    lg = sub.add_parser("legacy")
    lg.add_argument("--seed", type=int, default=1948)
    bmp = sub.add_parser("benchmark")
    bmp.add_argument("--write", action="store_true")
    bmp.add_argument("--log", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "benchmark":
        return cmd_benchmark(a)
    if a.cmd == "run":
        return cmd_run(a)
    if a.cmd == "legacy":
        return cmd_legacy(a)
    print(f"{a.cmd}: not built yet (packet {PENDING[a.cmd]}); see sim/kerala_sim/econ/STATUS.md")
    return 2


if __name__ == "__main__":
    sys.exit(main())
