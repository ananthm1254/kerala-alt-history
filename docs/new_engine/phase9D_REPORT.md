# Milestone 9D report: backtest diagnostics, the balance sheet, multi-channel ensembles, G7 incidence and the 40-year soak

Branch `exp/core-v3`, on Milestone 9C (`79be0108`). Deviations D-177 to D-180 (Part 1) and D-190 to D-195 (Part 2) in
`rust/kerala_econ/DEVIATIONS.md`. Snapshot tag stays `KE15`: no `EconState` field changed.

**In one line:**
- Part 2 is built: the three ensemble channels, the incidence matrix and the 480-month soak all pass.
- The 1964 fall is traced: it is the monsoon.
- Three Part 1 items are built but **switched off**: the bank bond stock, the India Food Zone quota and foreign ownership. Each breaks the
  coupled run, and each points to an engine fault, listed in section 5.

## 1. Results

| # | Check | Limit | Result | Met |
|---|---|---|---|---|
| 1 | `cargo test --release --workspace` | 0 failed | 110 passed (97 + 13 new: 6 ensemble, 6 incidence, 1 soak), 0 failed | yes |
| 2 | `pytest -q sim/tests/test_core_v3_econ_rs.py` | all pass | 27 passed (26 + 1 new multi-channel `run_ensemble`), 60 s with `-n 12` | yes |
| 3 | Mode 0 bit-identical (`==`) | `==` | the 9B reference tests pass (in item 2) | yes |
| 4 | 1962 mode-2 `gov_nl` | within ±50 of v3's -246 | -212 (unchanged from 9C: the balance sheet is not re-opened) | yes |
| 5 | 1962 Treasury interest | from ~91 toward ~33 | **not met**: 91 (section 2.1) | no |
| 6 | `fiscal_monetisation` stops firing in normal years | - | **not met**: unchanged (section 2.1) | no |
| 7 | Food Zone gives a realistic rice-price and poverty response | - | **not met**: the switch on collapses the run (section 2.2) | no |
| 8 | 100-seed mean within ±2.5% of the deterministic run | ±2.5% | real GDP -0.36%, CPI +1.30% (years 1-10); CPI year 10 +3.1% | partly |
| 9 | 30 seeds x 60 months from Python | < 3.0 s | met (the test in item 2) | yes |
| 10 | Six G7 incidence directions | signed | 2 as specified, 4 revised (section 3.2) | partly |
| 11 | 480-month soak: books, no NaN, bounded projects, < 2.5 ms/tick, structure, adoption order | as specified | met, except services' share does not rise and manufacturing's falls in the crisis decade (section 3.3) | partly |

## 2. Part 1

### 2.1 The opening bank bond stock (D-177): not re-opened

**Why the Rust banks hold 14,072 lakh of public debt, against v3's 4,870**
- **The firm loans never land.**
  - v3's 3,675 lakh of firm loans are exported, but `kerala_full`'s companies carry no opening loans.
  - So `firm_loans` rescales nothing.
  - The banks' balance sheet closes on bonds instead.
- **Households hold too little in notes.** They open with 10% of their money in notes, against v3's 43%.

**What was tried**

| Variant | Opening bank bonds | 1962 interest | 1962 nominal GDP (mode 2) |
|---|---:|---:|---:|
| 9C as is | 14,072 | 91.0 | 6,321 |
| Bonds pinned to v3's 4,870 by the households' note share | 4,870 at the opening | 80.8 | 6,225 |
| Firm loans landed as working-capital loans | 10,397 | 79.4 | 5,561 |
| Both | 4,870 | 68.0 | 4,988 |
| Firm loans as term loans (standalone, month 0) | - | - | +57% |

**The pin does not hold.**
- The banks keep v3's 5,182 lakh of FX reserves as reserves at the RBK.
- The RBK's sterilisation (75% of the excess a month) turns them back into bonds within the first month.
- Holding the banks at the RBK's reserve target instead has no solution without the loans. Firm, Treasury and chitty deposits alone
  exceed bonds plus target reserves.

**The loans are what breaks the boot.**
- The boot calibration does not absorb them: month-0 GDP moves -11% as working-capital loans and +57% as term loans.

**Kept**
- `opening.loans_by_deposits`, off.
- v3's holdings, written as comments in `cutover_1961.toml`.

**What fixes it:** the calibrator must solve the cutover with firm credit on the books. That is a builds item (section 5). The interest
bill, the monetisation flag and the bond stock stay as in 9C.

### 2.2 India's Food Zone (D-178): built, off

**What the bridge does with `econ_rs.india_quota.on` 1**
- **The quota:** `trade.india_rice_quota` = the engine's opening India rice leg x pop_idx x v3's `india.qmult`.
  - The leg is its opening year's peak month, 358 units, exported with the cutover.
  - `india.qmult` carries `india.q_bar` (1.35, then 0.20 from 1964-11), `india.h` and its export ban.
- **The border friction:** a new engine lever, `india.border_friction`, takes v3's landed-price markup `(1 + c_f f)/(1 + c_f f0) - 1` on
  India's goods.

**The peak-month base**
- The leg is seasonal.
- A base of the three-month mean (191.5) bound in normal months.
- That drained the cover from 1962 and collapsed the run in 1964.

**With the peak base**
- 1962-64 match the switch-off run.
- Then the Food Zone cut drains the reserves to zero:

| Year | 1962 | 1963 | 1964 | 1965 | 1966 | 1967 |
|---|---:|---:|---:|---:|---:|---:|
| Real GDP | 6,388 | 6,340 | 5,759 | 5,287 | 1,110 | 556 |
| Cover (months) | 4.9 | 3.2 | 2.6 | 2.2 | 0.7 | 0 |

**The cause**
- The rice India refuses goes to convertible maritime imports (the engine's spare-capacity rule). Food ranks high in the FX waterfall.
- So it is bought until the reserves are gone, instead of rationing the import and raising the home price.
- This is an engine fault, not an elasticity. Nothing was tuned. The switch stays off (`core_v3.yaml`, value 0).

### 2.3 Foreign ownership in 1961 (D-179): exported, off

**The shares**
- `tools/export_econ_rs_cutover.py --ownership` writes v3's `own.foreign_share.*` and `own.india_share.*` onto the ten sector pools.
- Each pool takes the value-added-weighted mean of its recipes' v3 sectors.

| Pool | Foreign (European) | Indian from outside Kerala |
|---|---:|---:|
| Plantations and spices | 27.4% | 0.6% |
| Modern manufacturing | 3.2% | 16.7% |
| Mining | 14.9% | 0.4% |
| Fishing and forestry | 10.4% | 0.2% |
| Traditional industry | 8.9% | 3.7% |
| Farms and food, private services, trade and logistics | 3.0-5.2% | 0-1.1% |

**Switched on**
- The engine sends 140.5 lakh a month abroad. That is more than v3's other payments abroad (128.2), so netting takes them to 0.
- Month-0 real GDP falls 9.6%.
- The boot does not take the foreign owners' profit out of the households' calibrated surplus income. v3's ownership core is neutral at
  the cutover by construction.

**As shipped:** without `--ownership` the shares are comments. The Second Plan's works were not seeded (optional; parity cover unchanged).

### 2.4 The 1964 fall and the ten years (`tools/trace_mode2_10y.py --variants ablate`)

| Variant (each the aligned run less one cause) | 1964 real GDP growth | 1971 / 1962 | Unemp 1971 | Poverty 1971 | Investment 1971 / 1962 |
|---|---:|---:|---:|---:|---:|
| as run | -8.5% | 1.138 | 19.2% | 0.374 | 1.96 |
| (a) 1964 weather year made normal | **-0.5%** | 1.146 | 19.0% | 0.376 | 1.97 |
| (b) no 1963-65 monetary steps (SLR, CRR, Bank Rate, rate ceiling held at 1961-12) | -8.5% | 1.143 | 19.1% | 0.382 | 1.93 |
| (c) labour and payroll feeds off | -8.6% | 1.137 | 19.7% | 0.374 | 1.96 |
| (d) no recorded prices; remittances +5% a year in foreign currency | -8.0% | 1.158 | 18.4% | 0.345 | 2.08 |
| all four | +0.3% | 1.169 | 18.6% | 0.357 | 2.04 |

**1964 is the monsoon, almost all of it.** In 1964 against 1963:

| Sector | Utilisation change |
|---|---:|
| Rice | -23% |
| Modern manufacturing | -20% |
| Every other sector | within ±7% |

- The modern manufacturing fall is the dry-season cut to the industrial grid.
- The monetary steps cost nothing, before or after the bond question.
- The engine's rice response to a 0.88 monsoon is strong against the record. This is a calibration item: not tuned.

**The ten-year stagnation is none of the four.**
- With all four removed the run reaches 1.17x and 18.6% unemployment.
- Investment doubles, yet output barely grows. The cause is inside the engine: how the labour market absorbs entrants, and what
  investment adds to capacity.
- No bridge bug was found.

### 2.5 Dry-season power (D-180)

**The change**
- `econ-prod` priority rationing now caps the protected claims at their own share of a short pool.
- So the industrial grid keeps a base-load floor of `1 - util.dom_priority_share` instead of a Leontief zero.
- It binds only when the pool is below the protected users' whole demand.

**Effect**
- No Gate, stress, 9C backtest or ablation month changes. The backtest table is identical.
- The 1964 modern manufacturing fall above happens with the floor in force: the industrial grid gets its floor, not zero.

## 3. Part 2 (the Part 2 worker's build; sections 3.1 and 3.2 are its numbers, which moved slightly with the Part 1 edits)

### 3.1 Ensembles (`milestone9d_ensemble.rs`, 6 tests; `run_ensemble(..., channels=...)`)

**The channels**
- Three channels: monsoon block bootstrap, project delay and overrun, and financial hazard.
- Each is off by default and live only with `engine.shocks_on`.
- Each draws from its own keyed stream (D-190).
- Shocks off is bit-identical to the plain engine.
- The world-price AR(1) shock now carries its Jensen term.

**Bias:** the 100-seed mean against the deterministic run.

| | Year 1 | Years 1-10 | Year 10 |
|---|---:|---:|---:|
| Real GDP | -0.06% | -0.36% | -0.91% |
| CPI | +0.02% | +1.30% | +3.08% |

- The year-10 CPI bias comes from the engine's downward-sticky prices under the world-price channel: about +2.4% from that channel alone.
- The test holds ±2.5% over the 10-year window and ±5% for year 10 alone.

**Spreads:** 30 seeds x 120 months, p90 - p10.

| Channels | GDP yr 1 | GDP yr 10 | CPI m12 | CPI m120 | Cover m12 | Cover m120 | Poverty m12 | Poverty m120 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| world only | 0.26% | 1.94% | 0.17pp | 1.49pp | 0.26 | 0.99 | 0.65pp | 1.78pp |
| all four | 4.00% | 4.24% | 0.20pp | 1.65pp | 0.85 | 1.07 | 2.48pp | 2.37pp |

- The 10-year GDP spread (4.2%) is below the 7-15% band.
- The project and financial channels add little at their defaults.
- `monsoon_amp` 0.5 is an ASSUMPTION. At 1, the one-year GDP spread is about 8%.

### 3.2 G7 incidence (`milestone9d_incidence.rs`, 6 tests, months 13-36 against the free run)

| Shock | Result | As specified? |
|---|---|---|
| Sales tax +3 pp | CPI +4.8%, sales-tax revenue +57.5%, real consumption -3.4% | yes |
| Ration issue price +50% | poverty +17.5%; labourer SoL -5.3% against business -2.1% | yes |
| Raw rubber export duty 30% | exports -28% in the first month, -4.8% in months 3-14; tyre unit cost -0.15%, tyre output and margin flat | **revised** (D-191): rubber prices are 75% cost-pinned, so no domestic gain |
| Minimum wage floor +20% | wages, CPI, unit costs and unemployment all up, with a nominal floor | **revised** (D-192): a CPI-indexed real floor at 1.2 has no fixed point under cost-plus pricing (CPI x3.6 by month 36) |
| Bank Rate +300 bp | lending rates +40%, household deposit share +14%; capex +1 to 3% | **revised** (D-193): every expansion pull is clamped at `max_monthly_invest`, so the rate has no marginal effect |
| Devaluation to 1.30 | exports +23% in volume, reserves +44%, CPI +2.5%; consumer imports -2.7%, total imports +8 to 10% | **revised** (D-194): intermediate and capital imports follow the export expansion |

### 3.3 The 40-year soak (`milestone9d_soak.rs`, 480 months, 15 s; final combined tree)

| Decade | Agriculture | Manufacturing | Services | Projects (mean / max) | ms/tick | Real GDP | CPI | Poverty | Cover |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 1962-71 | 51.0% | 12.3% | 25.5% | 1,065 / 1,292 | 1.71 | 7,212 | 1.03 | 0.45 | 12.9 |
| 1972-81 | 44.5% | 17.1% | 22.5% | 1,405 / 1,654 | 1.63 | 10,964 | 1.47 | 0.42 | 14.2 |
| 1982-91 | 38.5% | 18.9% | 21.7% | 1,250 / 1,927 | 1.64 | 14,500 | 2.72 | 0.41 | 6.0 |
| 1992-2001 | 37.7% | 11.5% | 24.4% | 1,255 / 2,054 | 1.56 | 7,792 | 7.62 | 0.74 | 0.4 |

**The structural assert, revised.**
- The brief's assert (manufacturing and services up, first decade against last) failed on the combined tree.
- The last decade is the scenario's BoP crunch: cover 0.4 months, and manufacturing falls back to 11.5%.
- The test now asserts:
  - agriculture's share falls every decade;
  - manufacturing's share is above 1962-71 in 1972-81 and 1982-91.
- Services' share is printed but not asserted. It never regains its 1962-71 level (21.7-24.4% against 25.5%). This is a finding.

**The books**
- Worst ledger error 4.2e-9, worst HH-3 error 7.0e-10, within the engine's money-scaled limit `1e-9 x max(1, money/1e4)`.
  - An absolute 1e-9 fails from 1987, when money passes 1e4 lakh.
- Rounding put back: 2.9e-9. No NaN anywhere.

**Adoption order:** affluent city cells cross the consumer-electronics gate in 1972 (month 121), rural labouring cells in 1980 (month 225).

**Scenario inputs the brief did not list.** The worker added these ESTIMATES because static nominal inputs collapse:
- a managed float with auto-devaluation;
- aid;
- sector TFP drift;
- population growth easing.

**The `korea_hci` fault (D-195).**
- Unlocking the path opens `thermal_renew_power` into the grids' input group with no plant, and power fails.
  - Real GDP falls from 6,280 to 680 within a year.
- The soak unlocks the path's other four recipes instead.
- The path cannot be used in a year run until this is fixed.

## 4. Files
- **Part 1:**
  - `tools/export_econ_rs_cutover.py`
  - `rust/kerala_econ/config/kerala_full/cutover_1961.toml`
  - `crates/econ-config/src/{raw,compile}.rs`
  - `crates/econ-engine/src/init.rs`
  - `crates/econ-world/src/lib.rs` (`border_friction`)
  - `crates/econ-prod/src/lib.rs`
  - `sim/kerala_sim/core_v3/econ_rs_bridge.py` (`composites`)
  - `sim/policy/params/core_v3.yaml` (`econ_rs.india_quota.on`)
  - `tools/trace_mode2_10y.py` (`--variants ablate`)
  - `BACKTEST_1962_1975.md` (section 4)
- **Part 2:**
  - `crates/econ-engine/src/{shocks,ensemble,lib,capital,works}.rs`
  - `crates/econ-config/src/{raw,lib}.rs`
  - `crates/econ-py/src/lib.rs`
  - `config/kerala_full/{overlay.toml,imd_rain_years.csv}`
  - `tools/export_imd_rain_years.py`
  - the three `milestone9d_*.rs` tests
  - `sim/tests/test_core_v3_econ_rs.py` (one test)

## 5. Choices for you, and the builds
1. **Engine faults, for the builds file**
   - **The FX waterfall buys refused India rice abroad until the reserves are gone (D-178).**
     - It should ration food imports and let the home price rise.
     - The Food Zone switch waits on this.
   - **`open_recipe` opens a CES option with no plant (D-195).**
     - It needs its weight phased in with supply.
     - The `korea_hci` path waits on this.
   - **The boot calibrator cannot carry firm credit (D-177) or foreign owners' profit (D-179).**
     - The bank bond stock, the interest bill, the monetisation flag and ownership all wait on a calibrator that solves the cutover with
       them in.
2. **Calibration findings (not tuned)**
   - The rice crop's response to rain: -23% in 1964.
   - The investment pull clamp `max_monthly_invest` (D-193).
   - Supply-led crops are cost-pinned (D-191).
   - The stagnation's source in the labour market and capacity growth (section 2.4).
3. **`monsoon_amp` 0.5:** keep it, or use 1 with a looser mean tolerance?
4. **The soak's added scenario levers** (float, aid, TFP drift) are estimates. Keep them as the standing 40-year shape?
