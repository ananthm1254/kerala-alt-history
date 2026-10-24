# D6. Steering: one file a year, four commands

**Today**, a year costs six to seven hand-written scripts:
- `periods/y1951.py`, `_run`, `_fund_path`, `_industry_options`, `_approve`, `_narr`, `_write`;
- settings spread over `world_adapters.yaml`, `world_modes.yaml`, `canon_runs.yaml`, `policy_ledger.yaml`,
  `negotiations/<year>.yaml` and `hazards.yaml` facts.

**Target**: one steering file per year plus generic commands. No Python is written per year.

## 1. `sim/steer/<year>.yaml`
```yaml
year: 1952
status: draft            # draft | proposed | approved
seeds: {canon: 1952, ensemble: 30}
start_from: world-1951-03_1951-12-month-1951-s1951/world_approved     # the approved World it continues
autonomy: {stop_at: critical, list_from: notable}     # §6
elections:                                             # replaces world_adapters.yaml `elections`
  "1956": {month: "1956-02", system: constitution}
directives:                                            # the user's steering; each is canon once the year is approved
  - {id: S52-1, force: health.malabar_medical_college, month: 1952-06, reason: "approved 1951 order (C1)"}
  - {id: S52-2, forbid: money.float_rupee, until: 1966-01, reason: "user: hold the basket rule"}
  - {id: S52-3, bias: industry.titanium_jv, logit: 1.0, reason: "user proposal U-4"}
  - {id: S52-4, pin: k7.mahe_talks, outcome: "a treaty of cession signed within the year"}
  - {id: S52-5, set_param: fiscal.rule.deficit_gdp, value: 0.02, from: 1952-08}
shocks:                                                # alternate events with a cause (sim/shocks format)
  - {id: SH52-1, kind: alternate, engine: hazards, event: cyclone, month: 1952-11, cause: "...", status: proposed}
proposals:                                             # the user's own ideas (roadmap), turned into catalogue use
  - {id: U-4, text: "A titanium joint venture with a foreign partner", catalogue: industry.titanium_jv, mode: bias}
decisions: {}                                          # filled by `world approve`: fork id -> chosen option
```

**What the file replaces:**

| Old setting or script | Where it goes |
|---|---|
| `world_adapters.yaml` politics elections and autonomous | `elections`, `autonomy` |
| `policy_ledger.yaml` rows | the agent's budget (D5 §5); a user override is a `set_param` or `force` |
| `negotiations/<year>.yaml` | menu templates (written once) + computed weights; `pin` for a user's choice |
| `hazards.yaml` dated facts | params set by events and directives |
| `periods/y<year>*.py` | `world kickoff / propose / run / approve / write` |
| kickoff-only adjustments (A-51q) | `start_from` + the generic loader |

## 2. Commands (`python -m kerala_sim.world …`)
| Command | Does | Writes |
|---|---|---|
| `kickoff 1952 [--mc 30]` | Loads `start_from`, runs the year (or to `--end`) for each ensemble seed in parallel processes, collects distributions of every indicator, decision, draw and event | `runs/kickoff-1952-s1952/` (`ensemble.parquet`, `decisions.json`, `alarms.json`) |
| `propose 1952` | Builds the year proposal from the kickoff (§3) into `timeline/1952/_year.md` and sets `status: proposed` | `_year.md` "Year proposal" section |
| `run 1952` | The canon seed, month by month, with the approved steering; halts at forks above `stop_at` that the steering does not settle | `runs/world-1952-s1952/` with monthly snapshots |
| `approve 1952` | Applies the user's fork answers through each engine's `apply_decision`, freezes `world_approved/`, sets modes to import for the year, appends `canon_runs.yaml`, updates registries and `state/indicators.csv` | `world_approved/`, registries |
| `rollback 1952-07 --with S52-6` | Restarts from the June snapshot with an added directive (§7) | a new run id |
| `write 1952` | Month drafts from events and templates (D3 §6) for the writer to edit | `timeline/1952/MM.md` drafts |
| `check <run>` | Invariants, coupling, registry rules, plausibility (`world check` v1) | `check.md` |

The existing `rerun` and `diff` stay.

## 3. The generated year proposal
`propose` writes these sections, in order. Every number cites the kickoff run.

1. **The year in the ensemble.** Bands (10th, 50th, 90th percentile) for about 25 headline indicators:
   population, births, deaths, IMR, GDP, CPI, rice imports, budget balance, reserves, unemployment, approval, seats
   if an election falls in the year, strikes, deaths in disorders.
2. **Forks** (§4). For each: the question, the options with their probabilities across seeds, who in the World
   chose and why (the score terms that mattered most, D5 §4), the knock-on differences between branches (the
   indicators whose medians differ most between branches), and Claude's recommendation.
3. **Scheduled events.** The calendar's S, D and L items, and the real events with their fate (MONTHLY.md §3).
4. **Arc progress.** Each long-range arc's soft targets (D5 §8) against the ensemble, with the inputs that could
   steer a drifting arc.
5. **Alarms.** Indicators outside plausibility envelopes (§5), invariant warnings, non-convergence counts.
6. **New assumptions and catalogue entries** made since the last approval.

Claude reviews the generated proposal, researches anything the forks need (agy `research` tasks), adds the
recommendation and prose, and hands it to the user.

## 4. Importance and forks
| Level | Examples | In a run |
|---|---|---|
| minor | a routine Act, a small strike, a league match | applied; in the draws list |
| notable | a firm founded, a by-election, an epidemic with < 100 deaths | applied; listed in the proposal for information |
| major | a major Act, a budget's tax change, a treaty, a large riot, a party split, a K7 canon outcome | applied in an autonomous span and listed for after-the-fact approval; a **fork** in the proposal when D5 §9's tests hold |
| critical | constitutional change, the Crown's reserve powers, a ministry's fall, a currency regime change, an election result, the use of force | **halts** the run unless the steering file already settles it |

- **Where importance is set.** Each event kind and catalogue entry carries a default (`events.yaml`, catalogue
  `importance`). A size rule can raise it, for example a riot with more than 10 deaths is major.
- **Fork detection** runs in `propose`, over the ensemble. It finds:
  - decisions with dispersed outcomes (D5 §9);
  - low-probability high-importance draws that fired in the canon seed;
  - outcomes that contradict a long-range direction.

## 5. Plausibility envelopes
- `sim/params/envelopes.yaml` sets, for each headline indicator, a band by decade. It is built from comparable
  real paths: real Kerala, Sri Lanka, Malaysia, Mauritius, Tamil Nadu, India. Examples: CBR, IMR, inflation, growth,
  tax/GDP, strikes per 100,000 workers, deaths in riots per million.
- An indicator outside its band is an **alarm** in the proposal, with the logged inputs that drive it. Bands never
  clip outputs.

## 6. Autonomy (decision Q5)
After the decision layer passes its gate (phase C), a span can run in one go: `world run 1952-1960 --autonomy`.

- **It stops** only at `critical` items the steering does not settle. Elections run, and their results are listed
  for approval.
- **Major outcomes** are taken as drawn and listed in a span report. The user then approves the batch, or rejects
  items. A rejected item is resolved by rollback (§7) with a `pin` or `forbid` directive.
- Each year of the span still gets its proposal sections 1, 4 and 5 for the record, written after the fact.

## 7. Rollback and re-run
- **Snapshots.** Monthly World snapshots (D1 §6) let the user change one outcome without redoing a year by hand.
- **How a rollback works.**
  1. `rollback 1953-04 --with S53-2` loads the snapshot at the end of March.
  2. It adds the directive (a `pin` of the outcome the user wants, or a `forbid`).
  3. It re-runs with the same seed.
- **What changes.** Keyed streams keep every other engine's draws the same until the changed outcome's effects
  reach them. The report lists the diff (`world diff`).
- **Canon.** A rejected outcome never reaches canon. The approved run is the re-run.

## 8. The yearly cycle for Claude and the user (target)
1. **Claude:**
   1. writes `steer/<year>.yaml` (start, elections, carried directives);
   2. sends the real-world research for the year to agy (`research/real/YYYY.md`, as now);
   3. runs `kickoff` and `propose`, checks alarms and forks, and adds recommendations.
2. **The user:** answers the forks, adds directives or proposals.
3. **Claude:**
   1. `run`, `write`, edit the prose with the `writer` agent;
   2. `/audit` and `/factcheck`;
   3. `approve` after the user's batch approval;
   4. commit.

**Per-year hand inputs that remain:** directives, the research file and the prose. No weights, ledger rows,
hazard facts or scripts.
