# land_core and society_core (`sim/kerala_sim/core_v3/land_society_core.py`)

**Switch:** no `core_v3` switch in the yaml. Both cores run only when the build asks for them (`build(land=True, society=True)`); `year.py` FLAGS set `land=True, society=True`. Without the flags nothing is computed.
**V3 numbers:** V3-44 (tenant surplus), V3-47 (land price elasticity, labour force), V3-264 (year adapter, pickling). **Design source:** the legacy land engine (`kerala_sim/land/core.py`, expected values, no draws) and the legacy society year (`periodkit.society_year`).

## Purpose
Two wrapped legacy engines on the v3 cell state. `LandCore` runs the tenure, rent, land-price, eviction, purchase and ceiling model, so that land
tenure reacts to v3's income and saving. `SocietyCore` runs the legacy literacy and caste-agitation year, so that literacy and agitation follow the cohort
demography. Both publish results; neither feeds back into the household classes, rents or the budget (the links are held, see below).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `st` (land state) | legacy land engine dict, cached at 1961-12 | tenure by cell (`ten_hh`, `own_hh`, `lease_in`), cases, `price_index`, rings, `secure0`, `rent_pa0`, `bill_since`, ceiling queue |
| `sav_ring` | list of up to 24 monthly gross-income totals (Rs) | trailing income for the saving growth |
| `price_ring`, `cost_ring`, `rent_ring` | lists (12 months) | trailing land price, cost and rent for the 12-month rise |
| `dep_prev` | Rs | deposits at calibration (set in `calibrate`; not read in `step`) |
| `st["rent_pa0"]` | list by division, Rs an acre a year | the price base: the first full year of v3's own rent (V3-47) |
| `st["secure0"]` | share | cutover share of secure tenure |
| `st["bill_since"]` | month label or None | when a land bill first became open |
| `st["ten_hh"]`, `st["own_hh"]` | households by tenure class | tenant and owner households |
| `SocietyCore.st`, `lit` | legacy society state (cached 1961-12); adult literacy | `lit` is the last January's literacy |
| `SocietyCore.rows`, `sev` | lists | last January's division-stratum rows and agitation severities |

## Model
- **Land price (capitalised rent with a saving-demand multiplier):** the price index target is the rent per acre capitalised on the base rent, shifted by
  the saving growth; the legacy core moves the price index toward it (the adjustment step after land/core.py line 249 was not read for this page). Ad hoc rule.
- **Saving growth (ad hoc, clipped):** the trailing 12-month income total against the prior 12 months, clipped to [-1, 2] (V3-47).
- **Tenure, eviction and purchase (legacy land engine, expected values):** tenant classes (secure, at-will), customary rent shares by division, tribunal
  capacity for cases, and purchase when the price is low against rent. Legacy model, not re-derived here.
- **Ceiling and surplus redistribution (legacy land engine):** owners' land above the ceiling cap (`ceiling_cap`, less exempt land) is declared surplus,
  queued after a lag (`surplus_lag_months`); the vesting and redistribution steps are in the legacy engine and were not read here. Rule: ad hoc, from the legacy engine.
- **Society literacy and agitation (legacy `periodkit.society_year`):** each January, cohort-based literacy by division and stratum and caste-agitation
  hazards on the demography's group totals. Ad hoc legacy rule, not re-derived here.

## How it works (each month; yearly steps marked)
Land (`LandCore.step`, monthly):
1. Parameters (`params`): copy of the legacy `base()`; `p.price.k_saving = land.k_saving`; then dated `land.*` set_param effects from the Acts (`sim.ext_params`) laid over it.
2. Income: `inc` = total gross household income this month; the ring keeps 24 months. Saving growth: `S0` = first 12, `S1` = last 12; `sg = clip((S1 - S0) / max(|S0|, 0.5|S1|), -1, 2)`.
3. Price rise: `rise` = mean price index / first price in the 12-month ring - 1.
4. Bill pending: true when an open bill has a `v3:land.` or `pinned:land.` note; sets `bill_since` on the first such month.
5. Tenant surplus per month: `tenant_surplus = gross_tenant x land.tenant_surplus_share` (V3-44).
6. Legacy monthly step `core.month(st, p, inputs, divisions)` with the inputs above and `capacity` = tribunal cases a month. Inside it the price target is:
   `P* = 100 x (rent_pa / r0) x (1 + land.k_saving x sg)`, where `rent_pa` = trailing rent per acre and `r0` = `rent_pa0`.
   The price index then moves toward P* (adjustment rule in the legacy core, not read here).
7. Publish `m['land']`: `secure_share`, `tenant_hh`, `owner_hh`, `at_will_share`, `evicted_hh`, `purchased_hh`, `price_index`, `rent_share` (first five divisions), `cases_pending`.

Society (`SocietyCore.step`):
8. Each January (`mo == 1`): `society_year(params.society(), st, y, groups, policy, rng)` with `rng = default_rng(10y + 7)`; literacy `lit = sum_div lit_total x pop_div / pop`.
9. Every month: publish `m['literacy'] = lit` and `m['agitations'] = severities`. If the demography core is missing, the step returns with nothing set.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| state cells | `cells.gross` (income by tenure, per cell), `cells.deposits`, `cells.persons` |
| legislature | open bills with `v3:land.` / `pinned:land.` notes; `sim.ext_params` (land.* set_param from Acts) |
| demography core | `N` (group totals) for `society_year` |
| levers | `land.k_saving`, `land.tenant_surplus_share` |
| legacy data | `load_land(cut)` and `load_society(cut)`, cached at the 1961-12 cutover; `params/land.yaml` (legacy `land.*` values, links dated 9999) |

## Outputs
| To | What (sim.m key, state field or lever) |
|---|---|
| `m['land']` | secure, tenant and owner households, at-will share, evictions, purchases, price index, rent share, cases pending |
| `m['literacy']` | adult literacy (read by the sport core, the education core's ratio, etc.) |
| `m['agitations']` | list of agitation severities from `society_year` |
| Ledger | not stated in the facts sheet (check the core's ledger posts before relying on this) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `land.k_saving` | 2.0 | elasticity | calibration | V3-47: land price elasticity to 12-month income growth; legacy 0.5 (a guess), tuned to the 1966-67 Hydrogen sale-deed samples |
| `land.tenant_surplus_share` | 0.2 | share | calibration | V3-44: share of tenant gross income taken as the tenants' surplus that the land core compares with rent |

Legacy `land.*` values (ceiling, tribunals, organisation, price base) are in `params/land.yaml` and reach the core through `params()`, with dated `land.*` changes from Acts. They are not `core_v3` levers.

## Calibration and data
- Land state is cached from the approved World at 1961-12 (tenure by cell, cases, price index, rings). `secure0` is computed from it at the cutover.
- V3-47: `labour.u_1961` = 0.088 (NSS 16th round, Hydrogen) is a labour-force input outside this core.
- `k_saving` = 2.0 is a calibration choice (tuned to the 1966-67 Hydrogen sale-deed samples; the V3-47 note records the legacy 0.5).
- Society state is cached at 1961-12 (`load_society`, the last literacy value).

## Tests
`sim/tests/test_core_v3_land_society.py` (4):
- `test_literacy_within_two_and_a_half_points_of_legacy`: v3 literacy against the legacy run.
- `test_tenant_households_within_four_percent_of_legacy`: v3 tenant households against the legacy run.
- `test_determinism`: the same inputs give the same output.
- `test_land_act_parameter_reaches_the_land_core`: a dated `land.*` Act reaches the land core's parameters.

## Known faults, held items and policy decisions
- Policy decision: `land.k_saving` = 2.0 in the yaml, while the V3-47 note cites the legacy 0.5. The yaml value is the one in use. Source: V3-47.
- Held (policy, not wired): the land core's results are published but not fed back. Links held: `hh_rent`, `hh_class`, `agri_tenure`, `finance_price`, `politics`, `budget`. The legacy links in `params/land.yaml` are all dated 9999. Source: module docstring; V3-44.
- Held (society): the education-stock link and education spend are not wired. Source: module docstring.
- Off by default outside the year cycle (`build(land=True, society=True)`). Source: module docstring.
