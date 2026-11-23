# crop_core (`sim/kerala_sim/core_v3/crop_core.py`)

**Switch:** `crop.on` (default 1; 1 = the crop layer runs, 0 = the path before it, bit-identical); `hyv.on`, `rice.resp_on`, `crop.pl.grants.on` (sub-switches, each default as listed in Levers); `crop.pl.grants.on` 0 switches the grants off.
**V3 numbers:** V3-62 (rice by agricultural year, paddy value share), V3-63 (spice index), V3-64 (coconut), V3-65 (who owns growth), V3-73 (cutover as a parameter), V3-102 (rice supply response and HYV adoption), V3-104 (irrigation yield), V3-106, V3-218 (paddy land to urban use), V3-244 (plantation grants), V3-9 (cutover December level). **Design source:** `collab/core-v3/CROP-LAYER.md`; Hydrogen round for the crop and HYV series.

## Purpose
Puts the crop and commodity layer under production: the rice crop of each agricultural year (on its real harvest months), the rice-food season, the plantation volume index (rubber, tea, coffee, pepper, cardamom), and the coconut bearing index. The core keeps the real Kerala crop as an input and divides out the model's own weather, so the year's total matches the record while the monthly shape comes from the rain. Its outputs drive production and the capacity held in market trade.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `cal["crop_on"]` | bool | the switch as read at cutover |
| `cal["season0_rice"]` | scalar | December season factor of the plain profile at the cutover paddy share |
| `cal["rice_idx"][Y]` | dict | rain indices (virippu, mundakan, puncha) by agricultural year |
| `self.pl[c]` (rubber, tea, coffee) | legacy vintage CropModel | planted-area vintages and tonnes, stepped monthly |
| `h["pl_tonnes"]` | dict | last month's plantation tonnes by crop |
| `h["co_plant"]` / `self.co_plant` | dict year -> ha | coconut planting by year (seed 1930-1961, then the rule in step) |
| `h["co_idx"]`, `h["co_price_ema"]` | index; price | coconut bearing index; EMA of real coconut-oil price (12-month) |
| `h["rice_rel_hist"]` | list (24 months) | real farm price over the CPI, 1.0 at cutover |
| `h["rice_resp"][Y]`, `h["hyv_share"][Y]` | dict | the year's rice supply response factor; HYV adoption share |

## Model
- **Rain-index decomposition of the real crop (ad hoc, a normalisation).** The real crop `crop_real(Y)` is divided by the model's rain-weighted index, so the weather is removed and the year total is the record: `f(Y) = (crop_real(Y)/crop_real(cut)) / sum_s w_s rain_s(Y)`.
- **Area and yield response of rice to the real farm price (Kerala studies: elasticities 0.1 to 0.3; GUESS 0.2).** Multiplicative response `resp = rp^eps_area`, with `rp` the mean real farm price over the last 12 months.
- **HYV adoption: power-law share with a cap (ad hoc, not logistic).** `a = clip(a_ref rp^eta (irr)^eps_irr supply, 0, max_share)`; yield gain `1 + uplift (a - a_ref)`. Both are 1.0 at the reference path.
- **Assured water on yield (elasticity; Neon A 3.3 as an elasticity).** `irr^eps_irr_yield`.
- **Plantation vintage model (legacy CropModel, not in this file).** Tree-crop vintages with a bearing lag, stepped monthly at a relative price `rel0 x world_price x E / CPI_rel`. The index is value-weighted tonnes over the 1961-12 tonnes.
- **Coconut vintage with bearing lag (tree-crop vintage).** New planting `P_{y-1} = plant_ha x (coconut-oil price EMA)^plant_elast`; bearing `B(Y) = sum_{yp <= Y - lag} P_yp`; index `co_idx = B(Y)/B_ref x (1 + yield_growth)^(Y - cut)`.
- **Policy planting grants (ad hoc).** Grants of `replant_ha` (fells the oldest cohorts at or over the replant age) and `newplant_ha` (adds area) at ha/year, spread evenly over months; cost `grant_per_ha x ha planted / 1e5`.

## How it works (each month; yearly steps marked)
1. **Rice response (yearly, at April, `rice_response`).** `resp = rp^eps_area` (if `rice.resp_on`); if `hyv.on`, `a` as Model and `resp *= 1 + uplift (a - a_ref)`; `resp *= irr^eps_irr_yield`; `resp *= urban_paddy_rel` when the urban core sets it (V3-218). Stored as `h["rice_resp"][Y]`.
2. **Rice season factor (`rice_month`).** `vir = cur_vir x fc`; `mun = prev_mun x fp` (Jan-Mar) else `cur_mun x fc`; `pun = prev_pun x fp x env_puncha`; `fc = f(Y) x resp(Y)`, `fp = f(Y-1) x resp(Y-1)`. Season factor: `S = (1 - ps) other_food + ps sum_s w_{s,month} idx_s`, with `ps = crop.paddy_share` and `other_food` the non-rice index.
3. **Price signal (monthly).** `rice_rel_hist` appends the open farm price over the CPI; cutover-relative.
4. **Plantation steps.** `rel = rel0 x world_price x E / CPI_rel`; each crop's vintage model steps at `rel`; grants via `grants` (cost in `crop_grant`).
5. **Plantation index.** `I3 = sum(uv_c q_c)/w0`; `vol_pl = (1 - spice_w) I3 + spice_w spice_idx`.
6. **Coconut price EMA (monthly).** `co_price_ema += (rel_co - co_price_ema)/12`, `rel_co = world_price_coconut_oil E / CPI_rel`.
7. **Coconut planting and index (each January, yearly).** `P_{y-1} = plant_ha x max(co_price_ema, 1e-6)^plant_elast` (for years after 1961); `co_idx = B(y)/B_ref x (1 + yield_growth)^(y - cut)`.
8. **Outputs.** `m["season_crop"] = {rice_food: S}`; `m["crop_volume"] = {plantations, coconut_coir}`; `m["crop"]`; `m["crop_grant"]` (paid in `pay_grants` as transfers after fiscal.plan).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| world_boundary | `cal["world_price"]` (rubber, pepper, tea, cashew, coconut oil); `state.marks["export_lines"]`; `load_plantations` (cached at the cut) |
| market_trade / prices | `s.sec.price[0]` (rice farm price); `h["cpi_hist"]`; `cal["cpi_ref"]` |
| infrastructure core | `h["infra_irr_rel"]` (irrigation against reference path) |
| urban core (V3-218) | `h["urban_paddy_rel"]` (optional) |
| environment core (V3-260) | `m["env_puncha"]` (Kuttanad salinity factor, optional) |
| `E` | `m["E"]` (nominal exchange rate) |
| Levers | `crop.*`, `hyv.*`, `rice.*`, `infra.eps_irr_yield`, `crop.pl.*` (see Levers) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| production_core | `m["season_crop"]` (rice_food season factor); `m["crop_volume"]` (plantations, coconut_coir) |
| market_trade | capacity held for the three sectors when `crop.on` |
| fiscal (transfers) | `m["crop_grant"]` added to `m["transfers"]` in `pay_grants` |
| sim.m | `m["crop"]` (rice_season, pl_index, co_idx, pl_tonnes, pl_area_ha, grant_lakh) |
| state | `cal`, `h` entries listed under State |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `crop.on` | 1 | switch | policy | crop layer on; 0 = old path |
| `crop.paddy_share` | 0.763 | share | calibration | rice share of rice_food (area share; calibrated to V3-9) |
| `crop.other_food` | 1.0 | index | calibration | non-rice food crops volume (real tapioca area flat 1960-80) |
| `crop.spice_idx` | 1.0 | index | calibration | pepper and cardamom volume inside plantations, at cutover weight |
| `crop.coconut.bearing_lag` | 7 | years | calibration | planting to bearing (V3-64) |
| `crop.coconut.plant_ha` | 9480 | ha a year | calibration | new coconut planting at cutover price (1955-61 mean; real-Kerala basis) |
| `crop.coconut.plant_elast` | 0.3 | elasticity | calibration | planting to real nut price (guess; for the final Gemini round) |
| `crop.coconut.yield_growth` | -0.012 | share a year | calibration | yield trend per bearing ha (root wilt, ageing); fitted 1961-62 to 1966-67 |
| `crop.pl.grants.on` | 1 | switch | policy | plantation grants on; each grant lever defaults to 0 |
| `crop.pl.<crop>.replant_ha`, `.newplant_ha`, `.grant_per_ha` | 0 | ha a year; Rs | policy | grant levers for rubber, tea, coffee (f-string prefix) |
| `rice.crop_real` | 1.0 | index | calibration | real crop by agricultural year over 1961-62 (988.2 kt); dated from 1960-07 |
| `rice.eps_area` | 0.2 | elasticity | calibration | rice area and care response to the real farm price (GUESS in 0.1-0.3) |
| `rice.resp_on` | 1 | switch | calibration | 1 = rice responds to the real price |
| `hyv.on` | 1 | switch | calibration | 1 = HYV adoption moves with price, irrigation and seed supply |
| `hyv.ref_share` | 0.0 | share of rice area | calibration | real HYV share; dated 1966-04: 0.02, 1967-04: 0.06, 1968-04: 0.11, 1969-04: 0.156, 1970-04: 0.19, 1972-04: 0.22 |
| `hyv.eta` | 0.8 | elasticity | calibration | adoption to real rice price (GUESS) |
| `hyv.eps_irr` | 0.6 | elasticity | calibration | adoption to irrigated area vs reference (GUESS) |
| `hyv.supply` | 1.0 | multiple | policy | seed and fertiliser supply multiplier (dated lever; 1.0 = real path) |
| `hyv.max_share` | 0.75 | share | calibration | cap on adoption (upland and deep-water paddy) |
| `hyv.uplift` | 0.6 | share | calibration | yield gain of HYV over local varieties (GUESS) |
| `infra.eps_irr_yield` | 0.2 | elasticity | calibration | rice crop to irrigated area vs real path (GUESS) |

Dated changes on `rice.crop_real` are shown for six years in the facts sheet (1960-07 to 1965-07); the full series is in the lever file.

## Calibration and data
- Rice 1961-62 crop 988.2 kt: DES Kerala Compendium 2023, Table 4.10.1 (via Hydrogen).
- Coconut area 1955-61 (`COCONUT_AREA`): round 6 area series (real-Kerala basis); earlier planting back-cast at the 1955-61 growth rate (`coconut_seed`).
- HYV shares: Hydrogen series (15.6 percent in 1969-70 and 30 percent in 1984-85); dated `hyv.ref_share` entries as above.
- Paddy value share 0.763 = `kits.PADDY_SHARE` (area share, V3-9).
- Plantation tonnes and unit values: `load_plantations`, cached from the approved World at the cut.
- GUESS or estimate: `hyv.eta`, `hyv.eps_irr`, `hyv.uplift`, `infra.eps_irr_yield`, `rice.eps_area` (within Kerala study range), `crop.coconut.plant_elast`.

## Tests
`sim/tests/test_core_v3_crop.py`:
- `test_off_is_the_old_path`: `crop.on` 0 reproduces the old path.
- `test_rice_dated_by_agricultural_year`: rice on its harvest months, annual total equal to the record.
- `test_plantations_index_and_rubber`: plantation index and rubber volumes.
- `test_coconut_nearly_flat`: coconut index close to flat over the run.
- `test_crop_capacity_held_and_invariants`: capacity held; invariants hold.
- `test_ensemble_uses_the_rain`: in an ensemble the drawn rain is used (`f(Y) = 1`).
Also imports the core: `test_core_v3_growth3.py`, `test_core_v3_ownership.py`, `test_core_v3_stall.py`, `test_crops_kit.py`, `test_d17_w2_markets.py`, `test_d22_g7.py`, and others (see grep of `sim/tests`).

## Known faults, held items and policy decisions
- **Engine detail (held):** the facts sheet records no ASSUMPTIONS entry for V3-9, V3-102, V3-106, V3-218 and V3-244 (the ASSUMPTIONS text was not read for this page; check the register before citing).
- **Policy decision:** `crop.pl.grants.on` and the grant levers default to 0 (off); turning them on is a policy choice.
- **Policy decision:** `hyv.supply` (1.0 = real path) and the dated `hyv.ref_share` path are the levers a session may move; the facts sheet does not record a post-1972 value for `hyv.ref_share`.
- **Estimate (held):** `crop.coconut.plant_elast` is a guess pending the final Gemini round.
- **Engine detail:** `rice_month` uses the neutral reference `[1, 1, 1]` for the 1961-62 crop (V3-9), so the cutover year is neutral by construction.
- **Engine detail:** the coconut planting rule applies only after 1961 (`y - 1 > 1961`); earlier planting is the seed.
