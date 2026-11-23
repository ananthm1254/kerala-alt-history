# Data the engine reads and the data behind its calibration

Two kinds of data reach Core v3:
1. **Files the code reads at run time** (section 1).
2. **Data that set the calibration levers**: the values sit in `core_v3.yaml` with the source in the lever's note and the V3-n entry
   (section 2).

Estimates follow the project rule: where a real series has gaps, an estimate or extrapolation fills it. The lever note or the CSV's
source flag marks it as an estimate (`GUESS`, `estimate`, `extrapolation`).

## 1. Files read at run time
| File | Read by | What |
|---|---|---|
| `sim/policy/params/core_v3.yaml` | `levers.py` | every v3 lever |
| the approved World run (`sim/runs/world-1961-...`): `months.json`, `indicators.csv` and the World state | `export.py`, `cuts.py` | the cutover at December 1961; cached as `sim/core_v3_out/state_1961-12.pkl` |
| `sim/runs/v3-approved/YYYY-12/sim.pkl` | `cuts.py`, `tick.build(cut="v3:YYYY-12")` | the approved state of each year from 1962 |
| `sim/steer/YYYY.yaml` (main checkout) | `steer_v3.py`, `year.py` | the year's steer |
| `sim/data/manual/world_prices_1960_1980.csv` | `world_boundary.py` (V3-87) | recorded world prices (World Bank Pink Sheet) for the export channels with a series; pepper has none |
| `sim/data/manual/urban_taluk.csv` | `urban_data.py` | the taluk table (built by `tools/build_urban_taluk.py`, every estimated value flagged) |
| `collab/core-v3/gemini/hydrogen-r5/railways.csv`, `settlement_registry.csv` | `urban_data.py`, `urban_ext.py` | the rail network and the settlement registry |
| `sim/params/projects.yaml` | `works.py` | the Plan's named projects (cost, gestation, what they build) |
| `sim/params/households.yaml` | `households.py` | household class parameters shared with the World |
| `sim/params/education.yaml` (`opening`) | `education_core.py` | opening stocks of schools and teachers |
| `sim/policy/params/politics_formation.yaml` | `elections_v3.py` | ministry formation rules |
| `sim/policy/params/core_v3_world_events.yaml`, `sim/params/news_YYYY.yaml` | `news_v3.py` | world events and the year's news items |
| `sim/policy/params/politics_covert.yaml` | `news_v3.py` (line 142) | the endorsement switch (a side write into the politics kernel) |
| `sim/calendar/real/south_asian_games.csv` | `sport_core.py` | the games calendar |
| legacy params through `kerala_sim.world` kernels (prod, demography cohort, politics, legislature, land, sport talent) | the wrapping cores | parameters of the wrapped kernels (see each core page) |

## 2. Research behind the calibration (`collab/core-v3/gemini/`)
Hydrogen (Gemini deep research) answers are condensed into `HYDROGEN-*.md`, with their tables as CSV in `hydrogen-r*/`. Neon (Gemini
design) answers are in `NEON-*.md`, with the raw text in `raw/`. The prompts are `PROMPT*.md`.

| Round | File and tables | Used for |
|---|---|---|
| Kerala 1960-67 | `HYDROGEN-KERALA-1960-67.md` | the 1962-67 backtest bands (SDP, prices, rice, budget) |
| 2 | `HYDROGEN-ROUND2.md` | rationing, cost shares, trade, banking, the checks |
| 5 | `HYDROGEN-ROUND5.md`, `hydrogen-r5/` (taluks 2011, towns 1961-71, ports, railways, roads, paddy area by district, non-farm male workers) | urban, infra, the taluk geography |
| 6 | `HYDROGEN-ROUND6.md`, `hydrogen-r6/p10-p13` | the remaining domains (prompts 10-13) |
| 7 | `HYDROGEN-ROUND7.md`, `hydrogen-r7/` (rural household debt, pay commissions, wholesale prices, tapioca calendar, coconut supply response) | informal credit, payroll, crops |
| 8 | `HYDROGEN-ROUND8.md`, `hydrogen-r8/` (vital rates, the southern districts, health facilities and spending, epidemics, literacy, schools) | health, education, demography |
| 9 | `HYDROGEN-ROUND9.md`, `hydrogen-r9/` (power, roads and vehicles, ports, irrigation, migrant stocks, Gulf remittances) | infra, migration, hazards |
| 10 | `HYDROGEN-ROUND10.md`, `hydrogen-r10/` (NSDP by sector, factories, industrial output, exports, investment share, the comparator macro panel, TFP) | growth, diffusion, the comparators |
| 10 C | `HYDROGEN-ROUND10-C.md`, `hydrogen-r10c/` (Malaysia 1957-2010: growth, sector shares, investment and FDI, plans, exports, free trade zones) | the Malaysia comparator, FDI |
| 11 | `HYDROGEN-ROUND11.md`, `hydrogen-r11/` (bank offices, deposits and credit, credit-deposit ratio, currency share, small savings, co-operatives) | finance, portfolio |
| 12 | `HYDROGEN-ROUND12.md`, `hydrogen-r12/` (crime, forests, abkari, public employment, disputes, marine fisheries, export shares, FDI rivals) | the round-12 cores |
| E (pending) | `PROMPT-E-GROWTH-LABOUR.md` | labour market and investment data 1955-85, for G1-G6 |

Comparators (India, Ceylon, Malaysia, Korea, Taiwan) are guides, not targets: Malaysia is the aim, and from 2000 a tech-led catch-up
with Korea and Taiwan. `collab/core-v3/BENCHMARKS-1955-1970.md` has the bands used in backtests.

## 3. What each core's data are
Each core page (`docs/engine/cores/<core>.md`) has a "Calibration and data" section, and each lever's note names its source. To list a
core's levers with their notes: `python tools/v3_levers.py "^<prefix>\." --notes 200`.
