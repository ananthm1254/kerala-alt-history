# D14. Named entities: people, organisations, firms, institutions and agencies

*Status: **approved by the user 2026-11-11**, with U1 to U7 as recommended (§9). Nothing is built yet and no canon changes. Asked by the user:
"a design for simulating important people, institutions, companies and agencies, and anything else like that".
Written so that a builder (Opus or the collab protocol) can work from it without this session's context.*

## 1. Summary
- The engines already simulate these things **as aggregates** (firms by sector, organisations by strength, one
  state-capacity index) and **as scattered lists** (a politicians roster, a yearly deaths file, hand-kept offices).
  What is missing is one registry where a person, a company or an agency is an individual with an id, a small state,
  a history and links to the others.
- The design adds one engine, `actors`, and one store, `world.entities` (designed in D1 §3, never built).
- The central idea is **casting**. The aggregate engines stay the truth for every number. When they produce an
  anonymous event ("a cashew firm enters", "the Health portfolio is vacant", "a college opens in Kozhikode"), `actors`
  binds it to a named entity. Casting changes no number, so it can be switched on without touching approved runs.
- **Feedback** (a named entity changing a number: an able minister shortens a programme's lead time) is a separate,
  later stage. Each feedback is a bounded param with its own assumption id, off before an activation month.
- Cost is bounded by **tiers**: about 150 entities simulated monthly, about 2,000 updated yearly, everyone else
  generated only when an event needs a name.

## 2. What exists today (checked 2026-11-11)
| Thing | Where | What it does | What it lacks |
|---|---|---|---|
| Entity tables | `D1-schema.md` §3 | Design: ten kinds, ids such as `firm:fact`, common fields | Not built. No `world.entities` in the code |
| Kits K3 founding, K8 people | `ENGINES-ROADMAP.md` | Ideas: Poisson founding with real analogues; a notable-people registry | Not built |
| `people` engine | `world/engines/people.py`, `params/people/<year>.yaml` | Monthly death draws and real death dates for a few named people | Keyed by name. No traits, careers or roles. One file a year, written by hand. Only 1950 exists |
| Politicians roster | `politics/candidates.py`, `state/politicians.csv` (321 rows) | Ids `P00001…`, community, party, seat, terms; generated names by community; death and retirement by age | Politicians only. Name lists live inside this module |
| Party leaders | `politics/leaders.py` | Charisma per party head; exit by death, ouster or rival | Parties only |
| Cabinet and offices | `params/cabinet.yaml`, `state/registries/offices.yaml` | Appointments written by hand; office holders kept by hand | Lags the run (framework review R10). The run cannot check it |
| Firms | `world/engines/firms_agent.py`, `params/firms_agent.yaml`; old `engines/firms.py` | Firm **counts** by sector, a yearly investment decision against a hurdle, Poisson entry, exit, state-enterprise capex | No firm has a name, a size or an owner. Sizes are weak priors (NEEDS-DATA R-C-FIRM) |
| Community organisations | `world/engines/community.py`, `params/community.yaml` | NSS, SNDP and others: strength, mobilisation stock, campaigns, endorsements | No leaders, money or splits. Weak priors (NEEDS-DATA R-C-ORG) |
| Unions and employers | `world/engines/labour.py` | Bargaining units by industry and division, strikes | No named unions or federations |
| State capacity | `world/engines/capacity_state.py` | One index that scales lead times and ramps | Not split by department or agency |
| Projects | `world/engines/builds.py`, `development.py`, `params/projects.yaml` | Cost, duration, funding | A finished college or plant does not become a thing with its own state |
| Central bank | `world/engines/rbk.py` | Balance-sheet behaviour of the RBK | No governor or board |
| Foreign states | `world/engines/foreign.py`, `negotiations.py` | Relations index, menus | Already an entity in all but name. Stays as it is |
| Sport | `world/engines/sport.py`, `registries/records.yaml` | Competitions and records | Clubs and athletes are not shared entities |
| Story layer | `registries/stories.yaml`, `periods/events_1955.py` | Hand-written ◆ events with actors, drawn outside the World | Framework review X4 |
| Wiki | `wiki/people` (70 pages), `wiki/institutions` (41), `wiki/_meta/entities.yaml` | Pages and a seed list | Not linked to any simulation state |
| Rules | `canon/butterfly-rules.md` P-2 and the person table | Real Kerala people exist; careers are re-simulated; natural deaths keep real dates | Applies as written. This design does not change it |

**Reading of the gap.** Five separate notions of "who" (a name string, a `pid`, an office row, a cabinet line, a
wiki title) and no notion of "which firm" or "which agency" at all. Month pages therefore name people and bodies by
hand, and the continuity check has nothing to check against.

## 3. Principles
1. **Aggregates stay the truth.** Named entities are the top slice of an aggregate that an engine already owns. For
   every measure, `sum(named) + residual = the owner engine's total`, and the residual may not go negative.
2. **One id per thing, for good.** `kind:slug`. Names can change; ids do not. Every other file refers to the id.
3. **Casting before feedback.** Stage 1 binds names to events and changes no number. Stage 2 lets traits move
   numbers, one logged channel at a time.
4. **Effects go through the owner.** `actors` never writes another engine's state. It publishes modifier channels
   that the owner reads with a one-month lag and a hard bound.
5. **Everything is in the saved World.** The entity tables, role spans and histories are saved and loaded with the
   run (framework review D1). The registries in `state/registries` become generated views (R10).
6. **Real facts are researched, not drawn.** A real person's birth, a real firm's founding year and its real
   preconditions come from sourced research files. The engine draws only the alternate career.
7. **Canon belongs to the user.** Important outcomes are forks (§9). The rest is listed in the year batch.

## 4. The model
### 4.1 Kinds
| Kind | Subtypes | Aggregate it is cast from (owner) |
|---|---|---|
| `person` | field: politics, administration, law, business, labour, religion, letters, press, science, medicine, arts, film, sport, military, royal | the cohort array (`demography`); a person is also counted there |
| `office` | minister, secretary, judge, governor of the RBK, vice-chancellor, bishop, general secretary, editor, chairman, captain | none; an office belongs to an organisation |
| `org` | party, union, federation, employers' body, community body, religious body, newspaper, co-operative, club, association | `politics`, `labour`, `community`, `sport` |
| `firm` | private company, agency house, plantation company, bank, state enterprise, co-operative enterprise | `firms_agent` sector stock, `money` for banks |
| `institution` | university, college, school of note, hospital, research institute, library, academy, court | `development` and `builds` capacity, `health` beds |
| `agency` | ministry or department, statutory board, regulator, commission, public corporation, armed service, police | `capacity_state`, the government's budget heads |
| `group` | business house, political family, faction | none; a set of links |

- **Firm or agency?** A state enterprise sells output and has a balance sheet: `firm`. A body paid from a budget
  head with a mandate: `agency`. The RBK is an `agency`; a state-owned commercial bank is a `firm`.
- **Outside this design:** states (`foreign`), places, assets and projects (D1 §3, D9), policies (D5). A finished
  project **creates** an institution or a firm; that hand-over is in §5.3. Works (films, books, matches) are
  records, not actors.

### 4.2 The record
One dataclass for all kinds, saved as JSON lines in the run folder (`entities/<kind>.jsonl`).

| Field | Meaning |
|---|---|
| `id`, `kind`, `subtype`, `name`, `aka[]` | identity; `aka` holds old names and the legacy keys (`P00042`, the name string) |
| `source` | `real` (exists in our history), `transplant` (a real thing founded here under other conditions), `engine` (generated), `story` (written for a story event) |
| `marker`, `canon` | R, ◇ or ◆; `approved`, `proposed` or `draft` |
| `tier` | A, B or C (§4.4) |
| `start`, `end`, `end_reason` | birth or founding; death, dissolution, merger |
| `seat` | taluk; for a person, the home taluk |
| `community`, `sector`, `parent` | the cell, the sector or the parent body it belongs to |
| `state{}` | the numeric stocks of §4.3 |
| `traits{}` | fixed or slow-moving scores of §4.3 |
| `links[]` | typed, dated edges: `holds`, `member_of`, `owns`, `founded`, `patron_of`, `rival_of`, `kin_of`, `successor_of` |
| `history[]` | append-only: `{label, type, text, run_id, draw}` |
| `page` | wiki slug, when a page exists |

### 4.3 State and traits by kind
All scores are 0..1 unless a unit is given. Every starting value is either from a source or a logged prior.

| Kind | State (moves) | Traits (fixed or slow) |
|---|---|---|
| `person` | `standing` (reputation), `health`, `wealth_class`, current roles | `born`, `sex`, `ability`, `charisma`, `integrity`, `ambition`, `ideology` (the two politics axes), `field`, `education` |
| `org` | `members`, `funds` (Rs lakh), `cohesion`, `standing`, `militancy` | `ideology`, `community_base`, `alignment` (party family) |
| `firm` | `capital` (Rs lakh), `workers`, `profit_rate`, `debt`, `ownership{}` (shares by owner class) | `sector`, `export_share`, `foreign` (bool) |
| `institution` | `capacity` (seats, beds or posts), `staff`, `quality`, `output` (graduates, patients, papers a year) | `level`, `funding` (state, mission, community, private) |
| `agency` | `staff`, `budget` (Rs lakh, from the ledger head), `capability`, `autonomy`, `backlog` | `mandate[]` (catalogue domains), `budget_head` |

### 4.4 Tiers
| Tier | Who | Update | Target count |
|---|---|---|---|
| A | The cabinet, party heads, the sovereign and heir, chief justice, RBK governor, service chiefs, heads of the largest bodies; the 20 largest firms; universities; the main agencies; the main community and union bodies | monthly | about 150 |
| B | Members of the House, senior officials, bishops, editors, notable writers and athletes; firms over about 100 workers; colleges, hospitals, newspapers, clubs, boards | yearly, in January | about 2,000 |
| C | Anyone else an event needs | none; generated when cast, kept if cast again | unbounded, no state |

- **Promotion and demotion** are rules, not judgement: an entity rises a tier when it takes a tier-A office or
  crosses a size threshold, and falls when it leaves or shrinks. Thresholds are params.
- The counts are caps. If a cap is hit the smallest entity of that tier is demoted.

## 5. Mechanics
### 5.1 Casting (stage 1)
- `actors` **handles** bus items that other engines already emit or can emit with no change to their numbers:

| Bus item | From | Casting |
|---|---|---|
| `vacancy` (office, reason) | `people`, `legislature`, `politics`, `actors` itself | run the appointment rule (§5.2) |
| firm entry / exit / investment (sector, amount) | `firms_agent` | name the entrant from the candidate list or generate it; choose the exiting or investing firm by weight |
| `strike` (unit) | `labour` | bind the union and the employer firm |
| campaign (org) | `community` | bind the leader who fronts it |
| project completed (kind, taluk) | `builds`, `development` | create the institution or state enterprise (§5.3) |
| `act_passed`, `policy_adopted` with a body in the instrument | `government`, `legislature` | create or reorganise the agency |
| election result, by-election | `politics` | update roles; this replaces the name matching in `legislature.py` (A-LG-H1) |

- Each binding is a logged draw on a stream keyed by the entity kind and the event id, so adding `actors` shifts no
  other engine's draws (design rule 3).
- **Names.** A `names` kit is extracted from `politics/candidates.py` (the lists by community, sex and era) and
  extended with patterns for firms, colleges, clubs and papers. One generator, so a name is never produced twice.

### 5.2 Careers: the appointment rule
- An office has `criteria`: field, minimum seniority, the appointing body, and balance terms (region, community,
  party) where real practice had them.
- For each eligible person `score = b_fit × fit + b_ab × ability + b_sen × seniority + b_link × link to the
  appointer + b_bal × balance need + Gumbel noise`. The winner is drawn by logit. The draw is logged with its top
  five, as the government agent already does.
- `cabinet.yaml` stays as the way to **pin** an approved appointment; the rule fills what is not pinned.
- A person leaves a role by death, retirement (age rule by field), defeat, dismissal, resignation or promotion.
  Each exit emits `vacancy`.
- **Life events** (tier A monthly, tier B yearly): death, illness, retirement, an honour, a move abroad.
  - Death keeps the existing rule: a real natural death on its real date; otherwise the life table by age, sex and
    era (A-PP1). The yearly `params/people/<year>.yaml` files become rows of the registry.
  - Pipeline: each January a cohort of new notables enters tier B. Real people enter in the year their real career
    began (P-2); generated people fill the rest, with numbers per field tied to the engines (graduates, party
    membership, firm counts).

### 5.3 Organisations: lifecycle
One set of rules for `org`, `firm`, `institution` and `agency`, with params by subtype.

- **Founding (kit K3).**
  - The owner's aggregate decides **that** something is founded (a firm entry, a completed project, an act).
  - `actors` decides **what it is called and who leads it**. It first looks in the candidate list
    (`sim/params/actors/candidates_<kind>.yaml`): real bodies with their real founding year, sector, place and
    **preconditions** (for example FACT: a fertiliser policy, power available at Aluva). A candidate whose
    preconditions hold is cast with probability rising as its real year approaches and passes. If none fits, a
    generated entity is made.
  - A candidate with no matching aggregate event is never founded by `actors` alone. If its real year passes by
    more than a set margin the year proposal lists it as "not founded in this world" for the user to see.
- **Size.** Each January the owner's sector growth is shared out by Gibrat's rule: `g_i = g_sector + e_i`, with the
  variance of `e_i` falling with size. Shares are then rescaled so that principle 1 holds.
- **Opening distribution.** At activation, a sector's stock is split among its named firms by a Zipf law fitted to
  the real size counts (2,273 Kerala factories in 1959, 1,968 under 100 workers; already cited in
  `firms_agent.yaml`) and the real large firms of the date from research.
- **Failure, merger, split.** Monthly hazards for tier A and yearly for tier B: failure rises with losses, debt and
  youth; a split fires when `cohesion` is under a threshold (party splits stay with `politics`, which already has
  them; `actors` records them); nationalisation and privatisation come only from policy events.
- **Leadership.** The head is an office. A vacancy runs §5.2.
- **Hand-overs.** A completed project emits its kind and taluk; `actors` creates the entity with the project's
  capacity as its opening state. From then on the capacity owner (`development`, `health`) keeps the total and the
  entity holds its share.

### 5.4 Agencies
- Created by an act or an executive order whose catalogue entry names a body. The entry gains an optional
  `creates: {kind: agency, subtype, mandate, budget_head}` field. The first build back-fills the bodies that exist
  at activation (departments, the RBK, the Public Service Commission, the Development Fund, the Defence Force,
  boards) from approved canon.
- `budget` is read from the ledger head; `staff` from the public-employment figures in `labour`.
- `capability` moves slowly toward a target set by staff per unit of mandate, the head's `ability`, `autonomy` and
  age. The single index of `capacity_state` remains the mean; agencies give it a spread by domain.
- In the July budget each agency submits a request above its last budget (a param share). Stage 2 only: this enters
  the government agent's choice as a small bias for the agency's domain.

### 5.5 Feedback (stage 2)
`actors` publishes `actors.mod.<engine>.<key>`; the owner multiplies or adds it, lagged one month. All are off
(equal to 1 or 0) before `feedback_from`. Proposed first set, each a weak prior to be validated:

| Id | Channel | Read by | Effect | Bound |
|---|---|---|---|---|
| A-NE1 | minister and agency capability by domain | `capacity_state` | lead time and ramp of that domain's programmes | ±20% |
| A-NE2 | firm heads' ability, by sector mean | `firms_agent` | expected return in the hurdle test | ±1 point |
| A-NE3 | org leader charisma and org cohesion | `community`, `labour` | campaign hazard; union militancy | ±25% |
| A-NE4 | party head | `politics/leaders.py` | already built (A-J1e); the head becomes an `actors` person | none new |
| A-NE5 | RBK governor's stance (hawk to dove) | `rbk`, `money_v2` | reserve-cover target | ± a set step |
| A-NE6 | agency budget requests | `government` | bias in U for the agency's domain | small, capped |
| A-NE7 | institution quality | `development` (literacy, skills), `health` | output per seat or bed | ±10% |

(`A-NE` is a proposed prefix. Check the assumption register for a clash before using it; `A-AC` is taken.)

### 5.6 Where it sits in the month
- Engine key `actors`, cadence M, phase `social` for handlers and life events, so it sees the month's decisions and
  market results. Appointments made in month *t* are visible to `decide` in *t*+1.
- Reads: `people.alive` is replaced by `actors.alive`; `people` is folded into `actors` at activation and archived.
- Writes: `actors.*` only (`actors.alive`, `actors.offices`, `actors.mod.*`, `actors.news`).
- Events for the month pages go through the normal `Result.events`, with the entity ids in the record so that pages
  can link them.

## 6. Real, altered and invented
- **Real people:** P-2 applies. Birth, family and community are real. Education and career are drawn, with the
  real field as the strongest prior.
- **Safeguard (U4, approved 2026-11-11):** the engine draws public careers only. Invented scandals, crimes and private
  misfortunes happen only to ◆ generated people. For real people alive today the engine draws nothing beyond public
  office and public work. A real person's page always states which parts are real.
- **Real bodies:** a body that exists at activation in approved canon is `real` or `altered-real`. One founded later
  from the candidate list is `transplant`, and its page says so.
- **Research:** candidate lists and rosters come from sourced files in `research/` (Gemini documents condensed by
  `scout`, checked by `fact-checker`). An entry without a source is not loaded as `real`.

## 7. Outputs
- **Registries as views**, written at approval from the approved World: `offices.yaml`, `politicians.csv`,
  `records.yaml` holders, and new `firms.csv`, `institutions.csv`, `agencies.csv`, `orgs.csv`.
- **`world check` gains rules:** no dead office holder; one holder per office; every name on a month page resolves
  to an id alive on that date; named sums within the owner's totals.
- **Wiki:** a generator makes or refreshes the infobox and the dated "History" list of an entity page from the
  record. Prose is left alone. List pages (companies, vice-chancellors, governors of the RBK) are built from the
  tables.
- **Year proposal:** a short "People and bodies" section: tier-A vacancies due, candidates near their real founding
  year, entities near a threshold.

## 8. Build plan
Each step is one task under `collab/PROTOCOL.md`, with a parity test against the approved runs. Steps 1 to 3 change
no number.

| Step | Scope | Gate |
|---|---|---|
| 0 | The user's decisions (§9): done 2026-11-11. Research briefs R-ACT-1 to 4 (§10) | approved |
| 1 | `world.entities`, the record, ids, save and load, `world check` rules. Importers: `politicians.csv`, `params/people`, `offices.yaml`, `cabinet.yaml`, `community.yaml` orgs, `leaders.yaml`, `wiki/_meta/entities.yaml`, bodies named in approved canon | load and save round trip; every imported key resolves; all other channels bit-identical |
| 2 | `names` kit; the `vacancy` item; the appointment rule; `people` folded in; `legislature` and `leaders` read roles by id | 1952 to 1955 replay with the same office holders as approved canon (pins where a draw would differ) |
| 3 | Casting handlers for firms, strikes, campaigns, projects and acts; opening size distributions; founding with candidates; Gibrat sizes; lifecycle hazards; generated registries and wiki infoboxes | sums rule holds every month; determinism; firm-size backtest |
| 4 | Feedback channels A-NE1 to 7, one at a time, each with a test and an on/off comparison report | `sim-validator` review; effect sizes within bounds over a 10-year ensemble |
| 5 | By-elections and story draws move inside the World through `vacancy` and the negotiation menus (review X4) | the 1955 by-elections reproduce from inside the run |

**Backtests.**
- Firm sizes: the simulated size distribution in 1959 against the real factory counts.
- Ministries: durations and turnover of ministers against real Kerala 1957 to 2021 and Ceylon.
- Founding: under real-world conditions (a run with India's policies as drivers), candidate bodies are founded
  within a band of their real years.
- Mortality: deaths of tier-A and B people by age against the life table.

**Cost control.** Tier A is about 150 records a month and tier B about 2,000 a year: negligible run time. The cost
is research and review, so steps 1 to 3 use importers and generated lists, and only tier A is reviewed by hand.

## 9. Decisions (approved by the user 2026-11-11: "Approve U1 to U7 as recommended")
| Id | Question | Decided |
|---|---|---|
| U1 | Scope: all kinds of §4.1, or people and firms first? | All kinds in the registry (step 1 is cheap); behaviour in the order people, agencies, firms, institutions, orgs |
| U2 | Activation: from which month, and are 1947 to 1955 back-filled? | Casting from 1956-01. Back-fill 1947 to 1955 by import only (what canon already names), no new draws in approved years |
| U3 | Feedback: may named entities change numbers? | Yes, but only after step 3 has run for a simulated year, one channel at a time, starting with A-NE1 |
| U4 | The safeguard for real people in §6 | Adopt it |
| U5 | Which outcomes are forks? | Death or removal of a tier-A person outside the life table; founding, failure or nationalisation of a tier-A body; the choice of PM, chief justice and RBK governor. Everything else is automatic and listed in the batch |
| U6 | Tier caps (150 and 2,000) | Start there; revisit after 1956 |
| U7 | Order against the framework review | After its R1 fix and the persistence contract (review D1), since `actors` relies on saved state. Step 1 can be built in parallel |

## 10. Research needed (briefs for `researcher` or Gemini plus `scout`)
| Id | Content | Feeds |
|---|---|---|
| R-ACT-1 | Large firms in Travancore-Cochin, Malabar and South Canara, 1947 to 1960: name, sector, place, founding year, owners, workers. Extends R-C-FIRM | opening distribution, candidates |
| R-ACT-2 | Real Kerala companies, institutions and public bodies founded 1956 to 1990 with year, place and what made them possible | candidate lists and preconditions |
| R-ACT-3 | Departments, boards and statutory bodies of Travancore-Cochin and Madras in 1956, with staff where known | agencies at activation |
| R-ACT-4 | Notable Kerala people born 1880 to 1940 by field, with birth, death and first public role (P-2) | the tier-B pipeline |
| R-C-ORG | Already open: membership and leadership of the community bodies and union federations | orgs |

## 11. Not verified
- The inventory in §2 was made by reading module headers, param files and the design index, not by running the
  engines. A builder should confirm each "lacks" entry against the code before step 1.
- Bound sizes in §5.5 and the tier caps are starting priors, not fitted values.
- The bus item names for firm entry, campaigns and project completion are to be confirmed or added in step 3; where
  an engine does not emit one today, adding it must not change that engine's numbers.

## 12. Status, 2026-11-12 (Claude)
Steps 1-5 built and merged (T-0106, T-0110; reports in `collab/reports/`). Feedback channels A-NE1 to 7 are off (U3).
Not done: the simulated sides of the ministry-duration and 1959 firm-size backtests (multi-year ensembles), Ceylon
ministry data, agency budgets linked to ledger heads, failure hazards for non-firm bodies. Choices taken for the user's
review: `collab/reviews/choices-to-review-2026-11-12.md` items 1-10.
