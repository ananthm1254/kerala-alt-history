"""Export Core v3's IMD Kerala rain table as monthly ratios to the normal, one row per weather year, for the Rust
engine's monsoon block bootstrap (Milestone 9D). Output: rust/kerala_econ/config/kerala_full/imd_rain_years.csv
(year, m1..m12). Each month's ratio is the trailing three-month rain over its normal (see the code), clipped to [0.2, 4.0] (the engine's rain clip) and then rescaled so the
table's mean ratio is exactly 1.0 in every month (the bootstrap is mean-preserving).

Run from the repo root:  PYTHONPATH=sim python tools/export_imd_rain_years.py
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))
from kerala_sim.core_v3.kits import rain_arrays  # noqa: E402

OUT = ROOT / "rust" / "kerala_econ" / "config" / "kerala_full" / "imd_rain_years.csv"


def main() -> None:
    y0, arr, normal = rain_arrays()
    # The engine's rain ratio stands for soil moisture and river flow, which integrate rain over a few months: a month's
    # ratio is the trailing three-month rain over its normal (the dry months' single-month ratios swing from 0.2 to 4).
    flat = arr.reshape(-1)
    nflat = np.tile(normal, len(arr))
    c, cn = np.cumsum(flat), np.cumsum(nflat)
    k = 3
    num = c.copy(); den = cn.copy()
    num[k:] = c[k:] - c[:-k]; den[k:] = cn[k:] - cn[:-k]
    ratio = np.clip((num / den).reshape(arr.shape), 0.2, 4.0)
    ratio = ratio / ratio.mean(axis=0)
    lines = ["year," + ",".join(f"m{m}" for m in range(1, 13))]
    for i, row in enumerate(ratio):
        lines.append(f"{y0 + i}," + ",".join(f"{v:.6f}" for v in row))
    OUT.write_text("\n".join(lines) + "\n", newline="\n")
    print(f"{len(ratio)} years {y0}-{y0 + len(ratio) - 1} -> {OUT}")


if __name__ == "__main__":
    main()
