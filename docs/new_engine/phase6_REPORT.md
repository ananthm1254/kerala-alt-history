# Milestone 6 report: the real 1961-12 cutover, directives, ensembles and the Core v3 modes

Branch `exp/core-v3`, built on Milestone 5.5 (`e2fc9e43`). Changes from the spec are logged in
`rust/kerala_econ/DEVIATIONS.md`, D-88 to D-105. **Result in one line: every deliverable is built and tested, and the
year-1 CPI gate is met (+0.25%). The two 180-month growth gates are NOT met.**

## 1. Gates

| Gate | Limit | Result | Met |
|---|---|---|---|
| Year-1 CPI drift on the real 1961-12 cutover | within ±1.0% | **+0.25%** (`test_cutover_1961_year1_cpi_drift`) | yes |
| Gate A, managed FX: real GDP month 180 over month 1 | ≥ 1.35 | **1.285** (peak 1.34 in year 13) | no |
| Gate A: unemployment | in [5%, 16%] | 6.9% to 13.4% | yes |
| Gate A: no runaway inflation | (taken as CPI yoy ≤ 15%) | 15.5% in year 3, **28.8% in year 15** | no |
| Gate A: ledger, HH-3 | ≤ 1e-9 | met every month | yes |
| Gate B: growth over Gate A | ≥ +2.0 pp a year | **+0.00 pp** (1.69% a year both) | no |
| Gate B: unemployment | ≥ 3% | 6.7% minimum | yes |
| Rigid peg stress (no auto-devaluation) | flags `fx_cover_crisis` cleanly | never reaches a crisis (structural BoP surplus); no NaN, no zero GDP | flag not reached |
| Ensemble: 30 seeds x 60 months on `kerala_full` | < 3.0 s, deterministic p10/p50/p90 | 0.35 s in Rust, 0.8 s from Python with the boot; identical on rerun | yes |
| `econ_rs.mode` 0 bit identity, 60 months, plain and shocks seed 7 | identical to the pre-change engine | identical on 17 series, every month | yes |
| `econ_rs.mode` 2: 24 months live with politics, legislature, government, demography and halts; snapshot and resume | runs; resume bit for bit | yes | yes |

The gates are diagnostic tests in `crates/econ-engine/tests/milestone6.rs`, `#[ignore]`d because they fail; run them with
`cargo test --release -p econ-engine --test milestone6 -- --ignored --nocapture gate_`.

### Gate A scenario

Neutral 1961 policy, managed FX (`fx.auto_devalue_on` 1), and the trend assumptions of a growing economy: productivity
drift (`[lever_drift]` on `prod.tfp.*`: agriculture, manufacturing and utilities 2% a year, services 1.5%), firms
expecting 2% market growth (`firms.trend_growth_annual`, D-95), public posts +2.2% a year with the pay bill indexed
(`pub.employment_growth_annual`), remittances +4% a year. These are scenario settings in the test, not baseline values.

| Month | Real GDP | CPI | CPI yoy | Unemp | Cover (months) | FX reserves | Investment |
|---|---|---|---|---|---|---|---|
| 1 | 4992 | 1.000 | 0.000 | 0.072 | 5.3 | 5231 | 1011 |
| 12 | 5006 | 1.001 | 0.001 | 0.080 | 9.9 | 7740 | 842 |
| 24 | 5015 | 1.071 | 0.070 | 0.071 | 13.6 | 12213 | 1327 |
| 36 | 5177 | 1.229 | 0.148 | 0.084 | 15.2 | 14720 | 1520 |
| 48 | 5308 | 1.367 | 0.112 | 0.090 | 16.7 | 16992 | 1793 |
| 60 | 5446 | 1.458 | 0.067 | 0.094 | 17.7 | 19618 | 2062 |
| 72 | 5614 | 1.508 | 0.035 | 0.096 | 18.2 | 22273 | 2303 |
| 84 | 5783 | 1.538 | 0.019 | 0.098 | 18.6 | 24408 | 2484 |
| 96 | 5966 | 1.560 | 0.015 | 0.100 | 18.4 | 25954 | 2625 |
| 108 | 6198 | 1.613 | 0.034 | 0.097 | 16.7 | 25904 | 2996 |
| 120 | 6405 | 1.690 | 0.047 | 0.101 | 15.9 | 25196 | 3097 |
| 132 | 6621 | 1.757 | 0.040 | 0.108 | 14.9 | 24267 | 3233 |
| 144 | 6629 | 1.796 | 0.022 | 0.124 | 13.3 | 22747 | 3456 |
| 156 | 6683 | 1.811 | 0.008 | 0.125 | 13.6 | 21825 | 3178 |
| 168 | 6602 | 1.857 | 0.026 | 0.107 | 11.7 | 19506 | 4863 |
| 180 | 6414 | 2.358 | 0.269 | 0.105 | 5.3 | 10661 | 3542 |

### Gate B: Gate A plus the East-Asia package

FDI on with a free-trade zone and tax holiday (`fdi.endo_on`, `fdi.ftz`, `fdi.tax_holiday`), the Malaysian path opened
by directive in month 12 (`UnlockPath malaysia`), the investment pull raised a fifth (`invest.scale` 1.2), and a
Rs 200 lakh, 48-month hydro project for the power board each January (`AddFacilityProject`).

| Month | Real GDP | CPI | CPI yoy | Unemp | Cover (months) | FX reserves | Investment |
|---|---|---|---|---|---|---|---|
| 1 | 4995 | 1.000 | 0.000 | 0.072 | 5.3 | 5233 | 1015 |
| 12 | 5011 | 1.001 | 0.001 | 0.080 | 9.9 | 7873 | 871 |
| 24 | 5027 | 1.079 | 0.078 | 0.070 | 13.6 | 12385 | 1365 |
| 36 | 5186 | 1.245 | 0.155 | 0.083 | 15.3 | 14934 | 1571 |
| 48 | 5318 | 1.390 | 0.116 | 0.089 | 17.0 | 17339 | 1856 |
| 60 | 5452 | 1.485 | 0.068 | 0.093 | 18.3 | 20338 | 2137 |
| 72 | 5624 | 1.537 | 0.035 | 0.095 | 19.1 | 23193 | 2397 |
| 84 | 5798 | 1.567 | 0.020 | 0.095 | 19.5 | 25500 | 2597 |
| 96 | 5987 | 1.592 | 0.016 | 0.098 | 19.7 | 27265 | 2714 |
| 108 | 6213 | 1.644 | 0.033 | 0.095 | 18.2 | 27598 | 3097 |
| 120 | 6415 | 1.720 | 0.046 | 0.100 | 18.0 | 27484 | 3197 |
| 132 | 6617 | 1.789 | 0.040 | 0.106 | 17.8 | 27400 | 3322 |
| 144 | 6629 | 1.830 | 0.023 | 0.121 | 16.7 | 26984 | 3577 |
| 156 | 6679 | 1.846 | 0.009 | 0.122 | 17.8 | 27036 | 3255 |
| 168 | 6625 | 1.908 | 0.034 | 0.103 | 16.8 | 26106 | 3902 |
| 180 | 6422 | 2.458 | 0.288 | 0.107 | 9.5 | 17303 | 3304 |

Growth 1.69% a year in both: the package moves almost nothing. The FDI pool (`fdi.global_pool` 120 a month for the
world, of which Kerala wins a share) and a Rs 25 lakh first plant per unlocked recipe are small against a Rs 5,000 lakh
monthly economy, and Gate A's own limits (below) bind both runs alike.

### Why the gates fail (cause chain, not tuned away)

1. **A structural balance-of-payments surplus.** Pass 2 puts opening imports at v3's 1,181 a month, but runtime imports
   drift about 25% below that within a year (home makers displace part of them; construction demand eases), while
   exports grow with world demand and remittances by 4% a year. Reserves rise from 5,200 to 26,000 (cover 5 -> 19
   months). Under the peg that is base money: credit and demand outrun supply, which drives the 15% inflation of years
   2-4. The same surplus is why the rigid peg never reaches a cover crisis.
2. **Growth is demand-led and capacity-limited at the same time.** Real output rises only while slack remains. Pools
   that are short of cash (trade and logistics, private services) cannot fund replacement: the bank room is capped by
   the capital rule and the 18% credit-growth ceiling. Freight capacity erodes about 6% a year from year 8.
3. **The year-12-15 crunch.** Construction labour and materials (sand, freight) bind, sites slow, plant is not
   replaced, capacity falls 10% in two years, and shortages pass into prices and wages (the general labour pool's
   wages follow prices at 0.7 plus a tightness term). CPI accelerates in the last year.

Faults the gate runs found and fixed on the way (all logged): the construction FX double count (D-88), dividends paid
before depreciation (D-96), placeholder buffer-stock targets (D-97), cash hoarding (D-98), freight shortfalls stopping
every site (D-99), import goods not restocking and exportables' stocks on the wrong base (D-100), and a household
reconciliation bug in crises (D-101).

### What would move the gates (calibration and policy choices, for the user)

- The import level: either solve the Armington shares to v3's imports *by group* (the pass now scales one factor for
  all goods) or let pass 2 refine against month-12 rather than month-1 imports. This is the largest single lever
  (cause 1).
- Sterilisation or a reserve target: an RBK rule that sells bonds as reserves pile up, or a crawl that appreciates on
  a cover above target (the crawl regime now follows only the inflation gap).
- Bank capital and credit: the 0.11 capital floor (D-94) and the 18% credit ceiling (D-89) are guesses; a higher
  capital floor lets cash-short pools replace plant.
- The labour wage rule for construction trades and quarry supply (`sand_agg_laterite` is supply-led with no
  investment response).

## 2. Deliverables

1. **Cutover export v2 and the two-pass calibrator** (D-93, D-100). `tools/export_econ_rs_cutover.py` writes
   `rust/kerala_econ/config/kerala_full/cutover_1961.toml` from `sim/core_v3_out/state_1961-12.pkl` at v3's levels:
   22.9 million persons in 450 cells, income 6,481 and money 14,325 a month, reserves 5,182, and the 13-sector targets.
   Pass 1 sizes supply to demand at base prices; pass 2 solves export and import shares to v3's and rescales the opening
   to the engine's own first month. Year-1 CPI drift +0.25%.
2. **Directives** (D-102): `SpawnCompany`, `AddFacilityProject`, `Nationalise`, `UnlockRecipe`, `UnlockPath` in
   `MonthlyInput.directives`, from Python as dicts (`{"kind": "UnlockPath", "path_name": "malaysia"}`). Tested:
   `test_unlock_path_malaysia` (no glove output while locked; output after gestation; imported intermediate inputs;
   the unlock survives a snapshot), `test_spawn_and_nationalise_directives` (a spawned foreign company and a boot
   company nationalised with compensation, paid once; a bad directive leaves the engine as it was).
3. **Ensembles** (D-103): `kerala_econ.run_ensemble(config_dir, overlay_toml, monthly_inputs, seeds)` with rayon and
   the GIL released; built with `maturin develop --release` into `C:\Users\anant\kerala-econ-venv` and unzipped to
   `rust/kerala_econ/target/pymodule` for the sim's Python.
4. **`econ_rs.mode`** (V3-287, D-104) in `sim/policy/params/core_v3.yaml` (CRLF kept; 5 lines added). 0 is the default
   and never imports the module; `econ_rs.on` 1 still works as mode 1. Mode 1 adds the Rust month and a parity block to
   the record; `tools/econ_rs_parity_report.py` writes `rust/kerala_econ/PARITY_SHADOW.md`. Mode 2 runs the Rust month
   right after v3's economic cores and makes it of record for `m["cpi"]` (v3's index level times Rust's), `cover`,
   `unemp_rate`, `unemp_ed`, `gdp`, `poverty`, the devaluation halt, `sec.output`, `sec.price` and `cells.cons`; v3's
   economic cores keep running as scaffolding on their own copy, and v3's ledger keeps its books (the Rust ledger is
   in `sc["econ_rs_ledger"]`).

## 3. Shadow parity (mode 1, 1962-63, seed 1962)

| Series | v3 mean | Rust mean | Rust / v3 - 1 | Largest month gap |
|---|---|---|---|---|
| GDP (Rs lakh a month) | 6444 | 4951 | -0.227 | 0.418 |
| CPI (1961-12 = 1) | 1.006 | 1.033 | +0.027 | 0.093 |
| Unemployment | 0.099 | 0.077 | -0.214 | 0.297 |
| Cover (months of imports) | 3.22 | 10.86 | +2.418 | 4.600 |
| Poverty | 0.485 | 0.241 | -0.496 | 0.632 |
| Exports | 1194 | 1056 | -0.115 | 0.377 |
| Imports | 1375 | 821 | -0.394 | 0.557 |

Rust's economy is about a fifth smaller than v3's in value added (the catalogue's value-added shares and demand system
differ; value added is reported against v3, not forced) and imports a good deal less, so its cover runs high. Poverty
and cover are measured differently by the two engines (v3: its consumption poverty line and a three-month import
window; Rust: the standard-of-living floor and its own import average), so those gaps are partly definitional.
Prices track within 3% over two years. Full table: `rust/kerala_econ/PARITY_SHADOW.md`.

## 4. Tests

- Rust: `cargo test --release --workspace`: **57 passed** (the 53 earlier ones unchanged, 4 new in `milestone6.rs`:
  cutover CPI drift, the Malaysian path, spawn and nationalise, the 30 x 60 ensemble); 32 ignored (tracing aids and
  the three gate diagnostics).
- Python: `sim/tests/test_core_v3_econ_rs.py`: **11 passed** (the 5 earlier ones; mode 0 bit identity plain and with
  shocks against `tests/data/econ_rs_mode0_ref.json`, written by the pre-change code; mode 1; mode 2's 24-month
  handshake and resume; switching mode 2 back to 0; the ensemble).
- A wider v3 sample (econ, cut, government, fixes, demography, growth, bank, FDI: 47 tests) gives the same result before
  and after the change: 45 passed, 1 xfailed, and 1 failure that was already there
  (`test_banks_reserves_follow_deposits_by_open_market_operations` fails on `e2fc9e43` too).
- Release time per tick on `kerala_full`: 1.41 ms; ledger 1.8e-10, HH-3 7.6e-11 over 180 months.

Python: the sim's tests ran under `C:\Users\anant\kerala-alt-history\.venv` (the repo's own venv; the OneDrive path in
the brief no longer exists). `C:\Users\anant\kerala-video\.venv` has no pytest.
