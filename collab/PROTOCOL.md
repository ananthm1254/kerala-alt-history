# Claude ↔ Antigravity collaboration protocol

*Set up 2026-10-21. Shared by Claude Code (planner, reasoner, reviewer) and Antigravity (worker: the IDE and the
`agy` CLI). The user is the guide and has the final say on canon. Change this file if a better way turns up, and say
so in the commit message.*

## Roles
| Claude (Claude Code) | Antigravity (Gemini) |
|---|---|
| Canon proposals, causality, the outline, engine design and specs | Research sweeps into `research/` (sourced, tagged) |
| Writes task files; reviews and merges every result | Coding to a spec: loaders, data files, tests, plots, refactors |
| Talks to the user about decisions | Runs simulations and backtests and reports the outputs |
| Fact-checks, code review, sim validation | Bulk drafts of wiki and timeline prose **from approved canon only** |

**Size rule (user, 2026-10-22):** Claude makes small code changes directly: a few edits, a fix found in review, or a
tweak to a parameter file or test. Work with more to build goes to Antigravity as a task: new modules, engines and
multi-file features.

**Longer builds go to a Sonnet subagent, not Gemini (user, 2026-11-02):** Gemini 3.8 Flash is not as good as Sonnet on
long multi-item builds (new engines, a year's build batch such as T-0081). Those run as a Claude Code Sonnet subagent in
a worktree, under the spawn cap. Antigravity keeps research sweeps, mechanical code, short single-module tasks and long
sim runs.

## The board
- `collab/tasks/T-NNNN-<slug>.md`: one file per task, written by Claude from `collab/tasks/_TEMPLATE.md`.
- `collab/reports/T-NNNN.md`: the worker's report (what was done, files changed, commands and run ids, doubts).
- `collab/runs/T-NNNN.json`: the raw `agy` result for headless runs (conversation id, status, tokens). The dispatcher
  writes it to `C:\Users\anant\kerala-agy\runs\` first, so a running task changes nothing in this checkout; Claude
  copies it here when merging (2026-10-22).
- `collab/BOARD.md`: one line per task; Claude keeps it current.

**Status flow** (the `status:` line at the top of each task): `draft` (a spec Claude must refresh against merged work before dispatch; never dispatched as is) → `open` → `claimed` → `done` → `reviewed` (merged) or
`rejected` (with Claude's notes under **Review**, and possibly a new task).

## Two ways a task runs
1. **Headless (`runner: cli`)**: Claude runs `python tools/agy_dispatch.py T-NNNN`. The script makes a git worktree
   outside OneDrive on branch `agy/T-NNNN`, runs `agy -p` there with the task, and saves the result to `collab/runs/`.
   Claude is notified when it exits and reviews the branch. Headless runs use `--dangerously-skip-permissions`
   (user decision, 2026-10-21); containment is the separate worktree, the branch, `AGENTS.md` and the script's
   scope check. `--safe` uses the narrow allow-list in `~\.gemini\antigravity-cli\settings.json` instead.
   **The worktree holds only committed files**: commit any input a task needs (and its task file) on `main`
   before dispatch. Untracked data (e.g. downloads in ignored folders) must be named in the task by absolute path.
   Every tool call is logged in `collab/runs/T-NNNN.json`.
2. **Interactive (`runner: ide`)**: the user opens Antigravity in this repo and says "check the board". Antigravity
   picks the oldest `open` task marked `runner: ide`, sets it to `claimed`, works on branch `agy/T-NNNN`, writes the
   report and sets `done`. Use this for research that needs the web or long back-and-forth.

## Usage limits (user, 2026-10-24: "keep an eye on agy usage limits")
agy has no quota command, but every run's result carries its token usage. The dispatcher:
- logs it, one row per run, to `C:\Users\anant\kerala-agy\usage.csv`, and prints it after each run;
- flags any quota or rate-limit text in the output as `QUOTA OR RATE LIMIT`;
- refuses to start a third worker run while two are active (`--force` overrides). It also notes any interactive agy
  session, which shares the account's limits.

`python tools/agy_dispatch.py <task> --usage` prints totals by day and model and the largest runs.

Rough sizes so far:
- **code tasks**: 0.4–0.7 M tokens;
- **research tasks**: 1–2 M tokens;
- **2026-10-22**: 32 runs, 22.5 M in all.

Rules:
- Claude checks the log before each dispatch, and dispatches at most two worker runs at once.
- Claude keeps Claude models on agy for real fallbacks only.
- On any quota flag, Claude stops dispatching to agy and tells the user. If work is still needed, the pending task goes
  to a Claude Code session on Sonnet at low or medium effort (user, 2026-10-24), with the same task file and the same
  review. Medium for code and engine tasks, low for mechanical or research-listing tasks.

**Fallback sessions start from origin/main (T-0042 lesson, 2026-10-24).** A Claude Code session started from a card
gets a worktree cut from `origin/main`, which lags local `main` (272 commits on 2026-10-24, unpushed). The Sonnet
session for T-0042 found no task file and blocked. Until `main` is pushed, a fallback session's brief must begin
with `git merge main` (the local branch). Alternatively, a subagent can work in the task's existing agy worktree,
which is cut from local `main`.

**Search summaries are not sources (T-0047 lesson, 2026-10-24).** agy's `search_web` returns summaries, not page
text. T-0047 quoted those summaries as if they were the pages; the URL check flagged 56 of 60 URLs as never opened.
Research task files must say: fetch each page with a downloading command (`urllib`, or Wikipedia's `action=raw`) and
quote its exact words.

**Unopened sources (T-0046 lesson, 2026-10-24).** A worker can cite a URL it never fetched, for example by typing
it into the script that writes the CSV. The dispatcher's URL check now counts a URL as opened only if it appears in
a tool's output or in a command that fetches. A URL built in code (an f-string) can show as UNSEEN although it
was fetched; check those by hand.

**Two quota windows (2026-10-24).** agy has a short window (about 1h50m to reset; hit after about 7.8 M tokens
that day) and a longer one (about 95 h; hit after about 9.3 M tokens). Plan big days at most about 8 M tokens, and
keep Claude fallbacks ready.

**Time limit (T-0038 lesson, 2026-10-24).** A headless run stops at agy's one-hour print limit, and unwritten work is lost:
T-0038 used 1.9 M tokens and saved nothing. Every task file therefore tells the worker to write and commit after
each item, and caps search time per item. A cut-off run is salvaged with one `--followup` ('stop searching, write
what you have'), not re-run.

## Models (the task's `model:` line; `agy models` lists them)
User direction, 2026-10-21: agy's Claude models may be used until their quota runs out, then fall back to Gemini.
**Google gives Claude models on Antigravity much smaller limits than Gemini Flash**, so Gemini is the workhorse.
- `gemini-3.8-flash-high`: default for agy work: research, verification, data plumbing, short or mechanical code, sim
  runs, bulk drafts (longer builds go to a Sonnet subagent; see the size rule above). Tell it explicitly to cite as it goes (a URL fetched in the run for every `[S]`), or it tags from
  memory (R-0001). Also tell it to copy the exact URL it opened, never a tidied or guessed one: T-0025 read the right
  CBSL file but cited a 404 path. Claude checks the dispatcher's UNSEEN list at review and lowers those lines to [W].
  **A fetched URL is not enough** (T-0026): Gemini adds details that the page it cites doesn't state, such as exact
  dates, numbers, names and causes. The base fact is usually right; the extras are not on the page. At review, Claude
  re-reads 5–10 of the lines a proposal depends on against their pages. If any fails, the task goes back for a
  line-by-line self-audit before merging. Research briefs should say: "every clause of an [S] line must be on that
  page".
- `claude-sonnet-4-6`: only short, hard coding tasks where Gemini has failed or the change is delicate.
- `claude-opus-4-6-thinking`: rarely; a single hard bug. Design and causality stay with Claude Code.
- If a run fails on quota, rerun the task on Gemini in the same worktree (the edits stay there) and note it on the
  board.
- **Claude Code's own subagents are the other pool** (user, 2026-10-21): Haiku (`scout`) for mechanical jobs and
  Sonnet (`researcher`, `writer`, `fact-checker`, `continuity-auditor`) when a task needs Claude-quality care or agy is
  out of quota. They stay under the spawn cap in `CLAUDE.md` (6 per session, 2 at once). Rule of thumb: bulk and
  first drafts go to Gemini via agy; checking Gemini's output and judgement-heavy research go to a Claude subagent.

## Firm rules for the worker (also in `AGENTS.md`)
1. **Never touch canon or project control files:** `canon/`, `state/`, approved `timeline/` years, `CLAUDE.md`,
   `AGENTS.md`, `.claude/`, `.agents/`, `collab/PROTOCOL.md`. Only the files the task's **Scope** lists may change.
2. **Never work on `main`.** Work on `agy/T-NNNN`; commit there. Never push, merge, rebase or delete branches.
3. **Real facts only, sourced.** Tag research lines `[S]` `[W]` `[C]` `[?]`; never guess a number.
4. **Don't fudge simulations.** Change only logged assumptions or inputs the task names; report every run id; never
   hand-edit an output.
   Run the full test suite in parallel (`pytest tests -q -n auto --dist loadgroup`, from `sim/`); task briefs say so too.
5. **Don't delete work**; archive it.
6. **When stuck or unsure, stop and write the question in the report** (status `done`, first line `BLOCKED:`). Do
   not improvise canon or redesign an engine.

## How Claude reviews
`git diff main...agy/T-NNNN`, run the tests or backtests named in the task, fact-check research lines, then merge
(`reviewed`) or reject with notes. Nothing a worker produces counts as canon until Claude reviews it and the user
approves anything canonical.
