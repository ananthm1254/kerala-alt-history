"""Seat the by-election winners of 1952 and 1953 in the approved end-1953 World (A-LG-D2; user, 2026-11-03: "Approve as
recommended", decision 6 of the 1953 batch).

By-elections are run outside the World on a snapshot (elec-1952-byelections-s1952, elec-1953-byelections-s1953), so the World
kept the dead members in Nedumangad, Nilambur and Thrithala. Each winner is reproduced here by re-running the same
PoliticalWorld.byelection on the same snapshot with the same seed (the registry row: community, sex, birth year); the name must
match result.json. If it does not (the 1952 run was rebuilt after its by-elections), the winner gets a new registry row with
the result's name and party and the dead member's community. Then, in world_approved: the politics state's member and registry,
and the legislature's House entry. All three were holds, so no party's seat count changes.

Usage (from sim/):  PYTHONPATH=. ../.venv/Scripts/python periods/seat_byelections_1953.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim.politics import candidates as cand
from kerala_sim.politics.world import PoliticalWorld

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
APPROVED = RUNS / "world-1953-01_1953-12-steer-s1953" / "world_approved"
BYELECTIONS = [("world-1952-01_1952-12-steer-s1952", "elec-1952-byelections-s1952"),
               ("world-1953-01_1953-12-steer-s1953", "elec-1953-byelections-s1953")]


def reproduce(steer_run: str, b: dict) -> dict | None:
    pw = PoliticalWorld.load(RUNS / steer_run / "snapshots" / b["snapshot"] / "politics")
    r = pw.byelection(b["seat"], int(b["held"][:4]), np.random.default_rng(b["seed"]))
    if r["winner"] != b["winner"]:
        return None
    pid = pw.members[b["seat"]]["pid"]
    return pw.reg.set_index("pid").loc[pid].to_dict()


def main():
    pw = PoliticalWorld.load(APPROVED / "politics")
    reg = pw.reg.copy()
    leg_p = APPROVED / "legislature" / "legislature_state.json"
    leg = json.loads(leg_p.read_text(encoding="utf-8"))
    log = []
    for steer_run, elec in BYELECTIONS:
        for b in json.loads((RUNS / elec / "result.json").read_text(encoding="utf-8"))["byelections"]:
            seat, year = b["seat"], int(b["held"][:4])
            dead = pw.members[seat]
            dead_row = reg.set_index("pid").loc[dead["pid"]]
            assert str(dead_row["status"]).startswith("died"), (seat, dead_row["name"], dead_row["status"])
            assert dead["party"] == b["party"], (seat, "not a hold")
            row = reproduce(steer_run, b)
            how = "reproduced"
            if row is None:
                how = "new row (snapshot changed since the by-election)"
                row = {"name": b["winner"], "community": dead["community"], "sex": "m", "born": "", "party": b["party"],
                       "region": "", "real": False, "marker": "◆"}
            if (reg.name == b["winner"]).any():
                pid = reg.loc[reg.name == b["winner"], "pid"].iloc[0]
                how += f"; already in the registry as {pid}"
            else:
                pid = cand.next_pid(reg)
                new = {k: row.get(k, "") for k in reg.columns}
                new.update({"pid": pid, "status": "active", "first_elected": "", "terms": 0, "seats": "", "note": ""})
                reg = pd.concat([reg, pd.DataFrame([new])], ignore_index=True)
            i = reg.index[reg.pid == pid][0]
            reg.at[i, "status"] = "active"
            reg.at[i, "party"] = b["party"]
            reg.at[i, "first_elected"] = reg.at[i, "first_elected"] or year
            reg.at[i, "terms"] = int(reg.at[i, "terms"] or 0) + 1
            seats = str(reg.at[i, "seats"] or "")
            reg.at[i, "seats"] = (seats + ";" if seats else "") + f"{year}:{seat}"
            reg.at[i, "note"] = f"by-election {b['held']} ({elec})"
            pw.members[seat] = {"pid": pid, "party": b["party"], "community": str(reg.at[i, "community"])}
            for m in leg["house"]["members"]:
                if m["seat"] == seat:
                    m.update({"pid": pid, "name": b["winner"], "real": False, "community": str(reg.at[i, "community"])})
            log.append(f"{seat}: {dead_row['name']} ({dead['pid']}) -> {b['winner']} ({pid}), {how}")
    pw.reg = reg
    seats_csv = (APPROVED / "politics" / "seats.csv").read_bytes()          # unchanged: keep it byte-identical (float repr)
    pw.save(APPROVED / "politics")
    (APPROVED / "politics" / "seats.csv").write_bytes(seats_csv)
    leg_p.write_text(json.dumps(leg, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main()
