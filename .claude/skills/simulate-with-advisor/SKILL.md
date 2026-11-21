---
name: simulate-with-advisor
description: Year cycle run by one Sonnet session that does the research, builds, review and writing itself and consults the Opus advisor at four fixed checkpoints, instead of an Opus lead dispatching Sonnet workers. About a quarter of the cost of skill simulate (1958 trial). Use when the user asks for it ("/simulate-with-advisor 1959", "run 1959 with the advisor"); plain "/simulate" keeps using skill simulate.
argument-hint: <year, e.g. 1959> (or a month to resume, e.g. 1959-07)
---

# Year cycle with the advisor: one Sonnet session and an Opus advisor

First written 2026-11-15 as the pilot method for 1958 (skill `simulate-pilot`). The user renamed it after the trial
and kept it **separate** from skill `simulate`: both stay available, and this file never changes `simulate` or its
constituent skills. Fixes to this method go here.

> **Note (2026-11-21):** this method predates the halt method that `simulate` uses from 1960 (halts at each session, June and
> major draws; no builds in the year; `collab/BUILDS-BEFORE-<year>.md` and skill `year-builds`). Fold those in before using it.

1958 result (`collab/pilot/1958-pilot-log.md`, review 2026-11-15):
- about a quarter of 1957's cost-weighted tokens;
- one spawn and four advisor calls;
- all phases complete, with no change to earlier years.

Three of the four advisor calls changed something real. The main slip was editorial notes in page bodies (see "Page text").

**How to use it.** Follow skill `simulate` and its constituent skills (`year-research`, `year-proposal`, `run-review`,
`year-annual`, `year-approve`) phase by phase (no month pages from 1960, user 2026-11-21: the chronology in `_year.md` instead). Wherever this file says something different, this
file wins. Everything else there (firm points, commands, working sessions, the "went wrong before" and "Mechanics"
lists) still applies.

## Set-up
- **The session model is Sonnet, with the advisor tool (Opus) turned on.** Before phase 1, check that the `advisor`
  tool is in the tool list. If it is not, stop and tell the user: the method is not running as designed. If the
  user switches a session to Opus (1958 did this for the Planning Board session), log it: that session costs about
  as much as the rest of the year together.
- **One session per phase block**, not per year (context and advisor cost both grow with the transcript):
  - session A: phases 1–2 (kickoff, research, proposal) → stop for the user;
  - session B: phases 3–4 (decisions, builds, the run and its review);
  - session C: phases 5–6 (pages, annual, wiki, batch) → stop for the user;
  - session D: phase 7 (approval).
  Working sessions with the user (a Planning Board, a budget) may add a session; 1958 used seven in all.
  Each session starts with `python tools/year_status.py YYYY` and the year's log (below). Start a new session earlier
  if the context gets compacted mid-phase. Log anything found on arrival that no session logged (1958: a provisional
  run already in place).

## Who does what (replaces simulate's "Agents" firm point)
| Work | Skill simulate | This skill |
|---|---|---|
| Real-world research (`year-research`) | `researcher` subagent | **inline**, writing `research/real/YYYY.md` section by section as it goes, so findings are on disk before the context fills |
| Builds (phase 3) | Sonnet worker / Antigravity via `collab/tasks/` | **inline**, on a branch from current main (`git checkout -b adv/YYYY-<name> main`); still write a short `collab/tasks/` note so the build is on the board |
| Engine design, hard causality | `architect` (Opus) | **inline + advisor** |
| Engine check after a change | `sim-validator` (Opus) | **inline**: backtest and tests; the advisor only through call 2 |
| Fact-check (phase 3) | `fact-checker` | **kept**: one `fact-checker` spawn per year, for independence from the session that wrote the research |
| The chronology in `_year.md` (phase 5; month pages retired from 1960) | inline | inline |
| Wiki pages (phase 6) | one `writer` | **inline** |
| Mechanical bulk (greps, link fixes, listings) | Haiku `scout` | **kept**: Haiku `scout` |
| Long sim runs, mechanical code | Antigravity / opencode | **not used**: runs go in the background from this session |

Spawn cap: the one `fact-checker`, plus Haiku scouts. Any other spawn is a deviation to log.

## Advisor calls: as few as possible (user, 2026-11-15)
Each call costs an Opus read of the whole transcript, so the method uses **four fixed calls a year**, only where a
judgement sets canon or method. Everything else (research, mechanical steps, page drafting, approval) runs without
the advisor and relies on the checklists in the constituent skills.

| # | Phase | When | Evidence to read first |
|---|---|---|---|
| 1 | 2 | Before writing the proposal (one call covers the correlation-table fates and the decision options) | kickoff bands, preview summary, `propose YYYY` output, the research file's open questions, the previous "State at 1 January" |
| 2 | 3 | Before designing a build that changes engine logic (skip for mechanical builds: data, config, plumbing) | the A- item or decision it serves, the engine code it touches |
| 3 | 4 | After the `run-review` hunt, with a draft triage for every finding (one call; the rerun is then checked against the checklist without a second call) | `check.md`, `review.md`, `summary.md`, `proposals.json`, the finding list with proposed triage |
| 4 | 6 | Before writing "Decisions for you" in the batch | what changed since the proposal, method fixes, open A- items, the page_lint result for the month and wiki pages |

Rules:
- The advisor sees only the transcript, not the files: **read the evidence into the transcript before the call** and
  say in one line what you are about to decide. Make the work durable (write the file, commit) first.
- Batch questions into the fixed calls rather than adding calls. Call 2 may happen more than once only if the year
  has more than one engine-logic build; prefer one call covering all of them.
- **One extra call is allowed only when stuck**: the same error or wrong result after two attempts at a fix, or before
  abandoning an approach. Log it with the reason. No "done?" calls.
- If the advice conflicts with evidence you have, decide yourself from the evidence and note the conflict in the log,
  rather than spending another call.
- Target: 4–6 calls for the year. Over 6 is a deviation to log.

## Page text: no editorial notes in the body (user, 2026-11-15)
In 1958 the month pages passed `page_lint` but still carried notes to the editor in the article text: "No Malayalam film is
recorded for May in the research file", "nothing further is recorded for June in the research file", "Its members are
not named (open point)". Encyclopaedia text says what happened, never what the sources or the run lack.
- **Leave a gap out** of the article text: no film that month means no film line; an unnamed chair means the sentence
  stops before the names.
- Put every gap, doubt and source note in the page's **"Draws and decisions"** section (its "Open points" line), or
  in a footnote citing the source.
- Before committing the year page (phase 5) and wiki pages (phase 6), run
  `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tools/page_lint.py YYYY wiki`.
  Its meta check now also flags "research file" and "open point" outside "Draws and decisions" (footnotes are
  exempt). It must show **meta 0** for the year before the batch goes to the user.
- Also grep the new wiki pages for engine words ("engine", "seed", "pin", "the run", session dates), which caught the
  1958 wiki drafts only at advisor call 4.

## Known slips (from 1958)
- **Line endings.** Python, Edit and sed rewrites flipped line endings three times: world-state.md, `_year.md` and offices.yaml.
  Check `git diff --stat` after every bulk edit. Restore from `git cat-file blob` in Python, because `git show` in this shell strips CRs.
- **Hand-rolled YAML inserts** broke `offices.yaml` indentation. Load the file with `yaml.safe_load` after the insert.
- **`page_lint` needs the project venv** (`.venv/Scripts/python.exe`): the system Python has no `yaml`.

## The year's log
Keep `collab/advisor/YYYY-log.md` (1958's is `collab/pilot/1958-pilot-log.md`), one section per session:
- session id, model, phases covered, date;
- each advisor call: call number (1–4, or "stuck"), what it changed (nothing / a fix / a different decision);
- spawns used; deviations from this file;
- anomalies found in `run-review`, and any the user later catches at the proposal or batch stops;
- usage, if wanted: sum the session transcripts' `usage` by model, de-duplicating message ids across forked
  transcripts. The advisor's own Opus tokens are not in the transcripts.
