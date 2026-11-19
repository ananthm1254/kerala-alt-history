# Pilot run 1959–1978: all engines, 20 years (second pass, after fixes)

Run 2026-11-19 from the approved end-1958 World, autonomous, seed 1959, one draw, **no probe guards**. Tool: `sim/tools/pilot_run.py`, table
`sim/tools/pilot_table.py`. Nothing here is canon. Every fix below starts in 1959-01, so the approved years 1952–58 replay unchanged.

The first pass (faults found, guards needed to get past 1965 and 1977) is archived in `first-pass/` with its report.

## Scenarios
- **off**: every new link at its default (K1, K3 F-links, C1, C2 in shadow).
- **live**: the proposed live dates: K1 land links and F1/F2/F3/F9 from 1960, F4/F5/F6/F8 and C1, C2 from 1961.
- Pilot-only: `government.stop_on_fork = False` (a critical fork is recorded and the model's choice stands).

Tables: `off_table.txt`, `live_table.txt`. Data: `off.json`, `live.json`.

## Survival
| | first pass | second pass |
|---|---|---|
| off | crashed in 1977 (production fixed point diverged, even with 300 sweeps) | all 20 years, no guards |
| live | crashed in 1965 (`OverflowError` in firms_agent), then `log(0)` in exchanges | all 20 years, no guards |

## Fixes made (each a logged assumption in `sim/ENGINES.md`, "Pilot fixes 1959-1978"; tests in `sim/tests/test_pilot_fixes.py`)
| Fault (first-pass rank) | Cause found | Fix |
|---|---|---|
| 1. Bank lending fell to zero by 1962–63 | (a) treasury notes were paid out and never came back as deposits: the note share of money rose every month | **A-BK-13**: households and firms hold their opening share of notes; a quarter of any gap is swapped back each month |
| | (b) the government placed unlimited paper on the banks | **A-DF5b**: banks take new paper only up to 45% of deposits (the rollover is always taken) |
| | (c) panic and capital factors were applied to gross lending power and then all the paper was subtracted, so the whole cut fell on loans | **A-BK-12e**: the factors scale the room left after paper |
| | (d) firms paid out every rupee of value added and ran into overdraft | **A-HH-2c**: firms retain a quarter of any shortfall against their opening money-to-output ratio |
| | (e) bad loans ÷ loans ran to 100 as loans fell | **A-FL-2b**: ratio capped at 1, F2 premium capped at 0.10 |
| 2. Modern/light manufacturing runaway | the light-manufacturing return index was nominal, so inflation read as profit; entry had no crowding | **A-FI-L5b** (real index from 1959) and **A-FI-L11** (crowding: return falls with units over the market's size) |
| 3. Reserves had no brake | the runaway's investment and imports drained them; the existing RBK policy (A-RB-2) could not cope with that | No new mechanism needed: with the runaway gone, the RBK tightened in 1964 and 1967 and devalued in 1968 and 1976, and cover stays positive |
| (new) Share index decayed 237 → 0.11 (live) | the index integrated a lasting gap between returns and the hurdle, so it compounded forever | **A-EX3b**: the index is anchored to a fair level and closes half the log distance a year |

## Second-pass results
| | off | live |
|---|---|---|
| Real growth | 4.8% (1959) easing to about 0–2% in the 1970s; −3.9% in 1974 | same shape; −2.1% in 1974, negative 1975–78 |
| Bank loans (Rs lakh) | 2,930 → 12,000 | 2,930 → 7,620 |
| Deposits (Rs lakh) | 10,600 → 67,000 | 10,500 → 109,000 |
| RBK cover (months) | 1.3–8.7, never negative | 1.1–17.9, never negative |
| Share index | 197 → 450 | 179 → 285 |
| Firms' hurdle | 0.12–0.25 | 0.17–0.31 |
| Unemployment (econ / labour) | 6–12% / 4.5% rising to 15% | 6–12% / 3.7% rising to 15% |
| Rice stock (months) | 2.5–3.2 to 1972, then 2.0 → 0.6 | same |
| Poverty | 46% → 60% | 46% → 60% |
| Food share (households) | 54% → 56% | 54% → 74% |
| Approval | 32% → 4.7% | 32% → 4.3% |
| Unrest | rises every year, 0.03 → 0.33 | same |
| Death rate | 16.0 → 13.5, flat from about 1972 | same |
| Power supply | 86.5 MW (1960), 161.5 MW from 1966, flat | same |

The critical fork `money.devaluation_1966` still fires in 1967 in both scenarios.

## Diagnosed, no fix needed
- **C1 food share (first-pass fault 7).** Not a C1 bug.
  - December snapshots overstate saving, because income is seasonal; annual averages are the right read.
  - Switching C1 on adds a step of about 3 points (the Alleppey baseline gives 56.7%, the old LES 54.4%).
  - After that the share follows real income per head, which falls in the 1970s because growth is below population growth (2% a year). That is fault 4 below, not C1.
- **Unemployment indicators (first-pass fault 8).** The labour engine's 0% was a knock-on of the light-manufacturing runaway. Both now read sensible levels: econ's rate is 6–12% and labour's 4–15%. They measure different things (econ: a rate on the labour force; labour: the engine's own count), so they need not match.

## Still open
### Mechanism faults that need a design (proposals for the user)
4. **Development stalls once the canon plans run out.** Power is flat at 161.5 MW from 1966 to 1978, and no engine starts new projects. This is the main reason real income per head falls in the 1970s, which in turn drives poverty, food share and approval.
5. **Mortality stalls at about 13.5 per 1,000 from 1972.** Probably the same cause: health capacity is only added by canon plans.
6. **Politics doesn't react.** Approval falls to about 4% and unrest rises every year with no visible response from government, elections or parties.

### Seen in the second pass, to look at next
- **Bank capital turns negative from 1970 (off) and 1975 (live)**: −2,690 and −4,580 Rs lakh by 1978. Deposits grow much faster than loans: the credit-deposit ratio falls to 18% (off) and 7% (live). Banks pay interest on deposits they cannot lend. Loan *demand* is the binding limit: loans are 3–4% of GDP. Real-world credit/GDP for Kerala is NEEDS-DATA.
- **Reserves and deposits pile up in the live run from 1975** (cover 18 months by 1978). This is in line with the standing reserve policy (build cover; an undervalued peg), but the domestic side has no outlet, which feeds the bank-capital problem.
- **Rice stocks run down from 1973**, to 0.6 months by 1976–78 in both runs. Food security in the oil-shock years needs a look alongside fault 4.
- **The live run is weaker than off throughout.** The F2 premium keeps the hurdle 3–7 points higher. Whether that premium is calibrated right should be settled before F2 goes live.

## Recommendation
- 1959–1968 is usable in both scenarios.
- Before simulating the 1970s, items 4–6 need designs. Item 4 (project origination) matters most, because it feeds 5 and the fall in income per head.
- Before C1 and the K3 links go live, look at the bank-capital and loan-demand items and the F2 premium.
