# diffusion_core (`sim/kerala_sim/core_v3/diffusion_core.py`)

**Switch:** `diffusion.on` (default 1; 0 = adoption is published (`m["diffusion"]`) but `m["diff_tfp"]` is not set, so production sees no multiplier). With 1 the multiplier is exactly 1 unless a policy input departs from its 1961 value.
**V3-n:** V3-70 (spread of new methods). **Design source:** `collab/core-v3/ROUND3-ENGINES.md` section 3 (Neon round 3, engine 3).

## Purpose
Models the spread of new methods in Kerala's farms, fisheries, plantations and manufacturing: high-yield rice, fertiliser, pumps, tractors, rubber clones, mechanised boats and electronics. Adoption is a share of each method in each taluk slot, pushed by extension, research, subsidy and cheap credit, and held back by tenancy insecurity and foreign-exchange rationing. Its output is a productivity multiplier on the sector it lands in. The baseline is not double counted: the real rice series, the legacy plantation curve and the prod_core catch-up already carry the real spread, so the core only reports the difference between the kingdom's policy and the 1961 policy.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `spec` | dict of methods | method table (`diffusion.methods`: sector, share, a0, gamma, c_in, k, q, alpha, lag, tree flag, theta0, q_min, pi_min) |
| `w` | 80 slots, sums to 1 | statewide weight: region weight x the slot's share of its division's 1961 population |
| `pol[k]` | 80 slots per method, 0-1 | adoption under the kingdom's policy |
| `ref[k]` | 80 slots per method, 0-1 | adoption under the 1961 policy (the reference) |
| `ring[k]` | list of up to lag+1 pairs | statewide (pol, ref) adoption, for the lag |
| `px` | list of up to 6 (price vector, import price) | 6-month price window |
| `pol0` | dict | 1961 policy inputs |
| `dv_year` | (year, division per slot) | cached slot-to-division lookup |
| `ps` | 80 slots, people | 1961 population by slot |

## Model
- Profitability threshold: `pi = gamma P_out - c_in P_in (1 - subsidy) - k rate` (ad hoc net margin; the cost of credit is `k x` the Bank Rate ratio). Source: Neon round 3 engine 3.
- Ceiling: `A_bar = A_phys x avail x (theta0 + (1 - theta0) tenancy) x min(1, fx / q_min)` (ad hoc; physical ceiling with tenure and FX licence factors).
- Bass-type diffusion to the ceiling: innovation `p_ext` plus imitation `q a` (a logistic in the margin over `pi_min`). Source: Neon round 3 engine 3.
- Logistic profitability gate: `sigma(kappa (pi - pi_min))` (logit, `kappa` = `diffusion.kappa`).
- Power-law policy terms: literacy `Lit^gL` and credit `(1/rate)^gC`.
- Dis-adoption when unprofitable: exponential-type decay of the stock at rate `delta_dis` per unit of shortfall, capped at 0.05 a month (ad hoc; zero for tree crops).
- Sector productivity multiplier: `prod_m (1 + gamma_m a_pol) / (1 + gamma_m a_ref)` with lag `L_m`, a Solow-type multiplicative TFP over the methods in a sector (ad hoc form of Neon).

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once): region weights `w_slot = rw_region x ps_slot / sum(ps in region)`, normalised over the four regions (islands and inactive slots carry no weight). `pol` and `ref` start at each method's `a0` by region. The 1961 policy inputs (`_policy(base=True)`): extension0, research0, subsidy0, rate 1, FX 1, tenure0.

**Each month (`step`):**
1. Prices: the six-month mean of the sector output price `pbar` and of the landed input price `pinb`. The input price is `m["E"] x m["import_world"]` if `E` is in `m`, else `h["pin_prev"]`, else 1.
2. Current policy `P` (`_policy`): extension, research, subsidy (the levers); `rate` = (`rbk.bank_rate` + the RBK add + the dated add) / the cutover Bank Rate; `fx` = 1 minus the licence cut `h["lic"]`; `ten` = tenure0 x the land core's secure share ratio, capped at 1.
3. For each method and slot, two states run side by side:
   - profitability `pi` at the given prices and `P` (`_step_state`); the ceiling `A_bar`;
   - if `pi >= pi_min`: `p_ext = (alpha0 + alpha_ext x ext + alpha_res x res) x Lit^g_lit x (1/rate)^g_cred x sigma(kappa (pi - pi_min))`; `a <- a + min(0.25, p_ext + q a) max(0, A_bar - a)`;
   - if `pi < pi_min` and not a tree crop: `a <- a - min(0.05, delta_dis (pi_min - pi)) a`.
   - The `pol` state uses `P`; the `ref` state uses the 1961 `pol0`. Both use the same prices. Each is clipped to [0, 1].
4. Statewide adoption: `A = w . a` for each state; pushed into `ring[k]` (kept to lag + 1 entries).
5. Sector multiplier (`step`, after the rings): `f = (1 + gamma a_pol(t - L)) / (1 + gamma a_ref(t - L))`. For boats `f` also gets `(1 - theta_fish a_pol)/(1 - theta_fish a_ref)`. Until the lag has passed, `f = 1`.
6. Each sector's TFP: `tfp_sector *= 1 + share x (f - 1)`, with `share` the method's share of its sector (paddy 0.763 for rice; about 0.45 for rubber in plantations).
7. Publishes `m["diffusion"] = {methods: {pol, ref, by_region}, tfp}`; if `diffusion.on` is 1, `m["diff_tfp"] = tfp`.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `p_dom` | sector output prices (6-month mean), `state.hist` |
| `E`, `import_world` | exchange rate and world import price (`m`); `pin_prev` (`state.hist`) as fallback |
| `h["lic"]` | licence cut (FX factor) |
| `h["bank_rate_add"]`, `rbk.bank_rate`, `rbk.bank_rate_add` | Bank Rate path (the RBK's and dated adds) |
| `state.cal["bank_rate0"]` | cutover Bank Rate (fallback: the dated lever) |
| land core | `secure_share`, `secure0` (tenancy security) |
| society core | `lit` (adult literacy); fallback `labour.literacy_fallback` |
| `lit_scale` (education core) | literacy ratio to 1961 |
| `diffusion.*`, `diffusion.avail.<method>` | see Levers |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| production kernel | `m["diff_tfp"]` (sector multiplier; on rice_food, plantations, fisheries, modern_mfg and it_business) |
| reports | `m["diffusion"]` (adoption by method, pol and ref, by region; tfp) |
| held | adoption capex, subsidies, imported inputs: published, not posted (per the docstring) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `diffusion.on` | 1 | switch | policy | 1 = the multiplier acts; 0 = published only |
| `diffusion.extension` | 0.0 | index | policy | extension effort above 1961 (0 = the 1961 level) |
| `diffusion.research` | 0.0 | index | policy | research stations and pilot schemes above 1961 |
| `diffusion.subsidy` | 0.0 | share | policy | input subsidy share (fertiliser, pumps, boats) |
| `diffusion.alpha_ext` | 0.01 | a month | calibration | adoption push per unit of extension (guess) |
| `diffusion.alpha_res` | 0.005 | a month | calibration | adoption push per unit of research (guess) |
| `diffusion.delta_dis` | 0.1 | a month | calibration | dis-adoption per unit of shortfall (cap 0.05 a month) |
| `diffusion.kappa` | 10.0 | logit | calibration | slope of the profitability logistic (guess) |
| `diffusion.g_lit` | 1.0 | exponent | calibration | literacy exponent (guess) |
| `diffusion.g_cred` | 0.5 | exponent | calibration | credit exponent on the inverse lending rate (guess) |
| `diffusion.theta_fish` | 0.3 | share | calibration | fish-stock factor on the boats gain (guess) |
| `diffusion.tenure0` | 0.6 | share | calibration | tenancy security at 1961 for the ceiling |
| `diffusion.region_weights` | travancore 0.4, cochin 0.15, malabar 0.35, canara (rest) | share | calibration | regional weights (a guess near cropped-area shares) |
| `diffusion.methods` | table (sector, share, a0, gamma, c_in, k, q, alpha0, lag, tree, theta0, q_min, pi_min) | table | calibration | method parameters; hyv share 0.763 on rice_food |
| `diffusion.avail.<method>` | per method; electronics unavailable until set | share | policy | availability ceiling (canon-facing for electronics) |
| `diffusion.extension0`, `research0`, `subsidy0` | 0, 0, 0 | index, index, share | calibration | the 1961 policy inputs |
| `rbk.bank_rate` | 0.04 | rate | policy | dated: 0.045 (1963), 0.05 (1964-09), 0.06 (1965-02) |
| `rbk.bank_rate_add` | 0 | rate | policy | RBK-decided change |
| `labour.literacy_fallback` | 0.55 | share | calibration | literacy when the society core is off |

## Calibration and data
- The 1961 adoption (`a0` by region) and the method coefficients come from the `diffusion.methods` table (Neon round 3 engine 3, with guesses marked in the table).
- Region weights are a guess near the cropped-area shares; they are reporting groups of taluk-slot cells.
- The 1961 policy inputs are zero in the lever (the reference).
- Guess values: `alpha_ext`, `alpha_res`, `delta_dis`, `kappa`, `g_lit`, `g_cred`, `theta_fish`, the region weights, the sector shares (rubber about 0.45 is a guess).

## Tests
- The facts sheet lists no test importing `diffusion_core.py`. Tests: none recorded.

## Known faults, held items and policy decisions
- **Bug (to confirm):** `_policy` takes the cutover Bank Rate as `s.cal.get("bank_rate0", L("rbk.bank_rate"))`. If `bank_rate0` is not in the cutover state, the fallback is the current dated Bank Rate, so the `rate` ratio is 1 plus the RBK add only and the dated Bank Rate path (1963, 1964, 1965) drops out of the credit term. Check that `bank_rate0` is set.
- **Check (to confirm):** the input price is `m["E"] x m["import_world"]` if `E` is in `m`, otherwise `h["pin_prev"]`, and `pin_prev` is not written in this file. If `m` has no `E` when this core runs, the input price falls back to 1.0 and the cost side is inert. Not determined from this file.
- **Held:** adoption capex, subsidies and imported inputs are published, not posted (docstring). The subsidy cost does not reach the budget.
- **Policy decision:** electronics availability (`diffusion.avail.electronics`) is canon-facing; unavailable until a project or Act sets it.
- **Held:** the core acts only on rice_food, plantations, fisheries, modern_mfg and it_business (per the docstring); other methods are published only.
