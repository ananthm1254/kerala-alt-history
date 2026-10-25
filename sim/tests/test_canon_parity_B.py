"""T-0050 item 5: canon parity P' (D11 R1), the test that replaces parity P for phase B.

A fresh run 1947-08..1951-02, seed 1950, with canon imports (the T-0049 Part 2 run, through the step_range function of
backtests/bt_phaseA_1949_51.py) is compared with the approved run world-1947-08_1951-02-month-1950-s1950 through
normalise and comparable (tests/test_parity_1951.py). Every difference must be listed in
tests/fixtures/canon_parity_B_known_diffs.json. Any other difference fails the test and is printed.

The known differences are the 1951-01 draw wb_sengulam_month and the 1951-02 legislature (T-0049 summary item 2). The
fixture is generated from a run of the merged code, never by hand:
    PYTHONPATH=. ../.venv/Scripts/python tests/test_canon_parity_B.py --write
The generator refuses to write any difference that is not in one of the two known groups, and checks their counts.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource

BT = str(paths.SIM / "backtests")
TESTS = str(paths.SIM / "tests")
for _p in (BT, TESTS):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bt_phaseA_1949_51 as B  # noqa: E402
import test_parity_1951 as TP  # noqa: E402

APPROVED = paths.RUNS / "world-1947-08_1951-02-month-1950-s1950"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "canon_parity_B_known_diffs.json"
LISTS = ("events", "draws", "proposals", "registry")
ABSENT = "<absent>"

REASON_DRAW = ("1951-01 draw wb_sengulam_month: the 1951 negotiation menus gained this draw after the 1950 run was "
               "approved (params/negotiations/1951.yaml, commits 94f1f73, 85cf5e4, 16218bd; T-0049 summary item 2). "
               "The approved 1950 run never drew it.")
REASON_LEGISLATURE = ("1951-02 legislature: A-LG-H1 (commit 56bdf6f). The House elected in February 1951 takes its "
                      "seats: the government holds 97 of 160 seats instead of the old House's 140, and the ministers "
                      "who lost their seats leave the cabinet (T-0049 summary item 2). Ten legislature indicators and "
                      "the events that follow from it differ in 1951-02.")
EXPECTED_COUNTS = {"A": 1, "B_indicators": 10, "B_events": 24}  # B_events: 15 items on the new run side and 9 on the
# approved side (the old House's February-March 1951 session); T-0049 summary item 2 counts the 15 new-side events


def fresh_history() -> dict:
    """The fresh 1947-08..1951-02 run of T-0049 Part 2 (seed 1950, canon imports), with run_id "" as the backtest runs
    it (the approved 1950 run has events with run_id "" as well). The WPI anchors are restored afterwards."""
    saved = dict(eco.WPI_ANCHORS)
    try:
        eco.WPI_ANCHORS.clear()
        eco.WPI_ANCHORS.update(saved)
        w = runner.make_world(seed=B.SEED)
        B.step_range(w, "1947-08", "1951-02", CanonSource(), {})
    finally:
        eco.WPI_ANCHORS.clear()
        eco.WPI_ANCHORS.update(saved)
    return w.history


def _key(x) -> str:
    return json.dumps(x, sort_keys=True)


def differences(history: dict) -> list[dict]:
    """Every difference between the fresh history and the approved run, after normalise and comparable. Lists are
    compared as multisets (one entry per item and side); indicators one by one; other record keys as a whole."""
    approved = json.loads((APPROVED / "months.json").read_text(encoding="utf-8"))
    comp = TP.comparable(TP.normalise(history, APPROVED.name), approved)
    out: list[dict] = []
    for lbl in sorted(set(comp) | set(approved)):
        a, b = comp.get(lbl), approved.get(lbl)
        if a is None or b is None:
            out.append({"month": lbl, "list": "month", "run": a is not None, "approved": b is not None})
            continue
        for k in sorted(set(a) | set(b)):
            va, vb = a.get(k, ABSENT), b.get(k, ABSENT)
            if k in LISTS:
                ca = Counter(_key(x) for x in (va if isinstance(va, list) else []))
                cb = Counter(_key(x) for x in (vb if isinstance(vb, list) else []))
                for side, extra in (("run", ca - cb), ("approved", cb - ca)):
                    for item, n in sorted(extra.items()):
                        for _ in range(n):
                            out.append({"month": lbl, "list": k, "side": side, "item": json.loads(item)})
            elif k == "indicators":
                ia = va if isinstance(va, dict) else {}
                ib = vb if isinstance(vb, dict) else {}
                for ik in sorted(set(ia) | set(ib)):
                    x, y = ia.get(ik, ABSENT), ib.get(ik, ABSENT)
                    if _key(x) != _key(y):
                        out.append({"month": lbl, "list": "indicators", "key": ik, "run": x, "approved": y})
            elif _key(va) != _key(vb):
                out.append({"month": lbl, "list": "record", "key": k, "run": va, "approved": vb})
    return out


def _group(d: dict) -> str:
    """The known group of a difference, or "" if it is in none."""
    if d.get("month") == "1951-01" and d.get("list") == "draws" and "wb_sengulam_month" in _key(d.get("item")):
        return "A"
    if d.get("month") == "1951-02" and d.get("list") == "indicators":
        return "B_indicators"
    if d.get("month") == "1951-02" and d.get("list") == "events":
        return "B_events"
    return ""


def test_canon_parity_B_only_the_known_differences():
    diffs = differences(fresh_history())
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    expected = fixture["differences"]
    actual_keys = {_key(d) for d in diffs}
    expected_keys = {_key({k: v for k, v in d.items() if k != "reason"}) for d in expected}
    unexpected = [d for d in diffs if _key(d) not in expected_keys]
    missing = [d for d in expected if _key({k: v for k, v in d.items() if k != "reason"}) not in actual_keys]
    if unexpected or missing:
        lines = [f"{len(unexpected)} difference(s) not in the fixture (canon parity P' fails):"]
        lines += [f"  {_key(d)[:300]}" for d in unexpected[:20]]
        lines += [f"{len(missing)} fixture difference(s) no longer occur (regenerate the fixture with --write):"]
        lines += [f"  {_key(d)[:300]}" for d in missing[:20]]
        raise AssertionError("\n".join(lines))


def write_fixture() -> None:
    """Regenerate the fixture from a fresh run. Refuses any difference outside the two known groups."""
    diffs = differences(fresh_history())
    entries = []
    counts: Counter = Counter()
    for d in diffs:
        g = _group(d)
        if not g:
            raise SystemExit(f"not a known difference, the fixture is not written: {_key(d)[:300]}")
        counts[g] += 1
        reason = {"A": "A", "B_indicators": "B", "B_events": "B"}[g]
        entries.append({**d, "reason": reason})
    if dict(counts) != EXPECTED_COUNTS:
        raise SystemExit(f"group counts {dict(counts)} differ from the expected {EXPECTED_COUNTS}; not written")
    fixture = {
        "about": "T-0050 item 5: differences allowed in canon parity P' (tests/test_canon_parity_B.py). Generated from a "
                 "fresh 1947-08..1951-02 run (seed 1950, canon imports) of the merged code, compared with "
                 f"{APPROVED.name} through normalise and comparable. Nothing else may differ.",
        "reasons": {"A": REASON_DRAW, "B": REASON_LEGISLATURE},
        "counts": dict(counts),
        "differences": entries,
    }
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    FIXTURE.write_text(json.dumps(fixture, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {FIXTURE}: {len(entries)} differences {dict(counts)}")


if __name__ == "__main__":
    if "--write" in sys.argv:
        write_fixture()
    else:
        print(__doc__)
