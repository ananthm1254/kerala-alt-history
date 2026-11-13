# D17. The world, 1956 to now: the real record plus a deviation layer (approved, 2026-11-13)

*Status: **approved by the user on 2026-11-13**, decisions U1 to U7 as recommended (section 9); nothing here is built
yet. It adds a world model around the Kerala engines and amends one canon principle (butterfly rule 4, decision U2;
`canon/butterfly-rules.md` is updated). Prior work this design draws on is in `research/world-sim-prior-art.md` and
summarised in section 10. First build brief: `collab/tasks/T-0117-d17-w0-world-record.md` (phase W0).*

The user's request (2026-11-13): simulate the whole world from 1956 to now and tie Kerala's engines into it. Changes
in Kerala should mostly have little effect, but should reach the world where they really would. In a normal scenario
the simulation should match real events and the real economic and political landscape.

Read for this note: `canon/butterfly-rules.md`, `sim/MONTHLY.md` section 3, `world/drivers.py`,
`params/drivers.yaml`, `params/driver_overrides.yaml`, `params/econ_external.yaml`, `D5-decisions.md` section 6.6, the
headers of `engines/foreign.py`, `commodities.py`, `drivers_m.py`, `world/india_calendar.py`, and the coverage of the
tables in `sim/data/processed/econ/`. No code was run and no test suite was run for this note.

Real-world statements marked † are from Claude's memory and must be sourced before they enter a build brief.

## 1. The central idea
A free-running model of the world cannot reproduce real history. Small errors compound within a few years, and no
amount of work removes that. So the world is not generated. It is **replayed, with a deviation layer on top**:

`world(t) = record(t) + delta(t)`

- `record(t)` is what really happened: every series and every dated event, from sources.
- `delta(t)` is what the alternate Kerala changes. A model computes only this.

Three properties follow.
1. **Identity.** With zero deltas the world is the real world, figure for figure and event for event. This is the
   "normal scenario" match, and it holds by construction.
2. **Locality.** Kerala is small, so most deltas are zero or tiny. Detail is built only where deltas are large.
3. **Traceability.** Every difference from the real world has a named cause that leads back to Kerala.

The model therefore never needs to explain why the world is as it is. It only needs to get **responses** right: if
Kerala ships less pepper, what happens to the price; if Kerala's workers are not counted as India's, what happens to
India's balance of payments.

This is an established shape, not a new one (section 10). Trade economists compute counterfactuals as changes from
observed trade ("exact hat algebra"). Climate modellers pin part of a model to observations and read the rest as the
response ("pacemaker" experiments). Global macro models link countries by trade-weighted averages of each other's
movements (GVAR). The design uses each of these for the job it was made for.

## 2. What exists today
| Piece | Where | State |
|---|---|---|
| Real series the World reads each month | `world/drivers.py`, `params/drivers.yaml` | six commodity prices, India's wholesale index, the rupee-dollar rate; the files cover 1948 to 1960 |
| Changes to a real series | `params/driver_overrides.yaml` | a factor written by hand, each needing the user's approval; empty |
| Kerala's exports by partner | `params/econ_external.yaml` | 16 export lines; four partners (India, Ceylon, Gulf, rest of the world) with **fixed shares** (A-EC29); Europe is 0.6 of the rest of the world (A-TR-7) |
| Relations with foreign states | `engines/foreign.py` (D5 section 6.6) | a relation and a leverage per state, from Kerala's side only |
| Fate of each real event | `sim/MONTHLY.md` section 3, `research/real/YYYY.md` | five fates, decided by hand each year in the correlation table |
| India's policies | `data/india_policies.csv` | a dated list (9 rows) that opens mirror options for Kerala |
| Real calendars | `sim/calendar/real/` | 16 files: sport, India's and Ceylon's elections, Cold War, summits |
| World data in hand | `sim/data/processed/econ/` | PWT (25 countries, 1950-2019); WDI (21, 1960-2025); Pink Sheet monthly (71 series, 1960-2026); FAOSTAT crops (9, from 1961); IMF direction of trade and UN Comtrade for India and Sri Lanka only; migrant stock for 13 destinations from 1990 |
| Kerala engines on real policies | `econ` in `real` mode; runs `econ-1960-1990-real-s0` | exists for the annual economy |

### Gaps
| # | Gap |
|---|---|
| G1 | **Kerala cannot move any world price.** Every price is taken as given, including goods where Kerala is a large world supplier. |
| G2 | **Partner shares never move.** Kerala's exports do not follow its partners' growth, so the Gulf's rise after 1973 would not reach Kerala's trade. |
| G3 | **India is a calendar, not a country.** "India without Kerala" is never computed: its foreign exchange, food balance, seats and budget are the real ones. |
| G4 | **The world is thin.** 25 countries at most; events are gathered by hand a year at a time. |
| G5 | **No twin.** Nothing records what the real region did in each year, so the difference Kerala makes cannot be measured. |
| G6 | **Fates carry no reasons a program can read.** When something changes later, nothing finds the real events that should be looked at again. |

## 3. Principles
1. **Record first.** A series or event enters from a source or not at all (`sim/data/SOURCES.md`).
2. **Deviations, not levels.** Models are written in changes from the record. A model that is wrong about the level
   of the world cannot damage it.
3. **The input is a difference.** What the world receives is *alternate Kerala minus the real region* (section 4.2).
4. **Detail follows the size of the delta** (tiers, section 4.6).
5. **A real event changes only through a traced dependency.** No random drift (decision U1). This is Tetlock and
   Belkin's minimal-rewrite rule: change the Kerala antecedent only, and let a real event stand unless a mechanism
   from Kerala to that event can be named.
6. **A changed real event outside Kerala is canon**, so it goes to the user (decision U4).
7. **One period of lag** between Kerala and the world. Neither is solved inside the other.
8. **Parity.** With the layer off, or with zero deltas, every approved run replays bit for bit (rule 4 of
   `sim/design/README.md`).

This sits inside the approved butterfly rules. The distance, India and people rules are unchanged; the layer is the
machinery that applies them. Rule 4 ("prices and global markets follow real data") gains a clause (decision U2).

## 4. Architecture

### 4.1 The world record
One store, `sim/data/world/`, built by loaders like those in `sim/data/build_econ_*.py`.

| Table | Rows | Content | Datasets (in hand, or to fetch) |
|---|---|---|---|
| `country` | about 220 | codes with the dates each is valid; successor states (USSR, Yugoslavia, Pakistan and Bangladesh, Germany, Yemen, Vietnam, the Gulf emirates before 1971) | CEPII Gravity (country pairs from 1948) |
| `country_year` | country × year × series | population, GDP, income per head, prices, exchange rate, exports, imports, reserves, budget balance, regime type, leader, bloc | in hand: Maddison, PWT, WDI, IMF rates and prices. To fetch: Global Macro Database, V-Dem (regimes), Archigos (leaders), UN population |
| `price_month` | good × market × month | commodity prices, freight, interest rates | in hand: Pink Sheet from 1960, the 1948-60 manual files. To fetch: Jacks's commodity prices (from 1850; which of Kerala's goods it holds is not yet checked) |
| `trade_year` | exporter × importer × year (× good group where it exists) | bilateral trade | to fetch: CEPII TRADHIST (1827-2014), IMF direction of trade for the years after; UN Comtrade by good from 1962 |
| `people_flows` | origin × destination × year | migrant stocks and flows, remittances | to fetch: the World Bank bilateral migrant stocks (each decade 1960-2000); in hand: UN migrant stock from 1990. Bilateral remittances exist only as model estimates |
| `votes` | body × vote × country | votes in the UN General Assembly | to fetch: Voeten's roll calls (1946-2022) |
| `event` | one per real event | date, place, kind, actors, title, source, fate, `depends_on` (section 4.5) | `sim/calendar/real/`, `research/real/YYYY.md` |

- Annual for countries; monthly for prices and events.
- The existing calendar files and `india_policies.csv` move into `event` unchanged (their loaders keep working).
- Raw downloads above 10 MB stay out of git, as `raw/imperial_gazetteer_1908` does now.
- Most licences are not yet checked (section 10). Phase W0 starts with a licence and coverage check of each dataset.

**As found in W0 (T-0117, 2026-11-13; this note corrects the table above, which is kept as written):**
- There is **no `votes` table.** Voeten's file now holds country-year ideal points, not roll calls; they are in
  `country_year` as the series `unga_ideal_point`.
- **Bilateral migrant stocks start in 1990** (UN DESA); the World Bank's 1960-2000 matrices were not fetched.
- **Bilateral trade after 2014** covers only India's and Ceylon's exports to 16 partners (IMF DOTS). `trade_year` is in
  **British pounds** to 2014 (TRADHIST) and US dollars after: convert before any use.
- **Regime type and leader are absent** (V-Dem needs a sign-up form, the user's to fill; Archigos states no licence);
  the Global Macro Database is not used (academic and non-profit terms only); Jacks's prices are not fetched (login).
- Hazards: the series `pop` in `country_year` holds two units; `price_month` has no pepper after 1954, no copra after
  1960 and no cardamom. The two large tables and the raw downloads live outside OneDrive in
  `paths.WORLD_DATA` (default `C:/Users/anant/kerala-data/world-record`, override `KSIM_WORLD_DATA`; `sim/data/SOURCES.md`).

### 4.2 The twin and the delta vector
**The twin** is the Kingdom's territory in the real world: real Kerala state plus the districts the Kingdom holds
outside it. One table, `twin_year`: population, state income by sector, output and exports of each export line,
emigrants by destination, remittances received, central taxes paid and transfers received, seats in Parliament.
Sources: the RBI state tables already in hand (`rbi_states.csv`), the Kerala *Economic Review*, the censuses, the
Kerala Migration Surveys, and `research/real/YYYY.md`.

**Years with no figure are filled by estimate** (user, 2026-11-13: "figures can be guessed or extrapolated for years
where there are none"). The research table (`sim/data/manual/twin_year*.csv`, T-0118) holds only figures read from
sources. The build script makes `twin_year` from it and fills the rest:
- between two benchmark years, by interpolation (on the share of India's figure where India has a yearly series, so
  the twin follows India's real ups and downs);
- before the first or after the last benchmark, by extrapolating the nearest trend or share;
- for the Tamil Nadu, Karnataka and island parts, by their population share of a neighbouring area's figure;
- where nothing exists at all, by a stated guess.

Every filled value carries grade `E` (estimate) and the id of the rule that made it, so a sourced figure and an
estimate are never confused, and a later source replaces an estimate without touching anything else (A-WD13). No
further research is sent after gaps the fill can cover.

**The delta vector** is published each month by a new engine, `worlddelta`:

| Channel | Content (alternate minus twin) |
|---|---|
| Goods | exports and imports by good and partner, in tonnes and value |
| People | emigrants by destination; students and professionals abroad |
| Money | remittances; reserves held abroad; borrowing and aid received |
| State | memberships, votes, treaties, ports and bases, recognitions (not a difference: the twin had none) |
| Persons | real Kerala-born people absent from the offices they really held outside Kerala (P-2) |

`worlddelta` only reads what other engines already publish (`econ_m`, `imports`, `migration`, `foreign`, `actors`).
It owns `world.delta` and nothing else.

### 4.3 India without Kerala
India is where the delta is largest, in two parts. The research found no better method than this split: a synthetic
control cannot build "India without 4% of itself", and plain subtraction is more direct.
- **Accounting (exact).** India's record minus the twin: people, income, exports, foreign exchange earned, food
  grain needs, taxes and transfers, seats.
- **The border.** The secession literature models a new border as a rise in trade costs between the two states
  (Figus and others 2025). Here that is one parameter, the cost of Kerala-India trade over trade inside India
  (A-WD10). The Treaty of Friendship keeps free trade, so its default is small; it is not zero, because there is a
  customs line, a second currency and a permit.
- **Response (modelled).** What India does about it. Rubber, coconut oil and spices become imports paid in rupees
  under the Treaty of Friendship. The foreign exchange from Kerala's cashew, tea, pepper and coir, and later from
  Gulf remittances, is missing from India's reserves. Central grain is no longer sent to a deficit state†. The balance
  of payments, reserves and import controls move.

The opening position is the state at 1 January 1957 (decision U3). The differences built up over 1947 to 1956 are
taken as accounting only (assumption A-WD2).

India needs its own reduced model by state (section 4.6). Its design is a separate note (D18) once phase W4 is
reached; this note fixes only its inputs and outputs.

### 4.4 Transmission
Each channel has one small model in changes. Method names and parameter sources are in section 10.

**(a) Commodity markets.** For a good where Kerala supplies share `s` of the world market, a change in Kerala's
shipments of `q%` moves the world price by

`p% = − s × q% / (η + (1 − s) × ε)`

where `η` is the world demand elasticity and `ε` the supply elasticity of other producers, each with a short-run and
a long-run value. Tree crops respond over years, so `ε` is close to zero at first. This is the standard result for
one large supplier in a log-linear market. The big agricultural outlook models (OECD-FAO Aglink-Cosimo, IFPRI
IMPACT) have the same structure, but their code is not open and they do not appear to cover spices or coir.
- Built for a good only when Kerala's share of world exports reaches 5% in some decade (A-WD4). Candidates: pepper,
  cardamom, coir, cashew kernels, mineral sands. Tea, rubber and coconut oil are probably below it; the shares are
  measured from the record before any model is built.
- **Elasticities are thinly sourced** (A-WD5). What the research found, all from search summaries and none of it
  for the world market as a whole:

  | Good | Figure | What it measures |
  |---|---|---|
  | Pepper | 0.14 to 0.68 | import demand, 1980-99, markets not stated |
  | Natural rubber | 0.22 | short-run supply, an old World Bank world model |
  | Natural rubber | 0.03 to 0.04 short run; 2.2 long run | Thailand's planted area |
  | Black tea | 0.32 to 0.80 | demand, selected markets (FAO) |
  | Cashew | 1.3 | India's import demand only |
  | Coconut oil, cardamom, coir | none found | |

  They agree on the shape: little response in the short run, much more in the long run. Phase W2 opens with a proper
  review (the papers read in full, the International Pepper Community's work, the commodity studies of the World
  Bank). Until then every value is an assumption with a range, and check V4 is the test.
- The price delta reaches every other producer of the good as a change in export earnings (channel d).
- Kerala's own supply response stays in the Kerala engines. They see the new price next month.
- Monazite and thorium are not a market. They go through negotiations (`foreign`).

**(b) Trade partners: exact hat algebra.** The method is Dekle, Eaton and Kortum's (2008), as set out by Costinot and
Rodríguez-Clare. A trade model is solved in proportional changes (`x̂` = new over old), so the things nobody can
observe (productivities, trade costs) cancel. It needs only the observed bilateral trade matrix, each country's
income, and one trade elasticity `θ`. With `λ_ij` the share of country `j`'s spending that goes to goods from `i`:

`λ̂_ij = (τ̂_ij ĉ_i)^(−θ) / Σ_k λ_kj (τ̂_kj ĉ_k)^(−θ)`
`ŵ_i Y_i = Σ_j λ_ij λ̂_ij (ŵ_j Y_j + D_j)`

where `ĉ_i` is the change in `i`'s cost of supply (its wage change over its productivity change), `τ̂_ij` the change
in the trade cost from `i` to `j`, `Y` income and `D` the trade deficit, held fixed. The build brief takes the exact
system from the handbook chapter, not from this note.
- **How it is used here.** The record's matrix has no Kerala: its trade is inside India's row. Step one splits
  India's row and column into the twin and the remainder, from the twin's trade (section 4.2). Step two applies the
  changes: Kerala's supply (alternate over twin), the Kerala-India border cost (A-WD10), Kerala's own tariffs and
  treaties. The solver returns the change in every country's trade shares and income.
- **Run once a year** on that year's observed matrix. The method is a static comparison, so the record supplies all
  the movement over time (the Gulf's rise, Europe's recovery) and the solver supplies only the delta.
- **What it replaces.** The fixed partner shares (A-EC29) and the 0.6 rule for Europe (A-TR-7). Kerala's partner
  shares for each good follow the twin's real destinations, moved by the solver's changes. This closes G2.
- **`θ` = 4**, range 4 to 8 (A-WD9): about 4 from Simonovska and Waugh, 7.5 to 9.5 by Eaton and Kortum's method.
- **Its limit.** The model treats each country's goods as different from every other's. That is wrong for
  commodities, which is why goods over the 5% threshold get their price from (a) and only their split by partner
  from here.

**(c) Labour and remittances.** Each destination's demand for foreign workers comes from the record. Kerala's
migration engine supplies the push. Where the alternate Kerala sends fewer or more workers than the twin, other
origins fill part of the gap (a substitution parameter, A-WD6), and their remittances move. No published method was
found for this channel; it is this design's own.

**(d) Country response: the GVAR link, calibrated.** In a global VAR (Pesaran, Schuermann and Weiner 2004) each
country's model takes "foreign" variables that are trade-weighted averages of the other countries' variables, and a
shock spreads through those weights. The design keeps that link and drops the estimation: for tier 1 and 2 countries

`Δy_i(t) = ρ_i Δy_i(t−1) + β_i Σ_j w_ij Δy_j(t−1) + γ_i Δtot_i(t)`

with `w_ij` from the bilateral trade matrix of that year and `Δtot` the terms-of-trade delta from (a).
- It cannot be estimated as a GVAR from 1956: the published data start in 1979 and are quarterly.
- The research did not find published values for `ρ`, `β` and `γ`. They are calibrated and tested by V4 (A-WD11).
- Ray Fair's multicountry model has open equations (imports, exports, a trade-share matrix linking them). They are
  the template for the tier 1 reduced models of section 4.6.
- Tier 3 countries have no response.

**(e) Diplomacy.** `foreign` already holds Kerala's relations. The world side adds the record of votes and
alignments. A Kerala vote or act changes a real outcome only under the margin rule (section 4.5).

**(f) Persons.** The sport rule in `sim/MONTHLY.md` generalised: a real result outside Kerala stands unless a
Kerala-born person was decisive in it. Decisive cases are flagged as events with a dependency.

### 4.5 Event fates
The five fates stay. Each real event gains `depends_on`: a short list of conditions on world variables or on other
events.

| Kind of condition | Example |
|---|---|
| A level | India's reserves cover under N weeks of imports (the 1991 crisis) |
| A margin | an election won by under X points; a vote carried by under k votes |
| A person | a named Kerala-born person holds the office |
| Another event | the event it answered did happen |
| None | far from Kerala in distance and cause: replay (the default) |

Each month, before Kerala's engines run, the fate engine checks every event due against `record + delta`.
- **Condition holds:** the event happens as recorded.
- **Condition fails:** the event is a **fork**. The user gets a proposal with the evidence: the real margin, the
  delta, the chain of causes back to Kerala, and options. The approved outcome becomes a ◇ event with its own
  effects.
- **Reopening:** events that depend on a changed event are re-checked. This is G6.

**The margin rule.** A quantitative event changes only when the delta is larger than the real margin. A Kerala vote
decides only a vote that was carried by one. A one-point swing does not change an election won by ten.

**Effort is bounded.** Only events in tier 1 countries, or touching a channel of section 4.4, get conditions. The
correlation table in `research/real/YYYY.md` gains one column; the `year-research` skill fills it.

### 4.6 Tiers
| Tier | Countries (proposed, decision U5) | What it has |
|---|---|---|
| 1 | India (by state); Ceylon; Pakistan, and Bangladesh from 1971; the Gulf states as a group, then singly; Britain to about 1970 | a reduced model in deviations: balance of payments, reserves, budget, prices, output; a politics block with real results as the baseline and swing as the delta; conditions on its events |
| 2 | about 30: the large economies, the other producers of Kerala's goods, the main destinations of its people | a `country_year` row plus the response of 4.4 (d) |
| 3 | everyone else | the record |

A tier 1 model is not a second Kerala. It has no households, firms or taluks. It is the smallest model that carries
a delta from one of its accounts to another.

**Promotion.** A country moves up a tier when its largest delta stays above a threshold for two years running
(A-WD7). The move is logged and reported.

### 4.7 Coupling and timing
| When | Step | Owner |
|---|---|---|
| Month, first | fate engine checks events due; forks stop the run as other forks do (D6) | `worldfate` |
| Month, drivers | `drivers.month` = record + last month's price and demand deltas; `drivers.delta` shows the split | `drivers` |
| Month, last | `worlddelta` collects Kerala's delta vector | `worlddelta` |
| Month, last | commodity markets step (prices for next month) | `worldmarkets` |
| January | annual step: trade partners, labour demand, tier 1 and 2 responses, India's accounts | `worldyear` |

- Kerala's engines read the same channels as now, so none of them changes.
- The world engines draw almost nothing. Where they do, each draw is keyed by year and event id, not by the order
  of the run (`world/rng.py` already works this way). One change then moves only the draws it should, and zero
  deltas reproduce the record exactly.
- **A world delta is the difference of two world steps from the same seed**, as in a pacemaker experiment: one fed
  Kerala's delta vector and one fed zeros. Where draws matter, it is read from an ensemble, not from one pair.
- The computed deltas replace hand-written entries in `driver_overrides.yaml`. That file stays for the user's own
  shocks.

## 5. Checks
| # | Check | Passes when |
|---|---|---|
| V1 | **Identity** | with the twin fed in as Kerala, every delta is zero and the world equals the record |
| V2 | **Parity** | with the layer off, the approved runs replay bit for bit |
| V3 | **Twin** | the Kerala engines in real mode, on real policies, stay within stated bands of the twin |
| V4 | **Responses** | each transmission model, run on a real shock it was not fitted on, lands within a stated band of what happened (a real crop failure and its price; an oil price rise and Gulf labour demand; a devaluation and trade) |
| V5 | **Adding up** | export deltas equal import deltas across the world; workers who do not go to one place are somewhere |
| V6 | **Locality report** | each year, a table of the largest deltas by country and series, each with its chain of causes; a delta with no cause is a fault |
| V7 | **Synthetic Kerala** (a report, not a gate) | a synthetic control (Abadie; the open Python package `pysyncon`) builds a comparison Kerala from other Indian states, to show beside the twin and the alternate path |

V4 and V7 use the comparators as guides, not targets, as the user ruled on 2026-11-11.

## 6. Limits
- **The response of people in power cannot be computed.** What Delhi does without Kerala's foreign exchange is a
  judgement with evidence. Those cases are forks.
- **Deltas accumulate.** By the 1990s South Asia and the Gulf will sit visibly off the record. Elsewhere the world
  will be the real one to within rounding.
- **The record lags.** The last two or three years of most series are provisional or missing.
- **1947 to 1956 are approved without this layer** and are not restated.
- **Elasticities for small commodities are weakly known.** Each carries its source and a range, and V4 tests them.
- **The usual finding on new states runs the other way.** A study of countries that became independent between 1940
  and 2016 finds income per head about 24% lower after ten years on average, less where trade stayed open (Reynaerts
  and Vanschoonbeek 2022). Canon already has Kerala doing better, with free trade with India. That is a deliberate
  departure from the base rate, and it is logged as one (A-WD12).
- **The research behind section 10 rests on search summaries.** No paper was read in full. Each build phase starts
  by reading its sources.

## 7. Assumptions to register (in `sim/ENGINES.md` when built)
| Id | Assumption | Grade |
|---|---|---|
| A-WD1 | The world equals the record wherever no delta reaches it | the design |
| A-WD2 | India at 1 January 1957 is its record minus the twin; no response built up over 1947-56 is carried | weak |
| A-WD3 | Kerala and the world meet with a lag of one month (prices) or one year (incomes, trade shares) | choice |
| A-WD4 | A commodity market model is built at a 5% share of world exports in any decade | choice |
| A-WD5 | Demand and supply elasticities by good, short and long run | from sources, with ranges |
| A-WD6 | Share of a labour gap in a destination that other origins fill | weak |
| A-WD7 | Promotion thresholds between tiers | choice |
| A-WD8 | An event with no listed dependency replays | the design (butterfly rule 1) |
| A-WD9 | Trade elasticity `θ` = 4, range 4 to 8 | from sources |
| A-WD10 | The cost of Kerala-India trade over trade inside India: small, above zero | weak |
| A-WD11 | The response coefficients `ρ`, `β`, `γ` of section 4.4 (d) | weak; calibrated, tested by V4 |
| A-WD12 | Kerala's path departs from the average outcome of new states (about −24% income at ten years) | canon; stated, not modelled |
| A-WD13 | Twin and world-record years with no figure are interpolated, extrapolated or guessed, each marked grade `E` with its rule | user, 2026-11-13 |

## 8. Build plan
Each phase ends at a gate, and nothing is live before the user approves it. The year cycle is not blocked: phases
W0 and W1 change no number.

| Phase | Work | Gate | Kind of work |
|---|---|---|---|
| W0 | Licence and coverage check of each dataset; the world record: tables, loaders, the `event` table with the existing calendars moved in | coverage report; V2 | mechanical |
| W1 | The twin and `worlddelta`, in shadow (it publishes; nothing reads it) | V1, V2, V3 | research, then mechanical |
| W2 | Commodity markets: an elasticity review from the papers themselves, shares measured, models for goods over the threshold, shadow for one year | V4 for each good, V5 | research, design, small build |
| W3 | Trade partners: India's row split into twin and remainder; the hat-algebra solver (a fixed-point loop, small) | V1 (no change in gives no change out), V4, V5; 1956 partner shares reproduced in the base year | design, build |
| W4 | India: accounting, then the reduced model by state (D18) | V1, V4 on India's real crises | heavy design |
| W5 | Event fates: `depends_on`, the fate engine, reopening; the `year-research` column | a replay of 1957 with no false forks | build, then yearly research |
| W6 | Ceylon, Pakistan, the Gulf, Britain; labour and remittances | V4, V5 | design, build |
| W7 | Tier 2 responses and promotion | V5, V6 | build |

Order of value: W0 and W1 first, because they measure how large the deltas are and so show how much of the rest is
worth building. W2 gives the first feedback into Kerala. W4 is the largest piece.

## 9. Decisions for the user
**All seven approved as recommended** (user, 2026-11-13: "Approve as recommended"). The "Recommended" column is what
holds.

| # | Decision | Recommended | Alternative |
|---|---|---|---|
| U1 | How far small changes spread | **Strict causal links**: an event changes only through a traced dependency | random drift as well: closer to how history behaves, but it breaks the match with the record and cannot be tested |
| U2 | Butterfly rule 4 (approved canon) | amend to: "Technology, prices and global markets follow real data, **plus a computed deviation where Kerala's own share is large enough to move them**" | leave as is: Kerala moves no world price (G1 stays) |
| U3 | Start | shadow from 1957-01; first live piece (commodity prices) from 1958-01; 1947-56 not restated | live at once in 1957 |
| U4 | Who decides a changed real event outside Kerala | every one is a fork for the user, in the year proposal where it can wait | the engine decides small ones by rule and reports them |
| U5 | Tier 1 list | as in section 4.6 | add Malaya and Singapore (rubber, emigrants); or India and Ceylon only |
| U6 | Depth of India | a reduced model by state | national totals only |
| U7 | Priority | W0 and W1 in the background now; W2 onward after D16's phase 5 is live | all of it after the 1957 year |

## 10. Prior work used
From `research/world-sim-prior-art.md` (a Sonnet researcher, 2026-11-13; about 30 web searches, **search summaries
only**; sources, links and the "Not verified" list are in that file).

### 10.1 Methods adopted
| Prior work | Used for | How closely |
|---|---|---|
| Exact hat algebra (Dekle, Eaton and Kortum 2008; Costinot and Rodríguez-Clare's handbook chapter) | trade partners, section 4.4 (b) | the method as published, written in Python (no package found; the solver is small) |
| Trade elasticity: Simonovska and Waugh; Eaton and Kortum 2002 | `θ`, A-WD9 | their values |
| GVAR (Pesaran, Schuermann and Weiner 2004) | country response, section 4.4 (d) | the trade-weighted link only; calibrated, not estimated |
| Ray Fair's multicountry model (open equations) | tier 1 reduced models | as a template for equation forms |
| Accounting subtraction; secession as a trade cost (Figus and others 2025) | India without Kerala, section 4.3 | the approach |
| Synthetic control (Abadie and Gardeazabal 2003; Abadie, Diamond and Hainmueller 2010); `pysyncon` | check V7 | the package as it is |
| Pacemaker experiments in climate modelling | the whole design; the delta as a difference of two runs | as an analogue |
| Tetlock and Belkin (1996), the minimal-rewrite rule | principle 5; decision U1 | the rule |
| Draws keyed by event, from work on repeatable counterfactual runs | section 4.7 | already the project's practice |
| Structure of Aglink-Cosimo and IMPACT | commodity markets, section 4.4 (a) | structure only |

### 10.2 Looked at and not used
| Prior work | Why not |
|---|---|
| NiGEM, Oxford Economics, G-Cubed, the IMF's GIMF and FSGM | commercial or code not found; modern data only |
| The GVAR Toolbox | MATLAB; its data start in 1979 |
| International Futures (Pardee Center) | free to use; its historical start year was not checked. Worth a second look in W0 |
| Aglink-Cosimo and IMPACT as code | not open as far as found; spices and coir probably not covered |
| A ready tool that replays history with one change | none found that is mature |

### 10.3 Not yet verified (carried into the build phases)
*Updated after W0 (2026-11-13):* licences are checked in `sim/data/world/COVERAGE.md`; Jacks's prices were not
fetched (login), so their coverage of Kerala's goods is still unknown; UN population (WPP 2024) is in hand.
- Licences of most datasets; whether Jacks's prices cover pepper, tea, rubber, coconut oil or cashew.
- World-market elasticities for every one of Kerala's goods (section 4.4 (a)).
- The start years of Fair's country data; sector-level trade elasticities; GTAP.
- Case studies of Singapore in 1965 and Bangladesh in 1971; the border-effect literature (McCallum).
- UN population data, election databases and recent event datasets (not searched).
