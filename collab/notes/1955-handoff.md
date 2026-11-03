# 1955 handoff (2026-11-03, written when the user was near their usage limit)

## Where 1955 stands
Run `python tools/year_status.py 1955` from the repo root, using `.venv/Scripts/python`.
- **Done:**
  - phase 1: the draft steer, skeletons, kickoff `kickoff-1955-s1955` and preview `_p1955_preview`;
  - real 1955 research (`research/real/1955.md`, status researched) and the ideas research (`research/R-1955-ideas.md`,
    which is thin on quantities);
  - phase 2: proposal part 1 (`timeline/1955/_year.md`), **approved as recommended by the user on 2026-11-03**.
- **Recorded:**
  - `sim/steer/1955.yaml` (status approved; shocks and proposals marked `build: T-0089`);
  - `sim/params/negotiations/1955.yaml` (7 menus: the TTNC talks, Mahé, Ceylon, the Soviet visit, and the drawn stories
    S2, S4, S6; validated);
  - `sim/params/news_1955.yaml` (S1, the SRC report, S5, S8; validated);
  - `state/registries/stories.yaml` (the new story layer);
  - `state/decisions.md`.
- **User directions this session:**
  - non-deterministic steering need not be engine-driven;
  - Indian immigration (and the nationalist party's growth from it) waits for the Gulf era;
  - **export-linked credit on the Taiwan/Korea model for the small firms, from 1956.** This is a 1956 proposal item.
    Research the real rates, start dates and take-up, and settle who pays for the rate (RBK rediscount or the banks)
    and whether sales to India count.

## In flight: T-0089 builds (`collab/tasks/T-0089-1955-builds.md`)
Two Sonnet builders worked in worktrees and were told to commit work in progress and write reports:
- **Part A, politics.** Branch `worktree-agent-a2c6538c9f6190588`; worktree
  `.claude/worktrees/agent-a2c6538c9f6190588`; report `collab/reports/T-0089A.md` on that branch. It covers the
  steering-shock bridge, age and literacy targets, A-PO-C1..C5, the pinned delimitation Act (14 SC seats for the 1956
  election), the CPK's split-hazard multiplier (S3), and G3 bill titles.
- **Part B, economy.** Branch `worktree-agent-addbab9dfebb0fda3`; worktree
  `.claude/worktrees/agent-addbab9dfebb0fda3`; report `collab/reports/T-0089B.md`. It covers the light_mfg sector, the
  new `exchanges` engine (the Act July 1955, the commodity exchange October 1955, the stock exchange January 1956), G4
  (PL 480 in a glut), and the off-by-default `export_credit` hook.

If a branch has no WIP commit, the edits are uncommitted in its worktree. Check `git -C <worktree> status` and commit
them there before anything else.

## Next steps (in order)
1. Read both reports. Finish each part, in its worktree or here, until the full suite passes.
2. Merge A, then B, into main. Both append to `sim/ENGINES.md`, so resolve that file by keeping both blocks. Rerun the
   suite, then a 30-seed ensemble: `gate_c ensemble runs/_p1955_built 30 15 --steer steer/1955.yaml`.
   - The CPK's vote intention in December 1955 should come out at about 25–28% (median). This is a plausibility check;
     do not tune the sizes seed by seed.
   - Private entry into light manufacturing should be above zero, and the exchanges should found on their dates.
3. Phase 3 fact-check: run the `fact-checker` on `research/real/1955.md`, especially Bandung's invitation list, the
   Khrushchev and Bulganin route (no Kerala stop in our history), the SRC report's dates (submitted 30 Sep, published
   about 10 Oct, tabled 14 Dec), and the fall of the Travancore-Cochin ministry (10 Feb 1955). If a correction changes
   a decision, take it back to the user.
4. Phase 4 onward, as in skill `simulate`:
   - the steering run `world run 1955`;
   - `run-review`;
   - month pages: tell the story slate as fixed points, and add a dated note on the 1954 pages that the delimitation
     Act was carried to 1955;
   - the annual figures;
   - wiki pages: the Securities and Forward Contracts Act 1955, the Cochin Commodity Exchange, the agricultural
     labourers' unions, the Kerala Students' Federation, the Kerala Raksha Samithi (◆) and the Delimitation Act 1955;
   - the batch for the user.
5. Spawn budget: this session used 4 of 6 Sonnet/Opus spawns. A new session starts fresh.

## If another agent (e.g. DeepSeek via opencode) takes the open work
Good fits:
- **Step 1:** finishing T-0089 A and B on their branches until the full suite passes. It is mechanical and has tests to
  check it.
- **Step 3:** the fact-check, if the agent can open web pages. It must open each page rather than trust search snippets,
  and mark every correction in the file.

Rules:
- CLAUDE.md firm rules apply. Log every new parameter as an `A-` row in `sim/ENGINES.md`. Never tune an output.
- Commit only on the T-0089 branches. Do not merge to main, and do not run `world run 1955` or `approve`.
- Leave the canon steps to Claude, so it can review the merge: steps 2 and 4 (the run, its review, the pages, the
  batch).

## Update: part A is committed (branch `worktree-agent-a2c6538c9f6190588`, commit aad17d5; report `collab/reports/T-0089A.md`)
**Tests:**
- The new file passes (15 tests).
- The full suite (`-n auto`) failed through out-of-memory errors in the workers. Run serially, all but one pass.
- `test_calendar.py::test_eligibility_follows_memberships` still fails, possibly also on main. Check it there, and run
  with `-n 4`.

**Ensemble** (`_p1955_built_A`):
- The CPK in December 1955 has a median of 25.7% (23.7–27.4), inside the band, against 23.1% before.
- The CPK has 49 seats in 1956, against 43 before.
- The Act passes in July 1955 in all 30 seeds, introduced in July in 8 of them because March has no sittings. The 1956
  election sees all 14 reserved seats.

**Review points for Claude:**
- **(i)** The CPK plateaus at 25.7% through 1956 and does not climb towards the real 30–35% by 1957. C1 (the
  educated-unemployment grievance) and C4 (the cultural front) barely move it. Raise this with the user before the run:
  either strengthen a logged channel or accept the plateau.
- **(ii)** The builder set the movements' seed supports (0.4) after a few trial runs of 3–5 seeds. Check this is a
  one-time choice and not tuning to the target.
