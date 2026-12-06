# Builds and fixes before the 1964 year

The fixes and builds found while running 1963 go in this list, for the build session (skill year-builds) before the 1964 year starts.
Items carried from the 1963 builds (deferred by the user, 2026-12-07) come first.

## A. Must be done before the 1964 run
| Item | What | Why it matters | Source |
|---|---|---|---|
| A1 | Local-body finance as a Rust sub-treasury (design first; the design is with Gemini) | local bodies' revenue and spending | 1963 builds A2 (carried from 1962) |
| A2 | Reserves pile to 12-14 months of imports on the export road; nominal import share 16-18%; the export book does not raise growth (Neon's review of the 1963 build) | the balance of payments on any growth road | 1963 builds A19 |
| A3 | The Asian export recipes become export-book rows | export lines on the growth road | 1963 builds A21 |
| A4 | The growth analysis's open points: the wage-cost squeeze on export margins, small firms' lending gates, the absorption rule | the growth road | 1963 builds A22, `collab/core-v3/GROWTH-STRUCTURE-VS-ASIA.md` section 7 |
| A5 | The growth goal's open points: import absorption (M2), primary capital in use (K_eff), construction capacity (Neon answer 3 section 5: trade ICOR 0.85, build 4 months, mobilisation advance, mutual guarantee, mason flow, construction utilisation 1.35), the 1972 wage spiral | the growth road after 1965 | 1963 builds A23 |
| A6 | Neon answer 5, part 2: the anti-overheating package (Bank Rate and credit-ceiling rule, wage-productivity pact, managed appreciation; `collab/core-v3/gemini/raw/neon-answers-5.md` section 2) | inflation late in a boom (1969-72 on the fast road) | Neon answer 5 |
| A7 | The Food Security Corporation as a company, its later functions: buying and holding the rice and card goods as its own stock and working capital, its depot network by taluk, the shops' commission, procurement levies | the ration's real side | user 2026-12-07 ("we can expand on its functionalities in a later builds") |
| A8 | Neon answer 5, part 1: the household saving channel instead of the payout squeeze (`hh.save_ext_on`: saving responds to the real deposit rate, eta_r 2.5, and branches, eta_B 0.25; Provident Fund crowd-out 0.35; habit stock 0.04 a month, gamma 0.45; deposit insurance `bank.di_coverage` 0.85 and the portfolio shift from gold and chitty `bank.port.lambda` 0.06; development-bank routing `credit.dfi.pf_share` 0.35, `slr_slice` 0.08; `fx.absorb_on`). Deferred from 1963 (2026-12-07): the fast road's package starts 1964-01, so the 1963 June halt can still choose the payout cut | household saving, deposits, credit to industry | `collab/core-v3/gemini/raw/neon-answers-5.md` part 1 |
| A9 | Check: the profit share after interest and the household consumption share fall through 1963-72 (corporation tax 1.0% to 0.7% of GDP, the residual heads' base 0.79 to 0.63); is it the loan book's interest or a fault? | revenue, profits | 1963 builds A7 (D-256) |
| A10 | D-251 bank output (`bank.fisim_on`) charges the service to the banks' capital (`charge_fisim`: equity and profit fall), which binds the capital ceiling now that every route keeps to the credit ceiling (D-255): on from 1963-01 the baseline fell from 5.2% to 4.6% a year 1963-72, fishing 8.7% to 1.6%, unemployment 6.8% to 9.7%. Pay it from the interest margin (it is a measure of output already earned), then switch it on | services output, bank capital | 1963 builds close-out (2026-12-07) |
| A11 | **Poverty's calculation (user 2026-12-06: "we may need to check the poverty figure calculation data")**: check the Rust cells' deprivation measure against its data (the poverty line, the cells' consumption, prices by division, the lean season: 39% in December, 47% in June 1963), and why package (a) ends 1972 at 41% poverty with 7.6% unemployment and income per head +31% (38% with the mortality reset off). **Findings (2026-12-06 probe):** the measure is the month's household spending per person against a line of Rs 9.27 a head at 1961 prices (towns 1.06, cities 1.12), moved by a rice-and-firewood price index, scaled by `pov_zeta` fitted to v3's own 1962-63 mean (48.5%, not real data); a fixed lognormal spread by class. Under package (a) real household spending per head rises only 7% 1963-72 (size 1: 11%) while output per head rises 31%: growth goes to investment, the Provident Fund (Rs 71,184 lakh by 1972, not counted as household means) and reserves. To do: anchor the level to a real 1960s Kerala estimate (NSS-based), use a 12-month or seasonally adjusted spending, per adult equivalent as the standard-of-living measure, and check why household spending lags output (consumption share; PF crowd-out of spending vs saving, 1964 A8). **Route (user 2026-12-06: "We can add a new gemini design for poverty level data calculation in 1964 build"):** a Gemini design (Neon, with Hydrogen data on real 1960s Kerala poverty) before the build | every page's poverty figure | 1963 proposal |
| A12 | Sales tax: trace the two undecided rises in the approved 1962 lever table (6% from 1962-12, 7.5% from 1963-04: in no parameter file or Act), and make the catalogue's transplant tax Acts relative to the law in force (the General Sales Tax Act transplant assumed a 2% base) | revenue; the agent's menu | 1963 proposal G2 |
| A13 | Mortality: life expectancy about 5 years low against the Census actuary's 1961-70 (60.6 m, 61.2 f) and women's below men's; the 1969-70 bump on the plain path; the 1961-70 death-rate source conflict (10.4 for the decade or for 1968 rural: recalibrate V3-386 if the latter) | vitals on every page | V3-386, `research/real-mortality-peers-1955-1971.md` |
| A14 | Bank loans +35% in 1963 against the ceiling's intended +27% (D-255) | credit | 1963 proposal G3 |
| A15 | `test_r4_unemployment_band_1962_71` fails since the 1963 builds close-out (the lever-direction check on the 9A licence path in 1969) | suite health | 1963 proposal G5 |
| A16b | A steer `forbid` reaches only the agent's menu, not a bill already before the House: the transplant General Sales Tax bill (pending from 1962) passed as Act 2 of 1963 and cut the rate to 3% for March against C1 (b). Add a steer route to withdraw or block a pending bill | approved answers that do not take | 1963 June halt |

## B. Halt machinery

## C. Smaller

## D. Method
- **D1. Division restructuring study** (user, 2026-12-06; carried from the 1963 file, for a future year). See `collab/BUILDS-BEFORE-1963.md` D1.

## Status
| Item | Status |
|---|---|
