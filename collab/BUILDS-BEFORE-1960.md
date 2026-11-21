# Builds and fixes before the 1960 year

The user asked for this on 2026-11-20: the fixes and builds found while running 1959 (the halt pilot) go in one list, to be picked up in a
build session **before the 1960 year starts**.
- The detail and history of each item: `collab/pilot/1959-builds-queue.md` (Q-numbers) and `collab/pilot/1959-run-review.md` (R-numbers).
- The method: `collab/pilot/1959-halt-format.md`.
- A build session works down this file. For each item it marks the status here and in the queue, logs any assumption in `sim/ENGINES.md`,
  adds a test, and runs the full suite once at the end.

## A. Must be done before the 1960 run
| Item | What | Why it matters in 1960 | Source |
|---|---|---|---|
| A1 | **Taxation engine** (user, halt 2): taxes as schedules with bands, thresholds, exemptions and who pays; feeding households, firms, prices, the budget and politics; set by the government at the budget and tax-bill halts | the agricultural income tax on plantations and holdings over 15 acres is uniform today; canon has had paper amendments of a tax the engine never levied (A-PA-TX2) | Q9 |
| A2 | **Ration lever:** a ration price cut or rise acts as an offset to the January repricing (A-RT9b) from its month; the 1959 cuts (Rs 2 a maund) take effect from January 1960 | every ration price step since 1956 has been paper; the 1959 canon says the cuts start in January 1960 | Q15, R1 |
| A3 | **Election campaign stop and counting rounds,** with seat tables saved in the run | the first local elections, November 1960 (campaign from about August) | Q2 |
| A4 | **Local-government law with effects** (`B-local-government`): the Election Commissioner, single-member wards, SC/ST seats and a women's seat, the 10% land-revenue grant from April 1961 | the Panchayats and Municipalities (Amendment) Acts 1959 (Acts 12 and 8) govern the 1960 polls | Q12 |
| A5 | **Industry recapitalisation as a dated lever** | Kayamkulam unit 1 and the export mill stalled for want of it; the user chose Rs 350 lakh | Q11, R10 |
| A6 | **The Plan's sector heads:** take the food department's handling head out of works, or rename it as food storage | Rs 213.5 lakh of 1959-60 Plan money landed there, booked to 1960 | Q16, R4 |
| A7 | **The budget speech's revenue includes the year's tax measures;** the Finance Bill's division text; marks reach finance bills | the 1960 budget halt needs a true draft deficit | Q14, R2, R5, R6 |
| A8 | **Rice import policy as a lever** | stocks fell to 1.5 months in November 1959 with no steerable answer | Q13 |
| A9 | **A signed foreign credit moves money** (the Soviet credit for Kayamkulam unit 2, Rs 248 lakh); for now it runs through the Plan's credit share (0.23) | unit 2 starts in 1960 | Q3 |

## B. Halt machinery (the next year's halts depend on them)
| Item | What | Source |
|---|---|---|
| B1 | A `declined` answer in the steering file for drawn party foundings, splits and other major draws | Q10 |
| B2 | Apply the steer's `forbid` and `bias` directives (validated but read by nothing) | Q5 |
| B3 | Pinned bills that carry D28 effects (set_param, switch, institution, programme), applied on assent | Q8 |
| B4 | Routine bills under the act-effects contract: titles with a lever get one, the rest stay paper and are labelled so on the order paper | Q6 |
| B5 | A functional test that a budget pin reaches the July budget | Q4 |
| B6 | A look-ahead command: a scratch copy of a halted run carried to a later month (junctioned runs folder, as at halt 4) for the halt card's draft budget and order paper | halt 4 |
| B7 | `world propose` and the halt cards show the budget, the Annual Plan, the financing mix and the links in force | lesson list |

## C. Smaller and later
| Item | What | Source |
|---|---|---|
| C1 | Bank resolution (`B-bank-resolution`) | Q7 |
| C2 | One owner each for unemployment and poverty (labour 4.8% against econ 8.0%; cells 50.1% against econ 46.2%) | R8 |
| C3 | Seed variation does not reach the economy (identical bands) | proposal G1 |
| C4 | Registry death dates, so the office-dead check runs | R12 |
| C5 | Project text: a stalled project is not "finished" the next month without a resumption event | R9 |
| C6 | **Senate duplicate seats:** at the 1959 half-renewal four people (A. Chathan, O. G. Kunjan, M. George Pothen, A. V. Usman Haji) took a 1959-65 seat while still holding a 1956-62 one (same person id). Bar a sitting senator from the renewal draw; settle the four in canon (the pages name no senator) | approval 1959 |
| C7 | **Politics reads the ration lever, not the price people pay:** `politics.py` (J1 boom gap) reads `food.ration.issue_price`, so it never felt the January repricing (A-RT9b) and felt the paper cuts of 1952-59. Read `agriculture.ration` `issue_price` instead, behind a dated switch | build A2 (2026-11-21) |

## D. Method and housekeeping (user, 2026-11-20)
- **D1 (done 2026-11-21).** Rewrite the year-cycle skills from the 1959 method: `simulate` and year-research, year-proposal, run-review, month-pages,
  year-annual, year-approve. Fold in `collab/pilot/1959-halt-format.md` (the halts, halt cards with data-led bills and their contents, no
  builds in the year session, look-aheads, checking the law in force) and its lessons list. Add a **build skill** that works this file.
  Retire the old versions to an archive folder.
- **D2. Merge this branch into `main`.** `claude/brave-rubin-22qp6n` is 150 commits ahead and 0 behind, so it fast-forwards. Before
  merging, the user's own uncommitted edits in the main checkout stay untouched. The set-aside branches `adv/1959-spending` and
  `adv/1959-kickoff` are left as they are (the useful parts were ported, T-0145).
- **D3.** Bill and Act papers (skill bill-paper) for the five 1959 Acts with settled contents, once the enacting formula is approved.

## Status (build session, 2026-11-21; skill year-builds)
| Item | Status |
|---|---|
| A2 | **done**: `food.ration.offset_anchor` (20.32 from 1960-01): the issue price = January repricing + (lever - anchor), so the 1959 cuts act as -Rs 2 a maund from January 1960. A-RT9c; test `test_builds_1960.py::test_a2_ration_cut_acts_as_offset_to_repricing`. Fiscal effect: a ration subsidy of about Rs 48 lakh a month in 1960 (1959: a margin of about +24) |
| A5 | **done**: levers `fiscal.recap.below_lakh` (50), `amount_lakh` (100) and `forced_lakh` (0; a budget's own recapitalisation in its month, whatever the account's level) in `public_finance.yaml`. A-GV21b; test `test_builds_1960.py::test_a5_forced_recap_reaches_the_industry_account` |
| B5 | **done**: `test_builds_1960.py::test_b5_budget_pin_reaches_the_july_budget` (a pin of +75 on public works in 1960-07 moves the published budget head by 75) |
| A6 | **done**: lever `fiscal.plan.food_head_in_works` (1; 0 from 1960-07, Claude's choice for review): the Annual Plan's revenue money in works goes to public works alone; the head still counts in the Plan's shares. A-PF-P3b; test `test_a6_plan_revenue_money_skips_the_food_handling_head` |
| A8 | **done**: levers `food.imports.floor_months` (1.5: the stock imports defend) and `food.imports.cap_mult` (1.0) in `tax_labour_food.yaml`. A-AG6b; test `test_a8_import_floor_lever_raises_the_rice_stock` (floor 3 from March: November 1960 above 2.9 months, against 1.5) |
| A9 | **done**: steer form `credits` (`{id, donor, signed, amount_lakh, draw_from, draw_years, rate, term_years}`): recorded in the government's state, drawn amount / draw_years in each July Annual Plan from draw_from on top of the credit share, at its own rate; releases the Plan reserve as credits do. A-PF-P6b; test `test_a9_signed_credit_draws_through_the_annual_plan`. **For the 1960 proposal:** move the Soviet credit (Rs 248 lakh) here and set `fiscal.plan.credit_share` back to 0.20 from 1960-07, or keep the interim 0.23 |
| B1 | **done**: steer form `declined` (`{id, kind, label, party}`; kinds party_found, party_split, western_quota, soviet_offer): the draw is recorded as declined, not applied, no halt. `steer.declined()`; test `test_b1_declined_draw_is_neither_applied_nor_halted` |
| B2 | **done**: the government agent reads the steer's `forbid` (entry id or prefix ending '.', until `until`) in `_available` and `bias` (logit x temperature on the score) in `_score`; the politics engine's own draws are not covered (they have `declined`, B1). Test `test_b2_forbid_and_bias_directives_reach_the_agent` |
| A7 | **done**: (1) the July budget's revenue includes the year's tax measures from 1960-07 (`fiscal.budget.measures_in_revenue`; A-GV34; test `test_a7_budget_revenue_includes_the_years_tax_measures`); (2) a money bill's lost third-reading division is retaken once with members recalled, then a defeat, never "passed ... lost"; (3) marks reach the Finance and Appropriation Bills (clauses, third); both from 1960-01 (`parliament.money_bill_fix`; A-LG-M9; tests `test_a7_money_bill_lost_division_is_a_defeat_not_a_pass`, `test_a7_1960_finance_bill_record_is_consistent`) |
| B3 | **done** (no new code): the route was already built with D28 (`legislature._pinned_acts` posts a pinned bill's `effects` or `catalogue` as `act_passed` on assent; the acts engine applies them from commencement). Proven by `test_b3_pinned_bill_effects_act_from_assent` (a 1960 pinned bill sets `fiscal.recap.below_lakh` from its assent). The A7 money-bill fix also covers the supplementary Appropriation Bill (found by the same test run: 'passed ... lost 56-63', November 1960) |
| A1 | **done** (commit 90c9053c; design D43): engine `tax` (`world/engines/tax.py`, kit `kits/taxsched.py`): PIT, CIT, AIT (with Act 2 of 1959's next-higher-slab uplift over 15 acres), sales tax by consumption group, land tax, plantation tax as schedules with bands, thresholds and exemptions, 44 levers in `policy/params/taxation.yaml`. **Shadow from 1960-01**; links `tax.links.{budget,households,prices,politics}.live_from` at 9999 (the user dates them). Compliance fitted at go-live: sales 0.70, AIT 0.39, plantation 1.47, PIT+CIT 4.40 (the modelled base is small against the income-and-sales head), land capped at 1.0 (Rs 108 lakh modelled against a land-revenue head of 747). The prices and politics links publish but are not read yet. A-TXE-1..12; `tests/test_taxation.py` |
| A4 | **done** (commits 23bdb041, dbd72da8; design D44): the Act 12 law as levers `localgov.*` in `policy/params/local_government.yaml`: wards 2,200 people (8-15; 1,900 gave 9.6 members), SC/ST wards by population share, one women's ward, women 2% in general wards, towns not polled in 1960 (`towns_year` 9999: the municipal date is the user's), the 10% land-revenue grant dated 1961-04 (paid from a 1961 build). 1960 test run: mean 9.2 wards, SC/ST members 15.3% (reserved 7.7%), 1,583 women. A-LBD-18..23; `tests/test_local_government.py` |
| A3 | **done** (same commits): the campaign stop 3 months before polling (August 1960; steer `campaign."1960-local"` with `effort` and `stand_down`), polling on the 15th, the count in 3 rounds by division; `count_YYYY.json` and `seats_YYYY.json` in the run. Tests in `tests/test_local_government.py` |
| B4 | **done** (5d5b12e5): `bills.ROUTINE_LEVERS` names each routine Act's levers (sales tax, abkari, panchayats and municipalities, land tax, AIT, essential commodities, factories and disputes, public health); the order paper labels routine bills **paper**, with the levers effects could move; effects are given by pinning the existing bill (`pinned_bill` with `existing` + `effects`, the B3 route). A-LG-B10; `tests/test_routine_levers.py` |
| B6 | **done** (ad1b30b3): `python -m kerala_sim.world lookahead YYYY --to YYYY-MM [--out file]`: the halted run's pause carried in memory, autonomously, to a later month; prints the budget, Plan, financing, indicators and order paper; writes nothing into the runs folder and keeps the pause. `tests/test_lookahead.py` |
| B7 | **done** (bf284220): the kickoff saves each seed's July budget, Annual Plan and financing (`fiscal.json`); `world propose` gains sections 2a (their bands) and 2b (links live, dated and off at January). `tests/test_propose_fiscal.py` |
| C5 | **done** (ab396228): a stalled project gets a 'work resumes' event when its account pays again (from 1960-01). A-DV-R1; `test_development_finance.py::test_resumed_event_after_a_stall` |
| C7 | **done** (aa4f9309): from 1960-01 the J1 boom gap reads last month's price paid (`agriculture.ration`), not the lever (`adapter.politics.ration_effective`). A-J1o; `test_builds_1960.py::test_c7_politics_reads_the_ration_price_paid` |
| C1 | **deferred to 1961**: bank resolution needs its own design (the finance engine is shadow until K3) |
| C2 | **deferred to 1961**: one owner each for unemployment and poverty is a design across labour, econ and the household cells; pages keep the labour engine and the cells' 12-month mean |
| C3 | **deferred, a design question for the user**: the economy's draws come from the real monsoon record and a deterministic econ, so seeds vary only politics. Making the economy stochastic (weather, price shocks) changes the method, not a bug |
| C4 | **deferred to 1961**: the office-dead check needs sourced real death dates for office-holders in `state/registries/offices.yaml` (research); no office-holder's real death falls before 1960 that the pages need |
| C6 | **deferred to 1962** (senate renewal), as agreed |

**Closed 2026-11-21** (skill year-builds): A1-A9, B1-B7, C5 and C7 built; C1, C2, C4 to 1961, C3 a design question for the user, C6 to 1962;
D2 and D3 remain the user's. The full suite, the 1960-61 backtest against the pre-build engines and the 1960-01 link check ran at the
end of the session. Carried items: `collab/BUILDS-BEFORE-1961.md`. Next: the 1960 kickoff (skill simulate).
