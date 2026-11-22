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
