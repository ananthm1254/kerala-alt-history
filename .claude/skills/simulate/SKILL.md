---
name: simulate
description: Simulate the next period of Independent Kerala's history — from 1952 a full year cycle on the World engine (kickoff ensembles, real-world research, the year proposal, builds, the steering run and its review, month pages, annual figures, wiki pages, the batch for approval, and the approval itself). Use for "/simulate 1954", "run the next year", "continue the simulation", or to resume a year part-way. Orchestrates the constituent skills year-research, year-proposal, run-review, month-pages, year-annual and year-approve.
argument-hint: <year, e.g. 1954> (or a month to resume, e.g. 1954-07)
---

# Simulating a year (1952 onward)

The method that produced the approved years 1952 and 1953. It is a guide, not a cage (CLAUDE.md, "How to work"): improve
it, and update this file and its constituent skills when you do. Earlier eras used other methods, now finished:
- 1757–1947: autonomous annual/decadal runs (`timeline/1757.md`–`1947.md`);
- 1947–51: period scripts (`sim/periods/y1947_1948.py`, `y1949.py`, the 1950–51 World runs).

`sim/MONTHLY.md` keeps the calendar layers, the real-world lookup and the month-file rules; this skill owns the cycle.

## Firm points
- **The year is the unit of approval.** Two stops for the user each year: the **proposal** (phase 2) and the **batch**
  (phase 6). Stop mid-year too for an election, a crisis or any draw that would set major canon. The budget, the
  Planning Board and the election campaign get their own **working sessions** (below).
- **Canon is the user's.** Engines and Claude propose. Record every user decision in `state/decisions.md` and in the
  steering file. Never change approved canon silently.
- **Don't fudge.** A result that looks wrong is fixed by a logged assumption (`sim/ENGINES.md`), a test, and a rerun
  with the old run archived (`sim/runs/_archive_world-YYYY-steer-sYYYY-rN`). Never edit an output.
- **Resumable.**
  - `python tools/year_status.py YYYY` says which phase the year is in.
  - Keep the world-state status line current.
  - Commit at the end of each phase, staging only this cycle's files. Never stage the user's own uncommitted edits.
- **Agents** (CLAUDE.md caps):
  - Haiku `scout`: mechanical work.
  - `researcher`: real-world research.
  - `fact-checker`: before real facts become canon.
  - `writer`: pages from a brief.
  - Sonnet: longer builds. Antigravity: research and mechanical code (`collab/PROTOCOL.md`).
  - Small code changes stay inline.
- **Tests** from `sim/`: `../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup` (6-12 minutes as of November 2026, depending on machine load; it was about 3 when this skill was written; must pass
  before every commit that touches code).

## Commands (from `sim/`, prefix `PYTHONPATH=.`, Python `../.venv/Scripts/python`)
| Step | Command |
|---|---|
| Skeletons (year page, real-world file, schedule) | `python ../tools/month_plan.py --year YYYY`; months `python ../tools/month_plan.py YYYY-MM` |
| Kickoff ensemble (bands) | `-m kerala_sim.world kickoff YYYY --mc 30` → `runs/kickoff-YYYY-sYYYY` |
| Preview (choices, senate, election) | `-m kerala_sim.world.gate_c ensemble runs/_pYYYY_preview 30 10 --steer steer/YYYY.yaml --end YYYY+1-12` (3rd number = processes; `--end` added 2026-11-14, the default 1956-12 broke later years; an election past 1960 needs a steering entry until the ten-year-test fix) |
| Generated proposal section | `-m kerala_sim.world propose YYYY [--write]` |
| The steering run | `-m kerala_sim.world run YYYY` → `runs/world-YYYY-01_YYYY-12-steer-sYYYY` |
| Checks / diff / rollback | `-m kerala_sim.world check RUN`; `diff A B`; `rollback YYYY-MM --run RUN --with ID` |
| Resume a halted run | `-m kerala_sim.world resume YYYY [--run RUN]` after answering the halt in the steering file (A-RS-1) |
| By-elections | Held inside the World from 1956 (actors engine, A-NE-B1); before that `periods/byelections_YYYY.py` (one row per death the run drew) |
| Month digests | `python ../tools/month_digest.py RUN` → `collab/scratch/YYYY-months/` |
| Annual table | `python ../tools/year_annual.py YYYY` |
| Approve | `-m kerala_sim.world approve YYYY`, then `periods/seat_byelections.py YYYY` |
| Where am I | `python ../tools/year_status.py YYYY` |

## The cycle
Run `tools/year_status.py` first; start at the first unfinished phase.

**Phase 1: Kickoff** (deterministic, then research)
1. Check the previous year is approved (`world_approved` exists, its winners are seated). Check that no open `A-` item
   in `sim/ENGINES.md` blocks the year, and fix or raise it.
2. Write the draft steering file `sim/steer/YYYY.yaml`, copying the last year's. It sets:
   - `start_from` the previous `world_approved`;
   - `status: draft`;
   - the status quo, with no menus, pins or shocks.
3. Run the skeletons, then the kickoff ensemble and the preview to the next general election.
4. Real world: **skill `year-research`** → `research/real/YYYY.md`. It needs search-level facts with sources, the
   correlation table, and each real event's fate in this world.

**Phase 2: Proposal** (judgement) → **skill `year-proposal`**: proposal part 1 in `timeline/YYYY/_year.md`. Commit.
**Stop for the user.**

**Phase 3: After the proposal**
1. Record the decisions:
   - `state/decisions.md`;
   - the steering file: `status: approved`, proposals, pins, decisions, engine_state;
   - negotiation menus in `sim/params/negotiations/YYYY.yaml`.
2. Fact-check `research/real/YYYY.md` with the `fact-checker` agent. Corrections that change a decision go back to the user.
3. Builds the proposal needs: a task in `collab/tasks/` (template `_TEMPLATE.md`).
   - Who: Sonnet for long builds, Antigravity for mechanical ones.
   - Review each build, then run the full test suite and a short ensemble to see the effect.
   - Merge, and update `collab/BOARD.md`.

**Phase 4: The run**
1. Run the steering run with the canon seed. Read `summary.md` and the halts. At a budget, Planning Board or campaign
   halt, hold the working session (section below) and rerun with its decisions before going on.
2. **Skill `run-review`**: hunt anomalies, decide fix versus canon proposal versus accept, archive and rerun. Mid-year
   stops for the user's decisions go here. Loop until the run is clean.
3. Run the discrete events the run drew: by-elections and any event run, each with its own seed and run id.
4. If canon changed (the user's decisions), bring every document that states it into line: Constitution pages and
   their PDFs, earlier year pages with a dated note, wiki pages. Ask the user before any change to approved text
   beyond a dated note.
5. Write `sim/runs/LOG.md` rows. Commit.

**Phase 5: Pages** (judgement)
1. **Skill `month-pages`**: digests, the writers' brief with the fixed points, the twelve drafts and their review.
2. **Skill `year-annual`**: the "Annual engines" and "Progress against neighbours" sections, with comparators
   sourced from one consistent series.

**Phase 6: Wiki and the batch**
1. Wiki pages for every new institution, election, Act, party, plan or organisation the year created.
   - Use one `writer` with a page list, or the `article` command.
   - Review them for meta phrasing (run, digest, user, engine), hidden items, sourcing to timeline pages and run ids,
     and TODOs for anything unsourced.
2. In `_year.md`, write "## The YYYY month batch (draft, for the user)":
   - what changed after the proposal;
   - method fixes;
   - the year in brief, by domain;
   - "Decisions for you" (numbered, each with a recommendation).
3. Update the world-state status line. Commit and push. **Stop for the user.**

**Phase 7: Approval** → **skill `year-approve`**:
- pages approved;
- `world approve`;
- by-election winners seated;
- indicators;
- registries;
- "State at 1 January YYYY+1";
- decisions;
- tests, commit, push.
Then the next year starts at phase 1.

## Working sessions at the budget, the Planning Board and the election (user, 2026-11-14)
> **Trial from 1959 (user, 2026-11-20):** `collab/pilot/1959-halt-format.md`. No builds during the year session (fixes only;
> new needs go to `collab/pilot/1959-builds-queue.md` for a separate build session); halts held inline in the main session
> with a halt card of numbered suggestions; parliament session openings are halts (user as Leader of the House). If the
> trial holds, fold it into this section.

The user takes part in these three as a member of the body, inline, in a session of their own. Phase 4 pauses for each.

| Stop | When the run halts | The user acts as | The session's draft to discuss |
|---|---|---|---|
| Budget | June, before the July budget, every year | Finance Minister / the Cabinet | the engine's draft budget: revenue by tax, spending heads, the ration subsidy, the Development Fund, borrowing, the deficit and reserve cover |
| Planning Board | when a plan is prepared (the Second Plan from August 1958) and at each mid-term review | a Board member | the draft plan: outlay, sector shares, the project list with costs, jobs and power, the waiting items (e.g. U7, Kayamkulam unit 2, Vizhinjam) |
| Election | the start of the campaign, about three months before polling | a campaign strategist / party leadership | standings by division and party, issues, movements, alliances, candidates |

**How a stop runs**
1. The steering run halts at the stop month (`autonomy.stop_at` in the steer). Archive nothing yet; the halted run is the record.
2. Start a separate session (`start_session`, initiation `user_asked`: the user asked for these sessions; context `fresh`) with a
   brief: the halted run's id, the draft (from the engine's draft output), the year proposal's decisions that bind it, the
   relevant engine assumptions, and the output format below. In the session the user adds, changes, agrees or disagrees inline;
   the session argues with figures from the run, and says when something breaks a constraint (the reserve rule, the
   Constitution, money the Fund does not have) or needs a real-world fact it must check.
3. The session ends by writing `collab/scratch/YYYY-<stop>-decisions.yaml` (budget: heads, tax rates, subsidy, borrowing; plan:
   outlay, shares, projects with start dates; election: events, alliances, candidates, each as a steering shock) and a summary
   for `state/decisions.md`. It edits nothing else.
4. Back in the main session: check the file, put it into the steer (`budget`, `plan` or `shocks` entries), record the
   decisions, and run `world resume YYYY`: it archives the halted run as `_archive_world-YYYY-steer-sYYYY-rN` and carries the
   World on from the halted month (A-RS-1), the same result as `world run YYYY` again on the same seed (A-PO-E4) at the cost of the months from the halt. Check the rerun's budget, plan or campaign matches the decisions, then go on to the next stop.
5. The election itself, when polling comes: counting by rounds (division by division, leads and results through the day), then
   the usual acceptance stop.

**Not built yet (do not use these stops until they are):**
- `autonomy.stop_at` is recorded but not acted on: the halt at a chosen month is a build.
- The government engine writes its own budget and plan; the steer's `set_param`/`force` directives are validated but not
  applied. The engines need user pins for budget heads, tax rates, plan shares and projects, and a draft readout before the
  halt. **Build in the 1958 cycle** (with the factory-expansion work), before the Second Plan's preparation in August 1958.
  *Built (T-0132, A-J3j):* a user-sized plan enters as a steer `plans` entry (period, adopt month, outlay, core/reserve, shares, review year); only its
  shares act, through the budget pull. Still to build: the plan's project list, reserve triggers, budget-head pins, spending against outlay.
- Election: campaign events already enter as politics shocks. Counting rounds and a constitution-scheduled election (the
  ten-year-test fault 2) are builds **before the 1961 election**.
Until then, the budget and plan are shaped only in the year proposal, and the election stop comes after the result.

## Things that went wrong before (check for them)
- Annual engine output never reached the year page (1950–53): phase 5 step 2 exists for this.
- A dead member named as a bill mover. By-elections ran outside the World and its winners were never seated (A-LG-D2).
- A real party head killed by the life table (A-J1i).
- A data gap that made the high ranges Malayalam-speaking (A-RG13). Check the regional data when a movement misbehaves.
- An India comparison against the wrong national-accounts series: use one series for every year.
- An indicator whose name did not match its content (`econ_growth_per_head` is total growth, A-EC-G1). Check what a
  number is before writing it in prose.
- A carried-over menu lost its effects after a World save and load, so Canada's 1952 Sengulam grant never reached the
  development engine, which then had Canada decline in 1953 (A-NG6). Check facts against draws.
- Writers' meta phrasing ("the run records", "the digest", "the user's decision") and one hidden-actor mention in the
  pages.

## Mechanics that cost time to rediscover (1956 cycle)
- **Getting past an accepted mid-year stop.** A non-autonomous steering run halts at the election (and at splits and other
  major draws). After the user accepts the result, add `accepted: "<run> rN: <result>"` to the steer's `elections."YYYY"`
  entry (A-PO-E4) and run `world resume YYYY` (A-RS-1: archives the halted run as `_archive_world-YYYY-steer-sYYYY-rN` and steps on
  from the halted month; every halt works this way: elections, `stop_at`, act builds, parliament sessions, sittings and marks). If resume
  refuses (the code or parameters changed since the halt, or a kickoff key changed), archive the run and `world run YYYY` again: the same
  seed reproduces the election and the run goes on to the next stop. Check the rerun's election table matches the accepted one.
- **Other major draws don't halt.** Read `proposals.json` at every stop, not only the halt line (a covert-funding exposure
  in September 1956 passed without a halt).
- **The draft steer must be autonomous** (`autonomy: {autonomous: true}`) for the kickoff and preview, or every seed halts
  at the election; set it back to false in the approved file.
- **New calendar entries** (`sim/calendar/recurring.yaml`, e.g. a storyline) need a `from:` year, or they appear in the
  1947–51 replay and break `test_canon_parity_B`.
- **Menu news effects** (`params/negotiations/YYYY.yaml`) need `approval` or `grievance`; salience alone fails validation.
  News targets accept community, class, division, language, seats, age, literate and kannada (A-RG20).
- **Builder worktrees** may be cut from an older main. Brief builders to branch from current main
  (`git checkout -b sn/T-NNNN main`), and expect line-ending churn in merges (`git diff -w --ignore-cr-at-eol` shows the real change).
- **The fact-checker has no write tools**: apply its table of corrections to the research file yourself and set
  `status: fact-checked`.
- **Steering runs are never overwritten**: archive the old folder before any rerun, or `world run` refuses.
- **January jumps that are by design** (1956 review): `ration_margin_lakh` resets to 0 each January (A-RT9b repricing);
  `rice_stock_months` rises each January (60,000 t import months, as 1955); `firms_spend_lakh` steps in January (the yearly
  investment decision, `decision_month: 1`); `rbk_cover_months` (G4); monthly `hh_poverty_pct` swings (publish the mean, G5).
- **The Acts count is `leg_acts`** (sum the months). `gov_acts_passed` is a stale column that is always 0.
- **Accounts revenue is gross**: `accounts.year` government revenue includes ration sales (about 3,700 lakh in 1956).
  Quote taxes and the food account's net, not the total.
- **By-elections need no script from 1956**: the actors engine mirrors a member's death (the month after) and holds the
  by-election 4 months later inside the World (A-NE-B1). A death late in the year is held by the next year's run. The
  government's seat count (`pw.gov`) does not drop for a vacancy; say "N of 159" on the pages.
- **`month_digest.py` takes the run name**, not a `runs/` path; digests land in `collab/scratch/YYYY-months/`.
- **Seat-level election votes are not saved** (2026-11-14): runs keep only the party totals (`reports/election-YYYY.md`) and
  the winners (`politics/state.json` `members`). To recover a seat table, replay the year into a scratch `KSIM_RUNS` folder (copy in the
  start world and whichever old runs it asks for) with `PoliticalWorld._apply_election` wrapped to dump `res["seats_table"]` (votes
  in `v_<party>`). Do not wrap `election.run`: the opinion polls call it too. 1956: `collab/scratch/election-viewer/seats_1956_votes.csv`.
  Saving the seat table in the run is part of the counting-rounds build.
- **Annual-rate indicators** (2026-11-14): `works_output_lakh` is the yearly rate published each month (`development.py`, x12), so
  take its mean or last value, never the sum (summing overstated the new works twelvefold, Rs 46.8 crore for Rs 3.9 crore). Check
  an indicator's code before summing it over a year.
