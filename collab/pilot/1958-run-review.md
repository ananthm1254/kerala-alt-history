# 1958 steering run: review (phase 4), run world-1958-01_1958-12-steer-s1958

Run: seed 1958, steer/1958.yaml. The June budget stop is accepted (G1 a). **The August Planning Board stop is passed PROVISIONALLY, for the review only**
(`accepted: "PROVISIONAL..."` in the steer): the engine's own Second Plan ran. The Plan is sized in the user's session (G2) and the run is redone with it.
Archives: r1 (halted June), r2 (halted August), r3 (the first full run, with the broken pins).

## Checked against the task list
| Item | Result |
|---|---|
| January Education appointment | K. O. Vasudevan Unnithan (KSC, Thalassery) by the appointment rule, 1 Jan, after A. J. John's death. Registry offices.yaml already closes John's term (1957-10-01). OK |
| Vaikom by-election | 1 Feb: N. Radhakrishnan Kartha (KSC) wins, 45.0%, turnout 75.6%, margin 166. OK |
| Vallathol | dies March (digest 1 March; the real date is 13 March: pages use the real date) OK |
| Foreign Investment Act pinned by March | **FAULT in r3** (passed only in July, 79-74). Fixed (A-LG-P3). Rerun: passes the Assembly 5 Feb, Senate 13 Feb, Act 18 Feb |
| Teachers (Service Code) Bill July-August | rerun: passed in the budget session (session ended 4 Aug), assent 12 Aug (Act 13). OK |
| Panchayats (Amendment) Bill Nov-Dec | **FAULT in r3** (introduced 4 Nov, pending at year end: winter session sat 4-18 Nov, pin said December). Fixed. Rerun: passes 5 Nov, Senate 12 Nov, assent 17 Nov |
| Ceylon relief menu (June) | drawn 0.267: "gift accepted and Colombo agrees to talks" (p 0.55); fact in effects.facts. OK |
| RBK reserves at January | replay oo R = 67.3986 crore = Dec 1957 ledger 6,739.86 lakh. OK. link 1.0380 = Dec 1957 yoy |
| Consumer prices | Dec yoy 3.3% (band 3.2-3.3). A hump in June-September (394 -> 403 -> 417 -> 419.6 -> 406): see F4 |
| July budget | revenue 3,497, expenditure 4,093, deficit Rs 596 lakh (kickoff 595) OK |
| Bands against proposal A | GDP 629.3 (626-629), growth 1.97% (1.7-2.2), pop 21.455, unemployment 5.09 (5.0-5.2), poverty 52.0 (52.0-52.3), cover 6.88 (6.8-7.1), approval 31.7 (30.6-32.5), power 86.5, rice imports 395,574 (395,575), stock 2.82. Nothing moved out of band |

## Findings and triage
| # | Finding | Triage |
|---|---|---|
| F1 | Foreign Investment Act pin never reached (spring session sat 4-25 Feb, pin March) | **Method fault, fixed**: A-LG-P3 (`Legislature._pin_reached`), test `test_a_pin_is_released_when_the_pinned_months_session_sat_before_it` |
| F2 | Panchayats pin never reached (winter session in November, pin December) | same fix |
| F3 | Government defeats on ordinary bills with `PROPOSAL (government_defeat)`: rerun two (7 Feb 64-70, 21 Feb 76-76 on the Speaker's casting vote); no halt (proposals only, as in 1956/57) | **Canon decision for the user** in the batch: carry on (precedent 1956, 1957). Repeated ties show a bare majority (82/160) with KSC rebels |
| F4 | Price hump June-September: CPI +2.3% in June, +3.5% in July, peak 419.6 in September, back to 406 by December (yoy 7.5% at the peak). It is identical in every kickoff seed, so it is deterministic: it follows the India WPI driver (439 in June to 458 in September) through money.price_month; 1956-57 were smooth | **Accept, flag for the batch**: a real-driver series; the December rate is in band. Not a T-0128 effect (the kickoff, run before the builds, has the same values). The WPI series source was not re-read here. If the user wants a smoother path, the WPI driver data is the place |
| F5 | `world check` rule office-dead is skipped ("registry has no death dates"): the rule reads `death_date` keys that offices.yaml does not carry | **Open (tool)**: the mechanical review covers the dead (0 names). Not blocking |
| F6 | Vizhinjam study events read "construction is finished" and "opens" (a feasibility study carried by the project engine's generic text) | **Month-pages brief**: write it as the study; the report in December |
| F7 | Budget-balance gap (-2.3% against -0.97%) not split into definition and substance; in-year inflation uses the previous December's rate | **Open (T-0128)**, unchanged |
| F8 | Land Reforms and Delimitation Commissions are recorded proposals only (no engine effect) | **Month-pages brief**: pages narrate them (Land Reforms Commission in the spring session, Delimitation Commission March, report December 1959) |
| F9 | Annual-looking columns stepping in January (fp_clinics 20 -> 60, fp_acceptors 5,000 -> 55,000, windfall duty, fund transfer), bank failures above the band (bank_failures 2 in February with a run) | **Accept**: annual series and a small-bank draw |
| F11 | A. J. John's registry link: in the World his `holds office:minister-education` link ends 1958-01 (not 1957-10), so it is closed; Unnithan's opens 1958-01 | Accept (end month one late, no effect) |
| F12 | The Foreign Investment Act is titled in the engine by its catalogue label ("The Foreign Investment Act 1957: foreign equity to 49%, ... Act 1958") in events and links; the 1957 pages call it the Foreign Investment Bill, 1957 | **Month-pages brief**: fixed point, name it "Foreign Investment Act" (assent 18 Feb 1958, Act 5 of 1958 order may vary) |
| F13 | Ration subsidy falls Dec 14.4 -> Jan 0.19 and is 0 in Oct-Dec; 1957 has the same seasonal path (0.2 in Jan, 14.4 in Dec) | Accept (seasonal series, the same as 1957) |
| F10 | Draws move with the fix: the rerun's sitting draws differ (Acts 29 against 23 in r3; two no-confidence motions drawn and lost 67-79 and 74-78) | Accept: a different stream, same bands |

## Open for the user (batch / working sessions)
1. G2: the Second Plan (August): the run must be redone with the user's decisions; this run is provisional.
2. F3: the February defeats (ministry carries on, as recommended).
3. F4: whether the price hump is acceptable.

## Decision (user, 2026-11-15)
F3: the two February 1958 bill defeats (Entertainment Tax (Amendment) 64-70, 7 Feb; Electricity Supply (Second Amendment) 76-76 on the casting vote, 21 Feb): **the ministry carries on** (answer "Carry on"). To be logged in state/decisions.md at the batch; no rerun needed for this.

## Decision (user, 2026-11-15): F4
The June-September price hump is **accepted** (India WPI driver series). Log in state/decisions.md at the batch.

## Rerun on the user's Second Plan (r5, 2026-11-15, Opus session)
- **G2 decided** in the Planning Board working session (collab/pilot/1958-planning-board-session.md): the big push, Rs 19,200 lakh (core 15,700, reserve 3,500), the four coastal centres, the rest as the Board recommended.
- **Build T-0132 (A-J3j):** steer `plans`; the engine adopts the plan in December 1958. The provisional run was archived as `_archive_world-1958-steer-s1958-r4`, and the run was redone with the same seed.
- **Result:**
  - indicators.csv is identical to r4 in all twelve months;
  - months.json is identical through November;
  - December adds one event: the Plan Frame to the cabinet (ev-1958-12-government-0001, Rs 19,200 lakh: industry 6,624, social 6,336, works 6,240) and the politics engine's response to it, with no change in approval;
  - the government state holds `plan: second` (shares 0.33 / 0.345 / 0.325, review 1961; the First Plan in `previous`, fulfilment 0.72);
  - check.md and review.md are the same as r4's (0 errors; office-dead skipped, F5).

  This is as expected: the Plan's shares first act in the July 1959 budget.
- **Every row above stands** (bands, pins, by-election, appointment, the dead).
- **New for the pages (month-pages brief):**
  - December 1958: the Plan Frame and its heads come from the session file;
  - the Vizhinjam verdict ("feasible at high cost") goes to the Plan's Rs 50 lakh engineering provision;
  - the Board's review of the First Plan (session file, item 1) is narrated in August-September, when the Board meets.
- **Open for the 1959 cycle:** the Plan's project list, the reserve's triggers, the budget-head pins (teacher and bed targets), plan spending against outlay (A8). Also the F3/F4/G1 decisions, now logged in state/decisions.md with G2, so they must not be logged again at the batch.
- **Review clean.**
