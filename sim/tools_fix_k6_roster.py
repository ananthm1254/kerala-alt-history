"""T-0078 item 6 (K): restore the D11 real people in an approved World's politics roster. A name fix, not an outcome change.

usage: python tools_fix_k6_roster.py <world_dir>   (default: the approved end-1951 World)

Cause (found 2026-10-31): the D11 overlay (A. K. Gopalan P00018, E. M. S. Namboodiripad P00079, P. Krishna Pillai P00321) was written to
state/politicians.csv only; PoliticalWorld.load reads the run folder's own politicians.csv, which every World copied forward from the
pre-D11 backfill run, so the invented names stayed. The roster also lacked P00321, so the next new person (pid = len(reg) + 1, in
candidates.new_person) took P00321 at the 1951 election: the Muslim League member for Kasaragod. Fixed here in the data, and in
candidates.new_person (pid = max pid + 1).
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = Path(__file__).resolve().parent / "runs/world-1951-03_1951-12-month-1951-am1-s1951/world_approved"
KEEP_FROM_WORLD = ("party", "region", "status", "first_elected", "terms", "seats")


def fix(world: Path) -> dict:
    state = pd.read_csv(ROOT / "state/politicians.csv", dtype=str).fillna("")
    csvp = world / "politics/politicians.csv"
    reg = pd.read_csv(csvp, dtype=str).fillna("")
    real = state[state.real == "True"].set_index("pid")
    new_pid = f"P{max(int(p[1:]) for p in reg.pid) + 1:05d}"
    # the Kasaragod member (P00321) gets a new pid everywhere
    moved = reg.pid == "P00321"
    old_row = reg[moved].iloc[0].to_dict()
    reg.loc[moved, "pid"] = new_pid
    for pid in ("P00018", "P00079"):
        i = reg.index[reg.pid == pid][0]
        for c in reg.columns:
            if c not in KEEP_FROM_WORLD and c != "pid":
                reg.loc[i, c] = real.loc[pid, c]
    row = real.loc["P00321"].to_dict()
    row["pid"] = "P00321"
    reg = pd.concat([reg, pd.DataFrame([row])[reg.columns]]).sort_values("pid", kind="stable").reset_index(drop=True)
    reg.to_csv(csvp, index=False)
    # JSON states
    sp = world / "politics/state.json"
    d = json.loads(sp.read_text(encoding="utf-8"))
    assert d["members"]["Kasaragod"]["pid"] == "P00321"
    d["members"]["Kasaragod"]["pid"] = new_pid
    sp.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    lp = world / "legislature/legislature_state.json"
    L = json.loads(lp.read_text(encoding="utf-8"))
    for m in L["house"]["members"]:
        if m["pid"] == "P00321":
            m["pid"] = new_pid
        elif m["pid"] in ("P00018", "P00079"):
            m["name"] = real.loc[m["pid"], "name"]
    lp.write_text(json.dumps(L, indent=1, ensure_ascii=False), encoding="utf-8")
    return {"new_pid_for_" + old_row["name"]: new_pid}


if __name__ == "__main__":
    print(fix(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT))
