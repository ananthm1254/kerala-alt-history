# statecap_core (`sim/kerala_sim/core_v3/statecap_core.py`)

**Switch:** `statecap.on` (default 1; a reporter: on or off, the run is the same). **Gate:** `statecap.gate` (default 0, held). The gate would apply each Act's gated lever value; it needs the user's approval, because approved canon Acts carry dated effects. In this file the gate only publishes the value: nothing here applies it.
**V3-n:** V3-69 (state capacity and implementation). **Design source:** `collab/core-v3/ROUND3-ENGINES.md` section 2 (Neon round 3, engine 2).

## Purpose
Reports how well the state can implement what it decides: administrative capacity, corruption, how far each Act or measure on the legislature register is enforced (coverage), how much resistance and litigation delays it, and leakage in the public distribution system (PDS) and absorption of the Plan. It moves no lever and no money, so it is a reporter that the run can read. The gated values it computes are published so the user can see what an Act would do if the gate is switched on.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `A`, `A0` | index, 0.1 to 1 | administrative capacity now and at the cutover |
| `K`, `K0` | index, 0 to 1 | corruption now and at the cutover |
| `rho0` | logit | intercept of the corruption target, set so the target is K0 at the baseline |
| `base` | dict | the 1961 inputs (pay ratio, literacy, licence cut, wedge, press), taken in the first month |
| `lit_prev` | index | last month's literacy (for the literacy gain) |
| `acts[k]` | dict per Act | `id`, `handled`, `lag` (months), `stakes`, `fast`, `C` (coverage), `R` (resistance), `F` (frozen share), `frozen_m`, `Cmax`, `L` (leakage), `eff` (gated values by parameter), `age` |
| `freeze_events` | list | litigation freezes drawn in a shock run |

## Model
- Capacity: additive gains (training, pay, literacy growth, IT) and losses (patronage, churn, instability), linear in each driver, measured from 1961 (ad hoc; Neon round 3 engine 2 alpha terms).
- Corruption: partial adjustment (`k_speed`) toward a logistic target `sigma(rho0 + rho_rents x rents - rho_audit x audit - rho_press x press - rho_comp x competition - rho_A x A)` (Neon's rho terms, logit form).
- Coverage: logistic growth toward a ceiling `C_max = (A/a_ref)(1 - psi_R R)` at speed `r A` (Verhulst logistic; Neon's C_max cannot reach its own anchor with A 0.55, so `a_ref` scales it).
- Resistance: stock-flow `R` with a gain from stakes during the lag and freezes, and a cut from organisation (Neon's gamma_R and gamma_mob).
- Litigation: a monthly Bernoulli freeze draw with hazard `nu_lit R (1 - shield)`; a release hazard `p_release` (Neon p_rel); a cap of 60 months. Without shocks, the expected frozen share follows the same hazards (a Markov mixture).
- Leakage: linear in corruption and capacity, `L = clip(L_min + phi_K K (1 - 0.5 A) - phi_org org, 0, 0.8)`; `L_min` set so 1961 gives `pds_leak0`.
- Absorption of the Plan: `(0.5 + 0.6 A)/(0.5 + 0.6 A0)` (ad hoc linear).
- Gated values (reporter): for each applied `set_param` effect of an Act, `old + C (new - old)` (coverage-weighted).

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once): `A = A0 = statecap.A0`; `K = K0 = statecap.K0`. The base inputs are taken in the first month, and `rho0 = logit(K0) - k_x(A0)`.

**Each month (`step`, returns at once when `statecap.on` is 0):**
1. Inputs (`_inputs`): literacy `lit = (society lit or labour.literacy_fallback) x lit_scale`; wage pay ratio `pay = pay_idx / wi`; licence cut `lic`; rice price wedge `wedge = p_dom[0] / (ration.price / ration_price0)` (the open price over the ration price, against 1961); press index from the culture core (1 if off).
2. Capacity: `gain = a_train (training - training0) + a_pay (pay/pay_base - 1) + a_lit dlit + a_it it`; `loss = (d_A (patronage - patronage0 + churn) + theta_pr instability) A`; `A = clip(A + gain - loss, 0.1, 1)`.
3. Corruption: `K = clip((1 - k_speed) K + k_speed sigma(rho0 + k_x(A)), 0, 1)`, with `k_x = rho_rents (w_lic dlic + w_ration (wedge/wedge_base - 1)) - rho_audit audit - rho_press (press/press_base - 1) - rho_comp competition - rho_A A`.
4. Leakage and absorption: `pds = leak(org)`; `absorb = (0.5 + 0.6 A)/(0.5 + 0.6 A0)`.
5. For each Act on the legislature register (if the legislature core is on), once per Act:
   - age in months from `handled`; lag `lag_land` (72) for land Acts, `0` for rate and price measures (`fast_prefixes`), else `lag` (6);
   - resistance `R = clip(R + gamma_r stakes (1 if in lag, else F) - gamma_mob org R, 0, 1)` while in lag or frozen;
   - litigation: `p_lit = nu_lit R (1 - shield)`; with shocks, a Bernoulli freeze and release (cap 60 months); without shocks, `F = F (1 - p_rel) + (1 - F) p_lit` (0 hazard in lag);
   - `Cmax = clip(A/a_ref (1 - psi_r R), 0, 1)`;
   - after the lag: `C = clip(C + r C (1 - C/Cmax)(1 - F), 0, 1)`, with `r = min(0.99, r_fast or r_cov) x A` and a seed `C = 0.02`;
   - leakage per Act `L = leak(org)`;
   - for each applied `set_param` effect: `gated = old + C (new - old)`, published under `eff`.
6. Publishes `m["statecap"] = {A, K, pds_leak, plan_absorb, acts, gate}`.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| society core | `lit` (adult literacy); fallback `labour.literacy_fallback` |
| `lit_scale` (education core) | literacy ratio to 1961 |
| `h["pay_idx"]`, `h["wi"]` | public pay index and private wage index |
| `h["lic"]` | licence cut (rents) |
| `p_dom` (first sector) | open-market price of the first sector (`p_dom[0]`, taken to be rice; not checked here) |
| `ration.price`, `state.cal["ration_price0"]` | ration issue price and its cutover value |
| culture core | `press_idx` (press circulation, 1 if off) |
| legislature core | `register` (Acts, `by`, `id`, `handled`, `effects`) |
| `sim.shocks`, `sim.rng("statecap")` | litigation draws |
| levers | `statecap.*` (see Levers) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| reports | `m["statecap"]` (A, K, pds_leak, plan_absorb, per-Act block, gate value) |
| `freeze_events` | litigation freezes (ensemble runs only) |
| no lever, no money | nothing is applied elsewhere by this file |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `statecap.on` | 1 | switch | policy | reporter; on or off |
| `statecap.gate` | 0 | switch | policy | held; needs the user's approval (applies nothing in this file) |
| `statecap.training`, `training0` | 0, 0 | index | policy, calibration | civil-service training effort above 1961 |
| `statecap.patronage`, `patronage0` | 0.3, 0.3 | index | policy, calibration | patronage in appointments |
| `statecap.churn` | 0 | index | policy | transfer churn above 1961 |
| `statecap.audit` | 0 | index | policy | audit and vigilance effort above 1961 |
| `statecap.competition` | 0 | index | policy | party competition above 1961 |
| `statecap.it` | 0 | index | policy | IT use in administration |
| `statecap.instability` | 0 | switch | policy | 1 in months of President's Rule or ministry collapse |
| `statecap.org`, `org0` | 0.5, 0.5 | index | policy, calibration | beneficiaries' organisation |
| `statecap.shield` | 0 | share | policy | constitutional shield against litigation |
| `statecap.a_train`, `a_pay`, `a_lit`, `a_it` | 0.002, 0.002, 0.5, 0.002 | per month or unit | calibration | capacity gains (Neon alpha 1 to 4; guesses) |
| `statecap.a_ref` | 0.65 | index | calibration | capacity at which coverage can be complete |
| `statecap.d_A`, `statecap.theta_pr` | not in this facts sheet, 0.015 | per month | calibration | capacity loss; theta_PR a monthly rate |
| `statecap.A0`, `statecap.K0` | not in this facts sheet | index | calibration | cutover capacity and corruption |
| `statecap.k_speed` | 0.02 | per month | calibration | corruption speed (Neon delta_K, guess) |
| `statecap.rho_rents`, `rho_audit`, `rho_press`, `rho_comp` | 2.0, 1.0, 1.0, 0.5 | logit | calibration | corruption coefficients (guesses) |
| `statecap.rho_A` | not in this facts sheet | logit | calibration | capacity term in corruption |
| `statecap.w_lic`, `w_ration` | 1.0, 0.5 | weight | calibration | rent weights |
| `statecap.lag`, `lag_land` | 6, 72 | months | calibration | enforcement lag (ordinary, land Act) |
| `statecap.stakes`, `stakes_land` | 0.2, 1.0 | index | calibration | resistance stakes |
| `statecap.gamma_r`, `gamma_mob` | 0.02, 0.02 | per month | calibration | resistance growth and organisation cut (guesses) |
| `statecap.nu_lit`, `p_release` | 0.02, 0.03 | per month | calibration | litigation hazard and release (Neon) |
| `statecap.r_cov`, `r_fast` | 0.15, 1.1 | per month | calibration | coverage speed per unit of capacity (ordinary, rate and price) |
| `statecap.fast_prefixes` | tax., ration., food., budget., pub., plan., ... | list | calibration | rate and price measures with no lag |
| `statecap.psi_r` | 1.0 | share | calibration | resistance effect on the coverage ceiling |
| `statecap.pds_leak0` | 0.17 | share | calibration | PDS leakage at 1961 (Neon range 0.12 to 0.22; unchecked) |
| `statecap.phi_k`, `phi_org` | 0.5, 0.2 | share | calibration | leakage per unit of corruption; cut per unit of organisation |
| `ration.price` | 21.35 Rs a maund, dated | Rs a maund | policy | ration issue price (dated path) |

## Calibration and data
- The 1961 leakage `pds_leak0` (0.17) is from Neon round 3 and is noted there as unchecked (Kerala 0.12 to 0.22 against all-India 0.35 to 0.40). The cutover `A0` and `K0` values are not recorded in the facts sheet.
- Guess values (per the facts sheet): the capacity gains, `k_speed`, the corruption coefficients, the resistance rates, `a_ref`, `r_cov`, `stakes`.

## Tests
- The facts sheet lists no test importing `statecap_core.py`. Tests: none recorded.

## Known faults, held items and policy decisions
- **Policy decision (needs the user's approval):** `statecap.gate`. With the gate at 0 nothing is applied; this file does not read `statecap.gate` to change any value. Setting it to 1 changes nothing here. The gated values are only published under `acts[k].eff`. Any gate that applies them needs approval first (approved canon Acts carry dated effects).
- **Held (per V3-69 docstring):** Plan absorption is reported beside `project_gate` and not applied, so the two do not stack.
- **Check (to confirm):** the wedge uses `ration_price0` from `state.cal` with a fallback to the current dated ration price. If the cutover price is missing, the rice wedge is not measured against 1961. Confirm the key is set.
- **Check (to confirm):** `p_dom[0]` is taken as the open-market rice price. That the first sector is rice_food is not checked here.
- **Not in the facts sheet:** `statecap.A0`, `statecap.K0`, `statecap.d_A`, `statecap.rho_A`, `statecap.org` and `org0` levels and the dated defaults are read by the code but absent from the facts lever list. Values are not recorded on this page.
