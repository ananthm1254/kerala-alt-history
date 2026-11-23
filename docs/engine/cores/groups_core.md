# groups_core (`sim/kerala_sim/core_v3/groups_core.py`)

**Switch:** `groups.on` (default 0, OFF pending the user's decision; 0 = nothing computed, the run is identical). The seat-based vote is never touched.
**V3 numbers:** V3-57 (interest-group clout as a steering weight). **Design source:** Neon round 2, section 4a (the clout equation and the stance matrix are Neon's; the numbers marked estimate are GUESS).

## Purpose
Seven interest groups (landlords, planters, industrial unions, agricultural unions, tenants, communities, Gulf households) each hold a clout weight that is built from their wealth, their voters and their mobilisation. The clout is used only as a steering weight on the government agent's bill choice: each catalogue domain gets a logit bias from the weighted stance of the groups. It does not change the legislature's seat-based vote.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `h["clout"]` | (7,) distribution | Clout C_i of each group; sums to 1. Starts uniform. |
| `h["mob"]` | (7,) share | Mobilisation O_i of each group. Starts at `groups.mob0`. |
| `m["clout"]` | (7,) copy | Published each month when on. |
| `state.cal["Rtot0"]` | number | Cutover remittances (read for the Gulf households' weight). |

## Model
- **Clout as a partial-adjustment stock (ad hoc rule with a standard form):** each group's clout moves toward a target at rate `delta_c`, with the target a weighted sum of a wealth share (exponent `nu_w`), a voter share (exponent `nu_n`) and mobilisation. The result is normalised to a distribution.
- **Mobilisation as a decaying stock with grievance and literacy inputs (ad hoc rule):** mobilisation decays at `delta_o` and is pushed up by grievance (`beta_gr`) and by literacy (`beta_lit`), clipped to [0, 1].
- **Logit steering bias (linear in clout):** each catalogue domain's logit bias is `scale x sum_i omega_i C_i s_(i,d)`, a weighted stance sum. The government agent adds it to its own choice logits (`government_core.py:104-106`).

## How it works (each month; yearly steps marked)
1. **Gate:** if `groups.on` <= 0, return (nothing computed, `m["clout"]` absent).
2. **Wealth and voters by group** (`_wealth_voters`): for the first six groups, `W_i` = deposits of the class `CLASS_OF[i]` summed over the cells, `N_i` = persons of that class. The Gulf households group has `W = rem x total deposits` and `N = rem x total persons`, with `rem = Rtot0 x E / gross household income` (lines 33-36).
3. **Grievance:** `g = clip(m["unrest"] or m["unemp_rate"], 0, 1)` (line 47).
4. **Mobilisation:** `O_i = clip((1 - delta_o) O_i + beta_gr g + beta_lit x literacy x lit_scale(sim), 0, 1)` (line 48). `literacy` is `groups.literacy`.
5. **Clout target:** `T_i = a_w (W_i / sum W)^nu_w + a_n (N_i F / sum (N F))^nu_n + a_o O_i`, with `F = groups.voter_share` (lines 50-51).
6. **Clout update:** `C_i = (1 - delta_c) C_i + delta_c T_i`, then `C_i <- C_i / sum C` (lines 52-53).
7. **Publish:** `m["clout"] = C` (line 54).
8. **Bias for the agent** (`bias`): `v_d = sum_i omega_i C_i S_(i,d)` for the 19 catalogue domains, `S` = `groups.stance` (7 x 19); returned as `(domain., scale x v_d)` for every domain with `|v_d| > 1e-12` (lines 59-63).
9. **Yearly steps:** none.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `state.cells` | deposits and persons by class (`_wealth_voters`) |
| `m["E"]`, `state.cal["Rtot0"]`, `c.gross` | Gulf households' remittance share |
| `m["unrest"]`, `m["unemp_rate"]` | grievance |
| `education_core.lit_scale` | literacy scale |
| `groups.*` | 16 levers (see table) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `government_core` | `bias(sim)` as `_steer_bias` (only when `groups.on` > 0) |
| `m["clout"]` | the clout distribution (sim.m key written) |
| Ledger | none |
| Legislature vote | none (never read or written) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| groups.a_n | 0.35 | share | calibration | clout weight on voters (Neon 0.35) |
| groups.a_o | 0.3 | share | calibration | clout weight on mobilisation (Neon 0.30) |
| groups.a_w | 0.35 | share | calibration | clout weight on wealth (Neon 0.35) |
| groups.beta_gr | 0.05 | x | calibration | mobilisation response to grievance (estimate) |
| groups.beta_lit | 0.01 | x | calibration | mobilisation response to literacy (estimate) |
| groups.delta_c | 0.02 | share a month | calibration | monthly adjustment of clout (Neon range 0.01-0.05) |
| groups.delta_o | 0.015 | share a month | calibration | monthly decay of mobilisation (half-life 4-5 years) |
| groups.literacy | 0.47 | share | calibration | literacy rate (estimate: Kerala 1961 census about 0.47) |
| groups.mob0 | 0.3 | share | calibration | initial mobilisation of every group (estimate) |
| groups.nu_n | 1.0 | x | calibration | voter exponent in clout (estimate) |
| groups.nu_w | 1.0 | x | calibration | wealth exponent in clout (estimate) |
| groups.omega | [1, 1, 1, 1, 1, 1, 1] | x | policy | the government's weight on each group (1 = equal) |
| groups.on | 0 | switch | policy | 0 = OFF pending the user's decision; 1 = clout biases the agent's bill choice |
| groups.scale | 0.5 | x | calibration | logit points per unit of weighted stance (estimate) |
| groups.stance | 7 x 19 matrix | stance | calibration | stance of each group on each catalogue domain (estimates) |
| groups.voter_share | 0.5 | share | calibration | share of each group's persons who vote (estimate) |

## Calibration and data
- Neon round 2 section 4a gives the clout equation and the weights (0.35, 0.35, 0.30) and the delta ranges. Values marked estimate (`beta_gr`, `beta_lit`, `mob0`, `nu_n`, `nu_w`, `scale`, `voter_share`, the stance matrix) are GUESS.
- `groups.literacy` = 0.47 is the Kerala 1961 census level, taken as an estimate.
- `calibrate(sim)` sets clout uniform (1/7) and mobilisation to `groups.mob0`.

## Tests
`sim/tests/test_core_v3_groups.py` (2 tests): `test_switch_off_is_identical_and_on_leaves_the_vote_alone` (off path identical; on path does not change the seat vote); `test_clout_is_a_distribution_that_moves_and_biases_the_agent` (clout sums to 1, moves, and produces a bias).

## Known faults, held items and policy decisions
- **Doc mismatch:** the docstring says the Gulf households group is dormant before 1973. `_wealth_voters` (lines 33-36) has no year gate; when `groups.on` is 1 the group is weighted from the first month.
- **Doc mismatch:** the docstring writes the literacy term as `b_lit literacy`; `step` (line 48) multiplies it by `lit_scale(sim)` as well. The docstring omits the scale.
- **Doc mismatch:** V3-57 says 17 `groups.*` levers; the core reads 16 (the table above). Which one is extra is not recorded in this sheet.
- **Policy decision:** `groups.on` = 0 (OFF) pending the user's decision (V3-57).
- **Policy decision (estimates):** the stance matrix and the marked estimates are GUESS values awaiting calibration.
