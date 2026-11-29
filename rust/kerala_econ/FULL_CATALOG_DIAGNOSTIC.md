# Full catalogue: 180-month smoke diagnostic

## 0. Milestone 6 (2026-11-29): the real 1961-12 cutover

The catalogue now boots on Core v3's 1961-12 state at its own levels (`config/kerala_full/cutover_1961.toml`,
`DEVIATIONS.md` D-93) and the two-pass calibrator (D-100). The table is the **baseline**: neutral policy, the outside
flows fixed in rupees at v3's 1961 public payroll (248) and remittances (119), peg, no productivity drift. The gate
scenarios (managed FX, trend growth, indexed flows; the East-Asia package) are in `docs/new_engine/phase6_REPORT.md`:
**Gate A 1.29x (limit 1.35x), Gate B +0.0 pp over A (limit +2.0), year-1 CPI drift +0.25% (limit 1%)**.

Acceptance: ledger 1.8e-10, HH-3 7.6e-11, no NaN, **1.41 ms a tick**.

| Month | Nom GDP | Real GDP | CPI | FX res | Debt/GDP | Invest | Unemp | Unemp ed | Projects (stalled) | Housing rel | Wage disp | Min CAR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4977 | 4977 | 1.000 | 5232 | 0.28 | 995 | 0.072 | 0.116 | 1080 (0) | 1.002 | 0.075 | 1.000 |
| 12 | 4954 | 4950 | 1.001 | 7668 | 0.28 | 824 | 0.084 | 0.154 | 1139 (0) | 1.015 | 0.075 | 0.314 |
| 24 | 5090 | 4881 | 1.037 | 12144 | 0.27 | 1225 | 0.080 | 0.195 | 1163 (0) | 1.031 | 0.075 | 0.054 |
| 36 | 5663 | 5007 | 1.114 | 15152 | 0.25 | 1415 | 0.096 | 0.229 | 1191 (0) | 1.049 | 0.075 | 0.045 |
| 48 | 6126 | 5104 | 1.175 | 17805 | 0.24 | 1561 | 0.107 | 0.246 | 1207 (0) | 1.067 | 0.075 | 0.042 |
| 60 | 6404 | 5187 | 1.207 | 19975 | 0.24 | 1678 | 0.118 | 0.261 | 1212 (0) | 1.085 | 0.075 | 0.028 |
| 72 | 6599 | 5289 | 1.219 | 21607 | 0.24 | 1761 | 0.131 | 0.277 | 1215 (0) | 1.105 | 0.075 | 0.055 |
| 84 | 6744 | 5389 | 1.223 | 22735 | 0.25 | 1848 | 0.142 | 0.294 | 1217 (0) | 1.125 | 0.075 | 0.048 |
| 96 | 6882 | 5498 | 1.224 | 22928 | 0.25 | 2167 | 0.142 | 0.310 | 1288 (0) | 1.144 | 0.075 | 0.042 |
| 108 | 7080 | 5663 | 1.224 | 23134 | 0.26 | 2242 | 0.148 | 0.326 | 1288 (0) | 1.175 | 0.075 | 0.034 |
| 120 | 7069 | 5680 | 1.222 | 23979 | 0.26 | 2294 | 0.154 | 0.339 | 1295 (0) | 1.206 | 0.075 | 0.080 |
| 132 | 7036 | 5687 | 1.218 | 25646 | 0.27 | 2030 | 0.180 | 0.357 | 1344 (0) | 1.236 | 0.075 | 0.080 |
| 144 | 6670 | 5436 | 1.214 | 29322 | 0.29 | 2221 | 0.173 | 0.366 | 1806 (0) | 1.231 | 0.075 | 0.080 |
| 156 | 6402 | 5261 | 1.206 | 31325 | 0.31 | 2649 | 0.154 | 0.376 | 2520 (2463) | 1.210 | 0.075 | 0.080 |
| 168 | 6618 | 5074 | 1.295 | 31750 | 0.32 | 1953 | 0.140 | 0.388 | 3245 (0) | 1.194 | 0.075 | 0.080 |
| 180 | 9415 | 4959 | 1.862 | 27607 | 0.25 | 6303 | 0.141 | 0.401 | 3768 (3695) | 1.171 | 0.075 | 0.080 |

Against the Milestone 5.5 run: no reserve drain (the construction FX double count is gone, D-88; the cutover runs a
BoP surplus instead), plant is replaced (D-96, D-98), housing grows (D-90), and real GDP rises 14% to year 11 instead
of staying flat. It still fails: with flows fixed in rupees growth comes only from slack, unemployment rises with the
labour force (7% -> 18%), cash-short pools under-replace freight and services, and from year 12 construction labour,
sand and freight bind, sites slow, capacity falls and prices and wages accelerate in year 15. The reserve pile-up
(5,200 -> 31,000) is the cutover's structural BoP surplus: runtime imports drift ~25% below the calibrated level.

Reproduce: `KE_YEARLY=1 cargo test --release -p econ-engine --test full_catalog -- --ignored --nocapture
full_catalog_180`; tracing aids added this milestone: `trace_capex_fx`, `trace_imports`, `trace_drift`,
`trace_import_drift`, `trace_crunch`, `trace_projects`, `trace_labour`, `trace_construction` (all `--ignored`, with
`KE_OVERLAY`, `KE_MONTHS`, `KE_GROW`).

## Milestone 5.5 run (history; placeholder cutover)

Gate: positive 15-year real GDP growth, unemployment in [5%, 16%], ledger and HH-3 <= 1e-9, no NaN. **Result: ledger
2.1e-10, HH-3 2.0e-10, no NaN, 1.55 ms a tick; real GDP 3115 -> 1339 (-57%), unemployment 10% -> 48%.** The
Milestone 5.5 rules are on (`overlay.toml`; `DEVIATIONS.md` D-76 to D-87). Outside flows as before: public payroll 400
and remittances 100 Rs lakh a month, fixed in rupees; exchange rate pegged (`fx.regime` 0, no auto-devaluation).

| Month | Nom GDP | Real GDP | CPI | FX res | Debt/GDP | Invest | Unemp | Unemp ed | Projects (stalled) | Housing rel | Wage disp | Min CAR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3115 | 3115 | 1.001 | 7006 | 0.41 | 454 | 0.099 | 0.125 | 1081 (0) | 0.999 | 0.075 | 1.000 |
| 12 | 3159 | 3112 | 1.013 | 5988 | 0.42 | 691 | 0.085 | 0.137 | 1148 (0) | 0.983 | 0.075 | 0.202 |
| 24 | 3297 | 3135 | 1.052 | 5089 | 0.48 | 514 | 0.089 | 0.166 | 1160 (0) | 0.966 | 0.075 | 0.227 |
| 36 | 3418 | 3165 | 1.083 | 5133 | 0.53 | 502 | 0.111 | 0.197 | 1151 (0) | 0.950 | 0.075 | 0.281 |
| 48 | 3508 | 3195 | 1.106 | 4900 | 0.59 | 608 | 0.129 | 0.222 | 1198 (0) | 0.935 | 0.075 | 0.309 |
| 60 | 3630 | 3264 | 1.129 | 4006 | 0.64 | 679 | 0.143 | 0.241 | 1228 (0) | 0.920 | 0.075 | 0.324 |
| 72 | 3694 | 3279 | 1.154 | 2984 | 0.69 | 723 | 0.156 | 0.258 | 1240 (0) | 0.906 | 0.075 | 0.345 |
| 84 | 3723 | 3262 | 1.193 | 2212 | 0.74 | 774 | 0.173 | 0.277 | 1242 (0) | 0.891 | 0.075 | 0.356 |
| 96 | 3917 | 3307 | 1.307 | 1791 | 0.76 | 729 | 0.201 | 0.319 | 1311 (0) | 0.877 | 0.075 | 0.382 |
| 108 | 4217 | 3303 | 1.511 | 1495 | 0.75 | 640 | 0.228 | 0.362 | 1438 (0) | 0.862 | 0.075 | 0.400 |
| 120 | 4616 | 3218 | 1.850 | 853 | 0.72 | 432 | 0.249 | 0.406 | 2055 (0) | 0.847 | 0.075 | 0.410 |
| 132 | 4328 | 2588 | 2.394 | 493 | 0.81 | 179 | 0.279 | 0.457 | 2806 (0) | 0.831 | 0.075 | 0.407 |
| 144 | 4848 | 2356 | 3.255 | 423 | 0.78 | 99 | 0.316 | 0.513 | 3540 (0) | 0.812 | 0.075 | 0.359 |
| 156 | 6396 | 2411 | 4.601 | 376 | 0.65 | 180 | 0.348 | 0.570 | 4163 (0) | 0.793 | 0.075 | 0.324 |
| 168 | 6602 | 1896 | 6.695 | 59 | 0.71 | 39 | 0.376 | 0.616 | 4745 (0) | 0.775 | 0.075 | 0.361 |
| 180 | 6323 | 1339 | 9.993 | 0 | 0.82 | 30 | 0.475 | 0.659 | 4665 (0) | 0.756 | 0.075 | 0.281 |

What changed against section 2 (the Milestone 5 run):
- Opening scale is lower (nominal GDP 3115, was 5476): value-added ICORs halve the plant, so the replacement and
  machinery demand the calibrator sizes the economy to is smaller. K/VA 3.49, replacement 13.7% of value added.
- Years 1-8 hold: no shortage cascade, no stalled-project pile-up, reserves fall slowly (7006 -> 1791 by month 96).
- Two engine faults found by the run and fixed: the zero opening sales EMA of imported goods (D-78) and hard
  upkeep inputs in services and freight (D-77). One design fault found and switched off: bank bonds as dead
  liquidity (D-85). One data fault fixed: every pool on one bank (D-79).

Why it still fails (cause chain, not tuned):
1. **No growth source.** Real GDP is flat in years 1-8 (+6%) while the labour force grows 2.2% a year, so
   unemployment rises from the first year. Output is demand-led; the outside flows are fixed in rupees, so real
   outside demand shrinks with inflation. Books grow about 1% a year, shifting toward capital-heavy recipes.
2. **The balance of payments under the peg.** Imported machinery for projects (industrial fx share 0.28) takes
   ~160-180 a month against a goods surplus of ~40 plus remittances of 100. Cover falls below 6 months by year 7.
3. **Licences, then prices.** Under 6 months the licence ramp cuts consumer, then capital, imports; shortages and
   cost-push pricing (weight 0.75) with wages tracking prices accelerate inflation; exports fall under the peg;
   reserves reach 0 at month 180.

Settings tried (all fail the gate): crawling peg (`fx.regime` 1: reserves recover, but real GDP still falls to 2861 and
unemployment reaches 42%); float (`fx.regime` 2: the 21-month opening cover appreciates the rupee and kills exports);
auto-devaluation; a reserve hard floor; bond liquidity 0.25-1.0 (credit boom and inflation); growing outside flows
(payroll indexed with 2.5% a year more posts, remittances +4% a year: demand outruns supply, inflation). These are
calibration and policy choices for the user (`DEVIATIONS.md` D-87).

Reproduce: `KE_YEARLY=1 cargo test --release -p econ-engine --test full_catalog -- --ignored --nocapture
full_catalog_180`; variants: `KE_OVERLAY='<toml>' ... full_catalog_overlay_years` (add `KE_GROW=1` for growing flows).

## Milestone 5 run (history)

The research catalogue `config/kerala_full/` (82 goods, 91 recipes, 70 of them open in 1961, 16 construction archetypes,
12 labour divisions, 7 world regions, 76 taluks) booted and run for 180 months from the 1962 cutover, with labour,
construction and the taluk layer on (`overlay.toml`). Every figure is a **diagnostic of placeholder data, not an estimate
of Kerala**: capacities, inventories and opening incomes are solved at boot by `econ-engine/src/calibrate.rs`; companies,
banks, cells and the outside flows are placeholders.

Reproduce (release build):

```
cargo test --release -p econ-engine --test full_catalog -- --ignored --nocapture full_catalog_180
```

`KE_YEARLY=1` prints every year. Outside flows: public payroll 400 and remittances 100 Rs lakh a month (`cells.toml`).

## 1. Acceptance

| Check | Limit | Result |
|---|---|---|
| Ledger row error, max over 180 months | <= 1e-9 | **2.1e-10** |
| HH-3 household reconciliation, max | <= 1e-9 | **2.4e-10** |
| Non-finite values in outputs | none | **none** |
| Release time per tick | | **1.57 ms** (three runs: 1.56 to 1.58) |

The smoke test `full_catalog_180_month_smoke` asserts the first three.

## 2. Macro trajectory

Rs lakh a month. Debt/GDP is public debt over annualised nominal GDP. Projects are construction projects under way
(stalled in brackets). Housing rel is housing services over the cutover. Min CAR is the weakest unmerged bank.

| Month | Nom GDP | Real GDP | CPI | FX res | Debt/GDP | Invest | Unemp | Unemp ed | Projects (stalled) | Housing rel | Wage disp | Min CAR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5476 | 5467 | 1.000 | 6761 | 0.37 | 1519 | 0.070 | 0.101 | 1031 (0) | 0.999 | 0.075 | 1.000 |
| 12 | 5488 | 5306 | 1.023 | 3981 | 0.37 | 1000 | 0.095 | 0.143 | 1131 (0) | 0.987 | 0.075 | 0.231 |
| 24 | 5373 | 5106 | 1.054 | 4470 | 0.38 | 814 | 0.123 | 0.200 | 1189 (0) | 0.975 | 0.075 | 0.179 |
| 60 | 5611 | 5010 | 1.160 | 6677 | 0.43 | 1018 | 0.209 | 0.322 | 1216 (0) | 0.939 | 0.075 | 0.196 |
| 120 | 3561 | 3067 | 1.208 | 5704 | 0.97 | 303 | 0.395 | 0.548 | 2261 (2247) | 0.866 | 0.075 | 0.499 |
| 180 | 2535 | 2094 | 1.392 | 4077 | 1.77 | 573 | 0.531 | 0.659 | 6349 (6296) | 0.766 | 0.075 | 0.547 |

The opening scale is plausible (real Kerala SDP 1960-61 was about Rs 550 crore a year, some 4,600 lakh a month). The
economy then **shrinks**: real GDP -8% by year 5, -44% by year 10 and -62% by year 15. Unemployment rises from 7% to 53%.
The yearly series shows when it breaks:

| Year end | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Real GDP | 5306 | 5106 | 4991 | 4978 | 5010 | 4292 | 3927 | 3903 | 3525 | 3067 | 2634 | 2330 | 2229 | 2143 | 2094 |
| Stalled projects | 0 | 0 | 0 | 0 | 0 | 0 | 1385 | 1 | 1982 | 2247 | 3093 | 3881 | 4723 | 5509 | 6296 |

## 3. Goods flags

Flags: year-1 mean fill below 0.70, year-1 price drift beyond ±30%, or inventory up threefold by month 180.

| Good | Year-1 fill | Price m12 / base | Price m180 / base | Inventory m12 | Inventory m180 | Flags |
|---|---|---|---|---|---|---|
| petrochem_plastics | 1.00 | 0.66 | 0.32 | 133.9 | 108.4 | price |
| prawns_crustaceans | 1.00 | 0.62 | 0.18 | 105.0 | 14.2 | price |

Two of 82 goods are flagged. **Year 1 is clean on fill.** The shortages come later; by month 84 the list runs to coir, sand,
craft goods, dwellings and most services (section 4).

- **petrochem_plastics** (no 1961 maker; wholly imported): the import rule lets home stock reach demand plus the buffer
  before substitution imports fall. An import-only good therefore holds about two months' stock against a one-month
  target, and the inventory gap pushes its price down without limit. **Engine fault, not fixed** (E-1 below).
- **prawns_crustaceans** (exportable, Kerala 8.5% of world supply): home supply runs ahead of home use and world demand,
  so the price slides. A calibration question: the catalogue gives no opening export share, and `cet_share0` is the
  0.2 default.

## 4. Why the run shrinks (cause chain, for the next design round)

1. **Replacement is under-funded from month 1.** The SME pool holds most plant: book value 354,000 Rs lakh, about
   5.4 times annual GDP, because the catalogue's ICOR is applied to gross output. Its replacement need is about 1,350 a
   month, some 25% of GDP. Its capital spending is 270-540 (own funds are often 0 after the cash buffer and the
   committed pipeline; bank term credit is about 150-400). Plant therefore shrinks about 1.5% a year (all capacity
   -6.5% in four years), while the labour force grows. **Calibration, not an engine fault:** the ICOR basis, the opening
   firm deposits (9,000, placeholder) and bank room are catalogue and placeholder data.
2. **Shortage cascades through thin Leontief inputs.** One example: the textile mill runs at 120-127% of its plant.
   Handloom draws cloth only from opening stock (a stage cut of a storable cycle), so it starves. Then craft goods fail,
   then the sand quarry (4% craft input), then every building good, then the schools, hospitals, public administration
   and rent recipes, which use building goods as current inputs. The Onam month (September demand pulse) sets off each
   cascade: years 4, 7, 9 and 11.
3. **Stalls then pile up.** After a stall a project's crew is cut to `overhead_burn_rate` (0.25) against
   `stall_threshold` (0.20). It restarts only when the material fill is at least 0.8, so in a chronic shortage most
   projects stay stalled, and the unpaid value stays committed.

Points 1 and 2 are catalogue and calibration questions: the ICOR basis, the opening financial positions, and whether
building goods and 4% craft items belong in the Leontief inputs of service and quarry recipes. Point 3 is an engine
rule that works as designed, but its two parameters interact. Neither was tuned here (user instruction: only true engine
faults in this build).

## 5. Faults found and fixed by this run

| Id | Where | Classification | Fault | Fix |
|---|---|---|---|---|
| S-1 | `catalog.rs` | Loader | `[[service_structure]]` and the underwriting leverage keys have no engine counterpart; boot failed | Dropped at load (companies carry `max_leverage`) |
| S-2 | `catalog.rs` | Loader | Later-era options (thermal power, LNG) inside 1961 CES groups had equal weight. Grid power and fertiliser waited on goods nobody could supply. GDP fell to 16 in year 1 | Late options get weight 0 until they unlock; the group's units use the open options' mean price |
| S-3 | `catalog.rs` | Loader | Importable goods with no 1961 maker (vehicles, machinery, pharma, plastics, apparel, gloves, ships) were given the 10% default import share, so 90% of their demand was never met. Freight stopped, and with it 30 recipes | Such goods open wholly imported (`armington_share0` and `max_deficit_import_share` 1) |
| S-4 | `calibrate.rs` | Engine fault (this build) | Opening stocks were set on home output, so imported inputs opened at zero stock | Stocks on home use |
| S-5 | `calibrate.rs` | Engine fault (this build) | Port demand from trade was missing from the calibrated port capacity (port ratio 0.43 in month 1) | Imports and exports in port units are added to the port good's use |
| S-6 | `compile.rs` | **Engine fault** | An unstorable input was lagged only when *every* producer ran at or after its user. A good with a second producer at an earlier stage (port handling: the 1961 port and a later container terminal with zero plant) gave the user an empty pool, and the steel mill never ran | Lagged when *any* producer runs at or after the user |
| S-7 | `econ-engine` `lib.rs` | **Engine fault** | Import planning compared demand, which includes this month's inputs, with home supply left *after* those inputs were drawn: inputs were counted twice | Home supply before the month's draws |
| S-8 | `works.rs` | **Engine fault** | Cold start of the construction pipeline. Plant depreciates from month 1, but replacement projects finish only after their 12-48 build months, and the cutover had none under way. Capacity fell by the depreciation of a whole build time, and construction goods glutted (cement stock x3) | `construction.seed_pipeline` (default on) opens the cutover with one vintage a month of each company's replacement and of households' houses over each build time, part done and part paid (the past spending posts nothing) |
| S-9 | `gen_kerala_full.py` | Catalogue bug (F-12) | The SME pool had `can_expand_recipes = []`, so most plant could never be expanded | The pool can expand every unowned 1961 recipe |

## 6. Engine faults found but not fixed

- **E-1 Import-only goods hold double stock.** `econ-world::import_plan` displaces substitution imports only when home supply
  exceeds full demand plus the buffer. For a good with import share 1 the stock settles near two months against a
  one-month target, and the price slides (petrochem 0.32 by month 180). The general fix, a glut beyond the home-served
  part of demand (`home - (1 - share) x demand - buffer`), changes the starter fixture's trade and breaks two Phase 4
  tests (capacity growth, sovereign debt). It needs a decision before those tests are re-baselined.
- **E-2 Single-recipe expansion of the pool.** `econ-firms::desired` expands one recipe a month per company. The pool
  stands for many firms; letting each of its recipes expand on its own pull gave the same result on this run (funding
  binds, section 4.1) and broke three Phase 4 tests, so it was reverted. Kept as a design question.
