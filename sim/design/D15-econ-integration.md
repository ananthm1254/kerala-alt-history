# D15. Economy, households and trade: review and integration plan (proposed, 2026-11-10)

*Numbered D14 until 2026-11-11; renumbered D15 because the approved named-entities design is D14. Commits and run
notes before that date say "D14" for this plan.*

*Status: **proposed**, not approved. Nothing here is built. Asked by the user: "review the simulation engine for
economics, households, trade and provide a plan to make it more integrated, detailed and realistic."*

Evidence is from the code and from the approved 1955 run (`runs/world-1955-01_1955-12-steer-s1955`, December 1955
values). Read in full: `econ/` (pipeline, production, external, households, labour, prices, monthly) and the World
engines `econ`, `econ_m`, `households`, `labour`, `money`, `money_v2`, `rbk`, `ledger`, `commodities`, `firms_agent`,
the deficit and LES kits. Skimmed only: `agriculture`, `plantations`, `development`, `government`, `exchanges`,
`migration`. The test suite was not run for this review.

## 1. How the economy runs today

1. **January:** the annual model (`econ/pipeline.py`) plans the year: capacity by 13 sectors (capital, labour, TFP
   catch-up), prices, the budget. Consumption is the residual of the closure, `C = Yn (1 + remittances − current
   account) − G − I`. Imports are the residual `M = X + C + G + I − Y`. Exports are a fixed share of each sector's
   value added.
2. **Each month:** `econ_m` spreads the plan over the months (season × power × labour days × damage × demand) and posts
   wages, taxes, government spending, exports, imports and remittances to the ledger.
3. **Each month:** `households` splits those incomes over 450 cells and spends them with a subsistence floor, then
   scales the result to the plan's consumption.
4. **December:** the year closes on the plan. From 1956 the three crop sectors take their realised harvest (A-EC-G5).

So the annual plan is the truth and the months are a spread of it. Most of the monthly engines send effects one way
and get nothing back.

## 2. Findings

### A. The loops that do not close
| # | Finding | Evidence |
|---|---|---|
| F1 | **A year's GDP is the January plan** except the crop sectors (from 1956). Strikes, power cuts, bank failures, India's demand, the plantation index and flood damage change the monthly posts, not the year's GDP, growth, income per head or poverty. | `pipeline._crop_scaled` scales `CROP_SECTORS` only |
| F2 | **Household spending is never posted to the ledger.** Wages pile up with households and firms pay from an overdraft. | Ledger, Dec 1955: households hold Rs 727 crore of currency and Rs 514 crore of deposits (GDP is Rs 541 crore; notes in issue are Rs 46 crore). Firms: −Rs 431 crore deposits, −Rs 635 crore currency |
| F3 | **The households' savings buffer is that artefact.** The deposits memo is rescaled each month to the ledger's Rs 514 crore (about Rs 257 a head, close to a year's income), and the floor draws on it. Unmet need is understated. | `households.py` HH-3 rescale; `les_split(…, dep_head)`; unmet need Rs 1.1 lakh in Dec 1955 with 10.8% of persons under the floor |
| F4 | **Consumption is top-down.** The cells' spending is scaled to the plan by `kappa` (1.04–1.07 through 1955). The six-good basket drives no sector's demand and no imports. Saving is whatever is left. | `hh_kappa` by month; `_econ_consumption` |
| F5 | **Trade is two residual rules.** Imports have no composition (rice apart), so prices, incomes, tariffs and investment cannot move them. Exports cannot respond to volumes the physical engines produce. | `external.step`; T-0093 is queued for part of this |
| F6 | **Wage settlements do not move incomes.** The wage bill is a fixed share of each sector's value. Labour's wage indices (coir, cashew, plantations +21% since 1952) reach prices only. The farm wage index (0.925) and minimum wages reach no household. | `monthly.sector_month`: `wage_s = beta × value` |
| F7 | **Investment is a rule, not a decision.** The share is `priv0 + slope × ln(income) + public capital`. The firms engine's spending is read by nobody and is Rs 0.8 lakh a month against about Rs 44 crore a year of investment. Light manufacturing (1,221 units, 36,630 jobs) adds jobs to the unemployment count and no output or exports. Plantation planting, the exchanges and credit do not change the capital stock. | no reader of `firms_agent.spend`; `firms_agent.light` read by `labour` only |

### B. The same number held twice
| Stock or indicator | Owner A | Owner B | Which is published |
|---|---|---|---|
| RBK reserves | ledger and RBK sheet: Rs 51.8 crore | annual model: Rs 22.7 crore | A. But B drives next year's current account in the production closure |
| Domestic public debt | ledger (the government's loans): Rs 2,418 lakh | annual model: Rs 958 lakh | B (1.8% of GDP; A is 4.5%) |
| Poverty | households cells: 40.4% | annual model: 43.2% | B |
| Gini | cells: 0.348 | annual model: 0.303 | B |
| Unemployment | labour: 4.6% | annual model: 5.2% | A |
| Consumer prices | money: 362.0 (1939 = 100) | annual model: its own index, 0.98 | A; B deflates real growth |
| Population | demography | legacy population (0.24% apart) | legacy |
| Remittances, emigrants | annual model's own migration block | demography and the migration engine | annual model |

### C. Detail that is missing
- **Prices:** one index for every place and every good (rice has the open-market premium). No taluk prices (D10 M-1).
  The expectations kit exists and is not used (M-2).
- **Household wealth and debt:** no land by holding size, gold, chit funds or moneylender debt (D10 G-19). The
  Agriculturists' Debt Relief Act 1955 is canon and has no engine effect. Rent is a fixed share by division, so tenancy
  reform has nothing to act on.
- **Class mobility:** the January transitions barely move (387 persons from labourer to worker in 1955).
- **Labour supply:** participation is a fixed ratio to the working-age population. Employment by sector is the plan's.
- **Taxes:** three revenue heads. Indirect taxes fall on firms and reach no household basket. Excise and toddy (G-14)
  are not separate.
- **Banks:** deposits follow the price level, not the flows (A-BK-9, a consequence of F2). No household credit.

## 3. The plan

**Principle:** one economy with one set of books. The physical engines and the agents decide. The ledger records.
The annual accounts are the sum of the months. The annual model keeps what it is good at: capacity (capital, labour,
TFP) and the backtest.

**Rules for every phase** (as the project already works): from a named month only, approved years unchanged; a shadow
run beside the old path first; every number a logged assumption; a fixture test; a `sim-validator` review.

### Phase 0. One owner for every number (small; detail in §6)
- One module, `world/accounts.py`, builds the national accounts from the month's posts: output, incomes, the budget,
  the balance of payments, the stocks. An `accounts` engine publishes them from January 1956.
- The published figure of each stock and indicator is its owner's: reserves from the RBK sheet, domestic debt from the
  ledger, poverty and Gini from the household cells, unemployment from labour, population from demography. The annual
  model's figures stay as check values.
- Phase 0 changes no behaviour. The annual model still uses its own reserves and debt inside its rules until phase 1
  (debt) and phase 2 (reserves) replace those rules.
- The switch moves three published series (poverty, Gini, debt). **A canon display decision for the user**: see §5.

### Phase 1. Close the circular flow
- Post what is missing: household consumption by good to the selling sector, rent, profits and drawings paid out,
  firms' purchases from firms, investment spending, bank lending to households.
- Re-open the ledger in the switch month with a sound money stock: households and firms share the banks' real deposits
  and the notes in issue.
- The deposits memo stops being rescaled. Bank deposits come from the ledger and A-BK-9 retires.
- New invariant: no sector's overdraft grows without a loan behind it.

### Phase 2. Behavioural trade (T-0093, widened)
- **Imports by category:** rice (agriculture, as now); other food; consumer manufactures (the cells' clothing and
  "other" spending × an import content); fuel (a volume on transport and power × the oil price); capital goods
  (investment × an import content); intermediates (the input-output table × output).
- **Exports by commodity:** volume from the physical engines (plantation vintages, coconut, cashew, fisheries, mineral
  sands) less home use, × the world price. Manufactures from the firms engine.
- Tariffs, export duties and quotas as parameters, so trade policy has an effect.
- The balance of payments each month: trade, remittances, interest, aid, loans. The surplus goes to the RBK's reserves
  and, under the currency board, to notes.
- Research first: real 1950s Travancore-Cochin, India and Ceylon trade balance, import mix and reserves.

### Phase 3. Demand-led months, realised years
- Non-traded output each month comes from the cells' spending, government purchases, investment and the input-output
  links. The hand-set demand multipliers shrink to what they truly are (credit, India's demand).
- `kappa` goes. Saving is income less the cells' own spending, and it feeds deposits and the banks.
- The year closes on the realised months for all 13 sectors (A-EC-G5 extended). The plan becomes capacity only.

### Phase 4. Wages and jobs
- The wage bill by sector is employment × the wage. The wage comes from labour: union indices for the organised
  share, the farm wage index for field labour, minimum wages as floors. Surplus is what is left.
- Employment by sector follows output and productivity, so unemployment is measured, not held.
- Participation by age and sex from demography. Class transitions follow the change in jobs by sector.
- Light manufacturing and the large firms become output and exports of their sectors.

### Phase 5. Investment and capital
- Investment is the sum of decisions: public works (development, builds), large firms and light manufacturing (firms
  engine, sized to the sector's capital), plantation planting, housing (household saving) and foreign capital.
- Each is financed: retained profit, bank credit, exchange issues, the Development Fund, external loans.
- Capital by sector accumulates from these. The old share rule stays as a check.

### Phase 6. Household depth
- A balance sheet per cell: land by holding size, gold, deposits, chit funds, debt to moneylenders and banks.
- Rent and tenancy from the land table, so debt relief and land reform act through the model.
- Remittances by the emigrants' home division and community, from demography.
- Prices by place (the transport wedge) and by good. Adaptive expectations for households, firms and unions.
- Tax incidence: indirect taxes on the basket; excise and toddy as their own head.

### Phase 7. Validation
- A target table for the 1950s: trade over GDP, the import mix, the saving rate, the wage share, NSS spending and
  poverty, bank deposits over income. Each phase is checked against it.
- The real-mode backtest (1960–90) rerun with each new block that can run in it.
- Ensemble envelopes for the new series.

## 4. Order
| When | Phases | Why then |
|---|---|---|
| Before the 1956 proposal | 0, 1, 2 | T-0093 is already queued there; 2 is unsound without 1, and 1 without 0 |
| Before the 1957 kickoff | 3, 4 | the largest change in behaviour; needs a year in shadow beside 1956 |
| During 1957–58 | 5, 6 | land reform and the Second Plan need them |
| With each phase | 7 | |

## 5. Decisions for the user
1. **Scope before 1956:** phases 0–2 before the 1956 proposal (recommended), or T-0093 alone as queued.
2. **The published series that move at the switch:** poverty 43.2% → 40.4%, Gini 0.30 → 0.35, debt 1.8% → 4.5% of GDP.
   Recommended: switch in January 1956 with a "new series" note on the 1956 year page; 1947–55 pages stay as approved.
3. **Phase 6 research:** land holdings, household debt and gold need sourced 1950s data (a researcher task each).

## 6. Phases 0–2 in detail

Facts checked on the approved 1955 run before writing this section:
- A post is a **current flow** when it has no `instrument` field and no `capital` flag; every other post is a financial
  leg. With that rule, for every month of 1955:
  - government receipts less payments equal the ledger's `ledger_gov_net_lending_lakh` (to Rs 0.01 lakh);
  - receipts from `row` less payments to `row` (all posts) equal the month's change in `ledger_rbk_reserves_lakh`
    (to Rs 0.01 lakh).
- Households' current receipts exceed their posted payments by Rs 2,100–2,700 lakh every month. That is the unposted
  consumption (finding F2).
- 1955 totals: exports Rs 7,373 lakh, imports Rs 8,308 lakh, remittances Rs 1,000 lakh.

### Phase 0. The national accounts and one owner per number (task T-0094)
**Build**
1. `sim/kerala_sim/world/accounts.py`, pure functions on plain dicts (no World, no random draws):
   - `is_current(post)`: the rule above.
   - `month_accounts(record, channels=None, prev_reserves_lakh=None)`: one month, Rs lakh, in blocks:
     - `output`: value by sector and the total, from `econ_m.sector_month`;
     - `income`: wages by sector, public wages, transfers by kind, remittances, interest received, direct tax,
       households' posted balance;
     - `government`: revenue by kind, spending by kind, net lending, financing (loans by lender, repayments);
     - `external`: exports by sector, imports by payer, trade balance, remittances, interest paid abroad, grants,
       the current account, the capital account, the overall balance, the change in reserves and the residual;
     - `stocks`: reserves, notes, bank deposits and loans, domestic and external debt, from `rbk.sheet` and
       `ledger.balances`;
     - `welfare`: poverty, Gini and the deprived share (`households.month`), unemployment (`labour.month`),
       population (demography);
     - `unclassified`: every post kind the mapping does not know, with its amount (never dropped);
     - `gaps`: what is not posted yet (household consumption, private investment), by name;
     - `sources`: the channel or post kinds behind each block.
   - `year_accounts(months)`: flows summed, stocks at December, welfare as the year's mean and the December value.
2. `sim/kerala_sim/world/engines/accounts.py`: engine `accounts`, phase `close`, after `ledger`. It writes
   `accounts.month` every month and `accounts.year` in December, and posts nothing. Mode: off to 1955, native from
   1956 (so approved replays are untouched).
3. After the merge (Claude, small): `tools/year_annual.py` and the `year-annual` skill read `accounts.year` for
   poverty, Gini, unemployment, debt and the trade lines from 1956; the `state/indicators.csv` mapping gains the
   `acc_*` columns; the stock-owner table (`params/stock_owners.yaml`) names the ledger as the owner of domestic debt.

**Test**
- The current-flow rule on hand-made posts.
- On the committed 1955 run (`months.json`, read only): the two identities above hold for every month; the year's
  exports, imports and remittances match the totals above to Rs 1 lakh; `unclassified` is empty for all twelve months.
- `year_accounts` flows equal the sum of the months.
- The engine: off in 1955 and writes nothing; in a 1956 month it writes `accounts.month` with every block; a saved and
  reloaded World gives the same `accounts.year` as an unbroken run.
- The full suite has no new failures (approved replays unchanged).

**Not in phase 0:** any change to what an engine computes.

### Phase 1. Close the circular flow (task T-0095, after T-0094)
**Build**
1. **Consumption posts.** `households` posts the cells' spending each month: `consumption:<good>`, from `hh` to `firm`,
   with the selling sector from a goods-to-sector bridge (`params/households.yaml`, new, logged). Until phase 3 the
   amount is the cells' consumption as it is now (scaled to the plan), so GDP by spending equals GDP by output.
2. **Profit posts.** The surplus the cells already count as income (HH-1) is posted: `profit:drawings`, `firm` to `hh`.
   Retained profit stays with firms. Rent between households nets out and stays a memo.
3. **Ledger rules.** Legs for the two new kinds in `params/ledger_legs.yaml` (the pay rule, with the cash split for
   households paying in currency).
4. **Re-basing the money stock at 1956-01.** One declared entry, `rebase:money_stock`, moves the artefact out:
   households hold the notes in issue (less the banks' and the treasury's cash) and a share of the banks' deposits;
   firms hold the rest; the difference goes to a named `other_changes` account, so the ledger's invariants hold and
   the correction is visible. One logged assumption for the household share of deposits.
5. **The cells' memo.** From the switch month the deposits memo is not rescaled. A currency memo is added beside it.
   HH-3 becomes a real check: memo totals equal the ledger's household currency and deposits.
6. **Banks.** `money` takes the deposit base from the ledger; A-BK-9 retires.
7. **Debt.** The annual model's fiscal debt is set from the ledger at each close. Before switching it on: check that
   the debt service the government engine already sends (`government.ledger_rows`) is not counted twice with the
   annual model's own interest line.
8. `accounts`: the `gaps` list loses consumption; GDP by spending is published and checked against output.

**Test**
- Households' posted balance (receipts less payments) equals the cells' saving each month (to tolerance).
- Firms' and the treasury's currency and deposits stay within a band of one month's flows without a loan behind them
  (the new invariant); the 1955 overdraft pattern cannot recur.
- Money held by households over GDP is in a sourced band (the researcher finds India's and Ceylon's 1955 ratios).
- I-2 and I-3 hold in every month, with the re-basing shown in its own account.
- A cell with no savings shows unmet need when its income falls below the floor (synthetic), and a run of such
  months triggers distress sales.
- 1952–55 replay unchanged. A 1956 ensemble beside the old path: what moved, by indicator.

**Known effect:** the deprived share itself does not depend on savings, so the politics input does not move at the
switch. Unmet need and distress sales rise.

### Phase 2. Trade from commodity balances; surpluses into reserves (task T-0093, widened)
The total trade balance is income less spending whatever the detail, so import "behaviour" cannot be bolted on by
category alone. The detail comes from **commodity balances**; the level comes from **saving**, and under a currency
board saving has a clear rule.

**Build**
1. **Research first** (researcher): Travancore-Cochin, India and Ceylon in the 1950s: trade balance, import mix by
   category, export volumes and unit values by commodity, reserves over imports, money over income. This becomes the
   target table of phase 7.
2. **Commodity balances.** For each traded good: output + imports = home use + exports.
   - Home use: the cells' basket (rice, other food, clothing, fuel, other), intermediate use (the input-output table),
     investment goods (investment × a capital-goods content), government purchases.
   - Export goods (rubber, tea, coffee, pepper, cardamom, coir, cashew, fish, timber, mineral sands): exports = the
     physical engines' output less home use, × the world price.
   - Import goods (rice, other food, cloth, fuel, machinery, intermediates): imports = home use less home output.
   - Partner split as now; trade with India in rupees (A-EC-G7).
3. **Trade policy as parameters:** tariffs, export duties, quotas and licences shift home prices and home use, so
   they change the balances. The windfall duty moves here.
4. **The closure.** The reserve-target rule (`kappa × (target − reserves)`, on the annual model's own reserves) goes.
   In its place:
   - the RBK sheet is the only reserve figure;
   - the note issue needs foreign-exchange backing, so the public's wish to hold more money as incomes grow is a wish
     to run a payments surplus: planned current account = growth of money demand + any cover the RBK is told to
     build − capital inflows;
   - money printed for the treasury leaks out through imports as now (A-DF8).
   A commodity boom therefore raises reserves and notes; the Stabilisation Fund sterilises part of it.
5. **Monthly balance of payments** in `accounts` by commodity and partner; cover in months on the RBK sheet.
6. The annual model's `reserves` and `notes` become check values.

**Test**
- For every good and month: output + imports − home use − exports = 0.
- The sum of the balances gives the same trade balance as income less spending (the identity).
- Continuity: with 1955 inputs the new rule gives 1955's exports and imports within a stated tolerance; the import
  mix matches the researched 1950s mix within a stated band.
- Responses with the right sign and a sourced size: a 10% rise in the rubber price raises exports, reserves and
  notes; a rice harvest failure raises rice imports by the shortfall; a tariff on cloth lowers cloth imports.
- The change in RBK reserves equals the overall balance every month (already true; kept as a test).
- 1952–55 replay unchanged. A 1956–60 ensemble: the trade balance, cover and notes against the target table.

**Decision the user will be asked in the 1956 proposal:** how much cover the RBK is told to build (the policy part of
the surplus).

## 7. Status and handoff (2026-11-10, Claude)
Branch `builds/T-0087`, nothing pushed. Every change below takes effect from January 1956 only (native mode); 1952–55
are unchanged. Full suite on the merged branch: 1053 passed, one known failure
(`test_calendar.py::test_eligibility_follows_memberships`).

**Done**
| Task | What | Assumptions added |
|---|---|---|
| T-0094 | National accounts from the ledger's posts (`world/accounts.py`, engine `accounts`); `tools/year_annual.py` prints them | — |
| T-0095 | Households' consumption and owners' drawings posted (`consumption:<good>`, `profit:drawings`) | A-FL-1, A-FL-2 (weak) |
| T-0096 | Money stock re-based once at 1956-01 (`rebase:money_stock`); the households' memo no longer rescaled | A-FL-3 (weak, no source found) |
| T-0097 | Read-only: posted government deficit 1,804 against a budget deficit 55 in 1955, head by head | — |
| T-0098 | Research: real trade, reserves and money targets (`research/real-trade-targets-1950s.md`) | — |
| T-0099 | Ration sales and home procurement posted (`sales:ration`, `trade:ration_procurement`) | A-RT9 (weak) |
| T-0100 | Read-only: deposit accounts, holder against issuer; three gaps from the Development Fund's postings | — |
| T-0101 | Development Fund bank-side legs; the three gaps squared inside the re-basing (`rebase:deposit_accounts`) | — |

**What was checked and what was not**
- Only January 1956 has been run with the new behaviour (the run halts on the unset 1956 election). Later months
  rest on unit tests. The first full 1956 run is the real test: watch `acc_*`, `hh_money_drift_lakh`,
  `ration_sales_lakh`, the ledger's `i3_gaps`, `overdrafts` and `negative_stocks`.
- January 1956: government posted balance +43 lakh (was −284); households' posted balance equals the cells' saving;
  deposit gaps zero; I-3 zero. Treasury deposits are still overdrawn (−473); `gov/industry_jv` −25 is older.
- The prediction in §6 that unmet need rises at the switch did not show in month one (1.22, unchanged).

**Open in phase 1** (board row T-0102)
1. The treasury's notes: it now receives notes for the ration and pays wages in notes, while the money engine owns
   notes in issue. Settle with the phase 2 closure.
2. Bank deposits from the ledger: apply the ledger's monthly *changes* to the money engine's deposit base, not the
   level (8,452 against 6,652 would be a 27% jump).
3. Public debt from the ledger (2,418 against econ's 958 lakh): a published series, so the user decides.
4. T-0097's two unexplained items: interest posted 74 against a budget 28; about 150 lakh of budget spending with no
   post. Step 3 of T-0103.
5. ~~The budget deficit for 1955 was quoted as 265 lakh (0.49% of GDP) in §2 and found as 55 in the saved state: not
   reconciled.~~ Settled by T-0104 step 2: 55 is `econ.budget`'s revenue-account deficit; the posted treasury net
   lending is −1,804, of which 1,554.9 is rice imports (−249 without them, the source of the "265"). Quote 55 and
   −1,804 with their names; the 265 is dropped.

**Phase 2** started as T-0103 (`collab/tasks/T-0103-commodity-balances.md`): one long Sonnet session, step by step
(inventory, a read-only balances module, the two budget items), in the worktree `C:\Users\anant\kerala-oc\T-0103`,
branch `sn/T-0103`. The closure (item 4 of phase 2) is not specified yet.

**How work was dispatched** (see the memory notes `lean-dispatch-briefs`, `opencode-dispatch-method`): a task file
with checked facts and named line ranges; one worker kept alive for several steps; the worker commits on its own
branch; Claude reviews the diff, runs the full suite on the merged branch and records the review in the task file.
opencode's free limit ran out on 2026-11-10. Worktrees and branches of T-0094 to T-0101 in
`C:\Users\anant\kerala-oc\` can be removed once this branch is merged to main.

**Decisions waiting for the user** (§5, unchanged): the published-series switch (poverty, Gini, debt) at January
1956; the phase 6 research; the reserve cover the RBK is told to build (for the 1956 proposal).

**T-0103 step 1 (merged, report only; `collab/reports/T-0103.md`; not reviewed in detail by Claude).** 1955: exports
posted 7,373 lakh (13.6% of GDP), imports 8,308 (15.4%), balance −935, remittances 1,000. Ceylon's real shares were
34–42% and 28–39% of income, so the simulated Kerala trades far less than its closest comparator: a finding for the
user before phase 2 is built. Only rice has an import by good; the other 6,667 lakh is one post. Only rubber, tea,
coffee and rice have physical output; home use has no source before 1956. Coconut oil and copra export but are not
on the phase 2 goods list. Next: step 2 (the read-only balances module), to be scoped from the report's list of 11
missing items and sent to the same worker or a new one; then step 3.

**User decisions, 2026-11-10** (logged in `state/decisions.md`)
1. Trade should be of Ceylon's order; the 1955 shares are too low or miss flows. Phase 2 must find what is missing
   (T-0103 step 2 onward) and takes Ceylon's ranges as its target.
2. Poverty, Gini and public debt switch to the new series at January 1956, with the break stated.
3. Reserve cover: as much as possible. An undervalued peg (devaluation later if needed), capital controls, large
   reserves; loosened only in a later period. For the closure this means the "cover the RBK is told to build" term
   is large and standing, and the exchange rate becomes a policy parameter. To be worked out before the build:
   a currency board that devalues, what limits the build-up (home prices, the neighbours' response, imports
   squeezed), and how the surplus is sterilised (the Stabilisation Fund). These go to the user as options in the
   1956 proposal, with sourced sizes from Japan, Korea and Ceylon.

**T-0103 step 2 (merged 2026-11-10; module tests pass; report not reviewed in detail by Claude).**
`world/balances.py` and `params/commodity_balances.yaml` exist, read-only, imported by nothing. Finding that bears on
user decision 1: the only real Kerala total in the files is goods exports of Rs 53.09 crore in 1955-56 (1958 budget
speech), about 9.8% of simulated GDP; the sim already exports 1.39 times that. Lines already coded to switch on in
1956 (rubber's `late` share, eight other lines) take exports to about 22.8% of GDP, still under Ceylon's 34%. Half
the economy has no export line. So "Ceylon's order" is not supported by the real Kerala record and would be an
alternate-history premise (a more open, export-led Kerala), to be put to the user as such. Step 3 not started.

**User, 2026-11-10 (settles the question above).** The real Kerala figure (Rs 53 crore) counts only exports abroad;
real data cannot show Kerala's trade with the rest of India, which for a sovereign Kerala is foreign trade and a
large part of the total. So the real record is a floor, not the target, and Ceylon's order stands as the guide.
Next step for phase 2: size the India trade (rice, cloth, fuel, machinery, consumer goods in; coconut products,
coir, pepper, rubber, tea, fish, timber out) from sourced figures (coastal and rail-borne trade statistics, the
NCAER survey, State Income estimates), check how much of it the sim's partner split already counts (A-EC-G7), and
add what is missing from 1956-01.

## 8. The framework review (2026-11-11) and this plan: one build for each overlap
The review (`collab/reviews/framework-review-2026-11.md`) was written on main without this branch's T-0094 to T-0103.
Where its items and this plan meet, one build serves both; nothing is built twice.

| Review item | What it asks | In this plan | Who builds it |
|---|---|---|---|
| R1 (canon decision inside) | econ's rebuild after a load loses each year's demography inputs (`ext_labour`) | phase 1 (debt from the ledger) and phase 2 (reserves from the RBK) put two more per-year inputs on the model; they would be lost the same way | **T-0104 step 1**: one per-year replay store saved with econ (`replay.json`: crop ratios, labour inputs, debt, reserves), replacing `crop_ratio.json`; seeded once for 1952-55 from the approved Worlds' `econ.check.labour`. On from 1956 (the review's recommendation); the approved 1953-55 growth figures are untouched. The user's R1 decision still stands (note on the year pages or restate) |
| R1.2, R2.2 | a cross-year reload test | needed by every phase 1-2 change | T-0104 step 1 (the test: load 1955 approved, plan January 1956, compare the rebuilt 1955 with the saved `econ.year`; and Jan-Feb 1956 with and without a save) |
| R2.1 | no silent skip of non-plain state in `World.save` | new state in T-0104/5 is plain JSON | not built here (R2.1 is project-wide); T-0104 adds no non-plain state |
| X1 | one canonical source per measure, a manifest | phase 0 built the owner table (`params/stock_owners.yaml`) and the `accounts` engine; poverty, Gini, debt switch at 1956-01 (user, 2026-11-10) | X1's `indicators.yaml` manifest, when built, extends `stock_owners.yaml` rather than starting again. Reserves: phase 2. Export values (the commodities engine against the accounts): phase 2, T-0105 |
| X3 | `world impact`: seeds with and without a change, a table by reading engine | the check every phase 1-2 step needs (the review names T-0093 as the change that needs it most) | **T-0104 step 0**, built first and used for every later step |
| X3 open ends of A-EC-G6/G6b | `prices.world_exposure` and the commodities engine do not see the 1956 export lines; export cess, Stabilisation Fund, RBK not checked | phase 2 exports by commodity | T-0105: exports by commodity are published once and read by commodities, prices and builds |
| X3 open end of A-EC-G7 | two covers (econ's peg rule, the RBK's) | phase 2 item 4 | T-0105: the RBK sheet is the only reserve figure |
| R5 | a switch registry | each new gate here is a `_from` parameter, as now | not built here; the gates added are listed in the task reports so R5 can collect them |
| D1 | save econ's arrays, no rebuild | T-0104 step 1 is review option (a), the small step | D1 later; the replay store is then retired |
| X5 | politics sees growth once a year | phase 3 (realised months) | not here |

## 9. Status, 2026-11-11: phases 0-2 built (Claude)
Branch `builds/T-0087` (rebased on main 2026-11-11), nothing pushed. Full suite 1098 passed, the one known failure.
All from 1956-01; 1947-55 replay unchanged (the econ fixture differs only in 1956-60, checked).
- **T-0104 (phase 1 finished; review X3, R1, R2.2):** `world impact`; econ replay store (A-EC-G8, revised 1952-55
  estimates in `params/econ_revised_1952_1955.json`, dated notes on the 1953-55 year pages); public debt from the
  ledger (A-FL-5) with interest owned by the government engine (A-FL-5b); deposits from the ledger's flows (A-BK-9b);
  foreign service posted as `services:foreign` (A-FL-4); three save/load gaps fixed (development recap, labour).
- **T-0105 (phase 2, absorbs T-0093):** exports by good with prices and volumes, partner on every post (A-TR-1);
  India trade from the port tables (A-TR-2, research `real-kerala-india-trade-1950s.md`); imports by nine goods from
  an `imports` engine (A-TR-3); live balances in `accounts`; trade policy settings, all off (A-TR-5); the closure on
  the RBK's reserves with the user's reserve policy and an `rbk_policy` engine (A-RB-1 to 3); the ration price reset
  to cost (A-RT9b), notes from the RBK (A-RB-4), loans without the same-month multiplier (A-BK-9c), price exposure
  sees the 1956 lines (A-TR-6). Reports: `collab/reports/T-0104.md`, `T-0105.md`.
- **1956 with everything on (10 seeds, test steering, not canon):** exports 23.6% of GDP, imports 25.0%, balance
  -1.4%; import mix food 41%, textiles 14%, fuel 8%, machinery 10%; cover 10.2 months on non-India imports (the RBK
  rule did not fire); currency share 40.5% (Ceylon 36-41).

**Open, for the 1956 run review or phase 3**
1. ~~Money / GDP 15.0%; notes fall 27%.~~ Fixed by T-0105 step 9 (A-FL-6 to 9): the food department now pays for the
   private rice from India, budget heads are posted in full, state-enterprise revenue is posted. 1956 treasury net lending
   -47 lakh (was +802; -215 without the Stabilisation Fund's own +168), within 49 lakh of the budget. Money / GDP 17.2%,
   currency share 36.1%, deposits 6,121 lakh, cover 10.3 months on non-India imports. The budget's own +81 is the ration
   line (forecast 449 at the old issue price; outturn 103 under cost recovery): a fiscal result, left as is.
2. Rubber's export value is about 5 times the real one (plantation unit values, T-0103): India exports look high.
3. Deposits are seasonal (a mid-year dip to about 3,850 lakh).
4. Phase 3 next (demand-led months, realised years for all sectors), then 4-7.

## 10. Phases 3-4 as built (T-0109, 2026-11-12, Claude)
Switches in `params/phase34.yaml`: `shadow_from: 1956` (both blocks compute and publish `phase3.shadow` / `phase4.shadow`, read by nobody), `live_from: 1957` (they drive the economy; 9999 keeps both in shadow and every number equals main's, tested over 60 months). Shared reader `world/phase34.py`. Engines `phase3` and `phase4` (social phase), modes off to 1955 and native from 1956 in `world_modes.yaml`. 1947-56 unchanged bit for bit.

**Phase 3 (A-EC-P3-1 to 5)**
- *Non-traded output each month from the cells' spending, government purchases, investment and the input-output links:* `engines/phase3.py` `Phase3.step`. Reads the month's consumption posts by sector (households), `gov_purchase:budget` posts split by `gov_purchase_shares`, the plan's I split by `invest_shares`, `econ_m.sector_month` exports by sector, and `econ_io.yaml` sales shares turned into coefficients on last month's sector values (sales x V_s / V_j on the plan's values). Sectors: trade, construction, finance and real estate, other traditional, modern manufacturing (A-EC-P3-1; crops, plantations, coir, cashew, fisheries, forest follow the physical engines, public administration follows the budget). Shares are judgement (A-EC-P3-2, weak, no source).
- *Demand multipliers shrink to credit and India's demand:* from live_from `econ_m._channel_multipliers` drops the `io_*` rows of those sectors (A-EC-P3-3); the user-cost, credit-supply and India-growth rows stay. In their place econ_m multiplies the `demand` multiplier by `phase3.month.mult` (lag 1): 1 + pass_through x (gross demand - normal) / the sector's plan month, normal = the shadow year's gross for the calendar month scaled by the plan's growth of the sector's value; clipped to [floor 0.8, capacity ceiling 1.15] (A-EC-P3-4, weak). The plan is thus capacity; the shadow year (1956) defines normal.
- *kappa goes:* `households.step` publishes `shadow_free` (what the cells spend of their own, and the saving) in shadow years and, live, sets `c_econ = None`: consumption is the cells' own (prot + disc), saving = income - spending, feeding the deposits memo and the ledger as before.
- *The year closes on the realised months for all 13 sectors:* `pipeline._crop_scaled` takes all sectors when `pp.realised_all_from` (= live_from, set in `econ.py`) is reached; the ratios are kept in the replay store (13 columns; 3-column years replay as before) (A-EC-P3-5, extends A-EC-G5).

**Phase 4 (A-LB-P4-1 to 6)**
- *Wage bill = employment x wage, employment follows output and productivity:* `engines/phase4.py`. Employment = the plan's workers x (12-month mean utilisation)^elasticity (0.3-0.6, 0 for public administration; A-LB-P4-1, weak); wage = the plan's wage per worker (beta x value / workers) x the labour engine's wage index change since January: `sector_wage_index` (union indices for the organised share, the CPI for the rest; minimum wages are floors inside the units) or `agri_wage_index` for field labour (A-LB-P4-2). `wage_factor` = bill / (beta x value) is applied by `monthly.sector_month` next month; surplus is the rest.
- *Unemployment measured; participation by age and sex:* labour force = population by single age and sex (`demography.N`) x participation rates by band (A-LB-P4-3, weak shape) scaled once to the handover force and counted when the plan arrives (A-LB-12). `labour._unemployment` reads `phase4.month` (employed = the sectors' jobs plus the light-unit jobs) from live_from.
- *Class transitions follow job change:* the households' January transition reads the growth of the worker and white-collar sectors' jobs that phase 4 measures since the last January, in place of the plan's (A-LB-P4-4).
- *Light manufacturing and large firms:* units and firms added since the opening count add output (light: Rs 1,400 a job a year; large: 0.7 x capex) to modern manufacturing and their own sectors through `monthly.sector_month(extra_value=...)`, hence exports at the sector's share (A-LB-P4-5, weak).

**Choices for the user to review** (taken as the simplest defensible option)
1. Demand shares for government purchases and investment (A-EC-P3-2) are judgement; there is no Kerala input-output table or sector purchase table.
2. Output follows the demand deviation rupee for rupee, clipped to 0.8-1.15 of the plan: gives a spending multiplier of 1.28 on non-traded output (test band 1-2); the ceiling and floor are not sourced.
3. Employment elasticities and participation rates are not sourced (A-LB-P4-1, -3); the agriculture wage share is the plan's own (about 50% of value) against 16% in the 1957-58 Kerala accounts (hired wages only): reported, not changed.
4. Large firms add output at 0.7 x capex without extra jobs (their jobs are not counted in employment); light units' extra jobs are.
5. Live 1957 growth falls to 0.8% (1.8% in shadow) because the cells' own spending replaces the plan's scaled consumption and the year closes on the realised months; later years run higher (3.1-3.5%).

## 11. Status, 2026-11-12 (Claude)
Merged to main: T-0108 (section 9 items 2-3: rubber's share A-TR-7, growers paid in notes A-FL-10; `tools/multi_year.py`,
a five-year check) and T-0109 (phases 3-4 as section 10, shadow 1956, live 1957). Reports `collab/reports/T-0108.md`,
`T-0109.md`. Choices taken for the user's review: `collab/reviews/choices-to-review-2026-11-12.md` items 11-19. Next:
phases 5-7, and the export lines once the user rules on item 11.

## 12. Phases 5 to 7: redesigned in D16 (2026-11-13, Claude)
The short text of phases 5, 6 and 7 in section 3 is replaced by `sim/design/D16-econ-phases-5-7.md` (proposed), written
from the 1956 steering run (`runs/world-1956-01_1956-12-steer-s1956`). What changed against section 3:
- **Phase 5** is built around the link from saving to investment: an investment register with its finance, bank credit
  that answers demand, capital by sector from the register. Reason: in 1956 Rs 4,045 lakh of spending (7.2% of output)
  is posted by nobody, households' money rose 22% and bank loans to firms fell.
- **Phase 6** is split into 6A (household balance sheets, credit between households, land and rent, with the reform
  levers built and off) and 6B (prices by good and place, tax incidence, remittances by origin, expectations).
  Decision 3 of section 5 (phase 6 research) is mostly met by `research/gemini/R-HH-3-land-wealth-emigrants.md`.
- **Phase 7** starts first: the target table and its command are step 0, and the rest closes the build.
- Switches in a new `params/phase567.yaml`; default shadow from 1957-01, live when the user rules (D16 section 3).
Build brief: `collab/tasks/T-0113-d16-phases-5-7.md` (one Opus session).
