# Builds and fixes before the 1963 year

The fixes and builds found while running 1962 go in this list, for the build session (skill year-builds) before the 1963 year starts.

## A. Must be done before the 1963 run
| Item | What | Why it matters in 1963 | Source |
|---|---|---|---|
| A1 | Distribution of every good (wheat, sugar, kerosene) in the Rust ration | carried from 1962 A1 | 1962 builds |
| A2 | Local-body finance as a Rust sub-treasury (design first) | carried from 1962 A2 | 1962 builds |
| A3 | Recheck the A9 links under mode 2 (hh income, foreign dependence, health from poverty, ration quantity, education to child mortality, infra, border trade) | carried | 1962 P5 report |
| A4 | Four tests failing before the 1962 builds (econ OMO reserves, growth_levers east-asia package, hartal wave, politics C2 one writer under mode 2) | suite health | V3-326 |
| A5 | Devaluation pass-through in the Rust engine: a 30% devaluation moves the CPI only 3.3% in a year (low end of the real range); a lever at the middle of the range, with a test (user, 2026-12-05: defer to 1963; a 1962 halt card that offers a devaluation warns that its price effect is understated) | the 1962/63 devaluation direction (decision 2026-11-22) | 1962 builds R6 |
| A6 | Rice: reconcile the Rust paddy tonnes (1.30 Mt in 1962, about 0.87 Mt of rice) with v3's crop series (988 kt rice in 1961) | one rice series on the pages | 1962 builds R6; decision 2026-12-05 |
| A7 | Corporation tax buoyancy and the tax mix (a 15% boom leaves it flat; it carries v3's residual heads) | revenue with growth | 1962 builds R6; Milestone 9.5 open item 3 |
| A8 | **Engine fault: dry-season rain shocks in mode 2.** With shocks on, v3's monthly `rain_ratio` goes to the Rust engine unweighted by season (`econ_rs_core` inputs, `rain_ratio` = mean of v3's month ratio); in dry months the ratio swings (seed 7000, 1962-01: 0.036 against 1.70 plain) and Rust's paddy (rain elasticity 0.5, clip 0.2) and the month's output fall (GDP 4,730 against 6,766). The 1962 kickoff ensemble's 20 seeds all sit below the plain run (GDP sum median 69,717 against 76,076). Fix: weight the ratio by the month's share of the crop season's rain (lever `econ_rs.rain_season_weight`, 12 values; the 9.5 report's 'weight each crop's rain by its season'), and check the Rust monsoon bootstrap the same way. The canon steering run is shocks-off and unaffected; 1962 reads the economy from the plain run and politics from the bands | ensemble bands for every later proposal | 1962 kickoff, 2026-12-05 |
| A9 | The year adapter's halt card reads v3's budget preview, which mode 2 does not run (shows revenue 0, spending 0): read the Rust Treasury (`econ_rs_fiscal`, `fy_rs`, `revenue_lines`) and give the ME year's draft budget, the Plan tranche and the cover look-ahead on the card (bug) **Done (V3-340, test_core_v3_1963_py_builds.py)** | every June card | 1962 June halt |
| A10 | `plan.scale` barely moves output under mode 2 (0.9 against 1.1 from 1962-08: 1963 GDP 75,202 against 75,335, under 0.2%); check the Plan's purchases reach the Rust Treasury and demand at their full size (engine fault?) and the Treasury's `revenue_lines` against its revenue total (the lines sum to more than the total) | the Third Plan's size | 1962 June halt |
| A11 | A steer route for one-off Government spending under mode 2 (relief, a defence alert, a programme): a steer `spend` item (head, Rs lakh, months) into `hist['acts_spend']` / the Rust Treasury's purchases **Done (V3-342, test_core_v3_1963_py_builds.py)** | halt answers that cost money | 1962 October halt |
| A12 | **The Third Plan's structural package (priority; user 2026-12-06: one of the fastest-growing economies, structural change not only money).** Before the June 1963 halt: (1) fix the Plan's weak output response (A10); (2) lever-response tests for every growth lever (old G7: aid, project credit, Plan size, directed credit, FDI zone, devaluation, power) so each moves 1963-71 output by a stated band; (3) a Neon design of the seven pillars as dated levers (exports, industry and finance, infrastructure, people, land and farms, labour, money), with East Asian precedents (Taiwan's 1960 reform, Korea's 1962 Plan) as guides, not targets. Look-ahead at the October 1962 halt: money alone at 2.0-3.0x gives about 3% growth, cover 1.6 months by 1967, prices +20-30% | the Third Plan | 1962 October halt |
| A13 | `tools/year_annual.py` reads a mode-2 year: it takes v3 posts (empty under Rust) and shows blanks; read the Rust month outputs (`annual_rs`, Treasury, trade, debt, banks) and the v3 cores' reporters (education, health) into the table, and export `annual_rs` into `months.json` **Done (V3-341, test_core_v3_1963_py_builds.py)** | the year page | 1962 run review |
| A14 | Bank credit +73% in 1962 (loans Rs 3,919 to 6,788 lakh): check Rust's opening loan book and the term-credit rule against 1960s bank credit growth | credit and money | 1962 run review R3 |
| A15 | The sport core gives expected medals, not drawn placings: draw them (keyed by seed and Games) **Done (V3-343, test_core_v3_1963_py_builds.py)** | sport pages | 1962 run review R9 |
| A16 | **Senate reapportionment after each census** (user, 2026-12-06): **Done (V3-344, test_core_v3_1963_py_builds.py; the 1961 census split is Travancore 16, Cochin 4, Malabar 12, Canara 3; the canon questions stay open)**
  - measure the gap between the 1953 split (Travancore 16, Malabar 11, Cochin 4, Canara 4) and the 1961 census shares;
  - add the division populations to the run outputs;
  - build the reapportionment (largest remainder over the 35 elected seats) as a dated lever set by the Delimitation Commission's report;
  - the canon questions go to the user: who does it (the Commission, or an amendment, since Article 200 now needs two thirds) and from when (the 1965 half renewal or later) | the Senate | user, 2026-12-06 |
| A17 | **The balance-of-payments death spiral (engine fault):** at a reserve cover under about 1.6 months the Rust import licensing starves the export industries of inputs, and exports fall 90% in a month; a Plan of twice the size collapses output 70% in 1968. Add an import-priority order (food, export inputs, Plan capital goods, then consumer goods) and a crisis route (devaluation steps, an IMF stand-by, consortium credit). Look too at the January output dips (15% in some years) | every year | `collab/core-v3/THIRD-PLAN-LOOKAHEAD-1963-72.md` |
| A18 | **Route the Rust growth levers to v3** (`tfp.*`, `invest.scale`, `construction.plan_capital_share`, `labour.train_scale`, `fx.*` licence caps, `fiscal.rule_on`): LEVER_MAP rows and tests. Set `plan.next.size` in money terms (the size now dilutes: 4.0 gives Plan purchases of 10.5% of GDP against 5%) | the Third Plan halt | same |
| A12-D | **The Neon design for A12, A17 and A18** (2026-12-06, `collab/core-v3/gemini/raw/structural_engine_change.md`). Build in its order, taking its recommendations unless a canon point:
  - **W1 (A17):** an FX priority waterfall in place of the flat licence: food, then export inputs (ring-fenced; `fx.export_input_retention` 0.65; a test that the export inputs are never cut), then Plan capital goods (throttled), then consumer goods and gold. Crisis levers: `bop.imf_standby.*`, `bop.consortium.*`; the bridge exposes `fx.regime`, `fx.crawl_cover_k`, `fx.auto_devalue_step`.
  - **W2 (A12, A18):** an `econ-plan` project ledger with 9 classes (power hydro and thermal, irrigation, roads, ports, fertiliser, factories, schools, hospitals). Each class has a capital-output ratio, a gestation lag, an overrun and an FX share (its table 1.3). Commissioning raises capital, MW, irrigated land, roads, ports, seats and beds. The Plan is stated as `plan.target_gdp_share` or `plan.envelope_crore_5yr`. Financing closes in five channels (tax, a Provident Fund and bonds, banks, external credit, and monetisation capped by `plan.monetise_cap_gdp`).
  - **W3:** 12 Kerala recipes for 1963-75 (its table 3.1), export supply driven by capacity and the real exchange rate, import substitution, and era gates on the 1970s paths (malaysia_1970s 1972, korea_hci 1973, taiwan_tech 1978 and 1988). The FDI pool ramps with the Asian waves. The bridge routes `invest.scale`, `labour.train_scale` and `mfg.avail.*`.
  - **W4:** bounded productivity linked to policy: schooling (from the education core), technology import and licensing, learning by doing in manufactured exports, DFI with export discipline, infrastructure (concave), and land security (from the land core), under a frontier cap (manufacturing 4.5% a year). The bridge routes `tfp.*`.
  - **W5:** tests T1-T10 (its section 6.2) and comparator bands; `tools/plan_lookahead_10y.py` gets the three package presets.
  - **Canon for the June 1963 halt, not builds:** the package; a Provident Fund; the tax rise; a crawling peg; an FTZ (1966); IMF membership and the consortium; a tripartite wage-productivity pact. The design's outcome bands are guides, not targets | the Third Plan | Neon 2026-12-06 |

## B. Halt machinery

## C. Smaller

## D. Method
- **D1. Division restructuring study** (user, 2026-12-06; for a future year, not 1963). Split or redraw the four divisions to give minority groups more weight (for example a Malabar split, a Muslim-majority or Tamil-majority unit, and Canara's Kannada and Tulu areas).
  - First, review the code: the four divisions are hard-wired in about 67 engine files (Python and Rust) and 57 parameter files, covering seats, Senate seats, the cells, land law by division, the atlas and the registries.
  - Then a design note (`sim/design/`) with options, the cost of each and a migration path. Approved years stay on the four divisions.
  - The canon decisions are the user's.

## Status
| Item | Status |
|---|---|
