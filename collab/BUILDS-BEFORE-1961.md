# Builds and fixes before the 1961 year

The fixes and builds found while running 1960 go in this list, to be picked up in a build session (skill year-builds) **before the
1961 year starts**. The year session adds items as it finds them and finalises the list at approval (skill year-approve).
- **Final at the 1960 approval (2026-11-21):** A1-A5, C1-C20, M1-M6, D. Every halt card's "not possible without a build" (C15-C16), the
  run review (R3 A5, R8 C20, R9 C2, R13 A2-A4) and the user's deferrals (A4, A5) are in. Patches for A4 and A5 in `collab/patches/`.
- The detail and history of each item: the 1960 halts file and run review, when they exist.
- A build session works down this file. For each item it marks the status here, logs any assumption in `sim/ENGINES.md`, adds a test,
  and runs the full suite once at the end.

## A. Must be done before the 1961 run
| Item | What | Why it matters in 1961 | Source |
|---|---|---|---|
| A1 | **Pay the panchayat land-revenue grant:** `localgov.grant.land_revenue_share` is 0.1 from 1961-04 (Act 12 of 1959) but moves no money. A government head and a government-to-local transfer | the grant starts 1 April 1961 | D44, A-LBD-23 |
| A2 | **Government formation after a general election:** in the unsteered look-ahead from the 1960 campaign halt, the CPK won 93 of 160 but Pattom's ministry stayed, with CPK members sworn in to the seats of defeated ministers (`politics.world._set_government` and the legislature's ministry). A new party's majority must bring a new Chief Minister and cabinet | the February 1961 election | 1960 halt 6 |
| A3 | **Voting intention after the poll:** in the same look-ahead intention jumped to KSC 49.5%, CPK 21.3% the month after a 29.9 / 37.5 vote. Check what the intention indicator measures after an election (the government party?) | the 1961 standings and every later card | 1960 halt 6 |
| A4 | **Community bodies' endorsement leanings (A-PC-E1):** the endorsement draw is a coin toss between the Government and the leading opposition party, with no leaning. User values: the NSS 0.75 toward the Government; the SNDP 0.25 and toward the CPK; the Church and the Samastha never the CPK. Code, params and test are ready in `collab/patches/A-PC-E1-endorsement-leanings.patch` (the random stream is unchanged) | the February 1961 campaign (December 1960 to February 1961: the 1960 endorsements were drawn as before) | 1960 halt 6; the user deferred it to 1961 |
| A5 | **Covert-funding exposure spares the funded party's identifiers (A-J2k):** the user (1960 review R3): "Soviet funding shouldn't hurt CPK voters just should have an impact on other voters". The scandal term weighted by max(0, 1 - PID / 0.4) per voter cell; lever `politics.covert.scandal_core_pid`, 0 before its date. Code, lever and tests ready in `collab/patches/A-J2k-covert-core-pid.patch` | the October 1960 scandal stock still decays through the February 1961 campaign | 1960 run review R3 |

## B. Halt machinery (the next year's halts depend on them)
| Item | What | Source |
|---|---|---|

## C. Smaller and later
| Item | What | Source |
|---|---|---|
| C1 | Bank resolution (`B-bank-resolution`) | 1960 builds C1 (Q7) |
| C2 | One owner each for unemployment and poverty (labour against econ; the household cells against econ) | 1960 builds C2 (R8) |
| C3 | Seed variation does not reach the economy (identical bands): a design question for the user (stochastic weather and prices, or accept) | 1960 builds C3 |
| C4 | Registry death dates for office-holders, so the office-dead check runs (research) | 1960 builds C4 (R12) |
| C5 | Readers for the taxation engine's `tax.links.prices` and `tax.links.politics` outputs (published, unread), before either link is dated | D43, A-TXE-8 |
| C6 | Taxation calibration review: PIT+CIT compliance 4.4 on the modelled base, and the land-tax base (108 lakh modelled against a 747 lakh head), before `tax.links.budget` is dated | D43, A-TXE |
| C7 | Senate duplicate seats (to 1962, the next renewal) | 1960 builds C6 |
| C8 | **Seat literacy is at 2011 level:** the seats' `literacy` column (A-PO-G1) is not rescaled to the society engine's adult literacy (1959 seats mean 93%, minimum 80%, against about 62-64%). The electorate reads it in the middle-class share (`electorate.py`, `0.03 * literacy`) and as the fallback when a division's stratum literacy is missing, so it may move results slightly. Rescale it to the society engine each year, keeping the 2011 spread (the atlas does this for display, A-AT-3) | atlas, 2026-11-21 |
| C9 | **Local-body figures without spread:** sex ratio (1,000), household size (5.5) and the age bands are the same in every body; income per head varies almost only between divisions (household cells are division by settlement class). Give them a within-division pattern (census 1961/2011 by taluk) | atlas, 2026-11-21 |
| C10 | **Two populations for one place:** local-body population differs from the politics engine's seat population rolled up to taluks (Kozhikode 792k against 656k in 1959). One owner for population by taluk, or a reconciliation step | atlas, 2026-11-21 |
| C11 | **Two stale tests** (found by the 1960 kickoff fix suite, 2026-11-21; fail on main without the fix): `test_params_tree.py::test_load_all` counts 36 levers outside the fiscal, payroll, prod, finance and acts prefixes against 1,281 now in the tree (the count needs a rule, not a number); `test_world_big.py::test_handover_mid_span_refused` hits `NotImplementedError` (contract.py:114). Update or retire each | 1960 kickoff |
| C12 | **Crash in the lever-push probe, 1964:** `TypeError: '>' not supported between 'complex' and 'float'` (a negative base to a fractional power) in `tools/miracle_probe.py L` (Plan pace 1.5 and a successor Plan of 8% of GDP) after the 1963 devaluation. Find and guard it | 1960 kickoff, growth probe |
| C13 | **The devaluation's price response:** after the RBK's three devaluations (peg 1.0 to 0.626, November 1963 to 1965) consumer prices rise 30-49% a year and nominal GDP 33% a year (probe B). Check the pass-through and the money link against real devaluations (Ceylon 1967, India 1966) before 1963 is simulated | 1960 kickoff, growth probe |
| C14 | **Labels:** the preview's `summary.json` calls the 1961 general election `election_1956`; a generated KSC leader "E. Vasudevan Unnithan" (one seed) sits beside the cabinet's K. O. Vasudevan Unnithan (names should not collide with sitting members) | 1960 kickoff |
| C15 | **Tax measures reach the budget a year late** (1960 June halt): with `tax.links.budget` live from 1960-07, the Land Tax and Abkari Acts (from July 1960) add about Rs 23 lakh to the July 1961 budget's measures, and a sales tax step from July 1960 shows only in July 1962 (Rs 189 lakh). Trace `tax_measures_lakh` and the taxation engine's budget link; a schedule change should reach the next budget at its full-year yield | 1960 halt 2 (user: "addressed in the 61 build") |
| C16 | **A route to seek foreign aid:** only a drawn offer (Soviet) can be signed. Add a steerable request for a World Bank or Western programme loan or an aid consortium (terms, conditions, a draw chance by the reserve and the Cold War line), so a halt can answer a reserve crisis | 1960 halt 2 (user) |
| C17 | **A dynamic ration subsidy** (user, 1960 halt 3: "the subsidy should be a dynamic number, rather than a fixed rice price"). Today the issue price is reset once a year in January (cost less the Rs 2 of the 1959 cuts, A-RT9c) while the rice cost rises 20% or more through the year, and the budget books 12 x the July month (A-RT8). Build: (1) a repricing rule as levers: frequency (monthly, quarterly, January) and the subsidy as a set Rs per maund or a share of the economic cost, so the issue price follows cost; (2) the budget's ration line from the year's expected cost path (or the trailing 12 months), with what the ledger books checked against what is paid | 1960 halt 2 spending check; user, halt 3 |
| C19 | **A targeted PDS** (user, 1960 halt 3: "overhaul the system through a PDS scheme later to give subsidized grain to only BPL households, not all the people, and the rest would take the market price, still controlled by the government"). Build on the distribution engine (shadow; the `ration_qty` link off): a poverty-line card (BPL by the household cells' income against the line), the BPL ration at the subsidised issue price, and the rest buying at a government-controlled fair price (a ceiling on the open-market price, with stock releases to hold it); levers for the line, the BPL entitlement, the fair-price margin and the release rule; effects on the subsidy, households and politics (a hazard of protest from those who lose the universal card). Off until the user dates it (a proposal decision, about 1962-63). Real comparators: Kerala's universal statutory rationing (1965), India's targeted PDS (1997) | user, 1960 halt 3 |
| C18 | **The rice economic cost jumps 22% between January and July 1962** (Rs 20.9 to 25.6 a maund; Rs 18.1 to 21.9 in 1960-61): check the import price and stock premium behind `agriculture.ration` economic cost against the real 1960s rice prices before 1962 is simulated | 1960 halt 2, spending check |
| C20 | **An ordinance's life:** Ordinance 4 of 1960 (Land Tax, 30 May) duplicates Act 7 and has no replacement bill; the run records no lapse at the six-week mark. Record each ordinance's lapse or replacement, and do not make an ordinance for a matter an Act already settled | the 1961 recess ordinances | 1960 run review R8 |

## M. Growth mechanisms (the 1960 proposal, M; built if the user chooses M (a) or (b), each a dated lever off until dated)
Evidence: `sim/backtests/miracle-1960-66/REPORT.md`. The user asked (2026-11-21) for a short economic miracle; the probe found the engine
cannot produce one with any lever. These are the missing mechanisms, in the order a boom needs them.
| Item | What | Why |
|---|---|---|
| M1 | **Productivity that responds:** implement the openness and infrastructure terms of A-EC16 (now only in the docstring of `econ/production.py`), a learning term on modern-sector investment and exports, and a frontier other than India for tradable manufacturing (Japan or the world, from PWT); sovereign gap0 from data, not 0 | TFP grows at India's rate less 0.65 points, with no catch-up |
| M2 | **Private investment as levers:** the reinvestment shares and light-unit capital (`params/phase567.yaml`) and the firms' hurdle into the lever tree; investment that responds to the cost of credit and to tax incentives (a tax holiday, accelerated depreciation) | investment under 10% of GDP, no lever reaches it |
| M3 | **Credit that reaches firms:** fix the K3 lending fault (lending 35% too low when live) and add directed credit (an industrial bank, priority sectors) | banks lend a quarter of their deposits; saving sits idle |
| M4 | **Export manufacturing:** a price and quality response for manufactured exports, foreign investment (the Foreign Investment Act 1958 with effects), and an export-processing zone instrument | exports stay at 17% of GDP whatever happens |
| M5 | **Revenue that grows with a boom:** the taxation engine's elasticity checked against the probe (tax stays at 6% of GDP); calibration C6 | a boom financed by the Reserve Bank ends in the 1963 crisis |
| M6 | **Saving that funds firms:** fix C1's saving oscillation before dating it; household net worth and firm equity as live stocks | no wealth stock is live |

## D. Method and housekeeping
- **D1. Two stale tests**, failing before the 1960 builds too (checked on the pre-build commit 5bdb7f4d): `test_params_tree.py::test_load_all`
  counts the non-fiscal params as 36, but the tree now holds every lever file (1,213 before the builds, 1,280 after); bring its count to
  the design (by file or prefix), without loosening what it checks. `test_world_big.py::test_handover_mid_span_refused` stops at
  `acts: no import mode` before reaching the handover refusal it tests.
- **D2.** `test_world_steer.py` (3 tests) needs the canon runs folder: in a fresh worktree it fails on a missing `budget_1124.json`.

## Status
| Item | Status |
|---|---|
| A1 | **done** 5eb531db: the grant is paid monthly from 1961-04 (`government.local_grant`), booked as a July budget head for the coming year with an April-June supplementary (A-LBD-23b); kept minimal: the panchayats' own finance, tax code and grants system is a 1962 build (user, 2026-11-21). Test `test_builds_1961.py::test_a1_grant_paid_from_april_and_booked` |
| A2 | **done** 5eb531db, cf701de7: a change of government brings a new ministry (lever `politics.formation.new_ministry` from 1961-01; A-PO-F1); the lead party's leader (or its senior member) is Prime Minister and the appointment rule fills portfolios from the governing parties; a halt names ministers by the new steer form `cabinet`. A hung House keeps the existing `hung_assembly` proposal. Tests `test_a2_*` |
| A3 | **done** 5eb531db: the cause was the approval stock G, charged to whichever party governs; on a change of government it now resets to a honeymoon value (levers `politics.formation.honeymoon_approval` 0.55, `honeymoon_blend` 1.0; A-PO-F2, weak). Intention the month after the forced CPK win is within 8 points of the vote. Test `test_a3_intention_after_the_poll_tracks_the_vote` |
| A4 | **done** 331486e2: patch applied, gated by `politics.campaign.endorse_leanings` (1 from 1961-01; A-PC-E1) |
| A5 | **done** 331486e2: patch applied, lever `politics.covert.scandal_core_pid` dated **1961-01** (the patch had 1960-10, which would change a replay of the approved 1960; the October scandal stock is weighted from January) (A-J2k) |
| C11, D1, D2 | **done** 723b1b36: `test_load_all` counts by file (the five original files, plus every lever file's paths in the tree); the handover test turns off the engines with no import mode and reaches its refusal; `test_world_steer.py` skips with its reason when the canon runs folder is missing |
| C14 | **done** d894729d: the ensemble summary names its election year (`election_<year>`, `election_key`); from 1961 a generated name differs from every living person's without the initials (A-PO-C2) |
| C15 | **done** 8b094154: the fault was the taxation link's first live month (July 1960), which fitted compliance on the new levers and posted no row, so the Land Tax and Abkari Acts commencing that month were lost; switch `tax.links.price_first_month` (1 from 1961-01; A-TXE-13). The timing is otherwise as designed (levers-and-links "Timing of tax measures"). **Not built:** the months of the measure's own year are never collected (Sept-Dec 1960 sales tax, about Rs 89 lakh): to 1962 |
| C20 | **done** c20e4763: an ordinance never takes a settled bill's title, is replaced only by a later Act, and the replacement is recorded (`ordinance_life_from` 1961-01; A-LG-O5) |
| Link audit (user) | **done**: every real engine is enabled; 20 run in shadow behind their links; 4 retired by design. Nine phase-5 engines' overlay levers were missing from `readers.yaml` (an Act's effect on them did not count): registered. Links off and why: levers-and-links "At 1 January 1961" |
| Distribution, all goods (user) | **planned**: `sim/design/D45-distribution-all-goods.md` (eight first-step goods, the ration's other goods, C17's dynamic subsidy and C19's targeted PDS in the same engine); built in the 1962 builds |
| C1, C2, C4, C5, C6, C9, C10 | **deferred to 1962**: not needed for the 1961 run (C5 and C6 come before `tax.links.prices`, `politics` or a recalibration is dated; C4 is research; C9, C10 are atlas-side) |
| C3 | **a design question for the user** (a stochastic economy, or accept identical bands): carried |
| C7 | **deferred to 1962** (the senate renewal), as agreed |
| C8 | **deferred to 1962**: the seat literacy moves results only slightly through the middle-class share; the February 1961 poll is not worth a change of method mid-cycle |
| C12, C13, C18 | **deferred to 1962**: needed before 1963 (devaluation, the probe's crash) and 1962 (the rice cost jump) |
| C16 | **deferred to 1962**: the aid route, before the 1963 reserve risk |
| C17 | **built 2026-11-21, after the 1961 proposal** (user: "Do 2 and 3"): the repricing rule and subsidy mode as levers (A-RT9d, off until a halt sets them) and the budget's ration line from the last twelve months (A-RT8b, `fiscal.ration.budget_basis` 1 from 1961-01); tests `test_builds_1961.py::test_c17_*`. Deferring it had been Claude's call; the user pointed out it was due in 1961. The rest of D45 stays in the 1962 builds |
| C19 | **deferred to 1962, inside D45** (the same engine) |
| M1-M6 | **deferred to the 1962-64 build sessions** (user, 2026-11-21: defer what is not needed now). Under M (a) the boom mechanisms are needed by about 1965-66. Note: the 1960 recommendation said (a) or (b) would be revisited at the 1961 proposal "with the mechanisms in hand"; that revisit now comes without them |

**Closed 2026-11-21** (skill year-builds): A1-A5, C11, C14, C15, C20, D1, D2 built, the link audit and the steer form `cabinet` done,
the all-goods distribution planned (D45); the rest carried to `collab/BUILDS-BEFORE-1962.md`. Next: the 1961 kickoff (skill simulate).

**End-of-session checks (2026-11-21).** Full suite: 1,791 passed, 1 skipped, 1 failed (`test_1954_review.py::test_carried_bill_counts_in_the_new_year`:
C20's `_used_titles` read `self.P` on a bare object; guarded, the old rule without P) and then passing. Backtest from the approved 1960
World, autonomous, 1961-01 to 1962-06, same seed, the pre-build commit bff2c398 against the builds:
- the February 1961 election: KSC 91, CPK 49 (47.1%, 31.7%) before; KSC 79, CPK 63 (43.3%, 34.6%) after, a KSC-League coalition (A4's SNDP
  leaning toward the CPK and A5's sparing of the CPK's core voters; the January intention already differs, as the campaign window opens in December);
- the grant (A1): Rs 97.4 lakh a year, Rs 73 lakh paid by December 1961; the July 1961 deficit up by the same Rs 97 lakh; Reserve Bank cover
  2.50 months against 2.55 by June 1962;
- one fewer ordinance (C20); A2 and A3 not exercised (no change of government in this draw; the functional tests force one);
- 57 of 227 indicators differ at 1962-06, the rest small knock-ons.
Links at 1961-01 checked with `lever_index.py --links --month 1961-01 --run world-1960-01_1960-12-steer-s1960` against levers-and-links.
