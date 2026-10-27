# Engine Registry

Python package `sim/kerala_sim` (Python 3.14, venv at `.venv`, deps in `requirements.txt`).
Full backtest output: `sim/backtests/REPORT.md`. Frozen parameters: `sim/params/*.yaml`.

## How to run (from `sim/`)
```
../.venv/Scripts/python backtests/run_all.py        # all backtests -> REPORT.md, refreezes params
../.venv/Scripts/python -m pytest tests -q          # unit tests
PYTHONPATH=. ../.venv/Scripts/python -m kerala_sim.calibrate   # 1757 starting state (init-1757-s1757)
```
Canon runs use `kerala_sim.runlog.Run` (run id, seed, inputs, outputs in `sim/runs/<id>/`, row in
`sim/runs/LOG.md`). Narrative enters only as shocks (`sim/shocks/*.yaml`, see `kerala_sim/shocks.py`):
`real.yaml` holds real-world shocks; alternate and policy shocks need user approval.

## Registry

| Engine | Covers | Main data sources | Backtest result | Last changed |
|---|---|---|---|---|
| `engines/demography.py` v1 | Population by division × community (Hindu/Christian/Muslim), births, deaths, conversion, migration shocks; public-health index (PHI) sets mortality-transition timing | Travancore censuses 1816–1941, Cochin 1875–1941, Malabar & South Canara 1871–1941, Imperial Gazetteer 1901 taluks & religion, Maddison India pop (1921 divide) | Fit RMSE 3.1% (≤1921). Holdout 1931/41: Travancore −2.8/+3.3%, Cochin +3.2/+10.7%, Malabar +3.9/+11.4%, S. Canara 1941 +23.6% → **FAIL at ±5%** for 20–40-yr horizons in British districts. Religion shares within ~1 pt; Malabar Muslim 1951 out-of-sample 32.6% vs 33.5% | 2026-10-07 |
| `engines/climate.py` v1.2 (epochs carried across periods, 2026-10-17) | SW monsoon anomaly Kerala & Canara; flood/drought flags; real 1901–2015, epoch block-bootstrap otherwise, famine years from drought pool | IMD subdivision rainfall 1901–2015, all-India area-weighted rainfall, famine timeline | Leave-one-epoch-out: 3/4 epochs inside 95% envelope; 1924 flood flagged → **PASS**. Finding: single-year bootstrap rejected (KS p=0.03, 0.007) — multidecadal epochs and post-1959 drying | 2026-10-07 |
| `engines/economy.py` v1 | Fiscal revenue (rho × capacity × pop × CPI); rice output/price and food-crisis mortality (assumption-based); pepper prices | Nagam Aiya, *Travancore State Manual* (1906) revenue 1807–1903; Allen–Studer S. India CPI & rice; VOC Amsterdam pepper 1650–1790 | Fiscal: real revenue/head stable at Rs 2.1 (1810 prices) 1807–1903; holdout 1903 −10.8% → **PASS (±15%)**. 1931 +50% → model invalid after ~1910 (needs v2). Agriculture/food: **untested** (no pre-1950 Kerala yield data yet) | 2026-10-07 |
| `engines/military.py` v1.3 (regular_european, 2026-10-17) | Battle/siege outcome probability, casualties; modifiers for monsoon, supply, surprise | 17 real engagements 1746–1803 (Wikipedia infoboxes) | LOO Brier 0.229 vs 0.246 (headcount) / 0.25 (coin) → **PASS, weak**. Key fitted fact: European-officered regulars ≈ 4.8× other drilled regulars. Misses Nedumkotta 1789 (predicted Tipu 74%) | 2026-10-07 |
| `engines/society.py` v1 (2026-10-17) | Literacy by division × stratum (savarna/avarna/bonded/Christian/Muslim) × sex; reform grievance and revolt hazard; caste disabilities, aspiration and agitation hazard; caste salience; Malayalam civic identity | Census literacy (Travancore 1875–1921, Ezhava 1875/91, Namboothiri 1901); caste shares 1875/81; revolt frequency in Travancore 1758–1809 and reforming states (Egypt, Ottoman, Meiji, Madagascar) | Literacy: **weak fit** (8 targets, T at its 25-yr bound); 1901 M 22.4/21.0, F 3.2/3.1; 1921 M 33.4/38.0, F 11.7/17.3 (low); Ezhava 1891 6.1/12.1 (low). Reform and caste blocks: **loose calibration only** (no event series) | 2026-10-17 |
| `engines/unrest.py` v1 (2026-10-17) | Mappila outbreaks in Malabar: Poisson at the real British-era rate × a tenure multiplier; sizes bootstrapped from real outbreaks | `data/manual/mappila_outbreaks.csv` (29 rows 1836–1919, from search summaries; incomplete); Logan's count of 22 for 1836–53 | No backtest (rates are measurements, not fits). Era rates/yr: 1.10 (1836–56, Logan's count), 0.33 (1857–96 pooled, from 1858), 0.083 (1897–1920) — later eras probably too low | 2026-10-17 |
| `engines/macro.py` v1 (2026-10-19) | Kerala GDP per head relative to India 1888–1947: schooling (θ 0.08, 5 years per literate), capital (India invests 6%), land (−0.24 × relative population growth), export terms of trade (real 1927–39 India export prices), programme TFP (0.35 pt/yr at full intensity), power | Maddison 2023 India/Ceylon/UK; India literacy (census, prior knowledge); Rao 1931–32 national income; Glasgow thesis export/import price table | `backtests/bt_macro.py`: real literacy and population paths give R 0.85–0.96 by 1931–47 (real Kerala ≈ 0.84 of India in 1960–61, prior knowledge) → **PASS, weak** | 2026-10-19 |
| `engines/firms.py` v1 (2026-10-19) | Modern capital by sector × owner (European, Kerala, state, mission, other Indian, co-operative); Kerala groups (Yule process, community weights); deposits; bank panics; state stakes reinvest pro rata | `params/firms.yaml` (assumptions); real trends: rubber from 1902, cashew from 1924, the Depression | **No backtest** (no pre-1947 Kerala company census found). Outputs are assumption-driven | 2026-10-19 |
| `engines/elections.py` v1 (2026-10-19) | Franchise → electorate by community and sex; constituencies as Dirichlet taluk mixes; bloc voting (cohesion 0.75) and party voting (period-script share matrix), lognormal seat noise (0.25; Communists 0.5) | 1905 Travancore franchise (S); 1932 Assembly structure (S) | **No backtest** (no Travancore seat-by-community series found) | 2026-10-19 |
| `politics/` v2 package (2026-10-20) | Public sentiment by seat × community × class × language (6 ideology axes, salience, approval, party ID, 10 grievance stocks); movements (support, radicalism, co-optation, repression); parties (Laver rules; splits and foundings as proposals); constituency elections on real taluks with real names (logit vote, turnout, FPTP desertion, correlated Monte Carlo errors); FPTP / PR / German MMP (2013, 2020, 2023 rules); government formation and fall hazard; politicians registry; versioned geography and redelimitation; CLI control surface. Guide: `kerala_sim/politics/README.md` | Census 2011 sub-district tables (taluk base); Wikipedia constituency articles (names → taluks); Kerala assembly results 1957–2026 (data-analytics candidate file); official Bundestag results 2013–2025; canon 1946 vote matrix (A-EL10) | `backtests/REPORT_politics.md`: B6 Bundestag seats exact 4/4 → **PASS**; B5 → **PASS**; B4 60-yr dynamics → **PASS**; B1 seat winners 75% vs uniform swing 79% → **FAIL** (bar 80%); B3 incumbent-swing direction 75%, LOO MAE 3.9 pts → **FAIL** (bar 3); B2 community splits → **WEAK** (direction only, D-PO-2). The 1946 back-fill reproduces the canon totals exactly | 2026-10-20 |
| `monthly/` W0 kit (2026-10-20) | K1 hazard (monthly draws of yearly rates with logged multipliers), K7 negotiation menus, K2 tournament (Elo → Poisson goals, leagues); monthly climate (real IMD vs 1901–46 normals, flood/drought flags); agriculture (three rice crops from their growing months' rain, forward-looking state imports, ration and open-market premium); money (CPI under the 1:1 peg, Reserve Bank note issue); festival dates computed from a low-precision ephemeris | IMD Kerala monthly rainfall; Economic Adviser wholesale index anchors 1947–48; Kerala crop calendar (prior knowledge) | Festivals: Onam 11/13, Pooram 4/5 exact against known dates. Rice and prices: **no backtest** (no 1947–48 Kerala series in hand); weak assumptions A-AG, A-MO | 2026-10-20 |
| `legislature/` v1 (2026-10-20, built by a background agent at the user's request) | Sessions and sittings; bills through every stage (select committees, amendments, guillotine, State Council, assent); divisions with whips, rebels, walkouts; question hour, adjournment and calling-attention motions, privilege, resolutions, no-confidence; the budget (demands, cut motions, Appropriation and Finance Acts); ordinances; a constitution-making module (the call, the body's form, committees, contested questions, adoption) producing proposals. Guide: `kerala_sim/legislature/README.md`, research `RESEARCH.md` | Kerala Niyamasabha 1957–2021 (sittings, Acts, ordinances, no-confidence motions); Travancore and Cochin 1948–49; India's Constituent Assembly; Burma, Pakistan, Ceylon, Sri Lanka 1970 (`data/manual/legislature_*.csv`) | `backtests/REPORT_legislature.md`: 10/10 **PASS, in-sample** (sittings 68 vs 50–72; Acts 33 vs 35; money Acts 3.7 vs 3–9; ordinances 6.4 vs 6.9; no-confidence 0.35 a year narrow house; sessions 3.1; constitution durations by form). Rates were set with the same series in view | 2026-10-20 |
| fiscal v2 (in `periods/y1888_1947.py`, 2026-10-19) | Land revenue fixed in money after the settlement; customs/excise/stamps ∝ nominal output^1.15 (5-yr price base); income tax 1921, sales tax 1939; state-enterprise returns; debt and reserve rules | Travancore revenue 1903 Rs 102 lakh, 1931 ~Rs 250 lakh, 1949 ~Rs 950 lakh (per head Rs 3.5, 4.9, ~13) | Kerala per head Rs 3.8 (1903), Rs 5.8 (1931), Rs 12 (1947): within the real band, weak | 2026-10-19 |
| `calibrate.py` | 1757 starting conditions | all of the above | Travancore 1.03M (0.73–1.23), Cochin 0.25M, Malabar 1.02M, Canara(S) 0.26M; revenue ~Rs 23 lakh | 2026-10-07 |
| `econ/` E0-E1 (2026-10-21) | Economic engine: 13-sector annual model, structuralist closure (tradables supply-set, non-tradables demand-set), catch-up TFP, fiscal with budget document, external accounts and the peg, labour (educated queue), households (poverty, Gini), firms v2, pre-Gulf migration, feeds; real mode (1960-61 base) and sovereign mode (approved 1948 benchmark); SAM-lite and stock-flow checked every year | `sim/data/processed/econ_inputs.csv` (digest), `params/econ_*.yaml` | Real mode 1960-90: 16 of 24 counted pass after the E1-8 review (BT1 3/3, BT3 3/3, BT6 own tax 4/4, BT2 4/6, BT6 debt 0/2, BT9 2/6); nominal GDP 36% low and annual CPI too volatile (extras fail); see `econ/REPORT_econ.md`; `sim-validator` review run, price basis open | 2026-10-21 |

## Phase B plumbing: the event bus, the v2 switch and twins (T-0050)

**The bus.** A result may carry `bus` items, typed events made with `world.events.make_event` (a kind from
`params/events.yaml`, with its size keys; a value may be `None` when the source does not know it). The runner checks
each item and dispatches it as it dispatches events (D3 4.3): to the `handles` of later-phase engines the same month,
and to earlier-or-same-phase engines the next month from `world.queue`. The bus is logged in the month record under
`"bus"` (the key exists only when a month has items) and never enters `events`, so the month pages and parity are
unchanged. `bridge.hazard_bus` makes the bus items of the hazard outcomes from `params/event_map.yaml`; the hazards
engine emits them in `step`, and in `load_canon` it feeds the canon's own fired hazards to the bus in import months
(the canon event feed, D7 3.2). Mapping judgements: A-T0050-1 to A-T0050-4 (`params/event_map.yaml`). The crown's
hazard has no kind and stays unmapped.

**The v2 switch.** `params/engine_versions.yaml` holds `{engine: {v2_from: "YYYY-MM"}}`; it is empty until an engine's
v2 path is approved. `World.v2(key, label)` is true from that month on. `World.conditioned(key, year)` is true for
the years of a mode rule that carries `condition: true` (`world_modes.yaml`, D7 section 3); `resolve` is unchanged.

**Shadow twins and the handover (D11 R2).** A twin is an engine with key `<key>_v2`, in shadow mode for 1949-1951
(its rule has `condition: true`) and off from 1952, with a native row for the main engine from 1952 above the
`1950-` `"*"` row. At the main engine's first v2 month the runner calls `main.handover_from_twin(world, twin)` once,
before the main engine's step. The default copies `twin.export_state()` into `main.import_v2_state(state)`. The
handover is recorded in `World.save` (`v2_handed_over`), so a saved World resumes without a second handover.

## The ledger's legs, stock owners and I-5/I-6 (T-0052)

**Legs.** Engines post the current flow only. `Ledger.apply` adds the financial legs from `params/ledger_legs.yaml` (the
engine installs the rules with `Ledger.set_legs`; a Ledger built without them applies posts as given). Each leg is tagged
`"leg_of": <the post's kind>` and kept in the month's posts record (`Ledger._posts_by_label`; `ledger.month["legs"]` has the
Rs lakh by kind). Households, firms and enterprises hold deposits at the banks, the government holds its treasury balance at
the RBK (gov `treasury` / rbk `gov_treasury`), the rest of the world is paid in the RBK's foreign exchange (rbk reserves),
and the banks settle with the RBK in their reserve balance (bank `at_rbk` / rbk `bank_balances`). Rule types: `pay`, `legs`
(explicit), `own` (the engine posts its own legs: development's `dev_deposit:*` family), `leg` (the post is itself a leg),
`open` (the counterpart is an unposted current flow: `currency`, money's `repay`). A post whose kind has no rule is
**MISSING-LEG**: listed in `ledger.month["missing_legs"]`, never guessed. Balances declared in `overdraft_ok` may run below
zero and are shown in `ledger.month["overdrafts"]`; any other negative balance stays in `negative_stocks`.

**Owners.** `params/stock_owners.yaml`: one owner engine per stock (RBK notes and reserves: money; domestic debt: econ; external
debt and the Fund's accounts: development; the stabilisation fund: commodities; the rice stock: agriculture). The ledger's
difference from an owner is `ledger.month["owner_conflicts"]["owner_drift"]`; another engine's own figure (econ's Rs 20.62
crore at 1951) is `["others"]`. Nothing is corrected. **The ledger's reserves fall with the rice imports** (the import leg),
because the exports and remittances that refill them are not posted yet: the drift against money's Rs 49.0 crore is the
measure of that gap (T-0056 closes it).

**I-5 and I-6.** `check_totals(world, label, ledger, strict, known)` in `world/ledger.py`, called in the ledger engine's close
step, writes `ledger.month["i5"]`, `["i6"]` and `["totals_failures"]`. In 1947-51 it is report-only; from `STRICT_FROM`
(1952-01, or `World.v2("ledger", label)`) a failure not listed under `known_conflicts` in `stock_owners.yaml` raises
InvariantError. It reads the demography and econ_m values with `audit_read` (real state first, then the shadow store): the
result goes into `ledger.month` only, never into an indicator, event or draw.

## econ_m native from 1952 (T-0051)

**Plan order.** `econ_plan` (decide phase, cadence January, mode `off` to 1951 and native from 1952; `params/engine_versions.yaml`
`v2_from: 1952-01` for `econ`, `econ_m`, `econ_plan`) makes the year's plan by `EconAnnual.make_plan(lag=True)`, reading only last
month's `effects.ledger` and `development.ledger`, so econ_m (market phase) posts January. From the v2 month `EconAnnual.step`
makes no plan. `Model.plan()` raises `PlanError` if the previous planned year was not closed. `realised` (kept in the closed
year's `meta`) sums only the months that were posted.

**Plan on load.** `econ.plan` is not plain, so `World.save` drops it. A World loaded inside a year re-plans it: `EconAnnual.plan_view(world, y,
replan=True)` rebuilds the model from the start (deterministic) and keeps the re-made plan on the engine (`EconAnnual.replanned`),
not in `World.state`, so a replay World's saved and compared state is unchanged. In shadow years econ_m is therefore active in
every month of a reload (not only from February of the next year). The re-made plan equals January's (tested). From 1952 a
re-plan reuses the saved `econ.labour` record, so it is the January plan.

**By sector (F4).** `monthly.sector_month`: wages are beta x value by sector and month; each tax head follows its own base in
`econ_fiscal.yaml` (the year's head x the month's base over the year's base); government purchases, public wages and transfers follow
`econ_monthly.yaml` `budget_release` (A-EM3); exports are the export share x the sector's value; remittances and the non-rice
imports (the year's M less the month's rice import post) are spread flat. Posts: `wage:private` and `export` carry `"sector"`;
`transfer:remittance` (row to hh), `export` (row to firm) and `import` (firm to row) are new and get their legs from
`ledger_legs.yaml`. With flat inputs the twelve months add up to `annual_flows` to 1e-9.

**Input registry.** `econ_monthly.yaml` `inputs:` (channels) and `params/impacts/econ_m.yaml` (events), both read at init; the engine's
`reads` and `handles` come from them. Channel input: `{name, multiplier: power|labour_days|damage|demand, channel: <World path>, lag: 0|1,
sectors: [...]|all, form: <FORMS in monthly.py>, params, assumption}`. Event input, keyed by event kind: `{multiplier, sectors_from: <event
field>, form: <EVENT_FORMS>, params, assumption}` plus the file's `sector_map` from the labels hazards give to econ sectors. Handlers
accumulate the multiplier and the next step uses it. `econ_m.inputs_applied` records each input's factor by sector; `econ_m.sector_month`
records the month by sector (value, wage, exports, export duty, surplus, utilisation). The shipped event input is the hazards'
`strike` (from the T-0050 bridge): it cuts `labour_days` of the sector the label maps to.

**Export duty (F6).** The windfall duty of the month before (`commodities.month` duty by commodity) is deducted, by the sector the
commodity belongs to, from that sector's `surplus_lakh` in `econ_m.sector_month`.

**Labour from demography (H03).** From 1952 econ's population, working-age share and literacy come from the World's demography
(`EconAnnual._labour_from_demography`, the record is `econ.labour`); demography is native from 1952-01 (D7 section 5).

## health v1 (T-0054)

Engine `health` (`world/engines/health.py`, kit `world/kits/disease.py`, `params/health.yaml`, programmes in `policy/params/health.yaml`),
phase `physical`, before demography. Mode: off 1947-48, shadow with `condition: true` 1949-51, native from 1952-01.

**Writes.** `health.mort_mult` (4 divisions x 101 ages: malaria x other causes x epidemic excess), `health.cases`, `health.deaths`,
`health.malaria` (prevalence by division), `health.transmission` (last month's rain ratio and the cholera beta), `health.offsets`,
`health.clashes`, `health.new_outbreaks` (read by politics next month). Reads last month's `climate.month` (C04, lag 1),
`~development.health` (the CDR cut) and `population.groups`; the age tables come from demography's cohort array when it has one.

**Diseases (A-HE-1).** An import starts a focus of `focus_pop` people in a division; the SEIR kit runs it (cholera, smallpox) until it
ends. Beta = R0 x gamma x season x (rain ratio)^0.5 x (1 - sanitation effect) x the conditioning multiplier; smallpox susceptibles fall with
vaccination coverage. Imports are Poisson draws on the engine's stream (the hazards catalogue's rate and its division and disease mix as the
analogue, A-HE-4). `epidemic_outbreak` is emitted when a focus's weekly incidence passes `outbreak_week_cases`, `epidemic_end` when it falls
below `end_week_cases`. The hazards catalogue's `epidemic` stops at 1951-12 (`native_until`; its one uniform per month is still drawn, so no
other hazard's draw moves).

**Malaria (A-HE-2).** r = prevalence as a multiple of the unsprayed endemic level moves towards (rain)^0.3 x (1 - eff_spray x coverage) with a
relaxation time of 6 months; deaths follow r, by age band, over the share of each division's people living where it is endemic.

**Other causes (A-HE-3).** (1 - development's CDR cut / the base CDR) x (capacity / opening capacity)^-0.15 replaces the CDR cut the legacy
population engine takes; demography never applied that cut, so nothing is double counted.

**Into demography (A-HE-5).** `demography_v2.yaml` `mort_inputs:` multiplies the base mortality by `health.mort_mult` from 1952-01; before that the
input is ignored, so the 1949-51 conditioning is as it was.

**Conditioning (1949-51).** Each canon `epidemic_outbreak` gets a beta multiplier (bounds in `conditioning.yaml`) so its focus ends with the canon
deaths: `A-CC-health-<year>`; an outbreak out of reach is a clash record, used, never clipped. No epidemic fired in the approved 1949-51 months.

**Saving.** `World.save` writes every numpy array in state, shadow and the lag store to `arrays.npz` (`world.json` stays small), and the lag store.
An old save without the lag store loads. Politics saves the last contest's candidates (`cand_comm`).

## Planned (build when the story reaches them)
**From 1947 the full plan is `sim/ENGINES-ROADMAP.md`:** 36 engines with cadence, data anchors, backtests and
need-by dates, plus shared kits (hazard, tournament, founding, diffusion, cohort, project, negotiation, people).
The monthly procedure and the engine contract are in `sim/MONTHLY.md`. The calendar of what is due each month is
`sim/calendar/`, read by `kerala_sim/calendar.py`. The rows below are the pre-1947 plan.

| Engine | Needed by | Notes |
|---|---|---|
| Agrarian unrest (butterfly P-3) | ~1800 (Malabar settlement) | rent burden × price × harvest → outbreak hazard; calibrate on real Mappila outbreaks 1836–1921 under British tenure, then run under Kerala tenure |
| PHI from spending | ~1800 | map health/education spend per head to PHI; calibrate on real Travancore vs Madras spending |
| Migration | ~1830 (plantations), 1900+ (Ceylon/Malaya/Bombay) | fixes the British-district holdout failure |
| Trade & pepper 1790–1947 | 1790 | data gap D-2: 19th-century pepper/coffee/coir price series |
| Fiscal v3 | 1947 | sovereign currency, central bank, customs autonomy |
| Migration engine | 1947 | emigration is a logged rate (A-AE10), not a model; the Gulf era needs one |

## Assumption register
| Id | Assumption | Where |
|---|---|---|
| A-D1 | CBR 40‰ constant until fertility decline (post-1950) | demography |
| A-D2 | No net migration between divisions unless a shock says so | demography |
| A-D3 | Religion differentials constant, fitted on Travancore 1881–1921 | demography |
| A-D4 | 1816–1857 counts are undercounts (implied coverage ~55–65%); lower bounds only | demography, calibrate |
| A-D5 | Cochin 1881 composition = 1901 shares; South Canara = 1951 shares | demography backtest |
| A-D6 | Christian differential starts with the 1813 Charter Act | demography |
| A-F1 | Real revenue per head constant (Rs 2.1, 1810 prices) unless a reform shock changes it | economy |
| A-F2 | Annexed divisions start at 50% administrative capacity, half-life 8 years | economy |
| A-E1–3 | Rice output elasticities, price response, food-crisis mortality (untested) | economy |
| A-M1–4 | Monsoon attacker ×0.6, poor supply ×0.75, surprise ×1.3, casualty ranges | military |
| A-F4 | Total revenue scaled by min(1, rice output index) in bad harvest years (ad hoc) | y1758_1767 |
| A-P1 | Zamorin 1763 force: 9,000–16,000 irregular; Travancore field force 4,000–6,000 drilled + 9,000–16,000 irregular | y1758_1767 |
| A-P2 | Hyder 1766: 4,000–10,000 drilled + 8,000–25,000 irregular (low end = the one reported figure, 12,000); European-led 50% | y1758_1767 |
| A-P3 | Cochin pledge 50% of revenue 1758–63; standing garrison 2,000 drilled + 3,000 irregular; Rs 1.26 lakh/yr | y1758_1767 |
| A-P4 | P(Travancore drilled core counts as European-led) = 0.5 in 1763 and 1766 (both canon draws: not European-led). From 1768 held False (carried forward; user to review) | y1758_1767, y1768_1777 |
| A-P5 | Defenders' dead split Travancore:Cochin 80:20 (1763), 50:50 (1766); Zamorin's dead come off Malabar | y1758_1767 |
| A-P6 | 0.5% of Malabar population dead or fled in the 1766 conquest (unsourced) | y1758_1767 |
| A-P7 | Cochin war-damage capacity 0.7/0.8/0.9 in 1758–60 | y1758_1767 |
| A-P8 | Tribute to Hyder Rs 2 lakh a year, 1766–67, paid only if the line falls (weak source) | y1758_1767 |
| A-F3 | Campaign and garrison cost Rs 3.0 per drilled and Rs 1.5 per irregular man-month (unsourced) | y1757, y1758_1767, y1768_1777 |
| A-F3b | From 1768, costs are indexed to the Allen–Studer CPI like revenue (before 1768 they were nominal) | y1768_1777 |
| A-F5 | Pepper income is inside ρ (fitted on total revenue including monopolies); price deviations from average are not modelled | economy |
| A-M5 | 3% campaign attrition between stages | military |
| A-M6 | (v1.2) Loser casualties ≤ 0.5 × winner headcount; used from 1768 | military |
| A-Q1 | Tribute: paid 1768–69, withheld 1770–75 (Hyder at war with the Marathas, then reconquering Malabar); 1776 demand for arrears | y1768_1777 |
| A-Q2 | Sardar Khan 1776: 9,000–11,000 (real ~10,000), 30–60% drilled; Mysore European-led 50%; monsoon modifier 0.6–1.0 | y1768_1777 |
| A-Q3 | Thrissur outpost 800–1,800 drilled + 2,000–4,000 irregular; line 4,500–7,000 + 10,000–20,000; Travancore not European-led (A-P4 carried) | y1768_1777 |
| A-Q4 | Malabar refugees 1773–74: 10,000–30,000 (40/60 split by year), 70% to Travancore, 30% to Cochin; A-Q4b mix 95% Hindu, 3% Muslim, 2% Christian | y1768_1777 |
| A-Q5 | Nedumkotta rebuild and Thrissur works Rs 30,000–60,000 a year 1768–75 (drawn once, seed 1775) | y1768_1777 |
| A-R1 | 1778–87 war stance policies: ally / ally-retake / neutral (canon: ally) | y1778_1787 |
| A-R2 | Contingent with Fullarton: 1,000–2,000 drilled and 1,000–2,000 irregular, 5 months 1783 and 1 month 1784, losses 2–6% | y1778_1787 |
| A-R3 | 1782 retake option: Travancore 3,000–5,000 drilled and 6,000–12,000 irregular against Chettuva (300–1,000 and 1,000–3,000, fortified) and the Cranganore lands (500–1,500 and 2,000–5,000); P(Mysore garrison European-led) 0.2 | y1778_1787 |
| A-R4 | Malabar war losses 1780–82: 0.3–1.0% of the population | y1778_1787 |
| A-R5 | Canara 1783 war losses 0.2–0.5%; 1784 deportation removes 70–90% of modelled Canara Christians at the start of the year; a third die on the march | y1778_1787 |
| A-R6 | Escapees 500–3,000 by sea: 50% Malabar (Tellicherry), 30% Cochin, 20% Travancore | y1778_1787 |
| A-R7 | Northern mobilisation 1780–84: 1,000–2,000 drilled and 2,000–4,000 irregular above the garrison | y1778_1787 |
| A-F6 | From 1778, revenue and costs follow a 5-year trailing mean CPI (`cpi_window=5`) | economy, y1778_1787 |
| A-S1 | Hindu strata shares by division (Travancore 31.5/52/16.5 savarna/avarna/bonded; Cochin 30/52/18; Malabar 27/58/15; Canara 35/45/20) from the 1875/81 censuses (Canara rough) | society, periodkit |
| A-S2–S3 | Literacy turnover T and traditional schooling rates, fitted (params/society.yaml); T bounded at ≥25 yr; savarna women's traditional literacy ≥0.5% | society |
| A-S4–S5 | Take-up of state (w) and mission (m) school places by stratum | society |
| A-S7–S8 | A vernacular school place costs Rs 4 a year (1810 prices); school-age share 14% | society |
| A-S9 | Grievance decay 0.30, h0 0.005, k 1.2, acute term 0.4 × this year's new blow (revised 2026-10-17 after first runs: a slow-build-only model could not give the real 1799 march or 1804 mutiny; see decisions.md) | society |
| A-S11 | Legitimacy multiplier: revered long reign 0.7; young king under factions 1.3; regency backed by the Resident 1.0 | period scripts |
| A-S12–S14b | Caste aspiration weights (literacy 1.5, converts 2.0, econ 1.0), c0 0.35, gamma 1.5, tension threshold 0.12 | society |
| A-S15 | Identity growth r 0.08 × print reach | society |
| A-S16 | Disability weights (slavery .20, slave trade .05, dress .10, roads .12, temples .13, schools .12, offices .10, caste taxes .08, forced labour .10) | society |
| A-S17 | The real schooling path used for calibration (state/mission places, girls' access, caste openness by year) | bt_society |
| A-S18 | Lower-caste economic mobility index (avarna 0.1 from 1788, 0.12 from 1808) | period scripts |
| A-T1–T13 | 1788–97: Tipu's assaults, Company battalions out of the fight, devastation, refugees/conversions, field force, subsidy, Malabar settlement and programme options, Pazhassi, Huzur school, Periyar, Sakthan Thampuran (details in timeline/1788.md–1797.md and the script) | y1788_1797 |
| A-U1–U11 | 1798–1807: political lines, grievance schedule, young-king legitimacy, event forces, Pazhassi war model, Fourth Mysore War contingent, Canara capacity, captives' return, subsidy 20–30% of revenue, ordinary costs 70–78%, LMS presence | y1798_1807 |
| A-V1–V14 | 1808–17: Velu Thampi revolt probability, joiners, forces and who defends, reform grievances with standing hurt, rescript options, missions, PHI slope from vaccination, Company always prevails, reform costs, fates, war revenue loss, killed share, disturbance rule, Nair battalion saving (details in timeline/1808.md and the script) | y1808_1817 |
| A-W1–W10 | 1818–27: cholera (weighted to the ports), rescript budget, girls' access, missions, print reach, slaves' protection regulation, Malabar resurvey and roads, extra opposition grievances, Pazhassi mortality, Channar anchors (details in timeline/1818.md and the script) | y1818_1827 |
| A-AD1–AD9 | 1888–97: the Udyoga programme, settlement and excise, blows, plague service, legitimacy, elites agitate rather than rise from 1900 (details in timeline/1888.md) | y1888_1947 |
| A-AE1–AE11 | 1898–1907: railways, Japan mission, factory sale, blows, plague, Kannada gazette, emigration (weak), harvest deaths ×0.3 from 1902 (details in timeline/1898.md) | y1888_1947 |
| A-AF1–AF9 | 1908–17: press regulation, Congress founding hazard, monazite and its 1915 obstruction draw, co-operatives, dispensaries, labour grievance and strike hazard, war markets, power houses (details in timeline/1908.md) | y1888_1947 |
| A-AG1–AG8 | 1918–27: 1920 franchise, Khilafat rising probability, Cochin harbour, temple entry blows, income tax, party foundings, Pallivasal I, Regency legitimacy (details in timeline/1918.md) | y1888_1947 |
| A-AH1–AH8 | 1928–37: salt, KIRI and its ventures, blows, intensity, 1932 franchise, Pallivasal II, coir board and state transport, legitimacy (details in timeline/1928.md) | y1888_1947 |
| A-AI1–AI9 | 1938–47: dyarchy (narrative), war contribution, blows, food-crisis mortality, sales tax, coir nationalisation and price, war markets, the PM draw (details in timeline/1938.md) | y1888_1947 |
| A-MA1–MA8, A-FI1–FI7, A-FV1–FV8, A-EL1–EL10 | New engines' assumptions (see each engine's docstring and timeline/1888.md) | macro, firms, y1888_1947, elections |
| A-AC1–AC10, A-AC3b, A-Y9b | 1878–87: temple roads, caste taxes, railway south (loan; pessimistic gain), municipal elections, Periyar rent, education, missions, print, mobility, vaccination (PHI capped at 1.0); deficits beyond the reserve must be financed (details in timeline/1878.md) | y1878_1887, periodkit |
| A-AB1–AB11, A-AB4b–d, A-AB5b–c | 1868–77: public service, oozhiyam, council, famine relief (shares, held prices, remission), cession, railway gain revised, schools, missions, print, mobility, officials' obstruction (details in timeline/1868.md) | y1868_1877, periodkit |
| A-AA1–AA10, A-AA3b, A-AA5b | 1858–67: dress and roads, land (Pattom, tenancy), Madhava Rao step and salary cost, Kerala railway, schools and taluk English schools, missions, print, mobility, vaccination; unrest era pooling 1857–96 (details in timeline/1858.md) | y1858_1867, engines/unrest |
| A-Z1–Z10, A-Z1b, A-Z3b, A-Y10 | 1848–57: emancipation (and compensation), university, Mappila policy (and the Fazl cost), schools, missions, print, mobility, English-school bookkeeping, 1857 contingent; reserve-pays-first bug fix (details in timeline/1848.md) | y1848_1857 |
| A-Y1–Y9, A-Z9 | 1838–47: Vaikundar, free birth, schools, Mappila tenure multiplier and bootstrap rules (A-Y4b–d), missions, print, mobility, the Resident, reserve cap on 5-year mean revenue; fading standing hurt from 1838 (details in timeline/1838.md) | y1838_1847, periodkit |
| A-X1–X11 | 1828–37: programme options, dress settlement, Canara relief, Amara Sullia, Mappila hazard, missions, print, hospital PHI, slave-children schools, reserve rule, option switches (details in timeline/1828.md and the script). A-W9b: age-specific mortality for Pazhassi | y1828_1837 |
| A-PO-E1–E9 | Politics electorate: adult share 0.52; savarna/avarna split by division (society A-S1); tenancy among cultivators in 1947 (Travancore 0.35, Cochin 0.45, Malabar 0.70, Canara 0.55); labourer, middle-class and business shares; community × class affinity seed for IPF; urban share relative to 2011 by year; Dirichlet seat-mix concentration 60 | politics/params.py |
| A-PO-G1 | Within-division geography is 2011's (Census sub-districts), rescaled to simulated division totals each year; hill-country mixes before the 1920s–70s migrations are approximate | politics/geography.py |
| A-PO-G2–G4 | Sub-district → division map; Malayalam vs other-language taluks; Shenkottai SC share filled from neighbouring districts | data/build_politics_data.py |
| A-PO-G5 | Assembly term read from `state/registries/offices.yaml` (5 years, still proposed there) | politics/params.py |
| A-PO-G1h, G6, G7 | Government fall hazard (h0 0.03, margin 2.0, range 1.5, approval 2.0, unrest 3.0, minority +1); by-election rate; legitimacy multiplier 1 + 0.4 (approval − 0.5) − 0.5 unrest, clipped 0.7–1.3 | politics/params.py, world.py |
| A-PO-I1–I6 | Ideology priors by community, class offsets, literacy effect, within-cell spread, baseline salience, minority-language identity offset | politics/params.py, world.py |
| A-PO-V1–V9 | Vote betas (distance 3.0, party ID 1.2, ties 1.0, incumbency 1.6, leader 0.5, organisation 0.35, movements 1.2, candidate community 0.25, language 1.2); **fitted 2011–26**: σ_seat 0.238, σ_div 0.075, σ_nat 0.122, ρ_seat 0.222; σ_comm 0.10 (assumed); turnout logistic; FPTP desertion θ 0.45 below 12%; MMP list signal 0.12 (only with a declared partner; engine splitting ≥5% vs Germany's ≥9–11% lower bound); independents' utility; sitting-member bonus 0.15; fitted party valence | politics/params.py, election.py |
| A-PO-S1–S12 | Approval persistence 0.75; economic-voting weights; **cost of ruling 0.0189/yr (fitted 1991–2026)**; grievance decay 0.25; party-ID tally 0.25 and dealignment; opinion-dynamics rates (HK ε 0.45); cohort replacement; noise; grievance push; media reach by year; social-media polarisation | politics/params.py |
| A-PO-M1–M6 | Movement emergence hazard, Bass p/q, decay, co-optation, radicalism-target weights, opinion pull, unrest threshold, issue templates | politics/params.py, movements.py |
| A-PO-P1–P5 | Initial 1946 party positions (from canon descriptions), yearly move cap 0.06, anchor weight 0.5, split and founding hazards, 1946 organisation by division | politics/backfill.py, params.py |
| A-PO-C1–C3 | Politicians: Gompertz death, retirement after 65, women's share of candidates by year; real people (no birth year) are left to canon | politics/candidates.py |
| A-PO-B1–B8 | 1946 back-fill: KSC leaders' home seats (T. M. Varghese's not researched); votes raked per party to the canon totals; narrowest seats flipped when no draw matches (each flip logged in the run); division vote spread fitted (abs α_div ≤ 0.5); League seats confined to Malabar; intercepts refitted after the 1946 party-ID update; grievances start at the defaults' steady state; Aggregator parties start at their rule's equilibrium | politics/backfill.py |
| A-PO-PL | Policy effects (`params/politics_policies.yaml`) | politics |
| A-K1 | 1948 kickoff: modernisation intensity held at its realised 1947 value (0.704) until planning is decided | periods/y1947_1948.py |
| A-K2 | Export terms of trade neutral (1.0) in 1948 until the trade engine (W1) | periods/y1947_1948.py |
| A-K3 | India's 1948 wholesale index: real anchors (Jan 1947 290.5, Nov 302, Dec 314.2, Jul 1948 390.1); linear between; eases to 376 by Dec 1948 (assumption); 1948/1947 annual ratio 1.21 → `india_wpi_1914_1947.csv` 1948 = 356 (quality I) | data/manual, y1947_1948.py |
| A-K4 | Kerala consumer prices move 0.8 × India's wholesale index (rationing and own procurement) | y1947_1948.py (money engine replaces it) |
| A-K5 | 1948 food shock for politics = 0.35 (Mundakan share of the rice year) × the Oct–Dec 1947 rain shortfall against 1901–46 (real IMD: 49% of normal) = 0.18 | y1947_1948.py (agriculture engine replaces it) |
| A-K6 | Government approval +5 points in the year of sovereignty (weak) | y1947_1948.py |
| A-K7 | Organised share of modern workers 0.35 in 1947–48 | y1947_1948.py |
| A-K8 | New sovereign costs Rs 20 lakh a year (four missions, dues, Reserve Bank start-up); weak, no Ceylon figure in hand | y1947_1948.py |
| A-K9 | Defence options at 0.5 / 1 / 2% of GDP; Rs 3,900 a regular a year (India about Rs 157 crore in 1948–49 for about 0.4 M men, weak); a reservist costs 0.1 of a regular | y1947_1948.py |
| A-K10 | The Communist Party of Kerala's 1948 line drawn: parliamentary 0.35, mass agitation 0.40, insurrection 0.25 (analogues: CPI, Burma, Malaya, Indonesia took up arms; Ceylon and Japan did not) | y1947_1948.py |
| A-K11 | Memberships (K7 v0): P(success by the date if applied) = base rate among comparable new states 1945–49 × logged modifiers (`MEMBERSHIPS` in the script) | y1947_1948.py |
| A-L1 | 1949: India's wholesale index about 378 to August, 380 in August, 391 in December after the devaluation (month run anchors; research/real/1949.md [W]; the RBI monthly series not found online; weak) | periods/y1949.py, y1949_canon.py |
| A-L2 | Organised share of modern workers 0.37 in 1949 (+2 points after the 1948 wage campaigns) | y1949.py |
| A-L3 | The CPK's 1949 line drawn: agitation 0.55, insurrection 0.20, parliamentary 0.25 (the Ranadive line held to mid-1950; real Kerala clashes at Sooranad Dec 1949, Edappally Feb 1950) | y1949.py |
| A-L4 | September 1949 devaluation 30.5%: following India keeps the 1:1 peg; 15–25% of customs, excise and stamps are duties on dollar-market exports, earning 1/0.695 times the rupees for 10.5 months of ME 1125 (weak) | y1949.py |
| A-L5 | A resident mission costs about Rs 3 lakh a year (A-K8 scale) | y1949.py |
| A-L6 | Malaria control on Ceylon's model: Rs 15 lakh a year; death rate 1.0–1.5 per 1,000 lower by 1951 (weak) | y1949.py |
| A-L7 | ME 1125 school spending +5% for enrolment beyond prices (weak) | y1949.py |
| A-L8 | Constituent Assembly cost Rs 6 lakh a year (weak) | y1949.py |
| A-L9 | K7 v0 odds for 1949 (Commonwealth after the London Declaration, WHO, IMF, GATT Annecy, FIFA 1950, India's objection to a Karachi mission): base × logged modifiers (`K7_1949` in the script) | y1949.py |
| A-L10 | The devaluation's news costs the government 0.5 points of approval in September (weak) | y1949_canon.py |
| A-L11 | Hajj pilgrims from Kerala in 1949: lognormal median 700 (90th 1,800); returns from Malaya 1,500 (5,000), Burma 800 (3,000), Ceylon 1,500 (6,000), Pakistan 150 (600) (weak) | y1949_canon.py |
| A-L12 | Politics events: the Pope's decree (July, religion +0.04 among Christians), China's revolution (October, land and wages +0.03 among workers and tenants), Ayodhya (December, religion +0.08 among Muslims) (judgements) | y1949_canon.py |
| A-L13 | 1949 hazard multipliers: CPK line ×1.8 until its switch, ×0.9 after (firing ×0.8, land clash ×0.7); Ayodhya ×1.5 on communal hazards in December; the JVP report ×0.7 on Tamil and Kannada agitations from April, the DMK ×1.3 on Tamil agitation from October | y1949_canon.py |
| A-L14 | Politics growth input 1949 = E1's real growth per head (−0.7%: output +1.7%, population +2.4%) | y1949_canon.py |
| A-L15 | The 1949 K7 menus (CPK switch month, India's visa answer, Pakistan's reply and trade arrangement, Burma deliveries, Siam, Holy See, Ceylon, Commonwealth and IMF months, Mahé, Point Four, the powers on monazite): weights in `k7_1949` (judgements, weak) | y1949_canon.py |
| A-LG-C1–C6 | Legislature calendar: mean sittings spring 18, budget 30, winter 18, special 3 (gamma-Poisson, shape 12; +25% per unit of major-bill excess); 5-hour sittings, first hour questions; special-sitting hazard 0.02 a month + 0.08 per urgent bill; weekdays, 6% skipped; the Maharaja's address opens each year's first session (3 days on thanks) | legislature/ |
| A-LG-B1–B9 | Bills: routine Acts per session Poisson 8/4/8; supplementary appropriation p 0.8; floor time per stage; select-committee logit in controversy, length, urgency; amendments negative binomial (adoption: ministers 0.92, committee 0.80, government side 0.10, opposition 0.03; 1% dilution each, cap 30%); withdrawal below 50% expected support; private members' days every 10th sitting; guillotine p 0.5 (+0.4 with obstruction; certain when canon fixes the session) | legislature/ |
| A-LG-V1–V7 | Votes: spatial party lines (abstain band 0.02; opposition reflex 0.03, ×3 on supply); attendance 0.80/0.95; divisions demanded 0.75 major, 0.25 ordinary, 0.08 amendments; rebel p = 0.20 × logistic((d − 0.12)/0.03), 40% cross the floor; member = 0.65 party + 0.35 seat-and-community mean; issue-to-axis weights; status quo at the electorate's mean | legislature/ |
| A-LG-Q1, N1–N10 | Questions (40 notices a sitting in 1947 rising to 377 in 2021; 35% starred; 9 oral a sitting); adjournment notices 0.3 × (1 + 4 unrest + 2 top grievance) × line, admitted 0.005; calling attention 0.6 a sitting; walkouts 0.12 after a refusal, 0.25 × controversy (×2.2 under the agitation line); no-confidence hazard 0.138 e^(−4 margin)(1 + 4 approval shortfall)(1 + 3 unrest), leave needs 10% of the house; disorder 0.012 (1 + 3 controversy) × line; privilege 0.25 a session; private resolutions adopted 0.08; 3–12 amendments to the address | legislature/ |
| A-LG-M1–M8 | Budget: 3 days of general discussion; 30 demands; 12 days on demands, 2 a day, the rest guillotined; cut motions 0.25 per opposition member per demand (60/20/20 token/economy/policy, 30% withdrawn, 40% pressed: probably high); supplementary demands Poisson 6; Finance Bill 2 days; vote on account if the budget would pass after 1 Chingam (17 August) | legislature/ |
| A-LG-O1–O3, K1–K4 | Ordinances 1 a month between sessions, urgent bills 0.5 × urgency a month, lapse 6 weeks after reassembly; assent never refused for ordinary bills, 3% return of bills cutting the Crown's powers (a proposal), 3–21 days (≤ 5 for money); State Council mixed (22 elected by local bodies, 15 Crown nominees on advice; 6-month delay; money bills 14 days) — **open for the user**; Council takes a bill 2–6 sittings after passage, amends contested bills p 0.3 × controversy, half accepted | legislature/ |
| A-LG-X1–X11 | Constitution module: mover weights; form utilities (government 0.65, opposition 0.20, Crown 0.15; softmax 0.8); an elected body through the politics election machinery; 9 committees; duration lognormal median 18 months (σ 0.6) × form × (1 + 0.12 per hard question); sittings 4.6 or 2.4 a month; amendments 6.45 tabled per member per 100 articles, 32.4% moved (fitted to India), 15% adopted; stall 0.04 a year × (1 + hard questions); Condorcet voting among whipped blocs; two-thirds adoption; commencement 1–4 months | legislature/ |
| A-LG-D1 | Canon run agenda (`periods/y1947_1948_leg.py`): the demo's policy shifts and attributes (judgements); Defence Force and Atomic Minerals due spring 1948, minimum wages by the budget session; the CPK parliamentary to Feb 1948, agitation from Mar 1948; monthly approval and unrest from the month run | periods/y1947_1948_leg.py |
| A-MG1 | Returns in 1948 (lognormal draws): Malaya median 3,000 (90th 10,000), Burma 1,500 (5,000), Ceylon 2,000 (8,000); weak | y1947_1948_canon.py |
| A-CM4 | Emigration of Malabar Muslims to Pakistan Aug 1947–1948: lognormal median 2,000 (90th 8,000); weak | y1947_1948_canon.py |
| A-K12 | Politics inflation input for Aug–Dec 1947 = the 1947 annual rate (11.3%), since the monthly wholesale anchors start in January 1947 | y1947_1948_canon.py |
| A-MA8b | (D14, approved) Reported rupee incomes rescaled ×1.585 = official India 1948–49 Rs 255 a head (Lok Sabha, 2 Mar 1953) / model Rs 160.9; real quantities unchanged | y1947_1948_canon.py |
| A-CL1 | Monthly flood flag: a June–August month above 1.5× the 1901–46 normal; drought flag below 0.6× in June–September | monthly/economy_m.py |
| A-AG1–AG8 | Rice: 1.20 Mt in a normal year, need 270 g a head a day (1.60 Mt); crop shares Virippu 0.40 / Mundakan 0.45 / Puncha 0.15 set by their growing months' rain; response 0.45 dry, +0.05 wet to +30%, −0.3 flood beyond +45% (Puncha half); stocks 0.25 Mt in Aug 1947; ration share 0.45; the food department imports ahead to keep the 4-month projected stock above 1.5 months' need, cap 60,000 t a month; open-market premium 1.2 × stock gap + 0.15 × import share, halved by rationing; all weak | monthly/economy_m.py |
| A-BK-1 to -10, A-EC31 monthly (T-0056) | Money and banking v2 (weak unless tagged): **1** credit-deposit rule: target 53.62% of deposits (R-B1 [W], inside the [S] 50.5-60.3%), 25% of the gap closed a month (1b); **2** small-bank failure: 136 of 163 banks (R-B1 [W] 1954 survey), 3% a year each (low-high 1.5-5%), the hazard scales with (capital reference / capital ratio)^2, loan loss 1% a year (2b), depositors lose 30% (2c); **3** lending rate = bank rate 3% + 2.5%, deposit rate = bank rate - 1 point (3b); **4** user cost of capital (lending rate, lag 3 in money) to demand in construction and modern_mfg, elasticity -0.10; **5** credit index to demand in trade, modern_mfg and construction, elasticity 0.3; failures and runs lower the target loan ratio by panic x 0.5; a failure sets off a run with probability 0.3; an unsized bus run is 2% of deposits; **6** the price block: non-tradables follow 0.3 x ln(demand multiplier) (A-EC20 monthly), world-priced sectors follow A-EC50 with the sovereign pass-through, India-priced sectors follow India's WPI with pass-through **6b** 0.27 (0.0-0.55; sized from RBI [S] 1951-53, so the 1952 India envelope is a consistency check, not independent); **7** notes follow prices, elasticity 1.0 (0.5-1.0); **8** WD01: India's real growth against its 1950-58 trend as a demand factor, elasticity 0.5 on the sectors that sell to India; **9** the credit rule's deposit base follows prices with elasticity 0.5 (the ledger's own deposits are not used: households' spending is unposted); **10** the government's treasury balance Rs 574.16 lakh (Travancore 1949, R-B-X part 2 [W], VERIFY). A-EC31 monthly: reserve cover under 1.5 months of the last three months' imports raises a `reserve_crisis` proposal (rbk engine) | kits/banking.py, engines/money.py, engines/money_v2.py, engines/rbk.py, econ/monthly.py, params/banking.yaml, params/money_v2.yaml |
| A-AG-v2-1 to -10 (T-0053) | Agriculture v2 (weak unless tagged): **1** taluk split = rural population share within division; **2** tapioca substitutes 0.5 of a rice gap, rice-equivalent 0.3 of fresh tonnes; **3** adult-equivalent weights 0.6 / 1.0 / 0.8 for need by age; **4** labour days per hectare (placeholders, NEEDS-DATA); **5** flood and drought losses by stage (rice 6% at harvest, 1961 check; drought extra 10% under irrigation failure); **6** the 1951 basis is the 1955-56 output of Table 2.7 and the 1957-58 area of Table 2.6 ([S] figures); **7** division split of crops by rural population (no district table before 1959-60); **8** food stress to mortality: 1 + 0.002 x (stress - 0.35)/0.35 above 0.35 (A-EC49 moved here; weak); **9** the crop sectors' month output is the plan's month output times r_sector (A02, output_from; weak); **10** r_sector = the latest harvest's agriculture value over the plan's value for it, 1.0 until the first native harvest (A02 level and shape, review fix; weak) | kits/crops.py, engines/agriculture.py, engines/agriculture_v2.py, params/agriculture_v2.yaml, params/impacts/agriculture.yaml |
| A-MO1–MO5 | Kerala CPI starts at 0.95 × India's wholesale index (Aug 1947); moves 0.8 × its change + 0.35 × the change in the rice premium; bank rate 3% (as the RBI's); currency with the public Rs 30 a head (Rs 49 crore); Kerala notes replace Indian notes over 30 months from 1 Jan 1948, fully backed | monthly/economy_m.py |
| A-HZ1–HZ12 | Monthly K1 hazards (yearly base rates): major strike 1.2, general strike 0.05, police firing 0.15, land clash 0.3, jenmi protest 0.2, Tamil agitation 0.4, Kannada agitation 0.15, epidemic 0.5, flood or landslide 0.4, cyclone 0.05, bank run 0.1, sovereign's illness 0.02; multipliers logged each month (CPK line, price squeeze, Tenancy Act stage, language rights, food stress, flood months, the Reserve Bank) | y1947_1948_canon.py |
| A-HZo | Outcome sub-models of fired hazards (sector, size, days, result; place, dead, injured; disease, deaths ≥ 100) | y1947_1948_canon.py |
| A-CM1–CM3 | Communal hazards (direction 6): minor clash 0.6 a year, deadly riot 0.06, × the partition echo (Aug–Oct 1947 ×3, Nov 1947–Jan 1948 ×2, 1948 ×1.3, Hyderabad Sep–Oct 1948 ×2.5–2) × the League's line; politics events: religion grievance +0.15 for Malabar Muslims and savarnas (Aug–Oct 1947), +0.10 (Gandhi's murder), +0.20 and India +0.10 for Muslims (Hyderabad) | y1947_1948_canon.py |
| A-K7v1 | K7 v1 negotiation menus (treaty month and India's answer, railway price, UN timing, monazite partner, Mahé, the League's line, the RSS question, cabinet tension, the constitutional call): weights in the script, logged in the run's k7.json | y1947_1948_canon.py |
| A-SP1–SP3 | Football: Poisson goals from Elo (μ 1.35, home +60); inter-division Elo Malabar 1560, Travancore 1550, Cochin 1530, Canara 1450; league clubs 1450–1540 (◆ works and town clubs); two points for a win | monthly/kits.py, y1947_1948_canon.py |
| A-CA1 | Festival dates computed (low-precision ephemeris, Lahiri ayanamsa): Onam 11/13 and Pooram 4/5 exact against known dates, else one day late | monthly/festivals.py |
| A-DF1 | Kerala Defence Force: about 2,000 men (Nair Brigade) in Aug 1947, built linearly from April 1948 to option B (6,200 regulars, 6,200 reservists, Rs 293 lakh a year) by December 1949 | y1947_1948_canon.py |
| A-PP1 | Life-table death hazard for a man of 42 in 1948 Kerala: 0.9% a year (weak) | y1947_1948_canon.py |
| A-FB1–FB4 | Budget ME 1124: heads ×1.03 on prices; railway book value Rs 5 crore (weak); Alwaye plant Rs 50 lakh state share; imported rice Rs 600 a tonne landed, 5% handling loss | y1947_1948_canon.py |
| A-DM1 | Monthly population interpolated linearly between 15 Aug 1947 and 1 Jan 1949 | y1947_1948_canon.py |
| A-EC1 | Economic engine state: numpy float64, D draws first, money Rs crore, persons thousand; 13 sectors, 5 regions (islands behind a flag), 15 household cells a region (5 quintiles x 3 communities), 6 institutions | econ/state.py |
| A-EC2 | Economic accounts invariants raise an error at relative tolerance 1e-9: SAM row sums = column sums; nfa_t = nfa_{t-1} + saving - investment + valuation and net financial assets sum to zero; regions sum to the national total | econ/accounts.py |
| A-EC3 | Economic engine input digest (`data/processed/econ_inputs.csv`, < 2 MB, the only processed data file in git): annual core, so monthly source series are stored as annual means (needs 6+ months); values rounded to 7 significant figures; text of source truncated to 100 characters | data/build_econ_inputs.py, econ/inputs.py |
| A-EC4 | Economic downscaling to taluks and districts (derived, not simulated): taluk share of a region's sector output ∝ taluk 2011 Census persons x the district's GDVA per head relative to Kerala in the sector's category (Economic Review 2023, 2022-23 prices; agri less fishing, fishing, mining, manufacturing, construction+utilities, tertiary); districts without data (Udupi, Dakshina Kannada, Tirunelveli, Kanniyakumari) intensity 1; the 2022-23 mix is used for every year; weak | econ/regions.py |
| A-EC5 | Islands region is a proposed unit, not canon: off by default (zero weight, no output allowed); when switched on, population share 0.19% (Lakshadweep scale) and one pseudo-taluk; weak | econ/regions.py |
| A-EC6 | Economic engine legacy months: Aug 1947 - Dec 1948 come from `monthly/economy_m.py` unchanged (A-AG*, A-MO*), replayed with the approved run's population path (A-DM1); `econ/legacy.py` adds no assumption and its test must reproduce `month-1947-1948-s1948` (CPI, rice, imports, notes) float for float | econ/legacy.py |
| A-EC7 | 1948 benchmark sector structure = real Kerala 1950-51 state income (DES, constant 1960-61 prices), applied to the canon total Rs 464.2 crore; no sovereign divergence applied to the 1948 structure (B) | econ/benchmark.py, params/econ_benchmark_1948.yaml |
| A-EC8 | 1948 benchmark: banking, real estate and utilities carved out of the old-series heads at their 1960-61 NSDP ratios (B) | econ/benchmark.py |
| A-EC9 | 1948 benchmark crop split: 1961 Kerala output at 1960 Pink Sheet prices (rice, coconut as oil at 5,500 nuts/t copra and 63% oil, rubber, tea, coffee); unpriced crops at their group's priced value per hectare; weakest benchmark number (C) | econ/benchmark.py |
| A-EC10 | 1948 benchmark: household (small) industry split 35% coir, 65% other traditional; no 1950s value split in hand (C) | params/econ_benchmark_1948.yaml |
| A-EC11 | 1948 benchmark workforce: worker share 33.31% and worker distribution from Census 1961 (B); factory and estate workers by sector follow the canon firms run's 548,000 modern workers | econ/benchmark.py |
| A-EC12 | 1948 benchmark accounts not fixed by canon: government wage share 0.60, sales tax half of the income-and-sales head, retained profit 3% of private value added, current account 0 with exports closing it (gross trade pending E1-3), state enterprises consolidated with firms (pending E1-5); household saving is derived (C) | params/econ_benchmark_1948.yaml |
| A-EC13 | 1948 benchmark regions: sector GVA by division = canon mid-1948 population x the 2022-23 district intensity of A-EC4 (C: a modern pattern for 1948) | econ/benchmark.py |
| A-EC14 | Production factor shares [capital, labour] by sector, land the rest and fixed (folded into the scale); stylised, aggregate labour share near PWT India's 0.6 (C) | params/econ_production.yaml |
| A-EC15 | Real-mode tradable prices: plantations and cashew follow a rubber/tea/coffee Pink Sheet basket (no cashew price before 1991), coconut and coir coconut oil, fisheries shrimp, all x INR/USD with no tariff or export duty; rice, forestry, traditional and modern manufacturing follow India's GDP deflator (C) | params/econ_production.yaml |
| A-EC16 | Catch-up TFP: frontier India (PWT rtfpna) for every sector, USA for IT; lambda 0.02, theta_h 0.10 per year of schooling gap (5 x literacy gap), initial gap ln 0.85 in every sector, openness and infrastructure terms off until their modules, regime 1 in real mode; draw 0 has no shock, other draws sd 0.01 a year (C) | econ/production.py |
| A-EC17 | Factor movement: labour shares move each year with the change in a sector's value of marginal product relative to its 1960-61 level (mu 0.15); base-year gaps are kept as wedges. Capital: depreciation 5%, new investment allocated on the change in the rental rate (mu 0.5); base capital = PWT India 1960 capital-output ratio x value added x alpha_s / mean alpha (C) | params/econ_production.yaml |
| A-EC18 | Demand placeholders until E1-2/E1-3/E1-5: investment = India's gross capital formation share (WDI), government consumption = 70% of state revenue spending (its share of NSDP, interpolated), 60% of it wages to public administration; construction value added per unit of investment calibrated at base (0.127); trade margin 0.15 on goods value added and finance 2% of GDP stand in for an input-output table; current account 0 and remittances 0 (C) | params/econ_production.yaml |
| A-EC19 | Engel income elasticities of consumer demand (food 0.6, manufactures 1.3, services 1.2-1.4); budget shares move with real income per head; base tradable consumption split by value added over food, fish, coconut, traditional and modern goods (C) | params/econ_production.yaml |
| A-EC20 | Non-traded prices: change = traded price change + (traded TFP growth - own TFP growth) + 0.3 x ln(demand / capacity); CPI by quintile from the same Engel system with a lognormal income spread (sd 0.6) until households.py (C) | econ/prices.py |
| A-EC21 | Real-mode base 1960-61: DES Kerala NSDP at current prices by industry (B); agriculture split by the A-EC9 crop values after livestock at its 1950-51 share (7.05%); manufacturing split by the 1948 benchmark mix (canon-weighted factory employment, C); workers from Census 1961 shares, banking workers = banking's share of trade and transport value added | econ/production.py |
| A-EC22 | Driver gaps: series interpolated linearly and held flat after their last year; literacy follows its last decade's trend (cap 95%); Kerala work participation held at 1981 after 1981; India literacy 1961-81 all-ages census figures added to `data/manual/india_literacy.csv` (prior knowledge, P) | econ/drivers.py |
| A-EC23 | Tax bases: each head is levied on a weighted sum of sector value added (land revenue on rice, plantations, coconut; customs/excise/stamps on trade, goods, finance; income and sales taxes on non-farm sectors; state enterprises on modern manufacturing, cashew and coir x the state's share of modern capital); rates are calibrated so the calibration year's budget is reproduced exactly (sovereign: ME 1124 budget to 1e-12; real: 1960-61 digest tax total) (C) | econ/fiscal.py, params/econ_fiscal.yaml |
| A-EC24 | Buoyancy: head grows with base^eps (land revenue 0.3, customs 1.0, income and sales 1.1) times tax effort; effort moves by phi 0.10 x last year's gap (revenue spending + capital - revenue)/revenue, clipped to +-8% a year; spending growth is cut 10% a year above a debt ceiling of 50% of GDP. phi was 0.5 in the first run and lowered a priori (see REPORT_econ.md) (C) | econ/fiscal.py |
| A-EC25 | Spending: sovereign heads grow with nominal GDP^eps (admin 0.9, schools 1.1, health 1.2, defence 0.7 ...) and are rescaled so consumption heads equal the production block's government consumption; real total = data share of NSDP x NSDP split by Kerala 1960s-70s structure (admin 31%, schools 30%, health 9%, works 20%); capital = committed canon items (railway purchase in 10 instalments, Alwaye plant) + 0.3% of GDP sovereign, 2% of NSDP real (C) | econ/fiscal.py |
| A-EC26 | Debt and interest: interest = rate x debt at the start of the year; sovereign rate 3.003% (canon: interest 5.496 lakh / debt 1.83 crore) drifting +0.15 point a year to 6%; real rate 0.7 x India's lending rate clipped to 4-10%; real starting debt 20% of NSDP (C: no 1960 series); debt follows the overall balance exactly; the Reserve Bank of Kerala buys no government paper (currency board, canon) | econ/fiscal.py |
| A-EC27 | Central transfers: none in sovereign mode (named switch); real mode f x India's nominal GDP x (Kerala pop / India pop) x (India income per head / Kerala income per head), f calibrated so 1960 transfers equal 75% of the digest's non-tax revenue (the rest is Kerala's own non-tax: C) | econ/fiscal.py |
| A-EC28 | Export commodities (8): value = sector_share x export_share x sector value added (pepper 0.12 x 0.85 of plantations, rubber 0.30 x 0.15, tea 0.25 x 0.60, coconut oil 0.20 x 0.35, copra 0.15 x 0.10, coir 0.25 x 0.65 of coconut and coir, cashew 1.0 x 0.85, fish 1.0 x 0.15); no Kerala trade table before 1998 is in hand (C) | params/econ_external.yaml |
| A-EC29 | Export partner shares (India, Ceylon, Gulf, rest of the world) are fixed by commodity; they do not yet move with relative demand (C) | params/econ_external.yaml |
| A-EC30 | External finance: share of the state's borrowing from outside (sovereign 10%, real 90% from the Centre), FDI 0.3% of GDP sovereign, external share of interest (C) | params/econ_external.yaml |
| A-EC31 | Reserves under the peg (sovereign): reserves follow the balance (dR = CA + KA); notes = reserves (currency board, canon month run: 19.6 crore at Dec 1948); next year's CA surplus = -(transfers + borrowing + FDI + other net transfers - external interest)/Y + 0.20 x (4 months of import cover - reserves)/Y; a crisis (cover under 1.5 months for the central draw; a hazard 0.10 + 0.20 x shortfall below 4 months for other draws) only ever raises a PROPOSAL (C) | econ/external.py |
| A-EC32 | Imports are the residual that closes absorption: M = X + C + G + I - Y (a small open economy imports what it absorbs beyond its income); trade is gross, so the benchmark's net exports are unchanged (C) | econ/external.py |
| A-EC33 | Educated queue (Harris-Todaro): educated share of workers = 0.70 x (literacy - 0.40); formal jobs open to them = kappa x sum access_s L_s (access 0.2-0.9 by sector; kappa set so base formal jobs = educated labour force less the 1961 live register (141k)); queue persistence 0.7, capped at 25% of the educated labour force; others' unemployment 4% + 0.5 x capacity slack (C) | econ/labour.py |
| A-EC34 | Distribution: consumption lognormal with log-sd sigma = 0.55 + 0.25 x (change in the labour-weighted sd of ln VMP) + 0.20 x (change in the educated queue share) + switches (real mode: land reform 1970, -0.05); Gini = 2 Phi(sigma/sqrt2) - 1 (C) | econ/households.py |
| A-EC35 | Community mean-income multipliers Hindu 1.0, Christian 1.2, Muslim 0.8 (within-quintile split by population share x multiplier) (C) | params/econ_labour_households.yaml |
| A-EC36 | Real-mode community shares of population: Census 1961 Kerala, Hindu 60.8%, Christian 21.2%, Muslim 18.0% (A); sovereign mode uses the canon division populations | params/econ_labour_households.yaml |
| A-EC37 | Poverty line: Lakdawala 1973-74 rural line Rs 49.09 a month deflated to 1960-61 by India's CPI (Rs 252 a year), times the ratio of model mean consumption to NSS Kerala mean consumption in 1961 (0.78) so the head count is read against survey-consistent consumption; held in base-year Rs in sovereign mode (B/C) | econ/households.py |
| A-EC38 | Household income = GDP - direct and indirect taxes - retained profit (3% of non-government value added) + remittances + interest and transfers passed through; household saving is income less consumption and equals the SAM's net lending | econ/households.py, econ/pipeline.py |
| A-EC39 | Firms: the end-1947 firms state is the approved 1938-47 run's capital by sector and owner, its saved top groups, and a seeded lognormal tail (sd 1.0) of the remaining groups that matches every saved total (469 groups, 548k workers, state share 53.5%) to the saved file's rounding; firms.py runs unchanged on draw 0 and its summary is broadcast to other draws; policy default: state bank on, panics rescued by the state (C) | econ/firms2.py |
| A-EC40 | Pre-Gulf emigration: stock 90k Ceylon and 100k Malaya-Burma at end-1947 (C), 320 and 380 Rs a year remitted per emigrant (C) scaled by income per head^0.7; gross rate 0.10% of population x access x (wage gap)^1 x (1 + 1.5 x stock/pop); 4% return a year; the Gulf is E2 (hook `gulf_flow` returns 0) | econ/migration.py |
| A-EC41 | Emigration access multipliers: Ceylon 1.0 to 1948, 0.3 from 1949 (citizenship acts); Malaya and Burma 1.0 to 1956, 0.3 from 1957 (C) | params/econ_firms_migration.yaml |
| A-EC42 | Sovereign literacy path: 0.45 in 1948 rising linearly to the 1961 Census figure, data after (C) | econ/pipeline.py |
| A-EC43 | Sovereign population: canon mid-1948 total grown at the approved 1948 natural growth rate (kickoff demography, 1 Jan 1948 to 1 Jan 1949) until the demography engine supplies a path (C) | econ/pipeline.py |
| A-EC44 | Sovereign investment / GDP = private + public capital; private = canon 1948 share less the canon public capital (0.0801) + 0.05 x ln(real income per head / base), clipped to 4-22% (C) | econ/pipeline.py |
| A-EC45 | Feedback: next year's government consumption share, investment share, remittances / GDP and current-account surplus / GDP in production come from this year's fiscal, migration and external blocks (a one-year lag); real mode also feeds back the external financing (A-EC31) (C) | econ/pipeline.py |
| A-EC46 | Annual accounts: SAM-lite posted every year from the flows (consumption + indirect tax, taxes, factor payments, government wages and purchases and capital, interest split between domestic and foreign, remittances, transfers); net lending of each institution is routed through the banks; stock-flow and SAM invariants checked every year | econ/pipeline.py |
| A-EC47 | Sovereign production uses depreciation 3.2% (capital is 2.6 years of output and the canon invests 8.2%, below replacement at the real-mode 5%) and no initial TFP gap (the canon puts Kerala above India); convergence is floored at zero so Kerala never converges downward to India (C) | params/econ_pipeline.yaml, econ/production.py |
| A-EC48 | Feed to politics: growth, CPI inflation, food stress (rice-food price rise beyond 5%), unemployment = educated job-seeker rate (the sentiment engine weights unemployment by literacy), poverty, Gini (C) | econ/feeds.py |
| A-EC49 | Feed to demography: excess mortality only if the food price rises more than 35% in a year and poverty exceeds 50%; none otherwise (C) | econ/feeds.py |
| A-EC50 | Price basis of world-priced sectors (replaces the pure world-price rule of A-EC15): P = (1-x) P_India + x P_India^(1-phi) P_border^phi; x = share sold to the rest of the world = sector_share x export_share x (1 - India's share of exports), from A-EC28/29 (plantations 0.38, coconut and coir 0.31, cashew 0.77, fisheries 0.09); sales to India are priced at India's deflator; phi = pass-through of border prices (world USD price x INR/USD) to producers: real 0.5 (a priori, to be estimated against India's WPI commodity series), sovereign 1 (no Indian controls; a stabilisation fund would be a named switch). Result: sensitivity to phi 0 to 1 leaves the count at 16 of 24; CPI sd 5.5 (target 6.2) at phi 0.5 (C) | econ/prices.py, params/econ_production.yaml |
| A-WO1 | World interim population: linear between the approved annual anchors; after 1 January 1950 the 1949 growth rate continues, until demography v2 (C) | world/engines/population.py |
| A-WO2 | After the handover the econ engine runs on its own fiscal state; canon budgets are compared (econ.check), not imposed. E1's seed is 1949, as in the approved 1949 run (C) | world/engines/econ.py, params/world_adapters.yaml |
| A-WO3 | Constants the World adapters pass to the wrapped engines (union share 0.37, language status 0.7, food-premium weight 0.5), held at their 1949 canon values until the labour and language engines exist (C) | params/world_adapters.yaml |
| A-HZ13 | In native months one World rng stream serves both the K1 draws and the outcome sub-models (draws first); the 1949 multiplier rules (A-L13) continue from 1950 with the dated facts in hazards.yaml (C) | world/engines/hazards.py, params/hazards.yaml |
| A-LG1 | Policy-ledger amounts are the approved budget-document amounts for their year, applied after fiscal.step; the debt takes the difference (C) | econ/ledger.py, params/policy_ledger.yaml |
| A-LG2 | After its first year a ledger head follows E1's normal spending rule (nominal GDP growth ^ spend_eps, default 1.0) (C) | econ/ledger.py |
| A-LG3 | When the ledger acts, next year's government-consumption share of GDP is taken after the ledger; a renamed head keeps its non-consumption class; in its first year an added amount is booked as other transfers in the accounts (C) | econ/pipeline.py, econ/ledger.py |
| A-LG4 | drop_head in year t removes the head at the end of year t-1, with no debt effect; a drop cannot be in the first simulated year (C) | econ/pipeline.py, econ/ledger.py |
| A-LG5 | An add_to_revenue entry raises the head in its year and reduces debt; it carries forward with the head's buoyancy (C) | econ/ledger.py |
| A-LG-H1 | The legislature's House follows the politics engine's members: rebuilt after every election or by-election, keeping the cabinet and Speaker where they still sit; vacant portfolios filled from params/cabinet.yaml (Claude, 2026-10-22; before this the House kept its 1947 members) | world/engines/legislature.py |
| A-LG6 | A ledger cut to a consumption head below its grown value: that year's G is the heads, private consumption takes the difference (mirror of A-LG3; Claude, 2026-10-22) | econ/pipeline.py |
| A-DR1 | Exogenous drivers: approved canon months (to 1949-12) keep the canon's own WPI anchors; the real CSV series apply after (C) | world/drivers.py, params/drivers.yaml |
| A-DR2 | Driver gaps: a calendar-year value sits at July and an April-March fiscal-year value at October of its first year unless a monthly value exists there; linear between points; flat beyond the ends (C) | world/drivers.py |
| A-DR3 | The 1952-53=100 WPI is put on the 1939=100 base by the ratio of the two indices in 1956-57 (414.0 / 105.3), used only where no 1939-based point exists (C) | world/drivers.py |
| A-DR4 | E1 sovereign mode from 1950 scales each Pink Sheet price by the real 1948-59 US-dollar series relative to 1948 (rubber NY, coffee NY, tea Colombo, coconut oil Colombo linked to London); from 1960 the Pink Sheet times R(1959); shrimps unchanged (C) | econ/world_link.py |
| A-NG1 | All of a year's K7 menus are drawn at the year's first native month, in file order, from the negotiations engine's own World stream (C) | world/kits/negotiate.py, world/engines/negotiations.py |
| A-NG2 | A canon-setting K7 outcome in a year not yet approved is a proposal for the user, never applied (C) | world/engines/negotiations.py |
| A-NG4 | A menu with `requires` is drawn in its place (so later draws do not shift) but is void, never proposed or stored, when its condition on an earlier outcome fails (C) | world/kits/negotiate.py, world/engines/negotiations.py |
| A-NG3 | The 1950 menu weights (approved 2026-10-22) are Claude's, set from the 1949 draws, research/real/1950.md and comparable states (weak) | params/negotiations/1950.yaml |
| A-PO-N1 | News from a hazard reaches politics the month after it fires (hazards and politics are drawn in the same month) (C) | world/news.py, world/engines/politics.py |
| A-PO-N2 | News sizes and durations per hazard, set against the canon's own news events; strength approved 2026-10-22: 3 x the first sizes, 2 x the durations, no single grievance above 0.20 (weak) | params/politics_news.yaml |
| A-PO-N3 | News from imported (canon) months is never applied to native politics (C) | world/engines/politics.py |
| A-PO-E1 | The World runs a general election only in a month the user has set in world_adapters.yaml; a due election without one halts the run (C) | world/engines/politics.py, params/world_adapters.yaml |
| A-MO6 | Kerala rupee from August 1950 (user decision M1 b): a par of 21 US cents with a published basket rule; placeholder weights Indian rupee 0.5, sterling 0.3, dollar 0.2 until trade shares are measured (weak) | timeline/1950/_year.md; money engine (parity block to build before 1966) |
| A-MO7 | The Reserve Bank of Kerala moves its reserves from Indian-rupee assets to the basket's currency mix over 12 months from the par date (weak) | world/fx.py, params/fx.yaml |
| A-MO8 | The RBK's gain or loss on revaluing its reserves at a parity event is reported (rbk_fx_valuation_crore), not fed back into the note cover (C) | world/fx.py, world/engines/money.py |
| A-M50a | Malaria control in its first full year (1950) cuts the CDR by half the A-L6 mid value (0.625 per 1,000), the full 1.25 from 1951; society keeps the 1947 policy paths until a decision changes them (weak) | params/demography_shocks.yaml, world/engines/population.py, world/engines/society.py |
| A-M50b | Export duty is 30-50% of customs and the export price index is weighted by real 1950-51 exports; a check only since A-DR4 (weak) | periods/y1950.py |
| A-M50c | The 1949 devaluation's duty gain continues at about Rs 128 lakh a year (PL-1950-01), because E1 has no exchange rate (weak) | params/policy_ledger.yaml |
| A-M50d | Windfall duty from 1 Aug 1950: half the price above the 1949 average on rubber, pepper, coir and tea, into a stabilisation fund released after three months below that average (user decision B2 b) | params/commodities.yaml, world/kits/commodity.py |
| A-M50e | The new heads' costs: census 8, Asian Games team 2, Korea medical team 2, smallpox drive 4 (Rs lakh); census and Games dropped in 1952 (weak) | params/policy_ledger.yaml |
| A-M50f | The smallpox and cholera drive cuts the epidemic hazard by 20% from 1951-01 (weak) | params/hazards.yaml |
| A-CM1 | Commodities engine: export volumes held at E1's 1949 level by commodity (Rs crore at 1949 prices), so export value = base x price relative to the 1949 mean (weak) | params/commodities.yaml |
| A-CM2 | Prices in their market's own units, only the relative to the 1949 mean used; the fund earns no interest and is off-budget; it does not yet feed money or E1 (C) | world/kits/commodity.py |
| A-51a | The 1951 fund projection holds 1949 export volumes (A-CM1); prices after 1951 are interpolated between annual points (weak) | sim/periods/y1951_fund_path.py |
| A-51b | MMP trigger: the Congress brings an MMP bill when its chance of losing an FPTP majority at the next election passes 0.35; outside pressure (menu N8) lowers it by 0.10 for that year (Claude, weak; approved G4) | politics (T-0029, to build) |
| A-51c | New running costs from Development Fund projects capped at one-third of ordinary revenue growth since 1950, the last pre-boom budget (Claude, weak; approved B4; base year 1950 by the user, 2026-10-22) | params/development.yaml |
| A-51d | Industry's 40% split about 75% joint ventures, 25% private credit line (Claude, weak; approved D2) | params/development.yaml |
| A-51e | Labour-hazard factor for the new plants below real Kerala's, set in 1951 part 2 from T-0027 strike data (approved D4) | to set |
| A-51f | From 1952-08 the windfall duty and release rule use a 36-month moving base (approved B2 c) | params/commodities.yaml |
| A-51g | Programme projects (school buildings, scholarships) have no build: they spend annual_lakh from their start while the account allows | params/projects.yaml |
| A-51h | A project's external loan counts in full from signature: interest from the next year, repayments after the grace period, not drawn down with construction (T-0031; weak) | world/kits/development.py |
| A-51i | Running cost of a Development Fund college, hospital or school = 15% of its capital cost a year (basis: the Second Plan primary health centre scheme, Lok Sabha 4 June 1962: about Rs 87,500 non-recurring against at least Rs 8,500 a year from the centre; weak) | params/projects.yaml |
| A-51j | Each batch of 10 rural health centres cuts the national death rate by 0.3 per 1,000 (5% fewer deaths where they serve, about a third of the rural population; Claude, weak) | params/projects.yaml |
| A-51k | No polytechnic, teacher-college or school-building cost found: Rs 10 lakh a polytechnic or teacher college, Rs 20 lakh a year for school buildings, Rs 5 lakh a year for scholarships (Claude placeholders, weak) | params/projects.yaml |
| A-51l | Sengulam costed from the real Poringalkuthu scheme (Rs 399 lakh for 32 MW, Trichur gazetteer): about Rs 12.5 lakh a MW, 48 MW (weak) | params/projects.yaml |
| A-51m | Grid load already on the 38.5 MW in 1951: 30 MW, growing 8% a year (derived from the 1948-49 Pallivasal peak and cuts, 1951 generation and 1948-56 sales growth, T-0033; moderate) | params/development.yaml |
| A-51n | Private credit line: Rs 30 lakh a year lent, 7-year loans at 5%, 3% default, output 0.33 a year per rupee of capital, a job per Rs 10,000 (weak) | params/development.yaml |
| A-51o | Delay and overrun multipliers: default median 1.2 and 1.15; hydro 1.4 and 1.3 (Poringalkuthu: work from 1946, first power 1957; weak) | params/development.yaml |
| A-51p | Plant costs, outputs and power needs not in the research: FACT expansion at Sindri's cost per tonne (Rs 18.41 crore for 350,000 t), rare-earths plant Rs 100 lakh, dock Rs 200 lakh, power needs, jobs (weak) | params/projects.yaml |
| A-51q | The 1951 kickoff starts each seed from the saved 1950 World (accepted history), with the seed's own random streams, the election halt cleared, the 1951 menus drawn at 1951-03 and the 1950 revenue given to the development engine | periods/y1951.py |
| A-51r | The 1921 mortality divide (shocks/real.yaml) now runs to 2025: its end at 1951 was the backtest window, not the effect, and threw 1952 back to pre-1921 mortality (CDR 24.6); years to 1951 unchanged | shocks/real.yaml |
| A-51s | A new plant's strike base rate is 0.25 a year before the World's strike multipliers, times the approved factor 0.7 (H6); a strike stops its output for the month (Claude, weak) | params/development.yaml |
| A-51t | The Development Fund's external debt service is not government consumption (econ_fiscal.yaml non_consumption): as a consumption head, a fall in it pushed consumption below production's G and broke E1's accounts check in 1955 (Claude) | params/econ_fiscal.yaml |
| A-51u | Industry-account options for the 1951 choice (off unless set): `priority: true` on a project stops later projects of its account from paying while it stalls; `overdraft` {account: {limit_lakh, rate_pa}} lets an account borrow from the banks against future transfers, interest added monthly (Claude) | kits/development.py |
| A-NG5 | Effects of K7 outcomes (params/negotiations/<year>.yaml `effects`) are Claude's and act from the outcome's month: facts, news, import caps (Burma taken as about 60% of rice imports, no 1950 supplier data), ledger entries, registry changes (weak) | world/effects.py, world/engines/effects.py |
| A-PO-E2 | `system: constitution`: the election uses the Constituent Assembly's electoral chapter if it is approved or was decided in the run by the cutoff (1950-12 for 1951), else FPTP; an MMP or list-PR outcome without an approved design halts for the user (approved 1949 C2, 1950 E2 c) (C) | world/engines/politics.py, world/engines/legislature.py |
| A-LD1 | Opening stocks with no source in the monthly ledger (T-0048 item 6, weak): the holder splits of public debt and deposits; bank deposits from India 1950-51 (9.21% of national income) in place of the Ceylon 1950 analogue D2 section 7 names (the Ceylon national income is not in the finance CSV); co-operative loans as the 1951-52 loans issued (a flow, CSV row 46); equity at 4.67% of GDP; the 1951-03 debt is the end-1950 econ stock | ledger, params/ledger_opening.yaml | ledger opening (Claude) |
| A-LD2 | The currency and deposit split of a payment to a household: currency share 0.6079 = currency with the public 1,405 crore (RBI Handbook of Statistics Table 43, 1950-51, [W]) over that plus the scheduled banks' deposits 906.21 crore at March 1951 (R-B1 [S]); the December 1950 deposits (882.22 crore, [S]) give 0.6143. India stands in for Travancore-Cochin, as A-LD1 does; a stock ratio stands in for a payment split (weak) | params/ledger_legs.yaml, world/ledger.py | ledger (T-0052, Claude) |
| A-LD3 | One owner per stock (notes and reserves: money; domestic debt: econ; external debt, Fund accounts: development; the fund: commodities; rice: agriculture). Notes and reserves go to money because the ledger's opening already uses its figure and the approved month pages show it (timeline/1951/03.md line 43, "Reserve Bank of Kerala notes in circulation Rs 49.0 crore."); econ's Rs 20.62 crore is listed, not changed | params/stock_owners.yaml, world/engines/ledger.py | ledger (T-0052, Claude) |
| A-LD4 | Settlement balances that may run below zero (government treasury at the RBK, firm deposits, bank reserves at the RBK, the Fund's cash at the banks, payers' currency holdings): the opening sheets give them no money and the refilling flows (sales, consumption, investment, exports) are not posted yet. Shown as overdrafts, not hidden (weak, until T-0051/T-0056 post those flows) | params/ledger_legs.yaml | ledger (T-0052, Claude) |
| A-FB4 (T-0052) | The imported-rice landed cost moves with the drivers' rice price index: Rs 600 a tonne (1948 benchmark) x rice_export (Bangkok, Baht per 60 kg, UN Monthly Bulletin [S]) at the month over its 1948 annual average 86.1; changes the import post's amount only | world/engines/agriculture.py | agriculture (Claude) |
| A-EM1 | Consumption smoothing, c_m = c-bar + 0.3 (income_m - i-bar) (D2 section 6.2). Reserved for consumption: not yet used. (The harvest smoothing once carried this id; it is A-EM2.) | design/D2-ledger.md section 6.2 | not in use |
| A-EM2 | Harvest-month weights of the crop sectors smoothed by a circular moving average of smooth_months (3); the year total is kept (weak) | params/econ_monthly.yaml, world/engines/econ_m.py | econ_m (Claude) |
| A-EM2b | The rice_food seasonal profile applies to its paddy share only, the rest flat (F12): the share is the A-EC9 benchmark's rice area over rice plus tapioca area (779 and 242 thousand ha), 0.763 (weak) | params/econ_monthly.yaml, econ/monthly.py | econ_m (Claude) |
| A-EM3 | The budget release profile of government purchases, public wages and transfers: 12 weights averaging 1, flat until the budget agent of D5 section 5 exists (weak) | params/econ_monthly.yaml | econ_m (Claude) |
| A-EM4 | Share of a sector's labour days lost to a strike = persons x days / (employment x 25 working days), capped at 1, in the month the event is handled; the hazard labels map to sectors in params/impacts/econ_m.yaml (textile mills to modern manufacturing, state transport to trade and transport) (weak) | params/impacts/econ_m.yaml, econ/monthly.py | econ_m (Claude) |
| A-EM5 | Imports other than rice are posted as the year's M (exports + absorption - income) / 12 less the month's rice import post; remittances flat; exports follow the sector's value (weak: the annual closure fixes the totals, the month shape is assumed) | econ/monthly.py | econ_m (Claude) |
| A-EC43b | From 1952 econ's population is demography's total, its participation rate is its own rate x (the 15-59 share of demography.N over its value at the handover), its literacy is the share with schooling among the ages demography.edu covers. demography.act classes every person aged 15+ as an occupied class, so it cannot give a participation rate (weak) | world/engines/econ.py | econ (Claude) |
| A-HE-1 | A cholera or smallpox outbreak is an SEIR focus in a division, seeded by an import; its size is lognormal (median 312, log-sd 1.8, set by backtests/calibrate_health_imports.py so that foci reaching 100 deaths have the catalogue's median 250 and 90th percentile 1,200; the catalogue's mean is about 528); R0 1.35 (cholera, at the status-quo sanitation index and a normal monsoon month) and 3.0 (smallpox) with the CFRs of health.yaml: a consistency calibration, not data (weak) | world/kits/disease.py | health (Claude) |
| A-HE-2 | Malaria is a stock r (multiple of the unsprayed endemic level) relaxing to rain^0.3 x (1 - 0.9 x spray coverage) in 6 months; its share of all deaths inside an endemic population is 0.25 (Ceylon 1945-48 zone IMRs net of the non-endemic trend give about 0.39 of infant deaths, a 0-4 band of 0.42 and an all-age share of about 0.24; Padley's pyrexia ratio read as 4x registered deaths gives 0.244; the earlier 0.18 was a whole-island average), by age band 0.42/0.19/0.17/0.14/0.11, over the endemic share of each division (3-12%, canon: "Kerala's malaria is in the hills") (weak) | world/engines/health.py | health (Claude) |
| A-HE-3 | The other causes' mortality factor is (1 - development's CDR cut / 17.8) x (capacity/opening)^-0.15; opening beds per 1,000 from R-B-H (Travancore 0.78, Malabar 0.32; Cochin = Travancore, Canara = Malabar) (weak) | world/kits/disease.py | health (Claude) |
| A-HE-4 | Imports: a base 2.34 events a year across the state x the catalogue's multipliers (public health 0.6, the H2 drive 0.8 = A-M50f, monsoon 1.5 in June-August, food stress 1 + 2 x last month's shortfall), split by division 0.35/0.15/0.40/0.10 and by disease as the catalogue's seasons; the base is set so that outbreaks over 100 deaths come at the catalogue's effective 0.27 a year (0.5 x 0.6 x 0.8 x 1.125) with no food stress; an outbreak is a focus that reaches 100 deaths (weak) | world/engines/health.py | health (Claude) |
| A-HE-5 | Demography multiplies its base mortality by `health.mort_mult` (division x single age) from 1952-01 through `mort_inputs`; the status-quo programmes (canon) give a factor of 1 | world/engines/demography.py | health (Claude) |
| A-HE-6 | Programmes' 1952 values are canon's: spray coverage 1.0 of the endemic population in all four divisions (canon's "the Ghat taluks" does not exclude Canara's ghats: the orchestrator's judgement on a small detail inside the approved event); vaccination 0.65/0.65/0.60/0.55 (weak: Ceylon's 70-80% is primary vaccinations as a share of births [W]; the cut is Claude's own); sanitation index 0.30 (weak: canon gives no fraction) | policy/params/health.yaml | health (Claude) |
| A-HE-7 | Demography's real 1951-60 base rate (e0 48.3/46.3) already contains the real DDT roll-out, so canon's earlier spraying gains about 0.2 points of CDR less than it should (weak; backtests/REPORT_health.md) | params/demography_v2.yaml | health (Claude) |
| A-HE-8 | Ceylon backtest only: `backtest.ceylon` run B (malaria share 0.40 fitted to the 1946-48 fall; eff_spray 0.97 and tau 12 from Ceylon's malaria table) and run C (share 0.25 with a fitted non-malaria trend of 0.19 a year); Kerala's malaria block is untouched (weak) | params/health.yaml | health (Claude) |
| D-4 (data gap) | Allen–Studer rice prices for the 1780s look thin or interpolated (1782 = 1785) | economy |
| C-1 | 1757 Malabar back-projection ignores 1766–92 war/flight losses; true 1757 figure likely in upper band | calibrate |

## Data gaps
| Id | Gap | Effect |
|---|---|---|
| D-1 | Cochin 1911/1921 order to verify against census report | small |
| D-2 | Pepper and other export prices 1790–1947 | trade/fiscal after 1790 |
| D-3 | Literacy series by division 1875–1951 | needed for literacy engine and 1947 target |
| D-4 | Travancore revenue 1910–1947 by head (Administration Reports on archive.org, see SOURCES) | fiscal v2 calibrated only on three totals |
| D-6 | Indian prices 1921–47: most yearly values are prior knowledge (`data/manual/india_wpi_1914_1947.csv`) | every rupee figure after 1920 |
| D-7 | Kerala company and factory statistics before 1947 | firms engine untested |
| D-8 | Malayali emigration by year | demography 1900–47 |
| D-PO-1 | Taluk-level 1951 census tables (religion, livelihood) not extracted (Gazetteer OCR garbled); 2011 sub-district mixes used instead (A-PO-G1) | politics geography |
| D-PO-2 | Community × front cross-tabs (CSDS-Lokniti post-polls): only the 2021 topline report is in hand | politics B2 |
| D-PO-3 | Real Kerala yearly growth, inflation and unemployment 1980–2026 for the fundamentals backtest | politics B3 |
| D-PO-4 | The 1982 results file labels most Congress (I) candidates IND; 1957–2006 seats are not mapped to taluks | politics B1, B3 |
| D-5 | 1918 influenza mortality by district (to check the fitted 8.4%/3.1%) | demography |
| D-EC-1 | Census 2011 workers by sector for each taluk are not in hand; downscaling uses district GDVA per head 2022-23 instead (A-EC4) | econ regions |
| D-EC-2 | India's GDP deflator, INR/USD and world commodity prices (rubber, tea, coffee, pepper, coconut oil) 1949-59 are not in the digest; the sovereign run holds them at their 1960 level, so its inflation is about zero until the data are added (needs one `researcher` run, then `drivers.py`) | econ sovereign canon 1949-59 |
| D-EC-3 | Kerala debt in 1960-61 and the committed-spending share before 2018 are not in hand (debt is assumed at 20% of NSDP) | econ fiscal BT6 |
| D-EC-4 | Gulf demand and remittances 1972-90 (E2); real Kerala remittance series before 1998 | econ real-mode backtests BT1, 2, 9 |
