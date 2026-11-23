# Running a year on Core v3 (from 1962)

This is the step-by-step for one year of the simulation on Core v3. The judgement steps are in the skills (`.claude/skills/` in the main
checkout): `simulate` orchestrates `year-research`, `year-proposal`, `run-review`, `year-annual`, `year-approve` and `bill-paper`.
The builds between years are skill `year-builds`. This page gives the v3 commands for each phase, and what each produces and reads.

> **State at 2026-11-23.** The year adapter (`kerala_sim.core_v3.year`, V3-264) is built and tested. The skills' command lines still
> name the World engine (`-m kerala_sim.world ...`); use the v3 commands on this page in their place until plan step 8 updates the skills
> (`collab/core-v3/V3-1962-PLAN.md` section 3). Before 1962 runs, the plan's open builds are: the rice cycle at a December cut (V3-265,
> work in progress), the Food Security Corporation (A7, canon from 1 April 1962), A3, plan steps 4-8, and the growth faults G1-G7
> (`docs/engine/faults.md`).

## 0. Setup
- Worktree `C:\Users\anant\kerala-oc\core-v3`, branch `exp/core-v3`. All commands run from its `sim/` folder:
  ```
  cd /c/Users/anant/kerala-oc/core-v3/sim
  PY=/c/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe
  PYTHONPATH=. $PY -m kerala_sim.core_v3.year <verb> ...
  ```
- The steer files are read from the **main checkout**: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\sim\steer\YYYY.yaml`
  (`steer_v3.STEER_DIR`, read only). Canon, the timeline, the wiki and `state/` are in the main checkout too.
- Where a year stands: `python tools/year_status.py YYYY` (main checkout).
- Usage: check the 5-hour and weekly limits between phases. Above 95% of the 5-hour window, commit, set a wake-up and pause. Spawns are
  capped (CLAUDE.md "Subagents").

## 1. The verbs
| Verb | Command | Output |
|---|---|---|
| kickoff | `year kickoff YYYY [--seeds 20]` | `runs/v3-kickoff-YYYY-sYYYY/` with `ensemble.json` and `summary.md`: bands (5th-95th) from an ensemble with shocks on (seeds 7000+i), no steer, from the approved state of YYYY-1 |
| propose | `year propose YYYY [--seeds 20]` | a plain run with the draft steer to June (`runs/v3-propose-YYYY-run/`, the budget preview) and an ensemble with the steer to December (`runs/v3-propose-YYYY-sYYYY/`) |
| run | `year run YYYY [--stop-at YYYY-MM] [--seed S] [--path approved] [--force]` | the steering run `runs/v3-YYYY-01_YYYY-12-steer-sS/`: applies the steer, steps month by month, stops at the first halt or `--stop-at`; `--force` replaces an existing run dir |
| resume | `year resume RUN [--stop-at YYYY-MM]` | reloads the halt month's pickle, rereads the steer (with the halt's answers added), applies the new items, runs to the next halt |
| lookahead | `year lookahead YYYY --to YYYY-MM [--seed S]` | a plain run without halts, for the proposal or a card (one possible future, not canon) |
| check | `year check RUN` | `RUN/check.md`: ledger checks (HH-3, I-4, BoP, I-6), bounds (no negative stocks, shares in [0, 1]), unapplied steer items |
| approve | `year approve RUN` | refuses if `check.md` has errors; copies the December pickle to `runs/v3-approved/YYYY-12/sim.pkl`, appends the indicators, writes `approved.json` |

`RUN` is a run dir name under `sim/runs/` or a path. The first year (1962) starts from the approved World December 1961 (the default cut)
and carries the 1961 steer's open pinned bills (D1: the Land Reforms Bill). Every later year starts from `v3:YYYY-12`, the approved
pickle; open bills carry inside the pickle.

### The run dir
`inputs.yaml` (the start, seed, path, steer items applied), `months.json` (per month: indicators and ledger posts, in the World's keys
where v3 has the figure), `indicators.csv`, `summary.md`, `check.md`, `reports/`, `halts/YYYY-MM.md` (halt cards), `state.json` (where
the run stands) and `snapshots/YYYY-MM/sim.pkl` (the whole `Sim` at each halt and in December). Run dirs are not committed
(`.gitignore: sim/runs/v3-[!a]*/`). The approved pickles (`sim/runs/v3-approved/*/sim.pkl`, about 11 MB a year) are not committed
either and are the only copy: back them up (an open decision for the user).

## 2. The cycle, phase by phase
**Phase 0. Builds done.** `collab/BUILDS-BEFORE-YYYY.md` worked (skill `year-builds`), YYYY-1 approved (`runs/v3-approved/YYYY-1-12/approved.json`
exists), the v3 tests pass:
```
PYTHONPATH=. $PY -m pytest -q -n 12 tests -k core_v3 -p no:cacheprovider
```

**Phase 1. Kickoff.**
1. Draft `sim/steer/YYYY.yaml` (main checkout) from last year's: `status: draft`, no `parliament` halts yet.
2. `year kickoff YYYY --seeds 20` for the bands.
3. Skill `year-research` writes `research/real/YYYY.md` (real world, India, Ceylon, real Kerala) and the correlation table.

**Phase 2. Proposal.** `year propose YYYY` (budget preview and ensemble with the draft steer), and `year lookahead` for any month the
proposal needs. Skill `year-proposal` writes part 1 of `timeline/YYYY/_year.md`. Commit. **Stop for the user.**

**Phase 3. After the proposal.** Record the decisions (`state/decisions.md`), set the steer `status: approved` and add the halts:
`parliament: {halt_sessions: [budget]}` (no spring or winter session halts from 1962) and any `elections` entry.

**Phase 4. The run with halts.**
1. `year run YYYY` runs from January and stops at the first halt.
2. Turn `RUN/halts/YYYY-MM.md` into the halt card for the user (section 3). The user acts for or above the body in question.
3. Write the answers into the steer file (section 4), into `state/decisions.md` and into the year's halts file.
4. `year resume RUN`. Check on resume that each answer took (the lever's value, the bill's stage).
5. Repeat until December. Commit after each halt. Then run `year check RUN`, and skill `run-review` (anomalies triaged into a fix and
   rerun from January, a builds-file item, a canon choice for the user, or acceptance with page wording).

**Phase 5. The year page.** Skill `year-annual` fills the annual engines and the comparison with India and Ceylon from `RUN/months.json`
and `indicators.csv`. Then the dated "## Chronology" in `_year.md` (no month pages from 1960).

**Phase 6. Wiki and the batch.** Wiki pages for new Acts with effects, institutions, elections, plans; the batch section in `_year.md`
with numbered decisions. Commit. **Stop for the user.**

**Phase 7. Approval.** `year approve RUN`, then skill `year-approve` (pages approved, indicators, registries, storylines, State at
1 January, decisions, Act papers via `bill-paper`, commit). The builds file for YYYY+1 is final; the build session comes next.

## 3. Halts
The run stops after the month in which any of these fires (`year.detect_halts`):

| Halt | Fires when | Lever or steer |
|---|---|---|
| budget | the budget month (June): the July budget, the Annual Plan tranche and the budget session's order paper | steer `parliament.halt_sessions` (default `[budget]`); `year.halt.budget_month` 6 |
| campaign | `year.halt.campaign_lead` months before an election in the steer's `elections` | `year.halt.campaign_lead` 2 (a guess) |
| hazard | a flood, landslide or cyclone with deaths above the limit | `year.halt.hazard_deaths` 300 (a guess) |
| failure | bank capital falls by more than the limit in one month | `year.halt.fail_lakh` 100 (a guess) |
| cover | the cover rule's devaluation halt (finance) | the cover rule's levers |
| ministry | the governing parties or the Prime Minister change | none |
| constitutional | a constitutional bill reaches a vote | none |
| core halts | any core that appends to `sim.m["halts"]` (from A7: the Food Security Corporation's debt ceiling) | that core's levers |

`year.halt.on` 0 turns halts off (lookahead uses this). The halt lever values are guesses awaiting the user.

The card (skill `simulate`, "The halt card"): since the last halt (the months in brief, approval, prices, poverty, unemployment, cover,
rice stocks, anything outside the kickoff band); the agenda (order paper, draft budget, Plan tranche); new proposals grounded in the data;
bill contents for every impactful bill; numbered suggestions with figures and a recommendation each, ending "Recommended: 1 (a), 2 (a) ...";
and what is not possible without a build. Give each lever's value in force and the proposed one.

## 4. The steer file and how an answer reaches v3
`steer_v3.apply` reads the steer and reports each item as applied, mapped (approximately, with how), dropped (by the path) or not
supported (why); the report is in `RUN/inputs.yaml`. Each item is applied once (ids kept in `state.hist["steer_done"]`), so resume can
reread the whole file.

| Steer item | v3 handling |
|---|---|
| `directives: - {id, set_param: <lever>, value, from: YYYY-MM}` | applied: `levers.set` from that month (the lever must be in `core_v3.yaml`, else "not supported") |
| `directives: - {id, forbid: <measure>, until}` | applied by the government core (the agent's menu omits it) |
| the ration directives (`food.ration.reprice_months`, `subsidy_mode`, `subsidy_rs`) | mapped: only cost recovery (mode 1 at Rs 0) maps, to `ration.cost_recovery` 1 |
| `shocks: - {id, type: pinned_bill, introduce, pass_by, effects}` | applied by the legislature core; effects that set levers v3 has act from assent; others are listed as held |
| `shocks: - {id, type: event, label, months, event}` | applied: an opinion event in the politics core |
| `cabinet: - {id, from, portfolio, name}` | applied if the member sits for a governing party |
| `elections: {YYYY: {month, system, cutoff}}` | applied: the politics core holds the election in that month |
| `parliament.sessions`, `parliament.role`, `autonomy.stop_at` | sessions sit on the kernel's calendar; the role has no v3 effect (the cards are the user's); stops are replaced by the halts above |
| budget pins, catalogue `force` items, credits and other keys | not supported unless mapped in `steer_v3.BUDGETS` or a lever; the halt card should put them as `set_param` on a v3 lever |

Rules that save reruns:
- A `set_param` cannot predate the halt month. Use `from` at or after it.
- Find the lever first: `python tools/lever_index.py` or grep `sim/policy/params/core_v3.yaml`; see `docs/year-cycle/levers.md`.
- Check the law in force before proposing a bill (the acts register, the timeline, the lever's dated changes).

## 5. Faults during a year
Only breaking faults are fixed mid-year: a crash, an `InvariantError`, a halt that cannot be resumed. A fix means a rerun from January on
the same seed; the earlier halts' answers are in the steer, so check each outcome held. Every other fault, missing feature or wrong
number goes to `collab/BUILDS-BEFORE-<next year>.md`, classed as a bug, an engine fault or a policy decision (name the lever), and is
built between years. Do not change outputs to fit; change a logged lever or assumption.

## 6. Between years
Skill `year-builds` works the builds file: for each item a short design if needed, the build under the v3 rules
(`docs/engine/overview.md` section 6), levers, a V3-n entry, a test, then the full v3 suite and a short backtest. Commit on `exp/core-v3`.
