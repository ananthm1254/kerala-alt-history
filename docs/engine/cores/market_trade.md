# market_trade_core (`sim/kerala_sim/core_v3/market_trade.py`)

**Switch:** `foodp.on` (default 1 = Neon price formation, 0 = legacy price rule); the rice and cost-push blocks sit inside the Neon branch. Other sub-switches are named in the Levers table (`india.on`, `rer.on`, `fix.mach_real.on`, `fix.dl_shared.on`, `foodp.cycle.on`, `foodp.flow_actual`, `foodp.row_anchor`).
**V3 numbers:** V3-13 (autonomous demand residual), V3-21 (tariffs, weak), V3-23 (ICOR and depreciation), V3-29 (accelerator in demand-led sectors), V3-39 (`prod.cap_pull`), V3-45 (Neon price and wage formation), V3-50 (India rice legs), V3-55 (Plan gate completion), V3-56 (real exchange rate), V3-85 (reserve floor), V3-88 (works), V3-91 (world income and exporter mass), V3-93 (realignment, Neon section 4), V3-96 (machinery shortfall), V3-99 (rice flow gap), V3-101 (rice parity anchor), V3-229 and V3-230 (machinery and demand-led list fixes), V3-265 (rice seasonal stock norm). **Design source:** module docstring (BRIEF market_trade_core; Gemini part 4 for pass-through and Armington); Neon round for `_neon` (V3-45, 2026-11-22).

## Purpose
Two classes in one file. `PricingCore` sets the month's sector prices, the six consumer-good prices and the CPI. `DemandCore` sets sector demand, exports, behavioural imports (Armington), rice trade legs, inventories and, through capacity growth, the supply side that `production_core` uses. Together they close the goods market each month; the BoP posts go to the external accounts.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `cal["pt_state"]` | (13,) | import pass-through state (log price effect), phased in at `pt.speed` |
| `h["p_dom"]` | (13,) | domestic price index (demand-supply part, carried forward) |
| `h["p_cp"]` | (13,) | cost-push price of the demand-led sectors (Neon) |
| `h["u_sm"]` | (13,) | 3-month smoothed log utilisation (mark-up driver) |
| `h["p"]`, `sec.price`, `m["p"]` | (13,) | sector price this month |
| `sec.inventory`, `h["sales_ema"]`, `h["sales_real"]` | lakh Rs (13,) | stock; 12-month EMA of sales; this month's real sales |
| `h["rice_dref"]` | lakh t | smoothed rice demand used by the seasonal norm (V3-265) |
| `h["rice_in_prev"]`, `h["row_arr_ema"]`, `h["rice_bind"]` | rice | India leg from last month; EMA of rest-of-world arrivals; quota binding share |
| `cal["M0"]`, `cal["theta"]`, `cal["Z"]`, `cal["xs"]` | (9,), (13,) | cutover import groups, demand scale-down, autonomous demand residual, export share |
| `cal["inv_mult"]` | months | target inventory over normal output (`inv.months` times the cutover) |
| `h["lic"]`, `h["rer_q"]`, `h["rer_f"]` | index | licence cut, real exchange rate index, squeeze factor |

## Model
- **Log demand-supply price response (ad hoc rule with clamp).** `dln = clip(eta x ln(clip(D/S, 0.2, 5)), +/- clamp)`; non-tradable and legacy prices move with it.
- **Import pass-through, partial adjustment (Gemini part 4; V3-93 speed).** `pt_t = pt_{t-1} + pt.speed x (pt.sector x ln PM - pt_{t-1})`, where `PM = import_world x E x tau_idx`. The sector share `pt.sector` embeds theta x phi of the source note.
- **Tradable/non-tradable price blend (ad hoc).** `p = w_tr x border + (1 - w_tr) x p_cost`, `w_tr = price.tradable_weight` (the exported share of output).
- **Rice flex price (Neon, V3-45; V3-99, V3-101, V3-265).** Stock term (`phi_s`) against the reserve norm, flow term (`phi_d`) on demand over supply, and import-parity pull (`phi_m`), clipped at `cap_food`. Ad hoc rule with named gains; Neon round gives the ranges.
- **Cost-push mark-up for the demand-led sectors (Neon, V3-45).** Unit cost `UC = a_L x wi x lab_w / (A x diff_tfp x urban_tfp) + a_T x PM + (1 - a_L - a_T) x P_F`; target `UC x (1 + mu0 + dmu) / (1 + mu0)`, with `dmu = gamma_up x max(0, u_sm) - gamma_dn x max(0, -u_sm)`; partial adjustment `lambda_nt`, capped at `cap_nt`. Sector price is a geometric mix `p_cp^w x p_dom^(1-w)`, `w = nt_costpush_weight`.
- **Geometric CPI (Neon, V3-45).** `CPI = cpi0 x sum(W) x exp(sum_g w_g ln Peff_g)`; legacy is arithmetic, `cpi0 x sum(W x Peff)`.
- **Autonomous demand residual with a scale-down (V3-13).** Sectors with cutover demand above normal output get `theta_s = (n0 - X) / D_dom`; sectors with a shortfall keep a constant residual `Z`.
- **Export demand (ad hoc, V3-56, V3-91).** `X = xs x exp(eps_world x g_world x n/12) x (N / N0) x (q/q0)^eps_X`, with eps_X `rer.eps_x`.
- **Armington import demand (Gemini part 4; `import.sigma`).** `M_g = M0_g x real_idx_g x (PM_g / PD_g)^(-sigma_g) x PM_g`; the real index is the consumption, production or investment index of the group. Licences cut it by `rbk.lic_pattern x lic`; reserve rationing (`finance.ration`, V3-85) then cuts it.
- **Capacity (ICOR, V3-23; accelerator V3-29; V3-39 blend).** See How it works step 9.
- **Rice stabilising imports (ad hoc, `rice.import_speed`).** Without `india.on`: `imp = max(0, speed x (cover_min x sales_ema - (inv + q - D)))`. With `india.on`, the India and rest-of-world legs (V3-50, V3-101) replace it.

## How it works (each month; yearly steps marked)
**PricingCore.step (start of month)**
1. **Demand-supply ratio.** `S = cap x uref`; `S_eff = S + inv.price_speed x (inv - inv_mult x sales_ema)`; with `india.on`, `S_eff[rice] += rice_in_prev`. `ratio = sales_real / S_eff`; `dln = clip(price.eta x ln(clip(ratio, 0.2, 5)), +/- price.clamp)`; `dln[PAE] = 0`.
2. **Import pass-through.** `PM = import_world x E x tau_idx`, `tau_idx = (1 + mean tariff) / (1 + mean tariff at cutover)`; `pt_state` moves as in Model.
3. **Prices, legacy (`foodp.on` 0).** `p_dom = p_dom x exp(dln)`; `p_cost = p_dom x exp(pt_state)`; `p = w_tr x bd + (1 - w_tr) x p_cost`, where `bd = E x import_world` except plantations, coconut/coir and cashew, which take `m.border`.
4. **Prices, Neon (`_neon`, `foodp.on` > 0).** Prices at the start of the step are frozen for the month.
   - Rice stock gap: `stock_m = sec.inv[rice] / sales_ema[rice]`; `pi_stock = phi_s x (s* - stock_m) / s*`; with `foodp.cycle.on` and before `foodp.cycle.end`, `pi_stock = phi_s x stock_gap` against the seasonal norm (V3-265).
   - Rice flow gap: `flow = clip(D / sup - 1, +/- 0.5)`, with `sup` = home crop on its index + India + rest-of-world arrivals when `foodp.flow_actual` (V3-99); else over cutover capacity plus the India leg and the stock term.
   - Parity: `pfm = India landed price` (`india.on`), or the rest-of-world landed price `P_row x (1 + row_wedge)` as the quota binds (`row_anchor`, V3-101); `wedge = (1 + tau_fz) / (1 + tau_0)`.
   - Rice price: `pi_F = pi_stock + phi_d x flow + phi_m x ln(wedge x pfm / p_dom_rice)`, then `dln_rice = clip(pi_F, +/- cap_food)`.
   - Cost-push, demand-led sectors 6-10 only (`dl`): `A = exp(g_A x n) x mean(growth_tfp_dl)`; `UC` and `target` as in Model; `u_sm = (2/3) u_sm + (1/3) ln(S_sales / cap uref)` (three-month smoothing); `step = clip(lambda_nt x (target - p_cp), +/- cap_nt x p_cp)`.
   - Sector price: `p_nt = p_cp^w x p_dom^(1-w)` for sectors 6-10; rice uses `p_dom`; then `p = w_tr x bd + (1 - w_tr) x p_cost`. `h["p_cp"]`, `h["p_dom"]`, `m["food_flow"]`, `m["rice_stock_m"]` are set here.
5. **PAE price.** `p[11] = wi_pae_idx` (1.0 if absent).
6. **Consumer goods and CPI.** `Pg = Mgs @ p` (six goods). Sales tax on goods 1, 2, 3, 5: `Peff x (1 + tax.sales.rate) / (1 + tax_0)`. Rice consumer price `Peff[0] = q_rat x (ration.price / ration_price0) + (1 - q_rat) x Pg[0]`. CPI per Model; `pi_lag = ln(cpi_{t-1} / cpi_{t-4}) / 3`.

**DemandCore.step (after households and fiscal)**
7. **Exports.** `xs = xs0 x India export factor x exp(growth.eps_world x world.income_growth x n/12) x (N / growth.N0) x (q/q0)^rer.eps_x x xs_mult`. `X_nom` uses the border price for sectors 0-3 and `p` otherwise; `works_X` adds to sector 7; `f_port` (V3-107) multiplies when present.
8. **Imports (Armington).** `PMg = import_world x E x (1 + tar) / (1 + tar0)`; `Cr = cons_goods / Peff`; `real_idx` by import group (consumer goods from `Cr`; fuel inputs from non-agricultural output; cashew from sector 3; intermediates from sectors 6-7; machinery from the investment index, with `fix.mach_real.on`). `arm = (PMg / PD)^(-sigma)`; `Mdem = M0 x real_idx x arm x PMg`. Works substitute machinery and intermediates (`works_Msub`, V3-88). Licences cut `M`; `finance.ration` returns the reserve cut `rc` (V3-85): `M = M x (1 - cut) x (1 - rc)`. Rationed demand spills to domestic consumer demand.
9. **Investment and machinery shortfall.** `I_real = (I_hh + Plan) / sum(alloc_i x p) + M0_machinery` (with `fix.mach_real.on` the machinery term follows the month's real machinery imports; `gate_compl_real` adds Plan completions, V3-55). The unmet machinery `short = (Mdem - M) / PMg` reduces `I_real` by `invest.mach_cut x short`, floored at 0.3 x `I_real` (V3-96).
10. **Domestic demand by sector.** `Nom = sum over goods of cons_goods x Mgs + spill + I_hh x alloc_i + G_purch x alloc_g + Plan x alloc_p + proc (rice)`; `Nom = Nom x theta + X_nom + works_Nom`; `Nom += Z x (1 + z.growth)^(n/12) x p`; `D_real = Nom / p`. The `rer.on` squeeze (V3-56) moves household investment from tradable to non-tradable sectors.
11. **Rice legs.** With `india.on`: India and rest-of-world legs from `sim.india.rice_legs` (quota-bound); otherwise the stabilising rule. `rice_imp_q` posts to inventory.
12. **Inventories and sales.** `inv_new = inv + q - D_real` (rice plus `rice_imp_q`); `sales_ema += (D_real - sales_ema)/12`; `rice_dref` EMA (V3-265).
13. **Capacity (yearly ICOR, monthly steps).** Supply-led sectors 0-5: `w_cap = cap x capacity.share`; `dcap = w_cap / sum(cap excl PAE) x I_real / (icor x 12) - dep/12 x cap`. Demand-led list `dl` (`DL_FIX` = sectors 6-10 and 12 with `fix.dl_shared.on`, V3-230): `dcap = max(accelerator x (q/uref - cap), -dep/12 x cap)` (V3-29), so investment does not enter. Then `dcap[sl] = (1 - pull) x dcap[sl] + pull x cap x prod_gm[sl]` (V3-39, `prod.cap_pull`). `inv_drag` (V3-68) cuts positive capacity growth; `dcap[PAE] = 0`; with `crop.on`, sectors 0-2 are held (V3-65). `sec.cap += dcap`.
14. **Utilisation memory.** `h["u_dl"]` is demand-led utilisation over normal; `h["u_prev"]` is set from `m["u_now"]` (read by the Neon wage block in `production_core`).

No yearly steps inside this core; the rice seasonal norm and the calibration are set at the 1961-12 cutover in `calibrate`.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `production_core` | `sec.output`, `m["q"]`, `m["out"]`, `m["gdp"]`, `sec.util`, `cal["uref"]`, `m["wb"]` (wage) |
| `households` / `fiscal` | `m["cons_goods"]`, `m["I_hh"]`, `m["G_purch"]`, `m["Plan"]`, `m["proc"]`, `h["sales_real"]` (last month), `h["wi"]`, `h["u_prev"]` |
| `finance` | `finance.ration(...)` reserve cut; `h["lic"]` |
| `india` (`sim.india`) | `export_factor`, `rice_legs`, `m["india"]["landed"]`, `h["rice_bind"]` |
| `diffusion` / `urban` | `h["growth_tfp"]`, `m["diff_tfp"]`, `h["urban_tfp"]`, `m["lab_w"]` (V3-68), `m["works_*"]` (V3-88), `m["infra"]["f_port"]`, `m["xs_mult"]` (V3-250) |
| `prod_core` | `h["prod_gm"]` (capacity growth, the blend) |
| `crop_core` | `m["crop_idx"]` (rice flow gap), `cal["crop_on"]` |
| `m["import_world"]`, `m["E"]`, `m["border"]` | world rice and import price, exchange rate, border prices by crop |
| `s.marks` | `goods_to_sector`, `flows_1961`, `imports_goods`, `output_month_lakh`, `cut_label` |
| Levers | the Levers table below |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `production_core` | `m["p"]`, `m["ratio"]`, `sec.cap`, `sec.price`, `h["sales_real"]`, `h["sales_ema"]`, `h["u_dl"]`, `h["u_prev"]` |
| `households` / `fiscal` | `m["Pg"]`, `m["Peff"]`, `m["pr_rel"]`, `m["cpi"]`, `m["pi_lag"]`, `h["cpi_hist"]`, `h["p"]`, `m["bd"]` |
| `finance` / BoP | `m["M_g"]`, `m["M_dem"]`, `m["M_other_firm"]`, `m["X_s"]`, `m["rice_imp_val"]`, `m["rice_imp_val_in"]`, `m["rice_imp_val_row"]`, `m["rice_aid_val"]`, `m["dinv_val"]`, `m["india_settle"]` |
| `production` / record | `m["I_real"]`, `m["mach_short"]`, `m["gdp_exp"]`, `m["D_real"]`, `m["Nom"]`, `m["food_flow"]`, `m["rice_stock_m"]`, `m["rice_stock_gap"]` |
| `state` | `sec.inventory`, `sec.cap`, `h["p_dom"]`, `h["p_cp"]`, `h["rice_dref"]`, `h["row_arr_ema"]` |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `price.eta` | 0.15 | x | calibration | price response to ln(D/S) |
| `price.clamp` | 0.04 | a month | calibration | largest monthly move from the demand-supply term |
| `inv.price_speed` | 0.2 | share | calibration | inventory gap enters the price rule as supply |
| `price.tradable_weight` | per sector (0 to 0.85) | share | calibration | border price weight in sector price |
| `pt.sector`, `pt.speed` | per sector; 0.20 | theta x phi; a month | calibration | import pass-through share and speed (V3-93) |
| `import.tariff` | 0.10 each group | rate | policy | no World source (V3-21) |
| `tax.sales.rate` | 0.05 | rate | policy | sales tax on goods 1, 2, 3, 5 |
| `ration.price` | 21.3475 | Rs a maund | policy | ration issue price (V3-46) |
| `import.sigma` | [0.8, 0.8, 2.0, 0.8, 0.8, 0.8, 1.2, 1.2, 2.0] | elasticity | calibration | Armington elasticity by import group |
| `inv.months` | 0.5 | months | calibration | target inventory |
| `capacity.icor` | 2.5 | ratio | calibration | capital-output ratio (V3-23) |
| `capacity.depreciation` | 0.02 | a year | calibration | depreciation (V3-23) |
| `capacity.share` | 1.0 each | x | calibration | weight of each sector in new capacity |
| `capacity.accelerator` | 0.03 | share a month | calibration | demand-led capacity follows output (V3-29); see faults |
| `prod.cap_pull` | 1.0 | share | calibration | supply-led capacity from `prod_core` (V3-39); see faults |
| `z.growth` | 0.0 | a year | calibration | autonomous demand residual growth |
| `rer.on`, `rer.eps_x` | 1; 0.85 | switch; elasticity | policy; calibration | real exchange rate channels (V3-56) |
| `growth.eps_world` | [0, 0.7 x4, 1.5, 2.0, 0 ...] | elasticity | calibration | world income elasticity of exports (V3-91) |
| `world.income_growth` | 0.045 | a year | calibration | world income growth (V3-91) |
| `growth.N0` | 0.3 | share | calibration | cutover exporter mass (V3-91) |
| `invest.mach_cut` | 1.0 | share | policy | machinery shortfall cuts investment (V3-96) |
| `fix.mach_real.on` | 1 | switch | policy | machinery in I_real follows real imports (V3-229) |
| `fix.dl_shared.on` | 1 | switch | policy | capacity list includes sector 12 (V3-230) |
| `foodp.on` | 1 | switch | calibration | Neon (1) or legacy (0) price formation (V3-45) |
| `foodp.phi_s`, `foodp.phi_d`, `foodp.phi_m` | 0.08, 0.10, 0.10 | x | calibration | rice stock, flow and parity gains (Neon range 0.04-0.15; 0.03-0.12) |
| `foodp.s_star` | 3.1 | months | calibration | rice stock norm (V3-50) |
| `foodp.cycle.on`, `foodp.cycle.end` | 1; 1965-11 | switch; month | calibration | seasonal stock norm (V3-265) |
| `foodp.flow_actual` | 1 | switch | calibration | flow gap on the supply that exists (V3-99) |
| `foodp.tau_fz`, `foodp.tau_0` | 0.05; 0.05 | share | policy; calibration | Food Zone wedge (V3-50) |
| `foodp.row_anchor`, `foodp.row_wedge` | 1; 0.15 | switch; share | calibration | rest-of-world parity anchor; wedge is GUESS (V3-101) |
| `foodp.cap_food` | 0.05 | a month | calibration | cap on rice log price move |
| `foodp.a_L`, `foodp.a_T` | 0.55, 0.15 | share | calibration | unit cost shares; `a_L` is a guess |
| `foodp.g_A` | 0.0006 | a month | calibration | trend productivity (Neon) |
| `foodp.mu0`, `foodp.gamma_up`, `foodp.gamma_dn` | 0.25, 0.30, 0.08 | x | calibration | mark-up base and response |
| `foodp.lambda_nt`, `foodp.cap_nt` | 0.15, 0.03 | a month | calibration | non-tradable partial adjustment and cap |
| `foodp.nt_costpush_weight` | 0.8 | share | calibration | cost-push share in non-tradable prices |
| `rice.cover_min` | 1.5 | months | policy | state trading imports below this cover |
| `rice.import_speed` | 0.5 | share a month | calibration | stabilising imports (legacy and rest-of-world leg) |
| `india.on` | 1 | switch | calibration | India as rice supply (V3-50) |
| `india.settle_share` | 1.0 | share | calibration | India bill settled by inflows |
| `india.leg_lakh_t`, `india.central_lakh_t` | 6.77, 2.45 | lakh t a year | calibration | private India leg (estimate); central allotment (Hydrogen round 2) |
| `india.anchor_release` | 1.0 | switch | calibration | release of the pull when the quota binds (used when `row_anchor` 0) |
| `ration.import_discount` | 0.95 | x | calibration | landed price of ration imports over home procurement (V3-15) |

## Calibration and data
- `DemandCore.calibrate` (cutover 1961-12): demand from consumer goods (`cons_goods0_sa`), investment (`hh_invest0`), government purchases and Plan flows from `marks["flows_1961"]`, and the rice procurement flow; `Z = n0 - demand`; `theta` and `Z` per V3-13; rice inventory = `rice_stock_months` x rice sales; `inv_mult = inv / n0`.
- India leg: `I0 = min(-Z_rice, leg/central x mgov0 / discount)` (V3-50). The 6.77 lakh t leg is an estimate: no series exists (see lever note).
- Seasonal rice norm (V3-265): `rice_cum` from the plain rice profile (`kits.rice_profile`), anchored at the cutover.
- Armington elasticities and import group shares: `import.sigma` values are calibration values, not sourced.
- Neon constants: the Neon ranges (phi, mu0, gamma, lambda, cap) come from the Neon round; `a_L` is a guess and `row_wedge` is a GUESS.
- Tariffs (10 percent each group) are not in the World (V3-21, weak).

## Tests
- `sim/tests/test_core_v3_fixes.py` imports `market_trade` (`PricingCore` / `DemandCore`); what it checks was not read in this pass.
- Other price and market tests present, not opened or confirmed to import this module: `test_core_v3_prices.py`, `test_d17_w2_markets.py`, `test_d17_w3_trade.py`, `test_trade.py`, `test_trade_exports.py`, `test_trade_fx_border.py`, `test_core_v3_india.py`, `test_t0116_india_prices.py`, `test_t0121_saving_prices.py`.

## Known faults, held items and policy decisions
- **Engine fault (capacity, the known fault):** `prod.cap_pull` = 1.0 takes all supply-led capacity growth from `prod_core`, and the investment term is multiplied by zero, so investment builds no supply-led capacity (step 13). Source: V3-39; V3-1962-PLAN.md section 4 (G1 completed foreign capital into capacity, G4 Plan capital to capacity link).
- **Engine fault (capacity, demand-led):** `capacity.accelerator` = 0.03 sets demand-led capacity to follow output, so investment builds no demand-led capacity either. The accelerator was added to stop prices drifting (V3-29). Source: V3-29, V3-1962-PLAN.md section 4.
- **Engine fault (held, G2):** bank credit is working capital only, so credit-funded investment does not reach capacity. This core takes `I_real` from the Plan and household investment only. Source: V3-1962-PLAN.md section 4 (G2).
- **Bug / inconsistency (by design, V3-230):** the capacity step uses sector 12 (`DL_FIX`), but the cost-push block keeps sectors 6-10 only. The V3-230 note says adding sector 12 would dilute the demand-led TFP mean; revisit when IT exists.
- **Policy decision:** `foodp.on` 1 (Neon) versus 0 (legacy) and the Neon constants (V3-45). Not decided here.
- **Policy decision:** rice parity anchor `foodp.row_anchor` and the 15 percent wedge (V3-101, GUESS).
- **Policy decision:** `foodp.cycle.end` 1965-11 and the rice stock norm `foodp.s_star` 3.1 months (V3-50, V3-265).
- **Estimate (held):** `india.leg_lakh_t` 6.77 lakh t has no series (V3-50); `a_L` 0.55 is a guess (Neon gives no value).
- **Policy decision:** tariffs 10 percent each group, not sourced (V3-21).
- Not checked in this pass: V3-13, V3-50 and V3-93 full text beyond the lines quoted in the assumptions file.
