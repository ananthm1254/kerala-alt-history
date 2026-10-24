# Build plan: the post-1947 simulation (phases for Antigravity)

*Written 2026-10-22 by Claude from the gap review (`ENGINES-ROADMAP.md` §6). Not canon. This is the master plan for
building every engine and the machinery that runs them, so that any year from 1947 on can be (re)run from one
command, and approved years can gain new engines without disturbing approved canon. Work is done by Antigravity
(`collab/PROTOCOL.md`); Claude writes each task's spec, reviews, merges and takes canon questions to the user.
Change this plan when a better way turns up; keep the phase table and the log at the bottom current.*

---

## 1. The target
```
python -m kerala_sim.world run 1950-01 1950-12 --seed 1950            # native months
python -m kerala_sim.world rerun 1949 --shadow health,census          # approved year + new engines in shadow
python -m kerala_sim.world diff month-1949-s1949 world-1949-shadow-s1949
python -m kerala_sim.world check world-1950-s1950                      # consistency checks
```
- One `World` object holds all state. A runner steps it month by month, asks the calendar what is due, and calls
  each engine in data-flow order. Engines are plug-ins that declare what they read and write.
- Every engine runs in one of four **modes** per year (set in `sim/params/world_modes.yaml`):

| Mode | Meaning | Used for |
|---|---|---|
| `import` | Reads the approved canon run month by month and exposes it as state; simulates nothing | every channel of an approved year that was simulated when the year was approved |
| `native` | Simulates and writes state that other engines read | years not yet approved |
| `shadow` | Simulates, but writes only to `world.shadow[key]`; canon engines never read it | a new engine run over an approved year, before the user promotes it |
| `off` | Not run | engines before their need-by date |

- **Re-running an approved year never changes approved numbers.** New engines run in `shadow`. Their output (for
  example a 1949 cholera outbreak, or census tables) becomes proposals. Once the user approves, the engine is
  promoted to `import` for that year (its shadow run becomes canon) and the timeline gets an amendment.
  This is how the firm rule "never silently change approved canon" is kept by construction.
- Random streams are keyed by engine and year (`SeedSequence([seed, year, crc32(key)])`), with the generator
  carried across months. Adding an engine never shifts another engine's draws.

## 2. The engine contract (every engine, every phase)
Code lives in `sim/kerala_sim/world/` (core) and `sim/kerala_sim/world/engines/<key>.py` (one file or package per
engine). Engines are listed in `sim/params/engines.yaml` (key → module, cadence, order hints), so parallel tasks only
add a line each.

```python
class Engine(Protocol):
    key: str                         # the calendar's engine key, e.g. "health"
    cadence: frozenset[str]          # subset of {"M","Q","A","S","D","T","L"} (MONTHLY.md §1)
    reads: tuple[str, ...]           # state paths read, e.g. ("demography.pop", "climate.month")
    writes: tuple[str, ...]          # state paths owned (no two engines own one path)
    after: tuple[str, ...] = ()      # explicit order hints on top of reads/writes
    def init(self, world: "World") -> None: ...          # create its state at the start year
    def step(self, world: "World", tick: "Tick", due: list["Due"], rng) -> "Result": ...
    def save(self, folder: Path) -> None: ...  # and classmethod load(folder)

@dataclass
class Result:
    events: list[dict]       # same shape as the canon month files: y, m, day, section, marker, text, importance, ...
    draws: list[dict]        # every random draw that matters: kind, title, p, draw, fired, mults, base
    indicators: dict         # columns for state/indicators.csv (new columns are appended, never renamed)
    proposals: list[dict]    # canon questions for the user (kind, text, p, options)
    registry: list[dict]     # registry updates (offices, records, memberships, people)
    assumptions: list[str]   # assumption ids used (A-XX*)
```
**Definition of done for an engine packet**
1. Module, params in `sim/params/<key>.yaml`, assumptions registered as `A-<PREFIX>n` in the engine docstring and
   in `ENGINES.md`'s assumption register (prefixes in §7).
2. Unit tests in `sim/tests/test_<key>.py`; the full suite passes.
3. A backtest against real data where one exists (`sim/backtests/bt_<key>.py`), with the pass bar written in the
   task before the build, and failures reported, not tuned away.
4. A smoke run inside the World (`--mode native` on a non-canon tag) and, for engines due in approved years, a
   `shadow` re-run of those years.
5. A row in `ENGINES.md`; the roadmap row marked built.

## 3. Phases
| Phase | What | Tasks (approx.) | Gate before the next phase | Needed by |
|---|---|---|---|---|
| **P0** | World core: state, contract, runner, modes, import of approved runs, adapters for the existing engines, diff and check tools | 5 | Claude review; `world rerun 1948` reproduces `month-1947-1948-s1948` exactly in import mode; native climate/food/money match `econ/legacy.py` bit for bit | before the 1950 months |
| **P1** | Shared kits: K1 hazard v1, K7 negotiation v1, K8 people with a name generator, K5 cohort, K2 tournament v1 | 6 (+1 research) | tests; K1 reproduces the 1947–49 hazard draws from their logged uniforms | 1950 |
| **P2** | Data layer: world-driver library, 1949–60 prices (D-EC-2), monthly commodity prices, monthly ↔ annual bridge | 4 (2 research) | every series has unit, source, quality tag; `econ` sovereign run no longer flat-priced | 1950 (Korean War boom from June) |
| **P3** | Engines for 1949–56 (W0 gaps and W1) | 16 | each engine's DoD; a 1949 shadow re-run with proposals for the user; a native 1950 run end to end | 1950–56 as listed |
| **P4** | Outputs and QA: ensemble runner, wiki/table generators, consistency checker v1, backtest harness | 4 | `world check` clean on 1947–50; tables generated for 1949 | alongside P3 |
| **P5** | Engines for 1957–75 (W2) and kits K3, K4, K6 | 15 | DoD; the 1966 devaluation decision point produced by the engines | 1957 |
| **P6** | Engines for 1976–99 (W3): Gulf and IT from causes, diaspora, talent, finance, spillover, environment | 9 | DoD; real-mode backtests with `gulf_real`/`it_real` switches | 1972 (Gulf), 1983 (Sri Lanka) |
| **P7** | 2000–2026 refits: disasters, ageing, epidemics; performance for long autonomous runs | 5 | a 75-year native run in under 10 minutes on one seed | 2000 |

Phases overlap where files do not: P4 runs alongside P3, and P2 research can start during P0.

### Running Antigravity well
- **One spec per task, written by Claude**, with exact files in Scope, the interfaces, the tests and pass bars. agy
  codes to the spec and never designs (AGENTS.md rule 6). Task files are written a phase ahead, because later specs
  depend on the code that earlier tasks produce.
- **Parallel only where Scopes are disjoint.** Every engine is its own module and adds one line to
  `engines.yaml`, so two engine tasks can run at once; core tasks (P0) run one after another.
- **Models:** Gemini Flash High for everything by default; `claude-sonnet-4-6` for P0-1 and P0-3 if Gemini fails
  review (they are the delicate ones). Research tasks must cite a fetched URL per `[S]` line (R-0001 lesson).
- **Inputs must be committed on `main` before dispatch** (worktrees see only committed files). The 1949 canon
  scripts (`periods/y1949_*.py`, run `month-1949-s1949`) are still uncommitted from the session running 1949:
  the 1949 import adapter waits for that commit.
- **Claude's review of each task:** diff, tests, a read of every assumption, and for engines a short real-data
  check; `sim-validator` (Opus subagent) only for engines that set big canon numbers (demography v2, health,
  commodities, econ E2).

---

## 4. Phase detail

### P0 — World core (task files written: T-0004 to T-0008)
| Task | Builds | Done when |
|---|---|---|
| T-0004 | `world/` package: `state.py` (World, Tick, save/load), `contract.py` (Engine, Result), `registry.py` (reads `engines.yaml`), `rng.py` (keyed streams), `order.py` (topological order from reads/writes/after), `runner.py` (month loop, calendar dispatch, run folder), `__main__.py` (CLI), `params/engines.yaml`, `params/world_modes.yaml` | toy-engine tests: order, modes, shadow isolation, rng independence, save/load round trip, run folder written |
| T-0005 | Import adapter: `world/engines/canon_import.py` reads any `month-*` run (`months.json`, `indicators.csv`, `k7.json`, `draws_fixed.json`, budget json, `politics/`) and the matching `leg-*` run, and exposes it as state channels | `world rerun 1948` in import mode writes a run whose months and indicators equal `month-1947-1948-s1948`'s exactly |
| T-0006 | Native adapters for the monthly W0 blocks: `climate_m`, `agriculture`, `money` (wrapping `monthly/economy_m.py`), `festivals` | a native run Aug 1947 – Dec 1948 equals `econ/legacy.py`'s replay bit for bit |
| T-0007 | Native adapters for the big engines: `politics` (PoliticalWorld monthly step, elections when due), `legislature` (sessions per calendar), `econ` (annual at the kickoff month, `feeds.py` outputs to state) | a native smoke run of 1949 from the end-1948 canon state completes (tag `smoke`, not canon) |
| T-0008 | Tools: `world diff` (indicators, events, draws between two runs), `world check` v0 (population agrees across engines; office holders alive; indicators continuous at year joins); shadow outputs land in `<run>/shadow/<key>/` | diff of a run with itself is empty; a planted inconsistency is caught |
| T-0009 (after the 1949 commit) | Import of 1949 (`month-1949-s1949`, `leg-1949-s1949`) and `world_modes.yaml` rows for 1947–49 | `world rerun 1949` reproduces it exactly |

### P1 — Shared kits
| Task | Kit | Spec outline |
|---|---|---|
| P1-1 = T-0011 | **K1 hazard v1** (`world/kits/hazard.py`, `params/hazards.yaml`) | Move the hazard table out of `periods/y1947_1948_canon.py` (`hz_mults`, base rates) into YAML: key, base rate a year, the source of the rate, multipliers as named functions of state, outcome sub-model (size, deaths, duration). Monthly draw `1-exp(-λ/12)` (the canon `kits.Hazard`). Replay mode: given the logged uniforms, reproduce 1947–49 `fired` exactly |
| P1-2 = T-0014 | **K7 negotiation v1** (`world/kits/negotiate.py`, `params/negotiations/*.yaml`) | Menus as data: options with base weights, modifiers keyed to state facts (relations index, memberships, policies), a dated schedule; outcome logged as a draw; outcomes that set canon return a proposal unless the year runs autonomously |
| P1-3 | **Names research** (research task, ide) | Malayalam personal-name conventions by community (Nair, Ezhava, Namboothiri, Syrian Christian, Latin Catholic, Mappila, Dalit groups, Tamil and Konkani minorities), sex and era 1900–2020; house-name and initial systems; frequency lists where sourced. Output `research/names-kerala.md` + `sim/data/manual/names_*.csv` |
| P1-4 | **K8 people + names** (`world/kits/people.py`, `world/kits/names.py`) | One registry for all notable people (merging `state/politicians.csv` and `wiki/_meta/entities.yaml` ids, read-only on those files: writes go to the run folder), fields: id, name, sex, community, birth, death, home taluk, careers. Life table by era for fictional people (Gompertz from SRS life tables); real people keep real dates (rule P-2, the open question on natural deaths stays the user's). Careers are allocated by other engines through `assign(role, criteria)`. Names drawn from P1-3's tables |
| P1-5 | **K5 cohort** (`world/kits/cohort.py`) | Population array age (single years 0–100) × sex × community × division; step with ASFR, life table, migration flows by age profile; aggregation helpers. Validated by reproducing the real Kerala 1951–2011 census age pyramids from real SRS rates (backtest bar: total within 3%, 0–14 share within 2 points) |
| P1-7 = T-0016 | **Elections adapter** | `politics.run_election` wired in the World when due, with the result as a proposal that stops the run for the user; before 1951 |
| P1-8 = T-0018 | **K7 effects layer** | Approved K7 outcomes change engine inputs through data, not prose: each menu option may carry `effects` (a ledger entry, a fact for hazards.yaml-style rules, a food-import contract for agriculture, a politics news item, a registry change). Needed before the 1950 months: Burma's and Siam's rice deliveries must move the food engine's imports, Point Four and the Colombo Plan the health and fisheries budget, a Mahé merger the territory and population. One owner per effect path; every applied effect logged with its menu id |
| P1-9 = T-0019 | **Election system from the Constitution** | `politics.elections.<year>.system: constitution` reads the legislature engine's constitution decisions (the electoral chapter: FPTP or MMP and, for MMP, the design the user approves, C2); before the chapter is adopted it means FPTP. Needed by January 1951 |
| P1-10 = T-0020 | **Exchange-rate block** (`money`) | The Kerala rupee's par in US dollars from August 1950 (A-MO6), the Reserve Bank of Kerala's reserves by currency (moving from Indian rupees to dollar and sterling assets), the published basket rule applied when India, Britain or the US changes parity (weights from data when measured), and the cross rate with the Indian rupee. No 1950 number changes; needed for the record from August 1950 and for real use by 1966 |
| P1-6 | **K2 tournament v1** (`world/kits/tournament.py`) | Generalise `monthly/kits.py` match and League: formats (league, groups + knockout, qualifiers, round robin), sport-specific match models (football Poisson; cricket a runs model; athletics a performance draw against the real field), real fields read from `calendar/real/*.csv` plus a results file per event; only Kerala's matches simulated when Kerala joins a real event |

### P2 — Data layer
| Task | Builds |
|---|---|
| P2-1 = T-0010 (research, task file written) | D-EC-2: India's GDP deflator, WPI, CPI, INR/USD, bank rate 1949–60; London/Singapore/New York prices of rubber, tea, coffee, pepper, coconut oil and copra, coir, cashew kernels 1948–60, monthly where available (Korean War peak months matter). URL per `[S]`. Output `sim/data/manual/world_prices_1948_1960.csv` (+ notes) |
| P2-2 (research) | Real exogenous series still missing for 1950–75: India GDP growth, oil price, Ceylon's export prices and budget; the US/UK immigration regime dates; IMD rain after 2015 (ERA5 or IMD gridded) |
| P2-3 = T-0012 (first part) | `world/drivers.py`: one loader for every exogenous series (real by default; an alternate-world override file per series; a ledger entry for each override). `econ/drivers.py` and `monthly/economy_m.py` are migrated to read through it, with parity tests |
| P2-5 = T-0013 | **Policy ledger into econ**: approved spending and tax decisions (missions, programmes, duties) as named switches that `econ`'s fiscal state applies; the 1949 canon budget (ME 1125) reproduced from econ + ledger |
| P2-4 | `world/bridge.py`: annual → monthly (Denton with a seasonal profile per series: births, deaths, output, tax receipts, harvests) and monthly → annual (sums, means, end-of-year). `econ` runs at the kickoff and its monthly paths come from here |

### P3 — Engines for 1949–56 (order = need-by)
Each row becomes one task file when its turn comes; the spec columns below are the brief's skeleton.

| Key | State it owns | Method | Data and backtest | Kit | Need-by |
|---|---|---|---|---|---|
| `health` | incidence by disease × division; CDR, IMR; programmes (malaria A-L6, smallpox vaccination, BCG); hospital beds | malaria and TB as stock models with programme coverage; outbreaks (cholera, smallpox, plague, later Nipah, COVID) as K1 hazards with SEIR sizes; CDR/IMR feed demography | WHO and SRS; Ceylon's DDT drop 1946–50; real Kerala 1951 IMR. Backtest: Ceylon CDR 1945–55 with real spraying | K1 | **1949** (shadow), 1950 |
| `demography` v2 | the K5 cohort array; monthly births and deaths | ASFR from education and income (fertility transition elasticities fitted on Kerala, Sri Lanka, Tamil Nadu); mortality from `health`; migration from `econ.migration`/`diaspora` | SRS 1971–; censuses. Backtest: real Kerala TFR 1951–2011 from real literacy and income, bar ±0.3 | K5 | 1950 |
| `census` | decennial tables | on census month, tabulates cohort, literacy, workers by industry (from `econ.labour`), urban share, religion, caste groups, language, district | real 1951–2011 census tables as format and backtest | K5 | **March 1951** |
| `commodities` | monthly world prices, Kerala export unit values, export duty yields, stabilisation fund | real prices from P2-1 × alternate-world overrides; Kerala's own duty schedule from policy; fund rule options | P2-1 series; Ceylon's 1950–53 duty take as backtest | — | **June 1950** |
| `plantations` | area, tapping/plucking, yields, replanting, estate labour by crop | vintage model (rubber 7-year gestation, 30-year life), price response of replanting; Rubber Board regime with India as a K7 menu | Rubber Board, Tea Board, Coffee Board series | K7 | 1950 |
| `crown` | the royal line, the sovereign's health, regencies, honours lists, reserve-power crises | real births and deaths of the Travancore line (P-2); K1 crises; honours allocated through K8 | real genealogy | K1, K8 | 1949 |
| `people` (wiring) | registry, deaths, careers | K8 in the World; deaths trigger by-elections (`politics`), successions (`crown`), obituaries (events) | — | K8 | 1949 |
| `sport_federations` | memberships of IOC, FIFA/AFC, AGF, ICC, FIDE | K7 with real admission dates of comparators | real admissions | K7 | 1949 |
| `football` | national team Elo, domestic league and cup, Santosh-style inter-division championship | K2; the real field from RSSSF and the World Football Elo series | Santosh Trophy history | K2 | **1951 Asian Games** |
| `sport_multisport` | athlete pipeline, entries and results at Olympics, Asian, Commonwealth, South Asian Games | talent pool = population × participation × spending; performances drawn against the real field by event | Olympedia, OCA results | K2, K8 | **1951–52** (New Delhi, Helsinki) |
| `defence` | force, budget, procurement, reservists, the navy and coast guard, peacekeeping offers | annual budget rule from policy; K1 incidents; K6 procurement | Ceylon, Ireland, Sweden, Switzerland shares | K1, K6* | 1949 |
| `territory` | Mahé, the Canara border (E23), Tamil taluks, districts and municipalities | K7 storylines with check cadence (L layer); municipal upgrades from urban population thresholds | real Mahé 1954, the 1956 reorganisation | K7 | 1954, 1956 |
| `education` | enrolment by level × sex × community, exam results, graduates, institutions founded | cohort flows with transition rates driven by spending and income; foundings K3* | Kerala education statistics; Sri Lanka | K5 | 1950 |
| `labour` | unions, wage rounds, strikes and lockouts by industry, minimum wages | K1 strike hazard (moved from the canon script) with outcome sub-model (workers, days lost); wage rounds feed `econ` | Kerala strike statistics | K1 | 1950 |
| `public_order` | protests, hartals, communal incidents, insurgency, police strength | K1 hazards from grievances (`politics` stocks) and unrest; deaths and arrests | real Kerala incident series | K1 | 1950 |
| `fisheries` | catch by craft, fishers, prices, mechanisation | effort × stock (logistic) × monsoon; the Indo-Norwegian project as a policy switch | FAO FishStat (in `data/`), CMFRI | — | 1953 |
| `land` | holdings, tenancy, ceilings, surplus land, land prices, paddy conversion | distribution of holdings by size class; reforms as policy switches with evasion rates from real Kerala | NSS land-holding rounds; Kerala land-reform statistics | — | 1955 |

*K3 and K6 are built in P5; P3 engines that need them use a stub (fixed rates) noted as an assumption.

### P4 — Outputs and QA
| Task | Builds |
|---|---|
| P4-1 | Ensemble runner: N seeds of any span; quantiles of indicators; tornado chart of logged assumptions (±1 range) for a named output |
| P4-2 | Generators: census tables, budget documents, election results by seat, medal tables, league tables, infobox data → markdown in the run folder for writers and `tools/build_wiki.py` |
| P4-3 | `world check` v1: identities across engines (population, GDP, budget), registry rules (one holder per office, the dead hold nothing), dates (events inside their month), indicators' year joins; a report per run |
| P4-4 | Backtest harness: `backtests/run_all.py` picks up every `bt_<key>.py`; one REPORT per engine; CI-style summary line |

### P5 — Engines for 1957–75 (W2)
Kits first: **K3 founding** (Poisson births of firms, clubs, papers, parties by sector), **K4 diffusion** (Bass curves
anchored to real Kerala, India and Sri Lanka adoption), **K6 project** (cost, duration, overrun from a reference class
of real Indian projects).
Engines: `justice` (landmark-case hazard on big acts, crime rates), `community` (reservations, church disputes,
temple administration, festivals), `gender` (work, participation, family law), `media` (papers, broadcaster, TV,
telephone), `culture` (films a year, studios, awards, literature), `science` (institutes, thorium and atomic policy,
Thumba as a decision point), `infrastructure` (roads, railway, ports, airports via K6), `power` (hydro reservoirs
on monthly rain, demand, load shedding, new stations), `cricket` (K2, ICC status by K7), `tourism`, `banking`
(deposits, credit–deposit ratio, chit funds and co-operatives, failures by K1), and inside `econ/` the 1966
devaluation hinge and the export turn (arc D: zones, labour pact, an IDA-type agency) as named policy switches.

### P6 — Engines for 1976–99 (W3)
`econ` E2 (Gulf labour demand from causes, per the user's 2026-10-22 constraint; `gulf_real` switch for backtests
only), `diaspora` (stocks by destination, the US nurse network, citizenship registration, return), `talent`
(graduates by field into IT and health exports), IT in `econ.firms` (`it_real` switch), `banking` v2 (the offshore
centre: treaty network, capital account, a FATF-type hazard), `spillover` (Sri Lanka: refugees, smuggling, maritime
incidents, repatriates from 1964), `environment` (forests, Silent Valley, sand mining, coastal erosion), `sport_other`
at full scale, `territory` v2 (Periyar lease, October 1985).

### P7 — 2000–2026 (W4)
`disasters` (exposure × hazard damage functions for floods, landslides, cyclones, the 2004 tsunami), `ageing`
(pensions and health costs from the cohort), `health` v2 (Nipah 2018, COVID-19 2020 as SEIR with real parameters),
refits of the Gulf shocks (2008, Nitaqat 2011, 2020), and performance work (vectorising hot loops, caching
drivers) so a 75-year native run finishes in minutes.

---

## 5. Re-running approved years with new engines (the retro-fill cycle)
1. Engine built and merged; `world_modes.yaml` sets it to `shadow` for the approved years it covers.
2. `world rerun <year> --shadow <key>` writes `world-<year>-shadow-s<seed>` with the engine's events, indicators and
   proposals under `shadow/<key>/`, and `world check` flags any clash with canon (for example health deaths against
   the approved population).
3. Claude writes an amendment proposal for the year (`timeline/<year>/_year.md`, an "Amendments" section): new
   events, new tables, and any clash with the option of resolving it by a logged assumption, never by editing output.
4. On the user's approval the engine flips to `import` for that year (the shadow run is now its canon source), the
   month files gain the new sections, and `state/decisions.md` logs it.
Order of retro-fill: 1949 first (health, crown, people, defence, sport_federations), then 1947–48 if the user wants
those months filled too.

## 6. Risks and how the plan handles them
| Risk | Handling |
|---|---|
| Gemini designs instead of following the spec | specs give signatures and tests; AGENTS.md rule 6; Claude rejects off-spec work |
| A re-run silently changes canon | modes: approved channels are `import`; shadow isolation is tested in T-0004 |
| Draws shift when an engine is added | keyed rng streams, tested in T-0004 |
| Engines disagree on shared numbers | single owner per state path (registry refuses two owners); `world check` |
| Invented data | research tasks need a fetched URL per `[S]`; engines fail loudly on a missing series |
| Usage limits | one agy task at a time for core work; engine tasks two at a time at most; Claude subagents only for checks |

## 7. Assumption id prefixes (new engines)
`A-WO` world core · `A-HZ` hazards · `A-NG` negotiations · `A-PE` people · `A-NM` names · `A-CO` cohort ·
`A-TO` tournaments · `A-DR` drivers · `A-HE` health · `A-DM2` demography v2 · `A-CE` census · `A-CM` commodities ·
`A-PL` plantations · `A-CR` crown · `A-SF` sport federations · `A-FB` football · `A-MS` multisport · `A-DF` defence ·
`A-TE` territory · `A-ED` education · `A-LA` labour · `A-PU` public order · `A-FS` fisheries · `A-LD` land ·
`A-JU` justice · `A-CY` community · `A-GE` gender · `A-ME` media · `A-CU` culture · `A-SC` science ·
`A-IN` infrastructure · `A-PW` power · `A-CK` cricket · `A-TR` tourism · `A-BK` banking · `A-DI` diaspora ·
`A-TA` talent · `A-LG` policy ledger · `A-SP` spillover · `A-EN` environment · `A-DS` disasters · `A-AG2` ageing.

## 8. Log
- 2026-10-22: plan written; P0 task files T-0004 to T-0008 and the P2-1 research task T-0010 on the board (T-0010 can
  run now, in parallel with P0). T-0009 (1949 import) waits for the 1949 canon commit. Dispatch order: T-0004 →
  T-0005 → T-0006 → T-0007, with T-0008 after T-0005; P1 task files are written when T-0004 is merged.
- 2026-10-22: **P0 complete** (T-0004 to T-0008 merged; T-0009 folded into T-0005). 157 tests. The World imports every
  approved month 1947-08..1949-12 exactly, re-simulates climate/food/money exactly, and runs 1950 natively (smoke run, not
  canon). T-0010 (P2-1, real prices 1948-60) merged and spot-checked. Gate findings (T-0007 review): flat 1950 prices until
  P2-3; econ spending misses the approved 1949 decisions (new P2-5, policy ledger); no narrative events until P1 kits;
  elections need an adapter (new P1-7). Next: P1 task files (K1 hazard first, since the canon scripts' hazard table is
  the bulk of the monthly events) and P2-3/P2-5.
- 2026-10-22: next batch written: T-0011 (K1 hazard kit + `hazards` engine; the 1949 rules as data, replay of every logged 1947-49 hazard draw), T-0013 (policy ledger: the four approved 1949 spending decisions reproduce ME 1125 exactly; E1 seed set to 1949 as in canon), T-0012 (world drivers: canon WPI anchors to 1949-12, then the real index with a rebase rule; the econ engine's own drivers move in a later task, after T-0013). T-0011 and T-0013 run in parallel; T-0012 after one of them.
- 2026-10-22: **T-0011, T-0012, T-0013 merged** (195 tests). Native 1950 now has K1 hazards (0-3 events a year by seed), real WPI and world prices (Korean-boom inflation from July 1950), and the approved 1949 spending carried forward (ME 1126 spending 2,406 vs revenue 2,378 lakh). Claude fixed two E1 interactions in the ledger (A-LG3, A-LG4). Still open: politics does not react to hazard events or approval-moving news (approval 37.4 to 36.5 for every seed), so P1-2 (K7 negotiation) and an events-to-politics link come next, then P1-7 (elections, before 1951) and P2-3 part 2 (econ's own drivers).
- 2026-10-22: batch 3 written: T-0014 (K7 kit: 1947-49 menus as data, both k7.json reproduced exactly; native outcomes are proposals; no 1950 menus yet, Claude writes them with the user), T-0015 (hazard news into politics, one month's lag, sizes A-PO-N2), T-0016 (elections: the user sets month and system; the World halts when an election is due or held). T-0014 and T-0015 in parallel; T-0016 after T-0015.
- 2026-10-22: **batch 3 merged** (T-0014, T-0015, T-0016; 225 tests). The World now carries 1947-49 K7 menus as data, feeds hazard news to politics (small effects, A-PO-N2 flagged), and halts at January 1951 because the election's month and system are unset. Before 1950 can be run as canon it needs Claude's 1950 proposal with the user: the 1950 K7 menus (negotiations/1950.yaml), the 1951 election settings, and whether news effects should be stronger. Build work left in P1: K8 people and names (P1-3, P1-4), K5 cohort (P1-5), K2 tournament (P1-6); P2-3 part 2; P2-4 bridge.
- 2026-10-22: **1950 proposal part 1 approved** (M1 = the user's basket rule; the rest as recommended). Written: `params/negotiations/1950.yaml` (16 menus, A-NG3), news strength x3 and x2 capped at 0.20 (A-PO-N2), the World-era assumptions registered in ENGINES.md (A-WO, A-HZ13, A-LG, A-DR, A-NG, A-PO-N, A-PO-E1, A-MO6). Claude added `requires` to the K7 kit (A-NG4: a dependent menu, such as Mahé's result, is void when its condition fails). The user gave standing permission (2026-10-22) to design and add any simulation part that is lacking. New packets from the approval: P1-8 K7 effects layer and P1-9 election system from the Constitution (both before the 1950 month runs and January 1951), P1-10 exchange-rate block. Open calibration question: approval moves slowly (A-PO-S1).
- 2026-10-22: batch 5 written: T-0018 (K7 effects, with Claude's effect sizes for the 1950 menus, A-NG5), T-0020 (exchange-rate block, A-MO6..8), T-0019 (election system from the Constitution, A-PO-E2; sets the approved February 1951 date). T-0018 and T-0020 in parallel; T-0019 after T-0018.
- 2026-10-22: **batch 5 merged** (T-0018 effects, T-0019 election system, T-0020 exchange rate). The World is ready to run 1950: the approved menus with their effects, real prices, hazards and news, the dollar par from August, and a stop in February 1951 for the election. Next: the 1950 proposal part 2 (budget ME 1126, the Korean boom, health, sport) and its kickoff run; then the 1950 month run for batch approval. Size rule (user): small code changes by Claude directly.
- 2026-10-22: **Engine coverage audit (user asked that every possible engine be used).** In the World: canon, drivers,
  climate, population (interim), agriculture, money (with fx), festivals, hazards, negotiations, effects, econ (E1 and
  ledger), politics (with news and elections), legislature (with the Constitution). Run beside it in the 1950 kickoff:
  legacy demography and society (no World adapter yet). **Missing from the World, but present in the canon months**: the
  football league and inter-division championship (the canon scripts' sport block), natural deaths of real people
  (P-2), foundings (studio, films), people flows (Hajj, returns from Malaya, Burma, Ceylon). **Batch 6 (before the 1950
  month run):** B6-1 World adapters for the legacy demography and society engines (yearly, bridged to months), replacing
  the interim population; B6-2 sport adapter (the league and championship from monthly/kits, continuing the 1949-50
  season) and the people kit v0 (P-2 natural-death draws for named real people; replaces nothing in K8, a stub for it);
  B6-3 E1 real world prices and the exchange rate (P2-3 part 2), so the devaluation and the Korean boom reach E1's
  customs by themselves; B6-4 commodities engine v1 (P3, need-by June 1950: export unit values, duty yields, the windfall
  fund if approved). Then the census engine (March 1951). Small items Claude does directly: ledger revenue kinds and a
  stabilisation fund; a bank-rate channel in money (no transmission today, A-MO3).
- 2026-10-24: **Superseded from P3 on by the deep-simulation design** (`sim/DEEP-SIM-OUTLINE.md`, `sim/design/`). The
  user asked for every simulable domain at full depth, month by month, with all knock-on effects, and for the user and
  Claude only to steer. Answers (state/decisions.md): a government agent chooses policies and the user approves forks;
  the 76 taluks as the grid; canon-conditioned retro-fill of 1947-51; no new canon years until phases A-C pass (Claude's
  pick); autonomous spans after phase C (Claude's pick). P0-P2 are the base; the new phases are A (backbone) to F
  (validation), tasks in `sim/design/D8-build-phase-A.md`. Design awaiting the user's approval.
