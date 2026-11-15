---
name: simulate-pilot
description: PILOT method for the year cycle, planned for 1958 — one Sonnet session does all the research, builds, review and writing itself and consults the Opus advisor at fixed checkpoints, instead of an Opus lead dispatching Sonnet workers. Use only when the user asks for the pilot ("/simulate-pilot 1958", "run 1958 the pilot way"); plain "/simulate" keeps using skill simulate.
argument-hint: <year, e.g. 1958> (or a month to resume, e.g. 1958-07)
---

# Year cycle, pilot method: one Sonnet session and an Opus advisor

Written 2026-11-15 at the user's request, for a trial on 1958. It is a separate skill set so the standing method
(skill `simulate` and its constituents) stays untouched until the user decides how the trial went.

**How to use it.** Follow skill `simulate` and its constituent skills (`year-research`, `year-proposal`, `run-review`,
`month-pages`, `year-annual`, `year-approve`) phase by phase. Wherever this file says something different, this
file wins. Everything else there (firm points, commands, working sessions, the "went wrong before" and "Mechanics"
lists) still applies.

## Set-up
- **The session model is Sonnet, with the advisor tool (Opus) turned on.** Before phase 1, check that the `advisor`
  tool is in the tool list. If it is not, stop and tell the user: the pilot is not running as designed.
- **One session per phase block**, not per year (context and advisor cost both grow with the transcript):
  - session A: phases 1–2 (kickoff, research, proposal) → stop for the user;
  - session B: phases 3–4 (decisions, builds, the run and its review);
  - session C: phases 5–6 (pages, annual, wiki, batch) → stop for the user;
  - session D: phase 7 (approval).
  Each session starts with `python tools/year_status.py YYYY` and the pilot log (below). Start a new session earlier
  if the context gets compacted mid-phase.

## Who does what (replaces simulate's "Agents" firm point)
| Work | Standing method | Pilot |
|---|---|---|
| Real-world research (`year-research`) | `researcher` subagent | **inline**, writing `research/real/YYYY.md` section by section as it goes, so findings are on disk before the context fills |
| Builds (phase 3) | Sonnet worker / Antigravity via `collab/tasks/` | **inline**, on a branch from current main (`git checkout -b pilot/YYYY-<name> main`); still write a short `collab/tasks/` note so the build is on the board |
| Engine design, hard causality | `architect` (Opus) | **inline + advisor** |
| Engine check after a change | `sim-validator` (Opus) | **inline**: backtest and tests; the advisor only through call 2 |
| Fact-check (phase 3) | `fact-checker` | **kept**: one `fact-checker` spawn per year, for independence from the session that wrote the research |
| Month pages (`month-pages` step 4) | `writer` subagents | **inline**, three or four months at a time, committing each block |
| Wiki pages (phase 6) | one `writer` | **inline** |
| Mechanical bulk (greps, link fixes, listings) | Haiku `scout` | **kept**: Haiku `scout` |
| Long sim runs, mechanical code | Antigravity / opencode | **not used in the pilot**: runs go in the background from this session |

Spawn cap for the pilot: the one `fact-checker`, plus Haiku scouts. Any other spawn is a deviation to log.

## Advisor calls: as few as possible (user, 2026-11-15)
Each call costs an Opus read of the whole transcript, so the pilot uses **four fixed calls a year**, only where a
judgement sets canon or method. Everything else (research, mechanical steps, page drafting, approval) runs without
the advisor and relies on the checklists in the constituent skills.

| # | Phase | When | Evidence to read first |
|---|---|---|---|
| 1 | 2 | Before writing the proposal (one call covers the correlation-table fates and the decision options) | kickoff bands, preview summary, `propose YYYY` output, the research file's open questions, the previous "State at 1 January" |
| 2 | 3 | Before designing a build that changes engine logic (skip for mechanical builds: data, config, plumbing) | the A- item or decision it serves, the engine code it touches |
| 3 | 4 | After the `run-review` hunt, with a draft triage for every finding (one call; the rerun is then checked against the checklist without a second call) | `check.md`, `review.md`, `summary.md`, `proposals.json`, the finding list with proposed triage |
| 4 | 6 | Before writing "Decisions for you" in the batch | what changed since the proposal, method fixes, open A- items |

Rules:
- The advisor sees only the transcript, not the files: **read the evidence into the transcript before the call** and
  say in one line what you are about to decide. Make the work durable (write the file, commit) first.
- Batch questions into the fixed calls rather than adding calls. Call 2 may happen more than once only if the year
  has more than one engine-logic build; prefer one call covering all of them.
- **One extra call is allowed only when stuck**: the same error or wrong result after two attempts at a fix, or before
  abandoning an approach. Log it with the reason. No "done?" calls.
- If the advice conflicts with evidence you have, decide yourself from the evidence and note the conflict in the pilot
  log, rather than spending another call.
- Target: 4–6 calls for the year. Over 6 is a deviation to log.

## Pilot log (for judging the trial)
Keep `collab/pilot/YYYY-pilot-log.md`, one section per session:
- session id, phases covered, date;
- each advisor call: call number (1–4, or "stuck"), what it changed (nothing / a fix / a different decision);
- spawns used; deviations from this file;
- anomalies found in `run-review`, and any the user later catches at the proposal or batch stops;
- time per phase and usage, if visible (the `explain-usage` skill gives a breakdown).

At the end of the year, write a short comparison with 1957 (the standing method) in that file for the user: usage,
spawns, rework, anomalies missed, page quality, things that went wrong. **The user decides** whether the pilot
replaces, merges into or is dropped from skill `simulate`. Until then, do not edit `simulate` or its constituents
because of the pilot; put fixes to the method here.
