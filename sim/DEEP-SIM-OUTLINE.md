# Deep simulation: outline (proposal, 2026-10-24)

*Status: outline accepted as the direction (2026-10-24). §9 is answered in `state/decisions.md` (Q1 agent decides and
the user approves forks; Q2 taluks; Q3 canon-conditioned retro-fill; Q4 and Q5 Claude's picks). The detailed design
is in `sim/design/` (phase D0, awaiting the user's approval). It sits above `BUILD-PLAN.md`: that file's phases P0–P2 are done and become the base this plan
builds on. P3–P7 are re-cut into the phases in §8.*

**The goal (user, 2026-10-24).** Simulate everything that can be simulated, month by month, with every knock-on
effect passing between engines. The user and Claude only **steer**: approve canon, give a year's directives and
proposals, fix things. They do not write menu weights, hazard flags, ledger rows or a script for each year.

---

## 1. What exists today (survey, 2026-10-24)

### 1.1 Strong foundations (keep)
- **World core** (`kerala_sim/world/`): one World state, an engine contract that declares what each engine reads
  and writes (with checked ownership), dependency order, lagged reads (`~path`), four modes per year
  (import/native/shadow/off), random streams keyed by engine and year, run folders, `diff` and `check`.
  336 tests pass.
- **Calendar**: seven cadence layers (M Q A S D T L) and real event series (`sim/calendar/`).
- **Deep-ish engines**:
  - `politics/`: sentiment by seat × community × class, movements, parties, FPTP, PR and MMP, government fall.
  - `legislature/`: the full procedure, the budget, the constitution-making module.
  - `econ/` E1: 13 sectors a year, a SAM-lite with stock-flow checks, fiscal, balance of payments, households.
  - The Development Fund kit.
- **Kits**: K1 hazard, K7 negotiation with effects, a first K2 (Elo → Poisson, in `monthly/kits.py`).
- **Data**: a large real-data digest (WDI, IMF, RBI, MOSPI, FAO, Pink Sheet, Census 2011 taluks, elections) and
  a disciplined assumption register.

### 1.2 Shallow or stubbed (World engines today)
| Engine | What it actually does | Gap |
|---|---|---|
| `population` | Legacy annual model, 3 communities × 4 divisions; no age structure | K5 cohort not built; no monthly births, deaths or migration by age |
| `society` | Legacy annual literacy and grievance; **policy paths held at 1947** | Does not respond to spending, schools or policy |
| `agriculture` | Rice only (three crops); reads rain *inside* a legacy function, not from `climate` | Coconut, rubber, tea, coffee, pepper, cardamom, cashew, tapioca, livestock and fish are absent |
| `money` | CPI = 0.8 × India's WPI + the rice premium; bank rate with no transmission | No banks, credit, deposits, interest channel or wages in prices |
| `commodities` | World prices × export volumes **frozen at 1949** | Supply does not respond (no vintages, no replanting) |
| `econ` | Annual; reads only the policy ledger and development ledger | Blind to strikes, floods, epidemics, politics; no monthly path; imports close the accounts as a residual; firms only on draw 0 |
| `hazards` | 14 hazards; base rate × multipliers from **dated flags Claude maintains** | Outcomes mostly do not feed back: an epidemic kills nobody in `population`, a flood damages no crop or capital, a strike stops only new plants |
| `negotiations` | K7 menus; **weights written by Claude each year** (A-NG3) | No relations state with memory; no leverage model |
| `legislature` | Deep procedure, but the **agenda is scripted** (A-LG-D1) | Bills do not arise from the state of the world |
| `sport` | Football league and inter-division championship | Nothing else |
| `people`, `flows` | Real people's death dates; lognormal draws of pilgrims and returnees | No careers, names or casting of actors in events |

### 1.3 Missing entirely
Health and epidemics (SEIR), demography v2 and the census, education flows, labour (unions, wages, bargaining),
land and tenure, plantations, fisheries, banking and credit, power and grid (partly inside `development`),
infrastructure and transport, crown, defence, territory, public order, community and religion, gender, justice,
media, culture, science, tourism, the diaspora and Gulf, environment, multi-sport, cricket, and a foreign-relations
state.

### 1.4 Why steering is still expensive
- **A script for each year.** 1951 alone has seven: `y1951.py`, `_run`, `_fund_path`, `_industry_options`,
  `_approve`, `_narr`, `_write`.
- **Hand-written inputs every year**: the K7 weights, the hazard facts and flags, the policy-ledger rows, the
  effect sizes and the legislature agenda.
- **The 1951 year proposal** ran to three parts and 513 lines.
- **The cause.** Nothing in the World makes decisions. The government, parties, unions, firms, households and
  foreign states have no agents, so Claude stands in for all of them.

---

## 2. Principles of the deep simulation
1. **Everything that moves is endogenous.** It is only set from outside if it is one of three things:
   - a real-world driver (the world outside Kerala: `drivers`);
   - an approved canon decision (the user's);
   - a logged shock with a cause.
2. **Every effect goes through a declared channel.** Nothing reads another engine's numbers inside a legacy
   function. Each channel is listed in the interaction matrix (§4), with its sign, its size and the data behind it.
3. **Conservation everywhere.** People, rupees, rice, power, land and capital are each held in a monthly
   stock-flow ledger. Invariants are checked every month. This is what makes knock-on effects automatic:
   - a flood destroys capital, so output falls;
   - lower output means lower tax and a smaller budget;
   - a smaller budget means cut spending, and more grievance.
4. **Cells for the many, agents for the few.**
   - Cells: the population, households and small firms are arrays (taluk × age × sex × community × class ×
     education).
   - Named agents: notable people, politicians, large firms, parties, unions, community organisations, foreign
     states.
   - This keeps a 75-year run in minutes and every number traceable.
5. **Deep where it changes the answer** (SPEC §1 still holds), but all of SPEC §2's domains get at least a
   mechanistic v1. Light colour models are allowed for minor sport and culture.
6. **Canon is a constraint, not an output to fudge.** Approved aggregates bind the deep engines in approved years
   (§7). New detail is added below them, never in place of them.

## 3. Target architecture (six layers)

```
 L6 Steering      steer/<year>.yaml · user proposals · directives · canon gates → auto year proposal
 L5 Narrative     salience → events with named actors (K8) → month files, wiki tables, infoboxes
 L4 Decisions     government · parties · unions · employers · community orgs · firms · households · foreign states
 L3 Domains       ~35 engines (demography … sport), each a monthly process on the shared schema
 L2 Coupling      channels (signals) + typed event bus + impact handlers + monthly SFC ledger + invariants
 L1 Core          World schema (taluk grid, cells, entities, stocks) · clock · modes · rng · runs   ← exists, extend
 L0 Drivers       real exogenous world (India, prices, oil, Gulf, rain, events) + alternate-world overrides
```

### L1 Core: the world schema
- **Space.** The 76 taluks in `taluks_base.csv` are the shared grid, with versioned geography from `politics/`.
  Divisions, districts and the nation are aggregations.
- **Population cells.** taluk × 5-year age band (single years inside K5) × sex × community/caste group (about 8:
  savarna Hindu, Ezhava/OBC, SC, ST, Syrian Christian, Latin Christian, Muslim, other) × class/occupation (about 6) ×
  education (about 5).
  - Kept sparse, as arrays. Every engine reads the same cells.
- **Entities**: people (K8), firms over a size threshold, institutions (schools, hospitals, universities), parties,
  unions, community organisations, papers, clubs, projects and assets (power stations, ports, roads), and foreign
  states.
- **Stocks** with units: capital by sector × taluk, land by use × tenure, money by holder, food stocks, reservoir
  storage, forest cover.

### L2 Coupling: what makes the knock-on effects real
- **Channels.** A typed catalogue of shared signals. Examples:
  - `prices.cpi[quintile]` and `labour.wage[sector, taluk]`;
  - `health.mort_mult[taluk, age]`, `damage.capital[taluk, sector]`, `power.shortfall[taluk]`;
  - `grievance[group, issue]`, `state.capacity`, `credit.rate`, `relations[country]`.

  Each channel has one owner, many readers, and a lag rule.
- **Event bus.** Hazards and decisions emit typed events with a payload (kind, place, sector, groups, size,
  duration, actors). Every engine registers **impact handlers**. For example:

  | Event | Handler | Effect |
  |---|---|---|
  | strike | `econ` | output lost = workers × days × sector productivity |
  | strike | `labour` | wage settlement |
  | strike | `politics` | news |
  | epidemic | `demography` | deaths by age |
  | epidemic | `health` | hospital load |
  | epidemic | `econ` | lost labour days |
  | flood | `agriculture` | crop loss by stage |
  | flood | `infrastructure` | damaged assets |
  | flood | `fiscal` | relief spending |
  | flood | `demography` | deaths |
  | riot | `public_order` | arrests |
  | riot | `politics` | grievance |
  | riot | `firms` | investment confidence |

- **Monthly SFC ledger.** A monthly social accounting matrix. Institutions: households by cell, firms by sector,
  government, the Reserve Bank, banks, and the rest of the world.
  - Each engine posts flows; the ledger checks that every flow has a counterparty and that stocks follow flows.
  - Balances checked each month: population (births − deaths ± migration), food, power and land.
- **Coupling scheme.**
  - **Gauss–Seidel**: inside a month, engines run in dependency order.
  - **Lagged reads** close the feedback loops.
  - **Fixed-point blocks**: a few tightly coupled blocks (prices ↔ wages ↔ demand) iterate to a fixed point
    inside the month.
  - **Annual engines**: annual-only engines either get true monthly dynamics or are bridged (Denton with seasonal
    profiles, BUILD-PLAN P2-4).
  - This is the standard "master algorithm" design from engineering co-simulation (FMI).

### L3 Domains
Each domain gets a monthly process on the schema; the depth table is §5.

### L4 Decisions: the layer that removes Claude from the loop
- **Policy catalogue** (data, not code). Each policy is a record:
  - its parameters (rates, amounts, rules);
  - its cost path and the channels it moves, with sizes and sources;
  - ideology coordinates on the politics axes;
  - stances of interest groups, prerequisites and lead times;
  - its origin: mirror-fate items arrive from the real Indian calendar, transplants from real Kerala, user
    proposals.
- **Tax and benefit rules as code.** Rates, thresholds and eligibility live as versioned, dated parameters. This is
  the OpenFisca idea: legislation is data that a microsimulation evaluates on the cells.
- **Government agent.** Each month, and at the budget, it scores the available policies by:
  - the party's ideology and its coalition partners' vetoes;
  - expected approval among its own voters;
  - fiscal room (from the SFC ledger);
  - pressure from movements, unions, community organisations and foreign states;
  - the ministers' own positions (K8).

  It draws by softmax. Chosen policies become bills; `legislature` passes or fails them on the seat count; passed
  Acts change the parameters. The legislature agenda then comes from the World, not from a script.
- **Other agents** (simple, rule-based utility, all data-driven):
  - **parties**: positions, splits and mergers (already in `politics/`);
  - **unions and employers**: wage demands and strikes as bargaining, not only hazards;
  - **community organisations** (NSS, SNDP, the dioceses, the Muslim League, Dalit bodies): demands and
    mobilisation;
  - **firms**: entry, investment and exit (K3);
  - **households**: fertility, schooling, migration and consumption choices in the cells;
  - **the Crown**: rules for reserve powers;
  - **foreign states**: a relations index with memory; each event moves relations, and relations plus leverage
    plus base rates from real analogues give the K7 weights. Claude stops writing weights.

### L5 Narrative
- Every event carries a **salience** score: size × novelty × who is involved × media reach. The month writer takes
  the top events by section.
- **K8 casting** names the actors (who led the strike, which minister, which district collector), using the names
  generator.
- Templates turn events into draft lines with markers and run ids, so writers edit rather than compose.
- `wiki`-ready tables (census, budget, election, league, medal, infobox) are generated from state (BUILD-PLAN I-6).

### L6 Steering
- One file a year, `sim/steer/<year>.yaml`, holds:
  - approved canon decisions;
  - **directives**: force or forbid an option, bias a weight, pin a date;
  - alternate shocks with their causes;
  - the user's proposals (a roadmap item becomes a policy-catalogue entry with the government agent's adoption
    probability, or a forced adoption).
- Generic commands replace the per-year scripts:
  - `world kickoff YYYY`: an ensemble of N seeds;
  - `world propose YYYY`: writes the year proposal automatically;
  - `world run`;
  - `world approve`.
- **How the year proposal is chosen.** It lists only the forks where the ensemble's outcomes diverge and matter:
  - the decision points the agents face, each with the distribution of choices;
  - big low-probability draws;
  - invariant or plausibility alarms.

  The user answers forks; Claude explains, checks and writes the prose.

## 4. The interaction matrix (built in the design phase)
- **What it is.** A table of engine × engine channels. Each channel records:
  - its direction and sign;
  - its functional form and size;
  - its data anchor and lag;
  - its test.

  It is the single place that says what affects what.
- **Tests.** Each row gets a *channel test*: perturb the input and check that the output moves with the declared
  sign and order of size.
- **The core loops it must close** (each one broken or missing today):
  1. **Rain to politics**: rain → crops by season → food balance → rice price → CPI by quintile → real wages →
     strikes and grievance → approval → government stability.
  2. **Disease and people**: epidemic → deaths by age → labour supply and orphans → schooling → literacy → fertility
     (with a lag) → population.
  3. **Commodity boom to industry**: commodity boom → export duty and the fund → development projects → power and
     jobs → industrial output → urbanisation and union membership.
  4. **Budget to the next election**: budget → schools and health posts → enrolment and mortality → the voters'
     education → ideology drift → the next election.
  5. **Gulf money**: Gulf demand (from causes) → emigration by cell → remittances → construction, land prices,
     consumption → inflation → the real exchange rate → tradables squeezed.
  6. **Land reform**: the land-reform Act → tenancy transfers → rents → incomes by class → grievance and party
     alignment → evictions and court cases (justice).
  7. **Neighbours and foreign relations**: India's or Sri Lanka's events → relations → trade terms and visas →
     migration and prices → politics.

## 5. Domain depth: target per engine (v-deep)
| Domain | Monthly state and process (target) | Anchor / backtest |
|---|---|---|
| Demography | K5 cohort on the cells; ASFR from education, income, child mortality; mortality from `health`; marriage age; migration by age profile; monthly births and deaths with a seasonal profile | SRS 1971–, censuses 1951–2011; real-mode TFR ±0.3 |
| Census | Decennial tabulation of the cells (age, religion, caste, literacy, workers by industry, urban, language, taluk) | Real census formats |
| Health | SEIR per disease × taluk (smallpox, cholera, malaria stock model, TB, plague, later Nipah, COVID); facilities and staff stocks; programme coverage → mortality multipliers | Ceylon DDT 1946–55, WHO, SRS IMR |
| Education | Enrolment flows by level × cell; teachers and buildings as capacity; exam pass rates; graduates by field; private and aided schools (community management) | Kerala education statistics, Sri Lanka |
| Agriculture | Crop × taluk area and yield by month of the crop calendar: rice (3 seasons), coconut (lagged rain response), rubber and tea (vintages), pepper, cardamom, cashew, tapioca, livestock; inputs (fertiliser from FACT, irrigation); price response of area | FAO, Kerala agri statistics |
| Plantations | Vintage capital (rubber 7-year gestation), replanting on price, estate labour by origin | Rubber, Tea, Coffee Board |
| Fisheries | Logistic stock × effort by craft; monsoon ban; mechanisation; conflicts | FAO FishStat, CMFRI |
| Land | Holdings by size × tenure × taluk; rents; reforms with evasion; land prices from remittances and credit; paddy conversion | NSS land rounds, Kerala land reform |
| Labour | Labour force by sector × taluk from the cells; wage bargaining by industry (union strength, inflation, profits); strikes as failed bargains; minimum-wage rules; the educated queue | Kerala strike statistics, coir and cashew wages |
| Firms | Large firms as agents (K3 entry, investment, exit, ownership, groups); small firms as cells; state enterprises; a stock index | Real Kerala firms as analogues |
| Econ (macro) | Monthly production from capacity × utilisation (power, strikes, damage); a demand closure; an input-output table (Kerala 1990s IO scaled back); prices from costs and markups | Real Kerala GSDP 1960–, Sri Lanka |
| Money and banking | RBK balance sheet, the peg and basket, reserves; banks, co-operatives and chit funds with deposits, credit and NPAs; an interest channel into investment and consumption; bank runs from the balance sheet | RBI district banking, CBSL |
| Fiscal | Rules as code for every tax; monthly receipts from the bases; spending by head from the decision layer; debt and interest; the budget document | Budgets ME 1124–, Ceylon |
| Trade | Exports by commodity × partner from supply and world demand; imports by need; tariffs and treaties from K7; port throughput | Pink Sheet, Comtrade, Cochin port |
| Migration and diaspora | Choice by cell: wage gap × access (visas, relations) × network stock × cost; destinations Gulf, Ceylon, Malaya, UK, US, India; returns on shocks; remittances | Kerala Migration Surveys, UN DESA |
| Power and infrastructure | Reservoir water balance from monthly rain; demand from sectors and households; load shedding; projects via K6; roads, rail and ports as capacity | KSEB, real projects |
| Climate and disasters | Real monthly rain; flood, landslide and cyclone damage = hazard × exposure × vulnerability by taluk; drought | IMD, IBTrACS; 1961 and 2018 floods |
| Environment | Forest cover, encroachment, sand and laterite mining, pollution, protected areas | Forest Survey of India |
| Public order and justice | Protests, hartals and riots as group-mobilisation thresholds (grievance × organisation × trigger); policing capacity; arrests and deaths; crime rates by type; landmark cases | NCRB, real incidents |
| Community and religion | Organisation strength, conversions, disputes (church factions, temple administration), reservations politics, inter-community tension | Real Kerala events |
| Gender | Women's schooling, work, marriage age, inheritance (marumakkathayam's end), political participation | Census, NFHS |
| Politics | Existing sentiment model, now fed by every channel; party organisation from membership and money; local-body elections | Existing backtests |
| Government and legislature | The decision layer (§3 L4) → bills; coalition bargaining; ministers from K8 | Ministry durations |
| Crown | The real royal line; health; regency; reserve-power rules | Real genealogy |
| Foreign and defence | A relations index with memory; K7 from relations; defence budget and force; peacekeeping; evacuations; maritime incidents | Small-state analogues |
| Territory | Mahé, Canara, the Tamil taluks, Periyar 1985; municipalities from urban thresholds | Real outcomes as analogues |
| Media, culture, science | K4 diffusion (radio, TV, phone, internet); papers' circulation; films a year and studios; institutes; prizes | Real Kerala, India, Sri Lanka curves |
| Sport | K2 for every sport the calendar lists; the talent pipeline from cells (participation × spending); against real fields | RSSSF, Olympedia, CricketArchive |
| Tourism | Arrivals from real world demand × attractions × policy × security | Kerala Tourism, Sri Lanka |
| People (K8) | Every notable: careers allocated by engines; deaths (real dates or life tables); honours; names generator | Real biographies (P-2) |

## 6. Calibration and validation of the coupled system
- **Real-mode twin.** Every engine gets a `real_kerala` switch: an Indian state, central transfers, India's
  policies as they really happened, the real Gulf. Running the *coupled* World 1951–2011 in that mode and scoring
  it against real Kerala (population, TFR, IMR, literacy, GSDP, CPI, election results, strikes) is the main test.
  It tests the interactions, not just each engine alone.
- **Parameter fitting.** History matching (rule out implausible parameter regions) then ABC on what remains, using
  the real-mode twin. Parameters without data take analogue-based priors, and the ensemble carries their spread.
- **Plausibility monitors.** Each month's indicators are compared against an envelope from comparable countries
  (Sri Lanka, Malaysia, Mauritius, Tamil Nadu, Kerala itself). An indicator outside the envelope raises an alarm in
  the year proposal; it is never silently clipped.
- **Ensembles.**
  - Every kickoff runs N seeds (30 by default).
  - Proposals quote bands, not single draws.
  - A tornado chart ranks the logged assumptions behind each big number.
- **Per-engine backtests** stay (`backtests/bt_<key>.py`), with the pass bar set before the build.

## 7. Approved canon (1947 – 1951) and the deep engines
- **Approved years stay in `import` mode.** Deep engines run over them in `shadow` (the retro-fill cycle,
  BUILD-PLAN §5).
- **Canon-conditioned runs.** In approved years a deep engine is constrained to the approved aggregates. For
  example, the cohort model is raked to the approved population totals, and the crop model to the approved rice
  output. The calibration offset is logged as an assumption; the output is never edited. Detail below the canon
  (ages, taluks, crops) becomes an amendment proposal.
- **Where a deep engine cannot meet canon** without an implausible offset, it raises a clash for the user. The user
  either accepts the offset or amends canon.

## 8. Phased plan (design → build)
| Phase | Content | Who | Gate |
|---|---|---|---|
| **D0 Design** | 1. World schema (cells, entities, stocks, units)<br>2. Channel catalogue and interaction matrix (§4)<br>3. Event taxonomy and impact-handler contract<br>4. Monthly SFC ledger and invariants<br>5. Policy-catalogue and rules-as-code format<br>6. Agent utility forms<br>7. The steering-file format and generated year proposal<br>8. Canon-conditioning rules | Claude, with Opus (`architect`) for 2, 4, 6; inline where possible | **User approves the design** |
| **A Backbone** | Schema and K5 cohort on taluk cells; event bus; SFC ledger; monthly bridge; generic `kickoff / propose / run / approve` commands; retire the per-year scripts | agy (Gemini) or Sonnet, one task at a time; Claude specs and reviews | 1951 re-runs from the generic commands and matches the approved 1951 month run in import, and in native within the ensemble band |
| **B Close the loops** | Climate → all crops; hazard outcomes into demography, econ, labour, infrastructure; econ monthly with utilisation; money with banks and interest; politics reads every channel | agy, two tasks at once when Scopes are disjoint | Channel tests pass; loops 1–4 of §4 visible in a 1952 native run |
| **C Decision layer** | Policy catalogue from the 1947–51 canon decisions and the real Indian and Kerala calendars to 1975; government agent → bills → Acts; unions and employers; community organisations; foreign relations with memory; K7 weights from relations | Claude designs the utilities (Opus for the hard parts); agy builds | A 1952–56 native run makes plausible policy choices with no hand weights; Claude's hand inputs fall to directives only |
| **D Domains** | In need-by order:<br>1952–56: health, demography v2, census, education, labour, land, plantations, fisheries, crown, defence, territory, public order<br>1957–75: banking, power and infrastructure, justice, community, gender, media, culture, science, cricket, tourism<br>1976–: Gulf and diaspora from causes, talent, environment, disasters, ageing | agy per engine; `sim-validator` on demography, health, econ, migration | Each engine's definition of done (BUILD-PLAN §2) and its channel tests |
| **E Narrative** | Salience, K8 casting, the names generator, event templates, wiki and table generators | agy plus `writer` checks | A generated month file needs only light editing |
| **F Validation** | Real-mode twin 1951–2011; history matching and ABC; plausibility envelopes; performance (75 years × 30 seeds in minutes, numba where the benchmark showed gains) | Claude plus `sim-validator`; agy for the harness | A scorecard against real Kerala, failures reported |

Phases B–E overlap after A. Usage budget:
- **Code**: agy for all code; Claude writes specs and reviews.
- **Subagents**: at most 2 at once, 6 a session.
- **Opus**: used only for D0's hard parts and validator reviews.

## 9. Questions for the user (they change the design)
1. **Who makes policy?** (a) The government agent chooses and the user approves forks (recommended); (b) the user
   chooses every major policy, and the agent only fills in the details.
2. **Resolution**: the 76 taluks as the grid (recommended), or districts (cheaper, less local politics).
3. **Approved years 1947–51**: canon-conditioned retro-fill with amendments (recommended), or leave them untouched
   and start the deep engines in 1952.
4. **Sequencing**: pause the year-by-year canon (1952 onward) during phases A–C (cleaner), or keep advancing years
   on the current engines while the deep engines are built in shadow (slower build, no gap in the story).
5. **Autonomous blocks**: once the decision layer works, may long spans (say 1952–60) run autonomously on
   recommended options, stopping only at forks above a set importance?

## 10. References used for this outline
- **Agent-based macroeconomics at full scale**:
  - Poledna, Miess, Hommes, Rabitsch (2023), *Economic forecasting with an agent-based model*, European Economic
    Review 151 (IHS repository: https://irihs.ihs.ac.at/id/eprint/6453/).
  - WIFO slides: https://www.wifo.ac.at/wp-content/uploads/upload-3765/abm_slides.pdf
- **Stock-flow consistent accounting**:
  - Godley and Lavoie, *Monetary Economics*.
  - Python `sfc_models`: https://pypi.org/project/sfc-models/1.0.3
  - R `sfcr`: https://search.r-project.org/CRAN/packages/sfcr/index.html
- **Rules as code**:
  - OpenFisca: https://openfisca.readthedocs.io/
  - PolicyEngine: https://github.com/PolicyEngine
- **Dynamic microsimulation**:
  - LIAM2: https://liam2.readthedocs.io/en/stable/intro.html
  - JAS-mine: https://microsimulation.pub/articles/00151
  - DYNAMIS-POP (OpenM++): https://microsimulation.pub/articles/00205
  - SimPaths: https://microsimulation.pub/articles/00318
- **Agent-based framework (patterns only)**: Mesa, https://mesa.readthedocs.io
- **Calibration**:
  - History matching with ABC (JASSS 2022, DOI 10.18564/jasss.4791).
  - Policy-oriented ABMs: https://arxiv.org/pdf/2501.00616
- **Co-simulation of multi-rate models**:
  - FMI master algorithms: https://hal.archives-ouvertes.fr/hal-01610268
  - Step-size control: https://2012.international.conference.modelica.org/proceedings/html/pdf/ecp12076205_SchierzArnoldClauss.pdf
- **Game designs for policy and population coupling** (as patterns, not data):
  - Victoria 3 pops and markets: https://admin-forum.paradoxplaza.com/forum/developer-diary/victoria-3-dev-diary-4-goods.1479730
  - Democracy (Positech), policies acting on voter groups: https://en.wikipedia.org/wiki/Democracy_(video_game)
  - Dwarf Fortress world history and Legends log: https://dwarffortresswiki.org/index.php/DF2014:World_gen
