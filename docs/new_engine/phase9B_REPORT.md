# Milestone 9B report: Core v3 `econ_rs.mode = 2` as the single economic owner

Branch `exp/core-v3`, on Milestone 9A.5 (`83bb782c`). Deviations D-165 to D-170 in `rust/kerala_econ/DEVIATIONS.md`.
**In one line: in mode 2 v3's economic cores no longer run; the Rust engine owns every economic flow, reads v3's levers (Acts and
steers included) through one declarative table and the non-economic cores through new optional inputs, and passes every check. Mode 0
is bit-identical to the pre-9B commit. The 1962 approval gap is +0.007. Over ten years the coupled economy stagnates, as it already did
before 9B, and reserves now pile up faster.** Snapshot tag stays `KE15` (no `EconState` field changed).

## 1. Results

| # | Check | Limit | Result | Met |
|---|---|---|---|---|
| 1 | `cargo test --release --workspace` | 0 failed | 92 passed (85 + 7 new in `milestone9b.rs`), 0 failed | yes |
| 2 | `pytest -q sim/tests/test_core_v3_econ_rs.py` | all pass | 22 passed (13 + 9 new) | yes |
| 3 | Mode 0 bit-identical, 60 months, plain and shocks seed 7 | `==` | identical to the pre-9B commit, run in a throwaway worktree with politics, legislature and government on (now `tests/data/econ_rs_mode0_ref_9b.json`); the old reference test passes too | yes |
| 4 | Related suites (`test_core_v3_year`, `_legislature`, `_legeffects`) | pass | 16 passed | yes |
| 5 | 1962 trial, mean approval mode 2 vs mode 0 | ±0.03 | 0.3375 against 0.3305 (**+0.007**; was -0.019) | yes |
| 6 | Mode 2, 120 months | no error, invariants ≤ 1e-9, no NaN | worst `RS-ledger` 2.4e-10 (its limit scales with the money stock), `RS-HH-3` 7.3e-11, `RS-rounding` 6.4e-10; `year.cmd_check` clean | yes |
| 7 | Act (sales tax) and steer (`mfg.path.malaysia`) | Rust responds in 1-2 months | the Treasury balance and the CPI move in the Act's first month; UnlockPath sent the month the steer starts | yes |
| 8 | Resume across years | bit-identical | pickles at months 24 and 60 continue `==` to month 84, across two Januaries of class mobility | yes |
| 9 | Runtime, 12 months | report | mode 0 1.9 s; mode 2 1.9 s warm, 16.3 s cold (engine boot 14.6 s, now 0.03 s from the disk cache) | - |

## 2. What was built

### 2.1 Mode 2 takes over (D-165, `tick.py`, `econ_rs_core.py`)
- **Retired in mode 2:** `tick.ECON_STEPS`: production, prod_core, market_trade (pricing, demand), households, finance, portfolio,
  informal, fiscal (ration costs, settle), fdi, world prices, export slide and support, works, project gate, infra's capacity step,
  rer, labour_core and capital. A test patches each on its class to raise if called; the months still run.
- **Still running:** world boundary, environment, diffusion, crop, India, education, health, demography, payroll, hazards, justice,
  abkari, fisheries, groups, politics, elections, the legislature, government, land, society, state capacity, culture, facades,
  hartals, urban and sport.
- **`plan2` replaces `fiscal.plan`:** the pay index on the Rust CPI, the payroll's six cadres, and January class mobility (which
  `households.step` used to run).
- **`own` runs the Rust month** where project_gate stood. It writes the month into V3State and `sim.m`:
  - sector output, price, utilisation, and employment (indexed on real output);
  - cell consumption, income, saving and wealth, and the Rust cells' SoL, dsol, price level and deprivation;
  - cpi, cover, unemployment, GDP, poverty, the fiscal month and the halt flags;
  - the 7x10 ledger.
- **v3's money ledger is frozen** while mode 2 is on. The month's record comes from `Sim.record_rs` (same keys).
- **Removed:** the pre-9B scaffold (`restore_v3_scaffold`, `live`).

### 2.2 The lever mirror (D-166, `econ_rs_bridge.py`)
- **One table, `LEVER_MAP`,** with rules `ratio`, `delta`, `set` and `sector`, and `*` families.
  - Fiscal and trade: `tax.pit_scale`, `tax.sales.rate`, `tax.corp_rate`, `ration.price`, `ration.quantity`, `ration.offtake`,
    `export.duty` (by sector to every good), `trade.export_duty/quota/dom_reserve_min.*`, `trade.india_rice_quota`,
    `import.tariff_default`, `india.settle_share`, `india.rupee`, `world.recorded_prices`.
  - Money, credit and FX: `rbk.bank_rate`, `bank.crr`, `bank.slr`, `fx.border_mult` (to `fx.peg_rate`), `fx.min_rate`, `dev.auto`,
    `credit.dfi.lakh_pa`, `bank.directed_weight.*`, `aid.scale` (to `ext_aid.loan_lakh_pa`), `ext_aid.*`, `ext_debt.*`.
  - Industry: `fdi.endo.on`, `fdi.ftz`, `fdi.tax_holiday`, `soe.*`, `own.state.*`, `prod.cap_limit.*`, `good.avail.*`, world price
    shocks and rivals' entry.
  - Labour and building: `pub.emp_growth`, `labour.min_wage_rel`, `construction.pub_housing_budget`.
  - Unlocks: a flip of `mfg.path.*` or `mfg.avail.*` from 0 to 1 sends `UnlockPath` or `UnlockRecipe` once.
- **Rust-only levers** are registered in v3 the first time a steer or an Act names them, so an Act can set `tax.corp_rate` or a
  company's `soe.*`.
- **An economic lever moved with no row** is reported in check.md (`econ-lever-unmapped`); `econ_rs.strict` 1 stops the run.
  The ten-year neutral run reports seven of v3's own dated changes: `credit.proj.share`, `fdi.lakh_pa`, `credit.rate_ceiling`,
  `ration.coverage`, `ration.wheat_allot`, `ration.oz_day` and `bank.branch_growth`.
- **Fault found:** the Milestone 7 mirror keyed the sales tax as `tax.sales_rate`, a lever v3 does not have (`tax.sales.rate`).
  Until now, no sales-tax change ever reached the engine.
- **Acts' spending:** `acts_spend` and the domain cores' purchases debit the Rust Treasury (`gov_extra_spend`, on top of the Plan).

### 2.3 Domain inputs (D-167, D-168; Rust `MonthlyInput`, all optional)
- **New Rust inputs:** `gov_extra_spend`, `gov_transfers`, `ext_tfp_mult`, `recipe_cap_mult`, `abkari_excise_lakh` and
  `cell_wealth_follows_persons`.
- **Labour inputs:** the existing 12-wide labour fields take the aliases `working_age_by_skill` and `public_posts_by_skill`. They
  already were the 12 skill groups, so no new field was needed, and no `cohort_map` was added.
- **The feeds, each behind a switch `econ_rs.feed.*`:**

| Feed | Source | Rule (ASSUMPTIONS in D-168) |
|---|---|---|
| Working age by skill | demography, education | the engine's opening groups x working-age persons against the first mode-2 month; educated groups tilted by literacy |
| Work capacity | health | 1 - 0.1 x (CDR change) |
| Public posts by skill | payroll's six cadres | the engine's opening posts x each group's cadre index |
| Capacity by recipe | environment (salinity, sand), fisheries, crop | multipliers, 1.0 on the reference path |
| Productivity by sector | diffusion, hazards | `ext_tfp_mult`; hazard loss idles plant for the month |
| Excise | abkari | v3's cutover excise base x schedule x abkari's multiplier x CPI (about 41 lakh a month in 1962) |
| Class mobility | households (January) | wealth moves with persons; HH-3 holds |

- **Payroll, first attempt:** mapping v3's cadre headcounts straight onto the skill groups put about 150,000 posts in one group. That
  set off a wage spiral (CPI x1.43 in two years). The feed now moves the engine's own opening posts by v3's cadre path.

### 2.4 year.py (D-170) and the boot cache (D-169)
- **`cmd_check`** checks `RS-ledger`, `RS-HH-3` (1e-9), `RS-rounding` and `RS-class` (1e-6), and lists unmapped levers.
- **`detect_halts`** maps all five Rust flags: cover (`fx_cover_crisis`), licence, bank (`bank_stress`), monetisation and arrears.
- **Resume** needed no change: the Sim already pickles the engine's snapshot bytes.
- **The calibrated `kerala_full` opening is cached on disk,** under the process cache, keyed by the config hash. Its folder is named
  for the built module, so a rebuild never reads a stale calibration. `CompiledConfig` derives serde, and the round trip is checked
  exact.

## 3. Findings

**1. The coupled economy stagnates over ten years. This was already so before 9B.**
Neutral 1962-71 run, annual means:

| Run | Real GDP, year 10 against year 1 | Unemployment, year 10 | Cover, year 10 (months) | Approval, year 10 |
|---|---|---|---|---|
| 9B, feeds on | 1.14 | 20.2% | 29.3 | 0.238 |
| 9B, feeds off | 1.09 | 21.8% | 25.6 | 0.224 |
| Pre-9B mode 2 (scaffold) | 1.11 | 21.1% | 12.9 | 0.235 |

- The standalone engine's Gate A gives 1.57x over 15 years with unemployment of 9.7-14.2%. The gap is in what Core v3 feeds the engine,
  and it predates 9B. Candidates: remittances flat at 119 lakh a month, and the public wage bill on v3's path.
- This is the first thing for 9C and 9D to trace.

**2. Reserves pile up faster than before 9B.**
- The 9A.5 cover gap is carried. By year 10, cover reaches 25.6-29.3 months against 12.9 before 9B.
- The difference is v3 policy that now reaches the engine for the first time:
  - the sales tax (6% in Rust units from 1962-12; it was never mirrored before);
  - the 1962-64 monetary tightening (bank rate, CRR, SLR);
  - aid at `aid.scale`;
  - the 1966 Indian rupee.
- All of these cut imports, and reserves accumulate. This is the import calibration item from 9A.5, now larger.

**3. The Treasury now reads the Rust engine.**
- 1962 `gov_nl` is +134 lakh a month in mode 2, against -246 in v3: the Rust Treasury runs a surplus.
- This needs a look before mode 2 carries a year: Plan size and the treatment of aid in the balance.

## 4. Departures from the brief
- **Labour fields:** no new `*_by_skill` fields and no `cohort_map`. The existing fields are already by skill, so they take aliases.
  Working age is mapped by index on the engine's own groups (D-168).
- **Hazard damage** is economy-wide (`ext_tfp_mult`), not by taluk: `kerala_full` does not run in taluk mode. Damage idles plant for
  the month and does not destroy it.
- **Not fed:** `hartals_core` union militancy (hartal lost days were fed already). Urban migration reaches the engine only through the
  monthly cell persons.
- **Mode 1** keeps its Milestone 7 two-lever mirror, so shadow parity is unchanged.

## 5. Choices for you
1. **The ten-year stagnation in mode 2.** Trace it in 9C before the backtest (remittance path, public wage bill, Plan), or accept it
   as the engine's answer to v3's inputs.
2. **The Rust Treasury's surplus** against v3's deficit: calibrate the Plan envelope and aid to v3's 1962 net lending, or report it as
   is.
3. **Seven of v3's dated economic levers** have no Rust counterpart (section 2.2). Give them rows, or list them as v3-only.
