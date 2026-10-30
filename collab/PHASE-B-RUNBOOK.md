# Phase B runbook: one Sonnet session builds T-0051 to T-0064, Claude orchestrates and reviews

Written by Claude on 2026-10-25. The user said: "Write up the entire Phase B development work and launch a sonnet
session to do the full task end to end. You can act as an orchestrator and then review it."

**Status (2026-10-25): paused after T-0054** (the user: "stop at a good point").
- Merged: T-0050, T-0052, T-0051, T-0054.
- Next: T-0053.
- The builder session resumes from `C:\Users\anant\kerala-agy\phaseB-progress.md`.
- **2026-10-26: batch 1 (T-0053, T-0056, T-0055, T-0060) runs in one Haiku session at medium effort, per
  `collab/PHASE-B-BATCH-1.md`.** The branches are stacked, the builder refreshes the draft specs itself and does not
  stop between tasks, and Claude reviews the stack at the end.
- **2026-10-27: batch 2 (T-0060, T-0057, T-0058, T-0059, T-0061, T-0062, T-0063) runs in one Sonnet subagent at low
  effort, per `collab/PHASE-B-BATCH-2.md`:** light tests per task, the full suite once at the end. T-0064 stays with Claude.
- **2026-10-27: T-0053 to T-0063 reviewed and merged (704 pass).** Next: T-0065 (review fixes), then T-0064 (gate B).
- **2026-10-27, handoff (the user: "Stop after this, the next steps will be done later by another session"):** a Sonnet
  builder is building T-0065 on `phaseB/T-0065` (worktree `C:\Users\anant\kerala-agy\wt\T-0065`, report
  `collab/reports/T-0065.md` on that branch, progress in `C:\Users\anant\kerala-agy\phaseB-progress.md`). The next
  session: review T-0065 (§8), merge it, then T-0064 gate B. The user's review decisions are in `state/decisions.md`
  (2026-10-27) and in the T-0064 and T-0065 specs. The full suite runs in parallel: `pytest -q -n auto --dist loadfile`.
- **T-0065 built (2026-10-27, `phaseB/T-0065` at b95aea8, not reviewed or merged): 714 pass, P′ passes, native run to
  1981 finishes.** Points for the reviewer:
  - **Check first:** the builder changed invariant I-2's scale from max(assets, liabilities) to the sum of absolute
    values, to clear a 1978-02 halt. Confirm this is not a loosening, given the firm rule against loosening invariants.
  - The 1975 halt came from the rice account missing the kit's `clamped_t`. The fix is in `agriculture.py`.
  - Open findings, both for T-0064 or later:
    - the flat 60,000 t a month rice import cap gives permanent famine from 1974;
    - ledger deposits fall to -41,127 lakh by 1978 (household spending is still not posted, the open MISSING-FLOW).
  - January 1952 CPI still differs by 1.8% between a fresh run and a loaded one.
  - Cochin's 60.41 lakh is recorded in A-BK-10 but not added to the opening line.
- **2026-10-30: T-0065 reviewed and merged (510ea75, 714 pass); gate B (T-0064) built inline by Claude and passed with carries.**
  Phase B is complete. Report `collab/reports/T-0064.md`; the 1949-51 amendment bundle `collab/reports/T-0064-retrofill-bundle.md` waits
  on the user. Next: phase C (D8 C-0 to C-6).

## 1. Roles
- **Builder:** one Claude Sonnet session. It builds the tasks in order, one at a time, each on its own branch and
  worktree.
- **Orchestrator and reviewer:** the main Claude session.
  - It reviews each task: diff, tests, P′, the 1952 diff, research tags.
  - It merges to main, pushes, refreshes the 1952 reference and updates `collab/BOARD.md`.
  - It answers the builder's questions, and runs `sim-validator` (Opus) on T-0054, T-0056 and the gate.
- **The user** owns canon. Nothing in phase B changes approved canon (1947-08..1951-12). The 1949–51 retro-fill
  amendment at the gate is a proposal for the user.

## 2. Read first (builder)
1. `sim/design/D11-build-phase-B.md`: rules R1–R8, the wave table, the research table, decisions on the path.
2. `collab/PROTOCOL.md` "Firm rules for the worker". Read `agy/T-NNNN` there as `phaseB/T-NNNN`.
3. The working rules of `collab/tasks/T-0035-*.md` ("Read this first"). Read the T-0035 paths as your task's
   worktree.
4. The task file, then its Context files and its research file (§5).
5. `collab/reports/T-0050.md`, as the report layout and for what the bus, the v2 switch and the reference do.

## 3. Order
Strictly one task at a time. Each task starts from `main` after its dependencies are merged.

| # | Task | Spec | Depends on (merged) | Research |
|---|---|---|---|---|
| 1 | T-0052 money legs | ready | — | — |
| 2 | T-0051 econ_m native | ready | T-0050 | — |
| 3 | T-0054 health v1 | ready | T-0050 | `research/gemini/R-B-H-health-1945-65.md` |
| 4 | T-0053 agriculture v2 | ready | T-0050, T-0051 | `research/gemini/R-B-AG-crops-1950-60.md` |
| 5 | T-0056 money and banking v2 | draft | T-0051, T-0052 | — |
| 6 | T-0055 disasters and handlers | draft | T-0053, T-0054 | `research/gemini/R-B-DS-disasters-1900-2018.md` |
| 7 | T-0060 commodities and plantations | draft | T-0051 | `research/gemini/R-B-PL-plantations-1948-60.md` (read its "Resolutions") |
| 8 | T-0057 labour v1 | draft | T-0055, T-0056 | `research/gemini/R-B-L-strikes-wages-1948-60.md`, `research/R-B-L2-disputes-by-state-1947-60.md` |
| 9 | T-0058 fiscal capacity | draft | T-0051, T-0055 | `research/gemini/R-B-FC-unit-costs-1950-56.md` |
| 10 | T-0059 politics on channels | draft | T-0057 | — |
| 11 | T-0061 travel time and prices | draft | T-0056 (T-0058) | `research/gemini/R-B-TT-network-1951.md`, `research/R-B-TT2-travel-1950.md` |
| 12 | T-0062 IO, excise, fuels, expectations | draft | T-0056, T-0060 | — |
| 13 | T-0063 urbanisation | draft | T-0059, T-0061 | — |
| 14 | T-0064 gate B | draft | all above | — |

## 4. The loop for each task (builder)
1. **Check the dependencies.** `git log --oneline main | head` must show each one's merge. If one is missing, end the
   turn with `WAITING T-NNNN: <what>`.
2. **Worktree.** From the main checkout run
   `git worktree add C:\Users\anant\kerala-agy\wt\T-NNNN -b phaseB/T-NNNN main`. Work only inside that worktree.
   - Python: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`, as the
     interpreter only, with the working directory `<worktree>\sim` and `PYTHONPATH=.`. Never `pip install` (pytest-xdist is installed, 2026-10-27).
   - A test that needs a git-ignored data file (`sim/data/raw/econ/`, `sim/data/processed/econ/`): copy it from the
     main checkout into the worktree. Never edit it there.
3. **Baseline.**
   - Run the full suite in the background, in parallel on all cores
     (`python -m pytest -q -n auto --dist loadfile 2>&1 | tail -5`: 704 tests in about 5.5 min at batch 2, against about
     15 min serially; no test file is unsafe in parallel) and
     write the count in the report.
   - Run `python -m kerala_sim.world ref 1952` (about 12 s) for the reference.
4. **A draft spec is refreshed first.** For T-0055 to T-0064:
   - read the merged code its items touch;
   - fix the Scope (exact files), the items (exact names and interfaces) and the bars, keeping the goal;
   - set its status to `open`, commit `T-NNNN: spec refresh`;
   - end the turn with `SPEC READY T-NNNN` and a summary of at most 150 words, saying what changed from the draft
     and why;
   - wait for Claude's reply, then build.
5. **Build.** Follow the spec literally (T-0035 rules). Commit after each numbered item. Change only the Scope's
   files, plus the task file's status line and `collab/reports/T-NNNN.md`.
6. **Check.**
   - the task's tests;
   - the full suite, P′ (`tests/test_canon_parity_B.py`), `test_parity_1951.py` and `test_phaseA_1949_51.py`;
   - `world check --coupling`;
   - a native 1952 run, with `world diff --ref 1952 <run>` (R3);
   - the speed bars (R8).
7. **Report.** Write `collab/reports/T-NNNN.md` in the T-0050 layout:
   - items, deviations, tests (counts and times), the 1952 diff with an explanation of every canon-facing indicator
     that moves by more than 1%;
   - every new assumption id;
   - `NEEDS-DATA:` lines.

   Set the task status to `done`. Commit.
8. **Hand back.** End the turn with `DONE T-NNNN` and a summary of at most 300 words:
   - the test counts and P′;
   - the 1952 diff headlines;
   - new assumptions;
   - anything `BLOCKED:` or `NEEDS-DATA:`.

   Wait for Claude. The reply is either `MERGED T-NNNN` (go to the next task) or a list of fixes (do them on the same
   branch, then hand back again).

## 5. Stop and ask (end the turn with `QUESTION T-NNNN:`)
- anything that would change approved canon, or a P′ failure you cannot fix inside the Scope;
- a spec that is wrong or impossible (`BLOCKED:`);
- a real-world figure that is not in a tagged research file;
- a speed bar broken with no clear cut;
- a design choice the spec leaves open that changes an interface a later task uses.

## 6. Firm rules (builder)
- **Never** push, merge, rebase or delete branches. Never commit on `main`. Never edit files in the main checkout
  (`C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history`). Read there, and copy ignored data out.
- Never touch `canon/`, `state/`, `timeline/`, `wiki/`, `CLAUDE.md`, `AGENTS.md`, `.claude/`, `collab/PROTOCOL.md`,
  `collab/BOARD.md` or this file.
- **Real facts only**, from the tagged research files ([S] as is, [W] flagged `weak`). A gap is a `weak` assumption
  with its reason (R5). Never invent a figure. Never bypass a TLS certificate error (`-k`, `--insecure`,
  `--ssl-no-revoke`).
- **Don't fudge.** Change only named parameters or assumptions, and log each one. Never hand-edit an output.
- **Keep each file's line endings** (T-0051 review). Before handing back, `git diff --stat main...HEAD` must match
  `git diff --stat -w --ignore-cr-at-eol main...HEAD` in size.
- **Handover checks against canon** (T-0051 review). A quantity that goes native at 1952-01 must start from canon's
  end-1951 value, not an earlier anchor. Test it against the approved run's 1951-12 indicator.
- **Usage.** Subagents only for mechanical work (`scout`, Haiku), within the hook's caps. Cap every command's output
  (`| tail`, `| head`, `-q`). Never print a whole log, PDF or run file.
- **Resumability.** Keep `C:\Users\anant\kerala-agy\phaseB-progress.md` (outside the repo) current:
  - the task in hand and its branch;
  - the last item committed;
  - what is next.

  After a context compaction, read it first.

## 7. Notes per task (from the research intakes, the T-0050 review and the user's decisions)
- **T-0052:** wave 1, ready. Its Scope is disjoint from T-0050's, now merged.
- **T-0051:**
  - econ_m becomes the hub (input registry). Later tasks add `inputs:` rows, not code in `econ_m.py`.
  - From the T-0052 review: the ledger's RBK reserves fall with every rice import, because no exports or remittances
    are posted. In 1952 they fall from 4,900 to 430 lakh. Post econ_m's export and remittance flows from 1952 through
    the ledger legs, so that `owner_drift` for `rbk_reserves` shrinks. Report what is left for T-0056.
- **T-0054:**
  - item 1b: demography's arrays go to npz; `world.json` under 1 MB.
  - Item 1c, added from the T-0051 review (it touches the same `World.save`/`load`): **`World.lag` is not saved**, so
    every `~` read after a load is missing. A run resumed from a mid-year save then differs from a continuous one.
    - Save and load the lag store (arrays to npz as in 1b).
    - Test: run 1952-01..12 straight, then 1952-01..06, save, load, and run 07..12. Indicators, events and draws must
      be identical.
    - An old save without the lag store still loads. The `_ledger_read` fallback in `econ.py` can then stay as a
      guard.
    - Add `World.save`/`load` (`world/state.py`) to the Scope.
  - The Christian fertility clash is untouched (D11 §5): the clash records stay as they are.
- **T-0053:** the reference's rice stock falls to 0.75 months in July 1952. Explain it or fix it with a named row.
- **T-0056:**
  - the reference's CPI spikes (344.6 → 351.5, 376.9, 357.9): explain or fix.
  - From the T-0052 review:
    - the RBK sheet owns the reserves, so the ledger's reserves must equal money's (`owner_drift` zero), with every
      foreign-exchange flow posted;
    - give the opening sheets their money lines in place of A-LD4's declared overdrafts, where the data allows;
    - move the ledger's `STRICT_FROM` constant to `engine_versions.yaml` if it is in your Scope.
  - `sim-validator` reviews after Claude.
- **T-0055:**
  - no hazard fires in the reference's 1952: check the rates against R-B-DS.
  - T-0050 logs handler bus items but does not dispatch them; this task adds the dispatch.
- **T-0060:** use the "Resolutions" of R-B-PL:
  - rubber area anchored on 1955–56 (78,457 ha); 1950–51 is `weak`;
  - all-India tea from the Tea Digest;
  - Kerala tea from 1953–54 and 1955–56;
  - tea 1958–60 at the source's years.
- **T-0057:**
  - R-B-L found no yearly strike series. R-B-L2 (merged) gives Kerala 1957–58 and all-India 1951–58, mostly [W],
    and no Travancore-Cochin series. So the 1952 strike rates are `weak`. The backtest is a check of the 1957–58
    order of size against Kerala's two points, and of the all-India trend. Use 64.3 lakh man-days for all-India 1957,
    with 49.8 as the alternative (its conflict C1).
  - The reference has no strikes in 1952.
  - From the T-0051 review: labour v1 owns participation and unemployment. `demography.act` puts everyone aged 15+
    in an occupied class (no unemployed or out-of-labour-force share), so econ uses the working-age share (A-EC43b).
    Replace that with labour's own labour force, and fix or bypass the `act` classes, saying which.
- **T-0058:** unit costs from R-B-FC. Budget heads by department where R-B-FC has them.
- **T-0059:** L03: econ's unemployment finally reaches the jobs grievance (the T-0044 finding).
- **T-0061:**
  - its "Data and logged assumptions" section;
  - at the spec refresh, propose central values and low–high ranges for A-TT-3 to A-TT-7, each with its reasoning,
    for Claude to approve.
  - The rail times and fares are 1948 (R-B-TT2 §2b).
- **T-0064:**
  - loops 1–4 in a native 1952 run, and the 30-seed 1952 kickoff;
  - the retro-fill amendment bundle for 1949–51 (D7 §3.4) is a **proposal** for the user. Include the Christian
    growth review in demography's part (the recommended path; the user, 2026-10-25). Never apply it.
  - `sim-validator` reviews the gate.

## 8. Claude's side
For each `DONE`:
1. `git diff main...phaseB/T-NNNN`.
2. The named tests, P′, and the 1952 diff.
3. Research tags.
4. Then either:
   - merge `--no-ff`, push main, `world ref 1952` in main, update BOARD, decisions and the task's `## Review`, and
     reply `MERGED T-NNNN`;
   - or reply with fixes.

For each `SPEC READY`: read the refreshed spec, then approve or amend it. For `QUESTION`: answer it; canon goes to
the user.
