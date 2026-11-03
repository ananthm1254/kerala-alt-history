# D13. Household cells v2: income from work and property, a subsistence floor, deprivation

*Drafted 2026-11-03 by Claude, at the user's request ("Yes, design it"), after comparing two Gemini Argon outputs
(`econ_exploration.txt`: an SFC/Leontief engine and "pop" cohorts) with the engines. Status: **Approved by the user 2026-11-03** ("Approve, research can be done later"; T-0082 deferred, timing open). Was a draft for the user's
approval. It builds the cells D1 §2.3 and D5 §6.5 planned and never got.*

## 1. Why

Household income today (`econ/households.py`, A-EC34 to A-EC38) is the economy's total household income cut into
quintile × community shares by an assumed lognormal. Three consequences:

1. **A shock does not land on the people it hits.** A coir bust lowers the total, and every cell loses the same
   share. The Alappuzha coir worker and the Thrissur landowner fall together.
2. **Nobody goes hungry.** There is a poverty count but no budget: no rice to buy first, no savings to run down,
   no point at which a family cannot cover food.
3. **Politics sees hardship only by proxy.** Sentiment gets CPI inflation, and from 1952 `boom_gap` and
   `bust_distress` (T-0079 J1). These are export-sector wage aggregates spread over classes by fixed weights.

Gemini's cohort proposal fits these gaps (income by occupation, a Linear Expenditure System, dissaving,
deprivation feeding militancy). The rest of its two outputs is already in the World or would make it worse; see §9.

## 2. The cell

**Cell key = division (5) × settlement class (3) × community (5) × class (6) = 450 cells.**

| Axis | Values | Owner today | Why this axis |
|---|---|---|---|
| division | the four divisions and the Islands | econ regions | econ's region axis; prices and harvests differ |
| settlement | rural, town, city | demography `N` | migration moves people here (T-0063); urban prices and jobs differ |
| community | savarna, avarna, bonded, Christian, Muslim | demography, politics | politics' community axis; land and job access differ |
| class | owner, tenant, labourer, worker, middle, business | politics `CLASSES` | politics' class axis; it sets **where income comes from** |

The key is the join of the axes the engines that use it already have, so there is no new crosswalk. Politics
reads cells by (seat → division, community, class). Demography gives the headcount by (division, settlement,
community). Econ's 15-cell split (quintile × 3 communities) becomes a **derived view** of the 450 cells, as D1 §2.3
intended, so `econ` keeps its outputs and its backtests.

**Within a cell** income is lognormal with log-sd σ_k by class (A-HH-3). The lognormal stays for spread inside a
cell only, so it is no longer what drives the economy-wide distribution. Gini and the poverty head count come from
the mixture of 450 lognormals.

**Headcount.** N_cell = demography's persons (division, settlement, community) × the class share. The class share
comes from politics' `class_shares` (by seat, population-weighted to division × settlement). Class share is
adjusted toward the 1951 livelihood classes as the anchor (§7, D-HH-1). Class moves (labourer → worker,
tenant → owner after a land reform) are a transition matrix applied each January (§5.4).

**Emigrant households.** A cell's share of households with a member abroad is e_cell. It comes from `abroad.N`
by origin division and community (D1 §2.4), with class weights (A-HH-6). Remittances go to those households.

## 3. Income: from the flows econ_m already posts

Each month the households engine reads the posted flows. It does not compute income of its own, so it cannot
create money.

| Income | Source (already in the World) | Cells it goes to | Map |
|---|---|---|---|
| private wages by sector | `econ_m.sector_month[s].wage_lakh` | worker, labourer (agricultural sectors), middle (finance, trade) | **sector × class employment matrix E[s, k]**, by division (A-HH-1, D-HH-2) |
| organised wage settlements | `labour.month` unit wage indices | the worker cells of that sector | multiplies E's wage per head for the unit's sector |
| agricultural wages | `labour.month.agri_wage_index` | labourer | rice and coconut wage bill share |
| public wages | econ's public wage bill (econ_m budget release) | middle (teachers, clerks), worker (PWD, transport) | budget head × class (A-HH-2) |
| operating surplus by sector | `surplus_lakh` | owner, tenant (land sectors), business (trade, manufacturing), owner-business (plantations) | **sector × class ownership matrix O[s, k]**, with the tenant's share net of rent |
| rent | the tenant cells' rent | owner | rent share of the gross produce of tenanted land (A-HH-4); land reform changes it |
| transfers | `transfer:*` posts (pensions, relief, ration subsidy) | by programme target | the policy catalogue's target field |
| remittances | `transfer:remittance` | e_cell share of each cell | A-HH-6 |
| interest | econ's interest passed through | by deposit holdings (§5.2) | |
| direct tax | the income tax head | cells above the exemption, from the lognormal tail above the threshold | exact under the lognormal |

**Invariant HH-1.** Σ cells income = econ's household income for the month (A-EC38). The difference is retained
profit, which goes to firms. Checked every month, with a strict raise from the native month, as I-5/I-6 are.

## 4. Spending: a Linear Expenditure System with a floor

Six goods: **rice, other food, clothing, fuel and lighting, housing and services, other** (the NSS group split
that the 1950s rounds report; D-HH-3).

For a cell with income per head y and prices p (rice price from `agriculture`/`money`, the others from
`money_v2` sector prices, with the transport wedge for the division's towns):

- subsistence cost  s = Σ_g γ_g p_g  (γ per head, from the lowest NSS deciles of the 1950s, A-HH-7);
- spending  c = s + β_k (y − s) + smoothing (A-EM1's rule, kept);
- by good  x_g = γ_g + (b_g / p_g)(c − s), with marginal shares b_g by class (Engel's law: food's b falls as y
  rises).

Below the floor:

- the **deprived share** of a cell is the lognormal CDF at s: F(s; y, σ_k). This is the share of its people whose
  income does not cover the subsistence basket. It is exact and needs no individual agents (Gemini's "log-normal
  trick", applied to the floor rather than to the tax line);
- the deprived share draws down the cell's deposits (§5.2) at most to zero. The shortfall left is **unmet need**
  (Rs lakh and calories). That is the deprivation measure.

**Invariant HH-2.** Σ cells consumption = the consumption that econ_m and the ledger post. Phase 1 (§6) only
*distributes* econ's consumption across cells and goods, so HH-2 holds by construction. Phase 2 lets cell saving
set next year's aggregate consumption through econ's plan, with the plan reading last year's households record
(lagged, as econ_plan reads the ledger now). The closure stays as it is within the year.

## 5. Stocks and movement

### 5.1 What the engine writes
`households.month`: by cell, N, income per head, consumption per head, food share, deprived share, unmet need,
deposits. Indicators: poverty head count, Gini, food share, the number of deprived people. All of these by
division and community for the year pages.

### 5.2 Deposits by cell
The ledger keeps one household deposit stock (`hh` main, `ledger_legs.yaml`). The engine keeps a **memo split** by
cell. It starts from a wealth share by class (A-HH-5; D10 G-19 later adds gold and chits). The rule:
**Invariant HH-3**: Σ cell deposits = the ledger's household deposits. The memo never posts, so the ledger stays
the one owner (`stock_owners.yaml`).

### 5.3 People move, money moves with them
When migration (T-0063) moves persons rural → town, each class cell moves its share of deposits with them
(Gemini's "proportional slice of savings_pool"). Deaths and births change N and leave deposits in the cell.

### 5.4 Class transitions (January)
A Markov matrix T[k → k'] by division and community, built from the drivers. The terms:

- **labourer → worker**: modern-sector job growth (econ's workers by sector) over the labourer pool;
- **tenant → owner**: land-reform events (the policy catalogue), otherwise ~0;
- **owner → tenant or labourer**: distress sales, when a cell's unmet need lasts 3+ months (A-HH-8);
- **any → middle**: matriculates entering public and private white-collar jobs (the educated queue's absorption,
  `econ/labour.py`);
- **into the queue**: literates who do not get one remain in their class and add to the `jobs` grievance by
  education (A-HH-9).

The class shares this gives replace politics' fixed formula from the native month. Politics reads
`households.class_share` (D-HH-4).

## 6. Into politics

A new sentiment input **`deprivation[c, k]`** (by division) is the deprived share above its 1951 level. It feeds
the grievances on the same lines as `bust_hurts`:

- `prices`: through the share of income spent on rice when the rice price rises;
- `wages`: through the fall in real wage income per head;
- `jobs`: through the educated who are in the queue.

A new `land` term comes from distress sales. Coefficients are A-HH-10, set so that a 1952-sized wage fall gives the
same grievance as `bust_distress` gives now (a continuity check, not a fit).

**Double counting.** `bust_distress` and `boom_gap` measure the same thing more crudely. From the native month,
D-HH-5 proposes that deprivation replaces `bust_distress`, and `boom_gap` stays (it is about inequality seen, not
hardship).

## 7. Data and calibration

| Need | Source | Status |
|---|---|---|
| D-HH-1 class shares 1951 (R-HH-1..3 accepted by the user without a source check, 2026-11-03) | 1951 census livelihood classes I–VIII: Malabar is in `research/gemini/R-B-X-part2.md` (its totals do not add up, flagged); Travancore-Cochin census 1951 Part II-A | R-HH-1 (2026-11-03): T-C district classes and Malabar rows, all [W], no URLs; Malabar conflicts with R-B-X. **Needs a verified table** |
| D-HH-2 sector × class employment E | 1951 livelihood sub-classes; 1961 census industrial categories (B-IV) as a check | R-HH-1: 1951 SSP by industry and district, 1961 categories, [W] with arithmetic errors; **no sector × class cross-tab** |
| D-HH-3 the basket: γ, b by group | NSS rounds 1950s (Travancore-Cochin / Kerala consumer expenditure by fractile group); NSS 27th–28th rounds (1972–74) for the backtest | R-HH-2: item shares by fractile, NSS 8th, 16th, 27th, 28th, 32nd; LES parameters (Radhakrishna–Murty, Ray); Panikar basket; all [W], some means do not add up |
| ownership O, rent share | Kerala land reform studies; the agricultural census 1970–71; ILO/CDS Kerala studies (1975) | R-HH-3: NSS 8th ownership, 1970–71 census size classes, rent shares by region, [W] |
| wealth by class | RBI All-India Rural Credit Survey 1951–52; All-India Rural Debt and Investment Survey 1961–62 | R-HH-3: indebtedness, assets by class, deposits by holder, [W] |

**Backtest (real mode, BT-HH).** The checks are against values in the research, not ones made for this doc:
- Kerala rural and urban poverty, 1973–74 and 1977–78 (Planning Commission series): head count within 5 points;
- NSS food share by fractile, 1972–73 to 1983: within 5 points;
- Gini of consumption from the NSS rounds: within 0.03;
- the 1951 livelihood classes, reproduced as the starting state.

A **research packet** (one `researcher`, sourced to `research/`) collects D-HH-1 to D-HH-3 before the build.
These were not checked here. Any figure above is only a target to look up.

## 8. Build plan

| Task | Content | Done when | Who |
|---|---|---|---|
| T-0082 | Research packet D-HH-1..3 (Gemini prompts R-HH-1..3 in `research/gemini/PROMPTS-households.md`, run by the user) | condensed files in `research/gemini/R-HH-*` | the user (Gemini), then a Haiku `scout` for intake |
| T-0083 | `world/engines/households.py` + kit `world/kits/les.py`: cells, income map, LES, deprived share, deposits memo, HH-1..3, tests | invariants hold over a 1952–53 replay; flat inputs reproduce econ's 15-cell view to 1e-9 | Sonnet subagent (a longer build) |
| T-0084 | Class transitions, the politics input `deprivation`, `bust_distress` handover, the econ 15-cell view derived | 1952–53 shadow: politics' seat results within the ensemble band of the approved runs | Claude |
| T-0085 | BT-HH in real mode, `sim-validator` review | backtest report in `backtests/REPORT_households.md` | Claude + `sim-validator` |

**Modes (D7, D11 R2).** Off to 1951. **Shadow 1952–53** (approved years: it writes its records, and nothing
reads them, so approved canon is unchanged). **Native from 1954-01**, if the user approves after the shadow
comparison. Phase 2 (saving into econ's plan) waits for a later v2 switch.

**Cost.** 450 cells × 6 goods per month in numpy is a few thousand numbers. It should add well under 0.1 s to a
simulated year (the 1953 steer is 4.0 s).

## 9. What we do not take from the Gemini outputs, and why

| Proposal | Why not |
|---|---|
| SQLite store, Pydantic, Polars, Rust | Runs are JSON/npz under `runs/<id>` with git and run ids; branching is a World copy. The tables are small, so the switch would cost a lot and buy nothing |
| Tâtonnement price clearing | Under the peg, tradables are world-priced. Non-traded prices are closed-form (A-EC20), so iteration would only add the oscillation Gemini itself warns about |
| SOE / private / foreign pool per sector with full balance sheets | Already in `firms.py` (owner split) and `firms_agent` |
| Region × occupation × education × culture grid (1,500–3,000 rows) | Education is kept out of the key. It sits in demography and the educated queue, and joins through `crosswalk.py` when needed. With it the key would be 1,800 cells and mostly empty in 1954 |
| A global money-leak identity test | The ledger's legs, owners and I-5/I-6 already do this, more strictly |

## 10. Decisions for the user

1. **Approve the design** (the cell key, the LES, the deprived-share measure, the shadow-then-native plan).
2. **D-HH-4:** households owns the class shares from 1954, and politics' formula is retired. *Recommend yes*: one
   owner per stock.
3. **D-HH-5:** deprivation replaces `bust_distress` from 1954. *Recommend yes*, after the shadow check in T-0084.
4. **Timing:** build before the 1954 cycle (adds about one session of research and build), or run 1954 on the
   current engine and switch in 1955. *Recommend before*: 1954's figures would otherwise need restating later.

None of this is canon. The 1952–53 approved figures do not move. From 1954 the poverty, Gini and grievance
figures will differ from what the old engine would have given, and the year proposal will say so.
