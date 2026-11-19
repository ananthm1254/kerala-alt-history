# Pilot run 1959–1978: all engines, 10 and 20 years

Run 2026-11-19 from the approved end-1958 World, autonomous, seed 1959, one draw. Tool: `sim/tools/pilot_run.py`, table
`sim/tools/pilot_table.py`. Nothing here is canon; no approved file or parameter was changed.

## Scenarios
- **off**: every new link at its default (K1, K3 F-links, C1, C2 in shadow).
- **live**: the proposed live dates: K1 land links and F1/F2/F3/F9 from 1960, F4/F5/F6/F8 and C1, C2 from 1961.

### Pilot-only settings
None of these are committed to any engine.
- **Critical forks.** `government.stop_on_fork = False`, as in gate_c and phasec_smoke. A critical fork is recorded and the model's choice stands; in a real year the fork goes to the user.
- **Probe guards, second pass (`PILOT_GUARDS=1`).**
  - The F2 credit premium is capped at 0.10.
  - The production fixed point is allowed 300 sweeps instead of 60.

  These were added to see past the first failures. They are not fixes.

## Survival
| | 10 years (to 1968) | 20 years (to 1978) |
|---|---|---|
| off | all 10 years complete | crashes in 1977: the production fixed point diverges, even with 300 sweeps |
| live, no guards | crashes in 1965: `OverflowError` in firms_agent (`exp` of the hurdle gap) | — |
| live, guards | all 10 years complete | all 20 years complete |

Speed: 10–20 s per simulated year.

The critical fork was `money.devaluation_1966`, at 1967-05 (off) and 1967-07 (live). Non-critical forks: PL-480 grain (1974), State Electricity Board (1976), Health Service Expansion (1976).

Full tables: `off_table.txt` and `live_table.txt`. Data: `off.json` and `live.json`, with indicators for every month and December snapshots.

## What holds up
- **Prices.**
  - The CPI rises 1.16 → 3.3 by 1975.
  - Inflation spikes in 1973–74: 27% and 22% a year.
  - That is the right shape for the oil shock.
- **Demography.**
  - Population grows about 2% a year, 21.9 m → 31.6 m by 1978.
  - The birth rate eases from 36 to 32.
- **Fiscal.**
  - Debt/GDP rises 8% → 26% by 1970, then steadies.
  - Revenue is 5–6% of GDP.
- **Inequality.** The Gini is steady at 0.30–0.31.
- **New engines.**
  - Abkari, C1, K1 and the parliament engine ran 20 years without an error.
  - Government passes acts and adopts policies every year.

## What breaks (ranked)
1. **Bank lending collapses to zero by 1962–63.**
   - Mechanism: in `money.py`, the A-BK-12 credit supply is `0.90 × deposits − treasury paper held`. The waterfall keeps placing government paper on the banks, about Rs 150 lakh a month, from 3,488 to 5,208 in 1959–61. Meanwhile ledger deposits fall from 9,800 to 6,900 lakh. Lending is the residual, so it reaches zero.
   - This happens in the base engine, whichever link is on (each link was bisected on its own; all collapse). A-BK-12c's own note already saw the squeeze at the five-year check.
   - In the live run, F2 turns bad loans ÷ loans (→ 0) into an infinite hurdle. Firms' investment stops, and `exp()` overflows in 1965. The exchange index then falls to zero, giving `log(0)` in `exchanges.py`.
   - Needed:
     - a capacity check on how much paper the banks take (this is F9's job; it did not prevent the collapse);
     - finding why deposits drain;
     - a bad-loan ratio that is well defined as loans → 0.
2. **Runaway in modern manufacturing.**
   - Its share of value added goes 2.4% (1960) → 13.6% (1970) → 33% (1975) → 62% (1976).
   - Off: investment posted jumps from about 1,600 to 22,856 lakh, nominal GDP rises 70% in 1976 ("real growth 75.7%"), and the fixed point diverges in 1977. Exports are sector value added × a share, so they balloon with it.
   - Live: the same climb, slower, to 20.8% by 1978.
   - Likely cause: capacity → output → investment → capacity, with no demand or price brake on a tradable sector. Not yet traced to a line.
3. **Reserves have no brake.**
   - RBK cover turns negative in 1972 (off), reaching −9.9 months in 1976, and −0.6 months in 1978 (live).
   - Nothing (devaluation, import squeeze, borrowing) responds automatically.
   - The two reserve figures also disagree: econ's `reserves` is +435 in live 1978 while RBK cover is negative.
4. **Development stalls once the canon plans run out.**
   - Power supply is flat at 161.5 MW from 1966 to 1978. Really, Kerala had about 1,000 MW by 1976, including Idukki (NEEDS-DATA: exact figure not checked here).
   - `dev_spent` is flat, and tea output is flat for 17 years.
   - No engine originates new projects.
5. **Mortality decline stalls.**
   - The death rate goes 16 → 13.5 by 1978 and stays there. Real Kerala's death rate fell much faster in the 1970s (NEEDS-DATA: SRS series to be read before quoting).
   - The health capacity indicators (`cap_beds` and others) should be checked for the same plateau.
6. **Politics doesn't react.**
   - Government approval falls 32% → 14% (off) and → 6% (live).
   - Unrest climbs every single year; it never falls.
   - Whether elections fired and changed anything is not checked in this pass. At 6% approval with no visible reaction, something is likely missing.
7. **C1 when live: the food share rises from 54% to 72%, and poverty rises 45% → 57%.**
   - The saving rate swings 3% → 29%.
   - The food share should fall with growth (Engel's law). It rises here, so either C1's real income per head is falling or its price indexation is off.
   - Must be resolved before C1 goes live in canon.
8. **Indicator inconsistencies.**
   - Labour's unemployment reads 0% in 1976–78 while econ's reads 13–15%.
   - The remittance share drifts down to 1%. No Gulf channel exists yet, which is expected but worth flagging for the 1970s.

## Recommendation
- Do not set the proposed live dates (K1/K3 1960, C1/C2 1961) until items 1 and 7 are fixed. Each fix should be a logged assumption with a test, then a re-pilot.
- Items 2, 3 and 5 are base-engine faults that also break the links-off run. They need fixing before any year past about 1972 is simulated.
- 1959–1968 off is usable for the year cycle as it stands, with the bank-credit collapse as the open exception.
