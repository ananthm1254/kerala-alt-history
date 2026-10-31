"""G-BT1 (D5 section 10, T-0068b item 3): does the government agent choose the real Kerala acts, at about the real time, from the real ruling side?

Rebuilt on the real-mode harness (`gbt_real.py`): the fixture is `gbt_fixtures.yaml` `kerala` (21 acts whose dates are [S] at source or agreed by
two independent repo sources; the real governments 1957-75 of the R-C-X chronology), the catalogue is every transplant and mirror entry plus the
decoys. Bar: 50% of the real acts chosen within +-36 months of the real date by the real ruling side; the baseline is the same run with random
picks. Run from sim/: `python -m backtests.g_bt1 [n_seeds]`.
"""
from __future__ import annotations

import sys

from backtests.gbt_real import Harness

ORIGINS = ("transplant", "mirror")


def run_bt1(n_seeds: int = 30, cfg: dict | None = None, harness: Harness | None = None) -> dict:
    h = harness or Harness("kerala", ORIGINS, cfg=cfg)
    out = h.score(n_seeds, "agent", cfg)
    base = h.score(n_seeds, "random", cfg)
    return {"agent": out, "random": base, "bar": 0.50, "pass": out["score"] >= 0.50, "n_rows": len(h.rows)}


if __name__ == "__main__":
    r = run_bt1(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
    a, b = r["agent"], r["random"]
    print(f"G-BT1: agent {a['score']:.3f} (sd {a['sd']:.3f}) against random {b['score']:.3f}; bar 0.50; {r['n_rows']} real acts; "
          f"executive/yr {a['executive_per_year']:.1f}, bills/yr {a['bills_per_year']:.1f}, decoys chosen/run {a['decoys_chosen_per_run']:.1f}")
    for k, v in a["rows"].items():
        print(f"  {v:.2f}  (random {b['rows'][k]:.2f})  {k}")
