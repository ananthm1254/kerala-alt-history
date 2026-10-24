# Engine Roadmap (1947 onward)

This file lists what the monthly simulation has to simulate, and the engines to build for it. It is a plan, not a
register. Once an engine is built and backtested, it moves to `sim/ENGINES.md`. Each engine is built **when the
timeline first needs it**, which is the need-by column. Cadence layers (M, Q, A, S, D, T, L) are defined in
`sim/MONTHLY.md` §1. The calendar items that call each engine are in `sim/calendar/*.yaml`, keyed by the engine
key below.

Kerala fights no wars. Military work is limited to:
- force structure under armed neutrality;
- UN peacekeeping;
- evacuating citizens;
- border and maritime incidents;
- disaster relief;
- Kerala's reaction to its neighbours' wars.

**Status:** **exists** (in `ENGINES.md`) · **extend** (an existing engine needs a post-1947 version) · **package**
(code exists but is not yet wired in) · **new**.

---

## 1. Shared kits
Most engines are instances of a few generic models. Build each kit once, the first time an engine needs it. That
keeps the engines generic, and keeps them dynamic: a new competition or a new kind of company is new data, not
new code.

| Kit | What it is | Used by |
|---|---|---|
| **K1 hazard** | A yearly hazard `h = base × Π(driver multipliers)`, drawn monthly as `1 − (1 − h)^(1/12)`. Each hazard has an outcome sub-model: size, deaths, duration. The base rate comes from real event frequencies, in Kerala or in comparable places | government, labour, public_order, health, climate damage, money (bank runs), crown, justice |
| **K2 tournament** | Competitor ratings (Elo or Glicko per sport), a match or performance model per sport, and a format engine (league, groups, knockout, qualifiers). Outputs fixtures, results, tables, scorers and medal tables to `state/registries/records.yaml`. At international events Kerala is inserted into the **real field**, and only Kerala's own games are simulated (`MONTHLY.md` §3) | football, cricket, sport_multisport, sport_other |
| **K3 founding** | Births of firms, institutions, parties, clubs and papers: a Poisson rate by sector driven by state (income, credit, policy, technology wave). Real Kerala analogues supply candidate names and timing (transplants) | firms, science, media, culture, government (parties) |
| **K4 diffusion** | Bass adoption curves for technologies and services (electricity, radio, telephone, TV, mobile, internet), anchored to real Kerala, India and Sri Lanka curves and shifted by income and policy | media, infrastructure, science, health |
| **K5 cohort** | Population by age, sex, community and division, carrying people through schooling, work, migration and death | demography, education, migration, gender |
| **K6 project** | Infrastructure and institution projects: cost, duration and overrun drawn from a reference class of real Indian and Kerala projects. Cancellation and delay hazards | infrastructure, science, defence, environment |
| **K7 negotiation** | Treaties, memberships and disputes. The probability of each outcome comes from relations, leverage and the outcomes of real analogues; terms come from a menu | foreign, territory, trade, sport_federations |
| **K8 people** | The notable-people registry. Engines allocate careers (offices, posts, teams); deaths use real dates for real people (rule open, see §5) and era life tables for others; honours | people, government, crown, sport, culture |

## 2. Catalogue
### State, politics and law
| Key | Simulates (the events it produces) | Cadence | Data anchor and backtest | Kit | Status, need-by |
|---|---|---|---|---|---|
| `elections` | General elections, by-elections, local-body elections, the upper house, referendums; FPTP and then the change to MMP; candidates, turnout, seat results, swing | event (D, T) | ECI Kerala results 1957–2021 (pulled into `sim/data`), Bundestag MMP rules 2013–25. Backtest: reproduce real Kerala assembly seat shares from real inputs | — | **built 2026-10-20** (`politics/`: elections, sentiment, movements, parties, government, MMP); first general election ~1951 |
| `government` | Cabinet formation, coalition bargaining, no-confidence and dissolution, reshuffles, PM changes, party splits, mergers and new parties, leadership succession | M + T | Durations and splits of real Kerala ministries 1957–2021, and of Ceylon's | K1, K8 | **package** (`government.py`, `world.py`), 1947 |
| `opinion` | Monthly government approval and party polls, from the economy, inflation, scandals and events | M | Real Indian and Kerala poll swings; Ceylon. Backtest: an approval–inflation slope within published ranges | — | **package** (`polls.py`, `sentiment.py`), 1947 |
| `legislation` | The government's agenda becomes bills, bills pass or fail on the seat count, and passed bills become acts. Policy options come from mirror-fate items, plus court challenges | M | Real Kerala acts a year (count and kind). Real land-reform sequence 1957–69 as a transplant | — | **built 2026-10-20** (`legislature/`, background agent; constitution module included) |
| `crown` | Succession by real births and adoptions (P-2), the sovereign's health, reserve-power crises, honours lists, ceremonial | T + A | The Travancore royal line (real births and deaths) | K1, K8 | new, 1948 |
| `justice` | Landmark-case hazard on major acts (Kesavananda-type challenges to land reform), judicial appointments, crime rates by type | T + A | NCRB Kerala crime rates; the real landmark cases from Kerala | K1 | new, 1950s |
| `public_order` | Protests, hartals, communal incidents, insurgency (the Naxalite raids of 1968 as a transplant), policing; deaths and arrests | M + T | Real Kerala incident series; the existing grievance model (`engines/society.py`) | K1 | **extend** `unrest.py` and the society grievance block, 1947 |

### Foreign relations, defence and territory
| Key | Simulates | Cadence | Data anchor and backtest | Kit | Status, need-by |
|---|---|---|---|---|---|
| `foreign` | A relations index with India, Ceylon/Sri Lanka, Pakistan, Burma, the Maldives, the Gulf states, the UK, US, USSR, China and France. Treaties (trade, water, extradition, labour), envoys, state visits, memberships (UN with Cold War admission delays, Commonwealth, NAM, IAEA, WHO, IMF), and the reaction to neighbours' wars | M + event | Real admission histories of small states (Ceylon 1955, Burma 1948, Nepal 1955). Indian bilateral treaties as a template | K7 | **v0/v1 2026-10-20** (`monthly/kits.py` negotiate; menus in `periods/y1947_1948_canon.py`) |
| `defence` | Force size and budget under armed neutrality, procurement, a conscription option, the navy and coast guard, UN peacekeeping contributions, evacuations (Kuwait 1990, Libya 2011, Yemen 2015, Ukraine 2022), maritime and border incidents, disaster relief | A + T + event | Defence spending shares of Switzerland, Sweden, Ireland and Ceylon; UN peacekeeping contributor records | K1, K6 | new, 1948 |
| `territory` | Mahé and France (E10); Kerala and Mysore over Canara after India's 1956 reorganisation (E23); the Tamil taluks (Kanyakumari, the high ranges; the real 1954 agitation as a transplant); the Periyar lease expiry in October 1985 (E15); the island EEZ (UNCLOS 1982); districts, municipalities and city growth | L + event | Real outcomes as analogues (Mahé's de facto transfer to India in 1954; Pondicherry; the Kerala–Mysore border dispute in our history) | K7 | new, 1948 |
| `sport_federations` | Joining the IOC, FIFA/AFC, the Asian Games Federation, ICC (associate, then Test status as Ceylon got in 1981), FIDE and the SAF; bids to host and the results | event | Real admission dates of comparable small nations (Ceylon, Burma, Malaya) | K7 | new, **1947–48** (London, 29 July 1948) |

### Economy and money
| Key | Simulates | Cadence | Data anchor and backtest | Kit | Status, need-by |
|---|---|---|---|---|---|
| `macro` | Output by sector, driven by the world (India's growth, world trade, oil, commodity prices) and by policy regimes (planning, nationalisation, liberalisation); quarterly flash | A (+Q) | Real Kerala GSDP since 1960; Sri Lanka, Mauritius and Malaysia as small-economy comparators. Backtest: real Kerala growth from real inputs | — | **extend** `macro.py` v1, 1948 |
| `fiscal` | The annual budget document (revenue and spending by head), revisions, deficits, debt, new taxes, the economic survey | A (budget month) | Travancore-Cochin and Kerala budgets; Ceylon budgets 1948– | — | **extend** fiscal v2 to the planned v3, 1948 |
| `money` | The Reserve Bank of Kerala; the peg to the Indian rupee (the 1966 devaluation is a decision point); monthly CPI; reserves; interest rates; bank runs and failures; a float decision; chit funds and co-operative banks | M + T | India's CPI and WPI, INR/USD, the Ceylon rupee and its peg history. Backtest: Kerala CPI tracks India's under the peg | K1 | **v1 2026-10-20** (`monthly/economy_m.py`; peg, CPI, note issue) |
| `trade` | Exports by commodity (coir, cashew, pepper and spices, rubber, tea, coffee, seafood, monazite; later electronics, IT services, tourism) at real world prices; imports of rice; tariffs; the India trade treaty | Q | World Bank Pink Sheet (monthly from 1960), IMF IFS, Cochin port statistics | — | new, 1948 |
| `firms` | New important companies by sector, following the real technology waves (fertilisers and chemicals; rubber goods; electronics in the 1970s; IT in the 1990s); business groups; state enterprises; nationalisation and privatisation; failures; a stock index | A + T | Real Kerala firms as analogues (FACT, Keltron, the Technopark firms, CIAL). The `firms.py` v1 state at 1947 | K3 | **extend** `firms.py` v1, 1948 |
| `agriculture` | Yields from the crop calendar (three rice seasons, coconut, rubber, pepper, cardamom, tea, coffee, tapioca) × monsoon × policy (land reform; the Green Revolution as a mirror option); fish catch; food imports and rationing | M (seasonal) | FAO yields; Kerala agricultural statistics; the existing rice block (`economy.py`) | — | **v1 2026-10-20** (`monthly/economy_m.py`: three rice crops, imports, ration) |
| `labour` | Unions, wage rounds, strikes and lockouts (coir, cashew, plantations, transport, public sector), minimum wages, unemployment (educated unemployment especially) | M + T | Kerala strike and lockout statistics; real coir and cashew wage history | K1 | **extend** the grievance block, 1947 |
| `migration` | Gulf labour demand (oil price, construction), the stock of emigrants, remittances, returns (Kuwait 1990, 2008, COVID-19 2020), registration of Malayalis abroad under the 1947 citizenship law, emigration to the West | A/Q | Kerala Migration Surveys (CDS, 1998–), Gulf oil output and construction data | K5 | new, 1948 (registration), ~1970 (Gulf) |
| `tourism` | Arrivals and earnings from real world and Indian demand × policy and branding | A | Kerala Tourism statistics; Sri Lanka | — | new, 1960s |

### People and society
| Key | Simulates | Cadence | Data anchor and backtest | Kit | Status, need-by |
|---|---|---|---|---|---|
| `demography` | Cohort model v2: the fertility transition, mortality, urbanisation, monthly births and deaths, census output (1951, 1961 …) | A (+D) | Real Kerala TFR, CDR and IMR 1951–2021 (SRS); censuses. Backtest: the real Kerala path from real inputs | K5 | **extend** `demography.py` v1, 1948 |
| `education` | Enrolment, exam results, universities and institutes founded, graduates, brain drain | A | Kerala education statistics; Sri Lanka. The literacy block of `society.py` | K5, K3 | **extend**, 1948 |
| `health` | SEIR epidemics (smallpox to 1977, cholera, malaria, Nipah 2018, COVID-19 2020; real global outbreaks enter as shocks), CDR, IMR, life expectancy, hospital capacity | M (outbreaks) + A | WHO; SRS; real outbreak parameters | K1, K4 | new, 1947 |
| `community` | Reservations policy, communal relations, church disputes (Orthodox and Jacobite), temple administration (Sabarimala), conversions, festivals (dates from the religious calendar) | A + T | Real Kerala events (transplants) | K1 | **extend** `society.py`, 1948 |
| `gender` | Women's work and political participation, the sex ratio, family law (marumakkathayam's end) | A | Real Kerala series; census | K5 | new, 1950s |
| `people` | The notable-people registry: life events, careers allocated by the other engines, honours, deaths | M | Real biographies (P-2); `wiki/_meta/entities.yaml` | K8 | **extend** the entities registry, 1947 |

### Culture, media and sport
| Key | Simulates | Cadence | Data anchor and backtest | Kit | Status, need-by |
|---|---|---|---|---|---|
| `media` | Newspapers, a national broadcaster in place of All India Radio, television (a 1980s Doordarshan analogue), telephony, the internet; press-freedom events | A | Bass curves on real Kerala, India and Sri Lanka adoption | K4, K3 | new, 1950 |
| `culture` | Film (films a year, box office, studios, awards, a Kerala entry for the Oscars' foreign-language film award), literature and prizes, music and arts, festivals and their dates | A + event | Lists of Malayalam films by year; real awards history | K3, K8 | new, 1948 |
| `sport_multisport` | The athlete talent pipeline (population × participation × spending); performances at the Olympics, Asian, Commonwealth and South Asian Games drawn against the **real fields** by era; medal tables; national championships | S + A | Olympedia and OCA results; real Kerala-born athletes (P-2) | K2, K8 | new, 1948 |
| `football` | The national team (Asian Games, Asian Cup, World Cup qualifiers, SAFF, Merdeka); a domestic league and cup with works and club teams (Titanium, FACT, Premier Tyres, Kerala Police as analogues); the inter-division championship | S + A | RSSSF, World Football Elo Ratings, Santosh Trophy history | K2 | new, 1948 |
| `cricket` | The ICC Trophy, World Cups and Tests if granted; domestic first-class cricket | S + A | ESPNcricinfo, CricketArchive | K2 | new, 1950s |
| `sport_other` | Volleyball, basketball, hockey, athletics meets, the August snake-boat race (from 1952 if founded), chess, badminton; the records registry | A | Real results as distributions | K2 | new, light |

### Science, infrastructure and environment
| Key | Simulates | Cadence | Data anchor and backtest | Kit | Status, need-by |
|---|---|---|---|---|---|
| `science` | Institutes founded; the space question (Thumba: the first rocket launch was on 21 November 1963 in our history; a mirror option); thorium and atomic policy (monazite, the IAEA 1957, the NPT 1968); R&D spending; a prize hazard; the IT sector | A + event | Real Kerala and Indian institutions; Sri Lanka | K3, K6 | new, 1950s |
| `infrastructure` | Power plants (the Idukki analogue), grid demand, roads, the Kerala State Railway, ports (Cochin, Vizhinjam), airports (the 1999 CIAL model), metro; projects opened, delayed and over budget | A + event | KSEB statistics; real project histories | K6, K4 | new, 1948 |
| `climate` | Monthly monsoon from real rain (IMD to 2015; IMD and ERA5 after); flood and landslide damage given infrastructure; cyclones (IBTrACS; Ockhi 2017); the 2004 tsunami; droughts; the warming trend | M | Real rainfall. Backtest: damage against the real 1961 and 2018 floods | K1 | **extend** `climate.py` v1.2 (it is annual), **1947** |
| `environment` | Forest cover, Silent Valley (a transplant), pollution, coastal erosion, protected areas | A | Forest Survey of India; real cases | K6 | new, 1970s |

## 3. Data flow (who feeds whom)
- **climate** feeds agriculture, health and infrastructure through damage. Agriculture feeds money (rice prices),
  macro, opinion and demography.
- **The world** (real prices, oil, India's growth) feeds trade, macro and migration, then remittances. Migration
  feeds money (reserves), demography and education.
- **macro** feeds fiscal, then the budget, then legislation and opinion. Opinion feeds government, then elections.
- **firms** and **labour** feed public_order and opinion. **foreign** feeds trade, territory, defence and
  sport_federations.
- **people** is fed by every engine that hands out a career (government, elections, firms, the sport engines,
  culture). It feeds crown and the by-elections that follow deaths.

## 4. Build waves (driven by the real calendar)
| Wave | Period | Engines | Why then |
|---|---|---|---|
| **W0** | Aug 1947–1948 | climate (monthly), money, agriculture, opinion, government, legislation, foreign, sport_federations, sport_multisport (London 1948), fiscal v3 (the first sovereign budget), demography v2, labour | the first sovereign months; London 1948; the peg; tenancy reform |
| **W1** | 1949–1956 | elections (first sovereign general election), trade, firms v2, education, health, defence, territory (Mahé 1954; the 1956 border), football (Asian Games 1951), people, crown | Korea boom; census 1951; first election; E23 |
| **W2** | 1957–1975 | justice, community, media, culture, science (thorium, Thumba), cricket, infrastructure, tourism, gender | land reform; the 1962, 1965 and 1971 wars nearby; devaluation 1966; the Emergency next door |
| **W3** | 1976–1999 | migration (the Gulf boom), environment, sport_other at full scale; the IT wave in firms | oil shocks; Periyar 1985; Kuwait 1990; 1991 in India |
| **W4** | 2000–2026 | refits rather than new engines: tsunami 2004, 2008, 2018 floods, Nipah, COVID-19 | real shocks |

## 5. Open questions that change engines
These are canon, so they go to the user in a year proposal (`sim/MONTHLY.md` §9):
- natural death dates of real people (K8);
- the fiscal year (the budget month);
- the term of the legislature;
- each membership (whether the S-layer sport and summit items run);
- Thumba and space (science).

## 6. Gap review (2026-10-22)
A survey of what exists after 1947 against this plan, the calendar and the approved long-range outline
(`canon/long-range-outline.md`). Not canon; a build plan.

### 6.1 What actually exists after 1947
- **Built:** `politics/` (sentiment, movements, parties, elections FPTP/PR/MMP, government fall hazard),
  `legislature/` (bills, budget, ordinances, constitution-making), `econ/` E0–E1 (annual 13-sector model, fiscal,
  external and the peg, labour, households, firms v2, pre-Gulf migration), `monthly/` W0 (K1 hazard, K7 negotiate,
  K2 Elo match and league, monthly climate, three rice crops, CPI and notes), festival dates.
- **Stale rows above:** `macro`, `fiscal`, `trade`, `labour`, `firms` and pre-Gulf `migration` are now covered in part
  by `econ/` (annual). `government` and `opinion` are built inside `politics/`, not "package".
- **Everything else in §2 is still new**, and kits K3 founding, K4 diffusion, K5 cohort, K6 project and K8 people
  are not built (K1, K2, K7 exist only as the small v0 helpers in `monthly/kits.py`).

### 6.2 Missing infrastructure (blocks running 75 years cheaply)
| Id | Piece | Why it is needed |
|---|---|---|
| I-1 | **Orchestrator**: one `World` state and a `step(month)` that reads `sim/calendar/` due items and dispatches by engine key, in the §3 data-flow order | Each year is a hand-written period script (`periods/y1947_1948*.py`, `y1949.py`). The calendar names ~30 engine keys but nothing dispatches them. Without this every year costs a new script |
| I-2 | **Engine contract and registry**: each engine exposes `init(state)`, `month(state, rng)` / `year(state, rng)`, reads and writes named state fields, logs assumptions | Lets engines be added one at a time and keeps runs reproducible |
| I-3 | **Monthly ↔ annual bridge**: `econ/` is annual, `economy_m` is monthly; a disaggregator (annual totals → monthly path) and an aggregator (monthly shocks → annual inputs) | Monthly timeline pages need monthly prices, strikes and harvests consistent with the annual accounts |
| I-4 | **Exogenous world driver library**: one loader for the real world paths every engine uses (India growth and deflator, INR/USD, oil, world commodity prices, Gulf demand, US/UK immigration rules), with switches for the alternate world | D-EC-2 (1949–59 prices) blocks the Korea boom; each engine currently loads its own series |
| I-5 | **Ensemble and sensitivity runner**: N seeds, quantile bands, tornado plot of logged assumptions, for any engine | Only `politics/` has Monte Carlo; proposals to the user need ranges, not single draws |
| I-6 | **Output generators**: census tables, budget documents, election results, medal tables, infobox data → wiki markdown and `state/indicators.csv` | `econ/feeds.py` does part; the encyclopaedia needs many standard tables per year |
| I-7 | **Consistency checker**: indicators against registries (people alive, offices held, dates), totals across engines (population in demography = politics = econ) | Goal 4; the continuity auditor reads prose, not numbers |

### 6.3 Engines not in §2 that the outline needs
| Key | Simulates | Arc | Data anchor | Need-by |
|---|---|---|---|---|
| `commodities` | Monthly world prices for rubber, pepper, tea, coffee, coir, cashew, copra, fish, monazite; boom-and-bust paths; export duty capture; a stabilisation fund | B (Korea 1950–53), C, D | World Bank Pink Sheet (1960–), FAO, Ceylon customs; research note `real-1949-1955-korea-boom.md` | **1950** |
| `census` | Decennial census output: population by district, religion, caste group, literacy, workers by industry, urban share, language | all | Censuses 1951–2011 (real Kerala as the backtest) | **1951** |
| `power` | Hydro reservoir balance from monthly rain, demand growth, load shedding, new stations (Idukki analogue), later thermal and solar | D, H | KSEB statistics (`econ_kerala_power_kseb.csv`), IMD rain; real power cuts 1983, 1987, 2016–17 | 1950s |
| `fisheries` | Catch by craft (country boats, mechanised trawlers after the Indo-Norwegian project), prices, monsoon trawling bans, fisher conflicts | C | FAO FishStat (in `data/`), CMFRI landings | 1953 |
| `plantations` | Area, yield and replanting in rubber, tea, coffee, cardamom; estate labour (high-range Tamils), the Rubber Board's price regime with India | B, C, E | Rubber Board and Tea Board series | 1950 |
| `land` | Holdings, tenancy, ceilings and surplus land, land prices, conversion of paddy land, sand and laterite mining | C, D, H | Kerala land-reform statistics, NSS land holdings | 1950s |
| `diaspora` | Malayalis abroad by destination (Gulf, US nurses after 1965, UK, Singapore and Malaysia), citizenship registration, network stocks, return | D, F, H | Kerala Migration Surveys, UN DESA migrant stock (in `data/`) | 1948 (registration) |
| `talent` | Graduates by field (engineering, medicine, nursing), the pipeline into IT and health exports, brain drain | F, H | AISHE, Kerala education statistics | 1960s |
| `banking` | Deposits, credit–deposit ratio, chit funds and co-operative banks, gold loans, bank failures (K1), later the offshore centre (treaty network, capital flows) | D, G | RBI district banking statistics | 1950s |
| `spillover` | Neighbour conflicts reaching Kerala: refugee arrivals by sea, smuggling and arms seizures, maritime incidents, repatriates from Ceylon | E | UNHCR Tamil refugee figures in Tamil Nadu (analogue), real Sri Lanka war phases | 1964 (repatriates), 1983 |
| `disasters` | Damage and deaths from floods, landslides, cyclones and the 2004 tsunami, given exposure and infrastructure; relief spending | H | IMD, IBTrACS, real 1961, 2004, 2017, 2018 events | 1961 |
| `ageing` | Pensions and health costs from the cohort model; the old-age dependency ratio and its fiscal pressure | H | SRS, Kerala Ageing Survey | 1980s |
| `names` | A name generator for fictional people by community, sex and era (Malayalam naming conventions), so K8 never invents inconsistent names | all | Census and electoral-roll name patterns | **now** |

### 6.4 Suggested build order (by need-by)
1. **Now (1949 months):** I-1 and I-2 thin first version wrapping the existing pieces; `health` v1 (malaria
   programme, A-L6); `names`.
2. **1950–51:** I-4 with the D-EC-2 data packet, then `commodities` and `plantations` (Korea boom, rubber regime);
   K5 cohort → `demography` v2 and `census` (1951); `crown` and K8 `people`; `sport_federations` and `football`
   on the K2 kit (Asian Games 1951).
3. **1952–56:** `defence`, `territory` (Mahé 1954, 1956 border), `fisheries`, `education`, `land`; I-5 and I-6.
4. **1957–75:** `justice`, `community`, `media`, `culture`, `science`, `power`, `infrastructure`, `cricket`,
   `banking`; the 1966 devaluation inside `econ/`.
5. **1976–:** E2 Gulf inside `econ/` plus `diaspora` (built from causes, per the user's 2026-10-22 constraint),
   `talent`, `spillover`, `environment`, `disasters`, `ageing`.

**2026-10-24: the deep-simulation design (`sim/design/`, from `sim/DEEP-SIM-OUTLINE.md`) supersedes the build order below and in BUILD-PLAN.md from P3 on; the catalogue above stays as the list of domains.**

Code and data packets here suit Antigravity (`collab/`), with Claude reviewing. **The phased build plan is
`sim/BUILD-PLAN.md`** (2026-10-22), which supersedes this order where they differ.
