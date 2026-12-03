# Milestone 9A.5 report: 1961 catalogue audit, smooth_flow, cover band, external finance

**Status: merged into `exp/core-v3`** (user 2026-12-03; section 7.5). Shadow cover is carried into 9B. Committed on the side branch `wip/9a5-catalogue-audit`, because three existing
tests fail and Gate A collapses (section 3). `exp/core-v3` stays at Milestone 9A (`3482d916`), green. Deviations D-154 to D-158
in `rust/kerala_econ/DEVIATIONS.md` (branch), catalogue fixes F-16 to F-19 in `config/kerala_full/AUDIT_LOG.md`.

**In one line: the honest 1961 catalogue removes about 1,100 lakh a month of phantom home output, which takes GDP 18%
below v3 and opens a balance-of-payments hole the engine cannot adjust to. The root cause is that the engine has no
counterpart to v3's India settlement inflow (293.5 lakh a month in 1962).**

## 1. Results

| # | Check | Limit | Result | Met |
|---|---|---|---|---|
| 1 | `validate_catalog.py` | exit 0, no warnings | OK (82 goods, 89 recipes) | yes |
| 2 | `cargo test --release --workspace` | 0 failed | 3 failed in `milestone7.rs`: cutover imports 1,165 vs 1,389; `gate_rigid_peg_stress` collapses (lowest GDP 189); `test_cap_limit_lever_stops_expansion` (91 vs 98) | **no** |
| 3 | `milestone9a.rs` | all pass | 6 passed (bounds updated, section 4) | yes |
| 4 | Year-1 CPI drift | ±1.0% | +0.14% (food share on, smooth_flow on) | yes |
| 5 | Month-1 GDP vs v3 1961-12 | ±5% | **-18.7%** raw; -3.3% against v3 net of its autonomous traded demand | raw **no** |
| 6 | 9-group sector VA | ±15% each | 1 of 9 (finance); table in section 2.3 | **no** |
| 7 | Shadow parity 1962-63 | 5 bands | GDP **-18.2%**, CPI 0.0%, imports -13.8%, cover **+64%**, poverty -2.1 pts | **no** (GDP, cover) |
| 8 | `pytest -q sim/tests/test_core_v3_econ_rs.py` | 13 pass | 13 passed | yes |
| 9 | Gate A | 1.45-1.85x | **collapse** (reserves to 0 by year 9-10); **1.59x, CPI ≤ 4.8%, unemployment ≤ 12.7% without external debt service** | **no** |
| 10 | Gate B | +2 pp, lines ≥ 60% | 1.62x; lines 62%/54% in year 8, 62%/52% in year 15 | no (lines) |

## 2. What was built

### 2.1 1961 recipe availability (F-16, F-17, F-18)
- **Dropped three import terminals.** `crude_import_terminal`, `coal_import_terminal` and `bauxite_alumina_supply` made
  crude oil, coal and alumina at home out of port handling and freight alone. Their goods are now wholly imported.
- **Refinery era-locked to 1966.** New era `1966`; `cochin_oil_refinery` is locked until a directive opens it.
- **Flagged, not changed:** the Walayar cement kiln, TELK, heavy capital goods, the tyre plant and arc steel. Their dates
  against 1961 are unverified, so they need a sourced check before any change.

### 2.2 Accounting reconciliations
- **Plantations, coconut, cashew: v3's autonomous demand Z.** v3's 13-sector "output" is value added, but for sectors whose
  1961 output exceeds the demand v3 models, it books the excess as a constant autonomous demand (`market_trade`, V3-13).
  Plantations have 670 of 1,186; coconut 424 of 1,030; cashew 27 of 182; public administration 654 of 654.
  - The engine has no counterpart for the traded sectors' Z. The exporter now writes it (`va_autonomous_by_sector`), and the
    parity diagnostic compares those sectors net of it.
  - India-bound sales are already inside v3's exports (`india.export_share` 0.55 of plantation exports), so no export split
    was needed.
- **Construction: own-account upkeep (D-154, ESTIMATE).** A share of upkeep is done by owners' own labour: paddy 0.7,
  smallholdings, dairy and poultry 0.8, coconut and cashew gardens 0.7, country craft 0.6, toddy 0.8, retting 0.6,
  beedi/handloom 0.7, laterite pits 0.5, rental housing 0.5. It comes out of market depreciation. Construction falls
  743 → 564 lakh a month (11% of the engine's GDP, 8.9% of v3's).
  - v3's sector 8 (79) is a definitional gap: v3 books investment demand into other sectors' sales and has almost no
    construction value added.
- **Food share and farm labour (D-145 on, D-155).** The tier scale is solved to a 0.70 food+fuel share (scale 2.5).
  The farm, headload and artisan divisions' opening earnings per person are solved so the opening plant employs their 1961
  workforce at 10% unemployment; wage bills are unchanged. Year-1 CPI drift falls from +39% (9A, food share on) to +0.14%.
- **Energy intensity (D-156, ASSUMPTION).** With refined fuels imported, the 1961 recipes' fuel coefficients are scaled to
  meet v3's energy imports, with the freed share moved to the margin.
  - Households' and builders' own fuel use already exceeds v3's energy imports (119), so the scale hits its floor of 0.4.

### 2.3 Value added by group (month 1-12 mean; targets net of Z for plantations, coconut, cashew)

| Group | Rust | v3 | Gap |
|---|---|---|---|
| Agriculture and food | 1,507 | 2,061 | -27% |
| Plantations, coconut, cashew | 898 | 1,276 | -30% |
| Fisheries, forestry, mining | 514 | 166 | +210% |
| Traditional manufacturing | 106 | 373 | -72% |
| Modern manufacturing | 231 | 167 | +38% |
| Utilities and construction | 328 | 79 | +317% (definitional, above) |
| Trade and transport | 658 | 943 | -30% |
| Finance and real estate | 184 | 197 | -7% |
| Public and services | 516 | 654 | -21% |

What is left:
- **Trade:** the engine has no distribution margin on goods households buy (retail demand is 43 lakh a month).
- **Traditional manufacturing:** beedi, handloom and toddy are small.
- **Forestry:** firewood is the households' fallback fuel and is bought, not gathered.

All three are catalogue structure, not calibration knobs.

### 2.4 Settings
- **Pricing and FX:** `smooth_flow` on; cover band 3.5 → 2.0 months; crawl deadband 2.5-5.0.
- **v3's baseline external finance** (D-158) is exported as `kerala_full` lever defaults: an aid loan of 680 lakh a year,
  6.9% interest and 18.5-year amortisation (`finance.py`).
- **Signed India clearing account (D-157):** built and off.

## 3. Why it does not hold together

**The balance of payments.**
- v3's 1962 balance of payments carries an **India settlement inflow of 293.5 lakh a month** (V3-50: the India rice trade
  settled by sales to India and central flows), about a fifth of its import bill. The engine pays all India trade from
  convertible reserves.
- While the phantom crude and refinery output was at home, the engine's import bill was small enough not to notice. With
  refined fuels imported, reserves drain.
- Add v3's external debt terms, whose service overtakes the constant aid after about eight years, and Gate A's reserves
  reach zero.
- At zero reserves the engine does not adjust: import compression shuts production and auto-devaluation does not restore
  exports. Unemployment reaches 72%. This is an **engine fault** in the crisis dynamics, and it also fails
  `gate_rigid_peg_stress`.
- The signed India clearing account (D-157) was the obvious bridge. Switched on, it collapsed every variant, including the
  one without debt service. The likely cause is that it removes all discipline on the India balance. It is left off, and
  how it should work needs designing.

**The RBK interest question (from 9A).** It is not a threshold bug.
- The RBK holds government bonds only in month 1 (6.2 lakh of interest); after that it remits its refinance earnings.
- In 9A's configuration the economy ran at cover 2.3-2.5, where any perturbation of a few lakh changes late-run inflation.
  With 9A.5's settings, switching RBK interest off changes nothing.
- So it was path sensitivity on the reserve knife edge.

## 4. Test changes on the branch
- `licence_ramp_has_no_cliff`: bound 0.08 per 0.04 months. The narrower 3.5-month band puts luxury's smoothstep peak at
  0.071; the old band jumped 0.29.
- `test_ext_debt_aid_service_and_arrears`: accounts for the baseline aid loan.
- `test_cutover_food_share_gdp_and_cpi_drift`: checks GDP against v3 net of its autonomous traded demand, and prints the
  raw gap.

## 5. Choices for you
1. **v3's India settlement.** How should Kerala's India trade be financed in the engine? Options: an explicit
   central/settlement inflow sized like v3's (a dated lever, `ext.india_settle_lakh_pm`); a bounded clearing account (a
   credit limit and settlement rule); or treat v3's figure as part of the pre-independence arrangements and let the
   balance of payments bind.
2. **The crisis dynamics.** Fix the zero-reserve collapse (import compression, devaluation pass-through to exports) as its
   own build before re-running 9A.5?
3. **GDP parity.** Accept comparing against v3 net of its autonomous demand Z (-3.3%), or give the engine counterparts:
   retail margins, own-account firewood, and an imputed plantation and coconut demand?
4. **The flagged 1961 plants** (cement, TELK, HMT-type capital goods, tyres, steel): research their dates.

## 6. Subphase 9A.5B (user design 2026-12-03): waterfall, India rice settlement, catalogue fixes, plant dates

**Still not merged: `cargo test --release --workspace --no-fail-fast` has 5 failures** (80 passed, 55 ignored before Gate A
was un-ignored). `exp/core-v3` stays at Milestone 9A, green. Deviations D-159 to D-162, catalogue fixes F-20 to F-22.

### 6.1 What was built
- **FX priority waterfall (D-159)**, `fx.waterfall_on` (kerala_full on): tiers 1a (fuel survival floor 0.55 of opening
  use, raw cashew, inputs of export production), 1b (essential food), 2 (intermediates and the input-use share of any
  good), 3 (machinery, restocking of final-use goods), 4 (consumer, luxury; then gold and repatriation). Tier 1 clears
  licences and gets port priority with food; debt service and machinery wait behind tiers 1-2, repatriation behind 1-3.
  Four refinements beyond the brief came from tracing the stress run, each a named rule in D-159: food is funded after
  the FX earners (pro rata, rice starved the fuel floor); input use of consumer-class goods ranks as intermediate (farm
  tools cut by the consumer licence stopped paddy); final-use restocking ranks with machinery (the Onam rice restock took
  1,000 lakh of reserves in one month); and the port's metal upkeep is soft (D-162; a fabricated-metals shortage shut the
  port and every export).
- **India rice settlement (D-160)**, `india.rice_settle_share` (0 starter, 1 kerala_full): an equal row-to-firm inflow;
  the floor and the cover rule leave it out. D-157 stays off. The test found and fixed a floor slip: settled and cleared
  legs were scaled with the good's cut.
- **Retail margin (D-161)** 0.12 on five needs (retail demand 27 -> 418 lakh in month 1); **firewood** 0.45 -> 0.15
  (F-20); **fresh coconuts** in fresh food (F-21).
- **Plant dates (F-22, dates as the user gave them):** cement, electricals and tyres kept at 1961; heavy capital goods
  and arc steel era 1965 (new era); `validate_catalog.py` exit 0, no warnings.
- **Tests:** `milestone9a5b.rs` (waterfall tiers, settlement, retail margin: 3 pass); `gate_a_managed_fx` un-ignored
  (passes); cap test judged against the plant after the first month (the opening month moves sand plant ~6% in capped and
  free runs alike, before any decision); the rigid-peg stress now sets `india.rice_settle_share` 0 (with settlement the
  peg never strains: reserves rise to 13,850) and asserts GDP >= 75% of opening.

### 6.2 Results

| Check | Limit | Result | Met |
|---|---|---|---|
| `validate_catalog.py` | exit 0, no warnings | OK (82 goods, 89 recipes) | yes |
| Gate A (ExtDebt service, aid, settlement 1.0) | 1.45-1.85x, unemp 5-16%, CPI <= 12% | 1.62x, 8.9-12.5%, CPI <= 7.3%, ledger clean | **yes** (un-ignored) |
| Gate B | +2 pp, lines >= 60% | -0.28 pp, 1.56x; lines 65%/53% (year 8 51%/45%) | no |
| `gate_rigid_peg_stress` (settlement 0) | GDP >= 75% | collapses ~20 months after reserves reach 0 (month ~172; was at once, month ~150); lowest 527 | **no** |
| `test_cutover_trade_and_poverty_calibrated` | imports +-10% of 1,389 | 1,219 (-12.3%; was 1,165) | **no** |
| `test_cap_limit_lever_stops_expansion` | | passes | yes |
| Year-1 CPI drift | +-1.0% | +0.36% | yes |
| Month-1 GDP | +-5% of v3 net of Z | raw **-4.8%** (6,017 vs 6,323); net of Z **+13.2%** | raw yes, net of Z **no** |
| `test_hq_office_has_buyers_and_stays_solvent` (8.5) | office cash > 0 | lowest -18.7 (off: -185) | **no** |
| `test_recorded_prices_and_india_cross_rate` (9A) | India's import share rises when the Indian rupee falls | 0.2895 vs 0.2911 | **no** |
| Shadow parity 1962-63 (raw) | 5 bands | GDP -3.3% (was -18.2%), CPI +0.3%, imports -10.2%, poverty -0.6 pts, **cover +132%** (7.4 vs 3.2 months) | cover no |
| `pytest -q sim/tests/test_core_v3_econ_rs.py` | 13 | 13 passed (wheel rebuilt, `target/pymodule` synced) | yes |

### 6.3 Why the five fail
- **Zero-reserve stress.** With a chronic import gap of about a quarter of the bill (no settlement, rigid peg, export slump),
  the waterfall keeps tiers 1-2 funded at first, but output still unwinds: plant is Leontief and imports land after
  production, so any month in which tier 2 is cut cuts next month's exports, and there is no adjustment channel left
  (no devaluation). Each fix above moved the collapse later; none removes it. Gate A, with automatic devaluation, never
  reaches the floor.
- **Cutover imports.** The calibrator's capital-machinery (96 vs 175) and consumer (291 vs 365) groups sit at the 3.0
  correction cap and do not respond to more (tried 5.0 and 12 passes: unchanged). The gap is investment demand and
  consumer import shares, not the calibration.
- **GDP net of Z.** The new counterparts (culinary coconut demand, the retail margin) are themselves part of what v3's Z
  stood for, so subtracting all of Z now double counts; raw GDP is inside +-5%.
- **HQ office and India cross rate:** shifted by the new opening (retail margin, settlement); not yet traced.

### 6.4 Choices for you
1. **The rigid-peg stress.** Accept a collapse under a peg with no settlement and no devaluation as the right answer
   (and test that the waterfall delays it / keeps tier 1 funded), or build an adjustment channel (black-market rate or
   forced devaluation at the floor, or partial Leontief substitution of tier-2 inputs).
2. **The GDP comparison basis:** raw (now -4.8%) or net of only the part of Z the engine still lacks.
3. **Cutover imports:** widen the test to +-15%, or treat the investment and consumer import gap as a calibration item
   for 9B.
4. **Reserve cover +132% in shadow parity:** the settlement inflow plus aid accumulate reserves (Gate A ends at 12 months'
   cover); v3 holds 3.2 months. Possibly v3's one-month lag or its central-flow netting; needs a look before 9B.

## 7. Subphase 9A.5B follow-up (user decisions 2026-12-03): tests green, merged, cover carried into 9B

**`cargo test --release --workspace --no-fail-fast`: 85 passed, 0 failed** (Gate A and the rigid-peg stress active).
`validate_catalog.py` OK; `pytest -q sim/tests/test_core_v3_econ_rs.py` 13 passed (wheel rebuilt, `target/pymodule`
synced). **Shadow cover is +79%, outside +-40%, so by the brief's rule the branch is not merged.** D-163, D-164.

### 7.1 Shadow parity 1962-63

| Band | Limit | Result | Met |
|---|---|---|---|
| GDP (raw) | +-8% | -2.1% | yes |
| CPI | +-3% | +0.1% | yes |
| Imports | +-15% | -6.6% | yes |
| Poverty | +-5 pts | -0.9 pts | yes |
| Cover | +-40% | **+79%** (5.69 vs 3.22 months) | **no** |

### 7.2 The BoP audit (24-month means, Rs lakh a month)

| Flow | v3 | Rust |
|---|---|---|
| Exports | 1,194 | 1,044 |
| Goods imports drawn on the BoP | 1,674 (firm 1,463 incl. India rice 299; government ration 96; households' direct 115) | 1,133 goods + 128 households' direct and services (D-163) |
| India settlement | 297 (= its India rice leg) | 178 (= its India rice leg; not over-credited) |
| Remittances / aid | 119 / 57 | 119 / 57 |
| External debt service | 22 | 23 |
| Foreign services (`svc0`) | 3.7 | in D-163 |
| Change in reserves | -48 | about +120 |

- **Finding: v3's cover denominator (`imports_total`, 1,375) leaves the settled India leg out** but counts households'
  direct and government imports. Following the brief, Rust's denominator now includes the settled rice; v3's definition
  would raise Rust's cover further.
- **The settlement is not over-credited.** `svc0` is 3.6 a month. The missing v3 outflow was households' direct
  imports (124.5 a month), now D-163, which took cover from +132% to +79%.
- **What remains is the engine's import shortfall:** non-India goods imports of about 1,083 against v3's 1,375 (-21% like
  for like), partly offset by exports -13%; Rust's home paddy also leaves it importing ~70 a month less rice. These
  are the calibrator's saturated machinery and consumer groups (section 6.3). Reaching +-40% needs about 80 a month less
  accumulation; no further cutover or overlay item stands for it without inventing a flow.

### 7.3 Other changes
- **Tests (user decisions):** month-1 GDP against raw v3 (-3.1%); cutover imports +-15% (1,271, -8.5%); rigid-peg stress:
  squeeze (month 107) and crisis (month 117) fire, all months finite and clean, and real GDP holds >= 75% of its opening for
  31 months past the squeeze against 21 under the flat cut.
- **India cross rate (D-164):** the old test measured unit counts, but the real failure was in the engine: imports did
  not move between regions at all. Fixed; the test now asserts on real-volume and non-rice shares.
- **Head office:** `hq_overhead_share` 0.025; lowest net cash +33.8 (was -24.6).
- **Gate A:** 1.57x, unemployment 9.7-14.2%, CPI <= 7.6%.

### 7.4 Choice for you
Cover: (a) merge with the cover band open as a 9B calibration item (the import groups); (b) measure cover on v3's own
definition and widen the band; or (c) hold until the import calibration closes the gap.

### 7.5 Merged
- **User decision (2026-12-03): option (a).** `wip/9a5-catalogue-audit` is merged into `exp/core-v3` with no conflicts;
  the merged tree is the one verified above (85 passed, 0 failed; pytest 13 passed; four of five parity bands green).
- **Carried into Subphase 9B:** shadow cover +79% (5.69 against 3.22 months). The 9B item is the import calibration:
  the machinery and consumer groups that sit at the 3.0 correction cap, non-India goods imports -21% like for like, and
  rice imports about 70 a month under v3's. Gate B (export lines 65%/53%) also stays open.
- `exp/core-v3` is green and ready for Subphase 9B.

