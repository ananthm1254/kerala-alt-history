# Builds and fixes before the 1962 year

The fixes and builds found while running 1961 go in this list, to be picked up in a build session (skill year-builds) **before the
1962 year starts**. The year session adds items as it finds them and finalises the list at approval (skill year-approve).
- **Final at the 1961 approval, 2026-11-22:** A1-A9, C1-C22, M1-M6, D1. The 1962 kickoff needs D1 (copy `land-reforms-1961` into `sim/steer/1962.yaml`).
- **Started 2026-11-21** at the close of the 1961 build session, with the items it carried (`collab/BUILDS-BEFORE-1961.md` Status).
- A build session works down this file. For each item it marks the status here, logs any assumption in `sim/ENGINES.md`, adds a test,
  and runs the full suite once at the end.

## A. Must be done before the 1962 run
| Item | What | Why it matters in 1962 | Source |
|---|---|---|---|
| A1 | **Distribution of every good** (`sim/design/D45-distribution-all-goods.md` phases 1-3): the goods table, the eight first-step goods, the ration's wheat, sugar and kerosene (each with the 1961 repricing levers, A-RT9d, and the twelve-month budget line, A-RT8b, already built for rice), C19's targeted PDS (built off). Research brief first (section 6); one Sonnet worker | the ration's cost path and the 1962 budget's ration line; C19 proposed about 1962-63 | user, 2026-11-21; 1961 builds C17, C19 |
| A2 | **Local-body finance:** the panchayats' and municipalities' own budgets, their tax code (house tax, profession tax, the land cess, entertainment and vehicle shares) and a grants system (the land-revenue grant of Act 12, purpose grants, matching grants), with levers, replacing the 1961 build's minimal grant head (A-LBD-23b) | the local bodies' first year with money | user, 2026-11-21 |
| A3 | **C18:** the rice economic cost jumps 22% between January and July 1962 (Rs 20.9 to 25.6 a maund): check the import price and stock premium behind `agriculture.ration` against the real 1960s rice prices | the 1962 ration line | 1961 builds C18 |
| A4 | **C7:** senate duplicate seats, before the 1962 renewal | the renewal | 1961 builds C7 |
| A5 | **M5, revenue that grows with a boom:** the taxation engine's elasticity, with C6's calibration review (compliance, the land-tax base) and C7's in-year revenue done alongside; levers, off until dated | revenue sits near 6% of GDP and cannot carry the Plan; the miracle backtest drains the reserves to about 1 month of imports by mid-1963 | user, 2026-11-21 (moved from M5) |
| A6 | **M3, credit that reaches firms:** the K3 lending fault (bank lending about 35% too low with the finance links on, D42), then directed credit as levers; the finance links stay off until dated | private investment under 10% of GDP; a route other than the budget before the 1963 reserve risk | user, 2026-11-21 (moved from M3) |
| A7 | **The Kerala National Food Security Corporation and the quarterly sunset on price controls** (user, 2026-11-21): (1) a public corporation that takes over the ration (and later D45's other goods): it buys, stores and sells at the issue price, keeps its surpluses, and borrows (market or Reserve Bank, as a lever) to carry a loss when the Government orders a price below cost: the Government decides the subsidy, the Corporation bears it; the Government may give a grant or take over its debt when the debt bites (a halt when its debt passes a lever ceiling). Its own balance sheet (stocks, debt, interest, the equalisation account's Rs 443 lakh as opening capital?), no longer the budget's ration line. (2) Until then, and for any later price control: a subsidy lasts one quarter and the price then resets to cost, unless a parliamentary session renews it (a lever `food.ration.subsidy_sunset_months` 3, renewal by a session's act or halt answer). Design note first (with D45 and C19); one Sonnet worker. Canon: the founding Act and its date are the user's (proposed: the 1961 winter session, effect from 1962) | the 1962 ration and every later subsidy; keeps subsidies off the budget's deficit | user, 2026-11-21 |
| A8 | **Company accounts that can fail, and the finance links live from 1962-01** (user, 2026-11-21: "add them and fix the issues seen and switch on the links from next year"; "for 1962 build"). The D22 company accounts (145 companies, shadow) are fixed so that: (1) firms can make losses and fall into distress (sales from demand and prices, not capital x a sector turnover; costs that do not move in step with sales; a firm-specific shock), with no more uniform returns by sector (every group's plantations 6.8%, rubber 8.3% in 1960); (2) leverage moves (borrowing for capex and losses, debentures), and distress raises the bank's bad loans; (3) one firm set: every firm the actors engine names (Vanaja Textiles, Cochin Mahalakshmi) has accounts, and a failure drawn there is a balance-sheet failure here (with C19's close, rescue or takeover answer); (4) the Food Security Corporation (A7) on the same accounts. Then date the finance links **F1-F9 live from 1962-01** in `params/finance_links.yaml` (with A6's K3 lending fix first, since the D42 backtest found bank lending 35% low with them on) and run the D42-style backtest before and after | the firms' investment, bank credit and failures reach the World from 1962 | user, 2026-11-21 |
| A9 | **Ten links live from 1962-01** (user, 2026-11-21: "The ten ready ones"): `land.links.hh_class`, `land.links.politics`, `health_links.links.poverty`, `links.hh_income`, `links.k8.foreign_dependence`, `distribution.links.ration_qty` (dated with A7's Food Security Corporation, not before it), `education.links.child_mortality`, `infra.links.network`, `infra.links.air`, `trade.links.border`. Date each in its params file (`by:` the user's words), one backtest per link from the approved 1961 World (the D42 method: `sim/backtests/links-1959-78/`) and one with all of them and A8's finance links together; report what each changes to the user before the 1962 kickoff, and hold back any link whose backtest shows a fault (to the user, with the figures). Update `.claude/skills/simulate/levers-and-links.md` | the 1962 run | user, 2026-11-21 |

## B. Halt machinery (the next year's halts depend on them)
| Item | What | Source |
|---|---|---|

## C. Smaller and later
| Item | What | Source |
|---|---|---|
| C1 | Bank resolution (`B-bank-resolution`) | 1961 builds C1 |
| C2 | One owner each for unemployment and poverty (labour against econ; the household cells against econ) | 1961 builds C2 |
| C3 | Seed variation does not reach the economy (identical bands): a design question for the user (stochastic weather and prices, or accept) | 1961 builds C3 |
| C4 | Registry death dates for office-holders, so the office-dead check runs (research) | 1961 builds C4 |
| C5 | Readers for the taxation engine's `tax.links.prices` and `tax.links.politics` outputs, before either link is dated | 1961 builds C5 |
| C6 | Taxation calibration review (PIT+CIT compliance 4.4; the land-tax base, 108 lakh modelled against a 747 lakh head) | 1961 builds C6 |
| C7 | **In-year tax revenue:** a measure's own year is never collected (the plan is made in January): a monthly in-year route, e.g. a supplementary `add_to_revenue` the government's financing counts (A-TXE-13 limitation; Sept-Dec 1960 sales tax about Rs 89 lakh) | 1961 builds C15 |
| C8 | Seat literacy at 2011 level: rescale the seats' `literacy` to the society engine each year | 1961 builds C8 |
| C9 | Local-body figures without spread (sex ratio, household size, age bands) | 1961 builds C9 |
| C10 | Two populations for one place (local bodies against the politics seats) | 1961 builds C10 |
| C11 | Crash in the lever-push probe, 1964 (a negative base to a fractional power after the 1963 devaluation) | 1961 builds C12 |
| C12 | The devaluation's price response (consumer prices 30-49% a year after the RBK's devaluations): check against Ceylon 1967 and India 1966 before 1963 | 1961 builds C13 |
| C13 | A route to seek foreign aid (a World Bank or Western programme loan, an aid consortium), before the 1963 reserve risk | 1961 builds C16 |
| C15 | The reserved seats' lapse (Constitution: 25 September 1961 unless renewed, each renewal ten years at most) is not modelled: an expiry date as a lever the election engine reads, set by a renewal Act | 1961 proposal Q, F |
| C16 | `world propose` (and `ensemble.py`) report "signed credits drawn in the Plan: 0": `plan_credit_draw` is read after the budget's financing consumed it (the Soviet credit draws Rs 62 lakh a year); report the year's drawn amount | 1961 proposal Q |
| C17 | `world propose`'s ensemble table prints blank rows for `cdr` and `adult_literacy` (indicator names): map them to the indicators that exist | 1961 proposal Q |
| C18 | **A dearer ration does not reach opinion:** the 1961 kickoff with the subsidy ended from January (ration about Rs 2 a maund dearer, subsidy Rs 0) gives the same approval, vote intention and seats in every seed as with it (poverty +0.6 points, cover +0.4 months). Check how politics reads the ration (the lever `food.ration.issue_price`, unchanged, against `agriculture.ration` issue_price; A-J1o covers only the boom gap) and wire the price paid into the price grievance | 1961 kickoff (user's ration decision, 2026-11-21) |
| C19 | **A named firm drawn to fail has no route:** `actors` makes a tier A exit a fork ("waits for the user", `at_risk`) but no steer key closes, rescues or takes it over (Vanaja Textiles, January 1961): add a steer answer (close, rescue loan, state takeover) | 1961 halt 1 |
| C20 | **Portfolios left vacant after an election when the government continues:** `legislature._sync_house` refills only from approved appointments, so four portfolios stood empty in February 1961; run the appointment rule (A-PO-F1) for vacancies too | 1961 halt 1 |
| C21 | **Constitutional amendments pass as ordinary bills:** the 1961 reserved-seats amendment (pinned, tag `constitution`) passed 84-9 with 62 abstaining, below two thirds of the Assembly (107, Art. 200); enforce two thirds and a Senate majority for `constitutional` bills, and let a consensus bill (low controversy, cross-party support) draw the opposition's ayes rather than abstentions. User: a reservation should have near-unanimous support | 1961 halt 2 |
| C22 | **The ration's budget line books a subsidy that is no longer paid:** with the ration at cost from January 1961, the July 1961 budget still carries Rs 467 lakh ("Ration subsidy (new)", gross 553 less 86 from the equalisation account), because A-RT8b books the trailing twelve months (July 1960 - June 1961, half of them subsidised) as next year's spending; the deficit and the Reserve Bank's new money for 1961-62 are overstated by about that much. The line should follow the rule in force for the year ahead (0 while subsidy mode 1 sells at cost; the forward gap otherwise), and the head should be pinnable from the steer. Also check whether the food department's handling loss (Rs 645 lakh) is already inside the economic cost the cost-price ration recovers (counted twice?). With A5 and A8 on, revise the 1961-62 revenue and deficit figures on the year page (user, 2026-11-21: "we may have to revise revenue figures after the finance engine and tax is switched on") | 1961 halt 2 (user: "keep, fix in builds") |
| C14 | `lever_index.py` without `--run` shows links set by a steer (`tax.links.budget`, live from 1960-07) as off; consider making `--run` the default for the latest approved World; and its Link column reads a YYYYMM `live_from` (196107) as "off (9999)" (1961 review R14) | 1961 link audit |

## M. Growth mechanisms (the 1960 proposal M (a); each a dated lever off until dated; needed by about 1965-66)
Evidence: `sim/backtests/miracle-1960-66/REPORT.md`. Deferred from the 1961 builds (user, 2026-11-21: defer what is not needed now).
| Item | What |
|---|---|
| M1 | Productivity that responds (A-EC16's openness and infrastructure terms, a learning term, a frontier other than India for tradables) |
| M2 | Private investment as levers (reinvestment shares, the firms' hurdle; the cost of credit and tax incentives) |
| M3 | Moved to A6 (user, 2026-11-21: before the 1963 reserve risk) |
| M4 | Export manufacturing (a price and quality response, foreign investment with effects, an export-processing zone) |
| M5 | Moved to A5 (user, 2026-11-21: before the 1963 reserve risk) |
| M6 | Saving that funds firms (C1's saving oscillation; household net worth and firm equity as live stocks) |

## D. Method and housekeeping
| Item | What | Source |
|---|---|---|
| D1 | **Carry the Land Reforms Bill into 1962:** copy the 1961 steer shock `land-reforms-1961` (pinned bill, pass_by 1962-03, commence 1962-04, five land effects) into `sim/steer/1962.yaml`, or its effects never post (the legislature reads pinned shocks only from the current steer). Check the same for any other pinned bill still open at the 1961 approval; consider making the steer carry open pinned bills forward by itself | 1961 halt 3 |

## Status
| Item | Status |
|---|---|
| (all) | **Re-scoped 2026-12-05 for Core v3 with the Rust engine live** (user: "take those into consideration and do the build"): work list and mapping in `collab/core-v3/V3-1962-BUILDS-MODE2.md` (R1-R7, P1-P6). Economic items are built in the Rust engine or the bridge, since v3's economic cores do not run under econ_rs.mode 2 |
| A7 | Done in Rust (R1): `fsc.rs`, levers `fsc.*`, sunset `food.ration.subsidy_sunset_months`; 32868bcb (V3-292, D-215) |
| A3, A5/C6, A6, C7, C12, C13, C18, C22 | Checked on the mode-2 path (R6), all pass; 3569af72 (V3-294) |
| A9 | Land feed built (P5, 1ec5b45a, V3-325); the other A9 links not rechecked under mode 2 (carried to 1963) |
| A4 | Done (P2, 2bad8cee, V3-322) |
| C15, C20, C21 | Done (P4 7244103e V3-324; P1 7cdac97e V3-321; P3 b3715887 V3-323) |
| D1 | Done earlier (V3-264: year.py carries open pinned bills) |
| V3-111 / V3-265 rice cycle | n/a under mode 2: the Rust paddy price has no December-cut drift (R5, e85e12b7, V3-293) |
| G6 jobs | Lever `labour.emp_elasticity` 0.5 (R4, dd0ec181, V3-295, D-216); the remaining rise is the growth question |
| Reporting | Mode-2 write-back gaps filled, cutover unemployment matched (R2, R3, 32868bcb, V3-290/291); tools and skills on v3 (P6, 53b51dcc, V3-320); the year cycle sets the mode (V3-326, 1916b7b4) |
| A1, A2 | Deferred to 1963 (no 1962 canon event; A2 needs a Rust sub-treasury design) |
| C1-C14, C16, C17, C19, M1-M6 | n/a under v3 (World-engine faults) or later, as mapped in `collab/core-v3/V3-1962-PLAN.md` section 2 |

Worked 2026-12-05; full suite 4 failures, all pre-existing at 26dc2a51. Next: the 1962 kickoff (skill simulate, `python -m kerala_sim.core_v3.year`).
