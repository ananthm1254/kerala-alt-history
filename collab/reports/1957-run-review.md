# 1957 steering run, first review (Claude, 2026-11-14)

Run `world-1957-01_1957-12-steer-s1957`: seed 1957, steering file `sim/steer/1957.yaml` (draft, **autonomous**, no user inputs:
the user asked to see how the year behaves). It starts from the approved 1956 World, with the T-0119 builds and T-0121 changes:
- phase 5 live;
- India's prices on, with the consumer link;
- gross household saving;
- vacancies and the Speaker rule;
- D17 and D18 part A in shadow.

Not done yet:
- kickoff ensemble;
- year research;
- proposal;
- pages.

`world check`: 0 errors, 1 warning (registry has no death dates). Digests are in `collab/scratch/1957-months/`.

## The year in numbers (1956 → 1957)
| | 1956 | 1957 |
|---|---:|---:|
| GDP, current, Rs crore | 563.6 | 600.9 |
| Real growth | 3.0% | **0.9%** |
| Real income per head | | **-1.9%** (population +2.9%) |
| Consumer index, Dec (1939 = 100) | 379 | 393 (+3.8%; India WPI +2.1%) |
| Poverty, 12-month mean (cells) | 49.8% | 50.3% |
| Unemployment, year mean | 4.4% | 4.7% |
| Rice harvest, t | 1,156,061 | 1,107,889 |
| Budget balance, accounts | -143 lakh | **-1,335 lakh (-2.2% of GDP)** |
| Household saving, gross (new, A-HH-S1) | | 3,722 lakh = 6.2% of GDP (financial 514) |
| RBK reserves, Dec | 5,730 | 6,489 lakh |
| Small bank failures / runs | 3 / - | **9 / 3** |

## Draws the user would normally decide (left as drawn: autonomous)
1. **Government fall** drawn for April (p = 0.025, approval 32%, majority 82 of 160). It is recorded as a proposal and not applied:
   Pattom's ministry stays in office all year.
2. **Two government defeats** in August, on the District Boards (Amendment) Bill (65–66) and the Police (Amendment) Bill (65–67).
   The choice of resigning, seeking a confidence vote or carrying on is pending; the run carries on.
3. **The Soviet covert funding of the CPK is exposed in May** (p = 0.037, about Rs 10.8 lakh a year). The digest keeps it (T-0115).
4. **Speaker:** P. T. Madhavi (KSC, Neyyattinkara) is drawn among 73 back-benchers when Itty Kurian leaves the chair (A-LG-D4).
5. A June no-confidence motion by A. K. Gopalan is lost 72–74. A December land clash at Walluvanad: 81 injured, 1 killed.

## Findings
- **Deficit.** The ME 1133 budget is in deficit by Rs 519 lakh (new heads include High Range colonisation grants, Development Fund
  recapitalisation, malaria control), and Rs 670 lakh of other transfers appear. Accept as the government's choice, but check the
  transfers against the budget heads before pages.
- **Growth below population.** Growth is 0.9% against population growth of 2.9% (birth rate 43.4 per 1,000, above real Kerala's
  high 30s; choices item 15).
- **Bank failures** tripled (9 small banks, 3 runs). Accept as plausible for 1950s Kerala's small banks, but watch the credit
  rationing found in T-0113.
- **Multiplier.** With India's prices on, phase 3's within-year multiplier is 0.69 (choices finding, open).
- **Cosmetic.**
  - The catalogue's long bill titles reach the digests ("Agricultural Workers Act: job preference, eight-hour day, …").
  - "The new House takes its seats" after a by-election.
  - Writers must use proper Act names.
- **Inert columns.** `inv_public_lakh` is flat at 19.2 lakh a month (public investment about 4%, the treasury's capital heads).
  The export duty is about zero (commodity prices are below the fund's trigger; the fund releases 90 lakh).

## Next, if the year is to become canon
Kickoff ensemble and year research, the proposal (with the four draws above as decisions), rerun non-autonomously, pages.

## Rerun r2 (T-0122, D16 phase 6C), 2026-11-14
Run 1 is archived as `sim/runs/_archive_world-1957-steer-s1957-r1`.

What changed in r2:
- Plantations follow physical tonnes.
- The High Range colony plots grow food: tapioca at a rate of 12,700 to 20,100 t a year through 1957, as 4,500 to 6,200 families farm.
- Their pepper and cardamom, and the land sales' spice acres, bear from 1958-59.

Effects:
- Real growth is 1.07% (r1: 0.93%) and GDP Rs 601.7 crore. Plantation tonnes are unchanged in 1957 (the lead's factor is 1 in its
  first year).
- The same draws: government fall, covert exposure, two August defeats.
- `world check`: 0 errors.

Five-year check (2 seeds, on against off; physical lead on vs off):

| | 1957 | 1958 | 1959 | 1960 |
|---|---:|---:|---:|---:|
| Real growth, on | 1.04% | 2.10% | 3.13% | 4.52% |
| Real growth, off | 0.90% | 2.40% | 3.25% | 4.40% |
| Reserves 1960, on / off | | | | Rs 7,031 / 7,288 lakh |

Plantation value no longer runs ahead of the trees.
