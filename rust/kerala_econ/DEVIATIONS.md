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
