# production_core (`sim/kerala_sim/core_v3/production.py`)

**Switch:** always on (no `.on` lever; the supply-led and demand-led split is fixed). The sub-layers switch on their own levers: `foodp.on`, `lewis.on`, `hartals.on`, `diffusion`, `urban`, `labour`, `infra` and `crop_on` (see Inputs).
**V3 numbers:** V3-11 (production kernel stays out of the loop), V3-12 (employment outside the 13 sectors), V3-37 (home rice trend), V3-40 (July wage settlement), V3-45 (Neon price and wage formation), V3-56 (relative sector wage), V3-62..65 (crop layer), V3-68 (labour), V3-70 (diffusion), V3-97 (Lewis regime), V3-105 (power rationing), V3-213 (agglomeration), V3-254 (public payroll), V3-255 (hartals), V3-259 (fisheries). **Design source:** `production.py` docstring (V3-11); Neon round for the wage and price block (V3-45, V3-97).

## Purpose
Turns capacity and demand into monthly output, employment, wages and sector surplus for the 13 sectors. Supply-led sectors are indices 0-5 (by the code: 0 rice, 1 plantations, 2 coconut and coir, 4 fisheries; sectors 3 and 5 are primary sectors whose names are in `state.SECTORS`, not checked) and produce capacity x season x weather. Demand-led sectors (6-10, 12) follow last month's sales with partial adjustment, limited by capacity. Sector 11 is public administration (`PAE`), whose output grows with `pub.real_growth`. Capacity growth itself is set in `market_trade.py` (DemandCore); this page covers the monthly flow.

## Model
- **Capacity-times-season supply (ad hoc rule).** Supply-led output is capacity x season x reference utilisation (fixed coefficients; sectors 0-5 by the code, see Purpose). Capacity growth comes from `market_trade` and `prod_core`, not here.
- **Partial adjustment to target with an inventory gap (stock-flow, ad hoc).** Demand-led output moves towards a target of sales plus inventory correction, at `prod.adjust`; the inventory gap closes at `inv.gap_speed`. Target is clipped to `cap x umax`.
- **Employment elasticity with labour hoarding (power law with EMA).** `L = emp0 x (q_sa_ema / n0)^theta`, theta by sector (`labour.elasticity`); the output signal is an EMA at `labour.hoarding`. Ad hoc; no standard labour-demand model is named in the code.
- **Neon price and wage formation (V3-45, ad hoc pass-through block).** `dlw = beta_w x pi_bar + psi_l x (u_ref - u_prev) + g_A`, with `pi_bar` an EMA of inflation (`eta_w`). The Neon round names the block; the functional form is as written in the code.
- **Lewis dual-economy wage regime (V3-97, logistic switch).** Below the turning point (`lewis.u_ltp`, steepness `lewis.kappa`) wages follow an inflation-indexed surplus rule with trend growth `lewis.g_surplus`; above it, a tight-labour push (`lewis.gamma_w`) and productivity pass-through (`lewis.gamma_a`) take over. The switch is logistic in unemployment.
- **Legacy Phillips-type wage rule (ad hoc, used when `foodp.on` is 0).** `dlw = wage.index x pi + wage.phillips x (u_ref - u_prev) + wage.real_growth / 12`, with a July catch-up of last year's CPI rise (`wage.july_index`, V3-40).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `sec.cap`, `sec.util` | (13,) lakh Rs of real output a month | capacity (owned by DemandCore) and utilisation `q / cap` |
| `sec.output`, `sec.wage_bill`, `sec.surplus`, `sec.employment` | (13,) | this month's nominal output, wage bill, output less wage bill, and employment |
| `cal["uref"]`, `cal["season0"]`, `cal["n0"]`, `cal["q0"]`, `cal["wb0"]`, `cal["emp0"]` | (13,) | calibration references at the 1961-12 cutover |
| `hist["q"]`, `hist["q_sa_ema"]` | (13,) | last month's real output; EMA of seasonally adjusted output (labour hoarding) |
| `hist["wi"]`, `hist["wi_pae"]`, `hist["pi_bar"]`, `hist["lewis_A_prev"]` | index / rate | wage index, EMA of inflation, Lewis productivity memory |
| `hist["u_prev"]`, `hist["rel"]` | rate, (13,) | last month's unemployment (read from households) and the relative sector wage |

## How it works (each month; yearly steps marked)
1. **Season** (`season`): rice factor = `season_crop["rice_food"]` when `crop_on`, else `rice_profile_m`; others 1.
2. **Supply-led output** (`step`): `q[sl] = cap * season * uref`. If `crop_on`, plantations (sector 1) and coconut and coir (sector 2) are multiplied by `crop_volume`; else rice by `rice.supply_factor` (V3-37). Sector 4 (fisheries) is multiplied by `fish_vol` when present.
3. **Demand-led output**: `target = sales_real + inv.gap_speed * (inv_mult * sales_ema - inventory)`; `q[dl] = (1 - prod.adjust) * q_prev + prod.adjust * clip(target, 0, cap * umax)`, with `umax = prod.umax * max(uref, 1)`.
4. **Public administration**: `q[11] = cal.q_pae0 * (1 + pub.real_growth)^(n/12)`.
5. Zero capacity gives zero output. Multipliers then apply in order: `diff_tfp` (supply-led, V3-70), `urban_tfp` (supply-led, V3-213), lost-days factor `1 - clip(lab_psi * lab_cut + hartal lost, -0.2, 0.6)` (labour and hartals), hartal `n_mult`, and `infra.pow_mult` (power rationing, V3-105).
6. **Output value**: `out = q * p` (p = price from market_trade).
7. **Employment** (`step`): `L = emp0 * (q_sa_ema / n0)^theta`, theta = `labour.elasticity` by sector, with `q_sa_ema` an EMA at `labour.hoarding`. Public employment `L[11] = emp0[11] * (1 + pub.emp_growth)^(n/12)`, or `payroll.idx` when the payroll module is present (V3-254).
8. **Wage index** (`step`), two regimes:
   - Neon regime (`foodp.on` > 0): `dlw = foodp.beta_w * pi_bar + foodp.psi_l * (u_ref - u_prev) + foodp.g_A`, with `pi_bar` an EMA of log CPI change (`foodp.eta_w`). Under `lewis.on` > 0 the Lewis regime blends a surplus-regime rule (`lewis.phi_pi * pi_bar + (1 - sw) * lewis.g_surplus + sw * (push + g_A)`) using a logistic switch `sw` at `lewis.u_ltp` with steepness `lewis.kappa`.
   - Legacy regime: `dlw = wage.index * pi + wage.phillips * (u_ref - u_prev) + wage.real_growth / 12`.
   - Either way, `wi = wi_prev * exp(clip(dlw, -0.02, 0.03))`. In the legacy regime, in July, `wi *= 1 + wage.july_index * clip(CPI_{t}/CPI_{t-12} - 1, -0.05, 0.30)` (V3-40).
9. **Wage bill**: `wb = wb0 * (q / q0) * wi * rel`. With `labour.on`, the union factor and struck wages apply (V3-68). `wb[11] = 0`.
10. **Books**: `surplus = out - wb`; `sec.util = q / cap`; `m["gdp"] = sum(out)`.

Yearly steps: none inside this core. The January and December steps sit in `prod_core.py` (annual kernel) and `households.py` (mobility).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `market_trade` (PricingCore) | `m["p"]` price by sector; `sec.cap`, `cal.uref`; `h["sales_real"]`, `h["sales_ema"]`, `sec.inventory`, `cal.inv_mult` |
| `crop_core` | `m["season_crop"]`, `m["crop_volume"]` (when `crop.on`) |
| `diffusion` | `m["diff_tfp"]`, `m["fish_vol"]` (fisheries, V3-259) |
| `urban_core` / `urban_ext` | `h["urban_tfp"]` (V3-213) |
| `labour_core` | `m["lab_psi"]`, `m["lab_cut"]`, `m["lab_w"]`, `m["lab_strike_pay"]` (V3-68) |
| `hartals_core` | `h["hartals"]` with `lost`, `n_mult` (V3-255) |
| `infra_core` | `m["infra"]["pow_mult"]` (V3-105) |
| `households` / `fiscal` | `h["u_prev"]` (unemployment), `m["pi_lag"]`, `h["cpi_hist"]` |
| `payroll` | `sim.m["payroll"]["idx"]` (when present, V3-254) |
| Levers | `prod.adjust`, `prod.umax`, `inv.gap_speed`, `labour.elasticity`, `labour.hoarding`, `pub.real_growth`, `pub.emp_growth`, `rice.supply_factor`, `foodp.*`, `lewis.*`, `wage.*`, `hartals.on` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `market_trade` | `m["q"]`, `m["out"]`, `m["gdp"]`; `sec.output`, `sec.util`, `sec.surplus` |
| `households` | `m["wb"]` (wage bill, private sector), `m["surplus"]`, `m["L_s"]` (employment by sector, to employment totals), `m["q"]` |
| `prod_core` | `m["q"]`, `m["out"]`, `m["L_s"]`, `m["gdp"]` (summed to the year) |
| `fiscal` / `labour_core` | `m["wb"]`, `m["gdp"]`, `sec.wage_bill` |
| `state` | `h["q"]`, `h["q_sa_ema"]`, `h["wi"]`, `h["wi_pae"]`, `h["pi_bar"]`, `h["lewis_A_prev"]` |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `prod.adjust` | 0.5 | share a month | calibration | demand-led output moves to last month's sales at this speed |
| `prod.umax` | 1.3 | x | calibration | utilisation ceiling of demand-led sectors, times max(1, cutover utilisation) |
| `inv.gap_speed` | 0.3 | share | calibration | demand-led output corrects the inventory gap at this speed |
| `labour.elasticity` | [0.15, 0.6, 0.6, 0.6, 0.5, 0.6, 0.7, 0.8, 0.8, 0.7, 0.5, 0.0, 0.5] | elasticity | calibration | employment elasticity to deseasonalised output by sector |
| `labour.hoarding` | 0.15 | share a month | calibration | EMA weight of employment's response (labour hoarding) |
| `pub.real_growth` | 0.01 | a year | policy | government output volume |
| `pub.emp_growth` | 0.01 | a year | policy | public employment and pay bill volume |
| `rice.supply_factor` | 1.0 | x | calibration | home rice output factor on the model path, dated (V3-46); used only when `crop.on` is 0 |
| `wage.index` | 0.8 | x | calibration | legacy wage indexation to inflation (used when `foodp.on` 0) |
| `wage.phillips` | 0.15 | x | calibration | legacy: monthly wage growth per unit fall in unemployment |
| `wage.real_growth` | 0.01 | a year | calibration | legacy trend real wage growth |
| `wage.july_index` | 1.0 | share | calibration | share of last 12 months' CPI rise passed into wages each July (V3-40) |
| `foodp.on` | 1.0 | switch | calibration | 1 = Neon price and wage formation (V3-45); 0 = legacy wage index |
| `foodp.beta_w` | 0.7 | x | calibration | wage indexation to EMA of inflation (Neon) |
| `foodp.eta_w` | 0.25 | x | calibration | EMA weight of last month's inflation |
| `foodp.psi_l` | 0.01 | x | calibration | labour tightness in wages |
| `foodp.g_A` | see lever file | rate a month | calibration | trend productivity growth in wages (read in code; value not fetched) |
| `lewis.on` | 1 | 0/1 | policy | 1 = labour-surplus wage regime (V3-97) |
| `lewis.u_ltp` | 0.05 | share | calibration | unemployment rate of the Lewis turning point |
| `lewis.kappa` | 80 | x | calibration | steepness of the regime switch |
| `lewis.phi_pi` | 0.7 | share | calibration | indexation to inflation under the regime |
| `lewis.g_surplus` | 0.0006 | a month | calibration | trend real wage growth while in surplus (= `foodp.g_A`) |
| `lewis.gamma_w` | 0.5 | a year | calibration | wage push of a tight labour market after the turning point |
| `lewis.gamma_a` | 0.3 | share | calibration | share of productivity growth passed into wages after the turning point |
| `hartals.on` | 1 | switch | policy | 1 = hartals core lost days enter wages and output (V3-255) |
| `rice.crop_real`, `crop.on` | see lever file | | | used by `crop_core`; read here only through `season_crop` |

## Calibration and data
- `calibrate` (production.py, `Production.calibrate`) sets every reference from the 1961-12 cutover state: `uref = util / season0`, `n0 = output / season0`, `q0`, `wb0`, `emp0`. `season0_rice` is the December value of the plain rice profile (1.6104 at the paddy share, via `kits.rice_profile`) or the crop-layer value when `crop.on`.
- `emp_other` holds employment outside the 13 sectors constant (V3-12).
- The wage and price levers take their cutover values from the Neon rounds (V3-45, V3-97) and the Gemini part 4 pass-through notes. Values marked GUESS in the lever notes are estimates, not sourced figures.
- Data files: the state comes from the approved World cut via `state` and `marks` (`s.marks["employed"]`, `s.marks["unemployment_rate"]`). Not checked in this pass.

## Tests
Not determined in this pass. Look for tests that import `kerala_sim.core_v3.production` in `sim/tests/` (not searched).

## Known faults, held items and policy decisions
- **Engine fault (capacity, the known fault; the step is in `market_trade.py`):** `prod.cap_pull` = 1.0 by default. The supply-led capacity step then sets `dcap[sl] = pull * cap * prod_gm` with the investment term weighted to zero, so investment builds no supply-led capacity; `prod_gm` follows the kernel's value-added growth (`prod_core.py`). This core's output then grows only with that kernel path. Source: GROWTH-LEVERS-1962-71.md; V3-1962-PLAN.md section 4 (items G1-G7).
- **Engine fault (kernel growth):** the kernel is driven by the 12-month trend of real output, which includes the weather-driven rice crop unless `prod.trend_ex_rice` = 1 (see `prod_core.md`). Source: V3-59.
- **Policy decision:** `pub.real_growth` and `pub.emp_growth` are set as dated policy levers (0.01 a year each), not derived from the budget.
- **Policy decision:** whether the wage regime runs Neon (`foodp.on`) or legacy, and whether the Lewis regime is on (`lewis.on`). Source: V3-45, V3-97.
- Not checked in this pass: ASSUMPTIONS V3-11, V3-12, V3-37 entries (only the V3 numbers cited in the code comments are listed here).
