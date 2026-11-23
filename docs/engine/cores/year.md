# Year-cycle adapter (sim/kerala_sim/core_v3/year.py)

**Switch:** `year.halt.on` (1) for the halts; the adapter itself is a CLI, not a monthly core. **V3 numbers:** V3-264.
**Design source:** `collab/core-v3/V3-1962-PLAN.md` section 1. How to use it in a year: `docs/year-cycle/running-a-year.md`.

## Purpose
The year cycle's verbs on Core v3 (kickoff, propose, run, resume, check, approve, lookahead), with a run dir shaped like the World
engine's so the skills and tools keep working. It owns the start of each year, the halts, the snapshots and the approval.

## Model
- Ad hoc rules: the halt tests are thresholds on the month's figures and on changes in political state.
- Ensembles: N independent runs with keyed random streams (seeds 7000+i), summarised as 5th, 50th and 95th percentiles.

## State it keeps
| Where | What |
|---|---|
| `state.hist["steer_done"]` | ids of steer items already applied (so resume can reread the file) |
| `state.hist["year_first_month"]` | the run's first month (for a campaign halt that falls before January) |
| `_seen(sim)` in `state.hist` | the last month's bank capital, government, Prime Minister and constitutional bill stages, for change halts |
| run dir `state.json` | year, seed, path, the month reached, the last halt |

## How it works
1. **Start** (`start_sim`): for 1962, `build(cut="1961-12", **FLAGS)` (all political cores on) and `carry_open_bills` from the 1961 steer
   (D1); from 1963, `build(cut="v3:YYYY-1-12")`, the approved pickle.
2. **Steer** (`apply_steer`): `steer_v3.apply(sim, steer, path)` and record the rows in `inputs.yaml`.
3. **Advance** (`advance`): step a month; write `months.json` (`month_json`: indicators and ledger posts), `indicators.csv`
   (`indicators`, the World's column names that have a v3 owner); run `detect_halts`; on a halt write `halts/YYYY-MM.md` (`halt_card`)
   and `snapshots/YYYY-MM/sim.pkl` (`save_snapshot`) and stop; stop at `--stop-at`; in December save the snapshot.
4. **Halts** (`detect_halts`), after the month's step:
   - session: the month equals `year.halt.budget_month` (6) for `budget` in steer `parliament.halt_sessions` (default `[budget]`);
   - campaign: label = election month - `year.halt.campaign_lead` (2), or the run's first month if that is earlier;
   - hazard: sum of hazard deaths > `year.halt.hazard_deaths` (300);
   - failure: bank capital falls by more than `year.halt.fail_lakh` (Rs 100 lakh) in one month;
   - cover: the finance core's cover-rule halt (`m["halt"]`);
   - ministry: the governing parties or the Prime Minister change;
   - constitutional: a constitutional bill changes stage at third reading or later, or becomes an Act or is defeated;
   - any entry a core appends to `m["halts"]`.
5. **Resume** (`cmd_resume`): load the halt's pickle, reread the steer, apply new items only, advance.
6. **Check** (`cmd_check`): the month checks recorded by `Sim.step` (HH-3, I-4, BoP, I-6), bounds, unapplied steer items into `check.md`.
7. **Approve** (`cmd_approve`): refuse on errors in `check.md`; copy the December pickle to `runs/v3-approved/YYYY-12/sim.pkl`; write
   `approved.json` (run, year, seed, date) and the year's indicators.
8. **Kickoff and propose** (`ensemble`, `cmd_kickoff`, `cmd_propose`): an ensemble from the approved start (with the steer for propose),
   bands for GDP, real growth, CPI, cover, reserves, unemployment, poverty, approval, seats; propose also makes a plain run to June.

## Inputs
| From | What |
|---|---|
| `steer_v3` | the steer rows |
| `tick.build`, `cuts` | the start state |
| every core, through `sim.m` and `Sim.record` | the month's figures |
| `legislature.leg.house`, `.bills` | the ministry and bills for halts |

## Outputs
The run dir (`sim/runs/v3-YYYY-01_YYYY-12-steer-sS/`): `inputs.yaml`, `months.json`, `indicators.csv`, `summary.md`, `check.md`,
`reports/`, `halts/`, `state.json`, `snapshots/`. The approved dir `sim/runs/v3-approved/YYYY-12/`.

## Levers
| Lever | Default | Unit | Tier | Note |
|---|---|---|---|---|
| `year.halt.on` | 1 | switch | policy | halts on; lookahead runs with 0 |
| `year.halt.budget_month` | 6 | month | policy | the budget halt month (the July budget answered with the June card) |
| `year.halt.campaign_lead` | 2 | months | policy | GUESS: months before polling for the campaign halt |
| `year.halt.hazard_deaths` | 300 | persons | policy | GUESS: a hazard with more deaths halts |
| `year.halt.fail_lakh` | 100 | Rs lakh | policy | GUESS: a monthly fall in bank capital that halts |

## Calibration and data
None. The halt limits are guesses awaiting the user.

## Tests
`sim/tests/test_core_v3_year.py` (6): a run to a halt then a resume equals an uninterrupted run in December; approve then kickoff of the
next year loads; the halts fire; open bills carry.

## Known faults, held items and policy decisions
- Policy decision: the three halt limits (guesses).
- Bug (oddity): `cmd_kickoff` collects seats with `or True`, every year rather than only in election years.
- Held: the year-annual outputs missing from `months.json` (urban share, chained real growth, Gini, rice tonnes, teachers, beds, roads,
  remittances, current account): plan step 8.
- Held: the tools' v3 branches (`year_annual.py`, `order_paper.py`, `month_digest.py`, `year_status.py`) and the skills' command lines:
  plan step 8.
- Policy decision: the approved pickles are the only copy (not in git): a backup.
