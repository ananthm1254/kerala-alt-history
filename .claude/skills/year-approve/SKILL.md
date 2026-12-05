---
name: year-approve
description: Carry out the user's approval of a year's batch — mark the year page and wiki pages approved, build the approved World (world approve), append indicators, update registries, storylines and the decision log, write "State at 1 January" of the next year, write the Act papers for Acts with settled contents (skill bill-paper), finalise the next year's builds file, and commit and push. Use in phase 7 of the year cycle (skill simulate) when the user approves a batch, with or without changes.
argument-hint: <year>
---

# Approving a year

Approval turns a draft into canon and fixes the World the next year starts from. Do it in this order; `python tools/year_status.py YYYY`
checks each step. Model: the 1959 approval (commits "1959 month batch approved …" and "1959 Act papers …"). The 1952-58 version is in
`collab/archive/skills-pre-1960/`.

**Line endings:** many files under `state/` and `timeline/` mix CRLF and LF. After each edit compare `git diff --stat` with
`git diff --ignore-cr-at-eol --stat`; if they differ, restore the original endings before committing (memory "Mixed CRLF line endings").

1. **Record the decision** in `state/decisions.md`: the user's words, and every outcome now canon, including alternate draws and their
   run id. If the user changed anything, apply it to the pages first. A change to the run's data means a rerun (skill run-review), not an
   edit.
2. **Pages** (no month pages from 1960; user 2026-11-21): on the year page and each new wiki page `status: approved` and `approved: "YYYY-MM-DD"`; "a proposal for the user, approved …" becomes
   "approved … (the batch approved DATE, user: …)"; remove any "waiting for the user" comments.
3. **The year page:** "(draft, for the user)" → "(approved)"; "Decisions for you" → "Decisions for the user (all approved as …, DATE)";
   note under each decision what was done on approval.
4. **The World** (from 1962 on Core v3: `-m kerala_sim.core_v3.year approve RUN` writes `runs/v3-approved/YYYY-12/` and the indicators; no `world_approved/`): from `sim/`, `PYTHONPATH=. ../.venv/Scripts/python -m kerala_sim.world approve YYYY` builds `world_approved/` (never
   overwrites it). By-elections are held inside the World from 1956; `periods/seat_byelections.py YYYY` only for an older year.
   From 1962: back up `runs/v3-approved/YYYY-12/sim.pkl`, which is not committed and is the next year's only start. Copy it outside the
   worktree, e.g. `C:\Users\anant\kerala-video\v3-approved\`. Then confirm that `year.start_sim(YYYY+1)` loads it with `econ_rs.mode` 2.
   By-elections are held inside v3 from 1962 (V3-321).
5. **Load check:** `year_status.py` confirms no dead member is seated.
6. **Indicators:** append the twelve months to `state/indicators.csv` in its columns: reserves are `ledger_rbk_reserves_lakh / 100`; the
   source string names the run and the approval date. New columns (accounts `acc_*`, finance `fin_*`) are the user's decision.
7. **Registries** (`state/registries/`):
   - **offices:** ministers, Speaker, boards; the Senate half chosen in March (from the run's `legislature_state.json` `senate.members`,
     those with the new `term_end`). **Check no person holds seats in both halves** (1959 found four: C6) and flag any in the registry
     and the builds file.
   - **records:** the league and inter-division winners (from the run's sport output or the chronology).
   - **foreign_relations:** each country's treaties, `record_YYYY` and `next`.
   - **memberships** if changed.

   Then `state/storylines.md`: what moved on each open storyline, and its next check.
8. **World state:** "## State at 1 January YYYY+1" above the previous one, in its form (government; the Senate; the Constitution and what
   is due; planning and projects; money and budget; economy with the annual figures; language and the border; land; foreign; society and
   sport; hidden; gaps). Update the "As of" line and add the year's status line to the tooling section ("approved …; next: the build session
   on `collab/BUILDS-BEFORE-YYYY+1.md`, then the YYYY+1 kickoff").
9. **Commit** the approval, staging exact files: the pages, the year page, `state/`, the run folder (`git add` the run id folder; the
   repo `.gitignore` keeps `pause.pkl` and bulky files out), the builds file. Message: "YYYY batch approved (user: …); run … approved
   (world_approved); indicators appended; State at 1 January YYYY+1". Tests only if code changed in this cycle and were not run since.
10. **Act papers** (skill **bill-paper**) for each Act with effects whose contents were settled at a halt, as the user decided in the batch:
    one Haiku `bill-drafter` each (the concurrency cap is 4 at once; queue the fifth). Review, link from the Act's wiki page and from the
    chronology line that records the assent, run `page_lint`, commit.
11. **The builds file** `collab/BUILDS-BEFORE-YYYY+1.md` is now final: every R- or Q-item and halt "not possible without a build" is in it.
12. **Push** the branch. Tell the user in a few lines what was done, what is in the builds file, and that the build session (skill
    **year-builds**) comes before the next kickoff.
