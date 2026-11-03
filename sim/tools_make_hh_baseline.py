"""Write params/households_baseline.json (A-HH-11): run the 1952 steering year with the households engine in shadow and no baseline file, and store the
engine's 3-month mean deprived share by calendar month (12 x division x community x class). Re-run it only when the engine's parameters change
(delete the old file first; the engine then captures)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kerala_sim.world import steer, runner  # noqa: E402
from kerala_sim.world.runner import CanonSource  # noqa: E402

OUT = Path(__file__).resolve().parent / "params" / "households_baseline.json"

if __name__ == "__main__":
    if OUT.exists():
        sys.exit(f"{OUT} exists: delete it first (the engine reads it, so it would not capture)")
    st = steer.load(1952)
    w = steer.load_world(st)
    w.run_id = "world-run"
    runner.run(w, steer.first_label(w), steer.default_end(st), canon_source=CanonSource())
    cap = w.by_key["households"].base_cap
    assert sorted(cap, key=int) == [str(m) for m in range(1, 13)], sorted(cap)
    OUT.write_text(json.dumps({"note": "A-HH-11: 3-month mean deprived share by calendar month, 1952 shadow replay (steer/1952.yaml)",
                               "deprived_3m": [cap[str(m)] for m in range(1, 13)]}), encoding="utf-8")
    print("wrote", OUT)
