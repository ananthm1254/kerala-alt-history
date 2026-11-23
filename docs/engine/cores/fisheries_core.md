# fisheries_core (`sim/kerala_sim/core_v3/fisheries_core.py`)

**Switch:** `fish.on` (default 1; 0 = the fisheries sector follows its capacity as before; bit-identical).
**V3 numbers:** V3-259 (core), V3-260 (environment link, `env_prawn_est`, held at 1.0 here). **Design source:** `collab/core-v3/NEW-CORES-R12.md` section 6; Hydrogen round 12 item 6.

## Purpose
Models Kerala's marine fisheries: three Schaefer stocks (pelagic, demersal, prawns) harvested by three fleets (country craft, motorised boats, trawlers), a dated monsoon trawl ban, a cold chain that caps frozen-prawn exports, and trawler-country clashes. It scales the fisheries sector's output and exports by catch against a reference path, and publishes clash events for justice.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.act.X`, `self.ref.X` | 3-vector, share of K | stocks on the actual and reference paths (clipped to [0.05, 1.2]) |
| `self.act.V`, `self.ref.V` | 3-vector, vessels | fleets on the actual path (investing) and reference path (following sector capacity) |
| `self.C` (`BoundedStock`, `common.py`) | tonnes a month | cold-chain capacity, bounded |
| `self.K` | 3-vector, tonnes | stock carrying capacities, solved at the cutover |
| `self.q` | 3x3 | catchability by fleet and stock, solved at the cutover |
| `self.H0`, `self.u`, `self.d0`, `self.V0` | fixed | cutover catch, targeting, days, vessels |
| `self.cap0`, `self.cpue0` | scalars | first-month sector capacity and CPUE, the reference values |
| `state.hist["fisheries"]` | dict | written empty at calibration |

## Model
- **Schaefer surplus-production model** in units of carrying capacity: `X(t+1) = clip(X + (r/12) X (1 - X) - harvest/K, 0.05, 1.2)`. Source: Schaefer (1954) logistic surplus production; Neon round 12 section 6 for the parameters.
- **Harvest-ceiling cap**: a month's catch is capped at `fish.hbar x X x K`, shared pro rata among fleets (ad hoc cap, not a standard model).
- **Catch equation (Baranov-style effort x catchability x stock)**: `H = q V d u X`, the catch per fleet and stock; `q` solved at the cutover from the catch shares.
- **Fleet investment (partial adjustment on returns)**: vessels grow with `iota max(0, pi - r_fin)` and retire at `delta`, a return-based investment rule with a finance hurdle. Ad hoc form, with the finance rate as the hurdle.
- **Cold-chain investment (threshold rule)**: capacity grows with `iota_c max(0, util - 0.85) C` plus public capex, and wears at `delta_c`. Ad hoc threshold rule; `BoundedStock` holds the stock.
- **Clashes**: Poisson draw (ensemble) or expected value (plain run) with rate `kappa_c (V_t / V_0) max(0, 1 - CPUE_country / CPUE_0)(1 - 0.5 ban)`. Ad hoc rate.
- **Ad hoc rules:** the monsoon effort factor (`fish.season`), the trawl-ban fraction `ban = ban_days/92` applied to trawler days in June-August, and the prawn-export cap `min(theta x prawn catch, C)`.

## How it works (each month; yearly steps marked)
1. **Reference path**: `V_ref = V0 x cap / cap0`, where `cap` is the sector's capacity (`sim.state.sec.cap[4]`).
2. **Catch** (`_catch`): effort `E_fg = V_f days_f u_fg q_fg`, `days_f = d0_f x season[m] x (1 - ban x [f = trawler] x monsoon)`; raw catch `E_fg X_g`; the stock ceiling scales each stock's total to `hbar x X_g x K_g` if exceeded.
3. **Stocks** (Schaefer): `r_act = r x [1, 1, env_prawn_est]` (prawn recruitment from the environment core, 1.0 when off); `X_g += (r_g/12) X_g (1 - X_g) - H_g/K_g`, clipped to [0.05, 1.2]. The reference path uses `r` and no ban.
4. **CPUE**: `cpue_f = sum_g H_fg / (V_f d0_f u_fg)`; `rel_f = cpue_f / cpue_f0`.
5. **Fleet investment** (yearly-rate, divided by 12 monthly): `pi_f = pi0_f x rel_f + subsidy_f`; `V_f += (iota_f max(0, pi_f - r_fin) - delta_f) V_f / 12`, floored at 0.
6. **Cold chain**: `prawn = H_prawn`; `qexp = min(theta x prawn, C)`; `util = theta prawn / C`; `C += (iota_c max(0, util - 0.85) C + cold_capex cold0 - delta_c C)/12` (via `BoundedStock`).
7. **Outputs**: volume multiplier `vol = clip(H_act / H_ref, 0.5, 1.5)` written to `m["fish_vol"]`; export multiplier `exp_mult = (qexp / qexp0) / (qref / qexp0)` applied to `xs_mult[4]`, clipped to [0, 1.5]; clash rate `lambda` (step 5 formula) with Poisson draw in ensemble mode.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `state.sec.cap[4]` | sector capacity (reference fleets and cap0) |
| `env_prawn_est` (`sim.m`) | prawn recruitment multiplier (V3-260; 1.0 when environment core off) |
| `xs_mult` (`sim.m`) | prawn export cap multiplier applied at index 4 |
| levers `fish.*`, `fisheries.*` (23 named; see Levers) | stocks, fleets, catch, subsidy, ban, cold chain |
| `state.label` | month of year (season and ban) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| production (supply-led sector 4) | `sim.m["fish_vol"]` (volume multiplier) |
| `xs_mult[4]` (export sector) | prawn export cap multiplier |
| justice | `sim.m["fisheries"]["clashes"]`, `["lambda"]` (expected clashes) |
| state | `sim.m["fisheries"]` (landings, stocks X, fleets V, CPUE, cold chain, util, export mult) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `fish.on` | 1 | switch | calibration | 0 = bit-identical, no effect on other cores |
| `fisheries.ban_days` | 0 | days a year | policy | dated monsoon trawl-ban days (0 = none; real Kerala ban from 1988, 47 days) |
| `fisheries.subsidy_rate` | [0.0, 0.0, 0.25] | per year | policy | mechanisation subsidy added to fleet return (trawlers at 0.25, Neon's Indo-Norwegian phase) |
| `fisheries.cold_capex` | 0.04 | share a year | policy | public cold-chain investment as share of cutover capacity (GUESS) |
| `fish.r` | [0.9, 0.5, 1.5] | per year | calibration | intrinsic growth, pelagic, demersal, prawns (GUESS) |
| `fish.x0` | [0.8, 0.8, 0.8] | share of K | calibration | stocks at cutover (GUESS, moderately fished) |
| `fish.landings0` | 340000 | tonnes a year | calibration | marine landings at cutover (Hydrogen item 6) |
| `fish.group_share0` | [0.59, 0.325, 0.085] | share | calibration | stock shares of landings, 1961-65 averages (Hydrogen item 6) |
| `fish.share0` | 3x3 | share | calibration | fleet shares of stock catch (GUESS, shaped on Hydrogen) |
| `fish.u` | 3x3 | weight | calibration | targeting by fleet and stock (GUESS) |
| `fish.v0` | [21000, 170, 37] | vessels | calibration | fleets at cutover (country craft 21,000; Hydrogen item 6) |
| `fish.delta` | [0.01, 0.03, 0.03] | per year | calibration | vessel retirement (GUESS) |
| `fish.iota` | [0.2, 0.8, 1.0] | x | calibration | fleet investment speed on return above finance rate (GUESS) |
| `fish.pi0` | [0.13, 0.30, 0.30] | per year | calibration | return on a vessel at cutover CPUE (GUESS) |
| `fish.r_fin` | 0.12 | per year | calibration | finance rate vessels must beat (GUESS) |
| `fish.days` | [1.0, 1.0, 1.0] | index | calibration | relative fishing days by fleet at cutover |
| `fish.season` | 12-vector, mean 1 | index | calibration | monthly effort; monsoon months halved for small craft (GUESS) |
| `fish.hbar` | 0.35 | share a month | calibration | max share of a stock one month's catch can take (GUESS) |
| `fish.theta` | 0.22 | share | calibration | share of prawn catch of export grade (Hydrogen: 4.8 kt exported against about 22 kt landed) |
| `fish.cold0_x` | 1.25 | x | calibration | cold-chain capacity over export-grade prawns (GUESS) |
| `fish.iota_c` | 0.5 | per year | calibration | cold-chain investment speed above 85% use (GUESS) |
| `fish.delta_c` | 0.03 | per year | calibration | cold-chain wear (GUESS) |
| `fish.kappa_c` | 0.1 | events a month | calibration | clash rate scale (GUESS; published for justice) |

## Calibration and data
Cutover values come from Neon round 12 section 6 and Hydrogen round 12 item 6. Landings (340,000 tonnes a year, against 344.7 thousand in 1960 and 339.2 thousand in 1965) and stock shares are Hydrogen 1961-65 averages. Country-craft fleet (21,000) is Hydrogen (20,450 in 1957, 21,700 in 1965). Export share (`fish.theta` 0.22) is from Hydrogen's 4.8 kt exported in 1961-62 against about 22 kt landed. Most other values are GUESS: `r`, `x0`, `pi0`, `iota`, `delta`, `share0`, `u`, `days`, `season`, `hbar`, cold-chain values and `kappa_c`. Carrying capacities `K` are not data; they are solved at the cutover so that the stocks sit at `x0` with the cutover harvest.

## Tests
`sim/tests/test_core_v3_fisheries.py`:
- `test_off_publishes_nothing`: switch off publishes no keys.
- `test_cutover_neutral`: at the cutover the multipliers are 1.
- `test_red_flags_stocks_exports_and_neutral_reference`: stocks, exports and reference path behave within bands.
- `test_overfishing_without_a_ban_and_the_ban_helps`: overfishing without a ban; a ban helps the stocks.
- `test_subsidy_and_clashes`: subsidy raises fleets; clashes rise as expected.
- `test_ensemble_keyed_and_balanced`: ensemble draws keyed and balanced.

The cold chain's `BoundedStock` update rule is in `common.py` and was not read for this page.

## Known faults, held items and policy decisions
- **Policy decision:** no trawl ban by default (`fisheries.ban_days` 0; V3-259). The real ban dates from 1988 and is a dated lever.
- **Policy decision:** the trawler subsidy default 0.25 is Neon's Indo-Norwegian phase value (V3-259).
- **Held (from facts sheet, V3-259):** the environment link (`env_prawn_est` multiplier is 1 here; V3-260 wires the environment core in, the held item is its use in this core's return), hazards' rough-sea days, diesel and the world frozen-prawn price, the fiscal subsidy lines (the subsidy only raises fleet returns), coastal crew income, politics.
- **Engine note:** the reference path is the no-ban, no-cold-chain-cap twin; `fish_vol` and `exp_mult` are ratios against it, so the cutover values are 1.0 by construction.
- **Engine note:** `fish.kappa_c` clash rate uses `(1 - rel[0])` (country-craft CPUE) only; trawler and motorised CPUE do not enter the clash rate. This is a modelling choice to log, not a bug.
- Source: V3-259, V3-260 in `collab/core-v3/ASSUMPTIONS.md`; design notes in `collab/core-v3/NEW-CORES-R12.md`.
