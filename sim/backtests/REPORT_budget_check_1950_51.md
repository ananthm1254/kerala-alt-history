# D5 section 10 budget check, 1950 and 1951 (T-0069b item 6, redone in T-0068b item 5; a report, not a bar)

The agent's rule applied to the previous year's approved heads, against the approved ME 1126 and ME 1127 heads. Step 1 is E1's own baseline (each head grows with the revenue forecast's growth to the power of its `spend_eps`); the envelope is 1.5% of GDP minus the baseline deficit; and the envelope is now a choice: a step of Rs 10 lakh is spent only while its gain in the head beats the value of saving the room (`budget.save_pressure`, A-GV24). New heads of the year are outside the choice set.

## ME 1126 (1950): envelope Rs 685.7 lakh, approved expenditure Rs 2538 lakh

| Head | previous | approved | agent | agent - approved |
|---|---:|---:|---:|---:|
| food department (handling loss) | 143.0 | 148.0 | 148.9 | 0.9 |
| foreign service, dues, Reserve Bank (8 missions) | 32.3 | 34.0 | 35.1 | 1.1 |
| general administration and police | 1,301.1 | 1,386.0 | 1,570.9 | 184.9 |
| institutions (health, research, KIRI) | 92.8 | 101.0 | 102.4 | 1.4 |
| interest | 5.8 | 14.0 | - | - |
| malaria control (new) | 15.0 | 16.0 | 16.3 | 0.3 |
| public works | 24.4 | 26.0 | 26.5 | 0.5 |
| schools and the university | 438.0 | 473.0 | 479.5 | 6.5 |
| smallpox and cholera drive (new) | - | 4.0 | - | - |
| tenancy tribunals and the labour office | 8.1 | 8.0 | 8.4 | 0.4 |
| the 1951 census (new) | - | 8.0 | - | - |
| the Asian Games team (new) | - | 2.0 | - | - |
| the Constituent Assembly | 6.0 | 6.0 | 6.5 | 0.5 |
| the Kerala Defence Force | 293.0 | 308.0 | 310.3 | 2.3 |
| the Korea medical team (new) | - | 2.0 | - | - |
| **Total of the heads the agent can change** | | 2,506.0 | 2,704.8 | +198.8 (+7.9%) |

## ME 1127 (1951): envelope Rs 851.9 lakh, approved expenditure Rs 2691 lakh

| Head | previous | approved | agent | agent - approved |
|---|---:|---:|---:|---:|
| food department (handling loss) | 148.0 | 154.0 | 151.6 | -2.4 |
| foreign service, dues, Reserve Bank (8 missions) | 34.0 | 37.0 | 35.7 | -1.3 |
| general administration and police | 1,386.0 | 1,474.0 | 1,656.8 | 182.8 |
| institutions (health, research, KIRI) | 101.0 | 109.0 | 106.9 | -2.1 |
| interest | 14.0 | 17.0 | - | - |
| malaria control (new) | 16.0 | 17.0 | 16.8 | -0.2 |
| public works | 26.0 | 28.0 | 27.3 | -0.7 |
| schools and the university | 473.0 | 509.0 | 498.5 | -10.5 |
| smallpox and cholera drive (new) | 4.0 | 4.0 | 4.2 | 0.2 |
| tenancy tribunals and the labour office | 8.0 | 9.0 | 8.2 | -0.8 |
| the Constituent Assembly | 6.0 | 7.0 | 6.3 | -0.7 |
| the Kerala Defence Force | 308.0 | 324.0 | 318.5 | -5.5 |
| the Korea medical team (new) | 2.0 | 2.0 | 2.1 | 0.1 |
| **Total of the heads the agent can change** | | 2,674.0 | 2,832.7 | +158.7 (+5.9%) |

T-0076 item 4 (A-GV30, A-GV24): E1's elasticities are scaled by `budget.baseline_eps_scale` (0.61, the least-squares fit; run this module with `fit`) and `budget.save_pressure` is 4.0. Before, the heads were +17.2% (1950) and +15.0% (1951) over canon in total (scale 1.0, save pressure 2.0). The check re-makes the budgets; it changes no approved number.
