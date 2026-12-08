# Independent Kerala — Alternate History Simulation

## What this project is
A deep simulation of the history of Kerala as a separate kingdom from 1757, sovereign from
15 August 1947, continuing to the present day. The end product is a Wikipedia-style set of linked
pages covering wars, politics, acts, economy, society, culture, sport, geography — everything a real
country's encyclopaedia coverage would have.

The starting material is `timeline/_baseline-draft.md`, a rough draft that needs correcting against
real history.

## Roles
- **The user is the guide.** They set direction and have the final say on canon.
- **You do most of the work:** research, simulation, writing, engineering, quality control.

## How to work: your judgement first
Everything in this folder other than the goals and the few firm rules below is a **suggestion**.
The commands in `.claude/commands/`, the agents in `.claude/agents/`, `sim/SPEC.md`, the folder layout
and the style guide are starting points written before the project began. You are expected to think
about the best way to do each task and to deviate, redesign, add or discard methods, tools, file
structures, engines and workflows whenever a better approach exists. If you change how the project
works, update the relevant file so future sessions know, and mention it to the user in a line.

## Goals (what good looks like)
1. **Grounded.** Real-world facts are accurate and sourced. The alternate parts follow plausibly from
   their causes.
2. **Deep.** Every period covers all the domains a real history would: political, military,
   diplomatic, economic, fiscal, social, caste, religious, demographic, migration, education,
   health, culture, sport, science, infrastructure, environment, geography, law.
3. **Quantified where it can be.** Anything measurable is produced by simulation using real data as
   a baseline, rather than invented. You decide on the fly what deserves a simulation and build
   whatever engines, models or tools you need (see `sim/SPEC.md` for ideas).
4. **Consistent.** People, dates, numbers and storylines never contradict each other.
5. **Navigable.** The result reads like a real encyclopaedia, with dense hyperlinks.
6. **Continuous.** Each session can pick up where the last one stopped.

## Firm rules (keep these)
- **Canon belongs to the user.** Propose new canon and get approval before treating it as final.
  Never silently change approved canon. For small, obvious details inside an approved event you can
  use judgement and note it.
- **Never invent real-world facts.** If unsure about a real person, date or figure, research it or say
  you are unsure.
- **Don't fudge simulations.** If a result needs to change, change an explicit, logged assumption or
  shock — not the output.
- **Keep the project resumable.** Keep some kind of current-state summary (suggested:
  `state/world-state.md`) and a log of decisions, and commit work to git regularly.
- **Don't delete work**; archive it.

## Video pipeline (YouTube, Kings-and-Generals style)
- Code and docs in `video/` (start with `video/README.md`, house style in `video/style/STYLE.md`). Heavy files
  (venv, ComfyUI, model weights, geodata, renders, outputs) live **outside OneDrive** in `C:\Users\anant\kerala-video`
  (`KV_HOME`) and are never committed.
- Python: `C:\Users\anant\kerala-video\.venv\Scripts\python.exe` (3.11, torch cu128). Health check:
  `video/check_setup.py --deep`. Worked example: `video/pipeline/make_smoke_test.py`.
- 4 GB VRAM: run one GPU model at a time (ComfyUI, Kokoro, Whisper in sequence). Videos narrate approved canon only
  and always carry the ALTERNATE HISTORY tag.

## Core v3 (experimental engine rebuild)
- A compact monthly stock-flow engine on branch `exp/core-v3`, worktree `C:\Users\anant\kerala-oc\core-v3`. **From 1962 the year cycle
  runs on v3** (user, 2026-11-23), through `kerala_sim.core_v3.year` (plan: `collab/core-v3/V3-1962-PLAN.md`); 1952-61 ran on the World engine.
- Start with `collab/core-v3/BRIEF.md`: section 12 is the build order and section 14 is how a new core is built and handled. The record
  is in `REPORT.md`, `ASSUMPTIONS.md` (V3-n) and `QUIRKS.md`. Levers live in `sim/policy/params/core_v3.yaml`.
- New v3 cores are switched on by default and tested, with the off path (`<core>.on` 0) kept and tested (user, 2026-11-22). The round-3 cores
  (labour, statecap, diffusion, culture) and political news are on.

## Atlas (interactive map)
- `atlas/` is a MapLibre web atlas: terrain, divisions and taluks, towns, constituencies (with what-if delimitations), demography,
  by approved year. Rebuild after each approved year with `atlas/build/years.py --scenarios` (KV_HOME venv); see `atlas/README.md`.

## Rust engine (kerala_econ)
- **From 1962 the year cycle runs the Rust engine as the single economic owner** (user, 2026-12-05): `core_v3/year.py` sets `econ_rs.mode`
  to `year.econ_rs_mode` (2) from 1962-01; the engine default stays 0, so v3's economic cores and their tests keep their own path (V3-326).
  1962 builds re-scoped for it: `collab/core-v3/V3-1962-BUILDS-MODE2.md`. Lever `econ_rs.on` (default 0, V3-285) adds a shadow tick only. See `rust/kerala_econ/README.md` and `DEVIATIONS.md`; V3-286 widened the shadow bridge. `econ_rs.mode` 2
  (Milestone 9B) makes Rust the single economic owner: lever table and domain feeds in `sim/kerala_sim/core_v3/econ_rs_bridge.py`.

## Subagents (usage budget)
The user hits session limits on multi-agent runs, so spawns are capped and tiered.
- **Hard cap** (hook `.claude/hooks/subagent-limit.js`, limits in `.claude/settings.json` `env`):
  - 12 Sonnet or Opus spawns per session (raised from 6 by the user, 2026-11-16, and to 12 on 2026-12-06);
  - 20 Haiku spawns (`scout`, or `model: haiku`), counted separately (user, 2026-10-25);
  - at most 4 Sonnet or Opus subagents (raised from 2 by the user, 2026-11-13) and 5 Haiku subagents running at once.
  A blocked spawn means: do the work inline, or ask the user to raise the limit.
- **Haiku context** (user, 2026-10-25): keep every Haiku subagent under its 200k context.
  - Every brief caps output: chunked reads, `pytest -q | tail`, `head` on commands, no whole PDFs or logs.
  - Every brief sets a stop-and-report point: about 120k for research, about 150k for code.
  - Split big tasks into pieces that fit.
- **Research intake** (user, 2026-10-25): a Haiku `scout` reads, condenses and spot-checks each Gemini research doc
  into `research/gemini/`. Claude works from the condensed file.
- **Pick the cheapest agent that can do the job**; always use a named agent rather than general-purpose
  (which defaults to Sonnet via `CLAUDE_CODE_SUBAGENT_MODEL`).
  - Haiku: `scout` — searches, listings, link fixes, mechanical edits.
  - Sonnet: `researcher` (sourced facts/data → `research/`), `writer` (wiki/timeline prose from canon),
    `fact-checker`, `continuity-auditor`.
  - Opus: `architect` (engine design/build, hard causality), `sim-validator`. Use sparingly.
- Prefer one well-briefed agent over several overlapping ones; small tasks stay inline.

## Programme phases (user, 2026-11-19)
D27 phases 3-5 are built in order without stopping for approval between phases. For each phase: research the real data if needed
(`researcher`), then the design notes, then Claude builds them taking the notes' recommended decisions, tests, commits and moves to the next phase.
After the phase 5 notes (D39-D41, already with the design agent) Claude writes design notes itself in the main session, with no separate design agent (user, 2026-11-19). Live dates remain proposals for the user. Progress:
`sim/design/D27-programme-plan.md` section 7.

## Token and session hygiene
- **Orient from `docs/engine/REPO_MAP.md`** (regenerate: `python tools/gen_repo_map.py`), then targeted Grep and line-range Reads.
- **Never read these whole:** `sim/policy/params/core_v3.yaml`, `state/world-state.md`, `months.json`, `indicators.csv`, run logs. Query with
  `tools/v3_levers.py`, `tools/audit_year_levers.py`, `tools/run_review_prep.py` or a short Python one-liner.
- **Model tier:** year-cycle steps (kickoff, propose, run, resume, packs, review prep, approve) and mechanical Python, tool and test builds run
  on Sonnet; ask the user to switch to Opus only for coupled Rust macro debugging, calibration or multi-core architecture.
- **Session seams:** pause and ask the user to `/clear` once work is on disk: after the year proposal, after the June halt, before the run
  review and approval, and after every one or two committed build items.
- **Quiet, targeted tests while iterating:** `cargo test -p <crate> -- --quiet`, `pytest -q --tb=short tests/<file>.py`. The full suite
  (`pytest -q -n 12 tests -k core_v3 -p no:cacheprovider`) and the throwaway-worktree bit-identity check run once, at the end of a build batch.

## The year cycle (1952 onward)
- **From 1964 Gemini writes the narrative** (user, 2026-12-07): storylines, events, possible Acts and inputs come from a Gemini chat
  that the user feeds with engine data at each halt and at the year's open and close. Claude runs the engines on that storyline (steer,
  levers, runs, review, figures) and prepares the engine data pack for each feed; the engine's own agent only flags decisions (1964 builds
  A27, D2). The 1963 year is finished on the old method.
- Skill `simulate` (`.claude/skills/simulate/`) runs a year end to end. Its constituent skills hold the judgement steps:
  `year-research`, `year-proposal`, `run-review`, `year-annual`, `year-approve`, `bill-paper`.
- **No month pages from 1960** (user, 2026-11-21): the year's events go in a dated "Chronology" in `timeline/YYYY/_year.md`; skill
  `month-pages` is archived in `collab/archive/skills-retired/`.
- **The halt method (from 1960; user, 2026-11-21, after the 1959 pilot):** the run halts at the June budget and Plan (with the
  July budget session's order paper), any campaign and every major draw; from 1962 no halt at the spring and winter sessions (user,
  2026-11-22; steer `parliament.halt_sessions: [budget]`); the user acts for or above the body, from Claude's halt card (data-led bills and
  proposals, bill contents settled at the halt). No builds during the year, and only breaking engine faults are fixed mid-year (user, 2026-11-21);
  every other fault and new need goes to `collab/BUILDS-BEFORE-<next year>.md`,
  worked by skill `year-builds` between years. Levers and links reference: `.claude/skills/simulate/levers-and-links.md` and
  `tools/lever_index.py`. The 1952-58 skills are archived in `collab/archive/skills-pre-1960/`.
- Skill `simulate-with-advisor` is a separate, cheaper way to run the same cycle (user, 2026-11-15). One Sonnet session does
  all the work and consults the Opus advisor four times a year. In the 1958 trial it cost about a quarter of 1957.
  Use it when asked; `/simulate` stays the standing method. It predates the halt method (not yet rewritten for it).
- `python tools/year_status.py YYYY` shows where a year stands.

## Conventions in use (change them if you find better ones)
- Event markers: (R) real · (◇) real but altered · (◆) alternate · (S) simulation output with run id.
- Wikilinks: `[[Page Title]]`.
- See `canon/style-guide.md` for page formats.
- **Levers** (user, 2026-11-16): engines expose every number a session, proposal or event might want to move as a dated parameter in
  `sim/policy/params/*.yaml`, steerable by a steering file's `set_param` directive, a catalogue instrument or an event. Example: D21 section 9.
