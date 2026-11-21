# Housekeeping, 2026-11-21

Repo and disk cleanup, done at the user's request. If a run or tool cannot find an old file, look here first.

## Moved out of the repo
All to `C:\Users\anant\kerala-archive` (outside OneDrive, not in git):
- `sim-runs/`: older `sim/runs/_archive_*` (every one except the 1959 archives), `sim/runs/_superseded`, the `sim/runs/_*.out/.err/.tail`
  logs, and the throwaway runs `_t0126_kick5766`, `_t0126_kick5766_r1`, `world-1958-01_1960-12-lbsmoke-s1957`,
  `world-1958-01_1958-03-t0128oo-s1957`, `world-1957-01_1957-12-steer-lbcheck-s1957`.
- `logs/`: `.log` files from `sim/backtests/*/` and `collab/runs/`.
- `old-dispatch/kerala-agy`, `old-dispatch/kerala-oc`: the old agy/opencode dispatch folders (about 1.5 GB of logs and scratch scripts).
  Safe to delete.

## Untracked from git (still on disk)
`collab/scratch/`, `collab/archive/` (holds `skills-pre-1960`), `archive/`: removed from the index with `git rm --cached`, now in `.gitignore`.
About 1,540 tracked files left git in total; they remain in history.

## .gitignore additions
`collab/scratch/`, `collab/archive/`, `archive/`, `sim/runs/_archive_*/`, `sim/runs/_superseded/`, `sim/runs/_*.out|.err|.tail`,
`collab/runs/*.log`, `sim/backtests/**/*.log`, `*.log`, `sim/runs/_*/`.
Already-tracked files under `sim/runs/_*` (136, for example `_ref/README.md`) stay tracked.

## Worktrees and branches
All 16 extra worktrees (`kerala-agy/wt/*`, `kerala-oc/*`, two under `.claude/worktrees`) were removed. Every branch was already merged
into main and the branches are kept (`agy/*`, `op/*`, `sn/*`, `claude/brave-rubin-22qp6n`). The dispatch methods in memory
(opencode, agy) will need new worktrees created.
The worktree uncommitted changes were discarded (T-0113 10 files, main-check 2, D17-W1, D17-house, T-0114, T-0116 one each).

## Side effects to know
- `tools/year_status.py` lists only the remaining (1959) archives. Older archives are in `kerala-archive/sim-runs`; copy one back to
  `sim/runs/` to inspect it.
- The runner still writes new `sim/runs/_archive_*` folders; they are ignored by git.
- `sim/runs/kickoff-1958-s1958` and `kickoff-1959-s1959`, `_steer1959_e.yaml`, two research notes
  (`research/real-local-government-1950-1965.md`, `real-taxation-1955-1965.md`) and `econ_exploration.txt` are untracked and not ignored,
  awaiting the user's decision.

## Also committed this session
The user's 1888-1947 corrections (rulers' dates, 11 timeline pages, 4 wiki pages, `research/real-1888-1947.md`).

Commits on main: `97dee336` (untrack and ignore), `b7908af1` (1888-1947 corrections), `a1f66815` (ignore `sim/runs/_*/`).
The first two are pushed; PR #5 was opened and closed unmerged (main was pushed directly).
