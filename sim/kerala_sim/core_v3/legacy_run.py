"""Stage 4 legacy baseline: one autonomous run of the existing World, 1962-01 to 1966-12, from the approved 1961 World (pattern: tools/pilot_run.py).
Tag v3trial-legacy. Run from sim/ with KSIM_RUNS set to the main checkout's runs. Writes core_v3_out/v3trial-legacy.json after every year (indicators
by month, timing per year) and, with --profile, a cProfile summary. Nothing is written to the runs folder."""
from __future__ import annotations

import cProfile
import io
import json
import os
import pstats
import sys
import time
import traceback
from pathlib import Path

TAG = "v3trial-legacy"
OUT = Path(__file__).resolve().parents[2] / "core_v3_out"


def main(end_year: int = 1966, profile: bool = True) -> None:
    from kerala_sim.world import steer as S
    from kerala_sim.world.runner import CanonSource, run
    runs = Path(os.environ["KSIM_RUNS"])
    st = S.validate({"year": 1962, "seeds": {"canon": 1962}, "start_from": "world-1961-01_1961-12-steer-s1961/world_approved", "reseed": True,
                     "clear_halt": True, "autonomy": {"autonomous": True}})
    w = S.load_world(st, runs_root=runs)
    w.steer = st
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = False
    res = {"tag": TAG, "years": {}, "months": {}, "timing": {}, "errors": []}
    pr = cProfile.Profile() if profile else None
    t_all = time.time()
    for y in range(1962, end_year + 1):
        t = time.time()
        try:
            if pr:
                pr.enable()
            run(w, f"{y}-01", f"{y}-12", canon_source=CanonSource())
            if pr:
                pr.disable()
        except Exception as e:
            if pr:
                pr.disable()
            res["errors"].append({"year": y, "error": repr(e)[:2000], "trace": traceback.format_exc()[-3000:]})
            OUT.joinpath(TAG + ".json").write_text(json.dumps(res, default=str), encoding="utf-8")
            break
        res["timing"][y] = round(time.time() - t, 1)
        for k, v in w.history.items():
            if k.startswith(str(y)):
                res["months"][k] = {a: b for a, b in (v.get("indicators") or {}).items() if isinstance(b, (int, float, str, bool)) or b is None}
        for ch in ("econ.year", "politics.approval", "households.month", "rbk.sheet"):
            try:
                val = w.get(ch, "v3trial")
                res["years"].setdefault(y, {})[ch] = {a: b for a, b in val.items() if isinstance(b, (int, float, str, bool)) or b is None}
            except Exception:
                pass
        res["halt"] = getattr(w, "halt", None)
        OUT.joinpath(TAG + ".json").write_text(json.dumps(res, default=str), encoding="utf-8")
        print(y, res["timing"][y], flush=True)
    res["total_seconds"] = round(time.time() - t_all, 1)
    OUT.joinpath(TAG + ".json").write_text(json.dumps(res, default=str), encoding="utf-8")
    if pr:
        s = io.StringIO()
        pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(25)
        OUT.joinpath(TAG + "-profile.txt").write_text(s.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1966)
