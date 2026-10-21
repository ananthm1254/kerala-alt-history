# Kerala economic engine (`kerala_sim.econ`): design

Status: **DRAFT for the user's approval** (2026-10-21). Nothing here is built yet. The research behind it is in
`RESEARCH.md` (merged from `research/01–05`), the variable catalogue is `simulation-points.csv`, and the review of the
existing pieces is `research/00_gap_analysis.md`.

---

## 1. Summary of the choice

One engine, one state, every economic account. The parts are:
- **An accounting core.** A social accounting matrix that is also stock-flow consistent. Every flow has a payer and
  a payee, every stock is the previous stock plus flows plus revaluation, and every regional sum equals its
  national total. These identities are checked at every step and raise an error when broken.
- **A structuralist small-open-economy closure**, chosen because it is what decides the encyclopaedia's numbers:
  - **Tradables** (crops, plantations, fish, minerals, coir, cashew, exporting manufactures, IT, tourism) are
    supply-determined at real world prices × the exchange rate × tariffs.
  - **Non-tradables** (construction, trade, transport, real estate, most services) are demand-determined through
    the input–output matrix and household spending.
  - Under the peg, the price of non-tradables carries the real exchange rate. That one mechanism gives Kerala's
    consumption-led, remittance-financed growth and its Dutch-disease squeeze on farming and traditional industry.
- **Growth through catch-up.** Each sector's productivity closes part of its gap to a frontier (India's or the
  world's) every year, at a rate set by schooling, openness, infrastructure and the policy regime. This
  generalises `macro.py`'s relative-to-India channels.
- **Separate sub-models only where they change an answer:**
  - three-season rice (the existing `economy_m`);
  - planting cycles for the tree crops;
  - a Schaefer fish-stock model with mechanised effort;
  - gravity trade with an India border effect;
  - a Gulf-demand migration stock with network recruitment;
  - a labour market with educated unemployment queueing for formal jobs (Harris–Todaro);
  - Bass diffusion for new technologies;
  - K1 hazards for strikes, bank runs and balance-of-payments crises.
- **Representative groups, not microsimulation:**
  - households as 10 deciles × 3 communities × urban/rural in every region;
  - firms as size classes by sector, plus the named business groups and state enterprises that `firms.py` already
    tracks.
- **Region and draw are array axes.** The same code runs at kingdom, division, district or taluk resolution, and runs
  1 draw or 10,000.

**Not built:**
- **A full CGE.** Its equilibrium closure fights the historical demand-led story, and a Kerala SAM exists only for
  scattered benchmark years.
- **A full agent-based model.** At 30 million agents its cost buys no answer the encyclopaedia needs.
- **A quantitative spatial equilibrium model** with bilateral commuting. There are no taluk trade data to identify
  it. Regional allocation uses location quotients plus a logit migration rule instead.

**The divergence ledger is a configuration, not a patch.** The engine has a **real-Kerala mode** with:
- central transfers on;
- the Indian rupee;
- India's tariffs, with no border effect inside India;
- real Kerala's 1956 territory;
- real initial conditions.

It also has a **sovereign mode**, which is canon. Every difference between the two modes is a named switch in
`params/econ_ledger.yaml`. Backtests run in real mode on real inputs. Canon runs in sovereign mode. This is how
`macro.py` already treats its differences from India, applied to the whole economy.

## 2. Departures from the brief (and why)
| Brief | Design | Why |
|---|---|---|
| "consider SAM, CGE, ABM…" | SAM/SFC core plus structuralist closure; no CGE, no ABM | §1. CGE and ABM change no published figure enough to justify their data and compute needs |
| Labour force by age from the demography cohorts | The engine splits demography v1's division × community totals by age, sex and education from real census age tables until demography v2 exists (logged A-EC-L1) | demography v1 has no ages |
| Regions reconciled by RAS | Mostly avoided by construction: regional quantities are computed bottom-up and summed. RAS is used only where a sub-model allocates a national total (trade by partner, emigrant destinations), and every adjustment factor is logged | Bottom-up sums cannot drift, so there is less to reconcile |
| Islands as a level | The islands (Amindivi and the Laccadives, canon Kerala since 1794–99) are missing from the 76-taluk geography. Proposed: add them as a 77th unit through the geography change log | Needs approval, because the geography is shared with politics |
| A 1948–2026 taluk run | Runs as a **test projection**, never canon. Canon advances one approved year at a time | Canon belongs to the user |

## 3. Dimensions and state
| Axis | Size | Notes |
|---|---|---|
| D draws | 1 (canon) to 10,000 | always the first axis |
| R regions | 1, 4 divisions, ~15 districts, 77 units | chosen per run; units → region by an aggregation matrix built from `politics/geography.at(year)` |
| S sectors | 30 | SP01–SP30 in the catalogue (4 rice and food crops, 6 plantation and tree crops, livestock, fisheries, forestry, 2 mining, 5 traditional industries, 1 modern manufacturing with 8 branches as a sub-axis, construction, utilities, trade and hotels, transport, finance, real estate, public administration, education and health, IT and business services, other services) |
| H household groups | 60 per region | 10 deciles × 3 communities × urban/rural; caste enters through the avarna share of each cell (society engine) |
| I institutional sectors | 8 | households, private non-financial corporations, state enterprises, private financial corporations, Reserve Bank, central government, local bodies, rest of the world |
| C commodities | 22 | traded goods: rice, other food, coconut products, rubber, tea, coffee, pepper, cardamom, cashew kernels, raw cashew, coir, marine products, mineral sands, textiles, chemicals and fertiliser, rubber goods, paper, engineering, electronics, petroleum, gold, other |
| P partners | 9 | India South, rest of India, Ceylon/Sri Lanka, Gulf, UK and Europe, US, USSR/Russia, East Asia, rest of the world |
| Labour cells | 11 ages × 2 sexes × 3 communities × 4 education levels | per region |
| Vintage | 8 | capital vintages, carrying technology level |

**Memory.** At taluk level with 1,000 draws the largest arrays are capital by vintage (D·R·S·V, about 75 MB in
float32) and labour (D·R·264 cells, about 80 MB). The whole state is about **0.5 GB at float32**, and fits with room
to spare (measured numbers in §9).

**State container.** `EconState` is a dataclass of named arrays, each with a dimension tuple and units. It can save
to and load from `.npz` plus a JSON header, as the engine contract requires (`state_YYYY-MM.json` points to the
`.npz`). The backend module `xp` is either numpy or torch.

## 4. Modules and equations
Notation: subscripts r region, s sector, h household group, c commodity, p partner, t year. World inputs are
marked ⟨W⟩ and come from `sim/data`. Policy levers are marked ⟨P⟩ and come from `params/econ*.yaml` or shocks.

### 4.1 World block (`world.py`)
Real series, the world's fate, read and never simulated:
- commodity prices P^W_c (Pink Sheet from 1960, older sources before);
- India's GDP growth, wholesale and consumer prices, bank rate, and INR/USD;
- oil price, Gulf oil revenue and Gulf non-national employment;
- world and Indian tourist demand;
- the US frontier for TFP (PWT).

Each series has a quality flag, and gaps are interpolated with a logged method.

### 4.2 Production (`production.py`)
Capacity in each region and sector:

    Y*_rst = A_st · a_rs · K_rst^α_s · L_rst^β_s · Land_rst^(1-α_s-β_s)

- `a_rs` is a regional productivity factor, fixed at its base-year value from location quotients (Census 2011
  workers by taluk, district income) and then evolving with regional infrastructure.
- Land enters only for the crop, plantation and forestry sectors.

**Catch-up TFP.** In the equation below:
- the frontier F is India's for most sectors and the world's for IT and exporters;
- `h` is mean schooling years and `open` is the trade share;
- `infra` is the public capital stock per head relative to India;
- `ρ_regime` ⟨P⟩ is the planning, licensing or liberal regime.

`macro.py` v1 is the special case with one sector and F = India.

    Δln A_st = g^F_st + λ_s · (ln A^F_st − ln A_st) · (1 + θ_h·(h_t − h^F_t)) · open_t^ω · infra_t^ψ · ρ_regime + ε_st

**Tradables (supply).**
- Output is `Y = u · Y*`, with utilisation `u` responding to the producer price relative to cost (Nerlove, with
  elasticity η_s).
- For tree crops, area is a stock: planting responds to the expected price with a lag, and tapping starts after a
  maturity of 6–7 years (rubber) or 3–5 years (coconut, pepper).
- Rice runs monthly in the existing three-crop model, scaled by an area stock that evolves annually through the land
  allocation logit (AG01).
- Fish catch is `C = q · E · B`, where `B` follows `dB = rB(1 − B/K_cap) − C` and effort `E` follows mechanisation
  (Bass) plus profits.

**Non-tradables (demand).** The output vector solves the input–output system:

    x = A_N · x + f_N(Y^d, remittances, G, I)

The technical coefficients come from India's input–output tables (1968–69 onward), interpolated between table years.
The regional matrix is the national one with regional supply shares; trade between regions in non-tradables follows a
gravity rule on road distance. Non-tradable prices move as

    Δln P^N_r = κ · ln(x_r / Y*_r) + Δln unit cost_r

which also produces regional price levels.

**Fixed point.** Income depends on non-tradable output and vice versa. The engine iterates 3–6 times, until the
change in national GDP falls below 1e-6. The solve is vectorised over draws.

### 4.3 Prices (`prices.py`, monthly where marked)
- **Traded goods (M):** `P_c = P^W_c · e · (1 + τ_c) · margin`. For goods from India, the India price is used with
  the border-effect wedge.
- **CPI by class and region (M):** the CPI aggregates traded and non-traded prices with **class-specific** weights
  from the household Engel system:

      CPI_{h,r} = Σ_k w_{h,k} · P_{k,r}

  The weights are re-estimated every five years, as statistics offices rebase.
- **Monthly sequencing:** the monthly price block in `economy_m` (India wholesale pass-through plus the rice premium)
  is kept for 1947–48 exactly. From 1949 it becomes the general monthly price rule: traded prices from the monthly
  world and Indian series, non-traded prices by Denton interpolation of the annual path, and the rice premium from
  the food balance.
- **Derived:** gold, land and housing, a share index, PPP against India and the world, and the real exchange rate.

### 4.4 Labour (`labour.py`)
**Supply.** Labour supply in each cell is population × participation. Participation is a logit in age, sex,
schooling, household income and the formal-job queue. Women's participation responds to schooling and job
availability; it is the real Kerala puzzle and is calibrated on census and NSS data.

**Demand.** Labour demand in each sector and skill level is `L^d_rs = Y_rs / (labour productivity)`, split
formal/informal by sector and firm-size class.

**Clearing.**
- The informal wage clears the informal market, with a floor at the agricultural marginal product (Lewis).
- Formal wages follow bargaining rounds: indexation to the CPI, plus a share of productivity growth, plus union
  strength × the strike threat (K1 strike hazard), with minimum wages ⟨P⟩.
- Harris–Todaro queueing: schooled workers queue for formal and public jobs while the expected formal wage exceeds
  the informal one. This gives **educated unemployment**:

      u_e = 1 − (formal openings + informal take-up) / educated supply

- Outputs: open, educated and disguised unemployment; wages by sector and skill; union density; and strike drivers for
  the K1 hazard.

### 4.5 Households (`households.py`)
**Income.** Income for each group and region is the sum of:
- wages (by the group's labour cells);
- mixed income (farm and own-account, by land holdings after tenancy reform);
- property income (by asset holdings);
- remittances (by the share of the group's households with an emigrant);
- transfers (pensions, the ration subsidy).

**Spending.** Consumption follows a linear expenditure system over COICOP divisions, with subsistence quantities
anchored on NSS Engel curves. Saving is the residual. It is allocated to deposits, gold, land and housing, chit funds
and debt repayment by group-specific portfolio shares. Debt comes from moneylenders, chit funds, co-operatives and
banks.

**Outputs:** poverty, the Gini, calorie intake and wealth. Deciles are kept by re-ranking cells: each year the
group-level incomes are re-sorted into deciles and mass is reallocated, so movement between deciles is tracked
approximately.

### 4.6 Firms (`firms2.py`, extends `engines/firms.py`)
- **Size classes and named groups.** Each sector has firm size classes, with Pareto-tailed counts per sector from
  the Economic Census. The named Kerala business groups (the 469 groups of 1947, canon names), the state enterprises
  and the foreign firms are kept individually.
- **Investment:** `I = K · (δ + accelerator · Δln Y^e + profit-rate term) · credit factor` ⟨policy multipliers⟩.
- **Entry and exit:** K3 founding (Poisson by sector, driven by profit, credit and the technology wave); exits by a
  failure hazard.
- **Profits and dividends:** state-enterprise profits feed the budget; nationalisation and privatisation enter only
  as policy shocks.
- **Listed firms:** a share index from listed firms' profits and the interest rate.

### 4.7 Money and finance (`money.py`)
- **The Reserve Bank's balance sheet (M):**
  - assets: foreign reserves, government securities, loans to banks;
  - liabilities: notes, bank reserves, the government's deposit.
- **Under the peg:** ΔReserves = BoP overall balance, and base money follows unless sterilised ⟨P⟩. Interest rates
  are India's plus a premium that rises as reserves fall below a set number of months of imports, or as debt rises.
- **Banks:**
  - commercial and co-operative balance sheets are aggregated by region (deposits from household saving portfolios;
    credit to firms, households and government);
  - chit funds and moneylenders form a third tier;
  - bank runs are a K1 hazard driven by losses, terms of trade and the peg's credibility.
- **Balance-of-payments crisis.** When reserves fall below a threshold, the crisis hazard rises. A fired crisis
  becomes a **proposal** (devaluation, controls, an IMF programme), never an automatic regime change. The peg itself is
  a user decision; the 1966 devaluation of the Indian rupee is a flagged decision point.

### 4.8 Fiscal v3 (`fiscal.py`)
**Revenue.** Every revenue head has a base taken from the accounts, and its own rule:
- land revenue: nominal, fixed by settlement, with reform stages;
- customs: tariffs × imports by commodity, under the India treaty terms;
- excise: base × buoyancy;
- sales tax (later VAT and its GST equivalent): consumption base;
- income and company tax: brackets applied to group incomes and profits;
- stamps: from land and housing transactions;
- lotteries;
- state-enterprise returns;
- forests;
- aid.

**Spending.**
- **By economic type:** salaries come from public employment × the pay scale with pay commissions ⟨P⟩; pensions
  come from a cohort roll of retirees; interest comes from the debt stock by vintage; subsidies, transfers and
  capital spending complete the list.
- **By function:** spending is mapped to COFOG through a function-by-type matrix.

**Balances and output.**
- Deficits are financed by borrowing from the market or the Reserve Bank and by external loans and aid.
- Debt follows the identity, and sustainability is reported as r − g with the primary balance.
- Local bodies get their own accounts once decentralisation is approved.
- Each year produces a budget document in the `budget_1124` format, for `legislature/money.py`.

### 4.9 External (`external.py`)
**Trade.**
- Exports in each commodity and partner pair are supply minus domestic use, allocated by gravity/Armington shares:

      share_cp ∝ D_p · (P_c · τ_cp · dist_p^(-δ) · border_p)^(1−σ)

  `border_p` is the India border effect, set by the treaty: a factor of 1 in real mode.
- Imports follow from domestic demand for traded goods not met at home, with the same partner allocation.

**Rest of the current and financial accounts.**
- Services: tourism, IT, shipping and transport.
- Primary income: interest on debt, profits of foreign firms, and emigrants' wages where treated as compensation.
- Secondary income: remittances from the migration block.
- Financial account: FDI, loans, aid and portfolio flows.

**Positions.** The international investment position and external debt are cumulated from the flows.

### 4.10 Migration (`migration.py`)
- **Gulf demand:** non-national employment in each Gulf country ⟨W⟩ times Kerala's share. The share is a network
  logit: it rises with the existing Kerala stock in that country, Kerala's relative wage and its education fit, and
  falls with Indian, Pakistani, Bangladeshi and Filipino competition through the share of the rest.
- **Who leaves:** emigrants are drawn from each region and community in proportion to the existing stock there
  (chain migration) and to the local formal-job queue. This reproduces Malappuram's concentration without forcing it.
- **Remittances:** remittance per migrant = Gulf wage index ⟨W⟩ × savings rate × the share sent home (from
  migration surveys).
- **Returns:** real shocks (Kuwait 1990, 2008, Nitaqat 2013, COVID-19 2020) enter as return flows in `real.yaml`.
- **Other flows:**
  - before the Gulf era, emigration to Ceylon, Malaya, Bombay and Madras continues the 1888–1947 logged rate;
  - emigration to the West, by education;
  - migration between taluks: a logit on the real-wage and amenity gap;
  - guest workers come in once the local wage exceeds wages in neighbouring Indian states by a threshold.

### 4.11 Energy, infrastructure, environment, human capital (`infra.py`)
- Hydro generation from each plant's catchment rain (IMD monthly), and demand from output and households.
- Infrastructure capital stocks by region, with project timing from the K6 kit, and their returns through TFP.
- Housing stock.
- Technology diffusion (K4).
- Land use and forest cover; the fish stock (§4.2).
- Disaster damage: the climate flags × exposure (capital by district) × vulnerability, calibrated on the 2018 flood.
- Schooling years and health by region, from the society engine.

### 4.12 Statistics-as-published (`stats_office.py`)
A separate layer. Kerala's statistics office publishes:
- first estimates, then revisions (error sizes taken from the real revision history of Indian GDP);
- survey estimates with sampling error (NSS-type rounds, censuses);
- base-year changes.

Articles cite the published figure. The true value is kept in the run.

## 5. Cadence
| Layer | Blocks |
|---|---|
| Annual core, at the January kickoff | production, labour, households, firms, fiscal, external, migration, infra, regional, statistics |
| Monthly | climate → rice and food balance; prices and CPI; Reserve Bank balance sheet, reserves and interest; monthly paths of trade and remittances (seasonal Denton); K1 hazards (strikes, bank runs, BoP crisis) |
| Quarterly | flash GDP and trade, by Denton from the annual core with monthly indicators (rain, power, exports) |
| Budget month | fiscal v3 writes the budget document (ME year, D7) |

The annual core runs first, with expected-path monthly inputs. The monthly block runs twelve times. At year close,
an annual re-solve takes the realised monthly totals (rice, reserves, prices) and becomes the year's final accounts.
That re-solve is the true value; the statistics layer then publishes its estimates.

## 6. Interfaces
- **Engine contract** (`MONTHLY.md` §6): `step(state, when, rng, shocks) -> {"indicators", "events", "proposals", "state"}`.
  It provides `kickoff(year)` and `month(y, m)`.
- **Feeds out:**
  - `politics.sentiment`: growth, inflation, food and unemployment, by division (it currently reads national
    scalars, so the engine supplies both);
  - `demography`: income and unemployment for fertility and migration;
  - `legislature.set_fiscal`: the budget document;
  - `state/indicators.csv`: new columns are appended, existing ones never changed;
  - the wiki tables and choropleth CSVs.
- **Inputs:** real series only through `world.py` and `sim/data`; levers only through `params/econ*.yaml` and
  `shocks.py` (engine `econ`, targets named in the catalogue).
- **CLI:** `python -m kerala_sim.econ run | ensemble | backtest | calibrate | report | region | budget …`, mirroring
  `politics/`.

## 7. Approved 1947–48 canon
- **The monthly block for Aug 1947–Dec 1948 calls `economy_m` unchanged** (legacy mode). A test reproduces the
  approved `month-1947-1948-s1948` series exactly: CPI, rice, imports, notes.
- **The 1948 annual accounts are benchmarked to canon by construction.** These canon figures are the initial
  conditions the 1948 social accounting matrix is balanced to (by RAS on the new detail only):
  - GDP Rs 464 crore and Rs 285 a head;
  - modern capital Rs 29.4 crore (1913 prices) and 548,000 modern workers;
  - revenue Rs 2,290 lakh and the ME 1124 heads;
  - reserve Rs 14.9 crore;
  - population by division.
- **New detail** (sector split, districts and taluks, households) adds to canon without contradicting it. It is
  shown to the user as a "1948 benchmark" table for approval with the first engine year.
- **Any engine figure for 1948 that differs from an approved number** is listed and put to the user. No approved
  number changes silently.

## 8. Backtests and pass bars (fixed before building)
Real mode, real inputs, 1960–61 to 2023–24 unless stated.

| Id | Target | Pass bar |
|---|---|---|
| BT1 | Kerala real GSDP growth, decade averages | within 1.0 pt a year in each decade |
| BT2 | Sector shares (primary, secondary, tertiary, plus 8 finer sectors) at 1960, 1980, 2000, 2020 | within 5 pts |
| BT3 | Kerala CPI inflation, decade averages | within 1.5 pts a year |
| BT4 | Emigrant stock (migration surveys 1998–2023) | within 20% |
| BT5 | Remittances / NSDP at survey years | within 5 pts |
| BT6 | Fiscal: own tax/GSDP, committed spending share, debt/GSDP | within 2 pts, 10 pts and 5 pts |
| BT7 | Unemployment (NSS 1972–73 onward, PLFS) | within 3 pts; educated rate higher in every round |
| BT8 | District income per head (DES, 1980s onward) | Spearman ≥ 0.7; log RMSE ≤ 0.2 |
| BT9 | Workforce sector shares (census 1961–2011) | within 5 pts |
| BT10 | Rice area decline; rubber area spread | timing within 5 years; level within 15% |
| BT11 | Marine landings | decade means within 20% |
| BT12 | Poverty and Gini (NSS benchmarks) | within 8 pts and 0.04 |
| OOS1 | **Sri Lanka 1950–2020** at national resolution: growth by decade, the 1977 regime change, crisis years | growth within 1.5 pts; at least 2 of the 3 major BoP crises flagged by the hazard in the right decade |
| OOS2 | Holdout: fit 1960–1995, test 1996–2023 on BT1–BT5 | same bars, widened by half |

Failures are reported, as the existing `REPORT*.md` files do. Bars are not moved after the results come in.

**Calibration.**
- Parameters have documented priors (A-EC*).
- **Simulated method of moments** finds the point estimate. **ABC-SMC** then gives posteriors on the backtest
  moments, using the ensemble backend.
- The posteriors are saved in `params/econ_posterior.npz`.
- **Canon** uses the posterior median with the canon seed.
- **Ensembles** draw parameters from the posterior plus shocks, so articles can give ranges.

## 9. Compute plan
*(numbers from `research/05_compute.md`: see §9 when merged)*

Rules that do not depend on the numbers:
- Canon runs on CPU numpy, float64, Philox streams from `SeedSequence(seed).spawn` per engine per year.
- Shocks are drawn on the CPU and shipped to any accelerator, so the CPU and GPU see the same draws.
- A test checks that GPU and CPU ensembles agree within a stated tolerance.
- Ensemble outputs over 50 MB go to `C:\Users\anant\kerala-econ\runs` (outside OneDrive); summaries and canon go to
  `sim/runs/`.
- The GPU runs only when `nvidia-smi` shows no other process; batches are sized to 3 GB.

## 10. Old engines
| Old | New role |
|---|---|
| `engines/macro.py` v1 | Unchanged; the 1888–1947 scripts import it. Its channels become the one-sector special case of §4.2 (a test checks the equivalence on the 1888–1947 inputs) |
| `engines/firms.py` v1 | Unchanged for 1888–1947; its end-1947 state seeds `firms2.py` |
| fiscal v2 (in `y1888_1947.py`) | Its revenue rules are imported as fiscal v3's pre-reform head functions |
| `monthly/economy_m.py` | Wrapped as the legacy monthly block for 1947–48; its rice model continues as AG/SP01 |
| `budget_1124` | Its output format becomes fiscal v3's budget document |

Nothing is deleted. The scripts that depend on these engines keep working.

## 11. Build order
| Wave | Content | Done when |
|---|---|---|
| **E0 framework** | package, `EconState`, backend layer, RNG streams, aggregation matrices from geography, SAM/SFC core with invariant checks, data loaders, legacy monthly wrap (exact 1947–48 test), runlog, CLI skeleton, tests | a no-op year passes every invariant; 1947–48 reproduced exactly |
| **E1 (1949–56 needs: roadmap W1)** | production (30 sectors, regional), prices, trade (gravity, India border, tariffs, treaty), fiscal v3 and the budget document, labour v1, households v1, firms v2, money v2 (Reserve Bank, reserves, banks), BoP, migration registration and pre-Gulf emigration, hydro and power, disaster damage; feeds to politics, legislature and indicators; real-mode harness with BT1–3, BT6, BT9 on 1960–1990 | canon 1949 runs; backtests reported |
| **E2 (Gulf era)** | Gulf migration and remittances, housing and construction boom, real exchange rate, fishery stock model, tree-crop cycles, land reform transplant, banking tiers and chit funds, gold and wealth, welfare pensions, lotteries; BT4, BT5, BT7, BT10–12 | 1970–1995 backtests reported |
| **E3 (IT era and modern)** | IT and tourism, liberalisation regimes, local bodies, statistics-as-published, HDI, migration to the West, guest workers; BT8 | 1995–2023 backtests reported |
| **E4 (ensembles and review)** | SMM, then ABC-SMC; Sri Lanka out-of-sample test; a 1,000-draw ensemble; a full 1948–2026 taluk run with measured run times; `sim-validator` review and fixes; REPORT_econ.md | definition of done |

Each wave is runnable, tested and committed. `ENGINES.md`, `ENGINES-ROADMAP.md`, `MONTHLY.md` and
`state/decisions.md` are updated as each wave lands.

## 12. Decisions for the user
1. The architecture in §1: SAM/SFC core, structuralist closure, catch-up growth, representative groups; no CGE or ABM.
2. Real mode and sovereign mode as the divergence ledger.
3. The 1948 benchmarking rule in §7, with new detail shown for approval.
4. Add the islands as a 77th geographic unit (a geography change log entry).
5. The compute backend (after the benchmark numbers).
6. The pass bars in §8, before any result is seen.
