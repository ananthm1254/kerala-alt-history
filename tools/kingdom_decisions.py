"""List the Kingdom's own policy decisions written into the lever table on real-record dates, so none applies unasked.

User, 2026-12-07: "RBK lever change and significant decisions shouldn't be automatic but should go by the user". The lever table
(sim/policy/params/core_v3.yaml) carries real-history dates for some of the Kingdom's choices (India's RBI rates, the real ration
prices and cuts, the family-planning outlay, works). Each one due in the window is a decision for the proposal or the halt. The steer
either confirms it (a set_param at the same date with the same value) or holds it (a set_param at the same date with the old value).

    python tools/kingdom_decisions.py 1965              # the year, against sim/steer/1965.yaml
    python tools/kingdom_decisions.py 1964 --to 1966-12 # a longer window

External levers (India, aid, foreign investors, the weather and crop records) and the builds' own switches are left out.
Builds 1965 B3 is to make this automatic (a `decision: user` tag and a kickoff warning).
"""
import argparse
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EXTERNAL = ("india.", "aid.", "fdi.", "rice.crop_real", "rice.supply_factor", "rice.allotment", "diffusion.avail", "hyv.", "infra.irr_ref",
            "env.bund_ref", "foodp.", "ration.wheat_allot", "credit.proj.share")
# Prefixes of the Kingdom's own choices that the table has dated from the real record (extend as new ones are found).
KINGDOM = ("rbk.", "credit.rate_ceiling", "bank.slr", "bank.crr", "ration.price", "ration.oz_day", "ration.coverage", "health.fp_index",
           "env.bund", "env.reservoir", "tax.", "fx.", "plan.", "education.fee", "labour.min_wage")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("year", type=int)
    ap.add_argument("--to", help="last month YYYY-MM (default: December of the year)")
    a = ap.parse_args()
    lo, hi = f"{a.year}-01", a.to or f"{a.year}-12"
    P = yaml.safe_load((ROOT / "sim/policy/params/core_v3.yaml").read_text(encoding="utf-8"))["levers"]
    sp = ROOT / f"sim/steer/{a.year}.yaml"
    steer = yaml.safe_load(sp.read_text(encoding="utf-8")) if sp.exists() else {}
    set_at = {(d.get("set_param"), str(d.get("from"))[:7]) for d in (steer.get("directives") or []) if d.get("set_param")}
    rows = []
    for k, v in P.items():
        if not isinstance(v, dict) or v.get("tier") != "policy" or k.startswith(EXTERNAL) or not k.startswith(KINGDOM):
            continue
        prev = v.get("value")
        for c in sorted(v.get("changes") or [], key=lambda c: str(c.get("from"))):
            f = str(c.get("from"))[:7]
            if lo <= f <= hi:
                rows.append((f, k, prev, c.get("value"), "settled in the steer" if (k, f) in set_at else "OPEN: decide or hold",
                             str(v.get("note", ""))[:90]))
            prev = c.get("value")
    print(f"Kingdom decisions dated in the lever table, {lo} to {hi} (steer {sp.name if sp.exists() else 'none'}):")
    for f, k, old, new, st, note in sorted(rows):
        print(f"- {f} {k}: {str(old)[:20]} -> {str(new)[:20]}  [{st}]  {note}")
    if not rows:
        print("- none")


if __name__ == "__main__":
    main()
