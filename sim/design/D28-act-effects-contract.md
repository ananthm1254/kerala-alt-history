# D28. The act effects contract (packet P1 of D27)

*Status: **approved 2026-11-18**. The user told me to "start the P1 design and then implement taking the recommended options", so
P1-U1 to P1-U6 are taken as recommended (`state/decisions.md`). This note covers the core change of D27 section 2: an act is never "just
paper". Built the same day (section 10).*

## 1. What exists (checked 2026-11-18)
- **The catalogue** (`policy/catalogue/*.yaml`) has 160 entries, not counting families:
  - 57 acts, 26 institutions, 23 executive measures, 23 treaty initiatives, 17 programmes, 14 money measures;
  - by origin: 72 canon, 54 transplants, 17 analogues (backtests only), 10 user, 7 mirrors.
- **Most entries have no effect, or one nothing reads.**
  - **97 entries have no `instrument` at all.** When one is chosen, nothing in the World changes except the politics shift and
    the catalogue `shift`.
  - **Of the 63 entries that do have one, about 35 set only parameters that no engine reads.** All of `land.*`, `food.levy.*`,
    `fund.dev.*`, `labour.plantations.*`, `labour.agri.*`, `money.sfc.*`, `border.*` and `commodity.*`, and `health.public_beds.target`,
    are declared and set but never read.
  - The readers that do exist: the `tax.*` heads (government's tax rows), `food.ration.*` (agriculture, politics), `covert.law.*`
    (politics), `labour.min_wage.*` (labour), `payroll.*`, `fiscal.*`, `health.<programme>.<division>`, `adapter.politics.*`, and the
    overlaid prefixes `education`, `research`, `prod` and `links`.
- **How an enactment works today.**
  - The government agent picks an entry. An act goes to the Legislature as a bill (`bill_introduced`); the other kinds are
    adopted after a lead time (`policy_adopted`).
  - On assent the Legislature posts `act_passed`.
  - The params engine applies the `instrument` the next month, and politics applies the shift.
  - **Costs in the catalogue never reach the budget.** `cost.annual_lakh` is only a term in the agent's score.
- **The approved 1958 World has 93 entries in force.** They include about 25 transplants and user entries the agent adopted in
  1952-58 that changed nothing: the panchayat and municipal codes, the state road transport corporation, the co-operative code, homestead
  protection, the stay of evictions and others (P1-U2).
- **Halts.** A run can halt in three ways: an engine sets `world.halt` (government forks, the debt ceiling, the western quota), the
  steering file's `autonomy.stop_at`, or an election. A halted run is archived and rerun with the same seed once the user has decided
  (A-PO-E4). An autonomous run (`autonomy.autonomous`) does not halt for user decisions.

## 2. The contract
Every entry that can still be enacted carries **effects**, checked when the catalogue loads and carried out on the dates they come into
force. The Legislature records the effects of each act, and the run publishes them, so a page can list what each act did.

```yaml
- id: land.agrarian_relations_act_1960
  ...
  commence: {months_after: 0}          # default: the month the enactment is handled; or {date: "YYYY-MM"}
  effects:
    - {type: set_param, param: land.ceiling.cap_acres, value: 25}                       # value, or delta (+ relative)
    - {type: switch, link: land.links.hh_class}                                          # live from the effect's date
    - {type: institution, name: "Land Tribunals", head: "Land Tribunals (act)", setup_lakh: 0, annual_lakh: 262, posts: {revenue_judicial: 400}}
    - {type: programme, name: "Rural electrification", head: "...", annual_lakh: 50, build_up_years: 5,
       drives: {param: links.x.share, to: 0.4}}                                          # optional: a read lever ramped over the build-up
    - {type: build, id: B-land-ceiling}                                                  # behaviour no engine has yet
  # any effect may carry its own `at: {months_after: n}` or `at: "YYYY-MM"` (a ceiling two years after the act, rules a year later)
```

| Effect | What it does | Checked at load |
|---|---|---|
| `set_param` | a dated change to a lever, by `act:<id>` (or `policy:<id>`) | the lever exists (or is in `new_params`) **and some engine reads it** (section 3) |
| `switch` | sets `<link>.live_from` to the effect's year from the effect's month, so the link acts from that month | the switch is a lever |
| `institution` | a named body: a budget head (setup in its first year, then annual), recorded posts, an entry in `acts.institutions` (actors and the wiki read it) | head and costs |
| `programme` | a costed scheme: spending that builds up over `build_up_years`; optionally `drives` a read lever from its value to `to` over the same years, in yearly steps | as institution, plus the driven lever is read |
| `build` | a **build request**: the act needs behaviour no engine has (section 4) | the id is in `policy/builds.yaml` |

Old `instrument` lists still work. The loader turns each item into a `set_param` effect, and the params engine keeps applying them as it
does now, so approved runs replay exactly. A `set_param` written as an effect goes through the new `acts` engine on its commencement
date.

**Which entries must carry effects.** From `acts.contract_from` (a lever, **1959-01**), an entry of any kind except an analogue (or a
decoy) must have at least one effect that does something in its own right. That means a read `set_param`, a `switch`, an `institution`,
a `programme` or a `build`. A treaty initiative with a `negotiation` passes: its outcomes carry effects through the K7 effects engine.

Canon entries adopted before the contract are history, and so are entries the approved World already has in force; neither needs
effects. **`catalogue check` fails on any other entry without effects**, and the government agent cannot introduce or adopt such an
entry after `contract_from`. This is how "a bill that cannot be expressed as these effects cannot be introduced" is enforced.

## 3. Who reads a lever: `policy/readers.yaml`
A `set_param` counts only if an engine reads the lever. `policy/readers.yaml` lists, by engine, the exact paths and the prefixes each
engine reads, each with the file that reads it. For the overlaid prefixes (`education`, `research`, `prod`, `links`), a path counts when
it names a key of that engine's params file: the same test `levers.overlay` applies.

Two tests keep the register honest:
1. Every listed path or prefix appears in the named file.
2. A traced run of two months from the 1958 World reads no lever outside the register.

When an engine starts reading a new lever (K1 will add `land.`), its line goes in the register in the same commit.

## 4. Builds: `policy/builds.yaml` and the halt
A build request names behaviour that a packet will add, for example "ceilings, evasion and surplus land (K1 L3)". Each row has an id, a
title, the packet, a status (`open` or `done`) and, when done, the engine and the test that prove it.

- **At introduction.** When a bill with an open build is introduced, or an executive measure with one is chosen, the `acts` engine
  files the request. It appears in the month's proposals ("build request") with the act, the build and the commencement date, so the user
  sees it months ahead.
- **At commencement.**
  - If any of the entry's builds is still open, the run **halts** that month (`engine: acts`). It is archived and rerun once the build
    is done and tested, as with every other halt.
  - The act's other effects are carried out at the same time as before, because the rerun reaches the month with the build done.
- **In an autonomous run** (the non-canon checks and ensembles), there is no halt. Effects that do not depend on a build are carried
  out, and the run logs the missing build as a draw. By default every other effect of the entry counts as dependent on its build, so that
  half an act is never applied; an effect can opt out with `independent: true`.
- **A done build.** Its status changes in the file, together with the engine code, its levers and its reader line. The act's
  `set_param` and `switch` effects then turn the new behaviour on: the build is a guard, not a mechanism.

## 5. Commencement, the `acts` engine and the register
A new engine, `acts`, runs in the `exo` phase after `params`, so the same month's engines see its changes. It handles three events:
- `bill_introduced`: files build requests;
- `act_passed` (from the Legislature);
- `policy_adopted` (from the government: executive measures, money measures, institutions and programmes).

For each enactment it fixes the commencement date and schedules every effect. On the effect's date it:
- applies `set_param` and `switch` effects to the params engine's tree, by `act:<id>` or `policy:<id>`;
- adds institutions and programmes to its register;
- writes their spending as yearly rows of the econ ledger (`acts.ledger`, read by econ with the other ledgers);
- halts for open builds (section 4).

It publishes four channels:
- `acts.register`: every enactment, its commencement and effects with their state (`scheduled`, `applied`, `waiting for build`);
- `acts.institutions`;
- `acts.programmes`;
- `acts.builds`: the open requests and the acts waiting on them.

The Legislature's act list records the effects carried, as the effects list from the catalogue or the pinned bill.

**Money.** econ plans each year in January and takes a ledger row only for a year it has not planned yet. A body that starts in
January therefore costs from that year; one that starts later costs from the next year. The first part-year is not paid (A-AC-3).
- An institution's setup cost falls in its first planned year, and its annual cost from then on.
- A programme spends `annual_lakh` × min(1, years since start / `build_up_years`), so it reaches its full rate at the end of the
  build-up.
- An entry with no cost of its own takes the catalogue prior (A-CT, weak). The register flags it.

**User acts.** A steering file's pinned bill (T-0089) may carry `catalogue: <id>` (its effects come from the entry) or its own
`effects` list. Either way the act is posted as `act_passed` with those effects when it passes, so the acts the user writes have real
effects too.

## 6. Converting the catalogue
- **Effects in a separate file.** Entries written before P1 get their effects in `policy/catalogue/_effects.yaml`, keyed by id, and the
  loader merges them. An entry's own `effects` wins. New entries carry `effects` inline.
- **Every entry that can be enacted after 1958 is converted**, about 45 of them. For each, I used:
  - the existing read levers first (examples: the Education Act sets `payroll.aided.paid_by_state`; health service expansion raises
    `payroll.hospital_staff.coverage`; a midday meal raises `education.policy.stage_odds.literate` and `.primary`);
  - the entry's sourced cost for an institution or programme head;
  - a build for the rest. Land goes to K1, alcohol licensing and prohibition to C2, power and road transport bodies to I1, reservation
    to K4, local government to a new build, welfare funds and insurance to X7.
- **Instruments nothing reads.** Each such instrument stays as a `set_param` paired with the build that will read it, so the build
  makes it real. Example: `land.ceiling.cap_acres` plus `B-land-ceiling`.
- **Entries already in force as paper** (about 25 in the 1958 World) get their effects in the same file, flagged
  `since_in_force: true`. They act only when the user dates them (P1-U2), never retroactively.

## 7. Replay and tests
- **Replay.** With `contract_from` at 1959-01, nothing changes for 1947-1958: the government's offer, the params engine and the
  Legislature behave as before up to that month, and the `acts` engine writes only its own channels. A 1959-60 run from the approved
  1958 World matches the run before P1 until the first enactment that carries a new effect.
- **Tests:**
  - **The schema:** normalisation, and each effect type validated.
  - **The catalogue:** `catalogue check` is clean, and every entry that can be enacted carries effects.
  - **The readers register:** each listed path appears in its file, and a traced run reads nothing outside it.
  - **Commencement:** a `set_param` effect acts in its month; `at` delays it; a switch turns a link on in its month.
  - **Money:** institution and programme rows reach econ's ledger with the right years and amounts.
  - **Halts:** an act with an open build halts at commencement, does not halt when autonomous (and applies nothing that depends on the
    build), and does not halt once the build is done.
  - **User acts:** a pinned bill with `effects` posts them.
  - **The government gate:** an entry without effects is not offered after `contract_from`, and is offered before it.
  - **Replay:** the 1958 approved-World month replays exactly.

## 8. Assumptions (logged in `ENGINES.md`, A-AC-*)
- **A-AC-1.** By default an act commences in the month its enactment is handled: the month after assent, as instruments do today.
- **A-AC-2.** A switch effect sets `live_from` to the year of its month. The switch acts from that month because the lever's change is
  dated to it.
- **A-AC-3.** The first part-year of a new body's cost is not paid when it starts after January, because econ's plan is annual. (C)
- **A-AC-4.** A programme's spending rises linearly to its full rate over its build-up years.
- **A-AC-5.** In an autonomous run, a missing build skips every effect of the entry that is not marked independent.

## 9. Decisions (taken as recommended, user 2026-11-18)
| Id | Question | Taken |
|---|---|---|
| P1-U1 | When the contract binds | **1959-01** (`acts.contract_from`); the approved years are history |
| P1-U2 | Entries the 1958 World has in force as paper | effects written now and flagged; each acts only from a date the user sets (a `set_param` on `acts.catch_up.<id>`), not retroactively |
| P1-U3 | The government agent and entries with open builds | it may choose them; the request is filed at introduction and the run halts at commencement (the contract's rule); autonomous runs skip effects that depend on the build |
| P1-U4 | Posts of new institutions | recorded in the register now; payroll cadres from them in K8 (`capacity_state` and payroll), which keeps P1 small |
| P1-U5 | Cost of an institution or programme with none of its own | the catalogue prior (A-CT, weak), flagged in the register |
| P1-U6 | Where converted effects live | `policy/catalogue/_effects.yaml` for entries written before P1; inline `effects` for new ones |

## 10. As built (2026-11-18)
See the commit that adds this note:
- `kerala_sim/world/acts_contract.py`: the schema, normaliser, validator, readers and builds;
- `kerala_sim/world/engines/acts.py`: the `acts` engine;
- `policy/readers.yaml`, `policy/builds.yaml`, `policy/catalogue/_effects.yaml`, `policy/params/acts.yaml`;
- the catalogue, government, legislature and econ hooks;
- `tests/test_acts_contract.py`.

**Tested 2026-11-18.**
- `tests/test_acts_contract.py`: 25 pass. They cover the schema, every effect type, `at` and `commence`, the ledger years and amounts, the
  programme ramp and drives, halt at commencement, the autonomous skip, a done build, the build request, catch-up, save and load, the government
  gate, a clean catalogue and the readers register.
- Replay: 1959-01..06 from the approved 1958 World on the old and new code is identical (`world diff --tol 0`); only the three new `acts_*`
  indicators differ.
- In that run the government adopts five tax and ration family steps (registered, no effects beyond their instruments). In June it adopts the India import
  rules (`trade.india_import_rules_1957`), and the run halts for `B-import-rules`, as designed.
- A catalogue in memory (a test fixture) is not put under the contract; each catalogue folder reads its own `_effects.yaml`.
- `readers.yaml` engines may list `also` files: `labour.toddy.workforce_k` is named in `params/labour.yaml`.
- Not built: the traced-run check that no engine reads a lever outside the register (a later lever sweep, D25-U2).
