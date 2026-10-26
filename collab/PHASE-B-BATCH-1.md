# Phase B batch 1: T-0053, T-0056, T-0055, T-0060 in one Haiku session

Written by Claude on 2026-10-26. The user said: "Trigger a sonnet session at effort low with a bunch of the tasks
combined, give it exactly what to do and how to do it in the combined list", then: "Wait use haiku at medium effort
for it". The builder is a Claude Haiku session at medium effort for T-0053. The user then said: "do all the next task
with Sonnet on low effort instead. After it completes the current one". Then: "Start a new session instead from the next
step". So the Haiku session ends with `DONE T-0053`, and a **new** session on Sonnet 5.5 at low effort builds T-0056,
T-0055 and T-0060. The new session skips step 0's baseline (it is in `C:\Users\anant\kerala-agy\B1-baseline.log`: 554
passed) and starts at T-0056 from `phaseB/T-0053`.

This file **replaces §4 steps 4 and 8 of `collab/PHASE-B-RUNBOOK.md` for these four tasks**: you refresh the draft
specs yourself and you do not stop between tasks. Everything else in the runbook (roles, firm rules §6, the per-task
check list §4.6, the report layout §4.7) still applies. Where this file and the runbook disagree, this file wins.

Do not skim: read every file named in step 0 before you write code, and follow the steps in order.

**Paused after T-0055** (the user, 2026-10-26: "stop after T 55 for now"). T-0060 waits for the user's go-ahead.

## One task per turn (the user, 2026-10-26: "Compact the session and continue after each task is done")
After each task, the builder ends its turn with `DONE T-NNNN` and waits. Claude compacts the session and sends
`continue`, and the builder resumes from the progress file and this brief's section for the next task.

## Context budget (Haiku 5.5 for T-0053, then Sonnet 5.5 at low effort; 200k)
This batch is far bigger than one context window. Plan for several compactions:
- Cap every command's output: `| tail -20`, `| head -40`, `pytest -q`. Never print a whole log, run file, PDF or
  research file. Read large files in chunks (`offset`/`limit`) and only the parts you need.
- Commit after every numbered item and update the progress file at the same time, so a compaction loses nothing.
- At the end of each task, and at about 150k tokens in a context, finish the item in hand, commit, write the progress file (task, branch, last
  item, exact next step, open `DECISION:`s), and carry on. After a compaction, read the progress file, then this
  file's step and task section, then `git log --oneline -5` in the worktree.
- Subagents: none, except `scout` (Haiku) for mechanical greps, within the hook's caps.

## The batch
| Order | Task | Spec file | Branch | Worktree | Starts from |
|---|---|---|---|---|---|
| 1 | T-0053 agriculture v2 | `collab/tasks/T-0053-agriculture-v2.md` (ready) | `phaseB/T-0053` | `C:\Users\anant\kerala-agy\wt\T-0053` | `main` |
| 2 | T-0056 money and banking v2 | `collab/tasks/T-0056-money-banking-v2.md` (draft) | `phaseB/T-0056` | `...\wt\T-0056` | `phaseB/T-0053` |
| 3 | T-0055 disasters and handlers | `collab/tasks/T-0055-disasters-handlers.md` (draft) | `phaseB/T-0055` | `...\wt\T-0055` | `phaseB/T-0056` |
| 4 | T-0060 plantations | `collab/tasks/T-0060-commodities-plantations.md` (draft) | `phaseB/T-0060` | `...\wt\T-0060` | `phaseB/T-0055` |

The branches are **stacked**: each task starts from the previous task's last commit, not from `main`. That is how a
later task sees an earlier one's code before Claude has merged it. Claude reviews the stack at the end and merges it
in order.

## Step 0: once, before T-0053
1. Read, in this order:
   - `collab/PHASE-B-RUNBOOK.md` (all of it; §6 firm rules and §7 per-task notes matter most);
   - `sim/design/D11-build-phase-B.md` §2 (rules R1–R8) and §5;
   - `collab/PROTOCOL.md` "Firm rules for the worker" (read `agy/T-NNNN` as `phaseB/T-NNNN`);
   - the "Read this first" section of `collab/tasks/T-0035-*.md`;
   - `collab/reports/T-0050.md`, `T-0051.md`, `T-0052.md`, `T-0054.md` (the report layout, and what the bus, the
     input registry, the ledger legs and the health handlers look like now).
2. Update `C:\Users\anant\kerala-agy\phaseB-progress.md`: add the line
   `## Batch 1 (collab/PHASE-B-BATCH-1.md): T-0054 MERGED on main 443a069. Now T-0053.`
   Keep this file current after every commit (task, branch, last item, next step). After a context compaction, read
   it first, then this file.
3. Baseline, once for the batch: in a worktree of `main`, run the full suite in the background
   (`python -m pytest -q -x 2>&1 | tail -5`, about 13 min; main had 554 passing at T-0054). Write the count into
   `collab/reports/T-0053.md` as the batch baseline. Do not rerun it per task.

How to run Python (every task): interpreter
`C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`, working directory
`<worktree>\sim`, `PYTHONPATH=.`. Never `pip install`. Copy any git-ignored data a test needs
(`sim/data/raw/econ/`, `sim/data/processed/econ/`) from the main checkout into the worktree. Never edit it there.

## The loop for each task (do all of it, then go straight to the next task)
1. **Worktree.** From the main checkout:
   `git worktree add C:\Users\anant\kerala-agy\wt\T-NNNN -b phaseB/T-NNNN <Starts from>`. Work only inside it.
2. **Reference.** Run `python -m kerala_sim.world ref 1952` (about 12 s) before you change anything. For T-0056 onward
   this is the previous task's refreshed reference, so your diff shows only this task's effect.
3. **Spec refresh (draft specs only: T-0056, T-0055, T-0060).**
   - Read the merged code the items touch (and the previous tasks' code in your stack).
   - Edit the task file: fix the Scope to exact file paths, the items to exact names and interfaces, and the bars.
     Keep the Goal and every item. Apply the "Refresh before dispatch" list and the task's points below.
   - Set the status line to `open`, commit `T-NNNN: spec refresh`.
   - Write a `## Spec refresh` section at the top of the report (at most 150 words: what changed from the draft and
     why). **Do not wait for Claude**; carry on.
4. **Build.** Follow the spec literally. Commit after each numbered item (`T-NNNN item K: <what>`). Change only the
   Scope's files, the task file's status line and `collab/reports/T-NNNN.md`.
5. **Check** (runbook §4.6): the task's tests; the full suite in the background; P′
   (`tests/test_canon_parity_B.py`), `test_parity_1951.py`, `test_phaseA_1949_51.py`; `world check --coupling`;
   a native 1952 run with `world diff --ref 1952 <run>`; the speed bar (native 1952 year at most 60 s).
6. **Refresh the reference** (`world ref 1952` in the worktree, committed under `sim/runs/_ref/phaseB-1952/`).
7. **Report** `collab/reports/T-NNNN.md` in the T-0050 layout: items, deviations, `DECISION:` lines, tests (counts,
   times), the 1952 diff with an explanation of every canon-facing indicator that moves by more than 1%, every new
   assumption id, `NEEDS-DATA:` lines. Set the task's status to `done`. Commit `T-NNNN: <title>` (the spec's last
   commit message).
8. Line endings: `git diff --stat <Starts from>...HEAD` must match
   `git diff --stat -w --ignore-cr-at-eol <Starts from>...HEAD` in size. Fix before moving on.
9. Update the progress file, then start the next task at step 1.

## When to decide, and when to stop
- **Decide and log, do not stop**, for: a design choice the spec leaves open, a Scope file you must add, an
  interface a later task in this batch uses. Pick the simplest option that keeps the existing channel keys, write a
  `DECISION:` line in the report (what, why, what else you considered), and carry on.
- **A missing real figure** is never invented. Use a `weak` assumption with its reason (R5) and a `NEEDS-DATA:` line.
  Real figures come only from tagged research files ([S] as is, [W] flagged `weak`).
- **Stop and end the turn with `QUESTION T-NNNN:`** only for: anything that would change approved canon
  (1947-08..1951-12); a P′ failure you cannot fix inside the Scope; a full-suite failure you cannot fix inside the
  Scope; a speed bar broken with no clear cut. Write the question in at most 150 words with your recommended answer.
- If you get a fix list from Claude part-way, do the fixes on the **top** branch of the stack (the task in hand),
  committed as `T-NNNN fix: <what>` naming the task they belong to, then continue.

## New research: R-B-X (2026-10-26), for T-0056, T-0055 and T-0060
Gemini's combined gap run arrived during the batch. A Haiku scout condensed it in pieces:
`research/gemini/R-B-X-phaseB-gaps.md` (parts 1–4), `R-B-X-part2.md` (parts 5–8), `R-B-X-part4.md` (parts 9–10),
`R-B-X-part3.md` (NOT FOUND list and spot-check). The raw doc is `research/gemini/raw/R-B-X-gemini-2026-10-26.md`.

Rules for using it:
- **Every R-B-X row is [W] and not yet verified by Claude.** The spot-check confirmed quotes but no source page.
  Use a row only if it has no `(flag: ...)`, and still tag the assumption `weak`. Write `VERIFY: R-B-X <part, item>`
  in the report for each row you use, and Claude verifies those at review.
- A flagged row (all-India, secondary, no quote, conflict, derived) may be used only as an order-of-size check,
  never as a parameter.
- The raw doc may be read only for the rows you use, never whole.

What it gives each task:
- **T-0056:** part 1 (NSS consumer shares, **all-India rural**, so the basket stays an India analogue; monthly price
  indices 1950–53 NOT FOUND, so the CPI envelope stays `NEEDS-DATA`); part 2 (single-bank figures, such as the
  Palai Central Bank's deposits and advances, which are not state totals; the count of 123 failures is ambiguous in
  the source, so flag it; state deposit and advance series 1946–56, co-operatives, notes in circulation, and exports
  and remittances are NOT FOUND).
- **T-0055:** part 4 (1924 taluk wetland losses, a 1924 relief figure, the 1961 flood's effect on 1961–62 rice
  output). Statewide 1924 deaths and houses are still not found, so the R-B-DS rule stands: weak, sized to the
  confirmed crop loss and the 1961 order of deaths.
- **T-0060:** part 5 (Kerala rubber area and output for some years 1955–60, such as 1958–59 and 1955–56; Malabar
  1949–50 plantation acres, flagged secondary). Rubber 1959–60 conflicts inside the source (Table 2.5 against 2.7):
  use neither as an anchor. Grower prices, yields by age, the age profile and replanting are still NOT FOUND, so
  they stay `weak` as R-B-PL's Resolutions set out.

## Per-task instructions (on top of each spec)

### T-0053 agriculture v2 (spec ready; build it as written)
- R-B-AG is merged: `research/gemini/R-B-AG-crops-1950-60.md`. Item 2 takes its "anchor tables [S]" first, "Other
  rows [W]" as `weak`, and its "For T-0053" section as instructions. List every crop that is still `NEEDS-DATA`.
- T-0054 is merged, so **do item 7** (A06): add the row to `sim/params/demography_v2.yaml` `mort_inputs` in the exact
  format T-0054 built (read `collab/reports/T-0054.md` and the existing rows first).
- Runbook §7: the reference's rice stock falls to 0.75 months in July 1952. Explain it in the report, or fix it with a
  named, logged row.
- The `flood` and `drought` bus handlers you write in item 6 are what T-0055 will emit to. Write the event fields you
  expect (names, units, `taluks` list) in the yaml and in the report, as `INTERFACE: flood event`.

### T-0056 money and banking v2 (refresh, then build)
- Refresh: take the institutions' sub-accounts from `sim/params/stock_owners.yaml` and `sim/params/ledger_legs.yaml`
  (T-0052). Add `world/ledger.py`, `world/engines/ledger.py` and `params/engine_versions.yaml` to the Scope if you
  need them.
- CPI basket: no 1952 NSS basket is in the research files. Use an India analogue, `weak`, with `NEEDS-DATA: NSS
  consumer basket for Travancore-Cochin, early 1950s`. If you find NSS weights in `research/` with a tag, use those.
- Bank-failure base rate: from R-B1's [W] 1954 survey (163 banks, 136 small), so `weak`.
- Runbook §7, all four points:
  - explain or fix the reference's CPI spikes (344.6 → 351.5, 376.9, 357.9);
  - the RBK sheet owns the reserves, so the ledger's reserves equal money's: `owner_drift` for `rbk_reserves` is zero
    in every 1952 month, with every foreign-exchange flow posted (test it);
  - give the opening sheets their money lines in place of A-LD4's declared overdrafts, where the data allows; list
    what is left as an overdraft and why;
  - move `STRICT_FROM` (`sim/kerala_sim/world/engines/ledger.py:15`) into `params/engine_versions.yaml` and read it
    from there.
- "Plausible against India's 1952" bar: state the envelope from a tagged research figure. If none exists, report the
  path with `NEEDS-DATA: India WPI/CPI 1952 monthly` instead of making one up.
- T-0055 and later read `money.month["cpi_kerala"]`: keep that key.

### T-0055 disasters and handlers (refresh, then build)
- Refresh: use the bus, handler and impacts formats exactly as merged (T-0050 bus, T-0051 `inputs:`, T-0054 health
  handlers and `sim/params/impacts/econ_m.yaml`, T-0053's `INTERFACE: flood event`). Your `flood` events must carry
  the fields T-0053's handler reads.
- Runbook §7: T-0050 logs bus handler items but does not dispatch them. **This task adds the dispatch.** Check that
  T-0053's flood/drought handlers and T-0054's health handlers then fire, and that no handler fires twice.
- Runbook §7: no hazard fires in the reference's 1952. Check the rates against R-B-DS and say whether that is right.
- Taluk exposure: R-B-DS has taluk wetland figures for 1924 (its "Calibration points for T-0055") but no full table.
  Use those as calibration and build the exposure table from demography's `Geo` as `weak` (state the rule), unless a
  tagged source has more.
- Done bar: a synthetic 1924-size flood in 1952 gives deaths, damage, relief and lost output within a factor of 2 of
  R-B-DS's 1924 figures. Put the comparison table in the report.

### T-0060 plantations (refresh, then build)
- Use the "Resolutions" section of `research/gemini/R-B-PL-plantations-1948-60.md` (line 149 on), as runbook §7 sets
  out: rubber area anchored on 1955–56 (78,457 ha), 1950–51 `weak`; all-India tea from the Tea Digest; Kerala tea
  from 1953–54 and 1955–56; tea 1958–60 at the source's years.
- Refresh: confirm econ_m's sector names in `sim/params/econ_monthly.yaml`, and use T-0053's `output_from` form for
  the P01 row (do not add a second form).
- D04 farm incomes use `agriculture.value` from T-0053. Rubber, tea and coffee are not in T-0053's crop table (it
  leaves them to this task): check there is no double count.

## At the end of the batch
1. All four reports are written, all four statuses are `done`, the full suite and P′ pass on `phaseB/T-0060`.
2. Update the progress file: `Batch 1 done; awaiting Claude's review.`
3. End the turn with `DONE BATCH 1` and, per task, at most 120 words: test counts and P′, the 1952 diff headlines,
   new assumption ids, `DECISION:` lines, anything `NEEDS-DATA:`.
4. Never push, merge, rebase or delete a branch. Claude does that.
