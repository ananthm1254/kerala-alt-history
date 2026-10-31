# D8. Build plan: phase A in detail, B–F in outline

**Workflow** (`collab/PROTOCOL.md`):
- Claude writes one task file per row below, with exact Scope (files), interfaces, tests and pass bars.
- Antigravity codes to the spec on Gemini. Sonnet on agy only if Gemini fails review (agy usage limits; user, 2026-10-24).
- Claude reviews the diff, the tests and every new assumption, then merges.
- Two tasks run at once only when their Scopes are disjoint.

Every phase-A task keeps the 336 existing tests passing, and passes **parity P**:

> `world rerun` of 1947-08..1951-12 in import mode, and the native replay of 1951-03..1951-12 from the 1950 World,
> give months, indicators, draws and proposals identical to the approved runs.

## Phase A: the backbone
| Task | Builds | Scope (new or changed files) | Done when | Runner |
|---|---|---|---|---|
| **A-1** Schema and store | the field registry `params/schema.yaml` (dims, unit, owner, lag, canon_anchor); `world/schema.py` (register, validate, unit conversion); arrays in `world.state` saved to npz and loaded; `world/crosswalk.py` (D1 §7) | `world/schema.py`, `world/crosswalk.py`, `world/state.py` (save/load of arrays), `params/schema.yaml`, tests | a World with registered arrays saves and loads bit for bit; the crosswalk tests pass (5↔3 communities, taluk↔division by year, age bands); every path the current engines write is registered; parity P | Gemini |
| **A-2** Param tree | `world/params_tree.py` (`world.param(path, tick)`, dated values with `by`); `params` engine (owns the tree; applies changes only from events and directives); migrate `hazards.yaml` facts and `world_adapters.yaml` constants | `world/params_tree.py`, `world/engines/params.py`, `sim/policy/params/*.yaml`, `world/kits/hazard.py` (read facts through the tree), tests | every 1949–51 hazard multiplier and adapter constant reads the same value through the tree; parity P | Gemini |
| **A-3** Contract v2 | phases and ordering (D3 §2); `handles`, `posts`, `params`, `iterate` attributes; the event record and `params/events.yaml` taxonomy; dispatch queue (same month to later phases, next month otherwise); handler and decide random streams; fixed-point loop (no engine uses it yet) | `world/contract.py`, `world/runner.py`, `world/order.py`, `world/events.py`, `params/events.yaml`, `params/engines.yaml` (phase column), tests | the engine order equals today's (`world list`); a toy handler test (event in phase 3 reaches phase-6 handler the same month, a phase-2 handler next month); a toy fixed-point block converges; adding a handler shifts no draw; parity P | Gemini (Sonnet only if it fails review) |
| **A-4** Monthly ledger | `world/ledger.py` (post, institutions, balance sheets, physical accounts, invariants I-1 to I-4); the opening balance sheet at end-1951 (D2 §7, gaps logged A-LD1); posts from `development`, `commodities`, `money` (notes) and food imports | `world/ledger.py`, `world/engines/ledger.py` (close phase), the three engines' post calls, `params/ledger_opening.yaml`, tests | invariants hold every month of a native 1951 replay; the fund and development balances equal their engine states; parity P (posts add records but change no indicator) | Gemini |
| **A-5a** K5 cohort kit | `world/kits/cohort.py`: `pop.N[t, a, s, c]` ageing monthly, births by ASFR, deaths by life table × multipliers, migration flows by age profile; real-mode backtest | `world/kits/cohort.py`, `backtests/bt_cohort.py`, `data/manual/kerala_srs_*.csv` (from research task R-A2), tests | real Kerala 1951→2011 from real SRS rates: totals within 3% at every census, 0–14 share within 2 points (BUILD-PLAN P1-5 bar) | Gemini (+ R-A2 research) |
| **A-5b** Demography v2 in the World | `demography` engine on the kit in the `physical` phase, `shadow` with conditioning in 1947–51 (D7 §3), taluk split from the 2011 shares rescaled to canon divisions; `pop.edu` and `pop.act` initialised from census 1951/1961 tables and the society engine | `world/engines/demography.py`, `params/demography_v2.yaml`, `params/conditioning.yaml`, tests | conditioned 1947–51 totals equal canon within 1e-9; offsets inside bounds or listed as clashes; native 1952 smoke run; still `shadow` (promotion is the user's, D7) | Gemini |
| **A-6** Steering and commands | `steer/<year>.yaml` schema and loader; `kickoff` (multiprocess ensemble), `propose` (sections 1, 3, 5 of D6 §3 first; forks once C exists), `run`, `approve` (generic `apply_decision` dispatch), `rollback`, monthly snapshots; `canon_runs.yaml` rows for 1950 and 1951; `steer/1950.yaml` and `steer/1951.yaml` written from the approved settings | `world/steer.py`, `world/__main__.py`, `world/ensemble.py`, `world/propose.py`, `steer/*.yaml`, `params/canon_runs.yaml`, tests | `world run 1951` from `steer/1951.yaml` reproduces `world-1951-03_1951-12-month-1951-s1951` exactly, and `world approve 1951` reproduces `world_approved/` exactly (the `y1951_approve.py` decisions); a 30-seed kickoff of 1952 runs in under 3 minutes; rollback re-run differs from the original only after the changed month | Gemini (Sonnet only if it fails review) |
| **A-7** Econ plan/close and `econ_m` | E1 split into `plan(year)` and `close(year, realised)`; the monthly block `econ_m` (D2 §6) in `market`; population and literacy read from the schema when `demography` v2 is native (until then the old paths) | `econ/pipeline.py`, `world/engines/econ.py`, `world/engines/econ_m.py`, `params/econ_monthly.yaml`, tests | with no shocks and flat seasonality, plan + 12 months + close equals `advance()` to 1e-9 for 1949–60 sovereign; invariant I-6 holds; parity P | Gemini (Sonnet only if it fails review) |
| **A-8** Channel harness | `tests/test_channels.py` perturbation harness driven by `interaction_matrix.csv`; `world check --coupling` (unread channels, reads with no row, rows with no test) | `tests/test_channels.py`, `world/check.py`, tests | the 12 `exists` rows have passing channel tests; the coupling report runs on the 1951 World | Gemini |

**Research tasks for phase A** (agy, quotes and URLs required):
- **R-A1**: opening stocks for 1951. Bank deposits and credit in Travancore-Cochin and Ceylon 1950–52; currency in
  circulation; co-operative credit; household gold (if any estimate exists).
- **R-A2**: Kerala SRS and earlier vital rates. ASFR, life tables or age-specific death rates (1951–2011);
  Travancore-Cochin 1951 census age tables; Census 1961 education × activity tables.

- **R-U1** (T-0046, T-0047): town and city data for D9: the 1951 town populations and urban shares, city
  populations 1961–2011, municipal finance, the urban-rural gap, agglomeration estimates (T-0046); and a sourced
  profile of each of the eleven starting cities (T-0047). T-0043 needs T-0046.

**Phase-A schema additions from D9 and D10** (done by Claude, 2026-10-24): dims `u`, `z`, `f`, `i` in
`params/schema.yaml`.

**Dispatch order:**
1. A-1;
2. A-2 alongside A-5a (and R-A1, R-A2);
3. A-3;
4. A-4 alongside A-6;
5. A-5b alongside A-8;
6. A-7.

**Gate A** (Claude's review, then the user sees a summary):
- parity P holds;
- `world run 1951` and `approve 1951` work from the steering file, with the per-year scripts archived to
  `sim/periods/archive/`;
- demography v2 is conditioned to canon in shadow;
- the ledger closes every month;
- the coupling report runs.

## Phase B: close the loops (the matrix rows marked B-*)
**The working plan is `D11-build-phase-B.md`** (2026-10-25): its rules (parity P', the mode policy, the 1952 reference), seven waves, and task files T-0050 to T-0064. B-12 is split into T-0051 and T-0052, and a new B-0 (T-0050) builds the event bus. The table below is the outline.

| Task | Content |
|---|---|
| B-1 | agriculture v2: all crops by taluk and stage from `climate.month`, food balance, flood and drought handlers (C01, A02, A06, X04) |
| B-2 | hazard outcomes to handlers: demography deaths, econ_m days and damage, fiscal relief, power inflow; disasters engine with damage functions (C03, H02, L01, O01, X01–X03) |
| B-3 | health v1: SEIR per disease × taluk, malaria stock model, programmes, mortality multipliers to demography (C04, H01); backtest Ceylon CDR 1945–55 |
| B-4 | labour v1: bargaining units, rounds, strikes as failed bargains, wages to prices (A04, L02); calibrated so 1949–51 strikes match canon (D7) |
| B-5 | money and banking v2: the RBK balance sheet, banks and co-operatives, the credit rate and supply, prices from `econ_m` replace A-K4 (M02–M04, WD01) |
| B-6 | politics on channels: monthly economic inputs, event handlers replace `politics_news.yaml`, electorate from `pop.N` (H05, E01, L03, S01, PE01) |
| B-7 | commodities supply response and plantations vintages (D03, D04, P01) |
| B-8 | fiscal capacity: spending heads build capacity in education, health and works; power shortfall into econ_m (F01, W02) |
| B-9 | urbanisation (D9 §4.2): moves between places, reclassification of places, urban shares to politics (A-PO-E8 retired), urban and rural CPI (U01, U02, U08, U09) |
| B-10 | travel time between taluks by mode (D10 G-5) and taluk price differences (M-1) |
| B-11 | input–output links in `econ_m` (G-6); excise and alcohol (G-14); fuels and the oil-import bill (G-16); adaptive expectations (M-2) |
| B-12 | econ_m native and the money legs (added 2026-10-24 from `collab/reviews/validator-T-0041-T-0045.md`): flows by sector and a budget release profile, not one aggregate scale (F4); plan before the market phase, `plan()` raises on an unclosed year, `realised` counts posted months (F5); one owner for RBK notes and reserves, I-5 and I-6 in World code (F8); econ deducts the export duty (F6); rice profile on the paddy share, rice-stock clamp and the 5% handling loss, A-FB4 indexed to the rice price (F12); the money legs that close I-3. These change engine numbers, so the canon years need D7 conditioning. T-0049 adds: save the econ plan with the World, or plan on load (econ_m is inactive on a reloaded World until the next January); development `interest_due` is missing from Worlds saved before T-0048. |

**Gate B.** The loops 1–4 of D4 show in a 1952 native run, and their channel tests pass.

## Phase C: the decision layer
Working plan: `D12-build-phase-C.md` (tasks T-0066 to T-0075).

| Task | Content |
|---|---|
| C-0 | Catalogue seed (research plus Claude): the approved 1947–51 decisions as `canon` entries; real Kerala and Indian legislation and programmes 1952–75 as transplants and mirrors; the parametric families |
| C-1 | Government agent, budget, bill flow into the legislature, act → params (F02, F04, G01, G02, G04); backtests G-BT1, G-BT2 |
| C-2 | Community organisations, movement and union pressure into U, endorsements (G05, S02, S03) |
| C-3 | Firms as agents (K3), investment hurdles from risk channels (O02) |
| C-4 | Foreign relations with memory, leverage, computed K7 weights; menu templates replacing the yearly menu files (N01, N02, N04) |
| C-5 | State capacity (D10 G-10): civil service, recruitment, corruption; capacity scales every policy's implementation |
| C-6 | National and regional identity (G-12), fed by siting competition between cities (U13) and language and border disputes |

**Gate C.** A 1952–56 native ensemble makes plausible choices with no hand weights. Fork detection gives a 1952
proposal the user can answer. Then canon resumes with 1952 (decision Q4).

## Phase D: the missing domains (need-by order)
| Engine | Content |
|---|---|
| D-edu | education flows |
| D-land | holdings and reforms |
| D-fish | fisheries |
| D-power | reservoirs and grid, extending `development` (C02) |
| D-infra | infrastructure (W03) |
| D-mig | migration and diaspora from causes, remittances (E04, N03, M05, MG01–MG03) |
| crown, defence, territory, public order, justice | |
| community v2, gender, media, culture, science | |
| D-sport | multi-sport and cricket (SP01) |
| D-urban | the cities engine: city profiles and memory, agglomeration, land and housing, services, municipal finance and local elections (D9 §4.3–4.4a; U03–U07, U10, U12, U13) |
| D10 Tier 2 | local government (G-9), language (G-11), religious economy and pilgrimage (G-13), water and the backwaters (G-15), transport operations (G-17), mining (G-18), household wealth (G-19), the health system (G-20), civil society (G-21), family structure (G-22), smuggling (G-23), crime and policing (G-24), state symbols (G-25), each by its need-by date |
| tourism, environment, ageing | |

Each engine follows the BUILD-PLAN §2 definition of done, plus its matrix rows and channel tests.

## Phase E: narrative
| Task | Content |
|---|---|
| E-1 | K8 casting (`people.assign`) and the names generator (PE02) |
| E-2 | salience and narrative templates |
| E-3 | wiki and table generators (census, budget, elections, leagues, medals, infoboxes) |
| E-4 | the gazetteer of places (D10 G-3), so every event has a named place |
| E-5 | sample households for life stories and mobility statistics (M-3) |

## Phase F: validation and speed
| Task | Content |
|---|---|
| F-1 | Real-mode twin of the coupled World 1951–2011, with a scorecard against real Kerala |
| F-2 | History matching, then ABC on the main parameter groups |
| F-3 | Plausibility envelopes (`params/envelopes.yaml`) |
| F-4 | Performance to the D1 §6 budget (numba where `econ/research/bench` showed gains) |

## Usage budget
- **Code**: agy does all coding; Claude only writes specs, reviews and makes small fixes (memory: offload to
  Antigravity).
- **Subagents**: at most 2 at once and 6 a session.
- **Opus**: used for C-1's agent design review and `sim-validator` runs on A-5a, B-3, A-7 and C-1.
