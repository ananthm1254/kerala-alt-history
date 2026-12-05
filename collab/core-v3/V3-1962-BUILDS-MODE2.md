# 1962 builds, re-scoped for Core v3 with the Rust engine live (econ_rs.mode 2 from 1962-01)

User, 2026-12-05: "That build session is now different from what was thought of, as the new core v3 and the rust engine comes into
picture, take those into consideration and do the build." This note replaces section 2 of `V3-1962-PLAN.md` (written for v3 alone) as the
work list for `collab/BUILDS-BEFORE-1962.md`. Design decisions are Claude's (programme rule, user 2026-11-19); canon stays the user's.

## 0. What mode 2 changes
- `econ_rs.mode` is 2 from 1962-01 (dated change in `sim/policy/params/core_v3.yaml`, user 2026-12-05). 1961 replays exactly.
- Under mode 2 the v3 economic steps in `tick.ECON_STEPS` do not run: `fiscal.ration_costs`, `fiscal.settle`, `labour`, `pricing`,
  `production`, `households`, `demand`, `works`, `infra`, `capital`, `finance`, `growth`. The Rust engine owns every economic flow
  (`econ_rs_core.own`, `plan2`); v3 keeps demography, health, education, politics, elections, legislature, government, land, society and
  the reporters, fed from the Rust month (`econ_rs_core` write-back).
- So every **economic** build item is a Rust or bridge build, not a v3 core. A v3-only economic core would be dead code in 1962.
- Smoke test (lookahead to 1962-03, 2026-12-05): the Rust month runs and its invariants pass, but `ration_sales`, `ration_subsidy` and
  `tax_ind_cash` are written as 0, `credit` as None; unemployment reads 11.2% (v3 mode 0: 7.3%), imports 1,044 lakh a month (v3: 1,574),
  revenue 797 (v3: 966). The year page and the halt cards read these.

## 1. Work list
Class per memory rule: bug / engine fault / policy decision. R = Rust or bridge (worker 1); P = v3 politics, tools and skills (worker 2).

| # | Item (source) | Class | Build |
|---|---|---|---|
| R1 | A7 Food Security Corporation (canon: Act 20 of 1961, takes the ration over 1 April 1962) | canon build | In the Rust engine: an institution account for the Corporation that owns the ration stock, buys at cost and sells at the issue price; its surplus stays with it; a loss when the Government orders a price below cost is carried by its borrowing (lever `fsc.borrow_source`: 0 banks, 1 Reserve Bank; default 0, canon open), with interest; opening capital the equalisation account (lever `fsc.opening_capital_lakh` 443, flagged for the user); a Government grant (`fsc.grant_lakh`, monthly, default 0) and a debt takeover (`fsc.debt_takeover_lakh`, dated, default 0); `fsc.on` from 1962-04; from then the Treasury's ration subsidy line is 0. A halt when its debt passes `fsc.debt_ceiling_lakh` (appends to `sim.m["halts"]`). The quarterly sunset: a below-cost issue price lasts `food.ration.subsidy_sunset_months` (3) and then resets to cost unless renewed (`food.ration.subsidy_renewed_to`, a label). Report `fsc_*` and the ration figures (sales, subsidy, procurement, stock months) into `m` and `indicators.csv`. Off path bit-identical |
| R2 | Mode-2 reporting gaps (smoke test above; RERUN-1961 section 6 outputs) | bug | The write-back fills the ration figures, indirect tax cash, credit (bank loans to firms by sector if the engine has them), and the year-annual outputs it can own: urban share (v3), chained real growth, Gini (cells), rice tonnes, remittances, current account. Columns with no owner are listed in `summary.md`, never written as 0 |
| R3 | Unemployment and imports levels against v3 at the cutover (11.2 vs 7.3; 1,044 vs 1,574) | engine fault (calibration) | Find the cause of each gap (definition, labour force base, import valuation, the ration rice leg settled in rupees) and fix by an explicit calibration lever or a definition match, logged as a D-n deviation. Target: the 1961-12 approved figures within a stated band in the first mode-2 month. This is not fudging: the cutover month should reproduce the approved state |
| R4 | Labour absorption (9.5 report, open item 4; old G6): unemployment 11 to 18% over 1962-71 while real GDP grows 18% | engine fault | Ground the employment elasticity in the 1960s data already in the repo (`GROWTH-LEVERS-1962-71.md`, E1); a lever on it; a 1962-71 unemployment band test. Report the backtest before and after |
| R5 | V3-265 rice price cycle at a December cut | engine fault | Check whether the fault exists in the Rust paddy price (mode 2 owns the rice price). If not: mark n/a for mode 2. If yes: fix in Rust |
| R6 | Checks A3, A5/C6, A6, C7, C12, C13, C18, C22 | checks | One test each on the mode-2 path: the ration's unit cost path against 1960s rice prices; a tax line's buoyancy with a boom; credit reaching firms; a mid-year tax measure collected in its year; devaluation pass-through; foreign aid reaching the BoP; a dearer ration reaching approval; the ration budget line under the rule in force. Fix only what fails; log the rest as checked |
| R7 | A1 goods table (wheat, sugar, kerosene) and A2 local-body finance | build | **Deferred to 1963** (Claude's call): neither has a 1962 canon event; A2 needs a Rust sub-treasury design of its own. Recorded in BUILDS-BEFORE-1963 |
| P1 | C20 vacancies, by-elections, January rolls (V3-111 held; the dead Vamanapuram member is still seated) | engine fault | v3 politics: a death vacates the seat; a by-election within `politics.byelection.months` (6) by the seat's own vote model; the vacant portfolio filled by the appointment rule; the January roll update. Seat Vamanapuram's vacancy at the 1962 start |
| P2 | A4 Senate renewal 1962 with the duplicate-seat fix | bug | In `legislature_core` / `elections_v3`: no person holds two Senate seats |
| P3 | C21 constitutional amendments by two thirds | build | Two thirds of the Assembly and a Senate majority for `constitutional` bills; consensus bills draw opposition ayes |
| P4 | C15 reserved seats' lapse | build | the expiry lever the election reads (dated, from the Constitution's term; canon: check the Constitution page, else flag) |
| P5 | A9 the land feed (`land.feed.on`) | build | land results feed household class (via the cells the Rust engine reads) and politics (grievance on land) |
| P6 | Tools and skills | build | `year.py` puts `rust/kerala_econ/target/pymodule` on `sys.path` when `econ_rs.mode` > 0; v3 branches in `tools/year_status.py`, `year_annual.py`, the order paper and month digest where missing; the skills' command lines (`simulate`, `year-proposal`, `run-review`, `year-annual`, `year-approve`) for `python -m kerala_sim.core_v3.year` |

## 2. Rules for every item
v3 rules (BRIEF section 14): on by default from its date, the off path bit-identical, neutral at the cutover, levers with notes in
`core_v3.yaml`, an assumption row (V3-n in `collab/core-v3/ASSUMPTIONS.md`; Rust changes also D-n in `rust/kerala_econ/DEVIATIONS.md`), a
functional test. Mode 0 stays untouched. The Rust module is rebuilt and unzipped to `target/pymodule` after Rust changes.

## 3. Canon questions raised (for the user)
1. The Corporation's borrowing source (banks or the Reserve Bank) and its opening capital (the equalisation account's Rs 443 lakh?).
2. Whether the ration stays at cost from April 1962 (the 1961 decision D2) or the Government orders a price.
