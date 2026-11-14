# D16. Economy phases 5 to 7: saving into investment, household balance sheets, validation (proposed, 2026-11-13)

*Status: **proposed**, not approved; nothing here is built. It continues `D15-econ-integration.md` (phases 0 to 4 built,
sections 9 to 11) and replaces D15's short text for phases 5, 6 and 7 (D15 section 3). The build brief is
`collab/tasks/T-0113-d16-phases-5-7.md`.*

Evidence: the 1956 steering run `runs/world-1956-01_1956-12-steer-s1956` (r4, reviewed clean, month batch awaiting
approval; phases 0 to 2 live, phases 3 and 4 in shadow), the five-year checks in `collab/reports/T-0108.md` and
`T-0109.md`, and the code. Read in full for this note: `engines/households.py`, `firms_agent.py`, `phase3.py`,
`phase4.py`; the lending block of `engines/money.py`; the year step of `econ/production.py` and `pipeline.close`.
Skimmed: `imports.py`, `exchanges.py`, `builds.py`, `development.py`, `econ.py` (the replay store). The test suite was
not run for this note.

## 1. What the 1956 run shows

### 1.1 The year in one table (Rs lakh; `accounts.year`)
| Line | 1956 | Share of output |
|---|---|---|
| Output | 56,208 | 100 |
| Household consumption, posted | 49,396 | 87.9 |
| Government wages and purchases, posted | 3,230 | 5.7 |
| Exports | 10,671 | 19.0 |
| Imports | 11,134 | 19.8 |
| **Not posted by anyone** | **4,045** | **7.2** |
| Household saving (income less spending) | 1,996 | 3.6 |
| Current account | +558 | 1.0 |

### 1.2 Findings
| # | Finding | Evidence (1956) |
|---|---|---|
| N1 | **Investment is still a rule and is not in the books.** The annual model sets it at 8.13% of GDP (about Rs 4,580 lakh). No post records it, so spending falls 7.2% short of output. | `accounts.year.gaps`; `econ.year.investment_share` |
| N2 | **The decisions that exist are a small part of that total** (about an eighth, if planting ran all year at December's rate). Large firms Rs 77 lakh, state enterprises 8, Development Fund works 224, planting Rs 21 lakh in December. None of them changes the capital stock, which the annual model spreads by its own share rule. | `firms_spend_lakh`; `gov_purchase:development`; `builds.plantings`; `production.step` lines 299-300 |
| N3 | **Saving goes nowhere.** Households saved Rs 1,996 lakh and their money rose from Rs 8,302 to 10,090 lakh (+22%). Banks lent firms Rs 76 lakh and took back 400; they lent the treasury 556. Bank loans fell from Rs 2,167 to 1,907 lakh. | `hh_money_lakh`; posts `bank_credit`, `bank_repay`, `loan` |
| N4 | **So thrift lowers output.** In the five-year check, live phases 3 and 4 give 1957 growth of -0.2% because the cells save 5.8% of GDP and nothing spends it. Claude's reading, not yet tested: with saving lent on to investors part of that fall would not happen, so the 1957 dip (choice 14, accepted) is partly this missing link. Section 4.6 tests it. | `collab/reports/T-0109.md` "What moved and why" |
| N5 | **Money piles up for the same reason.** Money over GDP rises from 17% to 24% by 1960 and reserve cover from 13 to 17 months, with nothing drawing either down. | T-0108 five-year table; choice 12 |
| N6 | **Households cannot smooth a lean season.** Poverty runs from 40.7% (January) to 59.8% (June) inside the year; the deprived share from 10.8% to 24.1%. Total saving is positive in every month, June included (Rs 103 lakh), while unmet need is Rs 45 lakh: cells with money and cells in need never meet. No grain store, no moneylender, no pawned gold, no chit fund. | monthly `hh_poverty_pct`, `hh_deprived_pct`, `hh_saving_lakh`, `hh_unmet_lakh` |
| N7 | **Rent and debt have nothing to act on.** Rent is a fixed share of the tenant cells' surplus by division; distress sales are a 4% rule after three bad months. The Agriculturists' Debt Relief Act 1955 (canon, Act 18) has no engine effect, and canon has only its title and dates, no terms. | `params/households.yaml` `rent_share`, `transitions`; `timeline/1955/09.md` |
| N8 | **One price for every good and place.** The five quintile price indices differ by 0.1% (378.8 to 379.2). Only rice has its own price. | `money.month.cpi_quintile` |
| N9 | **Export credit cannot reach exports** (A-FI-X6): it lowers the hurdle, which moves a firm count, and no firm count moves output or exports. | `sim/ENGINES.md` A-FI-X6 |
| N10 | **Numbers still held twice.** Unemployment: annual model 5.27%, labour 4.34%, phase 4 4.59%. Poverty: annual model 43.6%, cells 49.8% (12-month mean). Gini 0.303 against 0.353. Reserves Rs 27.9 crore against the RBK's 57.3. Bank deposits Rs 4,513 lakh (money engine) against 8,077 in the accounts' stocks (which holders the larger figure counts was not checked). Remittances come from the annual model's own migration block. | `econ.year`; `accounts.year.stocks`; `money.credit` |

Two things already in hand:
- **Phase 6 research mostly exists.** `research/gemini/R-HH-3-land-wealth-emigrants.md` (accepted by the user on
  2026-11-03 for use without a source check) has ownership by size class (Travancore-Cochin 1953-54), leased area by
  division, rent shares, debt and asset mix (rural credit survey 1951-52), credit by lender, and emigrants by
  destination. Missing: Malabar ownership by size class, gold per household, interest rates by lender.
- **Random streams are per engine and year** (`runner.py` line 258), so a new engine does not shift another's draws.

## 2. Decisions taken in this design
1. **The validation harness is built first** (phase 7 step A), because every later step is judged against it.
2. **Phase 5 is rebuilt around the saving-to-investment link**, not only "investment as a sum of decisions": the
   register of investment, its finance, bank credit that answers demand, and capital by sector that follows the register.
3. **Phase 6 is split.** 6A (balance sheets, credit between households, land and rent) is needed for the land and debt
   questions of 1957-58. 6B (prices by good and place, tax incidence, remittances by origin, expectations) is refinement
   and comes after.
4. **Continuity at the switch, behaviour after it.** Each new block is calibrated once so that its first live month
   reproduces the level of the rule it replaces; from then on it moves by its own inputs. No later rescaling.
5. **Every block has its own switch** in a new `params/phase567.yaml` (`shadow_from`, `live_from` per block, the
   pattern of `phase34.yaml`). With every `live_from` at 9999 all numbers equal main's.
6. **The annual model keeps capacity and the backtest.** Nothing here replaces it; its duplicate figures become checks.
7. **Not in this build:** regional accounts by division; saving the annual model's arrays in place of the rebuild
   (framework review D1); inventories; a firm-by-firm model of the named firms (D14).

## 3. Decisions for the user
| # | Decision | Recommended | Alternative |
|---|---|---|---|
| U1 | When phase 5 goes live | **1957-01, with phases 3 and 4**, if the five-year check of section 4.6 passes: one break in the series, and phase 3 without phase 5 carries the fault N4. If the build is not reviewed before the 1957 proposal, 1958-01 | 1958-01 after a shadow year on the canon 1957 run |
| U2 | When phase 6A goes live | 1958-01, after a shadow year in 1957 | with phase 5 |
| U3 | Terms of the Debt Relief Act 1955 | put to the user in the proposal of the year 6A goes live (scale-down, interest cap, who is covered); the lever is built and off | no engine effect |
| U4 | Reserves above target (choice 12) | build a capital-goods import window as a lever, off; propose it in a year proposal | leave as is |
| U5 | Series that will move | investment rate (a realised figure), the monthly swing of poverty and so its annual mean, a new wealth Gini; a "new series" note on the first live year page | — |

**U1 decided, 2026-11-13 (user: "Yes, 1957 if checks pass"):** phase 5 goes live from **1957-01**, with phases 3 and
4, on these conditions, all of them:
1. the tests of section 4.6 pass, the shadow proof included (1947-56 unchanged with the switch on);
2. the five-year check passes as section 4.6 states it (the 1957 dip smaller for the reason in N4, money over GDP no
   longer rising without limit, nothing at a limit);
3. the `sim-validator` review finds no fault that changes a result;
4. Claude has reviewed and merged the branch before the 1957 proposal is written.

If any condition fails, phase 5 stays in shadow through 1957 and goes live from 1958-01; the report says which
condition failed and why. The builder sets `phase5.live_from: 1957` on the branch only after conditions 1 to 3 hold.

U2 to U5 are open. **Until they are decided, the other blocks default to shadow from 1957-01 and live 9999** (no canon
number moves).

## 4. Phase 5. Saving, credit and investment

### 4.1 The investment register
- New `world/investment.py` (pure functions on plain dicts) and engine `investment`. Each month it collects every
  investment decision into one table. A row: investor, asset sector (one of the 13), goods (construction, home-made
  machinery, imported machinery, planting and land improvement), amount, and how it is financed.
- It publishes `investment.month` and `investment.year`, and posts `investment:<investor>` from the investor to the
  selling sector as a **current** flow (no `instrument`, no `capital` flag; rule in `world/accounts.py` `is_current`).
- `accounts` then shows spending equal to output apart from a named residual (stock changes, not modelled), and the
  `gaps` entry for private investment goes.
- Order: after `households`, `firms_agent`, `builds`, `development`; before `imports`, `phase3`, `accounts`.

| Investor | Today | In the register |
|---|---|---|
| Treasury, capital heads of the budget | inside `gov_purchase:budget` and the annual model's `fs.capital` | split the budget post into current and capital by head; asset sector by head |
| Development Fund works | `gov_purchase:development` (Rs 224 lakh) | the same money, labelled investment; asset sector by project type |
| State enterprises | `firms_agent._state_capex` (Rs 8 lakh) | as is |
| Large firms | a January draw x a fixed `capex_lakh` (Rs 77 lakh a year) | keep the decision; size the amount to the firm's share of its sector's capital |
| Light manufacturing | units and jobs, no capital | capital per new unit (Rs a job x jobs), on entry |
| Planting | `builds.plantings.invest_lakh`; the vintage engine | as is; the asset is the vintage engine's trees, so it is **not** added to the annual model's capital (no double count) |
| Farms, small enterprise, trade | none | reinvested surplus: a rate x the sector's drawings, moved by the credit index and the sector's return (`core.r`) |
| Housing | none | new dwellings from household growth and town moves (demography) x a cost, plus repair; paid from the cells' saving and remittances |

- **Calibration** (`tools/calibrate_investment.py`, run once, like `tools/calibrate_imports.py`): the two residual rows
  (small enterprise, housing) are scaled so that the first live year's total equals the plan's investment at that
  year's values, with the split by investor and by goods taken from research R-0113 (section 8). Logged as assumptions
  A-IN-1 onward. The old rule's figure stays in `econ.check`.

### 4.2 Finance
- Each row names its sources: own funds (retained profit, household saving), bank credit, Development Fund or
  Plantation Finance Corporation credit, a share issue, an external loan, the budget.
- **Housing and own-account building are paid from household money.** This is what stops money piling up (N3, N5).
- **Bank credit answers demand.** Loan demand = working capital (a ratio to the borrowing sectors' output) + the
  register's bank-financed rows. Supply = deposits x a ceiling, less the effect of panic, bank capital and the RBK's
  rate, and less what the treasury borrows. Loans = the smaller; the ratio is the credit index that firms and the
  small-enterprise row read. This replaces "loans follow deposits toward the opening ratio" (A-BK-9c) from the live month.
- Share issues on the exchange are posted (households to firms) and counted as finance; today they only lower a hurdle.
- Retained profit: `retained_share_of_value` (3% of value) is already taken out of the cells' drawings; it becomes the
  firms' own funds in the register, so drawings and retentions come from one number.

### 4.3 Capital by sector
- The annual model's capital becomes `K(t+1) = (1 - delta) K(t) + I_s` with `I_s` from the register (asset sector,
  deflated by `P_I`), in place of the spread `K x (r / r0)^mu` (`production.step` lines 299-300).
- Hook: `pipeline.close` already sets `ov["invest_share"]` (line 458). Add `ov["invest_weights"]` (sector weights) and
  use it in `production.step` when present. Both come from `investment.year`.
- **Both go in the econ replay store** (`engines/econ.py`, `replay_*` dicts and `replay.json`, A-EC-G8). Without this a
  model rebuilt after a World load loses them (framework review R1).

### 4.4 Capacity, costs and exports
- Capital in the traded factory sectors (modern manufacturing, cashew, coir) now rises with what firms invest, so
  their capacity and their exports (the sector's export share of output) follow investment. This is the missing
  channel of A-FI-X6: export credit lowers the hurdle, more firms invest, capital and exports rise.
- **Remove the double count.** Phase 4 adds output for large firms as 0.7 x capex (`phase4.py` line 127,
  `large_output_over_capex`). From phase 5 live that row is dropped; light units keep their per-job output only if
  their capital is not added to `K` (choose one path and state it).
- Machinery imports: the `imports` engine's `investment` driver (`imports.py` line 63, the plan's I over twelve)
  becomes the register's machinery row. The content 0.2309 is recalibrated once.
- `phase3` reads investment by selling sector from the register in place of the plan's I x `invest_shares`
  (`phase3.py` line 78).

### 4.5 The lever for reserves above target (built, off)
`params/reserve_policy.yaml` gains `over_target: {mode: none}` with a second mode, a capital-goods import window:
when cover is above target the RBK sells foreign exchange for machinery imports at the peg, which lowers the cost of
the machinery rows by a set share. Off by default; a policy for a year proposal (U4).

### 4.6 Tests and the check over years
- The register: every row has finance summing to its amount; the year equals the sum of the months.
- Accounts: spending = output within the named residual, every month.
- Ledger: I-2 and I-3 hold; no sector's overdraft grows without a loan behind it.
- Banks: loans never exceed the ceiling; a fall in deposits or a panic lowers the credit index and then investment.
- Continuity: the first live year's investment is within 2% of the old rule's.
- Signs and sizes: a 10% rise in household saving, held for a year, lowers output by less than it does with phase 5
  off (the test of N4); a cut of two points in the lending rate raises investment; export credit now raises
  rest-of-world exports (the A-FI-X6 run repeated).
- Reload: a World saved and loaded in mid-year gives the same year, and a model rebuilt in a later January gives
  the same past capital.
- Shadow proof: with `live_from: 9999`, 60 months x 5 seeds equal main exactly (the T-0109 method).
- **Five-year check**, `python tools/multi_year.py`, 5 seeds, phase 5 live from 1957 against off: growth, investment
  rate, capital over output, money over GDP, credit over deposits, cover, unemployment. Pass: the 1957 dip is smaller
  for the reason in N4, money over GDP stops rising without limit, nothing runs to a limit.

## 5. Phase 6A. Household balance sheets, credit, land and rent

### 5.1 The balance sheet
- Each of the 450 cells holds, as arrays beside `dep`: land owned and land operated (acres), dwelling, gold, notes and
  deposits (the present memo, split), chit-fund claims, debt to moneylenders, to banks and co-operatives, to landlords
  and traders.
- Opening (the first shadow month): R-HH-3 figures spread over the cells by class, division and community. Totals
  must match: ownership by size class, leased share by division (Malabar 75-80%, Cochin 40-50%, Travancore 15-18%),
  six in ten rural families in debt, average debt Rs 282 a family, land and buildings 84.5% of assets, bullion 4.8%.
  Each [!] figure used is logged as an assumption (A-HB-1 onward).
- Debts between households stay **inside the cells** as a memo that sums to zero (like rent): the ledger has one
  `hh` institution. Bank and co-operative loans to households are ledger posts with legs in `params/ledger_legs.yaml`.

### 5.2 What a cell does with a surplus or a shortfall
- A shortfall under the floor is met in order: its own money, a loan (bank or co-operative for the few who have
  access, a moneylender for the rest, at a logged rate), gold pawned, then land sold. Unmet need is what is left.
- A surplus goes, by class shares, to: debt repaid, money, housing (the phase 5 row), gold, chit funds, land bought,
  lending to other cells.
- Interest and repayments move income between cells. A land sale moves acres between cells and replaces the 4%
  distress rule (`transitions.distress_*`); class shares change when a cell's land falls below a threshold.
- The household invariants must still hold: every new flow to or from households is classified in the income map
  (`households.py` lines 295-313) or HH-1 raises in a native month.

### 5.3 Rent and tenancy from the land table
- Rent = leased area x yield x the rent share of the division and tenure (R-HH-3: Malabar 50-75% of gross paddy,
  Cochin 50-65%, Travancore 33-45%), calibrated once to the present total, in place of `rent_share` on surplus.
- **Levers, built and off:** a fair-rent ceiling, security of tenure, tenant purchase (a multiple of fair rent in
  instalments), a ceiling on holdings, and debt relief (a scale-down, an interest cap, a moratorium). Each is a
  dated parameter that a canon decision can switch on.

### 5.4 Tests
- Opening totals match R-HH-3 within stated bands; debts between cells sum to zero every month.
- The within-year swing of poverty and of the deprived share is smaller than with 6A off, and total unmet need lower.
- A failed harvest in one division raises borrowing, then gold sales, then land sales, in that order.
- A fair-rent ceiling raises tenant income by the rent cut and lowers owner income by the same; debt relief lowers
  debt and moneylender income.
- The deprived share that politics reads (`households.deprivation`) is unchanged at the switch month, and its
  baseline file is rebuilt or kept by a stated rule.
- Reload gives the same balance sheet. Shadow proof as in 4.6. Five-year check: debt over income, land Gini and
  the tenant share stay inside bands taken from R-HH-3 (rural debt survey 1961-62: 64% of households in debt).

## 6. Phase 6B. Prices, taxes, remittances, expectations
- **Prices by good.** The six goods get their own indices: cloth and fuel from import prices and tariffs, other food
  from harvests and farm prices, housing from construction costs. The quintile indices then differ, and import
  volumes answer prices (the trade policy settings of A-TR-5 gain an effect).
- **Prices by place.** The fixed `settlement_price` becomes a factor by division and settlement from the transport
  kit's price wedge (`kits/network.py`; `rice_price_spread` is published already).
- **Tax incidence.** Indirect tax is split into excise (toddy and arrack as their own head, D10 G-14), sales tax and
  customs. Each falls on its goods and so on the basket; the totals equal the budget's at the switch.
- **Remittances by origin.** One owner: the demography and migration engines give emigrants by home division and
  community; remittances follow them, in place of the annual model's block and the fixed `remit_*` weights.
- **Expectations.** `kits/expectations.py` (built, unused) gives expected inflation to wage bargaining and a real
  rate to the firms' hurdle. One smoothing parameter each.
- Tests: the price index is unchanged at the switch; a tariff on cloth raises the cloth price and lowers cloth
  imports; a rise in excise raises the price index of the classes that buy more of the taxed goods; remittances by
  division sum to the total.

## 7. Phase 7. Validation and one owner
- **A. Target table and command (built first).** `params/targets_1950s.yaml`: one row per indicator with its source,
  band, years and a status of **anchor** (a real Kerala figure the sim should meet) or **guide** (Ceylon and India:
  order of magnitude only; the user's rule of 2026-11-11). `python -m kerala_sim.world targets <run>` prints the sim
  beside each band for a run or an ensemble, and `world check` adds the anchors that fail to `review.md`.
  Rows: trade over GDP, the import mix, saving and investment rates, the split of investment, capital over output,
  the wage share, spending shares and poverty (NSS), deposits over income, the currency share, credit over deposits,
  debt incidence, land shares, the tenant share, rubber and tea volumes.
- **B. One owner for the rest of N10.** Unemployment from phase 4 once live (labour's and the annual model's become
  checks); remittances and emigrants from demography; a line in the year tables that sets the GDP deflator beside the
  consumer price index. `params/stock_owners.yaml` grows into the indicator manifest of framework review X1.
- **C. Stress runs as tests:** a failed monsoon, an export price fall of 30%, a bank run, a strike wave, a 10%
  devaluation. Each has a sign and a size band, and no stock may go negative.
- **D. Ensembles:** `multi_year.py` to 1965, 10 seeds; envelopes for the new series; no ratio (money, debt, capital,
  reserves, household debt) may trend without limit.
- **E. The real-mode backtest (1960-90):** rerun with each block that can run in it; refresh
  `sim/kerala_sim/econ/REPORT_econ.md` (16 of 24 today; choice 18).
- **F.** A `sim-validator` review after phase 5 and after phase 6A.

## 8. Research
| Id | For | What | Where it goes |
|---|---|---|---|
| R-0113 | phase 5 | India and Ceylon in the 1950s: capital formation by investor (public, companies, households) and by goods (construction, machinery); the import share of machinery; credit over deposits and advances by purpose for Travancore-Cochin banks; capital over output | `research/real-capital-formation-1950s.md`, the target table |
| R-0114 | phase 6A | the gaps of R-HH-3: Malabar ownership by size class, gold per household, interest rates by lender, chit-fund subscriptions in the 1950s | `research/real-household-wealth-1950s.md` |
| R-0115 | phase 6B | Travancore-Cochin revenue by head 1950-56 (excise, sales tax, customs, land revenue); retail prices by good | `research/real-revenue-prices-1950s.md` |

Weak figures are used and logged, not chased (the user's rule). A figure not found is a logged judgement.

## 9. Order and gates
| Step | What | Gate before the next |
|---|---|---|
| 0 | Section 7 step A (targets, command); the design note of the step in section 11 | the table prints for the 1956 run |
| 1 | Phase 5: register and posts (4.1), in shadow | accounts close; shadow proof |
| 2 | Phase 5: finance and banks (4.2) | ledger invariants; bank tests |
| 3 | Phase 5: capital, capacity, imports, phase 3 (4.3, 4.4), the lever (4.5) | reload test; five-year check; `sim-validator`; report; then phase 5 live from 1957 if U1's conditions hold (section 3) |
| 4 | Phase 6A (5.1 to 5.3) | 5.4 tests; five-year check; report |
| 5 | Phase 6B | its tests |
| 6 | Phase 7 steps B to F | full suite; final report; choices for the user |

## 10. Traps (each cost time before)
1. **Approved years are bit for bit.** 1947-56 must not move, the 1956 steering run included. New engines are `off`
   to 1956 in `params/world_modes.yaml`; test pins exist in `tests/test_phase34.py`.
2. **The annual model is rebuilt after a load.** Any yearly input given to it must be in the replay store (4.3).
3. **Phase 3's normal demand is the 1956 shadow year**, which holds investment as the plan's I x shares. The
   register's investment must be continuous with it at the switch (the calibration of 4.1), or the reference is
   re-based by a stated rule.
4. **Household invariants raise** in a native month (5.2). **Ledger invariants** need legs for every new post kind
   and an owner for every new stock (`params/ledger_legs.yaml`, `params/stock_owners.yaml`).
5. **Do not rescale to hide a gap.** A level is fixed by one logged calibration; a result that looks wrong is changed
   through an assumption, never the output.
6. `firms_agent.py` line 263 overwrites the assumptions list, so the export-credit ids of line 262 are lost: fix in passing.
7. **The full suite runs in parallel only:** `pytest tests -q -n auto --dist loadgroup` (about 4 minutes). Never single-core.
8. Work in a worktree outside OneDrive (`C:\Users\anant\kerala-oc\T-0113`); the multi-year runs write to
   `C:\Users\anant\kerala-oc\multi-year`, never `sim/runs/`.

## 11. What the builder writes back
Before the code of each phase, a section "As built" at the end of this file (at most 60 lines a phase), as D15
section 10: for each item the module and function, the data read, the parameter and its source, the assumption id,
and "Choices for the user to review". Assumptions go in `sim/ENGINES.md`. Reports: `collab/reports/T-0113.md`
(at most 100 lines a phase).

## 12. Phase 5 as built (T-0113; steps 1 to 3, updated as each lands)

**Step 1 (register, in shadow; commit see report).**
- `params/phase567.yaml` block `phase5` (`shadow_from` 1957, `live_from` 9999 until U1's conditions are shown); loader `world/phase567.py` (`shadow(block, year)`, `live(block, year)`).
- `world/investment.py`: `month_rows(inp, cfg)` (rows: investor, goods, asset sector, amount, finance, payer, seller, `posted_by`), `post_rows` (posts `investment:<investor>`, current flows,
  payer gov / firm / hh, to the selling sector's firms), `summarise`, `merge_months`. Rows: treasury (the plan's capital heads net of what the Development Fund and state enterprises post, A-IN-6),
  development fund (the month's `gov_purchase:development` posts), state enterprises (`gov_purchase:firms_agent`), large firms (the January draw x capex, by sector, from `firms_agent.spend`),
  light manufacturing (new units x jobs x Rs per job, A-IN-3), planting (`builds.plantings.invest_lakh`), small enterprise (a share of the sector surplus x the credit index, A-IN-4) and housing
  (new persons / persons per dwelling x cost x (1 + repairs), A-IN-5). The two last rows are the residual rows scaled by one factor, `residual_scale`, set once by `tools/calibrate_investment.py`
  so that 1957 (seed 1956) totals the plan's investment (A-IN-4b).
- `world/engines/investment.py`: key `investment`, phase `public`, after `development`; `off` to 1956 and native from 1957 (`world_modes.yaml`); publishes `investment.month` (with the rows) and
  `investment.year` (December); posts only when live; state saved in `investment.json`. Schema rows added to `params/schema.yaml`. Households read their posts frm hh (`households.py`: the cells' saving
  falls by them pro rata to positive saving; they are not counted in `already_paid`). Ledger rule `investment:` (pay, cash_payer) in `ledger_legs.yaml`.
- `accounts`: `investment:` kind placed in `expenditure`; from a live month `expenditure.investment` = the register's posts + the Development Fund and state enterprise purchases (reclassified from
  `government`) + the imports engine's machinery; `investment_register` (the register's total) is shown in shadow too; the gap line changes to the named residual.
- `firms_agent`: from live the large firms' capex is no longer posted as `wage:`/`sales:firms_agent` (the register posts it as a purchase of the construction and machinery sectors; their wages are already `wage:private`). Fix in passing (trap 6): the export-credit assumption ids are no longer overwritten.
- `imports`: from live the machinery driver is the register's imported-machinery row x `phase5.imports.machinery_scale` (A-IN-8; calibrated once to the plan's I x content at 1957).
- Choices for the user to review: see `collab/reports/T-0113.md`.

**Step 2 (finance and banks, 4.2).**
- Finance sources: `phase5.finance.sources` (A-IN-9), shares by investor summing to 1, applied in `world/investment.py` `_split`; register `finance` carries own_funds / bank_credit / development_finance / share_issue / external_loan / budget. Housing is 100% household money. Retained profit stays the firms' own funds (the register's own_funds of the firm investors); the 3% retained share of value is not changed.
- Share issues: `inv.share_posts` posts `share_issue` (hh to firm, instrument equity, deposit leg in `ledger_legs.yaml`); households pay it from saving like housing (`households.py` hh_invest).
- Banks (`engines/money.py` `_step_v2`, kit `loan_demand`, `loan_supply`, `next_term_stock`): from the live month loans move 25% of the gap toward min(demand, supply); demand = 3.4% of the borrowing sectors' annual output x (lending rate / 5.5%)^-0.5 + term loans (the register's bank-financed rows, repaid over 60 months); supply = ledger hh + firm deposits x 0.70 x panic, small-bank capital and RBK-rate factors, less the treasury paper the banks hold. The credit index is the fill ratio (loans over demand); `money.credit` also gives `credit_fill` and `p5_*`. A-BK-9c applies only before the live month. A-BK-12 to 12d.
- Tests: `tests/test_phase5_finance.py` (pure: sources, finance sums, supply never above the ceiling and falling with deposits, panic, capital, rate, paper; World: loans within the ceiling every live month; a run on the banks lowers the credit index, then loans, then the small-enterprise row; share issues posted).

**Step 3 (capital, phase 3, phase 4, the lever, 4.3 to 4.5).**
- `inv.close_inputs`: weights, K share and the amount from the register's twelve months to November (the engine publishes `investment.trailing`; econ_m closes the year in December before the engine runs). `engines/econ.py` `_register_inputs`, `replay_invest` (replay.json "invest"), `_put_invest` before a plan or an advance; `pipeline.close` sets `ov["invest_weights"]`, `ov["invest_k_share"]`, `ov["invest_share"]`; `production.step` uses them (K(t+1) = (1-delta)K + I x k_share / P_I x weights; unchanged when absent).
- One path for the double count (A-IN-10): planting and light-manufacturing rows are not added to K (`investment.NOT_IN_K`); phase 4's 0.7 x capex output is dropped in a live month; light units keep their per-job output.
- Phase 3 (`phase3.py`): investment demand by selling sector from the register's rows plus a trade margin (A-IN-11). Imports: the machinery driver was already the register's row (step 1; A-IN-8).
- Lever: `reserve_policy.yaml` `over_target: {mode: none}` (A-IN-12), `inv.window_cut`, `inv.apply_window`; off.
- Lending rate: the reinvested share of small enterprise moves with the lending rate (A-IN-4c).
- Tests: `tests/test_phase5_capital.py`: continuity (register within 3% of the plan's I and GDP within 2%), thrift (N4), a lending-rate cut raises investment, reload (mid-year and a later January rebuild gives the same K).

## 13. Phase 6C. Physical volumes and new land (T-0122, built 2026-11-14; user: "do it together with the volume link")
The user asked whether new land and new capacity raise commodity output. Before 6C, investment raised the plan's capital, so a sector's
value grew with capital, while the physical engines (agriculture, plantations by vintage) produced tonnes that did not agree with it.
New planting added to plantation capital at once, though rubber bears after 7 years. And two kinds of new land grew nothing in any engine:
the High Range colony plots and the land sales' cardamom and pepper acres.

- **Plantations follow physical tonnes (A-PH-1..3).** From `econ_monthly.yaml physical_lead.from` (1957), the crops' share of the sector
  (rubber, tea, coffee, pepper, cardamom: 0.73) is the switch year's plan volume times tonnes over the switch year's same month. Rubber,
  tea and coffee use the vintage engine's no-response tonnes, so maturing trees count. Pepper and cardamom use the 1956 base plus the new
  land. The other 0.27 of the sector keeps the plan. Each crop's export line carries its own factor. The factor is 1 in 1957.
- **New land (A-NL-1..7, `params/new_land.yaml`, `kits/new_land.py`, `builds.new_land` from 1957-01).**
  - The colony plots grow tapioca and hill paddy from 10 months.
  - They plant pepper and cardamom at 12 months, bearing from year 3.
  - The land sales' 16,000 acres of spices are planted at the sales' lag.
  - The food is added to rice_food as output the plan does not hold.
  - About 6,200 families and 20,000 t of tapioca at the end of 1957. By 1965: cardamom 280 t a year (+28% on the base) and pepper
    1,370 t (+5%).
- **Not done (A-PH-4, open).**
  - Rice, coconut and cashew keep the plan's trend: their physical engines have no area or yield trend, so a physical lead would freeze them.
  - There is no processing capacity in tonnes for cashew and coir.
  - Raw-nut imports follow output; they did not bind in the 1950s.
  - The colony food does not yet enter the food balance (rice stock, tapioca substitution).
