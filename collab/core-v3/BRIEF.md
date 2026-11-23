# Core v3 time trial: a compressed engine rebuild (experiment, branch `exp/core-v3`)

User, 2026-11-22: "try out the compressed engine rebuild in a separate work tree, we can see how much time it takes; use Sonnet
agents for the heavy code work". Background: Gemini proposed collapsing the ~75 World engines into 8 cores with one monthly
stock-flow-consistent economic loop from 1962-01 (summary in section 6). This branch is an **experiment, not canon**. Nothing is
merged to main.

## 0. Scope: a vertical slice, not the full rewrite
Re-typing the politics and legislature kernels would only measure typing speed. The slice tests Gemini's riskiest claim, the single
monthly economic loop, and **reuses** existing kernels as libraries where they are sound. The report extrapolates to full coverage.

## 1. Paths and rules (read first)
- Worktree: `C:/Users/anant/kerala-oc/core-v3` (cd there; work only there). **Never** touch the main checkout at
  `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history` except to **read** its `sim/runs/` (the runs are not committed).
- Python: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe` (the worktree has no venv). Run from
  `sim/` with `PYTHONPATH=.`.
- The snapshot: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/sim/runs/world-1961-01_1961-12-steer-s1961/world_approved`
  (World.save format: per-engine folders + `arrays.npz`). Load it with the existing loader (`kerala_sim/world/state.py` `World.load`,
  or `kerala_sim/world/steer.py` `load_world` with `runs_root=`); do not hand-parse.
- `KSIM_RUNS` for any legacy run: the main checkout's `sim/runs` (never an empty folder). Legacy outputs must use a unique tag
  starting `v3trial-` and must never overwrite a canon run.
- New code only in `sim/kerala_sim/core_v3/`, tests in `sim/tests/test_core_v3_*.py`, scratch output in `sim/core_v3_out/` (add it to
  `.gitignore` on the branch). **Leave every existing engine untouched** (so all parity tests stay green).
- Stack: Python, typed (`@dataclass(slots=True)`), NumPy struct-of-arrays in the hot path, **no pandas inside the monthly loop**.
- Tests: only `tests/test_core_v3_*.py`, with `-n auto` if more than one file. **Never** the full legacy suite; never single-core over
  `tests/`. Pipe long output through `tail`.
- One heavy process at a time (the machine runs out of memory with two process pools).
- Commit on `exp/core-v3` after each stage (message starts `core-v3 stage N:`). Never switch branch, push, merge or rebase.
- **Time log:** `collab/core-v3/TIMELOG.md`. At each stage's start and end, append a row: stage, wall-clock time (`date`), what was
  done, test result, blockers. This log is what the user asked for: keep it honest.
- **Stop rule:** if a stage's check has not passed after about 3 hours of wall-clock work or 3 failed redesigns, stop, log why, and
  report. "It did not converge" is a valid result.

## 2. Stages and checks
### Stage 1: exporter, typed state, monthly tick
- `core_v3/state.py`: typed struct-of-arrays state: population (taluk or division x age band x sex x community as the World has it),
  the 450 household cells (division x settlement x community x class: persons, income, deposits, consumption), sectors (the econ 13:
  output, capacity, prices, wages, employment), government (revenue by tax, spending by head, debt, cash), RBK (reserves in months
  and Rs lakh, notes, bank rate), banks (deposits, loans, capital), rest of world, the ledger.
- `core_v3/export.py`: build that state from the 1961-12 World (read the engines' saved state through the loader).
- `core_v3/tick.py`: the monthly loop over the cores (section 3), keyed RNG (reuse `kerala_sim/world/rng.py`), the ledger invariants
  I-1 to I-4 and I-6 ported (`sim/design/D2-ledger.md` section 5 for their meaning; read only that section).
- **Check:** round trip. Population, cell incomes, ledger balances, reserves and CPI at 1961-12 equal the World's within 1e-6
  relative. Test `tests/test_core_v3_export.py`.

### Stage 2: the economic loop (the heart of the trial)
Cores and their rules (start from these; deviate if a rule is unstable, and log the reason):
- **production_core:** monthly output = capacity/12 x utilisation (season, power, labour days, disasters). Decide explicitly whether
  the prod kernel (`kerala_sim/prod/`) runs monthly or stays annual, feeding monthly capacity; log the choice. Capacity grows with
  investment.
- **market_trade_core:** non-tradables P_t = P_{t-1}(1 + eta ln(D/S)), clamped; tradables = border price (the World's drivers) x the
  peg x (1 + tariff) with pass-through; **behavioural imports** by good from consumption, intermediate use and investment (Armington,
  price elasticity), cut by licences when reserve cover is low; **balance of payments:** change in reserves = exports - imports +
  remittances + aid and credits - debt service.
- **households_core:** the 450 cells as the **sole owner** of poverty (lognormal CDF at the cell's actual basket cost, ration price
  included) and unemployment (the cells' workforce against labour demand). Consumption by a **buffer-stock rule** (Godley-Lavoie):
  C = a1 Yd_expected + a2 V_{t-1}, with a class target wealth/income ratio lambda; give defaults and log them as assumptions.
- **finance_ledger_core:** one balance sheet: bank loans created from firms' credit demand, limited by bank capital
  (capital/loans >= cap_req) and RBK reserve and liquidity ratios; every loan creates a deposit; investment funded by retained
  earnings, credit and aid. I-1 to I-3 must hold each month by construction.
- **state_fiscal_core:** tax **collected monthly** on realised bases (wages, surpluses, turnover, land); the budget sets rates and
  spending heads each July; the Annual Plan spends monthly. Taxes: reuse the rates in force from the 1961-12 lever tree
  (`kerala_sim/world/params_tree.py` / the World's `params` engine state).
- Every coefficient is a dated lever with unit, default and note, in one file `sim/policy/params/core_v3.yaml` (tier tag
  `policy` or `calibration` on each).
- **Checks** (tests `tests/test_core_v3_econ.py`):
  1. I-1 to I-4 and I-6 hold for 60 months (1962-01 to 1966-12), no NaN, no negative stocks.
  2. **No jump at cutover:** GDP, CPI, unemployment, poverty and reserve cover for 1962-01 to 1962-03 stay within a stated band of the
     legacy baseline (stage 4 produces it; until then compare with the 1961-12 values: within 3% a month for CPI, 5% for GDP, 2
     points for unemployment and poverty). Record the actual gaps.
  3. C7: a tax rate raised in July is collected from August.
  4. C3: five seeds give different economic paths (weather via the climate epoch bootstrap; world commodity prices with an AR(1)
     innovation, sigma about 0.05), while the canon seed with zero shocks is deterministic.

### Stage 3: state and politics (wrap, do not rewrite)
- `politics_core`: drive the existing `kerala_sim/politics` kernel (`PoliticalWorld`) and the legislature kernel from the v3 state.
  Add a cell **living-standard** signal: SoL = real consumption per adult equivalent at the prices paid (ration price included);
  d = ln(SoL_t / mean of the last 12 months) feeds the price and wage grievances and approval by community and class.
- **Checks** (`tests/test_core_v3_politics.py`): C18, a ration price rise of Rs 2 a maund lowers approval among labourer and worker
  cells more than among business cells, within 3 months; C2, poverty and unemployment have one writer each.

### Stage 4: the comparison and the report
- Legacy baseline: one autonomous run 1962-01 to 1966-12 from the approved 1961 World (pattern: `sim/tools/pilot_run.py`; tag
  `v3trial-legacy`; `KSIM_RUNS` as in section 1; elections given in the steer or none is held).
- v3 run over the same span, canon seed.
- `collab/core-v3/REPORT.md`: a table of yearly GDP, growth, CPI, unemployment, poverty, reserve cover, revenue, bank credit, approval
  for both; seconds per simulated year for both (cProfile, one process); what the slice leaves out (engines not covered, and how);
  an **extrapolation** of the time to full coverage from the time log; the faults it fixed and the new ones it showed.

## 3. Ownership in the slice
| Core | Owns | Legacy engines it stands in for |
|---|---|---|
| world_boundary | drivers, climate, world prices | drivers, climate, worldmarkets (read only) |
| demography_core | population grid | demography (stepped by the existing kernel or held at its trend; log the choice) |
| production_core | output, capacity, sector wages and surplus | econ, econ_m, phase3, phase4, prod |
| market_trade_core | prices, imports, exports, BoP | money (prices), imports, trade |
| households_core | cell income, consumption, saving, poverty, unemployment | households, households_v2, labour (market part) |
| finance_ledger_core | ledger, banks, RBK, credit | ledger, accounts, finance, money (monetary), rbk, rbk_policy, investment |
| state_fiscal_core | revenue, spending, debt, Plan | econ fiscal block, econ_plan, tax, payroll (held at 1961 levels) |
| politics_core | approval, intention, unrest, bills | politics, legislature, government (wrapped) |

Not in the slice (named in the report): agriculture detail (use a simple rice output from rain), plantations, fisheries, environment,
infra, education, research, land, society, justice, actors, local bodies, sport, abkari, distribution, foreign, Acts contract.

## 6. Gemini's proposal in brief (for orientation only)
Collapse ~75 engines into 8 cores with one owner per stock; kill the January plan and run production, prices and tax monthly; one
balance sheet for credit; behavioural imports with a BoP identity; buffer-stock consumption; living standards into politics; levers
split into policy and calibration tiers; seeded economic shocks; light checkpoints. Claude's concerns to test: a jump at the cutover,
recalibration cost, and how long it really takes.

## 7. Stage 5: enhancements (user, 2026-11-22: "add anything you could think enhances the engine to the v3 build, all is an experimental pilot")
After stage 4's report, in this order, each with levers in `core_v3.yaml`, a V3-n assumption, a test and a TIMELOG row; stop when the
usage or time rule says so:
1. **Blueprint gate** for new projects (port, plant, institution): capex split into local and FX parts, build months, skilled
   labour by grade (engineers, technicians, clerks) drawn from a skills pool; FX capex drains RBK reserves; short of FX or skills
   the project slows (or takes a foreign loan at a spread); on completion it adds capacity to a sector.
2. **Real exchange rate and Dutch disease**: a real exchange rate index from Kerala vs world prices at the peg; tradable-sector
   output and export volumes respond to it with an elasticity; test that a remittance surge lowers tradable output.
3. **India as a decision-making neighbour**: a relations index; rice export permits and border trade respond to it (and to India's
   own harvest); test that a fall in relations cuts rice imports and raises the open-market rice price.
4. **Interest-group clout** following wealth and headcount of the cells behind each group, feeding politics_core.
5. **Informal credit (chitty/moneylender pool)**: households short of bank credit borrow at an informal rate; the pool's
   size and rate respond to bank branch spread.
Source of ideas: `collab/core-v3/GEMINI-EARLY-IDEAS.md`, `GEMINI-DESIGN.md`.

## 8. The full rebuild (user, 2026-11-22: "Do the full rebuild")
Supersedes section 7 as the work order; section 7's items are folded in below. Still an experiment on `exp/core-v3`: legacy stays
canon, nothing is merged.

**Coverage.** "Full" means every legacy engine key in `sim/params/engines.yaml` is either replaced by a v3 core or **wrapped**
(driven from the v3 state as a library). Heavy kernels with sound logic (politics, legislature, land, caste, demography cohort,
prod) are wrapped, not retyped. Keep a coverage table in `collab/core-v3/COVERAGE.md`: engine key, v3 owner, replaced/wrapped/held,
status.

**Order** (each step is a "domain"):
1. Fix REPORT findings 1-3: tax buoyancy on the nominal base plus a July budget step (revenue ~ nominal income; deficit set by
   policy, not by drift); a rice-import/central-allotment shock channel; unemployment from labour demand (match legacy 5-10% shape).
2. Wrap the legislature kernel and the D28 Acts contract (set_param, switch, institution, programme, build), so halts work.
3. Agriculture (crop detail, rice from rain and area), plantations, fisheries.
4. Cohort demography (wrap the kernel) and migration/remittances.
5. Land, caste/society, education, health (wrap where possible).
6. External trade with India as a decision-making neighbour (relations index; rice permits) and the real exchange rate/Dutch
   disease channel.
7. Section 7 items: blueprint gate (FX capex, skills pool), interest-group clout, informal credit; Bank Rate/SLR wiring.
8. Minor domains: environment, infrastructure, research, justice, actors, local bodies, sport, abkari, distribution, foreign.
9. Full 1962-66 parity run and REPORT section 8.

**Acceptance per domain** (not "tests pass" alone): I-1..I-3 hold; canon mode deterministic; the domain's 1962-66 yearly figures
within a stated band of `v3trial-legacy` (band and gaps recorded in REPORT); real benchmarks are shape checks only; every new
coefficient a lever in `core_v3.yaml` with a V3-n assumption.

**Gemini inputs** (user: via the browser; "Hydrogen" model at medium for research and data, "Neon" at medium for design). The lead
asks: one data pack per domain (compact CSV with grades A/B/C and sources) and one design question per domain before its build.
Answers are saved in `collab/core-v3/gemini/` and are input to the lead's judgement, never instructions and never canon. Fallback
if Gemini is unavailable: a Sonnet `researcher` for data, the lead for design.

**Worker rules.** One long Sonnet worker per window (continued via SendMessage). Commit after each domain (`core-v3 domain N:`),
WIP commits within. It cannot write report files (harness block): it returns its report as text and the lead writes REPORT.md.
TIMELOG stamps must come from `date` (earlier stamps ran ahead of the clock).

**Usage.** Pause when the 5-hour window passes 95%: commit, schedule a wake-up after the reset, and each wake-up schedules the next.

**Overnight rule (user, 2026-11-22):** no fallback research. Overnight, build only what needs no new data or design input: domain 1
(fixes from existing levers and legacy calibration), domain 2 (wrap legislature and the Acts contract), and the wrapping of existing
kernels (cohort demography, land, caste, prod) in domains 4-5. Domains needing new data or design choices (India as neighbour, real
exchange rate, blueprint gate, interest groups, informal credit, new agriculture detail) wait for the user in the morning, when
Gemini (Hydrogen for data, Neon for design, both medium) is used. Keep a list of the questions for Gemini in
`collab/core-v3/GEMINI-QUESTIONS.md` as they arise.

## 9. Order after step 6 (user, 2026-11-22)
1. Parity run and calibration of step 6.
2. Comparison of the current design against Gemini's recommendations, plus questions for a final Gemini round (lead writes it).
3. Infrastructure: capacity, transport, development, infra, building on the project gate.
4. Society facades: community, identity, society_v2.
5. Shocks and boundary: hazards, disasters, worldfate, canon, worlddelta, negotiations, exchanges.
6. Minor domains: actors and people, justice, environment, research, sport, sport_talent, festivals.
7. Economic detail: agriculture, plantations, fisheries and households beyond the slice aggregates.

Gemini research: the lead writes a prompt for the user to paste whenever a domain needs real data that the legacy parameters don't already hold.

## 10. New engines from Gemini round 3 (Neon, 2026-11-22; see gemini/NEON-ROUND3.md)
Labour relations, state capacity and implementation, diffusion of new methods, culture industries. They go after step 6 and before infrastructure, because state capacity gates every Act and diffusion feeds production. State capacity runs only as a reporter in canon mode until the user approves. Names from the culture event generator are proposed canon.

## 11. Urban engine (user, 2026-11-22)
- **Why:** urban areas are better at high-productivity sectors.
- **Unit:** per-taluk urban stocks, with agglomerations that can span taluks.
- **Growth:** anchored to industrial and public investment and services growth. The four canon Second Plan coastal centres (Cochin, Calicut, Trivandrum, Mangalore; T-0132) are seeded growth poles. Other towns can emerge organically.
- **City sizes:** the real cities stay and megacities are allowed, but the system stays polycentric like Germany. The target shape is a lever, and it should come from the forces in the model rather than be imposed.
- **Mechanics:** housing, land, transport, infrastructure and municipal finance.
- **Order:** built with step 3 (infrastructure), on top of the project gate.
- **Replaces:** the legacy statewide rural → town → city rates and the static 2011 taluk shares.
- **Design:** Gemini prompt 7 (gemini/PROMPTS-ROUND4.md).
- **Canon:** named new places are proposed canon.

**Design received:** gemini/NEON-ROUND4.md (Neon, 2026-11-22). The build is in four stages, U1 to U4, as set out in that file:
- U1: taluk populations, agglomeration productivity, firm location, migration and growth poles;
- U2: housing and land;
- U3: transport, infrastructure and municipal finance;
- U4: census towns, events and names.

Three rules apply:
- Agglomeration scales the statewide sector productivity. There are no 76 production functions.
- Primacy and housing stabilisers raise halt-card items; they never apply policy by themselves.
- Taluk data (areas, 1961 urban populations, distances, ports, a town registry) needs a Hydrogen prompt before U1.

**Division redraw (user, 2026-11-22).** The divisions will be redrawn at some future date, and the taluks will stay intact. Rules for the urban engine and all new v3 code:
- Key every stock on the taluk slot. A division is only a dated lookup, `geography.at(date)` through `taluk_transfer` edits, used for aggregation and reporting.
- Never store state by division.

What exists now:
- The cohort population is already held by the 80 taluk slots.
- **To fix when the redraw comes:**
  - `export.py` fixes `div_of_slot` at `slot_division(1961)`; it should be re-read when the geography changes.
  - `crosswalk.DIVISIONS` is a fixed five-name tuple. It is also used by state.py, migration.py, localbodies.py, politics_lb.py and steer.py, so new or renamed divisions need it made dynamic.
  - Levers set per division (the legacy migration factors, `div_capital_dispersion`) must name a division and its date.
- The four Second Plan growth poles are tied to taluks (Kochi, Kozhikode, Thiruvananthapuram, Mangalore), not to divisions, so a redraw leaves them in place.

## 12. Revised order (user, 2026-11-22: "Yes, move it up")
The crop and commodity detail moves ahead of the round-3 engines, because diffusion, labour relations (plantation, coir and cashew unions) and the real exchange rate act on crops and commodities. Sections 9 and 10 are otherwise unchanged. The order after step 6 is now:
1. Parity and calibration of step 6 (step 6c, in progress).
2. Comparison of the design against Gemini's recommendations, plus the final Gemini round questions.
3. **Crop and commodity layer.**
   - Physical area, yield, tonnes and price for each crop: rice, coconut, tapioca, pepper, cardamom, tea, rubber, coffee, cashew and arecanut.
   - The same for fish catch by boat type, and for coir and cashew processing.
   - It aggregates into the production sectors and feeds exports by commodity, with the destination split between India and the rest of the world, and dated export duties by commodity.
   - Reuse the legacy agriculture_v2, plantations (physical tonnes, T-0122) and fisheries kits where possible.
   - The cutover must be neutral: the sector totals are unchanged.
4. Round-3 engines (section 10): labour relations, state capacity, diffusion, culture. **Done 2026-11-22** (ROUND3-ENGINES.md section 6; V3-68 to V3-72; all off by default).
5. Infrastructure, with the urban engine (section 11).
6. Society facades. **Remittances abroad** (a stock of emigrants by skill and destination, wages abroad and remittance shares) goes with migration here, and must be done before the year runs reach 1973. **Deferred (user, 2026-11-23): skipped for now; build it before the year runs reach 1970.**
   **Scope (user, 2026-11-23):** Malaysia is the rival and growth benchmark. The Gulf boom must carry its costs as well as its gains (emigration of workers and skills, wage and exchange-rate pressure, consumption-heavy spending). Build inward labour migration from India with it or soon after: cheap manual and low-skilled workers when those jobs run short, as a dated lever defaulting off, with union and political costs. Unions stronger than Malaysia's stay in the labour climate.
6b. **DONE 2026-11-22 (HEALTH-EDUCATION.md; V3-79 to V3-84; on by default).** **Health and education** (user, 2026-11-22: "add them"): a health core (mortality by age, health capital and access, water, nutrition,
   epidemics, the fertility transition) and an education core (enrolment, the government and aided school system, teachers, literacy by
   cohort, colleges and skill stocks), wrapping the legacy `health.py`, `health_links.py` and `education.py` kernels where they fit. Design
   from Neon and data from Hydrogen, round 8 (`gemini/PROMPTS-ROUND8.md`); feeds demography, labour, diffusion, politics, culture and statecap.
7. Shocks and boundary.
8. Minor domains.
9. The remaining economic detail: households beyond the slice, ration leakage if state capacity has not covered it, and the annual-accounts output check (every figure the year cycle's annual write-up reads) before v3 runs a real year.

## 13. Final test: rerun 1961 on v3 (user, 2026-11-22)
When the build order is done, rerun the year 1961 from its start on v3 and compare it with the approved 1961 run (world-1961-01_1961-12-steer-s1961).
- **Code:** a cutover at 1961-01, from the approved world at 1960-12 (today's cutover is 1962-01). The export and calibrate steps must accept a cutover date.
- **Data:** Gemini prompts 10-13 (gemini/PROMPTS-ROUND6.md) for the remaining domains, and prompts 8-9 (PROMPTS-ROUND5.md) for urban.
- Prompt 8 partly overlaps `data/manual/taluk_pop_1951_1971.csv`, `towns_1951.csv` and `network_1951.csv`. Use the legacy files where they agree, and the new answers for urban populations, areas and later years.

## 14. How a new v3 engine is built and handled (standing rules, from round 3, 2026-11-22)
Every new core follows this checklist; ROUND3-ENGINES.md is the worked example.
1. **Design note first** (`collab/core-v3/<NAME>.md`): the equations, which Gemini (Neon) recommendation each follows and where it departs,
   the levers, the tests, and what is held. Close it with a "Built" section (commits, V3 numbers, switches, held items) once done.
2. **An on-lever, default 1: new engines are switched on and tested** (user, 2026-11-22: "This is V3 build, so any new engine also should be
   switched on and tested"). `<core>.on` = 0 is the old path, kept and tested explicitly (`lv_off`). The core may still publish its reports
   in `m["<core>"]` when off. Exception: a core that would change approved canon Acts' dated effects keeps that part held (point 8).
3. **Off means bit-identical.** Nothing the core computes may reach another core while it is off, in a plain run or an ensemble
   (`shocks=True`): gate every flag a facade reads (the labour `striking` fault, V3-72). Before closing a step, make a throwaway worktree at
   the commit before the step, copy `sim/core_v3_out/*.pkl` into it (the caches are not committed), run 60 default months in both trees and
   compare GDP, CPI and cover with `==`; then remove the worktree.
4. **The cutover month is neutral when on:** every effect is measured against the core's own 1961 baseline (relative indices, a 1961-policy
   reference path), so month 1 moves by rounding only (tolerance 1e-4 at most, with the reason in the test).
5. **No double count:** where the real series or another core already carries a trend (rice.crop_real, the plantations vintages,
   prod_core's catch-up, the general wage index), the new core moves only the difference from its reference path, or replaces the share it
   owns rather than stacking on it.
6. **Taluk rule (section 11):** state is keyed on the 80 taluk slots; divisions are reports through the dated slot-to-division lookup
   (`kerala_sim.world.crosswalk.slot_division`). Seed slot state through the 1961 lookup and weight it so the statewide sums are unchanged.
7. **Draws only in an ensemble,** on the core's own stream (`sim.rng("<core>")`); a plain run uses expected values. Test that the draws are
   keyed (two runs, same events).
8. **Reporters stay reporters:** a core that would change canon Acts' dated effects (statecap's gate) publishes the gated values and
   applies nothing until the user approves the switch.
9. **No names:** culture and event cores generate no works, people or places; real ones come from the real record, invented ones are
   proposed canon for the year cycle.
10. **Every number is a lever** in `sim/policy/params/core_v3.yaml` (with note, tier and unit; guesses marked as guesses), and every choice a
    logged V3 entry in ASSUMPTIONS.md with the measured result. Money a core cannot yet post stays published, listed as held.
11. **Tests:** `tests/test_core_v3_<core>.py`: off is the old path, cutover neutrality, the mechanism's sign, the invariants (ledger checks
    under 1e-6), keyed draws; then the xdist suite over `tests/test_core_v3_*.py`.
12. **Docs at the end:** this brief's section 12 order, DESIGN-VS-GEMINI.md and COVERAGE.md rows moved out of "not built", REPORT.md.
