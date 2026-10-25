# D11. Build plan: phase B in detail

Written by Claude on 2026-10-25, after gate A (T-0049). It turns the B rows of D8 into task files T-0050 to T-0064,
and sets the rules that every phase-B task shares. D8 keeps the outline; this file is the working plan.

## 1. What phase B is for
- Phase A built the backbone: schema, param tree, contract v2, ledger, demography v2 (shadow), steering, econ
  plan/close and econ_m (shadow), and the channel harness.
- Phase B closes the loops. The matrix rows marked `B-*` get built, and loops 1–4 of D4 must show in a native 1952
  run (gate B, T-0064):

  | Loop | Path | Rows built in phase B |
  |---|---|---|
  | 1 Rain → government | C01 → A01/A02 → L02 → M01, L01/L04 → G03 | C01, A02 (T-0053); L02 (T-0057); L01 (T-0055) |
  | 2 Disease → population | C04 → H01 → H03, H04 → E03 | C04, H01 (T-0054); H03 (T-0051) |
  | 3 Boom → industry | D01 → D02 → W01 → W02 → econ_m → H03 | W02 (T-0058); D02 as posts (T-0052) |
  | 4 Budget → election | F01 → E01/E02 → H05 → G04 | F01 (T-0058); E01, H05 (T-0059); G04 stays partial until C-1 |

- **Phase B changes engine numbers in native years. That is its purpose.** Approved canon (1947-08..1951-12) must
  not move.

## 2. Rules for every phase-B task
The working rules of T-0035 apply as before: follow the spec literally, work only in the worktree, use the
interpreter, write `BLOCKED:` when stuck, and commit after each numbered item.

**R1. Canon parity P′ (replaces parity P).**
- These must pass:
  - `tests/test_parity_1951.py`;
  - `tests/test_phaseA_1949_51.py`;
  - `tests/test_canon_parity_B.py`, built in T-0050. It runs a fresh 1947-08..1951-02 and compares every
    canon-facing indicator, draw, event and proposal with the approved run, except the 25 known 1951-01..02
    differences listed in its fixture (T-0049 summary item 2).
- A task that moves a canon-facing number in 1947–51 has failed, whatever else it does.

**R2. Mode policy: shadow-conditioned to 1951, native from 1952-01** (D7 §3 and §5).
- **New engines** (health, disasters, labour, plantations, banking, migration) have one row in `world_modes.yaml`:
  - `shadow` with `condition: true` for 1949–1951;
  - `native` from 1952.
  - In 1947–48 they are `off` unless the task says otherwise.
- **Rebuilt engines** that canon reads today (agriculture, hazards, money, politics) keep their legacy path to 1951-12.
  - The new code lives in a kit (`world/kits/<name>.py`). It runs in 1949–51 as a **shadow twin**: a separate
    engine `<key>_v2`, mode shadow, which writes `<key>_v2.*`.
  - From 1952-01 the main engine calls the same kit and writes its usual channels plus the new ones. Its first v2
    month starts from the twin's end-1951 state (the handover mechanism of T-0050).
  - `params/engine_versions.yaml` (T-0050) holds the switch month per engine: `v2_from: 1952-01`.
- Never make a canon engine read a shadow value: `World.get` raises `ShadowLeak`, and that must stay so.

**R3. The 1952 reference and the native diff.**
- T-0050 saves a reference native run: 1952-01..1952-12, seed 1952, from the approved end-1951 World. It goes to
  `sim/runs/_ref/phaseB-1952/`. It is not canon.
- Every later task:
  - re-runs the same year;
  - reports `world diff` against the current reference;
  - explains each canon-facing indicator that moves by more than 1%, with the row that moves it.
- Claude refreshes the reference at each merge (`python -m kerala_sim.world ref 1952`, T-0050).
- **The reference is not in git.** It is about 22 MB and deterministic, and rebuilds in about 12 s. Each checkout or
  worktree runs `world ref 1952` before diffing (T-0050 review).
- **Findings in the first reference** (T-0050), for the tasks named:
  - the CPI spikes from 344.6 to 351.5, 376.9 and 357.9 in single months (T-0056 explains or fixes them);
  - no hazard fires in all of 1952, strikes included (T-0057 checks the rates);
  - the rice stock falls to 0.75 months in July (T-0053).

**R4. Matrix rows and channel tests.**
- Each matrix row a task builds gets a test in `tests/test_channels.py` (the D4 perturbation, with the sign and the
  order of size from its anchor).
- The row is marked `exists` in `interaction_matrix.csv` only when its test passes.
- `world check --coupling` must not report more unread channels or unmatched reads than before the task.

**R5. Assumptions and data.**
- Every new parameter gets an id (`A-<ENGINE>-<n>`) in `sim/ENGINES.md`, with a source or the flag `weak`.
- Real-world numbers come only from tagged research files ([S], or [W] flagged weak). Never invent a real figure.
- A missing number is a `weak` assumption with its reason, or a `NEEDS-DATA:` line in the report.

**R6. Conditioning** (D7 §3–4).
- Engines with a D7 anchor solve a named offset per year in 1949–51 and log it as `A-CC-<engine>-<year>`.
- Bounds go in `params/conditioning.yaml`. An offset outside its bounds is used, never clipped, and written as a
  clash record.
- Canon events in conditioned months come from the canon event feed (T-0050). Engines do not draw their own
  hazards in those months.

**R7. Events and handlers.**
- Events are made with `world.events.make_event` and must have a kind from `params/events.yaml`.
- A handler declares `handles` and implements `handle`. Its sizes go in `params/impacts/<engine>.yaml`, keyed by event
  kind, with a formula over the payload, named parameters and sources.
- No handler's draw may shift another engine's random stream: use the handler streams of contract v2.

**R8. Speed.**
- A native 1952 year, one seed: at most 60 s on this machine.
- The full suite stays under 20 minutes (16 at gate A).
- A task that breaks either reports why and what to cut.

## 3. Tasks and order
At most two agy runs at once, and only with disjoint Scopes. `econ_m` is the hub: T-0051 gives it an input registry
(`params/econ_monthly.yaml` `inputs:`), so later tasks add rows there and handlers in their own engines, not code in
`econ_m.py`.

| Wave | Task | D8 row | Builds | Depends on | Matrix rows |
|---|---|---|---|---|---|
| 1 | **T-0050** | B-0 (new) | event bus and bridge, canon event feed, `condition` flag, v2 switch, shadow twins and handover, P′ test, 1952 reference | gate A | — |
| 1 | **T-0052** | B-12b | the money legs that close I-3; one owner for RBK notes and reserves; I-5 and I-6 in World code; `interest_due` on old Worlds | gate A | D02 as posts |
| 2 | **T-0051** | B-12a | econ_m native from 1952: input registry, flows by sector and release profile, plan before the market phase, plan rebuilt on load, labour supply from `demography.act` | T-0050 | H03 (labour supply part) |
| 2 | **T-0054** | B-3 | health v1: SEIR per disease × division, malaria stock model, programmes, mortality multipliers to demography | T-0050 | C04, H01, (U04 first part) |
| 3 | **T-0053** | B-1 | agriculture v2: crops × taluk × stage from `climate.month`, food balance, flood and drought handlers | T-0050, T-0051, R-B-AG | C01, A02, A06, X04 |
| 3 | **T-0056** | B-5 | money and banking v2: RBK sheet, banks and co-operatives, credit rate and supply, CPI from econ_m from 1952 | T-0051, T-0052 | M02, M03, M04, WD01 |
| 4 | **T-0055** | B-2 | disasters engine and hazard outcome handlers: deaths, days lost, damage, relief, power inflow | T-0053, T-0054 | C03, H02, L01, O01, X01–X03, U11 |
| 4 | **T-0060** | B-7 | commodities supply response; plantations vintages; export prices to farm incomes | T-0051 | D03, D04, P01 |
| 5 | **T-0057** | B-4 | labour v1: bargaining units, rounds, strikes as failed bargains, wages to prices | T-0055, T-0056 | A04, L02 |
| 5 | **T-0058** | B-8 | fiscal capacity by head; power shortfall into econ_m | T-0051, T-0055 | F01, W02 |
| 6 | **T-0059** | B-6 | politics on channels: monthly economic inputs, handlers replace `politics_news.yaml`, electorate from `pop.N` | T-0057 | H05, E01, L03, S01, PE01 |
| 6 | **T-0061** | B-10 | travel time between taluks by mode; taluk price differences | T-0056 | (G-5, M-1) |
| 7 | **T-0062** | B-11 | input–output links in econ_m; excise and alcohol; fuels and the oil bill; adaptive expectations | T-0056, T-0060 | (G-6, G-14, G-16, M-2) |
| 7 | **T-0063** | B-9 | urbanisation: moves between places, reclassification, urban shares to politics, urban and rural CPI | T-0059, T-0061 | U01, U02, U08, U09 |
| — | **T-0064** | gate B | loops 1–4 in a 1952 native run, a 30-seed 1952 kickoff, and the retro-fill amendment bundle for 1949–51 | T-0050–T-0060 (loops 1–4 are complete after wave 6's T-0059; T-0061–T-0063 are not on them) | — |

D8's B-12 is split in two (T-0051, T-0052) because its econ part and its ledger part touch disjoint files and can
run apart.

**Spec status.**
- **Ready:** T-0050 to T-0054. They have exact Scope, steps and pass bars (T-0053 also waits on R-B-AG).
- **Draft:** T-0055 to T-0064. Their goals, scope, items and bars are set, but Claude refreshes each before dispatch
  against the merged code of its dependencies, because their interfaces depend on those results.

**Runners.**
- **From T-0051 on, one Sonnet session builds every remaining task in order, and Claude orchestrates and reviews**
  (user, 2026-10-25). The procedure is in `collab/PHASE-B-RUNBOOK.md`; branches are `phaseB/T-NNNN`.
- Earlier plan, superseded: agy (Gemini Flash High) when its quota returns, Haiku subagents meanwhile. T-0050 ran
  that way.
- Review stays with Claude.
- `sim-validator` (Opus) reviews T-0054 (health) and T-0056 (banking), and the gate.

## 4. Research needed (Gemini Task mode or agy research; quotes and URLs required, PROTOCOL lessons apply)
| Id | For | What | Have now |
|---|---|---|---|
| R-B-AG | T-0053 | area and production by crop for Travancore-Cochin and Malabar district, 1950–56 (rice by season, coconut, tapioca, pepper, rubber, tea, coffee, cashew, arecanut); crop calendars by stage; flood and drought crop-loss shares | rice only (`economy_m.CROPS`, A-AG3) |
| R-B-H | T-0054 | verify R-H1 rows (Kerala and Ceylon CDR, IMR, malaria cases 1945–65); the NMCP spray coverage in Travancore-Cochin; cholera and smallpox deaths by year | `research/gemini/R-H1-health-1945-65.md` [W] |
| R-B-DS | T-0055 | the 1924 and 1961 Kerala floods (deaths, area, damage), landslide death rates, relief scales in the Travancore and Madras famine and relief codes | none in `sim/data` |
| R-B-L | T-0057 | strikes, workers involved and man-days lost in Travancore-Cochin and Madras 1948–60 (Indian Labour Year Book); coir and cashew wage settlements | `R-L1-labour-1948-60.md` [W], mostly NOT FOUND |
| R-B-FC | T-0058 | unit costs 1950–56: a teacher, a hospital bed, a mile of road; Travancore-Cochin budget heads by department | `projects.yaml`, `project_costs_1945_1960.csv` (projects only) |
| R-B-PL | T-0060 | rubber and tea area by planting year (vintage), yield curves, tapping response to price; coir and cashew employment | Rubber Board series in `world_prices_1948_1960.csv` (prices only) |
| R-B-TT | T-0061 | road, rail and waterway network about 1951 (mileage by taluk, rail lines, boat routes); travel speeds by mode | none |

Research runs first where a task needs it (R-B-AG before T-0053, R-B-H before T-0054). A task can start on
`weak` placeholders if its research is late. The placeholders are listed, and the task is refreshed when the data
arrives.

## 5. Decisions on the path
- **The Christian fertility clash** (T-0043; the user's decision). It affects only demography's 1949–51
  conditioning, not T-0054's native 1952. T-0054 can be dispatched either way and keeps the clash records as they
  are.
- **Demography native from 1952-01.** D7 §5 (approved) already sets native from 1952-01, so this needs no new
  decision. 1949–51 stays shadow until the user approves the retro-fill amendment (T-0064). Politics keeps reading
  the legacy population engine until T-0059 switches H05, which is reported as a 1952 change.
- **The retro-fill amendment** (D7 §3.4). Gate B bundles one amendment proposal per engine for 1949–51: demography,
  agriculture, econ_m with the ledger, labour and health. The user approves or amends each one.
