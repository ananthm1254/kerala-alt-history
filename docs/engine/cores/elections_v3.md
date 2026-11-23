# elections_v3 (`sim/kerala_sim/core_v3/elections_v3.py`)

**Switch:** "always on" in the code, but it runs only when a steering file has an `elections` entry ({year: {month, system, cutoff, mmp_rule, accepted}}). Without one nothing runs and the default path is unchanged. Its news input is `politics.news.on` (news_v3), which is separate.
**V3 numbers:** V3-74 (general elections in v3). **Design source:** the minimal faithful version of the legacy World politics engine's election block (`kerala_sim.world.engines.politics`, `step` election lines, `_campaign_election`, `_formation`, `_delimit_for_election`); the vote is the legacy `PoliticalWorld.run_election`.

## Purpose
Holds a general election in the v3 political world in a month set by the steer: it re-draws the constituency map for that year, runs the vote, applies the leader ouster after a defeat, and hands the new members to legislature_core to rebuild the House. It is the only way v3 politics changes its seats, apart from by-elections, which are not built.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `entries` | dict year -> `{month, system, cutoff, mmp_rule, accepted}` | The steer's elections, keyed by year (entries without a month are dropped). |
| `done` | set of years | Elections already held, so each runs once. |
| `results` | list of dicts | One record per election held (the same dict as `sim.m["election"]`). |
| `_camp_prev` | array or None | Last month's expected vote intention, for the late momentum inside a campaign window. |
| `_eng` | legacy politics engine or None | Set to None in `__init__`; no use found in the code read. |
| `hist["elections"]` | list | Every election record, in the state history. |
| `cal["Gsol"]` | (S,C,K) | The v3 living-standard tilt, taken out while the map moves and carried to the new seats (see below). |

## Model
- **Campaign momentum and decay**: ad hoc rule from the legacy campaign module (`kerala_sim.politics.campaign`). The campaign transient decays at rate 1/12 a month (`campaign.decay`); inside a campaign window the late momentum is the month-on-month change of each party's expected share (`campaign.momentum`).
- **Electoral system**: the constitution in force at the steer's cutoff (`resolve_system`, the World's constitution state at the cut). The records say first past the post for the 1961 canon (V3-74). A steer may set `system` directly.
- **Delimitation**: the Delimitation Commission's map for the election year, applied by the legacy engine's own `_delimit_for_election` (params `world_adapters.yaml politics.delimitations`, A-PO-R5). The rolls are rebuilt from v3's cohort population. Seat-to-seat weights for the tilt are `redelimit_weights` (shared taluks, else the division).
- **Vote**: `PoliticalWorld.run_election(year, rng, system, rule)`, a legacy kernel rule (see code: `kerala_sim.politics.PoliticalWorld.run_election`). The core does not re-model the vote shares; the draw uses the keyed stream `sim.rng("election")`.
- **Leader ouster**: after a defeat, `leaders.on_election` (rule J1, legacy).
- **Government formation**: `formation_at(label)`, the `politics.formation.*` levers read from `politics_formation.yaml` (A-PO-F1/F2). The records give `new_ministry` 1 from 1961-01 and honeymoon 0.55 (ASSUMPTIONS V3-74).

## How it works (each month; yearly steps marked)
1. **Each month, after sentiment** (`after_step`): `campaign.decay(pw, 1/12)`. If the label is inside a campaign window for an election in this or the next year, `pw.momentum = campaign.momentum(prev, now)` with `now = pw.intention()`, and `prev` is stored. Otherwise momentum is cleared.
2. **Election month only** (`maybe_run`, when `label == entries[year].month` and the year is not done):
   a. Set `pw.year = y + (mo - 1)/12`. Load the legacy engine at the cut (`load_poleng`).
   b. Resolve the system: `system = entry.system`, or if it is "constitution", `resolve_system(constitution, cutoff)`.
   c. Remove the v3 tilt from the grievance tensor: `G = clip(G - Gsol, 0, 1)`.
   d. Re-delimit: `_delimit_for_election(shim, tick, y)` on the v3 world. If the seat list changed, carry `Gsol` to the new seats with `redelimit_weights`.
   e. Local bodies' signals: `_lb_refresh(shim, tick)`.
   f. Put the tilt back: `G = clip(G + Gsol, 0.02, 0.98)`.
   g. Formation levers: `pw.formation = formation_at(label)`.
   h. Vote: `res = pw.run_election(y, rng("election"), system, rule = entry.mmp_rule)`; mark the year done.
   i. Ouster: `leaders.on_election(pw, seats_before, seats, y, rng)` if the party has leaders.
   j. Record: system, turnout, House size, seats and shares by party, government, seats before, delimitation texts, ousted leaders and the `accepted` flag, into `results`, `hist["elections"]` and `sim.m["election"]`.
3. **House**: in the same month, legislature_core's `_sync_house` rebuilds the House from the new members; with `ministry_rules` it also applies the change of ministry and the steer's cabinet appointments (V3-74).

Yearly steps: the election itself is the yearly event (once per entry year).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| politics_core | `pw` (members, seats, grievances `pw.G`, intention, history, gov, leaders) |
| steering file | `elections` entries |
| demography_core | `sim.demography.core.N` (cohort population for the rolls) |
| `cal["Gsol"]` | v3 living-standard tilt, carried across the re-delimitation |
| legacy constitution and delimitation params | `load_poleng(cut)` (cached at the cut: `core_v3_out/poleng_<cut>.pkl`) |
| levers | `politics.formation.*` (from `politics_formation.yaml`) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| politics_core | updated `pw` (new seats, members, gov, momentum), `pw.G` |
| legislature_core | new members, which rebuild the House (`_sync_house`) |
| state | `hist["elections"]`, `sim.m["election"]`, `cal["Gsol"]` (re-mapped seats) |
| No ledger posts. |

## Levers
None of its own. The levers it reads are in politics_core and politics_formation.yaml:
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| politics.formation.* (`new_ministry`, `honeymoon`, ...) | new_ministry 1 from 1961-01; honeymoon 0.55 | per lever | calibration | Government formation rules (A-PO-F1/F2) as read by `formation_at` |
| steer `elections` entry | per steering file | year -> month, system, cutoff, mmp_rule, accepted | n/a (steer input) | The only trigger for any election |

## Calibration and data
- The 1961 canon electoral system is first past the post (V3-74, from the constitution in force at the cut).
- The delimitation is the Delimitation Commission's 1951-census map (13 seats renamed, 14 reserved, V3-74), taken from the legacy delimitation params.
- Rolls: the v3 cohort population (demography_core), not the legacy roll file.
- Party shares and seats come from the legacy kernel's vote, not from data fitted here.

## Tests
- `sim/tests/test_core_v3_rerun.py`: no `elections` entry gives no `hist["elections"]` and no change to members (V3-74 default path). With the 1961 steer, the `elections.1961` directive is applied.
- `sim/tests/test_core_v3_news.py`: the election's seats are equal across two identical runs (`test_plain_run_is_deterministic_and_takes_expectations`), and the news on/off changes the vote shares, not the economy (`test_news_moves_the_vote_not_the_economy`).
- No test imports `elections_v3` by name (checked by grep of `sim/tests`); the coverage above is through the steer and the politics core.

## Known faults, held items and policy decisions
- **Held (V3-74, not built):** the campaign's news events (v3 politics has no news in this core), the halt (v3 never halts here; the user accepts at the steer), the MMP design proposal (no MMP before 1961 in canon), by-elections (A4/C20 items in V3-1962-PLAN section 2).
- **Not built, open (V3-74):** the actors' appointment rule (vacant portfolios stay vacant unless the steer names someone), `params/cabinet.yaml` appointments, January rolls. Class: engine gap.
- **Plan items (V3-1962-PLAN section 2):** A4 Senate renewal, C20 vacant portfolios and by-elections, January rolls. Not built.
- **Policy decision:** the electoral system and the 1961 steer's `elections` entry are steer inputs (canon), not engine choices.
