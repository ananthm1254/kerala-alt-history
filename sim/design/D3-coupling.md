# D3. Coupling: phases, channels, events and handlers

Today engines are coupled in three ways:
1. **Direct reads** of each other's paths, ordered by the topological sort.
2. **A few lagged reads.**
3. **Hidden couplings inside legacy functions.** For example, `agriculture` computes the rain effect inside
   `economy_m.crop_outcome` instead of reading `climate`.

Most of the effects a reader would expect (strikes on output, epidemics on deaths, floods on capital) are simply
absent. This document gives every effect a declared path.

## 1. Contract v2 (extends `world/contract.py`, backward compatible)
```python
class BaseEngine:                       # existing attributes unchanged: key, cadence, calendar_keys, reads, writes, after
    phase: str = "social"               # one of PHASES (§2); engines.yaml may override
    handles: tuple[str, ...] = ()       # event kinds this engine has impact handlers for (taxonomy in §4)
    posts: tuple[str, ...] = ()         # ledger flow kinds it may post (D2 §2); posting anything else raises
    params: tuple[str, ...] = ()        # rules-as-code param prefixes it reads (D5 §2)
    iterate: bool = False               # True: takes part in its phase's fixed-point block (§5)

    def handle(self, world, tick, event, rng) -> Result: ...      # impact handler; default raises
    def solve(self, world, tick, it: int) -> float: ...           # one Gauss-Seidel pass; returns max relative change
```
- `Result` gains one field, `posts: list[dict]`, so an engine's ledger posts are returned and applied by the runner,
  which checks them against `posts`.
- Events keep their current dict shape, with the new fields of §4. Old engines that never set the new attributes
  run as before.

## 2. The month: eight phases
The runner orders engines first by phase, then topologically inside the phase (reads, `after`). A read across phases
in the backward direction must be lagged (`~`). The runner refuses an unlagged backward read.

| # | Phase | Engines (target) | What happens |
|---|---|---|---|
| 1 | `exo` | canon, drivers, climate, festivals, calendar feed | the outside world and the weather for the month |
| 2 | `decide` | government, parties, unions/employers (demands), firms (investment), households (choices), foreign, negotiations, effects, crown | agents decide on last month's state (all their reads are lagged or `exo`) |
| 3 | `physical` | agriculture, plantations, fisheries, power/water, health, disasters, demography, migration (flows) | nature, bodies and movement |
| 4 | `market` | econ_m, labour, prices, money and banking, trade, commodities | the fixed-point block (§5) |
| 5 | `public` | fiscal, development, legislature, justice, econ (annual plan/close in their months) | money moved by the state; laws |
| 6 | `social` | hazards, public order, community, society/education, media, culture, sport, people, flows | draws from this month's state; social outcomes |
| 7 | `opinion` | politics (sentiment, movements, approval, elections) | the public reacts to everything above |
| 8 | `close` | ledger, census, salience/narrative, indicators, check | accounts, tables and the month's story |

**Parity during the build (gate for task A-3).**
- Each existing engine gets a phase such that the resulting order equals today's order (`python -m
  kerala_sim.world list`).
- Where today's order and the target phase disagree, the engine keeps its old position through an `after` hint
  until its phase-B rebuild.
- An example of such a disagreement: the legacy `econ` reads `development.ledger` unlagged, so it stays in
  `public` rather than becoming `econ.plan` in `decide`.

## 3. Channels
- **What a channel is.** It is a state path registered in `sim/params/schema.yaml` (D1 §5) with `dims`, `unit`,
  `owner` and `lag`. "Channel" is the name for the paths that other engines read: the public interface of an engine.
- **How reads are declared.** An engine declares its reads exactly as now. The runner checks each read against the
  schema: the path must exist, and the unit must be what the reader declared in `reads_units` (optional, recommended).
- **The interaction matrix** (`D4`) is the list of channels and events with their consumers. A channel nobody reads,
  and a read that has no matrix row, are both reported by `world check --coupling`.

## 4. Events
### 4.1 The record
```yaml
id: ev-1952-07-0013              # unique in the run
kind: strike                     # taxonomy key (4.2)
date: {y: 1952, m: 7, day: 14}
source: labour                   # emitting engine
place: {taluks: [5601, 5603], division: travancore}
sector: coconut_coir             # econ sector, optional
groups: {class: [worker], community: [avarna, dalit]}
size: {persons: 18000, days: 21}     # kind-specific keys, units in the taxonomy
actors: [org:coir-workers-union, person:...]   # K8 / entity ids; cast by `people` if empty and the kind needs actors
cause: [ev-1952-06-0040, "channel:prices.cpi_q1"]   # what drove it (event ids or channel refs)
p: 0.083                         # probability when drawn
importance: medium               # minor | notable | major | critical (D6 §4)
salience: 0.0                    # filled in `close` (4.4)
section: economy                 # month-file section
marker: "S"                      # S | R | ◇ | ◆, with run_id added on write
text: ""                         # filled by the narrative templates (D3 §6)
```

### 4.2 Taxonomy (`sim/params/events.yaml`)
The file lists the kinds, each with its required size keys, its default section, its default importance and its
handlers. First version (about 45 kinds; new kinds are data):

| Group | Kinds |
|---|---|
| Economy | strike, lockout, wage_settlement, firm_founded, firm_failed, plant_opened, bank_run, bank_failed, price_spike, shortage, load_shedding, project_milestone, project_delayed |
| Nature | flood, landslide, cyclone, drought, crop_failure, epidemic_outbreak, epidemic_end, tsunami |
| Order | protest, hartal, riot, police_firing, insurgent_attack, arrests |
| State | policy_adopted, bill_introduced, act_passed, ordinance, budget, ministry_fell, ministry_formed, election, by_election, court_ruling, crown_crisis |
| Parties | party_split, party_founded, merger, movement_emerged, movement_ended, scandal |
| Foreign | treaty, membership, incident, visit, relations_shift, aid_agreement |
| Society | institution_founded, exam_results, conversion_wave, church_dispute, temple_dispute, reservation_change |
| People | notable_death, appointment, honour, retirement |
| Culture | film_released, award, record, tournament_result, match |

### 4.3 Dispatch and impact handlers
- **The dispatch rule.** An event emitted in phase p reaches the handlers in phases later than p **the same
  month**. It reaches handlers in phase p or earlier **the next month**, from a queue. The rule is deterministic, so
  the same seed gives the same run.
- **Handlers.**
  - Code lives in the engine (`handle`).
  - Sizes live in `sim/params/impacts/<engine>.yaml`, keyed by event kind, as formulas over the payload with named
    parameters and sources.
  - The present `politics_news.yaml` (A-PO-N2) becomes `impacts/politics.yaml`.
- **Example rows (target):**

| Event | Handler | Effect |
|---|---|---|
| strike | `econ_m` | `labour_days[o, n] −= persons × days / (employment[o, n] × 25)` |
| strike | `labour` | settlement drawn at the end; wage change |
| strike | `politics` | news on wages for workers, size by persons |
| strike | `legislature` | adjournment-motion pressure |
| epidemic_outbreak | `demography` | deaths by age from the SEIR result |
| epidemic_outbreak | `econ_m` | sick days |
| epidemic_outbreak | `fiscal` | emergency spending |
| epidemic_outbreak | `politics` | news |
| flood | `agriculture` | crop-stage losses by taluk |
| flood | `econ` | `capital.K −= damage` |
| flood | `power` | inflow |
| flood | `demography` | deaths |
| flood | `fiscal` | relief transfers |
| flood | `politics` | news |
| riot | `public_order` | arrests, police deployment |
| riot | `community` | tension stock |
| riot | `firms` | investment hurdle +x for 12 months |
| riot | `politics` | grievance |
| act_passed | `government` | the policy enters into force (D5) |
| act_passed | `politics` | policy effects (existing `politics_policies.yaml`) |
| act_passed | params tree | dated values set |

### 4.4 Salience
Computed in `close`:

`salience = w_kind × log(1 + size / size_ref_kind) × novelty × reach × prominence`

| Factor | Definition |
|---|---|
| novelty | `1 / (1 + n_same_kind_last_12_months)` |
| reach | the media channel (newspaper circulation and radio share; later TV) |
| prominence | the highest prominence of the actors (office, fame) |

The month writer uses the top events per section above a floor. Draws that did not fire are listed in "Draws and
decisions" as now.

## 5. Fixed-point blocks
Some quantities depend on each other inside the same month, so they cannot be ordered:
- prices depend on wages and demand;
- demand depends on incomes;
- incomes depend on prices.

These engines set `iterate: True` and implement `solve`.
- **The loop.** The runner repeats one Gauss–Seidel sweep over the phase's iterating engines until the largest
  relative change is below 1e-6, or 12 sweeps, with damping 0.5 after the third sweep.
- **Non-convergence** is logged (`draws` kind `nonconvergence`) and shows in `world check`; it never halts.
- **No randomness** is used inside `solve`. Draws happen in `step` before the block.

This is the standard multi-rate co-simulation pattern (a Gauss–Seidel master over coupled models, as in FMI
masters).

## 6. Narrative templates
Each event kind has templates in `sim/params/narrative/<kind>.yaml`:
- a line with slots;
- the marker;
- the link targets (`[[Page]]` from the entity ids).

`close` fills `text` for events above the salience floor. Writers edit the month files from these lines rather than
composing from tables.

## 7. Random streams
- Unchanged keyed streams (`seed, year, crc32(key)`).
- Handlers draw from a separate stream, `<engine>:handle`.
- Agents in `decide` draw from `<engine>:decide`.
- Adding a handler or an agent therefore never shifts an engine's existing draws. This is tested in A-3 by
  re-running the approved 1951 World with the new runner and checking every draw is identical.

## 8. What changes in existing engines (phase B work, listed here for the matrix)
| Engine | From | To |
|---|---|---|
| `agriculture` | rain inside `economy_m` | reads `climate.month` channel, handles flood and drought |
| `hazards` | emits events with outcomes, few consumers | the same, plus handlers in demography, econ_m, power, fiscal, public_order; the dated `facts` become params set by acts and decisions (D5 §2) |
| `politics` | reads `effects.news`, `~hazards.outcomes` | handles events by kind (impacts/politics.yaml); reads channels for economy (monthly, not E1's annual feed) |
| `legislature` | agenda from shocks | agenda from `bill_introduced` events emitted by `government` (D5) |
| `effects` | applies K7 effect kinds | stays; its `ledger` effects become posts, its `fact` effects become params |
