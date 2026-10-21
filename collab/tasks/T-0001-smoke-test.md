status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-21 by Claude

# T-0001: Smoke test of the collab pipeline

## Goal
Check that a headless Antigravity run can read the repo, write a file in scope, write its report and commit on its
branch.

## Scope (the only files you may create or change)
- `collab/scratch/T-0001.md`

## Steps
1. Count the Markdown files directly inside `timeline/` (not subfolders) and list the subfolders of `timeline/`.
2. Read the first heading of `canon/premise.md`.
3. Write both results to `collab/scratch/T-0001.md`.
4. Write the report, set this task's status to done, commit on your branch.

## Done when
- `collab/scratch/T-0001.md` exists with the count, the subfolders and the heading; the report exists; one commit on
  `agy/T-0001`.

## Checks to run
- none

## Context to read first
- `AGENTS.md`, `collab/PROTOCOL.md`

## Review
Merged 2026-10-21 by Claude. Count (190) and heading verified; timeline/proposed/ is an empty untracked folder, so absent from the worktree (expected).
