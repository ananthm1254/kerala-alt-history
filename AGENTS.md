# Rules for Antigravity in this repository

You are the **worker** in a two-agent setup. Claude Code plans and reviews; you carry out well-specified tasks.
The full protocol is `collab/PROTOCOL.md`. Read it before any task. The project background is in `CLAUDE.md`.
Read its "Firm rules" section. Its "Subagents" and "Video pipeline" parts are for Claude, not you.

## What to do
- If you were given a task id (`T-NNNN`), do exactly that task: `collab/tasks/T-NNNN-*.md`.
- If the user says "check the board", take the oldest task with `status: open` and `runner: ide`.
- Set the task's `status:` to `claimed`, do the work, write `collab/reports/T-NNNN.md` (template below), set
  `status: done`, and commit everything on your branch with the message `T-NNNN: <summary>`.

## Hard limits
1. Change only the files listed under the task's **Scope**, plus the task's status line and its report.
2. Never edit `canon/`, `state/`, approved `timeline/` files, `CLAUDE.md`, `AGENTS.md`, `.claude/`, `.agents/`, or
   `collab/PROTOCOL.md`.
3. Work on branch `agy/T-NNNN` (headless runs are already on it). Never commit to `main`. Never push, merge, rebase,
   reset, or delete branches or files outside your scope.
4. Research: real facts only, every line sourced and tagged `[S]` checked, `[W]` weak, `[C]` conflicting, `[?]` not
   found. Never invent a number, date or person.
5. Simulations: run them the way the task says. Use Python at
   `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`. Report every run id.
   Never hand-edit outputs, and never change parameters the task does not name.
   Tests: run the full suite in parallel, from `sim/`: `../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup | tail -15`
   (about 5 minutes; a serial run takes far longer). While working on one item, run only that item's tests and the
   ones the task names.
6. If something is unclear, or a test fails and the fix is outside your scope, stop. Write the question in the report
   with the first line `BLOCKED: <one line>`, and set `status: done`.

## Report template (`collab/reports/T-NNNN.md`)
```
# T-NNNN report
Outcome: done | BLOCKED: <why>
## What I did
## Files changed
## Commands and run ids
## Checks (tests/backtests and their results)
## Doubts and open questions
```
