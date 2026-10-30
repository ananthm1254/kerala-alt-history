"""The amended 1951 World (the gate B bundle, approved by the user 2026-10-30; params/canon_amendments.yaml).

1. Replays 1951-03..12 from the saved 1950 World at seed 1951, as y1951_run.py made the approved run. The legacy money
   engine takes the amended WPI and CPI (A-CA-1), so approval and vote intention follow the boom.
2. Compares the replay's events with the approved run. Any difference is printed, and the script stops unless --force
   is given.
3. Writes the run to runs/<amended_world> (months, indicators, proposals).
   - Its world/ is the original run's world/ with only the engines the prices move (AMENDED_ENGINES) taken from the
     replay.
   - The replay with today's code also holds the phase A and B engines' shadow states (ledger, econ_m, ...). They are
     left out, so the 1952 handover opens them as it does from the original World.
4. world_approved/ is made as y1951_approve.py made the original: the Constitution's decisions applied to a copy of
   world/. Then the amended community split (A-CA-2) is written into its population state.

The original run, world-1951-03_1951-12-month-1951-s1951, is kept as it is.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1951_amend.py [--force] [--approve-only]
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import y1951 as K                                    # noqa: E402
from kerala_sim.legislature.constitution import apply_decision  # noqa: E402
from kerala_sim.legislature.engine import Legislature           # noqa: E402
from kerala_sim.paths import RUNS                    # noqa: E402
from kerala_sim.world import amendments, runner      # noqa: E402
from kerala_sim.world.canon import CanonSource       # noqa: E402

SEED = 1951
R50 = RUNS / "world-1947-08_1951-02-month-1950-s1950"
R51 = RUNS / amendments.ORIGINAL_1951_RUN
COMMENCEMENT = "1951-09-25"
OUT = RUNS / amendments.load()["amended_world"]
AMENDED_ENGINES = ("money", "hazards", "politics", "legislature")     # the engines the amended prices move


def compare(history: dict) -> list[str]:
    """Event texts of the approved run missing from the replay, or new in it (numbers inside a text count as a change)."""
    old = json.load(open(R51 / "months.json", encoding="utf-8"))
    out = []
    for lb, rec in old.items():
        a = {(e.get("engine"), e.get("text")) for e in rec.get("events", [])}
        b = {(e.get("engine"), e.get("text")) for e in history.get(lb, {}).get("events", [])}
        out += [f"{lb} approved only: {x}" for x in sorted(a - b, key=str)]
        out += [f"{lb} amended only: {x}" for x in sorted(b - a, key=str)]
    return out


def merge_world(replay_world: Path, dst: Path) -> None:
    """dst = the original run's world/ with AMENDED_ENGINES' folders and world.json state taken from replay_world."""
    shutil.copytree(R51 / "world", dst)
    for key in AMENDED_ENGINES:
        if (dst / key).exists():
            shutil.rmtree(dst / key)
        shutil.copytree(replay_world / key, dst / key)
    doc = json.load(open(dst / "world.json", encoding="utf-8"))
    new = json.load(open(replay_world / "world.json", encoding="utf-8"))
    for key in AMENDED_ENGINES:
        if key in doc["state"] or key in new["state"]:
            doc["state"][key] = new["state"].get(key)
    (dst / "world.json").write_text(json.dumps(doc), encoding="utf-8")


def approve() -> None:
    """y1951_approve.py's procedure on the merged world/: copy it to world_approved/ and apply the Constitution's decisions
    as approved (the eight chapters; adopted 25 July 1951 without a plebiscite, in force 25 September). Then A-CA-2 on the
    saved population split, as PopulationDemography.save writes it. The steering command `approve 1951` gives the same
    World (tests/test_world_steer.py::test_approve_1951_parity)."""
    dst = OUT / "world_approved"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(OUT / "world", dst)
    p = dst / "legislature" / "legislature_state.json"
    leg = Legislature.load(p)
    props = [x for r in (R50, OUT) for x in json.load(open(r / "proposals.json", encoding="utf-8"))
             if x.get("kind") in ("constitution_question", "constitution_adopt")]
    for x in sorted(props, key=lambda x: x["iso"]):
        sh = dict(x["shock"], approved=True)
        y, m = int(x["iso"][:4]), int(x["iso"][5:7])
        if sh["decision"] == "adopt":
            sh["value"] = {**sh["value"], "adopted": x["iso"], "plebiscite": False, "commencement": COMMENCEMENT}
        apply_decision(leg, sh, (y, m))
    leg.save(p)
    pp = dst / "population" / "population.json"
    d = json.load(open(pp, encoding="utf-8"))
    d["div_groups"] = amendments.regroup(d["div_groups"])
    d["groups_by_year"] = {y: {k: amendments.regroup(v) for k, v in g.items()} for y, g in d.get("groups_by_year", {}).items()}
    pp.write_text(json.dumps(d, indent=2), encoding="utf-8")


if __name__ == "__main__":
    if "--approve-only" not in sys.argv:
        w = K.load_world(SEED)
        w.run_id = "world-run"
        runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())
        if w.halt:
            raise SystemExit(f"halt at {w.halt}")
        diffs = compare(w.history)
        for line in diffs:
            print(line)
        if diffs and "--force" not in sys.argv:
            raise SystemExit(f"{len(diffs)} event differences: review them before approving (rerun with --force to accept)")
        if OUT.exists():
            shutil.rmtree(OUT)                       # regenerated in full from the code and the amendment file
        runner.write_run(w, period="1951-03_1951-12", tag="month-1951-am1", folder=OUT, log=True,
                         summary="1951 month run, March-December, amended (gate B bundle, A-CA-1 and A-CA-2): the approved 1951 "
                                 "replay with the real WPI and the money v2 CPI path; from the 1950 month run's World")
        full = OUT / "world_full"
        shutil.move(str(OUT / "world"), str(full))
        merge_world(full, OUT / "world")
        shutil.rmtree(full)                          # the full replay World is regenerated by this script; it is not canon
    approve()
    print("written", OUT)
