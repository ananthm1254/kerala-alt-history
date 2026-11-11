status: open
runner: the T-0106 Sonnet session, after T-0106; same worktree and branch
created: 2026-11-11 by Claude

# T-0107: Mechanical run review and page lint (framework review T6, T7)

## Goal
Turn the mechanical parts of the `run-review` and `month-pages` checklists into commands, so Claude reads findings
instead of doing greps. Spec: `collab/reviews/framework-review-2026-11.md` sections T6 and T7 only (lines 154-182).
Same rules as T-0106. Changes no simulated number.

## T6: `world check` writes `review.md` for a run
Items 1-5 of T6 now; items 6-8 depend on R4, X7 and X2 (not built): leave a stub line saying so.
1. Dead names: names of people dead by the run's own `politics/politicians.csv` and the people engine (and, if
   T-0106 is merged in your branch, the entity registry's `end`) appearing in any later event or page digest.
2. December-to-January level jumps against the previous approved run (threshold per indicator in
   `params/checks.yaml`).
3. Indicator columns constant, empty or at a known default; a `flat_ok` list in `params/checks.yaml` for those that
   are annual or flat by design (start it from the 1955 run: 12 annual by design; list the 33 monthly flat ones for
   Claude to sort, do not decide them).
4. Each indicator against the kickoff ensemble's 5th-95th band when an ensemble for the year exists.
5. Every menu outcome with effects has its fact in `effects.facts` (A-NG6).
Test on the approved 1955 run: the command runs and its known findings (the 33 flat columns) appear.

## T7: `tools/page_lint.py YYYY`
Meta phrases ("the run", "the user", "seed", "the engine", "steering", outside "Draws and decisions"), hidden terms,
dead names after death, front matter parse and the status vocabulary, `(S: run, Mon)` figures matched to the digest
where they can be, wikilinks against wiki titles. Run it on 1952-55 and the wiki: report counts; **do not edit
pages** (fixing approved pages is the user's call). Add a line to the `month-pages` and `run-review` skills saying
to run these commands first.

Report in `collab/reports/T-0107.md` (at most 40 lines), commit, stop.
