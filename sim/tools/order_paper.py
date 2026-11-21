"""Print a run's parliament halt (D29): the order paper at a session opening or sitting, or the brief of a marked bill stage.

    python tools/order_paper.py RUN            # RUN: a run folder or id under runs/ (or runs/scratch/)

Answer it in the steering file's `parliament.sessions.<sid>` block (D29 section 4), then `python -m kerala_sim.world resume YYYY` (A-RS-1).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kerala_sim import paths  # noqa: E402


def _folder(arg: str) -> Path:
    for p in (Path(arg), paths.RUNS / arg, paths.RUNS / "scratch" / arg):
        if (p / "proposals.json").is_file():
            return p
    raise SystemExit(f"no run with proposals.json at {arg}")


def show(h: dict) -> str:
    b = h["brief"]
    out = [h["text"], ""]
    if h["halt"] == "mark":
        out.append(f"{b['title']}: {b['stage']} stage; expected support {b['support']:.1%}; controversy {b['controversy']}; "
                   f"dilution {b['dilution']}; seats on the party lines aye {b['seats_on_line']['aye']}, no {b['seats_on_line']['no']}")
        out.append("Party lines: " + ", ".join(f"{k} {v}" for k, v in b["lines"].items()))
        out.append("Decide one of: proceed | concede | withdraw | defer")
        return "\n".join(out)
    if h["halt"] == "session":
        out.append(f"{b['session']} ({b['sid']}): {b['sittings']} sittings {b['first']} to {b['last']}; you are {b['role']['as']} "
                   f"({b['office_holder']}); no-confidence notice at sitting {b['no_confidence_sitting'] or 'none drawn'}")
        out.append("Reserved sittings: " + (", ".join(f"{int(k) + 1} {v}" for k, v in sorted(b["reserved"].items(), key=lambda kv: int(kv[0])))
                                            or "none"))
    else:
        out.append(f"{b['session']}: sitting {b['sitting']} on {b['iso']} ({b['reserved']})")
    out.append("")
    out.append(f"{'bill':58} {'next':9} {'support':>7} {'contr':>5} {'hours':>5}  sponsor / notes")
    for r in b["order_paper"]:
        notes = [x for x in (f"canon {r['canon_session']}" if r.get("canon_session") else "", "pinned" if r.get("pinned") else "",
                             ("routine, paper" + (f" (effects possible on {', '.join(r['levers'])}: pin with existing + effects)" if r.get("levers")
                                                   else " (no lever)")) if r.get("routine") and r.get("paper") else ("routine" if r.get("routine") else ""),
                             f"builds {','.join(r['open_builds'])}" if r.get("open_builds") else "") if x]
        out.append(f"{r['bill'][:58]:58} {r['next']:9} {r['support']:>7.1%} {r['controversy']:>5} {r['hours_next']:>5}  "
                   f"{r['sponsor'] or '-'}{' (' + r['portfolio'] + ')' if r['portfolio'] else ''}{'; ' + ', '.join(notes) if notes else ''}")
    return "\n".join(out)


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        raise SystemExit(__doc__)
    props = json.loads((_folder(argv[0]) / "proposals.json").read_text(encoding="utf-8"))
    halts = [p for p in props if p.get("kind") == "parliament_halt"]
    if not halts:
        print("no parliament halt in this run")
        return
    print(show(halts[-1]))


if __name__ == "__main__":
    main()
