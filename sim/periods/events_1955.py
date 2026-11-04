"""The 1955 drawn details the steering file names but no engine draws (run events-1955-s1955); non-engine steering (user 2026-11-03).

S2, the Cochin dock contract affair (exposed in April in the steering run's menu draw): `actor: a minister drawn from the cabinet roster`, `then: resignation_p 0.4`.
The minister is drawn from the simulated (◆) ministers whose portfolio could let a port contract under the World Bank loan, so that no real person is cast in
an invented scandal (method, Claude 2026-11-04): that is Public Works (E. Kesavan) alone. The resignation is drawn with its own seed.

Usage (from sim/):  PYTHONPATH=. ../.venv/Scripts/python periods/events_1955.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUN = "events-1955-s1955"
SEED = 19550401
CANDIDATES = [("E. Kesavan", "Public Works", 1.0)]        # (◆) ministers able to let a port contract; real ministers excluded
RESIGNATION_P = 0.4                                      # steer/1955.yaml S2 then.resignation_p


def main():
    rng = np.random.default_rng(SEED)
    w = np.array([c[2] for c in CANDIDATES], float)
    i = int(rng.choice(len(CANDIDATES), p=w / w.sum()))
    u = float(rng.random())
    name, office, _ = CANDIDATES[i]
    out = {"run_id": RUN, "seed": SEED, "S2": {"minister": name, "office": office, "candidates": [c[0] for c in CANDIDATES],
                                               "resignation_p": RESIGNATION_P, "draw": round(u, 4), "resigns": u < RESIGNATION_P}}
    rdir = ROOT / "runs" / RUN
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
