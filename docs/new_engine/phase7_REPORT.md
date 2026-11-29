# Milestone 7 report: macro calibration, the gates and mode 2 feedback

Branch `exp/core-v3`, on Milestone 6 (`eb1cb0dc`). Changes from the brief are logged in `rust/kerala_econ/DEVIATIONS.md`,
D-106 to D-113. **In one line: Gate A, year-1 CPI, the trade and poverty calibration and the mode 2 feedback are met;
Gate B, the rigid-peg crisis flag and GDP shadow parity are not.**

## 1. Gates

| # | Gate | Limit | Result | Met |
|---|---|---|---|---|
| 1 | Year-1 CPI drift, real 1961-12 cutover | within ±1.0% | +0.63% at month 12 (`test_cutover_trade_and_poverty_calibrated`; the Milestone 6 test passes too) | yes |
| 2 | Gate A, managed crawl, real GDP m180 / m1 | ≥ 1.40 | **2.02** (4.8% a year) | yes |
| 2 | Gate A unemployment (months 13-180) | in [5%, 16%] | 7.6% to 14.3% | yes |
| 2 | Gate A CPI yoy, every year | ≤ 12% | at most 7.7% | yes |
| 2 | Gate A ledger, HH-3 | ≤ 1e-9 | every month | yes |
| 3 | Gate B growth over Gate A | ≥ +2.0 pp a year, ≥ 1.90x | **+0.02 pp**, 2.02x | no |
| 3 | Gate B unemployment / CPI | ≥ 3% / ≤ 15% | 7.1% minimum / 6.5% maximum | yes |
| 4 | Rigid peg, falling plantation prices | `fx_cover_crisis` fires cleanly | strain without the flag (cover 4.1, CPI 26%); no NaN, no zero GDP | no |
| 5 | Shadow parity 1962-63 | GDP ±8%, CPI ±3%, imports ±15%, cover ±40%, poverty ±5 pts | GDP -27%, CPI -0.3%, imports -16%, cover +109%, poverty +5.2 pts | CPI only (exports -6%) |
| 6 | Core v3 safety | mode 0 bit identity; mode 2 handshake, resume, ration response | all pass | yes |

Gate A and the calibration test run in the normal suite; Gate B and the rigid peg are `#[ignore]`d diagnostics:
`cargo test --release -p econ-engine --test milestone7 -- --ignored --nocapture gate_`.

### Gate A: neutral policy, managed crawl

Milestone 6's scenario (TFP drift 1.5-2% a year, firms expecting 2% growth, public posts +2.2% a year, remittances +4%) on
`fx.regime` 1 with the cover term, automatic devaluation on.

| Month | Real GDP | CPI | CPI yoy | Unemp | Cover | FX rate | FX res | Invest |
|---|---|---|---|---|---|---|---|---|
| 1 | 4721 | 1.000 | 0.000 | 0.112 | 4.6 | 0.999 | 5176 | 722 |
| 36 | 5278 | 1.012 | 0.002 | 0.121 | 8.7 | 0.973 | 10577 | 1240 |
| 72 | 6102 | 1.023 | 0.006 | 0.099 | 9.6 | 0.920 | 13359 | 1686 |
| 108 | 7165 | 1.033 | 0.000 | 0.088 | 8.3 | 0.880 | 13048 | 1840 |
| 144 | 8397 | 1.122 | 0.051 | 0.078 | 10.7 | 0.855 | 19701 | 2075 |
| 180 | 9529 | 1.361 | 0.077 | 0.088 | 14.2 | 0.854 | 30037 | 2399 |

Growth is now above the 2.3-3.2% a year the brief expected. Reserves still build from year 11 (cover 14 by year 15), so a
mild structural surplus remains, met by slow appreciation.

### Gate B: Gate A plus the East-Asia package

| Month | Real GDP | CPI | CPI yoy | Unemp | Cover | FX rate | Invest | FDI |
|---|---|---|---|---|---|---|---|---|
| 1 | 4684 | 1.001 | 0.001 | 0.112 | 4.6 | 0.999 | 724 | 34.6 |
| 36 | 5425 | 1.031 | 0.014 | 0.104 | 10.7 | 0.969 | 1594 | 387.2 |
| 72 | 6250 | 1.107 | 0.021 | 0.079 | 12.5 | 0.918 | 2270 | 431.6 |
| 108 | 7320 | 1.201 | 0.038 | 0.073 | 11.8 | 0.873 | 2497 | 445.9 |
| 144 | 8420 | 1.429 | 0.061 | 0.078 | 13.3 | 0.862 | 2744 | 398.4 |
| 180 | 9477 | 1.647 | 0.047 | 0.090 | 14.7 | 0.828 | 3166 | 351.2 |

FDI is at the brief's scale (4.4% of GDP over years 3-15), and the Malaysian path's plant is built (garments 557 units a
month, gloves 598), but it stands **idle**: garments produce 20 a month. Demand-led makers plan to home sales, and the home
market for garments is already served by imports, so the export lines never start; the FDI money ends as reserves (cover
13-15) and a dearer rupee. Two fixes were tried and reverted (supply-led export lines; an export-order floor at opening
utilisation): both collapsed the economy in year 14. Gate B needs an export-order rule (makers of an export line plan to
contracts abroad at world prices, with their imported inputs priced and licensed): a design choice for you.

### Rigid peg stress

No crawl, no automatic devaluation, remittances flat, rubber -6% a year, tea and coffee -4%, coir, cashew and coconut oil -3%
(ASSUMPTION; harsher than the brief's falling rubber and tea, which alone never strained cover).

| Month | Real GDP | CPI | CPI yoy | Unemp | Cover | FX res |
|---|---|---|---|---|---|---|
| 1 | 4795 | 1.000 | 0.000 | 0.112 | 4.5 | 5187 |
| 36 | 5338 | 1.011 | 0.002 | 0.124 | 8.1 | 9643 |
| 72 | 6086 | 1.014 | 0.001 | 0.108 | 7.0 | 9612 |
| 108 | 6509 | 1.038 | 0.021 | 0.109 | 4.6 | 6672 |
| 144 | 6696 | 1.400 | 0.164 | 0.221 | 4.2 | 6802 |
| 180 | 6627 | 2.439 | 0.256 | 0.238 | 4.1 | 6934 |

The peg breaks the economy (inflation 16-26% from year 12, unemployment 22-24%, growth stops) but cover never falls under
the 2.5-month halt level: import licensing rations it first, which is the licence Raj's own outcome. Whether the halt
should fire on licence rationing as well as on cover is a choice for you.

## 2. What changed and why (cause chain)

1. **Trade drift** (D-106). Runtime imports fell 25-40% within a year of the month-1 calibration, and exports moved too.
   The calibrator now solves import and export groups against the engine's own months 3-8: imports 1,122 (v3's goods bill
   1,181), exports 1,067 (1,094). Sterilisation works as an exact asset swap but barely touched inflation.
2. **Years 2-4 inflation was a wage spiral, not money.** The labour force sized from wage bills is 3.9 million full-time
   equivalents against the Census's ~7.5 million workers, so the general pool reached its Lewis floor in year 2 and wages
   rose 18% a year. A larger underemployed reserve (D-107, ASSUMPTION) keeps CPI near 1% a year for a decade.
3. **Investment was a fifth of GDP at the cutover**, half of it houses, from ESTIMATE dwelling costs. Cut to Rs 600 / 4,000
   / 15,000 (ESTIMATE).
4. **The year 9-15 crunch** was a loop: freight fleets were built as highways (18 months, 28% sand) and sand quarrying needs
   freight. A fleet archetype ends it (D-107).
5. **Credit** (D-108): net-of-repayment ceiling, replacement exemption and syndication, built and on; with them loans grow
   about three times faster.
6. **GDP accounts** (D-110): public payroll and construction value added now count, but Rust's agriculture and plantations
   still produce about half v3's value added (volumes), so GDP parity stays out by 27%.

## 3. Shadow parity (mode 1, 1962-63, seed 1962)

| Series | v3 mean | Rust mean | Rust / v3 - 1 | Band | Met |
|---|---|---|---|---|---|
| GDP | 6444 | 4658 | -0.271 | ±8% | no |
| CPI (1961-12 = 1) | 1.006 | 1.003 | -0.003 | ±3% | yes |
| Unemployment | 0.099 | 0.141 | +0.436 | — | — |
| Cover | 3.22 | 6.64 | +1.088 | ±40% | no |
| Poverty | 0.485 | 0.537 | +5.2 pts | ±5 pts | no (1962: +2.4 pts) |
| Exports | 1194 | 1118 | -0.063 | — | — |
| Imports | 1375 | 1139 | -0.160 | ±15% | no |

Full table: `rust/kerala_econ/PARITY_SHADOW.md`. Rust imports now include construction's turnkey machinery. Unemployment
is higher by construction (the larger reserve, D-107). Cover is the definitional gap noted in Milestone 6 plus the
surplus.

## 4. Mode 2 feedback (Python)

v3's ration issue price reaches the Rust households (lever mirror); politics reads the Rust cells' living-standard change
and price level; government reads the Rust Treasury. `test_mode2_ration_hike_moves_labourers_more_than_business`: a 50%
rise from 1962-06 moves approval (months 7-18 mean) labourers -3.9 points, workers -3.3, business -0.03.

## 5. Tests

- Rust `cargo test --release --workspace`: **64 passed** (the 57 earlier unchanged; 7 new in `milestone7.rs`, Gate A among
  them); Gate B and the rigid peg ignored, with tracing aids in `milestone7_trace.rs`.
- Python `sim/tests/test_core_v3_econ_rs.py`: **12 passed** (the 11 earlier, mode 0 bit identity included; the ration test).
- The 30 x 60 ensemble: 0.31 s in Rust; from Python within 3 s because the boot calibration is memoised (boot about 2 s,
  was 0.5 s).

## 6. Open choices for you

1. Gate B: an export-order rule for opened export lines (section 1).
2. The rigid peg's halt: on cover only (now), or on licence rationing too.
3. The labour reserve, dwelling costs and fleet archetype (D-107) are assumptions and estimates that changed the economy's
   shape most; the GDP level gap needs the agricultural volumes of the catalogue checked against v3.
