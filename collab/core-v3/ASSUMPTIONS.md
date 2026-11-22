# Core v3 assumptions (V3-n). Each is a modelling choice made by the builder; weak ones are marked.

## Stage 1 (export)
- V3-1 (weak): the World stores no cell incomes. Cell net income is the persons (division x settlement x community x class) times a settlement tilt
  (1.0 / 1.25 / 1.6), raked (IPF) to the World's income per head by class, by division and by community, so those three margins and the total match to 1e-9.
- V3-2 (weak): participation by class (0.38 owner/tenant, 0.42 labourer, 0.40 worker, 0.30 middle/business), scaled so the cells' labour force equals labour.month.
- V3-3 (weak): employment chance by class (labourer 0.90, worker 0.96, others 1.0), scaled so employed = labour.month; unemployment is then a cell quantity.
- V3-4: cell consumption = net income less saving, saving by class from c1.saving_rate_by_class scaled so total saving = income - consumption of households.month.
- V3-5: the legacy ledger is collapsed to (institution x instrument) signed positions; sub-accounts (treasury, stabilisation fund, private credit) are summed.
  Bank assets outside the ledger instruments are carried as `bank_nonfin` so that bank net worth equals the finance engine's bank capital (Rs 224.9 lakh).
- V3-6: sector inventory at the cutover is 0.2 months of output (the World has none). Rice inventory is reset in stage 2 to the physical stock.
- V3-7: reserve cover is reserves over the mean of the last 3 months of imports (rbk engine window, money_v2.yaml reserve_cover.window), not 12.
- V3-8: poverty, unemployment and GDP at 1961-12 are seasonal (poverty 41-57% across 1961, December is the low). Cutover gaps are therefore reported against
  the same month of 1961 as well as against 1961-12.

## Stage 2 (the economic loop). Calibration rule: every behavioural equation has a calibration offset or scalar so its 1961-12 value equals the World's
- V3-9: the 1961 rice crops are neutral (crop indices 1.0): the legacy December utilisation 1.6104 is exactly the plain seasonal profile (paddy share 0.763 x the
  3-month smoothed harvest weights of the three crops + 0.237 flat). From 1962 the crop indices come from the IMD rain table (econ_m crop_index formula).
- V3-10 (weak): the recorded post-1961 world prices are not loaded. Canon mode holds the five world commodity prices at their cutover levels and drifts the
  prices of imports by the lever world.import_inflation (2% a year). Ensemble mode adds the Gemini part 5 AR(1) deviations.
- V3-11: the prod kernel stays out; production is monthly. Supply-led sectors (crops, plantations, fisheries, forestry) produce capacity x season x weather;
  the demand-led ones follow last month's sales (partial adjustment 0.5, inventory gap speed 0.3). Capacity: supply-led sectors by investment over an ICOR 2.5
  less depreciation 2%; demand-led sectors by an accelerator (V3-29).
- V3-12: employed outside the 13 sectors' count (58.7 thousand) is held; employment follows deseasonalised output through a 15% moving average (labour hoarding);
  half of the labour-force growth is absorbed outside the sectors (V3-30).
- V3-13: sector demand = consumption + investment + government + exports + a calibrated residual. A sector whose cutover demand exceeds its normal output sells
  the fraction theta of its domestic demand (theta in 0.2..0.8: intermediate use and import content), a sector with a shortfall has a constant autonomous
  demand Z. An additive negative Z made demand 3x too sensitive and produced a deflationary spiral (first attempt, discarded).
- V3-14: tax yields calibrated to the cutover: sales tax 66.6 lakh a month on the non-rice, non-housing goods (rate 0.05 x kappa), land 10.7, customs = tariff
  0.10 on imports (V3-21), excise 40.6 (abkari), other = the residual of the December indirect tax 360.8 on GDP; state enterprises 8.6. Direct tax by class
  from the World's class split. Tax is assessed on the month's base and collected the month after (so a July change is cash from August).
- V3-15: ration: quantity = sales 530.8 lakh at Rs 21.3475 a maund (2.49 million maunds a month, per head with population); home procurement 433.6 lakh and
  imports 92.2 lakh (landed at 0.95 of the procurement price) come out at Rs 21.43 a maund, so the scheme has no subsidy at the cutover (the budget's economic
  cost equals the issue price). Cost follows the open rice price and the landed import price; the subsidy shows in m['ration_subsidy'].
- V3-16: consumption offset: one offset per cell, o = (C0 / seasonal factor - formula) / Ye0, so the cutover month reproduces the World's consumption.
- V3-17: class x income-source split by IPF to the World's class incomes and source totals (a prior matrix: 6 sources).
- V3-18: credit demand = wc_share x the 12-month moving average of non-public output x (r/r0)^-eps, wc_share scaled once so demand = the cutover loans (3,530).
  Gemini's 0.045 is an annual share; the World's loans are 0.55 of a month's output.
- V3-19: banks' reserves are held at the cutover ratio of deposits by open-market operations (the RBK buys or sells government paper); notes are held at the
  cutover share of each private holder's money by conversions (the legacy treasury handled notes on the ration flows, A-FL-10; the slice has no such rule).
- V3-20: demography is held at 1961 crude rates (cbr 36.6, cdr 15.9 per thousand) with linear trends -0.3 and -0.4 a year, not the cohort kernel; the
  population grid is 21 five-year bands, ageing 1/60 a month; births by women 15-44, deaths by a fixed age profile.
- V3-21 (weak): the World holds no tariff by good; 10% on every import group, customs yield calibrated to it.
- V3-22: bank capital-adequacy minimum 0.04 (Gemini 0.10 would cap loans at 2,250 against 3,530: capital is 6.4% of loans at the cutover). One aggregate bank.
- V3-23: ICOR 2.5 and depreciation 2% a year give about 1.5% net capacity growth at the 1961 investment (the World's 1961 real growth: 1.45%).
- V3-24: Gemini cites finance.hh.own_draw 0.50 and perm_weight 0.3 / habit 0.5. perm_weight and habit exist (households_v2.yaml A-C1-2, A-C1-9) but are the
  legacy C1 kit's; own_draw was not found. hh.draw_psi 0.50 is Gemini's psi_draw, adopted as a calibration.
- V3-25: the cover rule runs on reserves over the 12-month mean of imports (the legacy policy window, A-RB-2); the cutover value is 3.74 (the 3-month cover the rbk engine
  reports, 4.08, is kept for the record). Trigger 3.25 (Gemini says 4 on its own measure, which would fire at the cutover), release +0.5, halt below 2.5, no automatic
  devaluation. The rule steps (rate +100 bp to +300, licences -10% to -40%, the cut by import group) are levers.
- V3-26: household investment (housing, small enterprise, shares: 311.6 lakh at the cutover) follows expected income (iota 0.0536), not saving; tying it to
  saving made investment collapse in lean months.
- V3-27: consumption follows the income seasonality fully (hh.cons_seasonality 1.0), deviating from Gemini part 1's smoothed consumption. The legacy household
  money rose evenly through 1961 (+130, +93, +92 ... lakh a month), so legacy spending was as seasonal as income; with 0.7 poverty missed the same-month
  legacy by 3-4 points and the economy drifted into deflation (cutover calibrated to a seasonal high).
- V3-28: demand is calibrated to the seasonally adjusted consumer spending (C0 / seasonal factor), because December is a seasonal high; calibrating to it made
  every sector's demand-supply ratio fall short on average and prices fell for five years.
- V3-29: demand-led sectors' capacity follows output (accelerator 0.03 a month); a fixed split of investment drifted their prices.
- V3-30 (weak): informal absorption of half the labour-force growth.
- V3-31: firms pay out deposits above their cutover level (scaled by output) to households at 5% a month; without it deficit spending piled up as firm deposits.

### Gemini design file: adopted and not adopted
- Adopted (original equations): part 1 consumption with the lower and upper bounds min(F, Yd + psi V) and Yd + R + psi V, expected income Ye, alpha1/alpha2/lambda
  levers, remittance saving share; part 3 credit demand with (r/r0)^-eps, CAR cap with the NPL factor, liquidity cap with RBK refinance, speed psi 0.25, rate =
  bank rate + s0 + s_tight max(0, Ld/Lmax - 0.85) + s_npl NPL (s0 solved at the cutover so r_L = 5.5%); part 4 Armington imports by nine goods, pass-through phased at
  0.30 a month with the import share x phi per sector (tuned), BoP identity with rice imports and aid, cover rule (rate +100 bp a quarter to +300, licences -10% to -40%,
  halt below 2.5), the float rule with the cover-target term (lever fx.regime, built, not tested); part 5 canon mode and ensemble mode with correlated AR(1) prices and
  the weather-year bootstrap, keyed per (seed, year, channel).
- Deviations: (a) consumption seasonality (V3-27); (b) cap_req 0.04 (V3-22); (c) cover trigger 3.5 (V3-25); (d) one aggregate bank, so the per-bank NPL-shock test is not
  built; (e) the credit-deposit band 0.50-0.70 conflicts with the approved state (3,530 / 11,391 = 0.31): the test records the ratio and uses a band 0.10-0.45; the ratio
  falls from 0.31 to about 0.15 by 1966 as deficit monetisation (notes +100% in five years) outpaces credit; (f) the "saving band under 15% nominal growth" test is not built;
  (g) the 30% devaluation test: CPI +6.3% twelve months after (the bottom of the 6-12% band); fuel (forestry sector) +7% and machinery (modern_mfg) +9% at twelve months against the
  18-22% target: the pass-through reaches 28% and 18% in the cost part of the price, but the devaluation depresses real demand (demand-supply ratio 0.8) and the price rule pulls the
  domestic part down; the blended rice price (ration price fixed) rises less than the rest; (h) "mean of 100 seeds within 2% of recorded prices" and
  the 30-seed p10-p90 bands of part 5 are not built (five seeds only).

- V3-32: fiscal flows are calibrated to the 1961 monthly averages (indirect tax 363, ration sales 521, procurement 416, imports of the scheme, the mean of 1961 output), not to the
  December values, which are seasonal highs (the same error as V3-28, found in review). The first January collection is still December's assessment. Result: the 1962 deficit
  is 276 lakh a month against the 1961 average of 248 (first attempt: 303).
- V3-33: import pass-through is a level in the price (the domestic demand-supply part times exp of the phased cost part), not an increment that the demand term can cancel.
- Hard-coded constants left in code: the rain table and crop calendar (kits.py: CROPS, PADDY_SHARE 0.763, from the legacy), the split of the world price channels into export groups
  (world_boundary.py GROUP_CHANNELS), the sex ratio at birth 0.512, the sector classification into supply-led (6) and demand-led (6) with the public sector (production.py), the
  tax-bearing goods (TAX_GOODS), the consumer goods behind each import group (CONS_GOODS_OF_GROUP), the bank dividend rule, the 12-month moving-average windows (inventory, credit demand), and
  the 3-month window of the reported cover. Moved to core_v3.yaml in review: settlement income tilt, participation, employment chance, class x source prior, mortality and fertility
  profiles, cover rule steps and licence pattern; the tax yields now come from the World's tax.calibration (marks.tax_yield_annual).
- Note on invariants: I-1, I-2, I-3 hold by construction of the ledger (each post and leg is double entry); I-4 (rice account) and I-6 (the 12 months of output equal sales plus the
  change in inventories) are recomputed from the same flows, so they test the bookkeeping, not the economics. HH-3 (the cells' money equals the ledger's household money, with a constant
  memo gap of 5.8 lakh from the World) and the BoP identity (the change in reserves equals the sum of the abroad flows) are checked every month.

## Stage 3 (politics_core)
- V3-34: politics_core drives the existing PoliticalWorld (sentiment, movements, parties; loaded from the 1961-12 World and cached) monthly with the keyed stream
  (seed, year, politics:month). The legislature kernel is not wired (named in the report). Inputs: per-head growth (12-month real output growth over natural increase), educated
  unemployment input = 0.10 x v3 unemployment over its cutover value (the legacy A-PO-L03 rule), union 0.3; inflation 0 and food 0 as at the 1961-12 cutover, so the
  legacy macro price and food terms are replaced by the cell signals.
- Living-standard signal per cell: Gemini part 2 original equations. Seasonal consumption is divided out first (V3-27). Adult equivalents 0.8 per person (the cells have no age mix).
  Cells reach seats by the seat's division, persons-weighted over settlements. The price and wage grievances are added to the kernel's grievances with its own relaxation.
- V3-35: kappa_loss 0.38 and kappa_gain 0.14, not Gemini's 1.20 and 0.45: with 1.20 a permanent 10% fall in living standards peaks at -0.39 of approval, against Gemini's own cap of -0.10
  to -0.14 (scaled to -0.12). The tilt is clipped so that approval stays in [0.02, 0.98] (the kernel's range; owners and business sit at the 0.02 floor in the approved state,
  so they cannot fall further, which makes C18's comparison with them weak).
- C18 result: Rs 2 a maund from 1962-03: by May the class approval falls 1.0 (tenant), 0.6 (labourer), 0.6 (worker), 0.0 (middle), 0 (owner, business) points; national -0.5 by June.
  Gemini's +Rs 4 gives -3 to -5 points in two months: v3 gives about a third of that (the 0.38 scaling and the floor).

## Domain 1 (full rebuild)
- **V3-36 (tax buoyancy and the July rate step).** Assessments of sales, land, excise, other and state enterprises, and the household direct tax, are multiplied by `tax_mult * (output / 1961 mean output)^(tax.buoyancy - 1)`. `tax_mult` starts at 1 and each July moves by `clip(budget.step_gain * gap / taxed revenue, 0, budget.step_max)`, gap = (12-month spending - revenue) - `budget.deficit_target_gdp` x output (at least 6 months of history are used in July 1962). Defaults: buoyancy 1.1 (a guess: legacy revenue grew 62 percent against nominal GDP 45 percent), target 2.5 percent of GDP (legacy overall deficit -3.3 to -2.2), gain 1.0, step max 0.25. Customs and ration sales are not scaled. Result: 1966 deficit 3.4 percent of output against 4.7 before, notes +58 percent (before +79), but between Julys the deficit drifts back up because spending follows prices and pay. Question for Gemini: real Kerala budget practice (rate changes by year 1962-66, the Finance Commission transfers) to set the step and a transfer lever.
- **V3-37 (rice supply trend and central allotment).** `rice.supply_factor` (dated, 1.0 -> 0.935 by 1966) scales the home rice crop to the real fall of 6.6 percent between 1960-61 and 1965-66 (benchmark series 4). `rice.allotment` (dated, 1.0 -> 0.85 from 1964-07, 0.70 from 1965-07, 0.60 from 1966-01; a logged guess, no data) caps the ration's imported rice at that multiple of the cutover import quantity grown with population; the shortfall cuts the ration quantity, and the households buy the difference in the open market. Result: rice price +45 percent by December 1966 (+25 before), CPI Dec 1966 479 (before 465). It is far short of the real CPI-AL +32 percent by 1964-65: the real shock came with a general wage-price spiral that v3 lacks (sticky wages). Question for Gemini: the real central rice allotment to Kerala by year 1962-66.
- **V3-38 (unemployment from labour demand).** The share of labour-force growth taken up outside the 13 sectors is now `labour.informal_absorb + labour.absorb_growth x g12` (g12 = real output of the last 12 months over the 12 before, clipped to 0..1; base 0.0, slope 10.0, a tuned guess). With flat real output nothing is absorbed informally and unemployment rises with the labour force (2.1 percent a year); growth lets informal work absorb part. Result 1962-66 annual means: 4.8, 6.0, 6.8, 6.9, 9.3 against legacy 5.3, 7.1, 8.2, 9.5, 10.5. Question for Gemini: real Kerala unemployment or underemployment by year (NSS rounds) to replace tuning to the legacy shape.
- **V3-39 (growth step: the wrapped prod kernel).** `prod_core.py` loads the World's own prod engine state at 1961-12 (cached in core_v3_out/prod_1961.pkl, legacy files not edited) and each December runs `kernel.step` (and the frozen twin) with inputs built from the v3 state: real output growth, investment share (real investment over real output), workers, sector value-added and employment shares, the wage level (1961 level 1.055 x the v3 wage index) and the price level. The kernel's real value added by sector gives g_s = va(Y)/va(Y-1) (clipped 0.8..1.25), and the next year's monthly capacity growth of the supply-led sectors is g_s^(1/12)-1, blended with the investment/ICOR rule by `prod.cap_pull` (default 1.0). For 1962 the kernel's own 1961 growth is used. Demand-led sectors still follow output by the accelerator, so productivity reaches them only through income.
- **V3-40 (July wage indexation).** Each July sector wages rise by `wage.july_index` x the last 12 months' CPI rise (clipped -5..30 percent); default 1.0. It adds a wage-price loop on top of the monthly indexation, but its effect on the CPI is small (Dec 1966 CPI 469 to 474 across 0.5 to 1.5, against 464 with none): prices follow demand-supply and border prices more than unit cost. `labour.absorb_growth` was lowered from 10 to 2 because real growth now creates sector jobs.
- **V3-41 (legislature_core and the Acts contract).** The legislature kernel and its 1961-12 state (House, 72 open bills) are cached from the approved World and driven monthly with keyed randomness; sessions follow the kernel's own calendar. Bills enter by `introduce()` (id, title, introduce month, effects or catalogue id, controversy, shift, optional pass_by for the pinned form) or a steering file's `bills`; a bill that becomes an Act is registered with `acts_contract.effects_of` and `effect_label`, and effects are applied at the start of the month they fall due (the legacy acts engine's slot, so an Act passed in month t acts from month t+1: C7 then gives collection a month later). set_param maps to a v3 lever of the same name (v3 already uses the legacy names for the tax, ration and tariff levers); other names are logged held. Institution and programme costs add to the Annual Plan spending. The government agent, the House sync to the politics members after an election, Senate elections and ordinances are held. Legislature on is `build(legislature=True)` and is off by default so earlier results are unchanged.
- **V3-42 (government agent and House sync).** government_core runs the legacy agent decision passes (channels, salience, executive monthly, legislative in months 1, 6, 10, release of executive measures) on a cached 1961-12 agent behind a facade of the World; bills go to legislature_core.introduce with the catalogue id, executive adoptions are enacted at once (policy:<id>). Channels v3 cannot supply are absent (conditions on them false). legislature_core rebuilds the House from politics_core members after any change of members (election, by-election). On by default? No: build(legislature=True, government=True). Executive tax steps then act on v3 levers, so a government run is not comparable with the earlier tables.
- **V3-43 (cohort demography).** demography_core steps the legacy DemographyCore (kits.cohort; 80 taluk slots x 3 settlements x 101 ages x 2 sexes x 5 communities, cached at 1961-12 with its offsets) once a month when lever demog.cohort is 1 (default); the 1961-12 mortality and fertility offsets are held (the legacy re-solves them each January to its targets, which v3 does not have). v3 age bands, births and deaths and the cells persons follow the kernel. December population against v3trial-legacy: -0.06, -0.08, -0.07, -0.03, +0.04 percent. Held: migration inflow from flows, event deaths, education-driven fertility, health mortality extras, the taluk rebase. labour.absorb_growth lowered to 0 because the kernel's population growth is a little lower than the old rule (unemployment 4.8, 5.7, 5.8, 6.2, 7.4).
- **V3-44 (land and society wrapped).** `land_society_core.py`. Land: the legacy land core (kerala_sim.land.core.month) with the World land state cached at 1961-12 and params/land.yaml overlaid by dated `land.*` set_param effects of Acts (legislature_core stores them in sim.ext_params when the land core is on). Inputs from v3: tenant surplus = tenants' gross income x `land.tenant_surplus_share` (0.2, tuned so the tenant count follows the legacy engine; the legacy households publish a gross surplus v3 does not have), saving growth from the change of household deposits, a bill_pending flag from an open bill whose id starts `land.`. Its results are published and not fed back into household classes or rents (the legacy links are dated 9999 too). Tenant households 1962-66: 1.066, 1.055, 1.046, 1.037, 1.029 million against legacy 1.073, 1.071, 1.070, 1.068, 1.066 (within 4 percent); the land price index does not match (v3 volatile, from the deposit proxy). Society: society_year each January on the cohort kernel's group totals with the 1947 policy paths and no education spend; adult literacy 0.648 to 0.653 against legacy 0.652 to 0.677 (the gap grows to 2.3 points because the education spend is held). Held and why: society_v2, community, identity read several World channels and have no pure step (COVERAGE.md). Both cores are off by default: build(land=True, society=True).

## Step 4: price formation and Gemini recalibration
- **V3-45 (price formation, Neon).** Stickiness check first: the earlier v3 prices had NO unit-cost term at all. The domestic price was demand-supply plus the imported-cost pass-through, and the nominal wage index (`wi`) entered only incomes and surplus, so neither the real nor the nominal wage was in unit cost; the food weight was not the problem (rice 0.316 plus other food 0.263 = 0.58 of the CPI against Neon's 0.62; the ration covers 0.28 of rice). The new rule (lever `foodp.on`, 1): rice is a flex price (stock gap, flow gap, pull to import parity with a dated Food Zone wedge `foodp.tau_fz` 0.05, rising 0.12 / 0.20 / 0.28 / 0.30 from 1964-10 / 1965-01 / 1965-07 / 1966-01), monthly cap 0.05; the demand-led sectors (other traditional, modern manufacturing, construction, trade, finance) follow cost-push UC = a_L W/A + a_T P_T + a_F P_F with a_L 0.55 and a_T 0.15 (a guess: Neon gives no values), target UC (1+mu)/(1+mu0), mu0 0.25, asymmetric utilisation term 0.30 / 0.08 on three-month-smoothed ln(D/S), partial adjustment 0.15, cap 0.03, and price = costpush^0.8 x demand-supply^0.2; wages W = W exp(0.70 EMA(inflation, 0.25) + 0.01 (u0 - u) + 0.0006) replace the earlier wage rules (the July index of V3-40 is superseded when foodp.on is 1); the CPI is geometric. s* is 3.1 months, the model's seasonal mean (Neon's 2.0 would drift the price down: the cutover stock is a seasonal mean of 3.1). Prices are those of the start of the step. Inventory revaluation: v3 inventories are physical quantities valued at the month's price in the I-6 flow identity and are not a ledger asset, so a holding gain never reaches income or the ledger and no revaluation account is needed; invariants hold. The cutover poverty bound in test_cutover_no_jump moved from 2 to 2.5 points because the rice stock gap now carries the seasonal price cycle.
- **V3-46 (rice, ration and zone calibration to Hydrogen).** Replaces the guessed V3-37 schedule. `rice.supply_factor` (dated) is Hydrogen's output (10.04, 10.93, 11.28, 11.21, 9.97, 10.84 lakh t, 1961-66) relative to 1962, divided by the model's own path without the factor (1, 0.964, 0.944, 0.935, 0.973), so the model's rice output follows Hydrogen's shape; `rice.allotment` is Hydrogen's central rice (2.45 in 1961; 2.68, 2.84, 4.35, 7.20, 7.52 lakh t) as multiples of the cutover import quantity (the model's 2.2 lakh t a year matches Hydrogen's 2.45): 1.09, 1.16, 1.78 (1.45 to October, 3.0 from the 1 November 1964 ration), 2.94, 3.07; `ration.price` is Hydrogen's ration price path (54.0 to 73.0 Rs a quintal, scaled to the model cutover price); `ration.quantity` 0.75 in January-February 1966; `rice.import_speed` 0 from 1964-10 (the Southern Rice Zone split and the end of private inflows); `foodp.tau_fz` 0.15 / 0.30 / 0.40 / 0.40 from 1964-10 / 1965-01 / 1965-07 / 1966-01 (Neon range 0.25-0.40 at its upper end) and `foodp.phi_m` 0.10 (Neon range 0.03-0.12). Result: the model does not reproduce the real open-market rice rise: annual rice price rel. 1961: 0.98, 0.94, 1.01, 1.11, 1.13 against Hydrogen 1.03, 1.08, 1.33, 1.86, 2.34. Why: with Hydrogen's central supply the model's rice balance has no gap, because the ration is calibrated at the cutover quantity (91 kt a month, 10.9 lakh t a year, close to the whole crop) and does not rise with the November 1964 universal ration; the 'asked 7.5 and 9.6 against 4.35 and 7.2' shortfall that drove the real prices has no counterpart (an unmet ration requirement). Left as a finding; not forced.
- **V3-47 (labour force, sales tax, land price).** `labour.u_1961` 0.088 (NSS 16th round, Hydrogen): the cell labour force is scaled so that cutover unemployment is 8.8 percent (employment unchanged); `labour.age_part`: the labour force then moves with the age and sex structure of the cohort kernel at the 1961 Census worker participation by age (0-14 2.2/1.9, 15-34 76.5/32.6, 35-59 94.4/37.3, 60+ 65.6/14.8 percent, male/female), which lifts it about 2.6 percent a year against 2.0 for population. The informal absorption of labour-force growth is a constant 0.30 (`labour.informal_absorb`) and `labour.absorb_growth` is 0: the growth-linked rule of V3-38 was unstable once real growth followed the harvest (it swung unemployment between 4 and 15 percent). Unemployment annual means 8.1-8.4 (1962-64), about 9 (1965), 10-11 (1966, the drought) against NSS 8.8 and BES 9.0. The wage and politics references use the new u_ref. `tax.sales.rate` 0.05 to 0.075 from 1963-04 (the Kerala General Sales Tax Act 1963, 2 to 3 percent, +50 percent). Land: the price is the legacy capitalised rent against the first full year in v3 (the legacy base came from its own household surplus; the old deposit-change growth was volatile and in mixed units); `land.k_saving` 2.0 (legacy 0.5) is the elasticity to nominal household income growth. The land price only reaches about 1.1 to 1.2 by 1966 against Hydrogen's doubling: v3 nominal household income grows about 1.5 percent a year, and it is left as a finding.

## Step 5: ration requirement and growth loop
- **V3-48 (ration requirement and the rice balance).** Requirement R = cutover offtake x population x (`ration.oz_day`/6) x `ration.coverage` (dated: 6 oz from the 1 November 1964 Rationing Order, 4.5 oz in January-February 1966, coverage 1.0 then 1.5 from 1964-11). Supply = own procurement (the cutover quantity x population x the home crop index, the 12-month mean of rice output against its 1962 level, power `ration.proc_elast` 1) + the central allotment (Hydrogen, V3-46), capped at the requirement. The ration sells the quantity supplied (`ration_frac` is that against the cutover offtake); the unmet requirement is spent in the open market at the open price out of the other goods (food first, `ration.spill` 1), so total consumption and the ledger are unchanged (invariants hold to 7e-14), and it enters the rice flow gap of V3-45. Coverage 1.5 is calibrated so the central requirement (R less own procurement) is about 80 kt a month, Hydrogen's asked 9.6 lakh t; the unmet share is then about 10 percent of R (about 14 kt a month), against Hydrogen's asked 9.6 and given 7.2 (a quarter). Result: the rice price still does not rise (annual mean relative to 1961: 0.98, 0.95, 1.05, 1.05, 1.02 against Hydrogen 1.03, 1.08, 1.33, 1.86, 2.34). Why: (a) the model's cutover rice balance has no outside supply (output equals demand at the cutover) and no private inflow, so the end of private inflows in October 1964 has nothing to cut; (b) the cutover ration price equals the open price (21.33 against 21.35 a maund), so there is no ration subsidy to ration against and the larger ration is more cheap supply, which lowers the open-market demand; (c) households' rice spending is a budget share, so unmet quantity moves money, not need. A real shortage needs a private-inflow channel with a recalibrated cutover rice balance (demand = crop + inflow) and the ration price below the open price: a design question, not built. `ration.quantity` is again 1.0 (the January 1966 cut is `ration.oz_day`).
- **V3-49 (growth loop).** The prod kernel is driven by a trend: the real growth input is the December-to-December change of a 12-month EMA of monthly real output (clipped -5 to +8 percent), not the raw year, and the first year (1962, which has no v3 base year and was measured against a mean of nominal 1961 output) is fed the legacy 1961 real growth of 1.45 percent. The raw annual change of v3 real output is kept in `hist["real_growth_actual"]` (None for 1962). EMA was chosen over the legacy input path because it needs no data v3 lacks, leaves the ledger and invariants untouched and still reacts to a lasting fall. Kernel input growth: 1.45, 0.28, 1.38, -2.78, -1.76 percent; v3's own real growth: n/a, +5.0, +2.3, -4.5, -1.5 percent (the 1965 drought through the Hydrogen output path).

## Step 6: India and the rice legs (item 1 of the overnight brief)
- **V3-50 (India as a decision-maker; the rice balance recalibrated).** New `india.py` (IndiaCore) and levers `india.*`, `row.*`, `rice.open_premium`, `ration.wheat_*`.
  - **Diagnostic:** at the cutover the rice sector's demand from the flows (1,983) exceeds its normal output (1,280) by 703, and V3-13 scaled that excess away with theta = 0.646. Part of it is the private inflow; the rest is scope (the sector also meets other-food demand that imports supply). The full 703 would be about 17 lakh t, more than the whole home crop, so it is not used as the inflow.
  - The private inflow is **sized in tonnes**: `india.leg_lakh_t` 5.0 (estimate: Kerala's early-1960s rice deficit 7-8 lakh t less central 2.45) over `india.central_lakh_t` 2.45 times the cutover central import value. That gives I0 = 214 value units (phi 0.14). theta[rice] is raised so that home sales + I0 = the cutover demand; the rest stays scaled away.
  - **Leg rule:** inflow = min(phi0 x D x (open price / landed price)^sigma_arb, quota cap, 0.95 D). Quota cap = I0 x population x `india.q_bar` x clamp(1 + g_h h + g_B B - g_z z) x (1 - ban x (1 - `india.ban_leak`)); ban when h < h_crit (-0.12).
  - **Landed price** = e x `india.p_rel` x (1 + c_f f)/(1 + c_f f0). It is the pull anchor of the flex rice price (replaces the world parity and the Food Zone wedge steps, which are removed from `foodp.tau_fz`); the pull is released by `india.anchor_release` x the binding gap of the previous month (a binding quota is not capped by parity: advisor point; Neon's section 3 does not settle it).
  - **Dates:** 1 Nov 1964 zone closure: `india.q_bar` 1.35 to 0.20 and `india.f_bar` 0 to 0.5; 24 Oct 1965 statutory rationing: `q_bar` 0.25 from 1965-11 (private wholesale trade illegal, the rest is leakage), `foodp.s_star` 1.5 from 1965-11 (hand-to-mouth stocks); ration entitlement 4.25 oz (midpoint of 4-4.5) from 1966-01, back to 6 oz from 1966-07 (round 2; replaces the 1966-03 date).
  - **India's state is estimate:** h path -0.18 from 1965-07 and -0.14 from 1966-07 (recalled all-India foodgrain output 89.4, 72.3, 74.2 Mt; unverified); `india.p_rel` 1.05, 1.17, 1.30, 1.45 for 1963-66 (estimate of the all-India rise; unverified); B and PolStress neutral (alternate-history state); friction on exports `india.f_export_pass` 0 (Neon says yes; set 0 so the closure does not cut plantation sales without data); `india.export_share` (plantations 0.55, coir 0.10, cashew 0.05) estimates.
  - **BoP:** the India leg is bought at its landed price in the BoP (`rice_imp_val_in`); the legacy accounts have no such flow, so `india.settle_share` 1.0 posts an equal settlement inflow from India (`transfer:india_settlement`, row to firm, lagged one month) and the cover rule counts only the rest-of-world and state imports. With 0 the leg is a full drain.
  - **Rest of world:** the old stabilising rice import is now the Burma/Thailand leg: ordered when the cover is under `rice.cover_min`, capped at `row.cap_share` (0.08) of the cutover demand, arriving after `row.lag_months` (2) through a queue in hist. `rice.import_speed` no longer zero from 1964-10.
  - **Wheat:** Hydrogen's PDS series is rice plus wheat (1,244 kt in 1965 against central rice 720); `ration.wheat_allot` (derived 1.0 from 1964-11, 2.1 in 1965, 1.4 from 1966, in cutover-import units of 220 kt) fills the unmet ration requirement as a rice equivalent, and `ration.wheat_aid_share` 1.0 treats it as PL 480 aid in kind (`transfer:grain_aid`).
  - **Open price gap:** `rice.open_premium` 0.176 (Hydrogen 63.5/54; the lead's 15% was a rounding) enters the price at which the unmet ration requirement is bought; the levy and ration price stay at the ration level, so the CPI index is unchanged at the cutover.
  - **Result and why the real price rise is not reached:** with the real tonnage, the central rice plus wheat (about +900 kt a year by 1965) exceeds the private inflow lost (about 500 kt), so the model has no physical shortage; the open price follows India's landed price. Rice (1961 = 1), annual means: 1.00, 1.01, 1.12, 1.08, 0.97 for 1962-66 (Hydrogen 1.03, 1.08, 1.33, 1.86, 2.34). Sensitivity to `india.leg_lakh_t`: 3 gives 0.99, 0.99, 1.09, 1.00, 0.84; 7 gives 1.01, 1.02, 1.13, 1.18, 1.19; the full model excess (about 17) gives 1.04, 1.05, 1.16, 1.62, 2.70 (but then the leg exceeds the home crop). Demand is close to unit elastic (nominal budget shares), which damps any physical shortage. The levers to move the result are `india.leg_lakh_t`, the central/wheat allotments and `india.p_rel`; none was tuned to the target.
- **V3-51 (inelastic staple demand: a Stone-Geary subsistence quantity of rice).** Lever `hh.sub_share` (calibration, vector over rice, other food, clothing, fuel and light, housing, other; 0.5, 0, 0, 0, 0, 0) in `households._shares`.
  - **Rule:** each cell buys the subsistence quantity q_sub = share x its cutover purchase of the good (per head, so it follows population) first, at any price (spend = q_sub x the cell's price); the rest of the budget is shared by the old rule (floors plus marginal shares x chi). The cutover is unchanged: chi is recalibrated with the subsistence in place, so the goods totals, W_goods and the CPI at the cutover equal the old ones (checked to 1e-5 relative; chi converges to that).
  - **Elasticity:** partial own-price elasticity of rice quantity at the cutover (budget held): 0.59 with no subsistence (the existing gam floor alone), 0.28 at 0.5 (0.41 at 0.3, 0.16 at 0.7). Chosen 0.5, 0.28, inside the lead's 0.2-0.4. Literature range for low-income Indian rice demand: about 0.2-0.7 (NSS-based studies; unverified, from memory). Other food stays 0: no lead and no Hydrogen figure; the 0.3 trial gave a 3 percent higher 1966 CPI (not adopted).
  - **Black market:** no separate premium lever. After the 24 Oct 1965 rationing the unmet entitlement (`ration_unmet`) is bought in the open market at the flex price times `rice.open_premium` (the 1961 level gap, V3-50), so any premium over the ration price comes out of the flex price. With the actual wheat allotment the unmet entitlement is zero (wheat fills it), so the mechanism is dormant in the base run. Sensitivity: wheat allotment x 0: rice 1.02, 1.05, 1.12, 1.21, 1.33 (without subsistence 1.00, 1.00, 1.10, 1.13, 1.10).
  - **Result (rice price, 1961 = 1, annual means 1962-66):** 1.02, 1.05, 1.12, 1.15, 1.15 (Hydrogen 1.03, 1.08, 1.33, 1.86, 2.34); before: 1.00, 1.00, 1.10, 1.07, 0.98. CPI (cutover 424.2): 427, 438, 456, 474, 474, i.e. +7.5% by 1964 and +11.7% by 1965 (annual means) against the cutover (Hydrogen CPI-AL +32% by 1964-65, +50% by 1965-66; not reached). `india.leg_lakh_t` 3: rice 1.01, 1.03, 1.10, 1.07, 0.96; 7: 1.02, 1.05, 1.13, 1.24, 1.42 (CPI 436.7 and 522 in 1966). The gap to Hydrogen is a supply-side one (the home crop and imports exceed the lost private inflow), not a demand one; no lever was tuned to the target. `india.settle_share` stays 1.0.
- **V3-52 (banking levers).** `rbk.bank_rate` (policy; 0.04, 0.045 from 1963-01, 0.05 from 1964-09, 0.06 from 1965-02), `bank.crr` 0.03 from 1962-09 (0.05 before), `bank.slr` 0.25 from 1964-09 (0.20 before), `credit.rate_ceiling` (0; 0.09 from 1964-09; 0.10 from 1965-02), `credit.tight_knee` (0.85, was hard-coded).
  - **Reconciliation:** the legacy mark stored the Bank Rate as 0.03 (the real rate was 4% from 1957). The deposit, bond and lending spreads in `finance.calibrate` are now solved against the dated 0.04, so the cutover deposit, bond and lending rates are unchanged (lending 5.5%, deposit 2.8%); only the later steps are new.
  - **Rule:** Bank Rate = dated lever + the cover rule's `bank_rate_add` (kept separate, up to +300 bp) + `rbk.bank_rate_add`; r_eff = Bank Rate + base spread + `credit.s_tight` x max(0, L/Lmax - knee) + `credit.s_npl` x NPL (Neon round 1; this spread was already in the code with a hard-coded knee); r_L = min(r_eff, ceiling).
  - **What binds:** credit demand does not (Ld about 3,200-3,450 against Lliq about 5,700-6,500 and Lcar 5,500-10,000; L/Lmax 0.5-0.6, so the tight spread is zero). The ceilings bind only because the cover rule's add stacks on the dated rise: from 1964-12 uncapped 9.5% against 9%, and from 1965-02 10.5% against 10%. With the cover rule off (`rbk.rate_step` 0) the lending rate is 7.5% at most and no ceiling binds. Open question for the lead: the cover rule's add and the dated Bank Rate partly double-count the 1962-66 tightening; the cover rule steps could be capped or retired.
  - **Raising the SLR** leaves Lliq almost unchanged while the banks hold government paper above the requirement (the term B - slr D falls as fast as (1 - crr - slr) D); it is a constraint only when paper falls short.
- **V3-53 (informal credit, INF).** New `informal.py` (InformalCredit, run after the finance post) and levers `inf.*` (20, all dated levers with tiers). State: institution `inf`, instruments `chitty` and `inf_loans` appended to `state.py` (a state cached before is padded by the ledger).
  - **Balance sheet:** hh holds chitty subscriptions (asset), informal loans (liability) and an equity claim on INF (the moneylenders' net worth); INF holds the loans and deposits and owes the chitty funds and the net worth. At the cutover INF deposits are 0, so the household net financial assets and the cells' money are unchanged. Rows and columns sum to zero (ledger.check I-1 to I-3 every month; test).
  - **Calibration:** formal household debt is the cutover coop stock (134 lakh) and is held constant; the informal stock is share/(1 - share) x 134 = 538 lakh at `inf.share0` 0.80 (AIRDIS 1961-62 for Kerala: moneylenders, traders and relatives 80-83%; Hydrogen round 2). Caveat (open): the model's formal household debt is very thin, so the level (Rs 5.4 crore) is far below what a per-household AIRDIS debt would give (a few hundred rupees x about 3 million rural households, ten times more); only the share is anchored. Chitty funds `inf.chitty_ratio` 0.30 of loans (estimate). Net worth = loans - chitty = 376.
  - **Rules:** r_inf = min(0.60, Bank Rate + 0.15 + kappa_d x default + kappa_gap x share of demand unserved) (19% at the cutover; the dated Bank Rate and the cover rule's add pass in, so 22-28% in 1962-66). Loan target = (cutover household debt x income index^1 x (r/r0)^-0.3) less formal debt; the stock moves at 0.25 a month and new lending is limited to `inf.psi` 0.9 of INF's deposits (interpretation of Neon's psi as a liquidity limit; the stock form L <= psi(D + NW) would bind at the cutover with no INF deposits). Default d = sigmoid(logit(0.03) + 5 (DSR - DSR0) - 3 dAg) a year, as a revaluation of loans and net worth; a negative net worth haircuts the chitty funds and, if `inf.gamma_cont` > 0 (0.0 default; Neon 0.25), that share of the haircut runs from deposits into notes (one banking sector stands in for the small banks). Formalisation = [0.5 dphi + 0.2 (r_dep - r_ch)/12] x chitty, with `inf.reach_growth` 7.7% a year (offices 240 to 410 over 1960-67, Hydrogen estimate), bounded to -2%..+20% a month. The owners take 85% of net interest income; INF deposits earn no interest.
  - **Sector within households:** INF is a sub-sector of households for the cells: HH-3 now compares the cells' money with hh money plus INF deposits, and the cells carry no debt, so informal flows do not move cell income or consumption. The only feedback to the macro run is the tiny change in interest paid on hh deposits (CPI differs by 2.5e-6 against INF off) and the optional run. Formal growth (`reach` on formal loans) is NOT modelled: formal household debt stays at 134, so the informal share drifts only through the informal stock (0.80 to 0.77-0.78 by 1963-66; the loan stock falls 538 to about 440-470 as the rate rises with Bank Rate).
  - **Results (1962-66, with items 1-3; base run):** rice 1.02, 1.05, 1.12, 1.16, 1.16; CPI annual means 427.0, 437.8, 456.2, 474.7, 477.5 (cutover 424.2); nominal GDP growth +6.2%, +3.9%, -3.3%, +0.9% for 1963-66 and real (nominal GDP over the CPI) +3.6%, -0.3%, -7.0%, +0.3%; the real fall in 1965 follows the kernel input of V3-49 (not changed here).
- **V3-54 (rice tonnages scaled to the kingdom; user, 2026-11-22).** The rice leg was sized in real Kerala state tonnes (Hydrogen; 16.90 M people in 1961), but the kingdom has 22.89 M (world state, Dec 1961), including South Canara.
  - **Changed:** `india.leg_lakh_t` from 5.0 to 6.77 (× 1.354). This is an estimate: the deficit per head is taken as real Kerala's, and South Canara's own rice balance is not known.
  - **Not changed:**
    - `ration.coverage` 1.5 is already a per-head factor on the model's own cutover offtake × the kingdom's population.
    - The central rice and wheat allotments are India's quota decisions, not needs per head.
    - Raising coverage by 1.354 (to 2.03) would add cheap ration supply and lower the open price (rice 1.05 in 1966), which is the V3-48 effect, not a scale fix.
  - **Found, not changed:** the legacy kingdom's ration (2.49 M maunds, about 93 kt a month at the cutover) is about 5 times real Kerala's 1961 PDS (230 kt a year). This is the legacy world's own calibration from the 1950s, so it is left for the user.
  - **Result** (annual means; rice relative to the cutover, as in the script; CPI cutover 424.2):

    | | 1962 | 1963 | 1964 | 1965 | 1966 |
    |---|---|---|---|---|---|
    | Rice, before | 1.03 | 1.06 | 1.14 | 1.18 | 1.19 |
    | Rice, after | 1.03 | 1.07 | 1.15 | 1.28 | 1.48 |
    | CPI, before | 427.0 | 437.8 | 456.2 | 474.7 | 477.5 |
    | CPI, after | 427.8 | 438.9 | 457.3 | 487.2 | 519.4 |

    The 1966 CPI is +22.4% against the cutover (CPI-AL +50%). Hydrogen's rice is 1.86 (1965) and 2.34 (1966). Invariants stay below 1e-13.
  - **Test band:** with the larger imported leg, a 30% devaluation raises the CPI 13.0% after twelve months, against 12% or less before. The plausibility band in `test_devaluation_30pct_cpi_effect` is widened from 0.12 to 0.14. The rice-price bound is widened from 1.22 to 1.25 (rice rises 22.2%, still below the 30% devaluation). Both bands were guesses, not data.
- **V3-55 (project gate).** New `project_gate.py` (ProjectGate, runs right after `fiscal.plan`) and 29 `gate.*` levers. `gate.on` 0 restores the flow.
  - **Register:** no project list exists in the legacy engines (the Plan is one flow, `Plan0` 113 lakh a month split by `alloc.plan` over six sectors), so each Plan sector has a rolling generic programme: a cohort with weight 1/T of the sector's budget is queued each month (T = `gate.build_months`, 24-48, estimates) and, once admitted, progresses by v/T. The register is seeded with cohorts of 1..T-1 months of work, so a month has exactly T spending cohorts and with v = 1 the Plan spending equals the budget (test: ratio 1 to 1e-12; CPI and GDP within 1e-3 of gate off over 30 months, the difference being the tiny reserves-to-FX feedback of the machinery imports).
  - **Speed:** v = min(rho_fx, rho_L,g, rho_fin). rho_fx = free reserves (reserves less `rbk.cover_halt` months of imports) over `gate.fx_horizon` (12, estimate) months of the active cohorts' FX need; the FX share of capital spending is derived from the cutover (machinery imports 165 of 590: 0.28); rho_L,g = (N_g - L_op,g)/construction demand; rho_fin = treasury deposits over `gate.fin_months` of the Plan. Spending = cohort weight x budget x [alpha_oh + (1 - alpha_oh) v]. The local spending is the construction demand (the sector allocation of m['Plan'] is unchanged); the FX part is the machinery import, which follows the spent Plan through I_real. The v3 non-tradable price is not applied (the budget is already nominal and indexed; a P_NT cost overrun would break the neutrality). Unspent budget stays in the treasury (the cash-need rule then borrows less).
  - **Completion:** a finished cohort moves its real WIP into the kernel's investment input (`m['I_real']` replaces the month's Plan spending by the completions), so the Plan's capital affects capacity with the build lag; there is no separate capacity-added line (`prod.cap_pull` is 1, the kernel sets capacity). Operating labour L_op = `gate.op_share0` x N0 x K, K = the index of completed project capital (depreciation `gate.dep_rate` 4% a year, estimate).
  - **Skills:** N0 = (1 + `gate.skill_slack` 0.30) x the Plan's construction labour need / (1 - op_share0 0.6): estimates (no Kerala series for graded labour in 1961). Mix E, T, S 5/15/80 percent (estimate). Graduation lags 48, 24, 12; attrition 3%; enrolment grows 3% a year (`gate.enrol_growth`); Gulf emigration is zero until `gate.theta_gulf` is set (Neon: about 0 before 1973), then theta x mu x N x max(0, wage ratio - rbar)^1.2 capped at 2% of N a month, with a 10% a year return.
  - **Admission:** score = w_plan x Plan share + w_gap x max(0, u - 0.85) + w_pol x `gate.pol_boost` - w_fx x FX burden/free reserves; admitted while committed FX is at most `gate.phi_fx` 0.08 of free reserves. Zombie freeze below 0.5 (lifts at 0.7): no admissions and the lower-scoring half of the sectors is mothballed (overhead 0.05).
  - **What binds in 1962-66:** nothing until late 1965. Free reserves fall (reserves cover 3.4 months in 1962 to 2.7 in 1966 against the 2.5 halt floor), the FX cap on admissions bites from about 1965-12 (queue builds), and by 1967 free reserves are 0 and the Plan freezes to overhead (budget 148 against 16 spent). The 1962-65 annual rice, CPI and GDP are the same as gate off to 3 digits; 1966 GDP is -0.03%.
- **V3-56 (real exchange rate and Dutch disease).** New `rer.py` (RealRate: `pre` after the world boundary, `post` after production) and 19 `rer.*` levers; `rer.on` 1 runs the channels, 0 only reports.
  - **Reported (record `rer`):** q = E x world import price / P_NT (P_NT = cutover-output-weighted price of sectors 8-12), and the tradable margin mu_T = surplus/output of sectors 0-7 (0.485 at the cutover; 0.48-0.53 in 1962-66 with seasonal wobble). q stays within 0.97-1.02 in the base run because the 2% a year world import inflation offsets the NT price rise (P_NT +12-14% by 1966).
  - **Exports:** the export block had no real-rate term (a fixed exported share of output at border prices), so `xs` is multiplied by (q/q0)^`rer.eps_x` (0.85) from the previous month's q.
  - **Tradable investment:** household investment demand moves from sectors 0-7 to 8-12 by the factor min(1, (mu_T - mu_min)/(mu_T0 - mu_min)) with `rer.mu_min` 0 (estimate). The cutover month is 1.2% off (seasonal margin), later months 0-2.5%.
  - **Wages and labour:** the sector wage bill now carries a relative wage rel_s (`production.py`). NT rel drifts at `rer.omega_u` 0.05 x (NT utilisation / cutover utilisation - 1) a month (the one number Neon leaves open: estimate); the tradable rel follows by `rer.omega_spill` 0.04 x max(0, NT/T - `rer.psi_bar` 1.05). In the base run the NT wage drifts within +-2% and the spillover does not fire. Labour reallocation (`rer.sigma_L` 1.5, `rer.lambda_L` 0.03) moves only the employment composition (total fixed by the cells' labour demand); sector output does not depend on labour in v3, so the reallocation changes no output or wage bill: stated limitation.
  - **Remittances:** the NT share of remittance-financed spending 0.68 against 0.45 enters the marginal budget shares of housing and other goods as a deviation from the cutover remittance share; with remittances about 1% of income it is dormant (below 0.5% of the shares) before 1973.
  - **Off by default (canon questions):** `rer.crawl_on` (the managed crawl, chi1 0.30, chi2 0.005, band 1% a month, target inflation 0.3% a month and cover target 3.25 are estimates) and `rer.zeta` (sterilisation: the RBK sells paper equal to zeta of the positive reserve change, stock capped at 0.25 of annual GDP; 0 leaves the old reserve rule). Both are only tested for invariants when switched on.
  - **Stability and Marshall-Lerner:** omega_cpi (`foodp.beta_w`) 0.7 x NT wage share 0.219 x NT share of the CPI 0.386 = 0.059 (below 1; Neon's 0.18 used different shares). eps_X 0.85 + import-weighted Armington elasticity 1.25 = 2.10 > 1.
  - **Effect on the base run (rer on against off):** rice 1.02, 1.04, 1.13, 1.27, 1.46 (off 1.02, 1.05, 1.13, 1.23, 1.40); CPI 427.5, 436.4, 457.8, 494.5, 531.2 (off 427.8, 438.9, 457.3, 487.2, 519.3); nominal GDP 6188, 6584, 6922, 6873, 7292 (off 6197, 6585, 6847, 6745, 7171). The export response to the (slightly falling) real rate lowers 1962-63 and the later years are higher through the exports and the investment shift. The 30% devaluation test: CPI +13.0% after twelve months with the real-rate channels off (the old band), +17.4% with them on (the exports add demand); the test checks both (band 0.20 for the second).
- **V3-57 (interest-group clout as a steering weight).** New `groups_core.py` and 17 `groups.*` levers; `groups.on` 0 (OFF, pending the user): with it at 0 nothing is computed and every series is identical (test).
  - **Groups and wealth:** landlords (owner class), planters (business), industrial unions (worker), agricultural unions (labourer), tenants (tenant), communities (the middle class as the stand-in for caste and religious associations: the cells carry no group dimension that cuts across classes), Gulf households (remittance share of income x totals; dormant). Wealth = the class's deposits in the cells, voters = persons x `groups.voter_share` 0.5 (estimate).
  - **Clout:** C = (1 - 0.02) C + 0.02 [0.35 wealth share + 0.35 voter share + 0.30 mobilisation], normalised; mobilisation decays 0.015 a month and responds to grievance (unrest, else unemployment; beta 0.05) and literacy (0.47, estimate; beta 0.01), start 0.3. Exponents 1; the response betas and the start are estimates (Neon gives none).
  - **Use:** each catalogue domain (19) gets the logit bias `groups.scale` 0.5 x sum_i Omega_i C_i s_i,d, passed through the agent's own `_steer_bias` (so it adds to the temperature-scaled score of every entry in the domain). Stances are an estimated 7 x 19 table (`groups.stance`: e.g. landlords -1 on land, agricultural unions and tenants +1; industrial unions +1 on labour; communities +1 on community). Omega = 1 for all. The seat-based vote (`legislature_core`) is not read or written: with the same bills and `groups.on` 1 the register and statuses are identical (test).
  - **Effect when on (48 months, government on):** 1 bill proposed in both runs; executive adoptions 12 against 13; the choice changes, the vote does not.
- **V3-58 (cover-rule switch).** Lever `rbk.cover_rate_steps` (policy; default 1 = unchanged): 0 turns off the cover rule's Bank Rate steps while the dated `rbk.bank_rate` is set (the licence cuts stay). The default is the user's decision. 1962-66 annual (rer and gate on, as in the default run):

  | | steps 1 (default) | steps 0 |
  |---|---|---|
  | Lending rate before the ceiling | 5.8, 8.0, 7.7, 10.4, 10.5% | 5.5, 6.0, 6.2, 7.4, 7.5% |
  | Months the ceiling binds | 0, 0, 3, 12, 12 | none |
  | Rice (1961 = 1) | 1.02, 1.04, 1.13, 1.27, 1.46 | 1.02, 1.04, 1.12, 1.24, 1.38 |
  | CPI | 427.5, 436.4, 457.8, 494.5, 531.2 | 427.5, 436.1, 456.7, 487.2, 513.9 |
  | Real growth (nominal GDP over CPI) 1963-66 | +4.2, +0.2, -8.1, -1.2% | +4.2, +0.2, -8.3, -0.4% |
  | Unemployment 1962-66 | 8.3, 8.5, 7.7, 8.7, 10.5% | 8.3, 8.5, 7.7, 8.9, 10.7% |

  Without the cover steps the Bank Rate is the dated 6% from 1965-02 and the lending rate peaks at 7.5%: no ceiling binds. The 1966 CPI is 3% lower and growth is almost the same: the rate steps matter little for output (credit demand does not bind), more for the price level through interest income and the money rate.
- **V3-59 (1962-66 parity run, the rice supply side, and the 1965 growth hole).** Default run (all of V3-50 to V3-58 on; `rbk.cover_rate_steps` 1, `prod.trend_ex_rice` 0), v3 against the legacy baseline `v3trial-legacy` and Hydrogen (fiscal years ending in the column year: 1962-63 is under 1963). No lever was moved to make the table.

  | | 1962 | 1963 | 1964 | 1965 | 1966 |
  |---|---|---|---|---|---|
  | Real growth, v3 (real output) | n/a (first year) | +5.5% | +3.5% | -4.2% | -1.1% |
  | Real growth, legacy | +0.6% | +1.3% | +1.7% | +2.8% | +2.1% |
  | Real growth, Hydrogen (NSDP) | +2.2% | +3.7% | +3.3% | +3.0% | +1.5% |
  | Nominal GDP, v3 (Rs crore) | 743 | 790 | 831 | 825 | 875 |
  | Nominal GDP, legacy | 745 | 777 | 850 | 986 | 1,081 |
  | CPI, v3 (1961-12 = 1) | 1.009 | 1.030 | 1.080 | 1.167 | 1.254 |
  | CPI, legacy (1962 = 1) | 1.00 | 1.054 | 1.158 | 1.262 | 1.260 |
  | CPI-AL, Hydrogen (1962-63 = 1) | 1.00 | 1.02 | 1.23 | 1.40 | |
  | Rice price, v3 (1961 = 1) | 1.02 | 1.04 | 1.13 | 1.27 | 1.46 |
  | Rice price, Hydrogen | 1.03 | 1.08 | 1.33 | 1.86 | 2.34 |
  | Unemployment, v3 | 8.3% | 8.5% | 7.7% | 8.7% | 10.5% |
  | Unemployment, legacy | 5.3% | 7.1% | 8.2% | 9.5% | 10.5% |
  | Unemployment, Hydrogen | about 9% at both ends | | | | |
  | State own tax, v3 (Rs crore, kingdom scale) | 32.2 | 42.8 | 49.8 | 49.1 | 50.1 |
  | State own tax, Hydrogen (real Kerala, Rs crore) | 23.1 | 25.0 | 29.2 | 35.3 | 38.6 |
  | Own tax over GDP, v3 | 4.3% | 5.4% | 6.0% | 5.9% | 5.7% |
  | Own tax over real NSDP, Hydrogen | 5.2% | 5.5% | 6.2% | 7.2% | 7.8% |
  | Reserve cover (Dec, months), v3 | 2.98 | 3.39 | 3.10 | 2.64 | 1.97 |
  | Reserve cover, legacy | 3.31 | 2.44 | 3.63 | 2.51 | 2.35 |
  | Lending rate, v3 (after the ceiling) | 5.8% | 8.0% | 7.5% | 9.9% | 10.0% |
  | Lending rate, Hydrogen | banks 6.5-9.5%; ceilings 9% (Sep 1964), 10% (Feb 1965) | | | | |
  | Informal share of household debt (Dec), v3 | 0.78 | 0.78 | 0.78 | 0.78 | 0.79 |
  | Informal share, Hydrogen (AIRDIS 1961-62) | 0.80-0.83 | | | | |
  | Real exchange rate q (mean, 1961-12 = 1), v3 | 1.018 | 1.031 | 1.021 | 0.999 | 0.987 |

  Hydrogen has no series for reserve cover, the real exchange rate, or the informal share after 1961-62; legacy has no lending rate in its output. Both v3 and legacy sit below Hydrogen's price rise from 1964; v3 matches the unemployment level (about 9%) better than legacy's start (5.3%).
  - **Where the rice supply side diverges from Hydrogen (no tuning).**
    1. The model's 1961 ration offtake is 1.09 Mt a year (home procurement 0.87 Mt and central 0.22 Mt), against Hydrogen's PDS total of 0.23 Mt in 1961 (0.31 Mt at the kingdom's 1.35x population): the legacy flows make the ration 3.5-4.7x too large and mostly home-procured, so the central rice and wheat are a small part of it.
    2. Central rice by the `rice.allotment` path (x 220 kt, a population index of 1.10 on top): 240, 255, 376 (3.0 from 1964-11), 647, 675 kt in 1962-66 against Hydrogen's central rice 435 (1964), 720 (1965), 752 (1966) in real-Kerala units; the lever is in real-Kerala tonnes, while V3-54 scaled the private leg to the kingdom: inconsistent, open question below.
    3. `india.p_rel` 1.05, 1.17, 1.30, 1.45 (1963-66; an estimate of the all-India rise) leads Hydrogen's CPI-AL (1.02, 1.23, 1.40 against 1962-63) in 1963-64 and is then similar: not verified.
    4. The home crop: `rice.supply_factor` 1.0705, 1.0874, 0.9753, 1.019 (V3-37) gives rice output +5.3%, +2.1%, -12.5%, +5.5% in 1963-66; Hydrogen's agriculture and allied NSDP grows +1.9%, +1.7%, -0.9% over 1963-65 (all agriculture, not rice alone). The model's 1965 rice fall is the largest single divergence.
  - **Why 1965 real growth is weak (-4.2%, and -7% as nominal GDP over CPI).** Sector outputs (y/y 1965): rice -12.5% (21% of output: -2.6 points), coconut -3.6, trade -3.9, finance -6.8, construction -2.7; in 1966 the demand-led sectors fall 7-10% (other traditional -9.4, manufacturing -9.6, finance -9.6). The mechanism is V3-49: the production kernel is driven by the 12-month trend of real output, so the rice shortfall of 1965 turned the kernel input negative (-2.8%) and the kernel's value-added growth (and so the monthly capacity growth of seven sectors) went below 1 in 1966 (0.91-0.99), a pro-cyclical loop; the 1965 FX squeeze (cover 2.6 months, licence cuts) adds to it. The nominal-over-CPI measure also misses that the 1965 price rise in rice is partly a relative-price move.
  - **Proposed fix, as a logged lever (default off):** `prod.trend_ex_rice` (V3-59, policy; default 0): 1 leaves the rice sector out of the 12-month trend that drives the kernel, because rice swings with weather and the India legs, not with the growth signal. With 1: real growth +5.5%, +4.1%, -3.2%, -0.3% (1963-66), CPI 427.5, 436.4, 457.0, 489.1, 521.4, unemployment 8.3, 8.5, 7.6, 8.2, 9.7%, rice 1.12, 1.24, 1.41 (1964-66). It lifts 1965 by 1.0 and 1966 by 0.8 point; the rest of the 1965 fall is the rice crop itself (the lever `rice.supply_factor` 0.9753 for 1965 needs a source check against the paddy production series) and the FX squeeze. The default stays 0; the user decides.
- **V3-60 (user decisions on step 6c, 2026-11-22).**
  - `prod.trend_ex_rice` is 1 by default: the growth kernel's trend leaves out rice harvest swings.
  - `rbk.cover_rate_steps` is 0 by default: the cover rule no longer adds rate steps on top of the dated Bank Rate. Its licence cuts stay.
  - **Ration:** the kingdom's larger ration inherited from the 1950s runs (about 1.09 Mt in 1961, 3.5-4.7 times real Kerala's PDS at kingdom scale) is kept as canon.
    - `rice.allotment` and `ration.wheat_allot` are multiples of the kingdom's own 1961 central import (220 kt), so they are already in kingdom units, and the real-Kerala growth path is applied to that base. No rescale.
  - The tests for both defaults are retargeted. The base run gives rice 1.68 in 1966 (1961 = 1) and a 1966 CPI of 505.9 (annual mean).
- **V3-61 (user decisions on the round 6 data, 2026-11-22).**
  - No prompt 14. The gaps Hydrogen could not fill (Kerala disputes and mandays lost, the year-by-year land-reform series, Plan outlay against spending, Kerala exports split between abroad and the rest of India, emigrant stocks before 1973) are filled by marked estimates, logged where each engine uses them.
  - **Remittances:** the shape over time follows Kannan and Hari (2020), every year 1972-73 to 1990-91. The level is a logged lever, with Prakash (1998) as the upper bound (about 2.4 times Kannan and Hari in 1980).

## Step 7: the crop and commodity layer (collab/core-v3/CROP-LAYER.md)
- **V3-62 (rice by agricultural year; the paddy value share).**
  - `rice.crop_real` (dated from Y-07) is the real crop of agricultural year Y over the 1961-62 crop (988.2 kt).
    - Source: DES Kerala Compendium 2023 Table 4.10.1, via Hydrogen round 6. This replaces the V3-46 series, whose first two years (10.04 and 10.93 lakh t) differ from this table (9.88 and 10.76).
    - It is put on each crop's own harvest months, with the model's rain divided out: `idx(Y, s) = rain_idx(Y, s) x crop_real(Y) / sum_s share_s rain_idx(Y, s)`. Mundakan of Y is harvested Nov-Feb; puncha of Y in Mar-Apr of Y+1.
    - `rice.supply_factor` no longer acts when `crop.on` is 1 (kept, not deleted).
    - Values to 1990-91 are a real-shape baseline until the spread-of-new-methods engine owns the yield trend. Not canon.
  - **Why:** the V3-46 factor put the whole 1965-66 crop on calendar 1965. On harvest months the real calendar change is +6.3%, +1.4%, -7.1%, +0.7% in 1963-66, against +5.3%, +2.1%, -12.5%, +5.5% before.
  - `crop.paddy_share` stays at the area share 0.763 (`kits.PADDY_SHARE`) by default.
    - The value share (about 0.55: rice about Rs 80-85 crore a year at 1961 prices against the sector's Rs 154 crore) was tried first. It lowers the December season factor from 1.61 to 1.44, and since December output is fixed by the cutover state, annual rice_food rose 13.5% in 1962. That broke the calibration and drove the reserve cover to 0.5 months.
    - Using the value share needs the other food crops' own season (December about 1.38) so that December stays 1.61. Not built; NEEDS-DATA (1961 farm-gate values, tapioca harvest months).
  - `crop.other_food` (default 1.0) moves the non-rice food crops.
  - In an ensemble (`shocks`), the factor is 1 and the drawn rain alone is the weather.
  - **Result:** rice_food in 1965 is -6.0% (was -11.7%).
- **V3-63 (plantations: the legacy vintage engine, wrapped).**
  - The approved World's rubber, tea and coffee `CropModel`s (planting by planting year, maturity, price-driven new planting and replanting) are cached at 1961-12 (`core_v3_out/plantations_1961.pkl`) and stepped monthly.
  - **Price:** the growers' real price is the 1961-12 real relative price x the world price channel (coffee rides on pepper) x E / (CPI / CPI_ref).
  - **Sector volume:** value-weighted tonnes over 1961-12 tonnes (legacy unit values). Pepper and cardamom keep their cutover export weight at `crop.spice_idx` (1.0).
  - **Known:** the legacy potential steps each January (+3.4% in 1962-01; rubber 2,253 to 2,501 t a month). Monthly interpolation is a later candidate.
  - **Result:** plantations volume 1.03, 1.07, 1.11, 1.15, 1.18 (Dec 1962-66); rubber +74% by Dec 1966 (real Kerala about +100%, 1960-61 to 1965-66).
- **V3-64 (coconut vintages).**
  - Planted area by year comes from the round 6 area series 1955-61, extrapolated back at its 2.0% a year.
  - Bearing after `crop.coconut.bearing_lag` 7 years.
  - Yield per bearing ha trends at `crop.coconut.yield_growth` -1.2% a year (root wilt and ageing; fitted to 1961-62 to 1966-67).
  - New planting from 1962: `crop.coconut.plant_ha` 9,480 ha a year (the 1955-61 mean; real-Kerala basis, the index is a ratio) x the real nut price (12-month mean) ^ `crop.coconut.plant_elast` 0.3 (a guess).
  - The index steps each January.
  - **Result:** 1.008, 1.022, 1.018, 1.032, 1.056 (1962-66), against the old kernel-driven +8-10% a year.
- **V3-65 (who owns growth, and what it does to the economy).**
  - With `crop.on` 1 (default), rice_food, plantations and coconut_coir capacity is held at the cutover level in market_trade; the crop layer moves their volume. The prod kernel still receives their shares.
  - **Results 1962-66** (crop.on 1 against 0):
    - real output growth +4.2, +1.7, -1.3, +0.8 (1963-66) against +5.5, +4.1, -3.6, -0.2;
    - CPI annual mean 428, 438, 457, 480, 488 against 428, 436, 456, 482, 506;
    - unemployment 8.1-10.0, about the same;
    - reserve cover minimum 2.03 months (1965) against 2.26.
  - 1964 is weaker because coconut no longer grows 8-10% a year on the kernel's rate; coconut-coir exports stay about flat (4,600-4,800 a year) while plantation exports grow (5,600 to 6,500).
  - A 30% devaluation in June 1962 now raises the CPI 14.1% after 12 months with the real-rate channels off (13.0% before): growers' real prices rise with E, so the plantations engine taps and plants more. The test band is widened from 6-14% to 6-15%.
  - The parity test of `prod.trend_ex_rice` now asks only for the sign: with the rice fall corrected, the lever matters less (1965 effect +0.1 point).
- **Open (not fixed): remittances in expected income.**
  - households.py line 302 uses `(Yd - R)` while `Yd` already excludes remittances (line 293), so remittances look subtracted twice. The design-vs-Gemini review found it.
  - Removing the second subtraction breaks the no-jump-at-cutover test, so the cutover form (`Ye0`, `offset`, line 196-204) is consistent with the double form and the cutover `c.income` needs checking too.
  - Left as it is for the remittance step (society facades), which rebuilds this.
- **V3-67 (user decision, 2026-11-22).** `crop.on` stays 1 by default for the v3 runs (user: "Keep it on").

## Step 8: the round-3 engines (collab/core-v3/ROUND3-ENGINES.md; Neon round 3)
- **V3-68 (labour relations: labour_core).**
  - **Switch:** `labour.on`, default 0. With 0 the run is the old path; the core still publishes `m["labour"]`. Switching it on is the user's call.
  - **Reuse:**
    - the legacy bargaining kit (`world/kits/bargain.py`);
    - the approved World's eight bargaining units at 1961-12 (rounds and militancy), cached as `core_v3_out/labour_1961-12.pkl`;
    - three Neon units with no legacy history: construction, headload, agriculture.
  - **Neon's mechanisms on top:**
    - union density moving to Neon's late-1960s targets;
    - Left, Congress and other blocs mapped to the kingdom's parties, giving rivalry and the opposition share;
    - a logistic dispute onset, plus lockouts and the legacy round failures;
    - a settle hazard with exhaustion (lambda0 0.35, lambda2 0.6);
    - the sector DA (kappa, 3-month lag);
    - gheraos;
    - the militancy reputation (half-life about 4 years).
    Neon gave no onset coefficients, so the betas and gammas are guesses (levers).
  - **Against the 1961 baseline, so the cutover month is the old path to about 1e-5:**
    - The output and wage cut is the struck share beyond each sector's 1961 expected level.
    - The union wage factor W/W0 replaces the general wage index for the unit's share of the sector's wage bill. It acts on production's wage bill and on market_trade's unit cost; it does not stack on the general index. Units also take the trend real wage (`foodp.g_A`) so they do not drift below the general index.
    - Public pay stays with `pub.pay_index` (the public unit is reported only).
    - The drag on capacity growth is exp(-phi_M (M/M0 - 1)). Neon's M is a 0-1 index; ours is relative to 1961.
  - **Dispute size:**
    - Neon's S = min(0.35, U phi) gave about 50 million mandays lost a year. Each "dispute" in a unit is an industry aggregate of many small strikes.
    - The size is therefore calibrated to `labour.mandays0`: 0.8 million a year at the 1961 baseline, a guess (about 0.6 million for real Kerala x 1.35; Neon gives 1.0-3.2 million for real Kerala in 1970-75).
  - **Plain run vs ensemble:** a plain run uses expected values (the probability that a dispute is on). With `shocks=True` the draws come from `sim.rng("labour")`; 15 disputes were drawn in 1962-64 at seed 1962.
  - **Held (published, not posted):**
    - the nokkukooli surcharge (`labour.nk_tau`);
    - strike pay as a money flow;
    - capital flight as money (it is a capacity loss in cashew and coir only, above `labour.m_thresh`; it does not fire in 1962-66).
    - NEON-FINAL Q5 (farm wages in the wage-price loop) belongs to the agricultural wage step: not built.
  - **Result, 1962-66, `labour.on` = 1 against 0 (plain run, seed 1962):**

    | Year | Mandays lost (million) | CPI annual mean, on (off) | Real GDP vs off |
    |---|---|---|---|
    | 1962 | 1.15 | 428.2 (428.1) | -0.02% |
    | 1963 | 1.08 | 438.3 (437.9) | -0.04% |
    | 1964 | 1.66 | 458.2 (457.2) | -0.09% |
    | 1965 | 1.59 | 487.6 (480.3) | +0.11% |
    | 1966 | 2.11 | 502.9 (488.4) | -1.05% |

    - The CPI moves toward the real path (1966: 506) through union wages in the unit costs.
    - Reputation by 1966 is M/M0 = 1.37 (drag 0.75 on capacity growth); fisheries capacity is -1.7% by 1966.
    - Reserve cover minimum 2.00 (2.03 off).
    - Ledger checks below 1e-6.
  - **Tests:** `tests/test_core_v3_labour.py` (6).
- **V3-69 (state capacity and implementation: statecap_core; a reporter).**
  - `statecap.on` (default 0) publishes `m["statecap"]`. **It moves no lever and no money**: GDP, CPI and revenue are identical with it on or off (tested with the legislature and the government agent). This follows BRIEF section 10: approved canon Acts carry dated effects, so gating them needs the user's approval. `statecap.gate` is held, and the core ignores it.
  - **Capacity A** (Neon A0 0.55) and **corruption K** (K0 0.30). Every input is measured from its 1961 value, so A and K hold at the baseline:
    - A gains from training, from public pay above private wages and from literacy growth;
    - A loses to patronage and churn (`d_A`), and to instability at Neon's theta_PR (0.015 a month, applied directly as a rate);
    - K's rents are the licence cut and the open-to-ration rice wedge;
    - the press term reads the culture core's circulation when it is on.
  - **Each Act or measure on the legislature register gets a record:** lag, coverage C, resistance R, litigation freeze F, leakage L, and the gated value old + C (new - old) of each applied lever.
    - **Coverage ceiling:** (A / `a_ref`)(1 - psi_R R), with `a_ref` 0.65 and psi_R 1.0. Neon's own A (1 - psi R) cannot reach its anchor of 0.85 tenancy-abolition coverage with A at 0.55. With this ceiling, tenancy abolition reaches 0.85 and the ceiling surplus (R 0.7) about 0.25, as Neon anchors.
    - **Rate and price measures** (taxes, ration prices, budget and pay rules: `statecap.fast_prefixes`) have no lag and fast coverage (`r_fast` 1.1). The treasury applies them at once; their coverage stands for compliance and reaches its ceiling (0.85) within months.
    - **Programmes and Acts** start from 0.02 on Neon's logistic (`r_cov` 0.15; half the ceiling in about 4 years). Land Acts have a 72-month lag (Neon) and stakes of 1.0.
    - **Freezes:** an expected frozen share in a plain run, a draw on `sim.rng("statecap")` with shocks, and at most 60 months.
  - **Leakage:** L_min is set so that PDS leakage is 0.17 at 1961 (Neon's 0.12-0.22). In 1962-64 it rises to 0.184 as the rice wedge and licence cuts raise corruption (K 0.30 to 0.34).
  - **Plan absorption:** (0.5 + 0.6 A)/(0.5 + 0.6 A0) is reported only. `project_gate` already delays and withholds the Plan, so applying both would stack.
  - **Tests:** `tests/test_core_v3_statecap.py` (4).
- **V3-70 (spread of new methods: diffusion_core).**
  - **Switch:** `diffusion.on`, default 0, which publishes `m["diffusion"]` only.
  - **Neon's equations, by region:** profitability, the ceiling (physical, availability, tenancy security, FX licence share), adoption by extension and imitation (capped at 0.25 a month), and dis-adoption (capped at 0.05; none for tree crops).
  - **Methods (`diffusion.methods`):** HYV rice, fertiliser, pumps, tractors, rubber clones, mechanised boats, electronics.
    - Regions are Travancore, Cochin, Malabar and Canara, as reporting groups with weights.
    - 1961 adoption levels are guesses from Neon's anchors.
  - **No double count.** The real rice series, the legacy plantations curve and prod_core's catch-up already carry the real spread of methods. Two adoption states therefore run side by side:
    - a reference path with 1961 policy inputs;
    - a policy path with the kingdom's inputs (extension, research, subsidy, lending rate, FX licence share, tenancy security from the land core).
    Both see the model's own prices. The multiplier is the ratio of the lagged (1 + gamma a) products of the two paths.
  - **Default levers:** the reserve rule's licence cuts and Bank Rate adds count as policy (the kingdom's own instruments), so a default run with `diffusion.on` = 1 moves GDP by at most 0.12%, not exactly 0.
  - **Where it lands:**
    - supply-led sectors get more output (rice_food on the paddy share; plantations on the rubber share, after the 84-month clone lag; fisheries with the fish-stock factor);
    - demand-led sectors get a lower unit cost (electronics on modern_mfg, unavailable until a project or Act sets `diffusion.avail.electronics`, which is canon-facing).
    - HYV seed is available from 1966-01 (TN1 and IR8).
  - **Result, 1962-66: extension raised by 1 and a 30% input subsidy from 1962-01, against 1961 policy:**

    | Method | Adoption 1966-12, policy | Adoption 1966-12, reference |
    |---|---|---|
    | Fertiliser | 0.41 | 0.38 |
    | Pumps | 0.15 | 0.10 |
    | Mechanised boats | 0.21 | 0.04 |

    - The rice_food multiplier is 1.017 and fisheries 1.077.
    - Real GDP in 1966-12 is +0.8% (nominal -1.6%, CPI -2.4%).
    - Ledger checks are below 1e-6.
  - **Held (published, not posted):** adoption capex and its financing, subsidies and extension spending as government posts, imported inputs through the FX gate.
  - **Tests:** `tests/test_core_v3_diffusion.py` (4).
- **V3-71 (culture industries: culture_core; indicators only).**
  - `culture.on` (default 0) publishes `m["culture"]`: cinema spending, the Malayalam box-office share, films a month, halls, daily circulation, libraries, book titles and troupes, by Neon's equations.
  - Each scale is fixed so the 1961 values are `culture.base`: Neon's 1960 anchors (unchecked) x 1.354 for real-Kerala counts; films language-wide, not scaled.
  - **It posts nothing and re-splits no demand.** The macro run is identical on or off (tested). The entertainment tax, ticket and paper spending and newsprint imports stay inside the existing aggregates.
  - **Events** (landmark film, literary movement, censorship row, studio collapse) are drawn only in an ensemble, on `sim.rng("culture")`, with hazards capped at 0.15 a month. 3 were drawn in 1962-66 at seed 1962.
  - **No names are generated.** The real works and people of Malayalam cinema and letters are real-world facts in this world, and invented ones would be proposed canon. The year cycle fills the name from the real record or from approved canon.
  - **Result 1962-66** (society core off, so literacy is held):
    - halls 340 to 306, as real consumption falls in 1965-66;
    - circulation flat (474,000);
    - libraries 3,520 to 4,141;
    - about 7 Malayalam films a year (Neon: about 40-45 by 1970, which needs the literacy and urban growth of the society and urban cores).
  - `press_idx` feeds statecap's press term.
  - A Hydrogen prompt for the real 1955-70 record (films a year, halls, circulation, libraries) would firm up the base; optional.
  - **Tests:** `tests/test_core_v3_culture.py` (3).

- **V3-72 (round-3 review fixes).**
  - **Labour off path:** the `striking` flag that the government facade reads is now set only while `labour.on` = 1. Before, an ensemble with
    `government=True` could see strikes with the core off. Test: 24 ensemble months with the core off, flag always False.
  - **Diffusion on taluk slots (BRIEF section 11):** the adoption state is per method and taluk slot (80), not per division. a0 is seeded through
    the 1961 slot-to-division lookup, each slot weighs region_weight x its share of its division's 1961 population, and the regional figures are
    reports through the dated lookup. Inputs are uniform inside a division, so V3-70's 60-month run is unchanged to 6e-16.
  - **Bit-identity:** 60 default months (all four cores off) equal cf43f2fd, the commit before round 3, with `==` on GDP, CPI and cover.
  - **Logged, not fixed:**
    - Coir capital flight cuts `cap[2]`, which also holds the coconut palms the crop layer owns. It does not fire in 1962-66; split it before
      `labour.m_thresh` can be crossed.
    - Culture halls follow real consumption with no growth trend (340 to 306 by 1966), so they cannot reach Neon's 1970 anchor until the
      urban and society cores feed them.

- **V3-73 (the cutover date as a parameter; rerun of 1961, BRIEF section 13).**
  - `load_state(cut)` and `build(..., cut=)` take the cutover label; `kerala_sim/core_v3/cuts.py` names the approved run of each cut (1961-12: `world-1961-01_1961-12-steer-s1961`; 1960-12: `world-1960-01_1960-12-steer-s1960`). `Sim.cut` / `Sim.cut_year` come from `state.marks["cut_label"]` (states exported before V3-73 carry none: they are the 1961-12 cut).
  - Every 1961-specific reference now reads the cut: the flows of the cut year (`marks["flows_1961"][cut]`; the mark names are kept so the old pickles load), lever lookups at the cutover, `n_month` (months since the cut), the import-price drift index, the neutral rice crop year (the cut year's crops), the coconut index exponent, the labour units' last round, prod_core's cut-year and previous-year value added, and politics_core's growth input before 12 months of v3 history (0.0145 at 1961-12 as before; the World's own cut-year real growth otherwise: 5.26 percent for 1960).
  - Caches are keyed by the cut (`core_v3_out/<name>_<cut>.pkl`, `prod_<year>.pkl`, `plantations_<year>.pkl`); the default cut keeps its old file names. The World is loaded once a process for all cache builders (`cuts.world`).
  - **Cut overlays** (only for a cut other than 1961-12, as dated lever changes from the cut): `ration.price` = the World's issue price at the cut (the lever's base 21.3475 is the 1961-07 cost-recovery price); `tax.sales.rate` = the World's statutory rate at the cut (0.04 at 1960-12; 0.05 is the rate after the July 1961 budget). The sales-tax kappa is calibrated to the cut's yield either way, so the overlay matters only for later rate changes.
  - `rice.crop_real` gains two dated values: 1.0632 from 1960-07 (the 1960-61 crop, 1,050.7 kt, over the 1961-62 crop, 988.2 kt; Hydrogen round 6, DES Kerala Compendium 2023 Table 4.10.1) and 1.0 from 1961-07. The year factor divides by the cut year's value (1.0 at 1961-12, so the default is unchanged), so the 1961-62 crop is 0.9405 of the neutral crop in a 1961 rerun.
  - **Estimates (no 1960 value in the World or the data):** the households' direct tax by class at 1960-12 (the tax link was in shadow until July 1961, so the World has only the total): the 1961-12 class shares (`export.direct_tax_class_share`) x the December 1960 flow (Rs 58.0 lakh). The central rice allotment and India's rice price stay at 1.0 for 1961 (relative to the 1960 cutover imports and price). `labour.u_1961` (NSS 16th round, 1960-61) serves the 1960 cut as well. The 1960 World's small export duty flow (Rs 2.8 lakh a month) has no v3 reader and is left out.
  - The World at 1960-12 has no coal imports line (`imports_goods`): read as 0.
  - **Default path bit-identical:** 60 months in a throwaway worktree at c20dfe11 against this commit, in three configurations (the default; politics, legislature, government, land and society on; an ensemble, shocks on, seed 7): GDP, CPI and cover equal with `==` in every month.
  - **Tests:** `tests/test_core_v3_cut.py` (3): the default cut, a 12-month 1961 run from 1960-12 with the ledger checks under 1e-6, the rebased rice crop.

- **V3-74 (general elections in v3: `elections_v3.py`).**
  - Driven only by a steer's `elections` entry (`PoliticsCore.set_elections`); without one nothing runs, so the default path is unchanged (and `pw.due(1966)` never fires an election in the 1962-66 runs).
  - The legacy order, minimal: inside the campaign window the late momentum (A-PO-K4) and the transient's decay (A-PO-K6); in the election month the electoral system from the World's constitution at the steer's cutoff (`resolve_system`: first past the post), the Delimitation Commission's 1951-census map by the legacy engine's own `_delimit_for_election` on the v3 political world (cached at the cut, `core_v3_out/poleng_<cut>.pkl`; rolls from v3's cohort population; 13 seats renamed, 14 reserved), the local bodies' signals (`_lb_refresh`), the formation levers from `politics_formation.yaml` (new_ministry 1 from 1961-01, honeymoon 0.55), `run_election` on the keyed stream `sim.rng("election")`, then the J1 ouster (leaders.on_election). v3's living-standard tilt (`cal["Gsol"]`) is taken out while the map moves and carried to the new seats with the same weights.
  - The House: `legislature_core._sync_house` rebuilds it from the new members (as before); with `ministry_rules` (set by the steer adapter) it also applies the legacy A-PO-F1 change of ministry, and the steer's `cabinet` with the replace rule in its month (a name must sit for a governing party, else skipped and listed).
  - **Not built:** the campaign's news events (v3 politics carries no news), the halt, the MMP design proposal, by-elections, the actors' appointment rule (vacant portfolios stay vacant unless the steer names someone), params/cabinet.yaml appointments, January rolls.
  - Found, not fixed (would move the default path): v3 never advances `pw.year` (it stays at the cut); the election sets it in its month only.
  - **Result, 1961 (seed 1961, plain):** KSC 98, CPK 42, League 11, TTNC 9 (shares 44.7 / 30.2 / 4.8 / 3.7 percent; loyalists 6.7, independents 6.9); a KSC majority, Pattom stays Prime Minister; one minister loses his seat (R. M. Seethi Moulavi). The approved run: KSC 79, CPK 63, League 9, TTNC 9 (43.3 / 34.7 / 4.9 / 3.8), the KSC-League coalition, 88 of 160. Ensemble (20 seeds, shocks on): KSC mean 97 (78-110, p10 91, p90 103), CPK 43 (34-64); a KSC majority in 19 of 20, one hung House (KSC-League).
  - **Tests:** `tests/test_core_v3_rerun.py` (no election without a steer; keyed, 160 seats, a government, the House follows the members).

- **V3-75 (the steer adapter: `steer_v3.py`; ration cost recovery; steer opinion events; forbid).**
  - Reads `sim/steer/YYYY.yaml` in the main checkout (read only) and reports every item as applied, mapped, dropped or not supported. Path `recommended` drops the items where the user did not take the recommendation (1961: `tax-households-live-1961-07`, halt 2 item 7 (b)); v3 never halts, so every accepted halt runs on.
  - `ration.cost_recovery` (new lever, default 0): the steer's ration directives (subsidy mode 1 at Rs 0, repriced monthly) map onto it: each month `ration.price` is set to the scheme's own unit cost of the month before ((procurement + imports) / maunds supplied). 1961: Rs 18.65 a maund in January (from 15.92 at the cut) to 21.55 in December; the legacy's July price was 21.35.
  - Steer opinion events (the legacy `_bridge` event) go into the sentiment step's `events` for their months (`PoliticsCore.steer_events`); the steer's `forbid` reaches the government agent's `_steer_forbid` (legacy B2). Both empty by default.
  - **The accepted July 1961 budget** (halt 2, 2 (a) and 3 (a): drafted by the legacy agent, so not in the steer file) is mapped onto v3 levers: `tax.sales.rate` 0.05 from 1961-07 (the 1960-12 World had 0.04); `plan.scale` x 1,748.63 / 1,544.51 / (1 + budget.real_growth) from 1961-07 (the Annual Plan cap of the 1960-12 and 1961-12 Worlds), and v3's own July rate step off for that budget only (`budget.step_max` 0 in 1961-07). Not mapped: the plantation tax 1 -> 2 Rs an acre (no lever, Rs 6.6 lakh a year), the agricultural income tax schedule (commences 1962-04) and the trimmed heads (v3 has no heads).

- **V3-76 (the rerun of 1961: `rerun_1961.py`).**
  - Cut 1960-12, seed 1961 (the steer's canon seed), every v3 core on (politics, legislature, government, land, society; crop on); round-3 cores (labour, diffusion, statecap, culture) on, and a variant with them off. Decomposition variants (logged lever changes only): `no_cost_recovery` (`ration.cost_recovery` 0), `neutral_crop` (`rice.crop_real` 1.0632 from 1961-07, no real fall), `no_budget_map` (v3's own July rule). Output `core_v3_out/rerun_1961.json`; the report is `collab/core-v3/RERUN-1961.md`.
  - **Measured (round-3 on; legacy approved run in brackets):** nominal GDP Rs 742 crore (759); real output at cut prices 733 against 1960's 745 (legacy real growth +1.45 percent); CPI December 467.2 (426.7), +7.8 percent December to December (-1.6); cover 3.37 months (4.08); unemployment December 8.8 percent (3.7: v3 is calibrated to the NSS 8.8, V3-47); approval December 27.3 percent (32.9); population 22.88 M (22.89). The ledger checks are below 1e-11 every month.
  - Round-3 on against off: no visible difference in one year (GDP 742.10 against 742.13 crore, CPI 467.18 against 467.12; mandays lost 1.07 M with the labour core on, against the 0.8 M baseline), as designed (every round-3 effect is measured from the cut's own baseline).

- **V3-77 (user decision, 2026-11-22: "Yes, all four on").** `labour.on`, `diffusion.on`, `statecap.on` and `culture.on` are 1 by default
  from the cutover. The off path is kept and tested explicitly (`lv_off` in the four test files); with all four set to 0 the run is still
  bit-identical to cf43f2fd (V3-72). In the 1961 rerun on and off are the same to 0.1 in CPI (each effect starts from the cut's baseline).
  `statecap.gate` stays held.

- **V3-78 (user, 2026-11-22: "political news events be added").** `news_v3.py`, called from politics_core before the sentiment step (lever
  `politics.news.on`, 1 by default at the user's request; 0 is the old path). It carries the legacy engine's news:
  - the World's running items at the cut (7 at 1960-12);
  - last month's labour_core strikes as the catalogue `strike` item (shocks runs only);
  - the dated news files;
  - the campaign window's draws with the campaign kick and the window multiplier. The plain run takes the mean of `politics.news.ev_samples` = 64 draws from a fixed stream, each scaled 1/K. This is an expectation, not a draw.
  - the legacy outside pushes (`regional.events`, `highrange.gap_events`; lever `politics.news.outside`).

  Not carried: `regional.step` and `highrange.step` (movement ladders and drawn items), and the hazard news, until step 7.
  - **Measured (1961 rerun, recommended path):**
    - news off reproduces the earlier rerun exactly (approval by month, GDP and seats);
    - news on: KSC 95, CPK 45, League 11 (off: 98, 42, 11), and approval in December 27.0% (27.3);
    - the economy is unchanged;
    - the 20-seed ensemble gives a KSC majority in 18 of 20 (19 of 20 before), with KSC seats 74 to 104.
  - News narrows the gap with the approved House but does not close it; the main gap is elsewhere (v3's CPK share).
- **Growth note (2026-11-22, RERUN-1961.md section 5.5).**
  - The -1.6% real fall in 1961 is about -1.9 points from the cut level (v3 starts 1.9% below legacy December 1960) and about +0.3% of underlying growth, against legacy's +1.45%.
  - Capacity grew (+5.7% from prod_core); demand fell short through dearer rice, the crop fall, the July sales tax and cost recovery.
  - Builds: a level-neutral cutover on output, and closing the rice cycle at December cuts.

- **V3-79 to V3-84: health and education cores (step 6b, HEALTH-EDUCATION.md).** Both ON by default (user, 2026-11-22: new v3 engines on by default); off (levers 0) is bit-identical to the commit before (60 months, plain and shocks; GDP, CPI, cover, pop, births, reserves compared with ==).
  - **V3-79 (hooks and neutrality).** Mortality reaches the legacy kernel through its existing `mort_extra` intake and fertility through a scaled `Offsets`, only while `health.on` is 1. `demog.cohort = 1` has no rate trend (fixed 1961-12 offsets), so health's ratio factors are the whole movement and nothing double counts. Every driver is a ratio to the cutover; income, food and GDP use 12-month means (1.0 until a year is seen); the literacy other cores read is lagged one month. Month 1 equals the old path exactly.
  - **V3-80 (data choices).** Hydrogen over Neon throughout: 1961 IMR 93 (Hydrogen 98 in 1960 and 74 in 1965, interpolated; Neon's 66 rejected); PHCs 94 (Hydrogen), not Neon's dispensary-inclusive 370; the 1990 PHC jump (204 to 894) unused; literacy seeded from Hydrogen 2A crude rates put on the 5+ base (1981: 78.85 is 7+, 70.42 crude); teachers 100,950 (Hydrogen) not 110k. Smallpox: April 1977 is India's certification, global was 1979-80; the raw CSV is left alone. Seeds are real-Kerala counts scaled by the model's population over 16.904M (about 1.35). Neon's gS is read as an exponent per unit of survival (the per +0.10 reading is ten times weaker).
  - **V3-81 (education structure).** Stages LP, UP, HS by sex on 80 slots; June decision; seats from teachers; teachers with TTC and B.Ed lags and a payroll cap; literacy a cohort stock aged 1/60 a month with entry at age 10; a schooling-years stock for the fertility link; three college streams and four skill stocks with graduate unemployment; aided agitation relative to the cutover rules.
  - **V3-82 (money, no double count).** Only the deviation from the 1961 path is posted, onto m["W_pub"] (fiscal.settle posts it): staff and teachers above T0 (1 + pub.emp_growth)^t, opening stocks, times the aided parity ratio; zero in month 1. Held, published only: the REV heads and grant-in-aid split, imported drugs (drug_fx_lakh), campaign and family-planning cost, private and mission wages. Epidemics: expected deaths always; outbreak waves only with shocks, on `sim.rng("health")`.
  - **V3-83 (capital driver).** Capital grows with the Plan's completed capital (project gate completions over Plan0); gross adds at index 1 = Hydrogen's 1960-70 net pace plus depreciation. The v3 baseline's gate completes nothing after 1966 (licence cut 0.4, Plan unspent), so beds peak near 1968; this is the known mid-1960s stall, not fixed here.
  - **V3-84 (literacy link).** `lit_scale(sim)` multiplies the literacy that labour, diffusion, statecap, culture and groups already read by (5+ literacy over its cutover value), exactly 1.0 when off; with society on it multiplies society's value.
  - **Measured (default on, 1961-12 cut; real in brackets, Hydrogen/SRS/Census):** 1971 IMR 86 (58), CBR 33.9 (31.1), CDR 15.6 (9.0); 5+ literacy 59.4 (69.8), female 49.5 (62.5); GER LP 106, UP 56, HS 29 (110, 78, 45); teachers 121k (about 137k in 1970). With real drivers (family planning index, campaign efforts) CBR 27.3 and IMR 81. Neon's mid elasticities on the stalled baseline explain about a fifth of the real IMR fall; the gap is reported, not tuned.

- **V3-85 to V3-91: the stall fix (STALL-FIX.md; levers in core_v3.yaml; tests/test_core_v3_stall.py).** All on by default; each off path is tested (`ration.on`, `dev.auto`, `world.recorded_prices`, `works.on`, `plan.next.on`, `budget.gdp_elast`, `growth.*` at zero give the old run).
  - **V3-85 (reserve floor and import rationing, Neon round 10 section 4).** Fault: reserves went negative from 1968 (-4,001 lakh by 1971): nothing stopped imports being paid from reserves that did not exist. Now the month's import bill is held to the foreign inflow (exports, remittances, India settlement, aid, less external redemption and interest) plus `ration.draw` of the reserves above the floor (`rbk.reserve_floor_months`, 1.0 of the 12-month import mean). The shortfall is cut by priority tier (`ration.tier`: tier 1 sugar, cloth, other consumer; tier 2 kerosene, cashew nuts, machinery, invisibles; tier 3 food, fuel inputs, intermediates), each tier to `ration.max_cut`. Drugs are protected by `health.drug_floor`; the ration's rice and households' direct imports are not cut. A backstop trims invisibles if the estimate misses. Departure from Neon: three tiers on the engine's nine import groups, not five (drugs are not an import group here). Invariant tested plain and with shocks.
  - **V3-86 (unattended devaluation and stabilisation credit, Neon stages 3 and 4).** Realignment when the 3-month cover is under `dev.cover` (1.25; Neon says 1.0, the floor here is 1.0) for `dev.months` (3), cooldown 12 months, step clamp(0.20 + 0.5 RER gap, 0.15, 0.35), ceiling `dev.max_total` 1.58 (the Indian 1966 level, 4.76 to 7.50). A stabilisation credit of `dev.credit_months` (1.5) of imports is drawn when the cover is under 1.5: an external loan on the row bond at the existing external rate. The source is unnamed (canon question: IMF membership). Reserves are revalued at the new peg (a valuation change through nfa0, so I-3 holds). Overridden by `dev.auto` 0, a float regime, or a dated `fx.border_mult`. Published in `m["dev"]` (proposed step, cover, log) for the halt card. A first version (12-month cover under `rbk.cover_halt`, 30% steps) fired three times in five years and took CPI to 3.6x: rejected.
  - **V3-87 (recorded world prices, replaces the flat path of V3-10).** Rubber, tea and coconut oil follow the Pink Sheet (relative to the cut year mean, gaps interpolated, last value held after 1980); pepper has no series at the cutover and cashew none, so both are held flat. Imports: no usable series (the All-India WPI is a rupee index that moves with the 1966 devaluation), so `world.import_inflation` 2% stays. Coffee has a series but no channel; not used.
  - **V3-88 (the Second Plan works carried across the cutover).** Fault: the approved World register at 1961-12 held six works building (electric steel 21 of 39 months done, Walayar cement 18/55, light engineering 15/28, Cochin export zone 18/35, Alupuram enlargement 3/32, Neriamangalam hydro 84/135) and v3 lost them. `works.py` carries them (cache works_<cut>.pkl): progress at the gate speed, then capacity, domestic and export sales and import substitution (`works.import_subst`) in modern manufacturing, and an export line from the zone. Opened in the plain run: light engineering 1963-01, export zone 1963-05, steel 1963-06, Alupuram 1964-05, cement 1965-01, hydro 1966-03 (hydro MW held: v3 has no power constraint). Full run adds 980 lakh a year, about 49% of modern manufacturing output at the cutover, and about half a point of growth in 1963-65.
  - **V3-89 (next plan, PLACEHOLDER not canon).** `plan.next.*`: from 1963-08 the Plan is `size` x the Second Plan real level x (real output index)^`elast`, with `alloc` as its sector mix (default the Second Plan shares). The user sets it in the year cycle.
  - **V3-90 (growth: productivity, Neon section 2).** Five demand-led sectors: logistic catch-up (alpha_H 0.0275 x literacy ratio, ratio0 0.35 GUESS, frontier 1.75%), Kaldor-Verdoorn 0.375 in modern manufacturing, own innovation 0.3% (GUESS), and eps_K 0.12 on the finished-Plan-project stock K (public capital), read by cost-push pricing as lower unit cost. The FDI term is held (no FDI stock). Government purchases follow real output (`budget.gdp_elast` 1: a guess, Neon gives no figure).
  - **V3-91 (growth: exports and investment, Neon sections 1 and 3).** Export shares grow with world income (`world.income_growth` 4.5% x `growth.eps_world`: primary 0.7, other traditional 1.5, manufactures 2.0) and, for other traditional and modern manufacturing, with the exporter mass N (sunk-cost entry, eta 0.0275, delta 0.01, F0 0.15 GUESS, cut by the export zone); `export.subsidy` is a dated lever (0). Household and small-enterprise investment responds to utilisation (`growth.inv_beta` 1.0, a flexible accelerator). Neon's Kaleckian block with the finance and machinery caps is NOT built. Neon assumes a 13-15% investment share in 1961; the engine's is 0.092 and stays.
  - **Measured (default, seed 1962, 120 months from 1961-12):** real growth 1965-71 +1.9% a year (was +1.3%), per head 0.0% (was -0.5%), 1962-66 +2.7%. Lowest reserves 1,928 lakh (was -4,001). Without world-income demand +1.4%, without catch-up and public capital +1.8%, without the devaluation rule +1.4%. Health and education backtest, 1971: IMR 84.2 (was 86), CBR 33.8, CDR 15.1, 5+ literacy 59.6%: moves under 3%. The rerun on cut 1960-12 runs; December 1961 GDP 7,273, CPI 468.1, cover 3.70.
