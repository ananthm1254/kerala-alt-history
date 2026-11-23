# legislature_core (`sim/kerala_sim/core_v3/legislature_core.py`)

**Switch:** `leg.effects.build.on` (default 1; 0 = switch and build effects of Acts are `held`, the path before V3-246) for the switch and build effects only; the rest is always on. The policy guard `leg.build.guard` (default 0) is a separate switch (see Levers).
**V3 numbers:** V3-41 (the core and the Acts contract), V3-42 (government agent and House sync, see government_core), V3-74 (cabinet appointments and ministry rules), V3-246 (switch and build owner). **Design source:** the D28 acts effects contract (`kerala_sim.world.acts_contract`, named in the module docstring); the kernel is the legacy `kerala_sim.legislature.engine.Legislature`.

## Purpose
Runs the legislature in v3: the House, the bills before it and the Acts already on the statute book, and turns each Act's dated effects into v3 lever changes, spending lines and a log. It is the one place where a law passed in the simulated House changes the economy. Bills and the House's own votes come from the legacy kernel; the core only feeds it members, bills and the monthly approval and unrest, and carries out what the Acts say.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `leg` | `Legislature` object (House, agenda, bills, acts, fiscal) | The legacy kernel, loaded from the approved World at 1961-12 and cached (`core_v3_out/leg_1961-12.pkl`, keyed by cut, V3-73). 72 open bills, 400 Acts at the cut. |
| `register` | list of `{id, title, handled, effects, cost, by}` | Every Act or executive measure on the v3 register; each effect has `type`, `due` (YYYY-MM), `state` (scheduled / applied / held / skipped / failed). |
| `inline` | dict bill key -> `{id, effects, commence, title}` | Effects of bills introduced in v3 (not from the catalogue), attached to the bill until it becomes an Act. |
| `pending` | list of specs | Bills waiting for their `introduce` month. |
| `bodies` | list of `{type, name, act, setup_lakh, annual_lakh, first_year, build_up_years}` | Institutions and programmes in force; their annual cost goes into the Annual Plan spending. |
| `log` | list of strings | Held, open and skipped items for the halt card. |
| `steer_set`, `cabinet`, `cabinet_skipped` | lists | Steering `set_param` directives, named cabinet appointments and those that could not be made. |
| `house` (in `leg`) | House with members, `gov`, `pm`, `parties`, `approval`, `unrest` | Rebuilt from politics_core members after each election or by-election (`_sync_house`). |
| `hist["acts_spend"]` | lakh per month | Monthly Act spending (institutions and programmes), read by fiscal_core. |
| `hist["leg_status"]` | dict bill key -> status | Status of the v3 bills, for the halt card. |

## Model
- **The legislature itself** (sessions, stages, votes, bills defeated or passed, the House's own counts): the legacy kernel's own rules, see code: `kerala_sim.legislature.engine.Legislature.step`. The core does not re-model it. Sessions follow the kernel's calendar, with keyed randomness `rng("legislature")`.
- **House membership**: seats taken from politics_core members, rebuilt by the kernel's `house.refresh` when the member list changes (see code: `legislature_core._sync_house`). The seat rule itself is the kernel's and politics_core's, not re-modelled here.
- **Effect scheduling**: ad hoc rule. Each effect has a due month from `ac.effect_label(commence, at)`; an Act passed in month t acts from month t+1 (V3-41).
- **Switch and build owner** (V3-246): ad hoc mapping. A switch sets one v3 lever (named by the effect, or `leg.switch.map[link]`) to its value (default 1). A build runs the lever settings `leg.build.map[id]` names, or is left open.
- **Cost of institutions and programmes**: ad hoc rule. An institution costs its annual amount from its first year, plus setup in year one. A programme builds up linearly over `build_up_years` (`share = min(1, (yrs + 1/12) / build_up_years)`).
- **Ministry change after an election**: the legacy A-PO-F1 replace rule (see code: `legislature_core._change_ministry`), applied only with `ministry_rules` set by the steer adapter. The lead governing party's leader (or its senior member by terms) becomes Prime Minister in the old Prime Minister's portfolio.
- **Cabinet appointments** (steer `cabinet`): ad hoc replace rule (V3-74). A named member must sit for a governing party; a portfolio already held is left alone after the entry's month.

## How it works (each month; yearly steps marked)
1. **Start of month** (`apply_due`): pending bills whose `introduce` month has come are entered on the agenda (`_enter`), as the government's catalogue entry or a steer bill.
2. **Effects due** (`apply_due`): for each register record, each scheduled effect with `due <= label` is applied (`_apply`):
   - `set_param`: `value` sets the lever; `delta` adds (or multiplies by `1 + delta` if `relative`) to the current value. A name that is not a v3 lever is `held` (except `land.*`, stored in `sim.ext_params`).
   - `institution` / `programme`: appended to `bodies` (see the cost rule above).
   - `switch` / `build`: `_apply_switch_build` (V3-246) when `leg.effects.build.on` is 1; else `held`.
   - Guard (only if `leg.build.guard` is 1): a non-build effect of an Act whose build is open (not carried, see `_carried`) is `skipped: build open` and logged.
3. **Spending**: `hist["acts_spend"]` = sum over `bodies` of `annual_lakh x share / 12 + setup / 12` (setup in the first year).
4. **Steer and House** (`step`, end of month): `_sync_house`; the House takes the monthly `approval` and `unrest` from politics_core (`house.approval`, `house.unrest`).
5. **Fiscal year** (yearly, January): the previous year's revenue and expenditure (sums of the last 12 months of `fy`) are set on the kernel's fiscal record (`leg.set_fiscal`) if not already there.
6. **Kernel month**: `leg.step((y, mo), rng("legislature"), [])` (the kernel's sessions, stages and votes).
7. **Acts to register** (end of month): each new Act of a v3 bill (`inline`) is put on the register with its effects and due months (`by: act:<id>`), once (`v3_posted`).
8. **Status**: `hist["leg_status"]` is updated for the v3 bills.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| politics_core | `pw.members` (seat, pid, party), `m["approval"]`, `m["unrest"]`, `pw.reg` (terms, for the ministry rule) |
| fiscal_core | `hist["fy"]` (monthly revenue, expenditure) for the fiscal record |
| steering file | `set_param` directives, `bills`, `cabinet`, `ministry_rules` |
| catalogue and acts contract | `Catalogue.load()` entries, `acts_contract.effects_of`, `effect_label` |
| levers | `leg.effects.build.on`, `leg.build.guard`, `leg.switch.map`, `leg.build.map`, and any v3 lever named by a `set_param` effect |
| `sim.land` | presence of the land core (a land build needs it) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| every core with a dated lever | v3 levers set by `set_param`, switches and builds (`sim.levers.set`) |
| fiscal_core (Annual Plan) | `hist["acts_spend"]` (institution and programme cost) |
| government_core | `house` (members, gov, pm, ministers) through `leg` |
| land_society / land core | `sim.ext_params` for `land.*` set_param effects |
| halt card, `year.py` | `legislature.log` (held, open, skipped), `hist["leg_status"]`, `cabinet_skipped` |
| No ledger posts directly. |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| leg.effects.build.on | 1 | switch | calibration | V3-246: 1 = switch and build effects of Acts act; 0 = they are `held` (the path before V3-246) |
| leg.build.guard | 0 | switch | policy | V3-246: 1 = an Act's other effects wait while its build is open, as the legacy autonomous run did |
| leg.switch.map | dict of link -> v3 switch (e.g. `infra.links.power` -> `infra.on`, `education.links.payroll_driver` -> `education.on`) | map | calibration | Which v3 lever a switch link sets; an unmapped link is `held` |
| leg.build.map | `{B-land-rent: [], B-land-purchase: [], B-land-ceiling: [], B-commodity-fund: [[export.slide.on, 1]]}` | map | calibration | Lever settings a build carries (empty list = carried by an always-on mechanism) |
| (any set_param effect) | per the dated lever | per lever | per lever | The effect names a v3 lever; `delta`/`relative` change it from the due month |

## Calibration and data
- The 1961-12 House (72 open bills, 400 Acts, members from the approved World) is the legacy kernel's state, cached from the approved World (V3-41). No data file was fitted here.
- Switch map and build map values are the core's own mapping (V3-246), set by the design, not fitted. No estimate source is recorded for them in the files read; treat as GUESS until checked.

## Tests
`sim/tests/test_core_v3_legislature.py` (6 tests):
- `test_a_tax_bill_passes_and_is_collected_from_the_following_month`: a passed tax bill is collected a month later (V3-41).
- `test_a_failed_bill_changes_nothing`: a defeated bill registers no effects.
- `test_steering_set_param`: a steering `set_param` changes the lever from its month.
- `test_unowned_effects_are_held`: an unmapped switch and an uncarried build stay `held` and logged (V3-246).
- `test_programme_adds_plan_spending`: a programme adds to Annual Plan spending.
- `test_determinism_and_invariants`: same seed gives same results; invariants hold.

## Known faults, held items and policy decisions
- **Bug, fixed:** switch and build effects of Acts were logged `held` with no v3 owner (AUDIT-TRIAGE row 20; AUDIT-OLD-ENGINE row 20). Fixed by V3-246 (`leg.effects.build.on` 1).
- **Policy decision:** `leg.build.guard` is 0 (lever tier `policy`; the guard that skips an Act's other effects while its build is open is off) (V3-246).
- **Held, no v3 owner (logged, not silent):** treaty effects (K7), the Senate election, ordinances. Source: the brief's held list as given in the session; no ASSUMPTIONS entry checked.
- **Engine gap, open (V3-1962-PLAN section 2; class to confirm):**
  - A4: Senate renewal, with the duplicate-seat fix (not yet built).
  - C21: two thirds majority for constitutional bills (a rule not built).
  - C15: lapse lever for reserved seats (not built).
  - C20: vacant portfolios and by-elections (not built).
  - January rolls (not built).
