# The Independent Kerala simulation: how it works (an overview for external review)

*Written 2026-11-22, at the state of the project after the 1961 year was approved (last approved World:
`world-1961-01_1961-12-steer-s1961`), before the 1962 build session. Written for a reviewer who cannot open the repository: every
mechanism is explained in prose here, and file paths are only pointers. Section 14 lists the files to attach alongside it. The full
list of 2,351 levers and 84 links, with their values at 1 January 1962, is in the companion file
[levers-1962-01.md](levers-1962-01.md).*

**Labels used throughout.** **[built]** = code that runs today in the canon runs. **[shadow]** = built and run every month, but its
outputs reach other engines only through links that are dated on (section 6). **[design]** = written in a design note, not built.
Status headers inside some design notes (D33 to D41 say "proposed, nothing built") are stale: those engines were built on 2026-11-19
and run in shadow. This document's labels come from the engine registry (`sim/ENGINES.md` build sections) and `sim/params/engines.yaml`.

---

## 1. What the simulation is for

The project writes the history of Kerala as a separate kingdom from 1757, sovereign from 15 August 1947, continued year by year to the
present, as a Wikipedia-style encyclopaedia. Real-world facts must be accurate; the alternate parts must follow from their causes; and
**anything measurable is produced by simulation from real baseline data rather than invented.** The user is the guide and owns canon
(what is "true" in the alternate world); Claude (the AI) does the research, engine building, running and writing.

So the engine has three jobs:
1. **Generate the measurable history** (population, prices, harvests, budgets, elections, Acts, strikes, crime, trade...) month by
   month from causes.
2. **Expose decisions** to the user: the user plays the role of the government, the House or the party leadership at fixed "halts",
   and the engine carries out the decisions.
3. **Stay consistent and replayable:** approved years are canon and must replay bit for bit, whatever is built later.

Firm rules that shape the design:
- **Don't fudge.** A result that must change is changed by an explicit, logged assumption, a dated parameter, a steering directive or
  a shock, never by editing an output.
- **Every number is traceable** to a driver (real data), a parameter (with the Act or decision that set it), an engine formula with a
  logged assumption (`A-xx` rows in `sim/ENGINES.md`, about 1,800 lines), or a random draw (logged with its probability and outcome).
- **Determinism.** Same seed, same steering file, same code: identical run, bit for bit. Random streams are keyed by engine and
  purpose, so adding an engine does not shift any other engine's draws.
- **Backward parity.** New behaviour is off (or shadow) until a dated switch turns it on, so approved years replay exactly.

---

## 2. The three time layers

| Period | How it is produced | Status |
|---|---|---|
| **1757 to 1947** | Legacy **annual** engines in `sim/kerala_sim/engines/` (demography, climate, economy, military, society, unrest, macro, firms, elections) driven by period scripts in `sim/periods/`. Calibrated from a 1757 starting state. | Approved canon. Not re-run; the year cycle below does not touch it. |
| **Aug 1947 to Dec 1951** | The first **monthly** runs (the canon "month runs"), approved, then **imported**: in these months the World engine re-emits the approved events, draws and indicators exactly (`import` mode) instead of simulating. Deep engines added later run over these years in `shadow` and are **conditioned** (a logged offset) so they reproduce the approved totals (design D7). | Approved canon, frozen. Parity tests replay them. |
| **1952 onward** | The **World engine**: about 75 engine modules stepped every month, in eight phases, with the user steering through one YAML file a year and halts. Each approved year is saved as a whole World (`runs/<run>/world_approved`) that the next year starts from. | 1952-1961 approved; 1962 is next. |

Legacy validation for the annual engines (from the registry): demography fit RMSE 3.1% to 1921 but **fails** the ±5% holdout in the
British districts for 20-40 year horizons; climate passes (epoch block bootstrap); fiscal revenue passes to 1903 and is invalid after
~1910 (replaced later); military battle model passes weakly (Brier 0.229 against 0.25 for a coin); literacy is a weak fit; firms,
elections v1 and unrest have no backtest.

---

## 3. The World engine: architecture [built]

### 3.1 State and ownership
- A `World` object holds all state as paths `engine_key.field` (for example `agriculture.food`, `politics.approval`).
- Each engine declares `reads` (paths it reads) and `writes` (prefixes it owns, all under its own key). Writing outside its prefixes
  raises `OwnershipError`. **One owner per path** is the central consistency rule; it also covers ledger accounts and parameters.
- Engine contract: `key`, `cadence` (subset of monthly, quarterly, annual, seasonal, and event cadences), `reads`, `writes`, `after`
  (ordering hints), `phase`, and `step(world, tick, due, rng) -> Result`. Optional `load_canon` (fill internal state in imported
  months) and `handover` (rebuild state at the first native month).
- **Lagged reads:** a read written `~other.field` gets last month's value from a snapshot (`world.lag`) and creates no ordering
  dependency. Same-month mutual reads without a lag are an `OrderError` cycle.

### 3.2 The month: eight phases
Engines run by phase, then topologically inside a phase. A backward read across phases must be lagged; the runner refuses otherwise.

| # | Phase | Typical engines | What happens |
|---|---|---|---|
| 1 | `exo` | worldfate, canon, params, acts, drivers, climate, festivals, tax | the outside world, the weather, the parameter tree and Acts commencing this month |
| 2 | `decide` | government, labour, foreign, disasters, negotiations, effects, econ_plan, builds, rbk_policy | agents decide on last month's state |
| 3 | `physical` | population, demography, agriculture, health, plantations, migration, abroad, fisheries, environment | nature, bodies, movement |
| 4 | `market` | econ_m, money, commodities, firms_agent, exchanges | the monthly economy (a fixed-point block in design) |
| 5 | `public` | econ (annual plan/close), capacity, payroll, development, infra, investment | money moved by the state |
| 6 | `social` | hazards, community, households, actors, people, sport, education, research, land, abkari, distribution, trade, society_v2, justice, phase3, phase4 | draws and social outcomes from this month's state |
| 7 | `opinion` | politics, identity, legislature | the public and the House react |
| 8 | `close` | rbk, ledger, accounts, finance, prod, worlddelta, worldmarkets, worldtrade, worldresponse | accounts, indicators, checks |

### 3.3 Modes
Each engine runs in one of four modes per year, set by first-match rules in `sim/params/world_modes.yaml`:
- `import`: re-emits approved canon (approved years only);
- `native`: simulates and writes shared state;
- `shadow`: simulates but writes only to `world.shadow[key]`; a non-shadow engine reading shadow state raises `ShadowLeak`;
- `off`.

Example rules: health is shadow and conditioned in 1949-51, native from 1952; households shadow 1952-53, native from 1954; payroll
from 1956; transport native 1952-58 and off from 1959 (its job passed to the infrastructure engine).

### 3.4 Accounts and invariants
A monthly double-entry **stock-flow ledger** (design D2) with institutions (households, firms, government, the Reserve Bank of Kerala
"RBK", banks, rest of world) and flows by kind. Invariants checked every month by `world check`:

| Id | Check |
|---|---|
| I-1 | every post has both sides; Σ net lending over institutions = 0 |
| I-2 | each instrument's assets = liabilities |
| I-3 | stocks follow flows |
| I-4 | physical accounts close |
| I-5 | totals agree across engines (population in demography = politics electorate base = econ denominators; crop output) |
| I-6 | the 12 months of the monthly economy add to the annual economy's closed year |
| I-7 | registry rules: one holder per office, the dead hold nothing |
| HH-1, HH-2 | household cell income and consumption sum to the economy's totals |

A failed invariant halts a native run as a bug, not a result.

### 3.5 Randomness, ensembles and outputs
- Keyed random streams (`world/rng.py`). A **kickoff ensemble** runs 30 seeds of the year autonomously to give bands; the **canon
  run** uses one seed.
- Known limitation (builds item C3): **seed variation does not reach the economy.** Bands differ for politics and events but the
  economy is identical across seeds, so the economy is read from one run.
- Each run folder holds `inputs.yaml`, `months.json` (events, draws, indicators, proposals by month), `indicators.csv` (about 256
  monthly indicators), `proposals.json` (every draw that could go to the user), the saved World, and per-engine state. A run halted
  for the user pickles its World (`pause.pkl`) so `resume` continues exactly.

---

## 4. The engines

About 75 engine keys are registered (6 more are toy test engines, disabled). By 1962: every real engine is enabled; about **20 run in
shadow** and reach the canon World only through dated links; `transport`, `people`, `agriculture_v2` and `money_v2` are retired by
date. "Design" names the design note in `sim/design/`; validation is from the engine registry.

### 4.1 Core economy

| Engine | Status | What it does | Design | Validation |
|---|---|---|---|---|
| `econ` (annual) | built, native | 13-sector annual model: structuralist closure (tradables supply-set, non-tradables demand-set), catch-up TFP, fiscal block with a budget document, external accounts under a peg to the Indian rupee, labour with an educated queue, households (poverty, Gini). Split into **plan** (January: capacity from capital, labour, TFP; trend prices; expected budget) and **close** (December: takes realised monthly totals, builds the SAM and stock-flow check, factor movement and investment allocation for next year). | D2 §6, D15 | Real-mode 1960-90 backtest: 16 of 24 pass; nominal GDP 36% low and annual CPI too volatile |
| `econ_m` (monthly) | built, native from 1952 | Monthly block between plan and close: utilisation = seasonal × power × labour days (strikes, hartals, sickness) × disaster damage × demand (non-tradables); output = capacity/12 × utilisation; posts wages, profits, rents; household consumption by a smoothing rule; prices (tradables follow border prices with pass-through, non-tradables move with 0.3 × ln(demand/capacity): the coefficients are from the design note D2 §6.2 and were not re-checked against the code for this overview); imports close the goods market; reserves move. Parity: with no shocks, plan + 12 months + close reproduces the annual model to 1e-9. | D2 §6.2 | parity test |
| `phase3`, `phase4` | built, live from 1957 | Demand-led months; wages and jobs (D15 phases 3-4: closing the loops between spending, output and employment). | D15 | — |
| `investment` | built | Investment register: public and private projects, saving into investment (D16 phase 5). | D16 | — |
| `households` | built, native from 1954 | 450 **cells** = division (5) × settlement (rural, town, city) × community (savarna, avarna, bonded, Christian, Muslim) × class (owner, tenant, labourer, worker, middle, business). Income comes only from flows already posted (wages by a sector×class employment matrix, surplus by an ownership matrix, rent, transfers, remittances to emigrant households, interest), so it cannot create money. Within a cell income is lognormal; spending is a **Linear Expenditure System** over six goods with a subsistence floor; the **deprived share** is the lognormal CDF at the subsistence cost (exact, no agents) and drives poverty and politics. | D13 | 1950s NSS calibration, weak |
| `households_v2` (consumption v2) | built, **link off** | Almost-ideal-type demand on ~25 goods, permanent income with habit, expectations, credit and wealth, lumpy durables. Off because household saving came out about five times the links-off level. | D31 | pilot runs |
| `prod` (production layer) | built, shadow from 1959 | Goods, techniques and establishments. Annual step: prices (border × exchange rate for tradables); final demand by good; merit-order supply with a Leontief intermediate system solved by fixed point; labour demand by skill tier against supply from schooling; profit; investment and Poisson entry/exit; **technique adoption** as a logistic in the cost gain times frictions (union resistance, licences, skills, power, credit); learning curves; environment per technique; publishes an index (real value added over a frozen twin) that econ_m reads for selected sectors. | D20, D23 | diffusion backtests |
| `money`, `rbk`, `rbk_policy` | built | Kerala CPI, bank rate, the Reserve Bank of Kerala's sheet and note issue, its reserve-policy rule (import licences when cover falls). | D22 | none for prices |
| `finance` | built; native accounts from 1959, links F1-F9 **off** | Flow-of-funds matrices, banks, informal credit and kuris, company accounts, markets (D22 phases G0-G9). The links into the real economy are off because bank lending comes out about 35% too low with them on. | D22, D30 | — |
| `firms_agent`, `exchanges`, `commodities` | built | Firm investment decisions; the exchange kit; commodity prices. | D5 §6.4 | — |
| `plantations` | built | Rubber, tea, coffee by planting vintage. | — | — |
| `agriculture` | built | Three rice crops from their growing months' rain, procurement, state imports, the ration (public distribution) and the open-market premium. | MONTHLY | no backtest |
| `trade` | built, shadow; some links live | Exchange rate, export demand from real partner imports with an Armington price share, imports by good, licences, balance of payments. `imports` (by good) is being taken over by it. | D36 | — |
| `distribution` | built, shadow | Rice prices by place and season and the ration system; extension to every good is the first 1962 build (D45). | D34, D45 | — |
| `abkari` | built, shadow; revenue and workforce links live from 1961 | Toddy, arrack, foreign liquor, tobacco: production, licence auctions, shops, excise. | D32 | — |

### 4.2 The state: fiscal, Plan, tax, payroll, Acts

| Engine | Status | What it does | Design |
|---|---|---|---|
| `government` | built, native from 1952 | **The government agent.** Each policy p in the catalogue gets a utility: ideology gain for the coalition parties (distance on six axes), expected vote change from the politics model, pressure from movements and unions, crisis urgency (food stock under 1.5 months, reserve cover under 3 months, unrest), foreign pressure, minus fiscal cost over fiscal room, minus coalition and allied-organisation vetoes, plus the minister's trait, plus the user's steering bias. Weights by party family (Congress-type, Communist, League, socialist) in `sim/params/government.yaml`. Choice is a softmax (temperature 0.5) over the top 20, capped at 2 executive adoptions a month and 3 major bills a session. Each choice is logged with its top five alternatives. It also writes the **July budget** (baseline heads, deficit envelope from the fiscal rule, greedy allocation in Rs 10 lakh steps by need-weighted marginal gain, tax measures from the catalogue if the room is negative). | D5 §4-5 |
| `econ_plan` | built | The January plan; the **Annual Plan** as a capital budget: the Five-Year Plan's remaining size phased over its years, cut to resources (revenue surplus + market borrowing + foreign credits + Development Fund); spending by development head into named projects and a schemes pool with unit costs (classrooms, beds, road miles, irrigated acres). | D21 §4 |
| `payroll` | built | Cadres (administration, police, revenue, teachers, health, engineering, defence force), posts, fill lags, grade mix, pay and dearness allowance; pay commissions; posts driven by pupils per teacher, beds per nurse, population per policeman. | D21 §3 |
| `tax` | built; budget link live from 1960-07 | Tax schedules on bases: personal and company income tax, agricultural income tax, sales tax (general, luxury, food grains, dealer threshold), land tax, plantation tax; yields and incidence by class. Its households link (1961-07) only spreads direct tax across classes; its prices and politics outputs have no reader yet. | D43 |
| `acts` | built, native from 1959 | **The Act effects contract.** Every catalogue entry that can still be enacted must carry effects: `set_param` (a dated change to a lever some engine reads), `switch` (dates a link on), `institution` (a budget head and posts), `programme` (costed spending built up over years, optionally ramping a lever), or `build` (behaviour no engine has yet: the run halts at commencement until it is built). Fixes commencement dates, applies effects, books spending to the ledger, publishes the register of enactments. An Act that cannot be expressed as effects cannot be introduced. | D28 |
| `capacity`, `capacity_state`, `development`, `builds` | built | Teachers, beds, dispensaries and roads as stocks from spending; state capacity; the Development Fund's projects; land sales, institutions and the debt-service check. | — |
| `infra` | built, shadow; several links live | Infrastructure: projects, hydro power by reservoir with rain inflow, roads, ports, water; feeds irrigation, Plan heads, import capacity, power reliability. | D33 |

### 4.3 People and society

| Engine | Status | What it does | Design |
|---|---|---|---|
| `demography` | built, native from 1952 | Population by taluk × age × sex × community; births, deaths, mortality transition; the education link feeds fertility. | D1, D7 |
| `population` | built (legacy) | Interim interpolation; retirement planned (D35). | — |
| `migration` | built | Moves between rural, town and city. | D9 |
| `abroad` | built, shadow; remittance and politics links live | Kerala nationals abroad by destination, division, community; remittances. | D35 |
| `health` | built, native from 1952 | Epidemics, mortality factors; `health_links` (staffing, sanitation, research live; poverty link off). | D41 |
| `education`, `research` | built, shadow; links live from 1959 | Attainment stock on the demography grid, institutions, places, graduates; research spending, staff, knowledge stocks and a productivity term (yields, TFP, techniques). | D24 |
| `society`, `society_v2`, `community`, `identity` | built (v2 shadow) | Literacy and caste; v2 adds exclusion, gaps, "hurt", communal tension, posts by community; community organisations (NSS, SNDP, Church, Samastha) as agents; identity. | D37 |
| `land` | built, shadow; most links live from 1959 | Land and tenure on the household grid: rents, ceilings and evasion, fair rent, tenant purchase, tribunals, land prices. Class-move and politics links off until 1962. | D26 |
| `labour` | built | Bargaining units, strikes, wages, minimum wages, the agricultural labour market. | D5 §6.2 |
| `justice` | built, shadow | Crime by type and taluk, police strength and force, political killings, courts and pendency, prisons. | D38 |
| `fisheries`, `environment` | built, shadow; some links live | Fish stocks, fleets, catch, prawn exports, trawler clashes; forest cover, clearing, encroachment, Kuttanad salinity, sand, hazard multipliers. | D39, D40 |
| `disasters`, `hazards`, `climate` | built | Floods and landslides by taluk; yearly-rate hazards drawn monthly; real IMD monthly rain against 1901-46 normals. | — |
| `sport`, `sport_talent`, `festivals` | built | Leagues (Elo → Poisson goals), talent by sport and division; festival dates from an ephemeris. | D41 |
| `actors`, `people` | built (actors native from 1956) | One registry of named people, offices, organisations, firms and institutions; casting, life events, tiers; named-firm failures become forks. | D14 |

### 4.4 Politics and the House

| Engine | Status | What it does | Design |
|---|---|---|---|
| `politics` | built | Sentiment by seat × community × class × language: six ideology axes, salience, government approval, party identification, ten grievance stocks (land, wages, prices, jobs, caste, language, religion, corruption, crown, India); movements (support, radicalism, co-optation, repression); parties (splits and foundings as proposals); constituency elections on real taluks (logit vote, turnout, first-past-the-post desertion, correlated errors; also PR and German MMP rules); government formation, honeymoon approval, fall hazard; covert funding and exposure. | politics README |
| `politics_lb` | built | 1,402 local bodies; elections every five years (first November 1960) with wards, reservations, counting rounds, campaign effort; grants. | D19, D44 |
| `legislature` | built | Sessions (spring, budget, winter), bill stages in both Houses (Popular Assembly and Senate), select committees, divisions with whips and rebels, question hour, motions, no-confidence, ordinances, the budget (demands, cut motions, Appropriation and Finance Acts). **The user can sit in the House** as a minister, Leader of the House or Speaker, with halts at each session or marked stage. | D29 |
| `foreign`, `negotiations`, `effects` | built | Foreign states and offers (Soviet credits, Western quotas); negotiation menus; the effects of their outcomes. | D5 §6.6 |

Validation of politics: Bundestag seat rules exact (pass); 60-year dynamics pass; seat winners 75% against a bar of 80% (**fail**);
incumbent swing MAE 3.9 points against a bar of 3 (**fail**); community splits weak. Legislature: 10/10 in-sample (rates were set with
the same series in view).

### 4.5 The world around Kerala [built, shadow from 1957]
`world(t) = record(t) + delta(t)`: the rest of the world is **replayed from the real record**, and a model computes only the deviation
caused by the alternate Kerala (design D17). With zero deltas the world equals the real world by construction. The **twin** is the
Kingdom's territory in the real world (real Kerala state plus the districts outside it), with gaps filled by graded estimates.
`worlddelta` publishes alternate-minus-twin by goods, people, money, state and persons; `worldmarkets` the world price change by good;
`worldtrade` partner trade by exact hat algebra; `worldresponse` a GVAR-style country response and labour substitution; `worldfate`
checks each real event against the record and the delta (does the 1962 event still happen?). India is modelled as "India without
Kerala" (D18, accounting built). Comparisons with India and Ceylon are order-of-magnitude checks, not targets.

---

## 5. Levers: the parameter tree [built]

### 5.1 What a lever is
Every number that a session, proposal, halt or Act might move is a **dated parameter** in `sim/policy/params/*.yaml`:

```yaml
food.ration.issue_price:
  unit: rs_per_maund
  default: 18.32
  changes:
    - {from: "1960-01", value: 18.32, by: "act:..."}   # every change names its source
  note: ...
```

- Every change must carry `by:` (canon id, Act, directive, budget, the user's words).
- **History is immutable:** a change cannot be dated before an existing one ("Cannot rewrite history"). Moving a past date means
  editing the file between years, with the user's words in `by:`.
- Engines read `world.param(path, tick)`. `sim/policy/readers.yaml` registers which engine reads which lever; a lever nobody reads
  does nothing, and the Act loader refuses an Act whose `set_param` moves an unread lever. Two tests keep the register honest.
  At 1962-01, 2,332 levers are registered as read and 19 are not (old hazard facts, some labour and food items; listed in the appendix
  with `?`).
- A separate older tree, `sim/params/*.yaml`, holds engine calibration constants (frozen parameters, engine configs such as the
  government weights). Those are not steerable levers.

### 5.2 How a lever moves

| Route | When | Notes |
|---|---|---|
| Steer `set_param` `{id, set_param, value, from, reason}` | a halt answer or an Act that has passed | `from` at or after the halt month |
| Steer `force` `{id, force: <catalogue id>, month}` | an executive or money measure in the catalogue | applies the entry's effects |
| An Act's effects (D28) | at commencement | `set_param`, `switch`, `institution`, `programme`, `build` |
| Steer `budget` pin `{id, head, from, set/add/growth}` | a spending head in the July budget | only heads in the catalogue's spending-head list |
| A dated change in the params file | between years only | standing premises, link dates |
| The government agent | everything not pinned | chooses from the policy catalogue |

**The policy catalogue** (`sim/policy/catalogue/`, about 160 entries): canon policies of 1947-51 (72), "transplants" of real Indian and
Kerala policies of 1952-75 (65), "mirrors" (7), covert measures (3), the user's own (7), decoys (6). **Families** generate parameter
steps usable as catalogue ids: `tax_rate_step` (sales tax one point, plantation tax Re 1, agricultural income and excise schedules a
tenth; 18-month cooldown, no reversal in 4 years), `ration_issue_price_step` (Rs 1 a maund), `spending_head_growth` (+5%, +10%,
−10%), `wage_floor_step` (+10%, 24-month cooldown), `disaster_relief`.

### 5.3 The levers by family (counts at 1962-01; full list in the appendix)

| Prefix | Count | Main engine | What they move |
|---|---|---|---|
| `prod.*` | 821 | prod | 3 × 180 generated per-technique rows (`tech_first` year available, `tech_capital_mult`, `banned`), plus generic inputs, taluk clusters, income elasticities, final-demand splits, capital-output ratios, investment and adoption parameters, which sectors are live |
| `households_v2.*` | 142 | households_v2 | consumption groups, durables, community shifts (engine off) |
| `finance.*`, `finance_links.*` | 125 + 23 | finance | banks, RBK, markets, households' and companies' portfolios, life insurance; the F1-F9 links |
| `fisheries.*` | 114 | fisheries | season, stocks, fleets, opening state |
| `infra.*` | 107 | infra | 63 named projects, power, links |
| `justice.*` | 106 | justice | crime rates by type, police force, courts, opening |
| `land.*` | 97 | land | ceilings, fair rent by division, tenant purchase multiple, vesting, hutments, land boards, links |
| `links.*` | 89 | several | the cross-engine switches and their coefficients (household income, location, skills, K8 small links) |
| `environment.*` | 79 | environment | opening cover, crop diversion, encroachment, Kuttanad |
| `research.*`, `education.*` | 74 + 70 | research, education | performers, staff, extension, companies; stages, places, policy, links |
| `abkari.*` | 66 | abkari | base duties and shops by area, alcohol split, auction month |
| `abroad.*` | 55 | abroad | remittance, divisions, constraints |
| `tax.*` | 50 | tax | income tax slabs and exemption, company rate, agricultural income tax (exempt acres, uplift slabs), sales tax rates, land tax, plantation tax, link dates |
| `trade.*`, `sport_talent.*` | 45 each | trade, sport_talent | border, imports, FAOSTAT shares; games, talent |
| `payroll.*` | 41 | payroll | cadres, DA share, pay revisions |
| `fiscal.*` | 34 | econ, econ_plan | the Annual Plan (`pace`, `borrow_share`, `credit_share`, `revenue_share`, `credit_rate`, `credit_term_years`, `tilt.<sector>`), sub-heads, recapitalisation, budget conventions |
| `society_v2.*` | 30 | society_v2 | posts by community, hurt |
| `acts.*` | 26 | acts | the contract's start date, catch-up |
| `distribution.*` | 21 | distribution | the ration (PDS) |
| `localgov.*` | 18 | politics_lb | ward size, reservations (SC/ST, women), poll day, counting rounds, campaign lead and effort cap, the land-revenue grant |
| `food.*`, `labour.*`, `health*` | 12 each, 13 | agriculture, labour, health | ration issue price, offset anchor, repricing interval, subsidy mode, ration share, import floor and cap; minimum wages by industry; health links |
| `hazard`, `politics`, `adapter`, `parliament`, `covert`, others | 23 | various | old hazard facts; new-ministry rule, honeymoon approval, endorsement leanings, covert scandal; money-bill fix; foreign-contributions and disclosure laws |

### 5.4 Links: how engines are switched into each other
A **link** is a lever `*.links.<name>.live_from` (a year or YYYYMM; 9999 = never). Before its date the receiving engine ignores the
sender, so the sender is effectively shadow. Dating a link is a user decision, proposed after a one-link pilot and an all-links check.
At 1962-01, **55 links are live** and **29 are off**. Main live links (dated from 1959 by the D42 audit, or later): remittances and
politics from abroad; Kuttanad, flood and landslide from the environment; fisheries output; health staffing, sanitation and research;
world prices and capacity payroll; land rents, tenure in agriculture, land prices, budget, tribunals, organisation; education into
fertility, graduates, payroll, literacy, demography; research into yields, TFP and techniques; infrastructure into irrigation, Plan
heads, water and health, power, import capacity, budget; production into taluk population, labour by division, migration, household
demand, skills, location and the econ_m index; trade's FX prices; abkari revenue and workforce (1961); the tax engine's budget
(1960-07) and households (1961-07).

Off, each with a reason (D42 §8): consumption v2 (saving too high); finance F1-F9 (lending 35% low); land class moves and politics
(Acts-passed jump), health poverty (a seasonal mortality swing), household income (deprivation +44%), ration quantity (suspected
food-share drift); production's own live switch; tax prices and politics (no reader); several with no reader yet (air, network,
border, child mortality, foreign dependence, sport games and budget, proposals). **Ten of these are to go live from 1962-01** by the
user's decision (build A9: land class moves and politics, health poverty, household income, foreign dependence, ration quantity, child
mortality, infrastructure network and air, the trade border), each after its own backtest, with the finance links (build A8).

When a new link takes over a flow, the old owner stops posting that flow from the same month (one owner per flow), and old engines are
retired by date in four stages (live, partly replaced, replay only, archived), never deleted.

*Appendix quirk:* the lever index's "Link" column reads a YYYYMM date such as `196107` as off; `tax.links.households` is in fact live
from July 1961 (builds item C14).

---

## 6. Steering: one file a year [built]

`sim/steer/<year>.yaml` holds everything the user decides for a year. Invalid keys are errors. Main keys:

| Key | Meaning |
|---|---|
| `start_from` | the saved approved World the year continues |
| `seeds`, `reseed`, `autonomy` (`autonomous`, `stop_at`) | the canon seed, ensemble size; whether the run halts |
| `elections` | the year's polls and their systems |
| `directives` | `set_param`, `force`, `forbid` (keep the government agent off an entry or prefix), `bias` (tilt its log-odds), `pin` |
| `shocks` | alternate events: politics events (`grievance` on an issue, `approval`, `reposition`, `movement_spawn`), `pinned_bill` (a bill the user writes, with `effects` or a `catalogue` id; `existing:` gives effects to a bill already before the House) |
| `parliament` | the user's role and each session's answer: `accepted`, `order`, `defer`, `withdraw`, `select_committee`, `guillotine`, `marks` |
| `budget` | pins on budget heads |
| `credits`, `soviet` | signed foreign credits, drawn in each July Annual Plan at their own rate |
| `cabinet` | naming a Prime Minister or minister over the appointment rule |
| `declined` | a drawn party split or founding, quota or offer declined |
| `campaign` | the answer at a local-election campaign stop (party effort within ±0.5, stand-downs) |
| `decisions` | proposals the user approved, applied through the target engine |

Commands (`python -m kerala_sim.world …`): `kickoff` (ensemble), `propose` (generated proposal section: budget, Plan, financing bands,
links in force), `run`, `resume`, `lookahead` (carry a halted run forward in memory autonomously to show a later draft; writes
nothing), `check` (invariants, review), `diff`, `approve`, `rollback`.

**Resume semantics.** A halted run pickles its World each month. After the answer is written into the steer, `resume` archives the
halted run and steps the halted month again under the edited file; the result equals a full rerun on the same seed. It refuses if
code, parameters or a kickoff key changed: then the year is rerun from January (earlier halts' answers are in the steer, so they are
re-applied; draws may reshuffle).

---

## 7. The yearly cycle (from 1960: the "halt method") [built, as a procedure]

Run by the skill `simulate` (`.claude/skills/simulate/SKILL.md`) and its constituent skills. One year takes one session.

| Phase | What happens | Output |
|---|---|---|
| 0. Builds done | The previous year is approved, its builds file is worked (section 8). | — |
| 1. Kickoff | Draft steer (autonomous, from the last approved World). **Kickoff ensemble** of 30 seeds (bands). **Preview** ensemble to the next general election with the draft steer (choices, budget, Senate, election). **Real-world research** for the year (`research/real/YYYY.md`): world, India, Ceylon, neighbours, and real Kerala, with sources, and a **correlation table** deciding each real event's fate in the alternate world (happens, altered, does not happen). | bands, research file |
| 2. Proposal | `timeline/YYYY/_year.md` part 1: the shape of the year, what the ensembles show (budget, Annual Plan, financing), which links and levers go live, the halts of the year, each decision point with options, evidence and a recommendation, premises carried forward, faults found. **Stop for the user.** | the proposal |
| 3. After approval | Decisions recorded (`state/decisions.md`, steer `status: approved`); the steer made non-autonomous with halts. | steer |
| 4. Run with halts | The canon run, halting at: each parliamentary session's opening (Feb, Jul, Nov), June (the budget and the Planning Board), marked bill stages (including Finance and Appropriation Bills), an election campaign about three months before polling (general and local), and unscheduled draws (a government fall, party split or founding, covert exposure, foreign credit or quota offer, the external-debt ceiling, an election result, an Act whose behaviour is not built). At each, Claude writes a **halt card**: the months since the last halt with headline indicators against the kickoff band; the agenda (order paper with expected support, the draft budget, the Plan tranche); new proposals grounded in the data, each with its real engine effect and route; the **contents** of every impactful bill (scope, rates, exemptions, who pays, administration, penalties, cost, commencement) for the user to settle as canon text; numbered suggestions with figures and a recommendation; what is not possible without a build. The user answers; the answer goes into the steer; `resume`. Then a **run review** hunts anomalies (dead or impossible people, implausible institutions, answers that did not take, indicators out of band or mislabelled, comparisons with India and the real record) and triages each into a bug fix with rerun, a next-year build item, a canon choice, or acceptance with page wording. | the canon run |
| 5. Year page | Annual engines table (population and vitals, literacy, GDP, growth, income per head, poverty, budget, trade, harvests, plantations, capacity, development, sport) and the comparison with India and Ceylon on one sourced series; the dated **Chronology** of the year. | `_year.md` |
| 6. Wiki and batch | Wiki pages for every new Act with effects, institution, election, plan, treaty or party; "the batch" summary with numbered decisions for the user. **Stop for the user.** | pages |
| 7. Approval | `world approve` (saves `world_approved`), indicators appended, registries, storylines, decision log, "State at 1 January" of the next year, the **Act papers** (real-looking legislative texts for Acts whose contents were settled at halts), the builds file for next year finalised. Commit and push. | approved World |

Rules inside the year:
- **Only breaking faults are fixed mid-year** (a crash, or a run that cannot go on). Every other fault, however clear (a wrong effect,
  an implausible draw), goes to the next builds file, and the year keeps its run.
- **Before proposing a bill, check the law in force** (the acts register, the timeline, the lever's dated changes) so a halt does not
  duplicate an Act or reopen a settled decision.
- A **cheaper variant**, `simulate-with-advisor`, runs the same cycle in one Sonnet session with four Opus consultations (about a
  quarter of the cost); it predates the halt method.

---

## 8. The builds between years [built, as a procedure]

Skill `year-builds`. The year session builds nothing; everything it needs goes to `collab/BUILDS-BEFORE-<next year>.md`
(sections A must-do, B halt machinery, C smaller, M growth mechanisms, D method). The build session empties it before the next kickoff.

For each item:
1. **Design** if needed (a D-note in `sim/design/` for a new engine or a change in how engines talk; a paragraph for a fix). Canon
   choices inside a build (the shape of an institution, a rate) go to the user.
2. **Build.** Long builds to one well-briefed worker, mechanical pieces to cheaper agents, small changes inline.
3. **Levers, not constants:** every movable number becomes a dated lever, registered in `readers.yaml`, steerable. A new halt form
   gets a steer key and validation. A new link starts at 9999 until the user dates it.
4. **Log** an assumption row (`A-xx`: what, source, range, weak or firm).
5. **Test** functionally (the lever, pin or halt reaches the World, not only validates).
6. **Mark** status; update the levers reference and the halt-routes table.

At the end: the full test suite (about 200 test files, run in parallel; never loosened to pass), a short **backtest** from the last
approved World comparing the year with and without the builds, a link audit, commit and push.

**The approved World is canon:** a build changes how future months run and never edits an approved run; every new behaviour is off
or shadow until a dated lever turns it on, so the 1947-51 and approved-year parity tests keep passing.

**The 1962 builds file (open now)**, in brief:
- A1 distribution of every good (D45), shadow first; A2 local-body finance (own budgets, a local tax code, grants); A3 the rice
  economic cost jumps 22% in six months (check against real 1960s prices); A4 Senate duplicate seats; A5 tax revenue that grows with
  a boom (elasticity, compliance, the land-tax base); A6 credit that reaches firms (the K3 lending fault); A7 a National Food Security
  Corporation and a quarterly sunset on price controls (user canon); A8 company accounts that can fail and the finance links live from
  1962-01; A9 ten links live from 1962-01.
- M: growth mechanisms needed by about 1965-66, each a lever off until dated.
- C: bank resolution; one owner each for unemployment and poverty; seed variation not reaching the economy; office-holder death dates;
  readers for the tax engine's price and politics outputs; tax calibration; in-year tax revenue; seat literacy; local-body
  demography; a crash in a 1964 probe; the devaluation's price response; a foreign-aid route; reserved seats' constitutional lapse;
  report bugs; a dearer ration not reaching opinion; no route for a named firm's failure; portfolios left vacant; constitutional
  amendments passing as ordinary bills; the ration budget line booking a subsidy no longer paid.

---

## 9. Validation and quality control

- **Backtests** (`sim/backtests/`): demography, climate, fiscal, macro, military, society, cohort, health against Ceylon, legislature,
  politics, payroll, the 1949-51 phase-A check, the econ real-mode 1960-90 run. Results are mixed (sections 2 and 4); several engines
  have none (agriculture, money prices, firms, most phase-3 to 5 engines, which use graded research and NEEDS-DATA parameters).
- **Tests:** about 200 test files: unit, parity (approved years replay exactly), invariants, functional tests for every halt form.
- **Invariants** every month (section 3.4).
- **Ensembles** give bands; the review flags values outside them.
- **The run review** each year (anomaly hunt, triage).
- **Research grades:** sourced facts carry tags; estimates are marked `E` with the rule that made them; "C" grades are calibration
  targets that may move; NEEDS-DATA marks an explicit calibration parameter, never a fact.
- **Comparators:** India and Ceylon series are order-of-magnitude checks; Kerala is meant to diverge (and is intended to grow
  wealthier).

---

## 10. Known weaknesses (what we already know is wrong or thin)

1. **Seed variation does not reach the economy** (C3): ensembles band politics only; economic uncertainty is not represented.
2. **Two owners** for unemployment (labour engine against econ) and poverty (household cells against econ) (C2).
3. **Household saving** under consumption v2 comes out about five times too high, so that engine stays off (C1 link).
4. **Bank lending** about 35% too low with the finance links on, so credit does not reach firms (A6, A8).
5. **Tax revenue does not grow with a boom**; a measure's own year is never collected (the plan is made in January) (A5, C7).
6. **Policy without opinion:** a dearer ration left approval and votes unchanged in every seed (C18); the tax engine's price and
   politics outputs have no reader (C5).
7. **Constitutional rules not enforced:** amendments pass with a simple majority (C21); the reserved seats' expiry is not modelled (C15).
8. **Prices:** the devaluation response gives 30-49% consumer inflation a year (C12); the rice economic cost jumped 22% in six months
   (A3); the annual econ model's CPI is too volatile and nominal GDP 36% low in its real-mode backtest.
9. **Politics backtests fail** their bars on seat winners and swing.
10. **Mid-1960s stall** in long linked runs 1959-78, consumption-saving oscillation, remittances only about 1% of GDP (exploratory
    runs, not canon).
11. Many phase-3 to 5 engines rest on search-snippet research graded C and on NEEDS-DATA calibration parameters.
12. **Scale and cost:** a year run with halts is heavy (one heavy process at a time on the user's machine); each halt card is hand
    written by the AI from run outputs.

---

## 11. Questions for the reviewer

Please be concrete: name the mechanism, the failure you expect, and a fix that fits the rules in section 1 (dated levers, logged
assumptions, replay parity).

1. **Closure.** Is the econ plan → monthly block → close structure, with a structuralist closure and imports closing the goods market,
   sound for a small open economy under a currency peg? Where will it misbehave over 50 years (Gulf boom, devaluations, oil shocks)?
2. **Stochastic economy.** How should weather, world prices and other shocks give seed-level variation in the economy (C3) without
   breaking determinism or parity? Which shocks matter most?
3. **One owner per flow.** Is the staged retirement of old engines (live, partly replaced, replay only, archived) a good way to
   replace overlapping engines? Where are hidden double-counts likely (unemployment, poverty, imports, rents)?
4. **Households.** Is a 450-cell lognormal mixture with an LES and a subsistence floor adequate for poverty and politics? What should
   consumption v2 do about the saving blow-up?
5. **Government agent.** Is the utility (ideology, votes, pressure, crisis, foreign, cost, veto, allies, minister) with softmax choice
   a reasonable model of 1950s-60s cabinet behaviour? Are the family weights plausible? What is missing (bureaucratic capacity,
   implementation lags, corruption)?
6. **Opinion.** Why might policy changes (a ration price rise) fail to move approval (C18)? What linkage design would you recommend
   between prices, incomes, grievances and vote intention?
7. **Act effects contract.** Is forcing every Act to be expressible as set_param / switch / institution / programme / build the right
   discipline? What kinds of real legislation does it handle badly?
8. **The world as record + delta.** Are exact hat algebra, a GVAR-style response and event fates enough for Kerala's effect on world
   markets and India? Where could the delta be large enough to need a structural model?
9. **Validation.** For engines without backtests (agriculture, prices, firms, finance, the phase-3 to 5 engines), which real series
   from 1950-2000 Kerala, India or comparable states would you test them against?
10. **Process.** Is the halt method (user acts at sessions, the budget, campaigns and major draws; no builds mid-year) a sound way to
    keep a human in the loop over 60+ years? What would you automate or drop?
11. **Lever design.** With 2,351 levers (821 generated production rows), is the lever surface too large to steer or audit? How would
    you organise or reduce it?
12. **Anything else** that looks structurally wrong, implausible or likely to drift.

---

## 12. Glossary

| Term | Meaning |
|---|---|
| canon | what is true in the alternate world, approved by the user |
| World | the simulation state object stepped month by month |
| engine | a module with a key, phase, reads, writes and a step |
| channel | a state path other engines read |
| lever | a dated parameter that sessions, Acts or halts can move |
| link | a lever `*.live_from` that switches one engine's output into another |
| shadow | an engine that runs but whose outputs reach nothing unless a link is live |
| steer | the year's YAML of the user's decisions |
| halt | a stop in the canon run for the user to act |
| draw | a logged random outcome; major draws become proposals or halts |
| catalogue | the list of policies the government agent and the user can adopt |
| ME year | the Malayalam Era fiscal year, July to June; the budget is in July |
| RBK | the Reserve Bank of Kerala |
| Rs lakh / crore | 100,000 / 10,000,000 rupees |
| divisions | the four divisions of the Kingdom (and the Islands) |

---

## 13. Repository map (pointers only)

| Path | What it is |
|---|---|
| `sim/kerala_sim/world/` | the World core: runner, steer, modes, ledger, checks, propose, lookahead |
| `sim/kerala_sim/world/engines/` | the ~75 engine adapters |
| `sim/kerala_sim/econ/`, `prod/`, `politics/`, `legislature/`, `monthly/`, `education/`, `land/` | engine kernels |
| `sim/params/` | engine configuration and frozen calibration constants; `engines.yaml`, `world_modes.yaml` |
| `sim/policy/params/` | the 2,351 levers; `readers.yaml`; `builds.yaml`; `catalogue/` |
| `sim/steer/` | the yearly steering files |
| `sim/runs/` | run outputs (canon runs, ensembles, archived halted runs) |
| `sim/design/` | the design notes D1-D45 |
| `sim/backtests/`, `sim/tests/` | backtests and tests |
| `collab/BUILDS-BEFORE-YYYY.md`, `collab/YYYY-halts.md`, `collab/YYYY-run-review.md` | the builds files, halt records, reviews |
| `.claude/skills/` | the year-cycle procedures |
| `timeline/`, `wiki/`, `state/` | the written history, the encyclopaedia, the world state and decision log |

---

## 14. Files to attach for the review

All paths are relative to the repository root. Line counts are as of 2026-11-22.

**Essential (attach these with this document)**
| File | Lines | Covers |
|---|---|---|
| `collab/review/levers-1962-01.md` | 2,455 | every lever and link with values at 1962-01 |
| `.claude/skills/simulate/SKILL.md` | 222 | the yearly cycle, halts, routes, mechanics that cost time |
| `.claude/skills/simulate/levers-and-links.md` | 117 | lever routes, catalogue families, halt levers, links in force |
| `.claude/skills/year-builds/SKILL.md` | 56 | the build session |
| `collab/BUILDS-BEFORE-1962.md` | 71 | the open builds and known faults |
| `sim/ENGINES.md` | 1,812 | engine registry, backtest results, the full assumption register (A-xx rows) |
| `sim/design/README.md` | 61 | design principles and glossary |

**The large engines' design notes** (`sim/design/`, about 9,200 lines in all; attach the whole folder if the context allows)
| File | Lines | Engine or topic |
|---|---|---|
| `D2-ledger.md` | 148 | stock-flow ledger, invariants, econ plan / monthly / close |
| `D3-coupling.md` | 184 | eight phases, channels, events, fixed-point blocks, random streams |
| `D5-decisions.md` | 289 | policy catalogue, government agent, budget, other agents |
| `D6-steering.md` | 128 | the steering file and commands |
| `D7-canon-conditioning.md` | 86 | deep engines over approved years |
| `D13-households.md` | 199 | household cells, LES, deprivation |
| `D14-named-entities.md` | 289 | actors registry |
| `D15-econ-integration.md` | 445 | economy review and integration (phases 0-4 built) |
| `D16-econ-phases-5-7.md` | 340 | investment, finance, balance sheets, validation |
| `D17-world-deviation.md` | 417 | the world as record + delta |
| `D20-production-layer.md` | 162 | production layer |
| `D21-public-finance.md` | 211 | payroll and the Plan |
| `D22-finance-sector.md` | 1,111 | banking and finance |
| `D24-education-research.md` | 233 | education and research |
| `D26-land-tenure.md` | 165 | land and tenure |
| `D27-programme-plan.md` | 140 | the engine programme, go-live and retirement rules |
| `D28-act-effects-contract.md` | 196 | Acts with real effects |
| `D29-parliament.md` | 150 | the House with the user in it |
| `D31-consumption-v2.md` | 139 | consumption v2 |
| `D33-infrastructure.md` | 281 | infrastructure |
| `D35-migration.md` | 230 | international migration |
| `D36-trade.md` | 267 | trade |
| `D37-society-v2.md` | 214 | caste and community |
| `D38-crime-justice.md` | 225 | crime, police and justice |
| `D42-cross-engine-links-audit.md` | 174 | the links audit and live dates |
| `D43-taxation.md` | 147 | taxation engine |

**Optional:** `sim/kerala_sim/world/README.md` (World core, partly outdated), `sim/steer/README.md` (steer keys),
`sim/MONTHLY.md` (calendar layers), `sim/policy/README.md` (lever file rules), `sim/params/government.yaml` (agent weights).
