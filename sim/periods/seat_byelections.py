"""Seat the by-election winners in an approved World (A-LG-D2). First used for 1953 (user, 2026-11-03: "Approve as recommended",
decision 6 of the 1953 batch), which seated the 1952 and 1953 winners; run it at every year's approval, after `world approve`.

By-elections are run outside the World on a snapshot (elec-1952-byelections-s1952, elec-1953-byelections-s1953), so the World
kept the dead members in Nedumangad, Nilambur and Thrithala. Each winner is reproduced here by re-running the same
PoliticalWorld.byelection on the same snapshot with the same seed (the registry row: community, sex, birth year); the name must
match result.json. If it does not (the 1952 run was rebuilt after its by-elections), the winner gets a new registry row with
the result's name and party and the dead member's community. Then, in world_approved: the politics state's member and registry,
and the legislature's House entry. Every elec-*-byelections-s* run of that year or before is read; a seat whose member is no longer
dead (already seated, or changed at an election) is skipped, so a second run changes nothing. A by-election that changed the
seat's party (first in 1955: Kochi, KSC to Community lists) moves one seat in the House's party counts and in the Government's
seats (pw.gov) when a governing party loses or gains it.

Usage (from sim/):  PYTHONPATH=. ../.venv/Scripts/python periods/seat_byelections.py YEAR
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim.politics import candidates as cand
from kerala_sim.politics.world import PoliticalWorld

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"


def steer_run(y: int) -> str:
    return f"world-{y}-01_{y}-12-steer-s{y}"


def byelection_runs(year: int) -> list[tuple[str, str]]:
    """(steering run, by-election run) for every by-election run of `year` or before, oldest first."""
    out = []
    for d in sorted(RUNS.glob("elec-*-byelections-s*")):
        m = re.match(r"elec-(\d{4})-byelections-s\d+$", d.name)
        if m and int(m.group(1)) <= year and (d / "result.json").is_file():
            out.append((steer_run(int(m.group(1))), d.name))
    return out


def reproduce(steer_run: str, b: dict) -> dict | None:
    pw = PoliticalWorld.load(RUNS / steer_run / "snapshots" / b["snapshot"] / "politics")
    r = pw.byelection(b["seat"], int(b["held"][:4]), np.random.default_rng(b["seed"]))
    if r["winner"] != b["winner"]:
        return None
    pid = pw.members[b["seat"]]["pid"]
    return pw.reg.set_index("pid").loc[pid].to_dict()


def main(year: int):
    APPROVED = RUNS / steer_run(year) / "world_approved"
    pw = PoliticalWorld.load(APPROVED / "politics")
    reg = pw.reg.copy()
    leg_p = APPROVED / "legislature" / "legislature_state.json"
    leg = json.loads(leg_p.read_text(encoding="utf-8"))
    log = []
    for srun, elec in byelection_runs(year):
        for b in json.loads((RUNS / elec / "result.json").read_text(encoding="utf-8"))["byelections"]:
            seat, year_b = b["seat"], int(b["held"][:4])
            dead = pw.members[seat]
            dead_row = reg.set_index("pid").loc[dead["pid"]]
            if not str(dead_row["status"]).startswith("died"):
                log.append(f"{seat}: skipped, held by {dead_row['name']} ({dead['pid']}, {dead_row['status']})")
                continue
            gain = dead["party"] != b["party"]
            row = reproduce(srun, b)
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
            reg.at[i, "first_elected"] = reg.at[i, "first_elected"] or year_b
            reg.at[i, "terms"] = int(reg.at[i, "terms"] or 0) + 1
            seats = str(reg.at[i, "seats"] or "")
            reg.at[i, "seats"] = (seats + ";" if seats else "") + f"{year_b}:{seat}"
            reg.at[i, "note"] = f"by-election {b['held']} ({elec})"
            pw.members[seat] = {"pid": pid, "party": b["party"], "community": str(reg.at[i, "community"])}
            for m in leg["house"]["members"]:
                if m["seat"] == seat:
                    m.update({"pid": pid, "name": b["winner"], "real": False, "community": str(reg.at[i, "community"])})
                    if gain:
                        m.update({"party": b["party"], "minister": ""})
            if gain:                                     # the seat changes hands: the House's counts and the Government's seats
                parties = leg["house"]["parties"]
                parties[dead["party"]]["seats"] -= 1
                parties[b["party"]]["seats"] += 1
                if dead["party"] in pw.gov.get("parties", []):
                    pw.gov["seats"] -= 1
                if b["party"] in pw.gov.get("parties", []):
                    pw.gov["seats"] += 1
                how += f"; {dead['party']} to {b['party']} (House counts and Government seats moved)"
            log.append(f"{seat}: {dead_row['name']} ({dead['pid']}) -> {b['winner']} ({pid}), {how}")
    if not any("->" in x for x in log):
        print("\n".join(log) or "no by-elections to seat")
        return
    pw.reg = reg
    seats_csv = (APPROVED / "politics" / "seats.csv").read_bytes()          # unchanged: keep it byte-identical (float repr)
    pw.save(APPROVED / "politics")
    (APPROVED / "politics" / "seats.csv").write_bytes(seats_csv)
    leg_p.write_text(json.dumps(leg, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main(int(sys.argv[1]))
