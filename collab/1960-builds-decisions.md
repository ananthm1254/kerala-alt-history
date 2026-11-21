# 1960 builds: the decisions for the user's review (2026-11-21)

The build session (skill year-builds) took these decisions without asking, on the user's instruction ("take autonomous decisions and
finally I will review the decisions after the build and the testing"). Each one is a dated lever or a written choice, so each can be
reversed by changing a value, with no rebuild. Item status and commits: `collab/BUILDS-BEFORE-1960.md`, Status section.

## 1. Choices that change 1960 if left as they are
| # | Decision | Lever (value) | What it does | Alternative |
|---|---|---|---|---|
| 1 | **The 1959 ration cuts act from January 1960** as Rs 2 a maund below the January cost-recovery price (A2) | `food.ration.offset_anchor` 20.32 from 1960-01 | The price paid drops; ration sales fall from about Rs 435 to 386 lakh a month and the ration subsidy is about Rs 49 lakh a month higher (Dec 1960: 97 against 48). Over 1960-61 the RBK reserves end about Rs 733 lakh lower (5,076 against 5,809 lakh) | anchor 0 (the bare repricing: the cuts stay paper, as in 1959) |
| 2 | **The food department's handling head leaves the works money** in the Annual Plan (A6) | `fiscal.plan.food_head_in_works` 0 from 1960-07 | Plan revenue money for works goes to public works alone | keep 1 |
| 3 | **The July budget's revenue includes the year's tax measures** (A7) | `fiscal.budget.measures_in_revenue` 1 from 1960-07 | The speech's deficit is after the measures | keep 0 and quote both |
| 4 | **Money bills:** a lost division on a Finance or Appropriation Bill is retaken once with members recalled, then a defeat; marks reach money bills (A7) | `parliament.money_bill_fix` 1 from 1960-01 | Ends the 1959 "passed ... lost 56-63" records; a defeated Finance Bill is now possible | none sensible |
| 5 | **Politics feels the ration price people pay**, not the lever (C7) | `adapter.politics.ration_effective` 1 from 1960-01 | The J1 boom gap reads last month's price paid | 0 |
| 6 | **Local elections (Act 12 of 1959, D44):** ward size 2,200 people (8-15 members; D44's 1,900 gave a mean of 9.6, above the 8-9.5 band), SC/ST wards by population share with no 5% threshold, one women's ward, women win 2% of general wards, polling on the 15th, the count in 3 daily rounds by division, the campaign stop 3 months before (August 1960), party effort within plus or minus 0.5 log-share | `localgov.*` from 1960-01 | 1960 test run: 1,366 panchayats, mean 9.2 wards, 965 SC/ST and 1,366 women's wards; SC/ST members 15.3% (twice the reserved 7.7%), 1,583 women; councils KSC 1,018, CPK 207, TTNC 76, ML 65 | each value is a lever |
| 7 | **Municipal polls undated** (Act 12: only panchayats in 1960) | `localgov.election.towns_year` 9999 | Towns do not poll until you date it | a year |
| 8 | **The 10% land-revenue grant** is dated 1 April 1961 but paid only from a 1961 build | `localgov.grant.land_revenue_share` 0.1 from 1961-04 | Moves no money in 1960 (BUILDS-BEFORE-1961 A1). Real comparators were far larger (about three quarters of basic tax in Kerala 1960) | a higher share is a canon change |

## 2. The taxation engine (A1, design D43): shadow only
The engine runs from 1960-01 but moves nothing until you date `tax.links.budget` (and `households`, `prices`, `politics`); all four are 9999.
- **Recommended at the 1960 proposal:** budget from 1960-07 (the June budget halt); the other three after a year of shadow.
- **Defaults where the research found nothing (weak):** the AIT principal schedule (the Indian Finance Act 1958 slab shape), PIT top rate
  25% and company rate 30% without super-tax, a sales-tax cascade of 1.25, company shares of estates 0.6 and of business income 0.15,
  foodgrains exempt from sales tax (the real 1957-61 practice; canon is silent).
- **One owner:** econ keeps each head's level and growth; the engine owns only the effect of a schedule change.
- **Calibration to check before go-live (BUILDS-BEFORE-1961 C6):** compliance sales 0.70, AIT 0.39, plantation 1.47, PIT+CIT 4.40 (the
  modelled base is small against the income-and-sales head), land capped at 1.0 (Rs 108 lakh modelled against a 747 lakh land-revenue head).
- **Research conflicts kept as logged assumptions:** AIT yield 218 against 180.6 lakh between sources; the surcharge 32 against 22.9; the
  real Travancore-Cochin AIT Act of 1950 was found, but not its principal schedule.

## 3. For the 1960 proposal
- **The Soviet credit (A9):** move it (Rs 248 lakh) into the new steer `credits` form, drawn in each July Plan at its own rate, and set
  `fiscal.plan.credit_share` back to 0.20 from 1960-07; or keep the interim 0.23.
- **New halt forms ready:** `declined` (B1), `forbid` and `bias` (B2), pinned bills with effects including routine ones (B3, B4), the
  local campaign answer (A3), `world lookahead` for cards (B6), the budget and Plan bands in `world propose` (B7).

## 4. Deferred
- C1 bank resolution, C2 one owner for unemployment and poverty, C4 office-holders' death dates: to 1961.
- **C3, a design question for you:** seeds vary only politics, because the economy's draws come from the real monsoon record and a
  deterministic econ. Make weather and prices stochastic, or accept identical economic bands.
- C6 senate duplicate seats: to 1962.

**Approved 2026-11-21 (user: "all as built").** The open items in sections 2 and 3 (the tax links' dates, the Soviet credit) go to the 1960
proposal; C3 stays deferred.
