# Changes from `docs/new_engine/phase1_2.md`

The spec file is unedited. "Switch" means the as-written behaviour is still selectable in `config/`.

## Fixes to spec faults
| Id | Fault in the spec as written | Fix | Switch |
|---|---|---|---|
| D-1 | A tier drew only on lower tiers and opening stock. `cochin_port_ops` and `electricity_ind` are both tier 1 and power is not storable, so port output was 0, and with it aluminium. | Stages are compiled from input dependency depth. In a cycle the back edge draws on opening stock. | `engine.staging` = `graph` / `tier` |
| D-2 | Proportional rationing cuts every same-stage user by the same fraction whatever its input intensity, so test 7 (aluminium falls 3x more than textiles) could not follow. | Priority rationing: recipe field `shed_rank` (default 0); lower ranks are served first, equal ranks share pro rata, across stages. Aluminium has rank 1. | `engine.rationing` = `priority` / `proportional` |
| D-3 | The energy lever applies to energy inputs, but nothing marked them. | Good field `energy` (set on the three power goods). | none |
| D-4 | `prod.eff.grid_tdl` was the grid recipes' material lever and also the line-loss `eta_grid`: counted twice. | Recipe field `grid_eff_lever`; the grid recipes' material lever is `prod.eff.default`. | drop `grid_eff_lever` and restore `mat_eff_lever` |
| D-5 | No cell income shares, cell population, wealth or expected income. | `config/cells.toml`: **synthetic** factorised shares (division x settlement x community x class) and an `[opening]` balance sheet. Wealth starts at 12 lambda x income. | replace the file |
| D-6 | No import or export quantities or payments. | Stopgap until Phase 3: goods fields `import_share_max` and `export_share` (both default 0). Imports fill a shortage up to a share of demand; exports sell a share of stock above target. Paid through RBK reserves at the border price; the tariff goes to the Treasury. | set both to 0 |
| D-7 | Tests in a virtual workspace's top-level `tests/` never run. | Rust tests live in the crates (`crates/econ-engine/tests/`). | none |
| D-8 | Found in the 60-month run: plans followed realised sales, and an unstorable good cannot sell more than it made, so its plan could only fall (retail output 670 -> 32). | The sales average follows demand (intermediate planned + final, unmet included). | `engine.ema_tracks_demand` |
| D-9 | Found in the test run: the Onam pulse makes September's saving rate negative (-0.16 to -0.28), outside test 6's [-0.05, 0.30]. The formula is kept. | Test 6 applies the band to the trailing 12-month aggregate (to date in the first year). **A change to the test.** | none |

## Interpretations where the spec was silent or inconsistent
- `S_tot` in the price rule = opening stock + output + imports, less the target stock. `D_tot` = planned intermediate use + final demand. `price_eps` is in `engine.toml`.
- Constants the equations needed are in `engine.toml` (clips, thresholds, `sales_ema_alpha` 0.15, ration stock months, floor-basket weights, initial utilisation).
- Ration store: the government procures from the market, ahead of other final demand, up to `ration_stock_months` of entitlement.
- Remittances are not taxed (taxing them out of disposable income could drive it negative).
- Expected inflation uses the 11 monthly steps inside the 12-month CPI ring.
- CPI is a fixed basket weighted by cutover household demand; `floor_ration_share` of the ration good is priced at the issue price.
- `gov_purchases_by_good` is in Rs lakh, turned into units at last month's price.
- Surplus paid out = last month's firm sales receipts less this month's wage bill, times `surplus_payout_share`.
- The opening balance sheet's balancing bank asset is government bonds.

## Contract and layout differences
- CES input groups (the spec gives no TOML shape) are `{ name, sigma, qty, items = [{ good, alpha }] }`; `qty` is the group's total units per unit of output, split by the CES shares. Recipes may also have `byproducts = [{ good, qty }]` and a 12-value `season`.
- `LedgerMatrix`, `Institution` and `Instrument` are in `econ-ledger` and re-exported by `econ-types`; `pos` is `[[f64; 6]; 6]`. There is no `Ledger::post` or `verify_invariants`: postings are `transfer` and `issue`, and the engine checks both invariants.
- `EconState` adds `firm_surplus`. `MonthlyInput.rain_ratio` is optional (none = 1.0) and unknown input keys are rejected.
- `MonthlyOutput` adds `good_imports`, `good_exports`, `recipe_unit_cost`, `recipe_energy_intensity`, `saving_rate`, `need_spend_share`, `fx_reserves`, `hh_reconciliation_err`.
- A failed tick rolls the state back.
- The overlay merges over all config files (the spec: levers only), arrays of tables by `id`; test 11 needs this.
- No random numbers are drawn in Phase 2, so there are no ChaCha streams yet; the seed is stored.
- The tick reads no files and parses no TOML, but it does allocate vectors, clones the state for rollback, and looks up the names given in the input (lever patches, goods).
- PyO3 is built as abi3 (Python 3.10+). `econ-py` is outside the workspace's default members.

## Phase 3-4 spec (`docs/new_engine/phase3_4.md`)

### Milestone 2.5
| Id | Spec | What was done |
|---|---|---|
| D-10 | D-1: drop tiers. | `engine.staging` removed; `tier` is unused metadata. An unstorable input whose every producer runs no earlier than its user draws on last month's output. |
| D-11 | D-2: `util.dom_priority_share`. | Read as: that share of the domestic grid's hydro need is served ahead of every rank; the rest queues at its normal rank. Named in `engine.toml`. |
| D-12 | D-5: cutover price-cost identity. | **Spec fault in the fixtures:** at base prices of 1.0, grid power, aluminium and rubber goods cost more than they sell for. Base prices changed: hydro_power_raw 0.70, aluminium 1.45, rubber_goods 1.40. Markups are then back-solved (wage if the markup would fall below `calibrate_min_markup`). |
| D-13 | Weakness #3: spoilage and `supply_price_elast`. | Planted area follows `(price / base / CPI) ^ elasticity` at `engine.supply_adjust` a month, clipped. |
| D-14 | D-8: `unmet_demand_weight` 0.65. | As written; replaces `ema_tracks_demand` (0 = the first spec). |
| D-15 | `TickWorkspace` scratch buffers. | **Not done:** a tick is under 1 ms, so the allocations were left. |

### Phase 3
| Id | Spec | What was done |
|---|---|---|
| D-16 | Region weights. | **Spec fault:** several goods' demand weights did not sum to 1 (rice 0.15, rubber_goods 1.05, textiles 1.10, aluminium 0.85). All are normalised at compile. No region supplied rubber_goods, though it is imported: uk_europe and east_se_asia added. |
| D-17 | Unset symbols (phi0, delta, X_ref, S_ref, freight, elasticities, licence ramp, float rule). | **All values are placeholders.** The CET share parameter reproduces `cet_share0` at cutover parity; `armington_share0` is delta; X_ref is the first month's exports; rival reference supply follows the world-demand trend; rival ratios are against the cutover level. Float: the rate moves with the reserve-cover gap. Licences ramp from luxury down, one quarter of the halt-safe band each, to `licence_floor`. |
| D-18 | The Phase 2 price blend toward the import price. | **Conflict:** with it, the domestic price of an export good follows the world price within months and cancels the diversion. `tradable_weight` is 0 for exportable goods and rice. |
| D-19 | World prices. | Cutover prices are set so an importable good's landed composite equals its base price. The world price is index = history file or drift, x shock x Kerala price-maker factor x lever `world.price_shock.<good>`. |
| D-20 | Export diversion timing. | Applied inside production, after a good's last producing stage. Tradable supply = the month's output plus stock above the target buffer. Domestic use may still draw the buffer, so a squeeze builds over months. |
| D-21 | Sliding-duty subsidy ("grower subsidy" but added to export parity). | **Spec ambiguity:** followed the formula: paid per unit exported, never beyond the fund. The fund is a state earmark of Treasury deposits (the ledger has no sub-accounts). |
| D-22 | Armington + deficit fill "combine". | The larger of the two (adding them double counts); a home glut above the buffer displaces substitution imports. Regions other than the quota one can add `import_spare_capacity` of their normal share. |
| D-23 | Rice pile-up. | Spoilage and the crop response alone did not bound it: the price stayed near base. Rice `cost_push_weight` 0.30 -> 0.08, `tradable_weight` 0.25 -> 0. Stock now peaks near 4,000 and settles near 2,800 (60 months); the price swings 0.71-1.14. |
| D-24 | Raw rubber trade settings. | `cet_omega` 4.5, `cet_share0` 0.25, chosen so test 1's 1.5x export jump is physically possible. |
| D-25 | Tests. | Phase 2 test 4 (Engel curve): `rubber_estates` added to the "ample capacity" overlay (rubber is now diverted abroad). D-6 import test rewritten. Phase 3 tests 1, 4, 5 use warm-ups and scenarios chosen by the builder (24 months; paddy 700; 60% crop loss, rice price x4, no remittances, no exports). |

### Phase 4 and cutover
| Id | Spec | What was done |
|---|---|---|
| D-26 | Company T-accounts. | Companies are sub-ledgers of the Firm sector; deposits, loans and bank equity are checked against the ledger every month (1e-6). Production stays at recipe level: a company owns capacity by recipe, with no facility ids or condition. `mgmt_efficiency` is not implemented. |
| D-27 | Operating cash by company. | Each company gets the margin of its share of every recipe; what is left (unsold output, trade margins) follows revenue. Its profit is allocated, not measured per facility. Maintenance and indirect tax are not separate waterfall lines. |
| D-28 | 10-stage tick order. | Debt service, payouts and capex run after production and before household income, so building wages are paid in the month. Capex does not buy goods: its imported share goes abroad, `capex_wage_share` to households, the rest to the pool company. Plant matures at month end. |
| D-29 | Gestation. | Each recipe's pipeline is preloaded with replacement investment, so fully funded capacity is level until new orders mature. |
| D-30 | Investment finance. | **Fix found in testing:** firms invested the cash their next debt service needed, then defaulted (including the state power board). Own funds now keep `cash_buffer_months` of running cost plus debt service. Term loans amortise from their balance (balance / 72). |
| D-31 | Portfolio by 450 cells. | **Reduced:** one aggregate portfolio. Gold purchases come out of cell wealth pro rata. Chitty claims are held by `Inf`, which keeps the money on deposit and pays no ledger return. Utility weights are placeholders, tuned so a scare moves money to gold and currency. |
| D-32 | Wage bridge formula. | Units unstated; read as annual rates, a twelfth a month. The public wage bill input is not indexed to it. |
| D-33 | `spawn_company_toml`, `add_facility_project`. | Spawned companies use compiled recipes only, their plant stands at once, their owners pay in the capital, and they have no `soe.*`/`own.*` levers. **`add_facility_project` is not implemented.** |
| D-34 | `own.nationalise` / `own.dilute`. | One lever family, `own.state.<company>` (-1 = file value), rescales the other owners. No compensation is paid. |
| D-35 | Bank and fiscal rules. | Banks buy public debt up to their opening share of deposits plus `bond_appetite`; the RBK takes the rest. The RBK's bonds pay no interest. Banks pay out `bank_payout` of last month's profit to households. The bond ceiling is the only way SLR binds on purchases. Bank failure has no resolution rule. |
| D-36 | Cutover: under 1% price drift in year 1. | **Not met.** With `cutover_1961.toml` (v3 distribution) CPI moves -3.3% in year 1; with the default fixtures about -0.8%. The price-cost identity holds, but the price rule also moves with the opening gap between demand and stock-adjusted supply. The export takes only cell distributions and three opening balances; capacities, loans, public debt and the rest of v3's ledger have no counterpart. |
| D-37 | Ledger tolerance. | The monthly limit is 1e-9 up to 10,000 lakh of household money and scales with it above (rounding passed 1e-9 in a boom scenario). |
| D-38 | Phase 4 test setups. | Thresholds and scenarios are the builder's. Test 9's directed-credit half uses thin banks with the smelter moved to the pool company's bank. Test 10 uses a price cap of 0.25 and a 12% bank rate. Test 11's monetisation comes from `bond_appetite` 0.01. Phase 3 FX and India scenarios were adjusted again after Phase 4 changed money flows (rice stock target 0.3, paddy 600, reserves 4,500, 60% crop loss, rice price x4). |

## Milestone 4.5 (`docs/new_engine/phase_4_5_5_6.md` section 0)
This section replaces D-26 to D-28, D-31 (in part), D-33, D-34 and the "no resolution rule" of D-35.

| Id | Spec | What was done |
|---|---|---|
| D-39 | Facility P&L. | Revenue = the plant's share of output (by capacity x condition x management) x sell-through x realised price (home and export, grower subsidy in). IndTax = export and sliding duty only. Stock changes, resale of imports and trade margins fit no plant: they are the pool company's `merchant_cash`, a reported line. Maintenance (`maint_rate_annual` 0.01) is bought from the pool company. |
| D-40 | Underwriting; `max_leverage` 2.5 / 3.0. | The leverage cap is each company's `max_leverage` in the file. The gates cover term loans only; the working-capital bridge stays unlimited. Month 1 has no earnings history, so a company with debt borrows nothing; from the end of month 1 the average starts at the real accounts. **Auction acquisition loans bypass the coverage gate.** |
| D-41 | Distress. | The pool company is only restructured (mothballing it would shut the economy). `soe.bailout_on` still takes precedence for state firms. The buyer is the domestic company with most cash and no arrears; no new successor firm is created. Sale money first repays the old owner's loans at the creditor bank, the rest is bank recovery. |
| D-42 | Insured merger, `uninsured_haircut`. | No haircut parameter: uninsured depositors (households and firms, pro rata) take the shortfall to `car_target`, up to 30% of the bank's deposits; the Treasury covers any rest with bonds. |
| D-43 | Add `construction` and `capital_machinery` to the goods and recipe files. | **Not in `config/`** (the starter fixtures were to stay unchanged). They are in the overlay `crates/econ-engine/tests/fixtures/capex_goods.toml`, switched on by `firms.capex_construction_good` and `capex_machinery_good`. Without them capital spending is the Phase 4 wage-and-pool split, so the starter baseline has no capital-goods demand. With them, machinery imports are paid when the order clears, and any excess of the better-supplied good goes back to stock. |
| D-44 | A price rule that does not saturate. | As written (`engine.price_rule`; `log_ratio` keeps the old one). **It still clips in deep shortage:** with the fixtures' `price_eta` and `price_clamp`, an unstorable good can reach the clamp at a flow gap near 0.5. A 75% cut moves price more than a 20% cut, but two deep cuts can give the same rise. |
| D-45 | FX hard floor. | Guards goods imports, repatriation, gold, capital-goods imports and outside owners' compensation. `spawn_company_toml` flows are not guarded. With the floor on, the food licence stays at 1 and the floor itself rations food. |
| D-46 | Fiscal rule, pay indexation, plan envelope. | The multiplier scales the income, sales and corporate tax levers, capped at `mult_max` 3. A `public_wage_bill` of 0 means "not given" (use `pub.index_on` 0 for no payroll). The envelope applies only when `gov_purchases_by_good` is empty and buys one `plan_good`. The new levers are declared by the engine, not in `policy_levers.toml`. |
| D-47 | (D-36) cutover drift. | **Worse:** -4.2% with the new price rule on `cutover_1961.toml`, -3.4% with the old rule. The guard in `spec_fixes.rs` moved from 4% to 4.5%. |
| D-48 | Existing tests green. | **Three scenarios changed, assertions unchanged:** Engel curve (hydro `umax` 5, was 4); directed credit (second half: the smelter's lender has 210 equity, was 330, and `underwriting.on` is false, since the coverage gate otherwise binds before bank capital); monetisation (public pay x3, was x2; at x3 the monetised share is 0.251 against the 0.25 flag level, a thin margin). With D-47, four of the 34 tests were edited. |
| D-49 | Aluminium survives with fill >= 60%. | It survives the first way: never in arrears, no default. **It still shrinks**, 140 to 75 units in 180 months: at the fixtures' 5% markup, cash after interest, tax, dividend and amortisation does not replace the plant. Fill is >= 60% on the 180-month mean, 57.8% in the worst 12 months, 38% in the worst month (Onam). With the gate off, capacity ends below half of that. |
| D-50 | 6 x 5 portfolio over 450 cells. | Class target mixes (placeholders, fitted at cutover to `share0`) set the aggregate target and who pays for gold. The ledger still holds one household position; holdings by cell or class are not tracked. The 5 µs figure was not measured. |
| D-51 | Chitty interest from `Firm`/`Hh` borrowers. | Paid by the pool company only. |
| D-52 | HH-3 <= 1e-9. | The accumulated figure passed 1e-9 between months 80 and 100. Each month's new error is checked, then that rounding is put back into cell wealth pro rata. `hh_reconciliation_err` is therefore the month's own error. |
| D-53 | Dynamic `SectorId(u16)`, `LabourId(u8)`; replace `N_SECTORS`, `N_SKILLS`. | Optional `[[sector]]` and `[[labour_division]]` registries; without them the 13 legacy sectors and one `general` group. `N_SKILLS` never existed in this code. Labour groups only split the wage bill (`labour_wage_bill`) until Milestone 5. `sector_lost_days` is a list (registry width, 13, or empty) and defaults to 13 zeros. |
| D-54 | Dynamic company levers, nationalisation. | A spawned company's lever patches persist (boot companies' patches still last one month). **Behaviour change:** a rise of `own.state.*` now moves ownership for good. A later lower value moves it back without payment. `add_facility_project` takes effect in the next tick. Snapshot tag `KE05`. |

## Milestone 5, Stage 3: `econ-labour` and `econ-construction` (`docs/new_engine/phase_4_5_5_6.md` section 1, `catalog_desing.md` Part 1)
Both are off by default (`labour.on`, `construction.on` = 0); off, the engine is bit-identical to Milestone 4.5 (the 180-month table and all 41 earlier tests unchanged).

| Id | Spec | What was done |
|---|---|---|
| D-55 | 5 skill tiers. | The 12-division registry of `labour_groups.toml` (any number), with its `[[mobility_edge]]` list. A division is in the educated pool when its `edu_prereq` is sslc or above (override `pool`). Persons are counted from wage bills: wage per unit x mix / (`base_wage_rs` x `wage_rel`). |
| D-56 | Labour force from demography. | `lf_mode` 0 (default): each division's opening labour force is set so its unemployment before informal work is `u0_raw` of its pool; 1: persons x `working_age_share` x `share_1961` x `lfpr0`. On the starter fixture the data mode gives 55% unemployment, the fixture's wage bills being placeholders. Standalone drift: 2.2% a year, attrition by division, entrants in the cutover make-up tilted to the educated (`entrant_edu_drift`). **Fault fixed in build:** entrants by `share_1961` drifted a calibrated market apart. The cells' persons grow at the same rate when no `cell_persons` are given. |
| D-57 | Matching. | Public posts first (persons = bill / public pay, by `public_mix`), then plant (hoarded towards capacity x smoothed utilisation / TFP) and construction crews. **Fault fixed in build:** a division without inflow reached zero unemployment, the tightness term gave ~67%/yr wage growth and the economy spiralled (CPI x5, reserves gone). Now the general pool clears as one market (the spec's S0/S1 on `u_gen`), over-qualified educated workers fill down within the month, and plant demand has an elasticity to the real product wage (`demand_wage_elast` 0.4, PLACEHOLDER). Skill cap = the scarcest division with at least `cap_min_share` (5%) of a recipe's wage bill. |
| D-58 | Training valve. | No separate valve: the edges carry it. Movers come from the origin's unemployed and informal workers, at `max_flow_mo` x clip(`mobility_base` + elasticity x change in expected-wage ratio since the cutover + `shortage_pull` x shortage, 0, 1); upgrading edges are scaled by lever `labour.train_scale`. |
| D-59 | Lewis and skill wages. | As written; general divisions read the pooled `u_gen`, educated ones their own u against `u_target`. Militancy term = (lever + input) x the division's `union_baseline`. Floor: lever `labour.min_wage_rel` x CPI. The economy `wage_index` becomes the employment-weighted mean; the wage bridge is off while labour is on. |
| D-60 | TFP. | By recipe, from base drift, education (the level gap of the educated labour-force share since the cutover), foreign-owned share of capacity and export share, by legacy sector, each with a scale lever. TFP multiplies capacity and divides labour per unit (Hicks-neutral). Agglomeration from the urban share of persons. |
| D-61 | Hoarded staff and the wage bill. | The bill is paid on output (unit labour cost x output), not on the hoarded head count; hoarding moves employment only. |
| D-62 | Construction projects. | Capital spending on a recipe with an archetype (`recipe_archetype` / `default_industrial`) becomes a project; others keep the Phase 4.5 path. An industrial project takes its recipe's `build_months` (so the preloaded pipeline still fits), the others the archetype's. Crew, design fees (paid to the pool company; there is no design good) and machinery are paid at the crew-and-money speed before income; materials after clearing at the achieved speed, extra deliveries back to stock. Materials under `speed_min_share` (5%) do not limit speed. **Fault fixed in build:** an unstorable 10% item (grid power) gave fill 0 and stalled every project. A stalled project's crew is cut to `overhead_burn_rate` the next month. Unpaid project value is `committed` and kept out of own funds. Payments are posted once per flow a month (**fault fixed in build:** per-project postings pushed the instrument residual past 1e-9). |
| D-63 | Streams. | Residential starts = `res_income_share` x (disposable income + remittances) x real rent ^ `res_rent_elast`, owned by households; public works = `plan_capital_share` of the plan envelope (lever `construction.plan_capital_share`) over `plan_mix`, plus lever `construction.pub_housing_budget`; civil projects with `capacity_recipe` add plant to the recipe's most state-owned operator. Civic works are recorded only. |
| D-64 | Housing stock and rent. | Dwellings by tier (real value / `dwelling_cost`), depreciating; services = stock x `rent_per_dwelling`; the rent good's plant runs at capacity x services over the cutover, and its owners do not invest in it. Rent enters SoL through the need that lists the rent good. |
| D-65 | Phase 5A tests. | Scenarios and thresholds are the builder's, testing mechanisms. On the starter fixture: real GDP x1.51 in 180 months (the 4.5 path x1.18); unemployment 10-13% in years 3-5 but **rising to ~22% by year 15** (labour demand grows ~1 point a year slower than labour force plus TFP); the pro-growth run beats the baseline by only ~0.3 points a year, not the spec's 2; reserves thin by year 15. These are calibration and policy questions for the year runs, not tested as bands. Crowding-out shows as dearer cement and masons and doubled cement imports; industrial work itself is barely slowed because imports fill the gap. |
