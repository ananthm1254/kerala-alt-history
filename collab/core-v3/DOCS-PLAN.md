# Documentation build plan (user, 2026-11-23: "a proper documentation for the engines combining the data knowledge from design/code and
also a proper set of instruction to set and run the year sims ... in a documentation section, all in .md files")

Where: `docs/` at the repository root of branch `exp/core-v3` (worktree `C:\Users\anant\kerala-oc\core-v3`), so the docs travel with the code.
The main checkout's CLAUDE.md points to it once the branch is merged.

## Layout
- `docs/README.md`: index, how to read the docs, the conventions (levers, V3-n, switches, the off path, canon markers).
- `docs/engine/overview.md`: the monthly tick (order of cores in `tick.py`), the state (`state.py`: sectors, goods, divisions, cells,
  ledger institutions and instruments), the cutover (`cuts.py`, `export.py`), levers (`levers.py`, `core_v3.yaml`), draws and ensembles.
- `docs/engine/cores/<core>.md`, one per core (about 40: see `sim/ENGINES.md` Core v3 section and `COVERAGE.md`). Each page, same template:
  purpose; state it keeps; equations (compact, from the code); inputs (which cores and levers it reads); outputs (`sim.m` keys, ledger posts);
  levers table (name, default, unit, tier, note) from `core_v3.yaml`; calibration and data sources (Hydrogen/Gemini files, real series);
  design source (the design note and Neon round) and departures; V3 numbers; tests; known faults and held items (from ASSUMPTIONS,
  AUDIT-TRIAGE, GROWTH-LEVERS, QUIRKS).
- `docs/engine/data.md`: every data file and Gemini/Hydrogen table the engine reads, by core, with source and the estimate flags.
- `docs/engine/faults.md`: open engine faults and policy decisions in one list (G1-G7, the AUDIT-TRIAGE leftovers, round-12 misses).
- `docs/year-cycle/running-a-year.md`: step-by-step for one year on v3: the skills in order (year-research, year-proposal, the steering run
  with halts, run-review, year-annual, wiki, year-approve, year-builds), the `kerala_sim.core_v3.year` verbs with exact commands, the steer
  file format (`sim/steer/YYYY.yaml`: set_param, pinned bills, events, cabinet, elections, `parliament.halt_sessions`), halt cards and how an
  answer becomes steer items, the run dir and the files the tools read, approval and the next year's start (`v3:YYYY-12`), usage and
  spawn limits, what to do on a crash (only breaking faults mid-year; everything else to `collab/BUILDS-BEFORE-<next>.md`).
- `docs/year-cycle/levers.md`: how to find and set a lever (`tools/lever_index.py`, `levers-and-links.md`), the policy levers by area.
- `docs/year-cycle/troubleshooting.md`: quirks (CRLF files, bit-identity checks, pickles, the Gemini browser route).

## How (cheap)
- Haiku `scout` agents draft the core pages, 4-6 cores per scout, 5 at once, each told: read only the core's .py, its levers in
  core_v3.yaml (grep), its ASSUMPTIONS entries (grep V3 numbers), its design note; cap output; stop at about 150k; write the pages to the
  template. Claude spot-checks two pages per scout against the code.
- Claude writes README, overview, the year-cycle pages and faults.md (from the handover, the plan and the skills).
- Commit on exp/core-v3.
