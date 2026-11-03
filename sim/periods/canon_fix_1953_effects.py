"""Carried-over menu effects lost before A-NG6, restored in the approved end-1953 World (user, 2026-11-03: "1952 grant wins,
drop 1953").

Before the fix, a menu from an earlier year's file that fell due after a save and load was resolved without its effects
(engines/negotiations.py). Two outcomes in approved canon lost their facts:
- colombo_sengulam = granted (Canada's Colombo Plan grant for Sengulam, drawn 1952-10; timeline/1952/10.md). The development
  kit never saw it and refused Canada's 15% share at its 18-month limit (1953-02). The user ruled the 1952 grant stands. Here
  the fact is set and the share is put back to pending, so the kit books the grant on its normal path (finance secured, the
  Fund repaid, ledger legs) in the first month of 1954.
- colombo_calicut_mc = declined (New Zealand, drawn 1953-03; timeline/1953/03.md): the fact only, no change of outcome.
The World Bank's Sengulam answer (1952-06) also lost its fact, but approved canon made that draw void (timeline/1952/06.md), so
wb_sengulam stays "refused".

Usage (from sim/):  PYTHONPATH=. ../.venv/Scripts/python periods/canon_fix_1953_effects.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPROVED = ROOT / "runs" / "world-1953-01_1953-12-steer-s1953" / "world_approved"
FACTS = {"colombo_sengulam": "granted", "colombo_calicut_mc": "declined"}


def _rw(p: Path, fn):
    """Edit a JSON file in place, keeping its indent, line endings and escaping (so the diff shows only the change)."""
    raw = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    second = raw.split(nl)[1]
    indent = len(second) - len(second.lstrip(" "))
    doc = json.loads(raw)
    fn(doc)
    out = json.dumps(doc, indent=indent, ensure_ascii="\\u" in raw)
    p.write_bytes((out.replace("\n", nl) + (nl if raw.endswith(nl) else "")).encode("utf-8"))


def main():
    def dev(d):
        pr = d["state"]["projects"]["hydro_sengulam"]
        assert pr["status"] == "building" and pr["finance"]["1"] == "refused", pr["finance"]
        pr["finance"]["1"] = "pending"
        pr["finance_wait"]["1"] = 0

    def eff(d):
        d["facts"].update(FACTS)

    def world(d):
        d["state"]["effects"]["facts"].update(FACTS)

    _rw(APPROVED / "development" / "development.json", dev)
    _rw(APPROVED / "effects" / "effects.json", eff)
    _rw(APPROVED / "world.json", world)
    print("restored:", FACTS, "; Sengulam's Canada share pending (booked 1954-01)")


if __name__ == "__main__":
    main()
