# labour_core (`sim/kerala_sim/core_v3/labour_core.py`)

**Switch:** `labour.on` (default 1; 0 = the old path, published only, bit-identical). Note: the V3-68 entry in `collab/core-v3/ASSUMPTIONS.md` still says default 0 (stale; the lever file has 1 since the user's 2026-11-22 decision).
**V3 numbers:** V3-68 (core), V3-256 (`labour.adapt`, strike-level drift fix). **Design source:** `collab/core-v3/ROUND3-ENGINES.md` section 1 (Neon round 3, engine 1).

## Purpose
Models labour relations for eleven bargaining units (coir, cashew, plantations, textiles, transport, ports, public, toddy, construction, headload, agriculture): union density, bloc rivalry, dispute onset (strikes and lockouts), settlement rounds, dearness allowance (DA) and the militancy reputation. Its output feeds production (struck days, union wage factor, capacity drag), the hartals and FDI cores (strike days, reputation) and justice (strike man-days).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `units[k]` U, U_t, U0 | share | union density, its target, its 1961 value |
| `units[k]` blocs | 3-vector | shares of Left, Congress, other blocs |
| `units[k]` W, W0, W_last | index | union wage factor, cutover value, value at last settlement |
| `units[k]` last, next | YYYY-MM | last and next bargaining round |
| `units[k]` a, S, D, on | 0-1, share, months | active share of the unit, struck share, dispute duration, dispute flag (draw mode) |
| `units[k]` G, G0 | intensity | gherao intensity and its 1961 level |
| `M`, `M0` | index | militancy reputation (slow) and its 1961 level |
| `flight` | cumulative share | capacity relocated by capital flight (cashew, coir) |
| `events` | list | dispute start records (draw mode) |
| `size` | scalar | dispute size factor so that the 1961 mandays match the baseline |
| `h1`, `beta0` | scalars, per unit | settlement hazard; onset logit intercept |

## Model
- **Logistic onset index** (`sig(beta0 + x)`, a linear index through a logistic link): the monthly chance a unit's workers strike, from real-wage erosion, inflation, density x rivalry, opposition, election, police and unemployment. Source: Neon round 3 engine 1 (`collab/core-v3/ROUND3-ENGINES.md` section 1); coefficients are guesses.
- **Logistic lockout index** (`sig(logit(lockout0) + l_squeeze squeeze + l_gherao (G - G0) - l_irlaw ir_law)`): Neon's gamma terms.
- **Bargaining rounds with a failure branch** (legacy kit `world/kits/bargain.py`: demand, offer, power, p_fail, settle): the wage index moves at fixed rounds; a failed round settles on the harder branch. Source: the World engine's kit, not Neon.
- **Partial adjustment** for union density and bloc shares (`density_speed`, `bloc_speed`): the state moves a fixed fraction of its gap to target each month.
- **Exponential-decay stocks** for gheraos and militancy (`g_decay`, `m_decay`): an inflow stock that decays monthly.
- **Duration hazard** for settlement, `1 - exp(-lam0 (1 + lam1 mediation) D^lam2)` (Weibull-type; Neon lambda0-2): a dispute ends with a hazard that rises with its length.
- **Bernoulli draws** (ensemble mode, `sim.rng("labour")`) for dispute starts and ends; the plain run uses expected values.
- **Ad hoc rules:** the DA rule `kappa x da_rule x da_rise` (3-month-lagged CPI rise), the capacity drag `exp(-phi_m rel)`, the capital-flight threshold `m_thresh`, and the wage-factor clip `w_lo`/`w_hi`.

## How it works (each month)
1. **Inputs.** CPI history gives inflation `infl` (12-month) and DA rise `da_rise` = max(0, CPI(t-3)/CPI(t-4) - 1) (3-month lag). `du` = last month's unemployment minus the reference. `gov` = which blocs are in office (`labour.bloc_parties`, from politics or `labour.ministry_1961`). Squeeze = 1 - (sector surplus share / 1961 surplus share), clipped to [0, 1].
2. **Density** (`step`): target = U_t (or U0 with `labour.adapt` and `labour.adapt_anchor`) x (1 + density_lit (lit - lit0)) x (1 + density_law ir_law); U += density_speed (target - U), clipped to [0, 0.95].
3. **Blocs.** target share_b = share_b (1 + bloc_gov_gain (gov_b - gov0_b)), renormalised; shares move at `bloc_speed`. Rivalry H = 1 - sum(share^2); opposition = sum(share (1 - gov)).
4. **Onset drivers** (`_x`): x = b_gap gap + b_infl (infl - infl0) + b_uh U H + b_opp opp + b_election election - b_police police - b_unemp du, where gap = max(0, (CPI/CPI_last) / (W/W_last) - 1), the real-wage erosion since the last settlement.
5. **Strike probability** p_strike = sig(beta0 + x), beta0 solved at the cutover so the baseline onset is `labour.onset0`.
6. **Lockout probability** p_lock = sig(logit(lockout0) + l_squeeze squeeze + l_gherao (G - G0) - l_irlaw ir_law).
7. **Bargaining round** (`step`). A round fires when label >= next date, or when the erosion passes `labour.adapt_trigger_net` (adapt on) or CPI/CPI_last - 1 passes the legacy trigger. The legacy kit (`world/kits/bargain.py`: `demand`, `offer`, `power`, `p_fail`, `settle`) gives the settlement: power b = bargain.power(U, mil) + prolabour_gain x gov[0]; p_round = p_fail; rise = (1 - p_round) settle(no fail) + p_round settle(fail). W *= 1 + rise; the next round is `round_months` later.
8. **DA and trend growth** between rounds: W *= (1 + kappa x da_rule x da_rise) x exp(g), with g = `foodp.g_A` when `foodp.on`, else `wage.real_growth`/12.
9. **Dispute on.** p_on = 1 - (1 - p_strike)(1 - p_lock)(1 - p_round). Struck share S = min(0.35, U phi size).
   - Plain run (expected values): a = a (1 - hs) + (1 - a) p_on, with hs = 1 - exp(-lam0 (1 + lam1 mediation)).
   - Ensemble (`shocks`): a dispute starts with probability p_on; it ends with probability 1 - exp(-lam0 (1 + lam1 mediation) D^lam2) (`_settle`-style hazard in `step`, D = months since start). Draws use `sim.rng("labour")`.
10. **Gheraos** G += g_decay (target - G), target = (g_eta1 S_exp (1 - police) + g_eta2 headload (U (1 - headload_act))) / g_decay (`_g_target`).
11. **Militancy** M = (1 - m_decay) M + m_decay signal; signal = clip(struck-weighted share / its 1961 value + m_omega_g mean(G)/G_base, 0, 5) (`_m_signal`). Relative reputation rel = M/M0 - 1.
12. **Effects** (only when `labour.on` = 1; values are against the 1961 `base_cut`):
    - struck share by sector: cut = clip(struck - base_cut, -0.2, 0.5) -> `m["lab_cut"]`;
    - union wage factor: lab_w[sector] = clip(1 + sum share (W/W0)/wi - 1, w_lo, w_hi) -> `m["lab_w"]`;
    - capacity drag exp(-phi_m rel) -> `m["inv_drag"]`;
    - flight = flight_chi max(0, rel - m_thresh); cashew and coir capacity multiplied by (1 - flight) (a capacity loss, applied in place);
    - `m["lab_psi"]` (unit psi by sector) and `m["lab_strike_pay"]`.
13. **Published only.** `m["labour"]`: mandays_m = sum(share a S employment) x 26 / 1e6 (million mandays a month), nokkukooli = nk_tau G_headload, flight, drag, rel, per-unit U, active, S, W, gap, p; `striking` flag. Nokkukooli and strike pay are held (no money flow).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| world cache | `core_v3_out/labour_1961-12.pkl`: legacy units, W, rounds, militancy, bargain config (cut-keyed, `load_labour`) |
| education core | `lit_scale(sim)` and society literacy (`soc.lit`), else `labour.literacy_fallback` |
| politics | `pol.pw.gov["parties"]` (ministry) |
| state fields | `hist["cpi_hist"]`, `hist["u_prev"]`, `hist["wi"]`, `sec.surplus`, `sec.output`, `sec.cap`, `sec.employment`, `sec.util` |
| levers | all `labour.*` levers below; `foodp.g_A`, `foodp.on`, `wage.real_growth`, `pub`-free |
| `common.py` | not used (the legacy bargaining kit is in `world/kits/bargain.py`) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| production | `m["lab_cut"]` (struck share), `m["lab_w"]` (wage factor), `m["lab_psi"]`, `m["lab_strike_pay"]` |
| production | `m["inv_drag"]` (capacity growth drag); capacity loss on cashew and coir (`sec.cap`) |
| hartals_core, fdi_core | `m["labour"]["mandays_m"]` (strike and lockout man-days; reputation base) |
| justice_core | `m["labour"]["mandays_m"]` (excess over the baseline drives the political-killing rate) |
| politics (read) | `m["labour"]["striking"]` (published) |
| abkari_core | toddy unit `share` is rescaled by tappers (`E/E0`) |
| ledger | none (strike pay and capital flight are held as published values) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `labour.on` | 1 | switch | policy | Core on (1) or old path (0) |
| `labour.units` | table | table | calibration | The eleven units: sector, share, density and target, phi, psi, kappa, blocs, first round |
| `labour.onset0` | 0.02 | probability a month | calibration | Baseline dispute onset per unit |
| `labour.lockout0` | 0.005 | probability a month | calibration | Baseline lockout onset |
| `labour.b_gap` | 8.0 | logit | calibration | Onset logit per unit real-wage erosion (guess) |
| `labour.b_infl` | 3.0 | logit | calibration | Onset logit per unit inflation above `infl_base` (guess) |
| `labour.b_uh` | 2.0 | logit | calibration | Onset logit per unit density x rivalry (guess) |
| `labour.b_opp` | 1.0 | logit | calibration | Onset logit per unit opposition share (guess) |
| `labour.b_election` | 0.5 | logit | calibration | Onset logit in an election period (guess) |
| `labour.b_police` | 1.0 | logit | calibration | Onset logit per unit police posture (guess) |
| `labour.b_unemp` | 5.0 | logit | calibration | Damping per point of unemployment above the cutover (guess) |
| `labour.infl_base` | 0.03 | share a year | calibration | Inflation the baseline carries (fallback) |
| `labour.l_squeeze` | 3.0 | logit | calibration | Lockout logit per unit profit squeeze (guess) |
| `labour.l_gherao` | 2.0 | logit | calibration | Lockout logit per unit gherao intensity (guess) |
| `labour.l_irlaw` | 1.0 | logit | calibration | Lockout logit per unit IR-law lever (guess) |
| `labour.settle_lam0` | 0.35 | hazard | calibration | Settlement hazard scale (Neon 0.25-0.45) |
| `labour.settle_lam2` | 0.6 | exponent | calibration | Duration exponent of the settlement hazard |
| `labour.mediation` | 0.3 | index | policy | State mediation effort, 0-1 |
| `labour.mediation_gain` | 1.0 | share | calibration | Rise of the settlement hazard per unit mediation (guess) |
| `labour.density_speed` | 0.01 | share a month | calibration | Monthly speed of density toward target (about 6-year half-life) |
| `labour.density_lit` | 0.5 | elasticity | calibration | Density target rise per unit literacy above 1961 (guess) |
| `labour.density_law` | 0.2 | share | calibration | Density target rise per unit IR-law lever (guess) |
| `labour.bloc_speed` | 0.02 | share a month | calibration | Monthly speed of bloc shares to target (guess) |
| `labour.bloc_gov_gain` | 0.3 | share | calibration | Rise of a bloc's target share while its party governs (guess) |
| `labour.bloc_parties` | table | table | calibration | Parties behind each bloc (Left, Congress, other) |
| `labour.ministry_1961` | [kerala_state_congress, muslim_league] | list | calibration | Ministry when politics is off |
| `labour.election` | 0 | switch | policy | 1 in an election campaign (dated, set at halts) |
| `labour.ir_law` | 0.0 | index | policy | Strength of industrial-relations law |
| `labour.police` | 0.4 | index | policy | Police posture toward strikes, 0 hands off to 1 hard |
| `labour.headload_act` | 0.0 | index | policy | Headload Workers Act in force (0-1) |
| `labour.prolabour_gain` | 0.1 | share | calibration | Added bargaining power while the Left governs (guess) |
| `labour.da_rule` | 1.0 | share | policy | DA rule switch (1 = 3-month-lagged DA) |
| `labour.w_lo`, `labour.w_hi` | 0.8, 1.6 | index | calibration | Floor and ceiling of a sector's union wage factor |
| `labour.strike_pay` | 0.1 | share | calibration | Wage share paid to strikers (held) |
| `labour.nk_tau` | 0.025 | share | calibration | Nokkukooli surcharge per unit headload gherao (held) |
| `labour.g_eta1`, `labour.g_eta2` | 0.5, 0.05 | share | calibration | Gherao inflow per struck share; per unit headload density |
| `labour.g_decay` | 0.2 | share a month | calibration | Monthly decay of gheraos (guess) |
| `labour.m_decay` | 0.014 | share a month | calibration | Monthly decay of militancy (half-life about 4 years) |
| `labour.m_omega_g` | 0.5 | share | calibration | Weight of gheraos in the reputation signal (guess) |
| `labour.phi_m` | 0.8 | elasticity | calibration | Capacity drag per unit relative reputation (`inv_drag`; Neon 0.6-1.1) |
| `labour.m_thresh` | 1.0 | share | calibration | Reputation above 1961 beyond which capital flight starts |
| `labour.flight_chi` | 0.004 | share a month | calibration | Capacity relocated a month per unit reputation above threshold |
| `labour.adapt` | 1 | switch | calibration | V3-256 strike-level fix on (1) |
| `labour.adapt_anchor` | 1 | switch | calibration | With adapt: density target anchored at the 1961 value |
| `labour.adapt_mandays0` | 1.0 | million mandays a year | calibration | 1961 mandays the dispute size is fitted to (adapt on) |
| `labour.mandays0` | 0.8 | million mandays a year | calibration | Same, when adapt is off (a guess) |
| `labour.adapt_trigger_net` | 0.12 | share | calibration | Net erosion that calls a round early (adapt on) |
| `labour.literacy_fallback` | 0.55 | share | calibration | Literacy when society is off |

Also read: `labour.onset0`-linked `bp` round settings (`round_months`, `trigger`, `p0`) from the cache, and `foodp.g_A`, `foodp.on`, `wage.real_growth` (trend real wage growth; see the world pages).

## Calibration and data
- The cutover units, wage index, last and next rounds, militancy, bargaining kit and CPI come from the approved World at 1961-12, cached in `core_v3_out/labour_1961-12.pkl` (keyed by cut, V3-73).
- Three units without rounds (construction, headload, agriculture) use Neon's values (`labour.units`); their density and phi are Neon bands, treated as guesses.
- Onset coefficients (b_*, l_*), density and bloc speeds, gherao and militancy parameters are GUESSES from Neon round 3 (marked "guess" in the lever notes).
- V3-256: the baseline mandays were 1,118 (1962) and 4,495 (1971) against Hydrogen's 1,058, 869, 2,318 and 685; `labour.adapt` ties the level to Hydrogen item 5 (adapt_mandays0 = 1.0 million a year).
- Sizes are fitted at calibration: `size` = min(1, mandays0 / raw baseline mandays), so a year's baseline mandays match the lever.

## Tests
`sim/tests/`:
- `test_core_v3_labour.py`: off is the old path; cutover month neutral; baseline mandays and the price-crisis path; union wage factor; reputation drag and invariants; draws keyed by seed; off never flags a strike in an ensemble.
- `test_core_v3_labour_adapt.py`: level within Neon's band and near Hydrogen; no runaway drift (red flag); off is the old baseline.
- `test_core_v3_r12cores.py`: all new round-12 cores off singly and together are bit-identical to the pre-round-12 path (168 months); all-on ensemble balances each month.

## Known faults, held items and policy decisions
- **Engine fault, fixed (V3-256).** V3-68 drifted mandays lost upward (1971/1962 ratio about 4), because each unit's density target sat far above its 1961 density and density drove the struck share, onset and bargaining power. Fixed by `labour.adapt` (1), which anchors density at 1961 and moves rounds to net erosion. Residual: the baseline is a fit, not an independent result.
- **Known miss (NEW-CORES-R12).** Crime and political killings are flat where the real series rose after 1967 (this core feeds justice's killings through `labour.election`-linked and mandays terms).
- **Held (published, not posted).** Nokkukooli surcharge, strike pay and capital flight as money flows (capacity loss is applied; the flows are not).
- **Policy decisions (levers, not canon).** `labour.ir_law`, `labour.headload_act`, `labour.mediation`, `labour.police`, `labour.election`, `labour.units` table values (density, phi, psi) are dated or table levers; the year cycle sets them at halts.
- **Stale documentation.** ASSUMPTIONS V3-68 says the switch defaults to 0 (the lever file has 1).
- **Guesses.** Every b_*, l_*, density, bloc, gherao and militancy coefficient is marked as a guess in `core_v3.yaml` and is not backtested against a real series.
