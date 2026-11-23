# environment_core (`sim/kerala_sim/core_v3/environment_core.py`)

**Switch:** `env.on` (default 1; 0 = nothing reaches puncha, hazard rates, prawn recruitment or the budget; bit-identical). The reports stay in `m["environment"]` when on.
**V3 numbers:** V3-260 (core), V3-261 (the state-capacity link, `env.cap_link`, held at 0; cited in the lever note). **Design source:** `collab/core-v3/NEW-CORES-R12.md` section 2; Hydrogen round 12 item 2.

## Purpose
Models Kerala's land and water environment: forest cover by district (plantations, colonisation, encroachment, reservoirs, regrowth), Kuttanad salinity and the Thanneermukkom bund, river sand extraction and replenishment, and the flood and landslide hazard multipliers that follow from forest loss and the sand deficit. Its outputs move the puncha crop, the prawn recruitment in fisheries, hazard event rates, and the government capex line.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.F`, `self.F0` | 9-vector, ha | forest by district now and at the 1961 cutover |
| `self.B`, `self.B_ref` | share 0-1 | bund completion, actual and the record path |
| `self.D` | 9-vector, tonnes | cumulative sand deficit by district |
| `self.M0` | 9-vector, tonnes a month | cutover sand extraction by district |
| `self.season` | list of (S, S_ref) | salinity pairs since the last December |
| `self.area_prev` | 3-vector, ha | last month's rubber, tea, coffee areas (for new plantings) |
| `self.q0c` | scalar | cutover quantity of sector 8 (sand) output, for the index |
| `hist["environment"]` | dict | `cum_loss` (5 by 9, ha), `puncha`, `capex`, `B_prev` |

## Model
- **Stock-flow forest ledger** `F(t+1) = clip(F - plant - other - colon - encr - res + regrow, 0, F0)`: a district stock with additive monthly flows (ha a month). Ad hoc accounting identity; each flow below sets one term.
- **Encroachment as a guard-discounted proportional rule**: `encr = encr0 x w_d x pop_idx^e x (1 - geff)/(1 - g0) x F/F0`, with a landless-pressure elasticity `landless_elast`. Ad hoc, a proportional-to-forest rule with an effectiveness discount.
- **Guard effectiveness** `geff = g0 (gs/gs0)^0.5 min(cap_rel, 1.5)`, clipped to [0, 0.95]: a square-root response to the guard budget. Ad hoc.
- **Salinity** `S = s_bar(m) (1 - psi_b B) rr^q_exp` clipped to [0, 1]: a seasonal shape times a bund-stopping term and a power law in river discharge (rain ratio, elasticity `q_exp`). Ad hoc, Neon round 12 section 2.
- **Partial adjustment (ramp)** for the bund: `B += clip(B_target - B, -1/bund_ramp, 1/bund_ramp)`. Linear rate-limited ramp.
- **Puncha multiplier**: season mean of `(1 - gamma_s S)` against the record path, applied to the Kuttanad share: `m_kut = (1 - gamma_s sa)/(1 - gamma_s sr)`, `puncha = 1 - kut_share (1 - m_kut)` in March-April.
- **Sand extraction and deficit**: `M_d = min(M0_d idx (1 - reg)/(1 - reg0), cap_ratio M0_d)`; `D += M - rep`, floored at 0; replenishment `rep = sed_season x sed_ratio x Y0 x w_d x clip(rr, 0.5, 1.5)`. Ad hoc stock with a monsoon inflow.
- **Hazard multipliers**: `m_flood = 1 + theta_f l^1.3 + theta_s D/D_ref`, `m_slide = 1 + theta_l l^1.5 highrange`, with `l = 1 - F/F0`, aggregated by lever weights. Power-law loss response (Neon band), ad hoc form.
- **Capex deviation** (money): `capex = bund_cost (dB - dB_ref) + (gs - gs0) x GDP(t-1)`, posted to `G_purch` via `pay`, scaled by the capacity-weighted price.
- **Ad hoc rules:** the plantation share and the regrowth multiplier `(1 + 0.5 (gs/gs0 - 1))`, the allocation of colonisation by `col_w`, and the reservoir submergence as a dated district flow.

## How it works (each month; yearly steps marked)
1. **Pre-month hazard state**: `loss0 = 1 - F/F0`, `D0 = D` (read by the hazard multipliers at the start of the month, 1.0 at the cutover).
2. **Plantations**: `dA` = new rubber, tea and coffee area this month (crop core `pl` vintages); `plant = dA x plant_forest_share`, distributed by `plant_w`; `other = other_plant_ha_yr / 12` by `plant_w`.
3. **Colonisation**: `colon = colonisation_ha_yr / 12 x col_w` (dated policy lever).
4. **Guard effectiveness and encroachment**: `geff` (above), then `encr` (above), with `pop_idx = persons / persons0`.
5. **Reservoirs and regrowth**: `res = reservoir_ha_yr / 12` (dated); `regrow = regrow_ha_yr / 12 x (1 + 0.5 (gs/gs0 - 1)) x regrow_w`.
6. **Forest update**: `F = clip(F - plant - other - colon - encr - res + regrow, 0, F0)`; `cum_loss` accumulates.
7. **Bund and salinity**: `B` and `B_ref` ramp (step-ramp, `bund_ramp`); `S = sal(m, B, rr)`, `S_ref = sal(m, B_ref, rr)`; salinity pairs collected Dec-Apr.
8. **Puncha and prawns**: `puncha = 1 - kut_puncha_share (1 - m_kut)` (March-April, else 1); `env_prawn_est = 1 - gamma_p B` (read by fisheries as recruitment).
9. **Sand**: `idx` = sector 8 output/price over its cutover value; `Mx` (extraction, capped), `rep` (monsoon replenishment), `D = max(D + Mx - rep, 0)`.
10. **Hazard multipliers**: `m_flood_d`, `m_slide_d` from `loss0` and `D0` (start-of-month values); statewide multipliers `env_haz = [flood, slide, 1]` by weights `haz_w_flood` and `haz_w_slide`, read by hazard_core's event rates.
11. **Capex** (yearly budget sense, posted monthly): `z["capex"]` as in the Model; `pay` (after `fiscal.plan`) adds `capex x px` to `G_purch`.
12. **Reports**: `m["environment"]` (forest, loss, bund, salinity, puncha, sand, hazard multipliers, guard effectiveness, capex, royalty index).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `rain_ratio` (`sim.m`) | discharge ratio for salinity, replenishment (clipped to [0.4, 2.5]) |
| `statecap` (`sim.m`, A over A0) | state capacity, read only if `env.cap_link` = 1 (held at 0) |
| `statecap.A0` (lever) | cutover capacity, default 1.0 if absent |
| crop core `pl[c].area` | rubber, tea, coffee vintage areas (new plantings) |
| `state.sec.price[8]`, `state.sec.output[8]` | sand sector price and output (for the extraction index) |
| `sim.history[-1]["gdp"]` | prior GDP for the guard-budget capex |
| `state.cells.persons` | population index |
| levers `env.*` (42 named; see Levers) | forest, bund, sand, hazards, budget |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| crop core (puncha) | `sim.m["env_puncha"]` |
| fisheries | `sim.m["env_prawn_est"]` (prawn recruitment, read at `fisheries_core` step) |
| hazard_core | `sim.m["env_haz"]` (flood and slide multipliers) |
| fiscal (`pay`) | `sim.m["G_purch"]` (capex deviation, construction purchases) |
| reports | `sim.m["environment"]` (see How it works, step 12) |
| state | `state.hist["environment"]` (cum_loss, puncha, capex, B_prev) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `env.on` | 1 | switch | calibration | 0 = bit-identical, no effect on other cores |
| `env.bund` | 0.0 | share | policy | dated bund completion (1965-06: 0.5; 1975-06: 1.0) |
| `env.bund_ref` | 0.0 | share | calibration | record bund path for the puncha comparison; do not steer |
| `env.bund_ramp` | 12 | months | calibration | months a phase takes to reach target (GUESS) |
| `env.bund_cost_lakh` | 700 | Rs lakh | calibration | bund cost at full completion (GUESS) |
| `env.colonisation_ha_yr` | 4500 | ha a year | policy | dated forest cleared for colonies (Neon) |
| `env.reservoir_ha_yr` | [0, 1000, 0, 0, 0, 400, 600, 0, 0] | ha a year | policy | dated reservoir submergence by district (Hydrogen) |
| `env.guard_share` | 0.0012 | share of GDP | policy | dated guard and afforestation budget (Neon) |
| `env.sand_reg` | 0.1 | share | policy | dated regulated share of sand mining (Neon) |
| `env.cap_link` | 0 | switch | calibration | 1 = guard effectiveness reads state capacity; HELD at 0 |
| `env.area_km2` | 38863 | km2 | calibration | Kerala area, 1961 census |
| `env.forest_km2_0` | 10110 | km2 | calibration | forest at cutover (estimate, Hydrogen interpolated) |
| `env.forest_share0` | 9-vector | share | calibration | district shares of 1961 forest (estimate) |
| `env.guard_share0` | 0.0012 | share of GDP | calibration | guard budget at cutover (Neon) |
| `env.guard_eff0` | 0.5 | share | calibration | guard effectiveness at cutover (GUESS) |
| `env.encroach_ha_yr0` | 2600 | ha a year | calibration | encroachment at cutover (derived from Hydrogen) |
| `env.encroach_w` | 9-vector | share | calibration | district encroachment weights (GUESS) |
| `env.landless_elast` | 1.0 | elasticity | calibration | encroachment to population index (GUESS) |
| `env.col_w` | 9-vector | share | calibration | colony location weights (GUESS) |
| `env.plant_forest_share` | [0.5, 1.0, 1.0] | share | calibration | share of new rubber, tea, coffee area taken from forest (GUESS) |
| `env.plant_w` | 9-vector | share | calibration | plantation clearing by district (GUESS) |
| `env.other_plant_ha_yr` | 4200 | ha a year | calibration | cardamom, eucalyptus, state plantations (derived from Hydrogen) |
| `env.regrow_ha_yr` | 5600 | ha a year | calibration | natural regrowth and afforestation (derived from Hydrogen gap) |
| `env.regrow_w` | 9-vector | share | calibration | regrowth by district (forest shares) |
| `env.gamma_s` | 0.3 | share | calibration | puncha loss per unit salinity (Neon band) |
| `env.gamma_p` | 0.25 | share | calibration | prawn recruitment loss at full bund (GUESS) |
| `env.kut_puncha_share` | 0.6 | share | calibration | Kuttanad share of puncha (GUESS) |
| `env.psi_b` | 0.8 | share | calibration | share of salinity the closed bund stops (Hydrogen; conservative) |
| `env.q_exp` | -0.5 | elasticity | calibration | salinity to discharge (Neon) |
| `env.sal_season` | 12-vector | index | calibration | seasonal salinity shape (GUESS on Hydrogen) |
| `env.sand_t_year0` | 80000 | tonnes a year | calibration | cutover sand extraction (Hydrogen) |
| `env.sand_w` | 9-vector | share | calibration | sand extraction and replenishment weights (GUESS) |
| `env.sand_cap_ratio` | 3.0 | ratio | calibration | extraction ceiling over cutover (GUESS) |
| `env.sand_dref` | 150000 | tonnes | calibration | deficit that adds theta_s to flood (GUESS) |
| `env.sed_ratio` | 1.6 | ratio | calibration | replenishment over extraction (Hydrogen; GUESS) |
| `env.sed_season` | 12-vector | share | calibration | monsoon shape of replenishment (sums to 1) |
| `env.theta_f` | 1.5 | slope | calibration | flood slope on forest loss^1.3 (GUESS; Neon band) |
| `env.theta_l` | 2.5 | slope | calibration | slide slope on forest loss^1.5 (GUESS) |
| `env.theta_s` | 0.1 | slope | calibration | flood slope on sand deficit (GUESS) |
| `env.haz_w_flood` | 9-vector | share | calibration | flood multiplier district weights (GUESS) |
| `env.haz_w_slide` | 9-vector | share | calibration | slide multiplier district weights (GUESS) |
| `env.highrange` | 9-vector | share | calibration | high-range share by district (GUESS) |

## Calibration and data
Forest totals are Hydrogen item 2: about 10,800 km2 in 1955 and 9,650 in 1965, interpolated to the 1961 cutover (estimate, Chattopadhyay 1985 cited in the lever note). The 1961 district shares come from the 1972 district concentration (GUESS). The regrowth and other-plantation flows are derived from Hydrogen's gross and net figures (2,910 and 1,950 km2 over 1955-75; 1,150 km2 of plantation); the basis of the gap is not stated in the source and is carried as natural regrowth and afforestation (logged V3-260). Colonisation (4,500 ha a year) is Neon's figure for the High Range. Bund phases (1965, 1975) are the real record. Sand extraction (80,000 t a year) is Hydrogen's estimate for 1955-75 commercial mining. Most district weights, the salinity shape and the hazard slopes are GUESS.

## Tests
`sim/tests/test_core_v3_environment.py`:
- `test_off_publishes_nothing_and_adds_no_keys`: switch off publishes no keys.
- `test_cutover_neutral`: at the cutover multipliers are 1.
- `test_default_sits_on_the_record_and_forest_in_bounds`: default path matches the record; forest stays within bounds.
- `test_salinity_zero_in_the_monsoon_and_puncha_never_zero`: salinity zero in monsoon; puncha never zero.
- `test_sand_deficit_does_not_explode`: sand deficit bounded.
- `test_hazard_multipliers_rise_with_loss_and_reach_the_hazard_core`: hazards rise with loss and reach hazard_core.
- `test_colonisation_reservoirs_and_guards_move_forest`: each lever moves forest in the right direction.
- `test_bund_lever_early_and_never`: an early bund and a never-built bund behave as expected.
- `test_prawn_nursery_reaches_fisheries`: prawn recruitment reaches fisheries.
- `test_ensemble_keyed_and_balanced_with_capex`: ensemble keyed and balanced, capex included.

## Known faults, held items and policy decisions
- **Policy decision:** `env.cap_link` is 0 and held (V3-263 per the brief; the lever note cites V3-260/261). Guard effectiveness does not read state capacity until the decision is taken.
- **Policy decision:** the bund (`env.bund`) and colonisation, reservoirs, guard budget and sand regulation are dated policy levers; defaults follow the record or Neon, not a default-on policy.
- **Policy decision:** no timber or sand royalties (held; royalty index published only).
- **Held (from facts sheet and docstring):** forest guards as a payroll cadre, wildlife, timber into construction, mangroves; the rain is the only driver (the world core owns it, no draws in the environment core).
- **Engine note (unit check, not a confirmed bug):** the capex posted to `G_purch` is `bund_cost_lakh x deviation` plus `(gs - gs0) x GDP`, multiplied by the capacity-weighted sector price (`pay`, line 145). The two terms carry different units (Rs lakh and share of GDP); the sum is only meaningful if `bund_cost_lakh` is already in the model's money units. Needs a units check before the bund is used in a run.
- **Engine note:** `env.bund_ref` is listed as "do not steer"; the puncha multiplier is exactly 1.0 only while `bund == bund_ref`.
- Source: V3-260 (and V3-261, V3-263 for the held capacity link) in `collab/core-v3/ASSUMPTIONS.md`; design notes in `collab/core-v3/NEW-CORES-R12.md`.
