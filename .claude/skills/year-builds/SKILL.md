---
name: year-builds
description: The build session between two years — work down collab/BUILDS-BEFORE-YYYY.md (the fixes and builds the last year's run, halts and review found): for each item a short design if needed, the build, its levers as dated parameters, a logged assumption, a test and a status mark; then a short test check, a short backtest of the effects, and a commit, so the next year (skill simulate) starts on finished engines. Use when the user asks to start the builds, "/year-builds 1960", or "work the builds file".
argument-hint: <the year the builds are for, e.g. 1960>
---

# The build session (between years)

Since 1959 the year session builds nothing (skill simulate): everything new it needs goes to `collab/BUILDS-BEFORE-YYYY.md`, written
during the year and finalised at approval. This session empties that file before the YYYY kickoff. The user may run it in its own
session. Model: `collab/BUILDS-BEFORE-1960.md` (sections A must-do, B halt machinery, C smaller, D method), with each item's history in
`collab/pilot/1959-builds-queue.md` (Q-numbers) and `collab/pilot/1959-run-review.md` (R-numbers).

## Before starting
- Read the builds file and the items' sources. Check with the user which items are in scope (default: all of A and B; C as time allows;
  D are method items, usually Claude's own) and the order (default: the file's).
- Working copy: commit nothing the user has left uncommitted; stage exact files only. Prefer a worktree or branch per large item.
- **The approved World is canon.** A build changes how future months run; it never edits an approved run or an approved year's pages.
  Every new behaviour is **off or shadow until a dated lever turns it on** (from YYYY-01 at the earliest), so replaying an approved year
  stays exact (the 1947-51 and approved-year parity tests).

## For each item
1. **Design, if needed.** A short note in `sim/design/` (the D-series) when the item adds an engine or changes how engines talk (A1
   taxation, A3 counting rounds); a paragraph in the builds file is enough for a lever or a fix. Take the recommended options and say so;
   canon choices inside a build (the shape of an institution, a rate) go to the user.
2. **Build.** Small changes inline. Long builds to one well-briefed Sonnet worker (continued via SendMessage), mechanical pieces to Haiku
   or Antigravity (memories "Lean dispatch briefs", "Offload to Antigravity", "Watch agy usage", "opencode dispatch method"; CLAUDE.md
   spawn caps). Workers read only what they need.
3. **Levers, not constants.** Every number a session, proposal or halt might move is a dated parameter in `sim/policy/params/*.yaml`
   (unit, default, `changes`, note), registered in `sim/policy/readers.yaml` for the engine that reads it, steerable by `set_param`,
   a catalogue instrument or an Act's D28 effect (CLAUDE.md "Levers"). A new halt form gets its steer key in
   `sim/kerala_sim/world/steer.py` (validation) and a line in `sim/steer/README.md`. A new link is `*.links.<name>.live_from` at 9999
   until the user dates it.
4. **Log** an assumption row in `sim/ENGINES.md` (`A-xx`: what, source, range, weak or firm).
5. **Test** the behaviour (a functional test that the lever, pin or halt reaches the World, not only that it validates: 1959's budget
   pins needed B5).
6. **Mark** the item's status in the builds file and its queue (done, with the commit, assumption ids and test name; or deferred, with why).
7. **Reference docs:** update `.claude/skills/simulate/levers-and-links.md` for any lever or link a halt or proposal will use, and the
   simulate skill's "How an answer reaches the engines" table when a route changes (e.g. A2 makes ration cuts act; B1 gives a
   `declined` answer).

## From 1963 (v3 with the Rust engine as the economic owner)
- **Where a build goes:** an economic build is a Rust or bridge build (`rust/kerala_econ`, `econ_rs_core.py`, `econ_rs_bridge.py`),
  because v3's economic cores do not run under mode 2 (`tick.ECON_STEPS`). A v3-only economic core would be dead code. Non-economic items
  stay in v3. Map the file first, as in `collab/core-v3/V3-1962-BUILDS-MODE2.md`.
- **Rust rules:**
  - a D-n row in `rust/kerala_econ/DEVIATIONS.md` as well as V3-n;
  - `cargo test`;
  - rebuild the module and unzip the wheel to `target/pymodule` (`rust/kerala_econ/README.md`);
  - mode 0 stays bit-identical.
- **Tests:**
  - from `sim/`, `PYTHONPATH=".;../rust/kerala_econ/target/pymodule"`.
  - Tests that build a sim with `Levers.load()` get mode 0. Set `econ_rs.mode` 2 explicitly when a test is about the year cycle's
    path (`_L2()` in `tests/test_core_v3_1962_rust_builds.py`).
  - `test_mode0_bit_identical_60m` turns the year builds' switches off (`BUILDS_1962_SWITCHES`). Add a new year's switches there.
- **Effects, not only neutrality:** each growth or policy lever gets a test that it moves output, prices or cover by a stated band
  (1962: the Plan's size barely moved output, A10).
- **Gemini:** design questions go to Neon in the notebook "Kerala Alt History Simulation Research"; prompts go in
  `collab/core-v3/gemini/prompts-*.md`.

## At the end
- **A short check**, not the full suite (user, 2026-12-07: "a hobby project", light testing): from `sim/`, the mode-0 test and the year's build test files with `-n 6` (never -n auto). Each item has one quick effects test, and `cargo test` covers only the crates touched. Don't bisect old failures: note them.
  Never loosen a test to pass.
  Legacy World-engine tests (the World no longer runs years) are skipped by default: `sim/tests/legacy_tests.txt`, read by `conftest.py`;
  `KSIM_LEGACY_TESTS=1` runs them (user, 2026-12-06). A new test of a World-only module goes on that list.
- A **short backtest** of the effects from the last approved World (e.g. `sim/tools/pilot_run.py`, or an in-memory loop of `runner.run`
  month by month from `steer.load_world`, as `tests/test_builds_1961.py` does), compared with the same run before the builds: say what each
  build changes in the headline figures. The "before" run: a detached worktree at the pre-build commit (in the scratchpad), run from its
  `sim` folder with `KSIM_RUNS` set to the main checkout's `sim/runs`. Never point `KSIM_RUNS` at an empty scratch folder: the World reads the
  canon runs (e.g. `kickoff-1948-preview-s1948`) from it and fails (1961 builds). Give the year's elections in the steer (`elections`), or no
  poll is held.
- `python tools/lever_index.py --links --month YYYY-01 --run <last approved run>` and the reference file agree (without `--run` the links a
  steer dated, e.g. `tax.links.budget` from 1960-07, show as off).
- Commit by item or by group, then push. Report to the user in a few lines: built, deferred, what changes for the YYYY proposal (new
  levers and halt forms, links proposed to go live), and any canon question the builds raised.
- Close the file with a dated line ("worked …; next: the YYYY kickoff") and start `collab/BUILDS-BEFORE-<YYYY+1>.md` empty, with the same
  sections, for the next year session to fill.
