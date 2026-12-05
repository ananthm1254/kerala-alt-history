# Milestone 9C report: mode-2 Treasury reconciliation, the last dated levers, the 1962-75 backtest and the stress suite

Branch `exp/core-v3`, on Milestone 9B (`e099e2ac`). Deviations D-171 to D-176 in `rust/kerala_econ/DEVIATIONS.md`. Snapshot tag stays
`KE15` (no `EconState` field changed).

**In one line:**
- The +380 lakh a month gap between the Rust Treasury and v3's is reconciled head by head and aligned: 1962 net lending is -212
  against v3's -246.
- Every dated economic lever v3 moves in 1962-71 now reaches the engine; `econ_rs.strict` 1 runs ten years with no stop.
- Four 9B mirror and feed faults are fixed:
  - recorded world prices never reached the engine;
  - neither did automatic devaluation;
  - hartal lost days arrived as zeros;
  - militancy was not fed.
- The reserve pile-up is gone. The stagnation is not.
- The 1962-75 backtest keeps its books every month and shows the oil shock. It is too inert on the 1964-66 food-price shock.
- Five adversarial stress tests pass.

## 1. Results

| # | Check | Limit | Result | Met |
|---|---|---|---|---|
| 1 | `cargo test --release --workspace` | 0 failed | 97 passed (92 + 5 new in `milestone9c_stress.rs`), 0 failed | yes |
| 2 | `pytest -q sim/tests/test_core_v3_econ_rs.py` | all pass | 26 passed (22 + 4 new), 190 s | yes |
| 3 | Mode 0 bit-identical, 60 months, plain and shocks seed 7 | `==` | the 9B reference tests (`test_mode0_bit_identical_60m`, `test_mode0_is_bit_identical_to_the_pre_change_engine`) pass with the new levers in `core_v3.yaml` | yes |
| 4 | 1962 mode-2 `gov_nl` | within ±50 of v3's -246 | **-212** (9B: +134) | yes |
| 5 | `RS-ledger`, `RS-HH-3` on every mode-2 month | ≤ 1e-9 | worst 5.9e-10 and 1.6e-10 over 168 months | yes |
| 6 | `econ_rs.strict` 1, ten-year neutral run | no unmapped lever | none (9B: seven) | yes |
| 7 | Five stress tests (`milestone9c_stress.rs`) | pass | 5 passed | yes |

## 2. Part 1: the Treasury, the levers and the ten years

### 2.1 The 1962 Treasury, head by head (`tools/recon_treasury_1962.py`; Rs lakh a month, 1962 mean)

| Head | Core v3 (mode 0) | Rust 9B (unaligned) | Rust 9C (aligned) |
|---|---:|---:|---:|
| Public wages | 246.2 | 248.5 | 246.4 |
| Transfers (pensions, fund releases: T0) | 110.4 | 4.1 | 101.9 |
| Purchases + Plan (v3 `gov_purchase` 193.1 + `investment:treasury` 119.3) | 312.4 | 199.7 (goods 175.1 + works 24.6, of a 266.8 envelope) | 213.9 (186.9 + 27.0, of 294.9) |
| Ration: procurement + imports | 521.2 | 292.9 | 290.2 |
| Interest | 33.0 | 92.1 | 91.0 |
| Foreign services | 3.6 | - | - |
| **Spending** | **1,226.8** | **835.3** | **943.4** |
| Ration sales | 530.9 | 236.5 | 236.5 |
| Household direct tax | 69.1 | 124.2 | 70.7 |
| Sales tax | (in indirect: 72.4) | 229.7 | 76.9 |
| Customs / tariffs | (100.7) | 96.9 | 115.0 |
| Excise (abkari) | (41.3) | 41.0 | 39.6 |
| Other indirect + land + state enterprises / corporation tax + state dividends | (159.2 + 9.3 + 9.2) | 215.2 + 25.8 | 161.6 + 30.7 |
| **Revenue** | **981.1** (cash 980.7 with the one-month lag) | **969.6** | **731.4** |
| **Net lending** | **-246.0** | **+134.2** | **-212.0** |

**Where the +380 came from**
- Taxes: +283.
  - The Rust sales tax falls on every consumer good: 230 lakh a month against v3's 72, which is levied only on the taxed goods.
  - Household tax is 124 against 69.
  - Corporation tax and state dividends are 241 against v3's residual heads, 178.
- Transfers: +106. The Rust Treasury had no head for v3's T0.
- Purchases and Plan: +113. The envelope is 4% of GDP, about 267 a month, and the Treasury delivers about 200 of it.
- Interest: -59. The Rust banks open with 15,549 lakh of government bonds, against v3's market loans of about 2,500.
- The ration's net cost: -66.

**The brief's four suspects**
- (a) T0, G_purch0 and Plan0 were indeed missing or short.
- (b) Excise is **not** double counted: Rust 41 against v3 41.
- (c) Aid loans are below the line in both engines: `ext_aid_loan` 56.7 is financing, not revenue.
- (d) `plan.scale` and `plan.next.*` were not mirrored. They are now (D-172), but neither moves before 1963-08.

**The alignment (D-171, Core v3 levers `econ_rs.align.*`, switch `econ_rs.align.on` 1)**
- The bridge scales the Rust tax levers to v3's calibrated 1961 yields:
  - sales x0.315;
  - household tax x0.556;
  - corporation tax x0.706.
- It sets the Plan envelope to x1.1.
- `plan2` pays v3's T0 transfers rule through the Rust Treasury.
- The cover reads convertible imports only (`fx.cover_excl_settled`).
- **Left as they are:** the interest bill and the ration's net cost, which offset the purchases still under v3's. The interest
  needs the Rust banks' opening bond stock, a 9D item.

### 2.2 The levers (D-172, D-173)

**Mapped**
- `ration.quantity x ration.coverage x ration.oz_day/6` goes to `ration.qty_per_ae`:
  - 1964-11: x1.5;
  - 1966-01: x1.5 x 4.25/6.
- `ration.wheat_allot` uses v3's own wheat rule, with `ration.wheat_aid_share`, and goes to a new engine pair:
  - `ration.inkind_share`: grain entering the ration stock before households draw on it;
  - `ration.inkind_aid_share`: the PL 480 share, free; the rest is paid abroad.
- `credit.rate_ceiling` goes to `bank.rate_cap`.
- `plan.scale` and the plan after the Second go to a new engine lever, `plan.scale`.

**V3-only:** `credit.proj.share`, `bank.branch_growth`, and `fdi.lakh_pa` while `fdi.endo.on` is 1.

**9B faults found and fixed**
- **Recorded prices and auto-devaluation never reached the engine.** v3's `world.recorded_prices` and `dev.auto` are 1 from
  the cutover, the `kerala_full` defaults are 0, and the `set` rule only sends levers that move. A new rule, `switch`, sends v3's
  value whenever it differs from the Rust default.
- **Hartal losses were fed as zeros.** `hartals_core` runs after the Rust month, so `sim.m["hartals"]` was empty in mode 2. The
  engine now gets last month's losses.
- **Militancy now reaches the engine.** `LabourInput.union_militancy` is hartal days above their normal plus the strike
  reputation above its normal, each as a share (ASSUMPTION). The FDI strike reputation reads the lost days.

### 2.3 The ten years (`tools/trace_mode2_10y.py`; neutral 1962-71, annual means)

| Run | Real GDP, 1971 / 1962 | Unemployment, 1971 | Cover, 1971 (months) | Poverty, 1971 | Approval, 1971 | gov_nl, 1971 |
|---|---:|---:|---:|---:|---:|---:|
| 9C, aligned | 1.138 | 19.2% | 4.1 | 0.374 | 0.246 | -219 |
| 9C, `econ_rs.align.on` 0 | 1.114 | 21.4% | 28.5 | 0.604 | 0.233 | +248 |
| 9B (report) | 1.14 | 20.2% | 29.3 | - | 0.238 | - |

- **The reserve pile-up disappears.** The Treasury no longer runs a surplus that cuts imports.
- **Poverty falls about 20 points:** households keep the excess tax.
- **The stagnation does not move:** 1.14x in ten years, unemployment 10% to 19%.
  - 1964 is a -8% year in both runs: the 0.88 monsoon and the 1963-65 monetary steps.
  - The cause sits in the labour market and investment, not the Treasury.
  - Gate A's standalone 1.57x in 15 years points at what v3 feeds the engine: the labour and payroll feeds, and remittances flat
    at v3's rule.
  - This is the first 9D item.

### 2.4 Cover denominator and the 9A.5C carry-forward (shadow parity, `econ_rs.mode` 1, 1962-63)

| Variant (`tools/econ_rs_parity_report.py --patch ...`) | Cover v3 | Cover Rust | Gap | GDP gap | CPI gap | Imports gap |
|---|---:|---:|---:|---:|---:|---:|
| As in 9A.5B/9B | 3.22 | 5.69 | +79% | -2.1% | +0.1% | -6.6% |
| `fx.cover_excl_settled=1` (v3's convertible denominator) | 3.22 | 6.07 | +91% | -2.1% | +0.1% | -6.6% |
| + `world.recorded_prices_on=1` | 3.22 | 5.93 | +87% | -2.2% | +0.1% | -5.6% |

**v3's denominator is restored** in mode 2: the cover's import bill leaves out the rupee-settled India rice. It **widens** the
shadow gap, because Rust's cover is high on the numerator (reserves), not the denominator.

**The carry-forward items, checked**
- **Recorded prices barely move 1962-63.** They are now on in mode 2.
- **The Second Plan's works under construction at the cutover** (v3 `works.on`: electric steel, Walayar cement, the Cochin zone):
  - `kerala_full` seeds no construction projects at the cutover, so their machinery imports are absent;
  - this is part of the calibrator's saturated machinery group, 96 against 175.
- **Foreign plantation ownership:**
  - `plantations_spices_pool` is 100% domestic, so no profit is repatriated;
  - the 1961 foreign (sterling) share of the tea and rubber estates needs a sourced figure before it goes in.
- Both stay open for 9D.

## 3. Part 2: oil series and the 1962-75 backtest

- **`sim/data/manual/world_oil_1960_1980.csv` (D-176):**
  - FRED WTI (WTISPLC) to Sep 1973;
  - then an ESTIMATE on the Arabian Light posted-price steps (3.01 to 5.12 on 16 Oct 1973, 11.65 from 1 Jan 1974), +9% to
    end 1978, then WTI's 1979 path;
  - refined fuels 0.35 + 0.65 x crude (ASSUMPTION);
  - the World Bank Pink Sheet monthly file returned 404: replace the estimate with it when it can be read.
- **`world_history_1960_1980.csv`** now carries both goods; its other columns are unchanged.
- **`tools/backtest_econ_rs_1962_1975.py`** writes `rust/kerala_econ/BACKTEST_1962_1975.md`: 168 months in 26 s, no unmapped
  lever.

**The backtest, in short**
- The books hold every month.
- Oil: crude 3.9x from 1972 to 1974, imports 2.6x, CPI inflation 1% to 5-6%.
- 1964 brings the import-licence squeeze, with cover at 2.4-2.9 months.
- **Too inert:**
  - CPI 1964-70 is +20% against the record's +53%;
  - the 1964-66 rice price is +7%, the record a food-price shock;
  - poverty rises 5 points against the record's 18.
- **Too stagnant:** income a head is below 1962 until 1971, and unemployment reaches 25% by 1974.
- The fiscal-monetisation flag is set every month.
- No elasticity was tuned: none of these drifts is one mis-scaled elasticity. The likely causes are listed in
  `BACKTEST_1962_1975.md` section 3.

## 4. Part 3: the stress suite (`crates/econ-engine/tests/milestone9c_stress.rs`, `kerala_full`)

Every month of shocked and free runs is checked:
- ledger and HH-3 ≤ 1e-9;
- rounding put back ≤ 1e-6;
- no NaN or Inf;
- working-capital loans finite and bounded.

| Test | Shock | Response | Recovery |
|---|---|---|---|
| `test_stress_1973_oil_shock` | crude and refined fuels x4, months 3-8 | CPI up (small: +0.1%), reserves 3,409 vs 6,006, output down 0.4% | GDP within 1%, CPI +2.9% after 2 years |
| `test_stress_india_blockade` | India rice quota cut to 10% of the month's rice imports, no rupee settlement, 12 months | rice price up, poverty 0.506 vs 0.485, reserves 5,230 vs 6,511 | GDP and CPI within 0.3% |
| `test_stress_double_monsoon_failure` | rain ratio 0.45 for 24 months | hydro 0.70, paddy 0.60; homes' power fill 0.976 under the protected share, industrial grid cut more (0.84 vs 0.90) | GDP within 1.5% |
| `test_stress_severe_hartal_wave` | 20% days lost in modern manufacturing and transport, militancy 3, 6 months (on a 2% calm baseline) | output down 1%; strike reputation 0 to 7.2 | reputation still 5.2 a year later (10:1 hysteresis) |
| `test_stress_bank_failure_both_modes` | `bank.default_wave` 60% in months 3-4, bank rate 12% | mode 0: Treasury recapitalises 33.5; mode 1: Federal Bank merged, uninsured loss 33.5, the middle class bears more than labourers (D-149) | books clean to month 48 |

**Findings from the stress tests**
- **The oil shock barely reaches consumer prices (+0.1%).** Fuel is a small share of the 1961 basket and of intermediate use
  after D-156. The 1973-75 backtest CPI response (5-6% a year) is also small against India's record.
- **The smelter is never shed in the drought.** Industry's own fall in demand leaves industrial power unshort.
  - Ranking the industrial grid wholly behind the domestic one on hydro power was tried and rejected.
  - In the coupled Core v3 run it starved industrial power in the dry months and stopped every Leontief user of electricity:
    real GDP fell 80% in 1963.
  - The engine's power allocation is brittle: a Leontief zero spreads. This is a 9D item.
- **No combination of price, rate and productivity shocks could fail a bank.** `kerala_full`'s banks open with capital ratios of
  17-96% and almost no bad loans, so the test needed a direct default lever (`bank.default_wave`, D-174).

## 5. Engine fault fixed mid-build (D-175)
The company and bank books' check against the ledger had a fixed limit of 1e-6. After nine years of mode 2 with recorded prices it
tripped on float rounding (1.3e-6 in 1970-12). It now scales with the money stock, as the household check does.

## 6. Choices for you
1. **The alignment factors** (`econ_rs.align.*`) are calibration on v3's 1961 yields. Keep them, or move them into the
   `kerala_full` tax defaults? That route changes every Rust gate.
2. **The interest bill.** The Rust banks' opening bond stock is about six times v3's market loans. Re-open the balance sheet in 9D,
   or accept it?
3. **Food-price inertia and the India quota.** Map `rice.allotment` onto `trade.india_rice_quota` (units) so the Food Zone bites, in
   9D?
4. **The oil series** is an estimate after Sep 1973. Replace it when the Pink Sheet file can be read?
5. **Foreign plantation ownership in 1961:** needs a sourced share before it goes in.
