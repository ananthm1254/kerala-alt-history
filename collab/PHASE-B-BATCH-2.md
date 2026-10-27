# Phase B batch 2: T-0060, T-0057, T-0058, T-0059, T-0061, T-0062, T-0063 in one Sonnet subagent

Written by Claude on 2026-10-27. The user said: "What is left of Phase B build, launch a sonnet agent to do all the
code work, and do light testing, then only run the full suite at the end. Use sonnet at low effort to do it."

The builder is one Sonnet subagent at low effort. It builds the seven remaining code tasks in order, stacked on
batch 1, without stopping between tasks. T-0064 (gate B) stays with Claude, inline, after this batch.

This file **replaces `collab/PHASE-B-BATCH-1.md` for these tasks**. It keeps batch 1's loop (spec refresh by the
builder, stacked branches, decide-and-log) with one change: **light testing per task, and the full suite only once,
at the end, on the top branch.** Everything else in `collab/PHASE-B-RUNBOOK.md` (firm rules §6, per-task notes §7,
report layout §4.7) still applies. Where this file and the runbook disagree, this file wins.

## Where batch 1 stands
- `phaseB/T-0053` (done, 573 passed), `phaseB/T-0056` (done, 617 passed), `phaseB/T-0055` (built, report done; its
  last full suite was stopped by the user, so it has none). None is merged yet; Claude reviews the whole stack at
  the end.
- The batch-1 baseline is `C:\Users\anant\kerala-agy\B1-baseline.log` (554 passed on main).
- Progress file: `C:\Users\anant\kerala-agy\phaseB-progress.md`.

## The batch (stacked: each task starts from the previous task's last commit)
| Order | Task | Spec file | Branch | Worktree | Starts from | Research |
|---|---|---|---|---|---|---|
| 1 | T-0060 plantations | `collab/tasks/T-0060-commodities-plantations.md` | `phaseB/T-0060` | `C:\Users\anant\kerala-agy\wt\T-0060` | `phaseB/T-0055` | R-B-PL "Resolutions" (line 149 on); R-B-X part 5 |
| 2 | T-0057 labour v1 | `collab/tasks/T-0057-labour-v1.md` | `phaseB/T-0057` | `...\wt\T-0057` | `phaseB/T-0060` | R-B-L, R-B-L2 (runbook §7) |
| 3 | T-0058 fiscal capacity | `collab/tasks/T-0058-fiscal-capacity.md` | `phaseB/T-0058` | `...\wt\T-0058` | `phaseB/T-0057` | R-B-FC |
| 4 | T-0059 politics on channels | `collab/tasks/T-0059-politics-channels.md` | `phaseB/T-0059` | `...\wt\T-0059` | `phaseB/T-0058` | — |
| 5 | T-0061 travel time and prices | `collab/tasks/T-0061-travel-time-prices.md` | `phaseB/T-0061` | `...\wt\T-0061` | `phaseB/T-0059` | R-B-TT, R-B-TT2 |
| 6 | T-0062 IO, excise, fuels, expectations | `collab/tasks/T-0062-io-excise-fuels-expectations.md` | `phaseB/T-0062` | `...\wt\T-0062` | `phaseB/T-0061` | — |
| 7 | T-0063 urbanisation | `collab/tasks/T-0063-urbanisation.md` | `phaseB/T-0063` | `...\wt\T-0063` | `phaseB/T-0062` | T-0046/T-0047 research |

Research files live in `research/gemini/` and `research/`; the runbook §3 table names them.

## Step 0: once, before T-0060
1. Read: `collab/PHASE-B-RUNBOOK.md` (§4 to §7), `collab/PHASE-B-BATCH-1.md` (its loop, decide/stop rules and R-B-X
   rules all carry over), `sim/design/D11-build-phase-B.md` §2 (R1–R8) and §5, `collab/PROTOCOL.md` "Firm rules for
   the worker", and `collab/reports/T-0053.md`, `T-0056.md`, `T-0055.md` (what the stack below you built: the bus
   dispatch, the input registry, agriculture's `value`, `money.month["cpi_kerala"]`, the disasters engine).
2. Add to the progress file: `## Batch 2 (collab/PHASE-B-BATCH-2.md): stack on phaseB/T-0055. Now T-0060.`

How to run Python: interpreter `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`,
working directory `<worktree>\sim`, `PYTHONPATH=.`. Never `pip install` (pytest-xdist was installed once, on the user's say-so, 2026-10-27). Copy git-ignored data a test needs
(`sim/data/raw/econ/`, `sim/data/processed/econ/`) from the main checkout into the worktree; never edit it there.

## The loop for each task
1. **Worktree:** `git worktree add C:\Users\anant\kerala-agy\wt\T-NNNN -b phaseB/T-NNNN <Starts from>`. Work only
   inside it.
2. **Reference:** `python -m kerala_sim.world ref 1952` before you change anything (the previous task's effect is
   already in it, so your diff shows only yours).
3. **Spec refresh:** read the code the items touch (including the stack below you); fix the Scope to exact paths,
   the items to exact names and interfaces, the bars; keep the Goal and every item; apply the spec's "Refresh before
   dispatch" list and the runbook §7 notes. Status `open`, commit `T-NNNN: spec refresh`, and a `## Spec refresh`
   section (≤150 words) at the top of the report. Do not wait for Claude.
4. **Build:** follow the spec literally; commit after each numbered item (`T-NNNN item K: <what>`). Change only the
   Scope's files, the task's status line and `collab/reports/T-NNNN.md`.
5. **Light check (no full suite here):**
   - the task's own new tests and the existing test files for the modules you changed (`pytest -q <files>`);
   - P′ (`tests/test_canon_parity_B.py`), `tests/test_parity_1951.py`, `tests/test_phaseA_1949_51.py` (about 1 min);
   - `world check --coupling`;
   - a native 1952 run, `world diff --ref 1952 <run>`, and the speed bar (native 1952 year at most 60 s).
6. **Refresh the reference** (`world ref 1952` in the worktree).
7. **Report** `collab/reports/T-NNNN.md` in the T-0050 layout: items, deviations, `DECISION:` lines, tests run
   (counts, times; write "full suite: at batch end"), the 1952 diff with an explanation of every canon-facing
   indicator that moves by more than 1%, new assumption ids (add them to `sim/ENGINES.md`), `NEEDS-DATA:` and
   `VERIFY:` lines. Status `done`. Commit `T-NNNN: <title>`.
8. **Line endings:** `git diff --stat <Starts from>...HEAD` must match
   `git diff --stat -w --ignore-cr-at-eol <Starts from>...HEAD` in size.
9. Update the progress file, then start the next task.

## At the end of the batch: the one full suite
1. On `phaseB/T-0063`, in a detached worktree (`git worktree add --detach C:\Users\anant\kerala-agy\wt\B2-full
   phaseB/T-0063`, copy the ignored data in), run `python -m pytest -q -n auto --dist loadfile 2>&1 | tail -15` (no `-x`, so every failure is
   listed; about 15 min; run it in the background and wait for it).
2. Fix each failure on the branch of the task that caused it if you can tell, otherwise on `phaseB/T-0063`, committed
   as `T-NNNN fix: <what>`. A fix on a lower branch must then reach the top: do the same fix on `phaseB/T-0063` as a
   separate commit naming the original (never rebase or merge). Rerun only the failed tests, then once more the full
   suite if you changed engine code.
3. Write the final count into `collab/reports/T-0063.md` and a one-line note in each other batch-2 report and in
   `collab/reports/T-0055.md` ("full suite on phaseB/T-0063: N passed").

## Task notes (on top of each spec and runbook §7)
- **T-0060:** R-B-PL Resolutions as runbook §7; R-B-X part 5 rows as batch 1 says (rubber 1959–60 conflicts: anchor on
  neither). Use T-0053's `output_from` form for the P01 row. Rubber, tea and coffee are not in T-0053's crop table:
  check that D04 farm incomes do not double count.
- **T-0057:** runbook §7 (weak 1952 strike rates; backtest as an order-of-size check; 64.3 lakh man-days with 49.8 as
  the alternative; labour owns the labour force; say how you fix or bypass `demography.act`). Read
  `money.month["cpi_kerala"]` for wages-to-prices.
- **T-0058:** unit costs and heads from R-B-FC. The power shortfall goes into econ_m by an `inputs:` row, not code in
  `econ_m.py`. Read T-0055's disaster relief posting so fiscal capacity does not count it twice.
- **T-0059:** L03 (econ's unemployment to the jobs grievance) now reads labour's unemployment from T-0057. Approved
  canon 1947-08..1951-12 must not move: P′ is the guard.
- **T-0061:** the spec asks for central values and ranges for A-TT-3 to A-TT-7 for Claude's approval. Do not stop:
  pick the central values with reasons, log each as a `DECISION:` and a `weak` assumption, and Claude approves them at
  review. Rail times and fares are 1948 (R-B-TT2 §2b).
- **T-0062:** reads T-0056 money and T-0060 plantations; keep both tasks' channel keys.
- **T-0063:** urban and rural CPI split from `money.month["cpi_kerala"]`; reclassification of towns from the T-0046
  research. Keep demography's existing keys.

## Decide, or stop
As batch 1: decide and log (`DECISION:`) for open design choices, added Scope files and interfaces; a missing real
figure is a `weak` assumption with `NEEDS-DATA:`, never invented. Stop and return `QUESTION T-NNNN:` (≤150 words,
with your recommended answer) only for: a change to approved canon (1947-08..1951-12), a P′ failure you cannot fix in
the Scope, or a speed bar broken with no clear cut. Everything else, carry on.

## Firm rules (runbook §6, short form)
Never push, merge, rebase or delete a branch; never commit on `main`; never edit files in the main checkout. Never
touch `canon/`, `state/`, `timeline/`, `wiki/`, `CLAUDE.md`, `.claude/`, `collab/PROTOCOL.md`, `collab/BOARD.md` or
the runbook. Real facts only, from tagged research. Don't fudge. Keep line endings. Cap every command's output.
No subagents except `scout` (Haiku) for mechanical greps.

## Context budget
Seven tasks will not fit in one context. Commit after every item and keep the progress file current (task, branch,
last item, exact next step, open `DECISION:`s). After any compaction, read the progress file, then this file's loop
and the task's notes, then `git log --oneline -5` in the worktree. Read large files in chunks.

## Hand back
Return `DONE BATCH 2` with, per task, at most 100 words: tests run and P′, the 1952 diff headlines, new assumption
ids, `DECISION:` lines, `NEEDS-DATA:`; then the final full-suite count and any failure left open.
