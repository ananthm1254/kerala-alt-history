"""Run every backtest, freeze fitted parameters into sim/params/, write sim/backtests/REPORT.md
and charts. Usage (from sim/):  ../.venv/Scripts/python backtests/run_all.py
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import bt_climate, bt_demography, bt_fiscal, bt_military, bt_politics  # noqa: E402,E401

from kerala_sim import data, params  # noqa: E402

FIG = HERE / "figures"


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(f"{v:,.0f}" if isinstance(v, float) and abs(v) >= 1000 else
                                     (f"{v:.3g}" if isinstance(v, float) else str(v)) for v in r) + " |")
    return "\n".join(out)


def chart_demography(d):
    FIG.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.4))
    for ax, unit in zip(axes, bt_demography.REAL_UNITS):
        s = d["sim"][d["sim"].unit == unit]
        c = data.census(unit, "medium")
        ax.plot(s.year, s.total / 1e6, color="#2a6f97", label="model")
        ax.scatter(c.year, c.total / 1e6, color="#c8553d", zorder=3, s=18, label="census")
        ax.axvline(bt_demography.FIT_MAX + 0.5, color="grey", ls=":", lw=1)
        ax.set_title(unit.replace("_", " ").title(), fontsize=10)
        ax.set_ylabel("million")
    axes[0].legend(fontsize=8)
    fig.suptitle("Demography backtest — fit to 1921 (left of dotted line), holdout 1931–41", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "demography.png", dpi=110)
    plt.close(fig)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    d = bt_demography.run()
    params.save("demography", d["params"], {"fitted": dt.date.today().isoformat(), "by": "backtests/bt_demography.py",
                                            "window": "census points to 1921"})
    c = bt_climate.run()
    f = bt_fiscal.run()
    params.save("fiscal", {"rho": f["rho_1810rs_per_head"], "reform_step_1865": f["reform_step"]},
                {"fitted": dt.date.today().isoformat(), "by": "backtests/bt_fiscal.py", "units": "1810 rupees per head"})
    m = bt_military.run()
    params.save("military", m["params"], {"fitted": dt.date.today().isoformat(), "by": "backtests/bt_military.py"})
    chart_demography(d)
    po = bt_politics.main()            # writes REPORT_politics.md and params/politics.yaml
    po_v = {k: po[k]["verdict"] for k in ("b1", "b2", "b3", "b4", "b5", "b6") if po.get(k)}

    rep = [f"# Backtest report\n\n*Generated {dt.date.today().isoformat()} by `sim/backtests/run_all.py`. "
           "Fitted parameters frozen in `sim/params/`.*\n",
           "| Engine | Test | Result | Verdict |", "|---|---|---|---|",
           f"| Demography | census totals, fit ≤1921, holdout 1931–41 (±5%) | fit RMSE {d['fit_rmse_pct']}%, holdout MAE "
           f"{d['holdout_mae_pct']}% | **{d['verdict']}** |",
           f"| Climate | leave-one-epoch-out coverage; 1924 flood flagged | "
           f"{int(c['coverage'].covered.sum())}/4 epochs covered | **{c['verdict']}** |",
           f"| Fiscal | Travancore revenue, fit 1807–1855, holdout 1903 (±15%) | 1903 error "
           f"{f['table'][f['table'].year == 1903].error_pct.iloc[0]:.1f}% | **{f['verdict']}** |",
           f"| Military | 17 battles 1746–1803, leave-one-out Brier vs baselines | {m['brier']['model (LOO)']} vs "
           f"{m['brier']['bigger army wins (LOO)']} (headcount) / 0.25 (coin) | **{m['verdict']}** |",
           "| Politics | B1-B6, see [REPORT_politics.md](REPORT_politics.md) | " +
           ", ".join(f"{k.upper()} {v}" for k, v in po_v.items()) + " | see report |",
           "\n## Demography\n", "![demography](figures/demography.png)\n",
           "Parameters: " + ", ".join(f"{k}={v}" for k, v in d["params"].items()) + "\n",
           md(d["totals"]), "\n**Religion shares (%)**\n", md(d["religion"]),
           "\n## Climate\n", f"Single-year bootstrap KS p-values: early split {c['ks_early']}, late split {c['ks_late']} "
           "(both reject stationarity → epoch sampling).\n", md(c["coverage"]), "\n", md(c["conditional"]),
           "\n## Fiscal\n", f"rho = {f['rho_1810rs_per_head']} rupees (1810 prices) per head; CV across 1807–55 "
           f"points {f['fit_cv_pct']}%; measured 'Madhava Rao step' = {f['reform_step']} (no real per-head change). "
           f"Six-heads→total ratio {f['six_heads_ratio']} (assumption).\n", md(f["table"]),
           "\n## Military\n", "Parameters: " + ", ".join(f"{k}={v}" for k, v in m["params"].items()) + "\n",
           md(m["loo"])]
    (HERE / "REPORT.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep[:8]))


if __name__ == "__main__":
    main()
