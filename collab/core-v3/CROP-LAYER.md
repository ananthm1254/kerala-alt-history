# Core v3: the crop and commodity layer (design, 2026-11-22)

Step 3 of the agreed order after the round 6 data (V3-61). Claude wrote it in the main session; the user offered a Gemini design,
and Claude kept it in-session because it mostly wires existing code (production capacity, the prod kernel pull, the rice overlay,
the legacy World's crop engines). Narrow data questions go to the final Gemini round instead (section 7).

## 1. What is wrong now

1. **The rice factor is dated by calendar year, but the data are agricultural years (July-June).**
   - `rice.supply_factor` (V3-46) puts the whole 1965-66 crop on calendar 1965, so the normal 1964-65 puncha and mundakan harvests of
     January-June 1965 fall too.
   - The 1965-66 crop is harvested in virippu (Aug-Sep 1965), mundakan (Nov 1965-Feb 1966) and puncha (Mar-Apr 1966). The harvest
     weights `kits.rice_crop_weights` put 0.625 of an agricultural year Y in calendar Y and 0.375 in calendar Y+1.
   - On the round 6 series (DES Kerala Compendium 2023, Table 4.10.1), calendar rice output changes by +6.3%, +1.4%, **-7.1%**, +0.7% in
     1963-66. The model now gives +5.3%, +2.1%, **-12.5%**, +5.5%. Most of the weak 1965 comes from this dating error.
2. **The rice series in V3-46 differs from round 6 in its first two years.**
   - V3-46 has 10.04 and 10.93 lakh t for 1961-62 and 1962-63; round 6 has 9.882 and 10.759.
   - The later years agree: 11.28, 11.21, 9.97 and 10.84.
   - The factors are measured against 1962, so every later factor moves by about 1.6%. **Choice:** use the round 6 table, which is
     sourced to a single table and continuous to 1990-91.
3. **The whole `rice_food` sector moves with the rice factor.**
   - The sector also holds tapioca, banana and pulses. `kits.PADDY_SHARE` (0.763) already limits the season profile to the paddy
     share, but by area; `rice.supply_factor` then multiplies all of `q[rice_food]`.
   - By value, rice is about half the sector. The legacy unit value is Rs 41.4 crore for 869 thousand long tons (1955-56); scaled to the
     kingdom and to 1961 prices, that is about Rs 80-85 crore a year, against the sector's Rs 154 crore a year (1,280 lakh a month,
     deseasonalised).
4. **Coconut and plantations have no physical layer.**
   - Their output is capacity × utilisation, and their capacity grows at the prod kernel's value-added rate (V3-39).
   - Real coconut area rose 17% in 1960-66 while output rose 2%. Rubber output doubled over 1960-66 from plantings of the 1950s.
   - The kernel produces neither.
   - The approved World already has a vintage plantations engine (rubber, tea, coffee: planting by expected real price, a 12-month
     planting delay, maturity ages, replanting), with the kingdom's own planting history to 1961-12. v3 does not use it.

## 2. The design

The new core `crop_core` runs each month after `world_boundary` and before `production_core`.

### 2.1 Rice: real tonnes by agricultural year, on the harvest months

- **The lever:** `rice.crop_real` (dated by agricultural year: the value from Y-07 is the crop of Y-(Y+1)). It is the real crop of that
  year over the 1961-62 crop, 988.2 kt. Its values are on the round 6 series.
- **Each season's index:** `idx(Y, s) = rain_idx(Y, s) × f(Y)`, with `f(Y) = rice.crop_real(Y) / Σ_s share_s × rain_idx(Y, s)`.
  - This divides out the model's own weather.
  - The season pattern of the year's rain is kept, and the year's total is the real crop.
  - No weather is counted twice.
  - Mundakan of Y is harvested in Nov-Dec Y and Jan-Feb Y+1; puncha of Y is harvested in Mar-Apr Y+1. Both use Y's factor.
- **The 1961-62 crop is neutral (1.0).** It holds the cutover December harvest, as in V3-9.
- **The old overlay:** `rice.supply_factor` stays at 1.0 when the crop layer is on. It is not deleted.
- **Under shocks (ensemble mode),** `rice.crop_real` can be set to 0 ("use the rain"), and then f = 1.
  - The real crop is one weather draw; in an ensemble the rain draw replaces it.
  - **Default:** the real crop in a deterministic run, the rain draw in an ensemble.
- **The 1967 onward values are the real crop.** In the kingdom, the spread-of-new-methods engine (round 3, next) will own the yield trend
  above the 1961-66 path. Until then the real path is a logged baseline, not canon.

### 2.2 The other food crops

- **The paddy share:** `crop.paddy_share` (calibration) replaces the constant `kits.PADDY_SHARE`. The default is **0.763**, the area share that
  the cutover is calibrated on.
  - The season profile is `(1 - ps) × other_idx + ps × Σ_s w_s × idx_s`.
  - **Revised after the build.** The value share (0.55, section 1, item 3) was tried first and dropped.
    - December output is fixed by the cutover state, so a lower ps lowers the December season factor (1.61 to 1.44) and raises
      annual rice_food (+13.5% in 1962).
    - That broke the calibration and drove the reserve cover to 0.5 months.
    - Using the value share needs a season of the other food crops' own, with December at about 1.38. Not built; NEEDS-DATA: the
      farm-gate value of tapioca, banana and pulses in 1961, and tapioca's harvest months.
- **The other food crops:** `crop.other_food` (dated index, default 1.0). Real tapioca area is flat: 242,200 ha in 1960-61, 244,980 in
  1980-81.

### 2.3 Plantations: the legacy vintage engine, wrapped

- **The models:** the three `CropModel`s (rubber, tea, coffee) are cached from the approved World at 1961-12, the way prod_core and
  demography_core cache theirs. They are not edited.
- **Each month,** each is stepped with the growers' real relative price:
  `rel_c(t) = rel_c(1961-12) × world_price_c(t) × border(t) / (CPI(t) / CPI_cutover)`. Here `world_price` is world_boundary's channel
  index (coffee rides on pepper, as in `GROUP_CHANNELS`), and `border` is the plantation export border factor.
- **The sector index:** `I_pl(t) = Σ w_c q_c(t) / Σ w_c q_c(1961-12)`, with the legacy unit values as weights.
- **Output:** `q[plantations] = cap0 × uref × I_pl`, the same form as now with capacity held at its cutover level. The engine's area is
  the capacity.
- **Pepper and cardamom** are not in the engine. They stay inside the index weights as they are now, at their cutover share, with
  `crop.spice_idx` (dated, default 1.0).

### 2.4 Coconut: bearing area × yield

- **Planted area:** `A(Y)` is held as a vintage array, from the round 6 area series 1955-56 to 1961-62. The years before 1955 are
  extrapolated back at the 1955-61 rate, 2.0% a year (an estimate).
- **New planting each year:**
  `ΔA = crop.coconut.plant_ha × (real coconut-oil price, 12-month mean)^crop.coconut.plant_elast`.
  - The base rate is the 1955-61 mean of 9,500 ha a year, kingdom-scaled.
  - The elasticity is 0.3, a guess for the Gemini round.
- **Bearing area:** `B(Y) = A(Y - crop.coconut.bearing_lag)`, with a lag of 7 years.
- **Yield per bearing ha:** the trend `crop.coconut.yield_growth` is -1.2% a year.
  - It is fitted to 1961-62 to 1966-67: output +5.5%, bearing area +12%.
  - It covers root wilt and palm ageing, which the kingdom shares.
- **The sector index:** `I_co = B(Y) × yield(Y) / (the same in 1961)`. Coir follows the nuts.
- **The calendar year:** the index steps each January. Coconuts are harvested all year, so there is no season profile.

### 2.5 Not in this layer

- **Cashew:** processing, bounded by raw nuts, mostly imported. It stays on capacity × kernel growth.
- **Fisheries:** 0.7% of output. The legacy X1 Schaefer engine is the candidate for a later wrap.
- **Forestry:** unchanged.

### 2.6 Who owns growth

- With `crop.on` = 1, the sectors the layer drives (rice_food, plantations, coconut_coir) are taken out of both capacity rules in
  market_trade: the ICOR rule and the `prod.cap_pull` kernel blend.
  - Their capacity is held at the cutover level, and the crop index moves output.
  - Growth is counted once.
- The prod kernel still gets these sectors' value-added shares, as now.
- `prod.trend_ex_rice` (V3-59) keeps its meaning.

## 3. Levers (`core_v3.yaml`)

| Lever | Tier | Default | Note |
|---|---|---|---|
| `crop.on` | policy | 1 | 0 = the old path exactly (rice.supply_factor, capacity growth) |
| `rice.crop_real` | calibration | round 6 crop / 988.2, dated by agricultural year from 1962-07 | 0 = use the rain |
| `crop.paddy_share` | calibration | 0.763 | share of rice_food on the rice harvests (area share; see 2.2) |
| `crop.other_food` | calibration | 1.0 | index of the other food crops |
| `crop.spice_idx` | calibration | 1.0 | pepper and cardamom inside the plantations index |
| `crop.coconut.plant_ha` | calibration | 9,480 | new planting a year at the cutover price, real-Kerala basis (the index is a ratio) |
| `crop.coconut.plant_elast` | calibration | 0.3 | planting response to the real nut price |
| `crop.coconut.bearing_lag` | calibration | 7 | years to bearing |
| `crop.coconut.yield_growth` | calibration | -0.012 | a year, per bearing ha |

The coconut index is a ratio, so the planting rate is on the real-Kerala basis of the area series; no kingdom scale is needed.

## 8. Built (2026-11-22)

`sim/kerala_sim/core_v3/crop_core.py`, wired in `tick.py` (after world_boundary), `production.py` and `market_trade.py`. Tests are in
`tests/test_core_v3_crop.py`. Assumptions V3-62 to V3-65 hold the results, including the deep 1965-66 reserve squeeze.

## 4. Tests

1. With `crop.on` = 0, the 1962-66 path equals the current one: outputs, CPI and growth are the same to round-off.
2. Calendar 1965 rice output falls 6-8% from 1964, not 12%.
3. The plantations index is 1.0 at 1962-01 (±0.5%), and rubber tonnes rise more than 30% by 1966-12.
4. The coconut index in 1966 is within 0.97-1.07 of 1961.
5. The ledger invariants hold.

## 5. What is expected to change

- 1965 real growth gets less negative: the rice fall halves, and rice weighs about half as much in its sector.
- Plantation output grows faster from 1963, with rubber maturing.
- Coconut stays nearly flat.

## 6. Assumptions to log

- **V3-62:** the rice dating, the series choice and the paddy share.
- **V3-63:** the plantations wrap.
- **V3-64:** the coconut vintages.
- **V3-65:** who owns growth.

## 7. Questions for the final Gemini round

1. Farm-gate value of tapioca, banana, pulses and vegetables in Kerala, 1960-61 (the value share of rice).
2. Coconut planting response to the copra price in Kerala (published elasticities), and the share of non-bearing palms in the 1960s
   area.
3. Coconut yield decline from root wilt by district, 1960-80.
4. Rubber yield by tapping age and clone (RRII 105, PB 86), and tapped area by year, 1960-75.
5. Coconut and rice area in Kanyakumari, Shenkottai and South Canara, 1961 (the kingdom scale).
