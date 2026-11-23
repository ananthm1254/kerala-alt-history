# world_boundary (`sim/kerala_sim/core_v3/world_boundary.py`)

**Switch:** "always on" for the boundary; the two channels that change behaviour are `world.recorded_prices` (default 1) and the shock mode (`sim.shocks`, off in canon).
**V3 numbers:** V3-9, V3-10, V3-73 (cutover date as a parameter), V3-86 (unattended rule steps in `dev_mult`), V3-87 (recorded world prices), V3-201 (rupee and Indian import share). See `collab/core-v3/ASSUMPTIONS.md`. **Design source:** Gemini part 5 (stochastic economy).

## Purpose
The boundary between Kerala and the outside world: the weather that drives the rice crops, the world prices of Kerala's five export commodities, the exchange rate with the peg, and the world price of imports. Canon runs use recorded rain and recorded prices with no shocks; ensemble runs add a climate-epoch bootstrap and correlated price shocks.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `cal["weather_year"]` | dict year to year | Which historical rain year each simulated year reads (canon: its own year, or 1901 + y mod 60; ensemble: a keyed draw 1901-1960) |
| `cal["rice_idx"]` | dict year to {virippu, mundakan, puncha} | Crop indices by year; the cutover year is neutral (1.0) |
| `cal["price_u"]` | array of 5 | AR(1) log deviation of the five world prices (ensemble only) |
| `cal["world_price"]` | array of 5, relative | World prices of rubber, pepper, tea, cashew, coconut oil |
| `cal["export_channel_w"]` | dict group to array of 5 | Weights of each export group on each world price (from cutover export lines) |
| `cal["rec_idx"]` | dict channel to monthly array | Recorded price relative to the cut-year mean (rubber, tea, coconut oil; V3-87) |
| `cal["import_world_idx"]` | scalar | World import price index |
| `cal["border"]` | dict group to scalar | Border price of each export group in KRs |

## Model
- **Block bootstrap of weather years (climate epoch), ensemble only.** A whole historical rain year is drawn from 1901-1960 per simulated year; the draw is keyed by (seed, year). Source: Gemini part 5.
- **AR(1) on log world-price deviations with correlated Gaussian innovations.** `u_t = clip(rho u_{t-1} + eps_t, -3 sigma, 3 sigma)`, `eps ~ N(0, Sigma)` with `Sigma_ij = sigma_i sigma_j R_ij`; the price is `ln P = u - sigma^2/2` (lognormal with mean 1). Source: Gemini part 5. The correlation structure (`shock.corr`, `shock.corr_coconut_rubber`, `shock.corr_tea`) is a calibration.
- **Recorded-path deviation (ad hoc rule).** The recorded World Bank Pink Sheet index multiplies the price, so canon prices follow the recorded path; pepper and cashew have no series and are held at 1 (V3-87).
- **Exchange-rate pass-through (ad hoc rule).** Border price of each export group is the channel-weighted world price times the rupee-peg multiple.
- **Import price drift (ad hoc rule).** Compound drift of world import prices, with the rupee-priced share moving with the rupee.

## How it works (each month; yearly steps marked)
1. Weather year (`weather_year`): canon uses the year's own rain if it is in the rain table, else `1901 + (y mod 60)`; ensemble draws `1901 + U{0..59}` keyed by year.
2. Rice crop indices (`step`): once a year, `rice_idx[y] = kits.crop_indices(weather_year(y), weather_year(y-1))` (yearly step). Monthly rice profile `rice_profile_m` and rain ratio `rain_ratio` are read from the rain table for the weather year.
3. World prices (`step`): in ensemble mode `u_t = clip(rho u_{t-1} + L e, -3 sigma, 3 sigma)` with `e` the correlated draw; `wp = exp(u - sigma^2/2)`. Canon: `wp = 1`.
4. Recorded path (V3-87): if `world.recorded_prices` is 1, `wp = wp x rec_idx[channel][months since cut]`.
5. Exchange rate: `E = fx.border_mult x dev_mult` (`dev_mult` is the V3-86 unattended-rule step; 1.0 at the peg).
6. Border price per export group: `border_g = (w_g . wp + (1 - sum w_g)) x E`, where `w_g` are the channel weights of the group.
7. World import price index (V3-201): `import_world_idx = (1 + world.import_inflation)^(n/12) x (1 - india.import_share + india.import_share x india.rupee)`, with `n` the months since the cut (V3-73).

Yearly steps: 1 (weather year) and 2 (crop indices).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| Rain table | `kits.rain_arrays()` (historical rain year by month, 1901-1960) |
| Recorded prices | `sim/data/manual/world_prices_1960_1980.csv` (World Bank Pink Sheet, V3-87) |
| Export lines | `state.marks["export_lines"]` (cutover weights) |
| Levers | `fx.border_mult`, `world.recorded_prices`, `world.import_inflation`, `india.import_share`, `india.rupee`, `shock.rho`, `shock.sigma`, `shock.corr`, `shock.corr_coconut_rubber`, `shock.corr_tea` |
| State | `hist["dev_mult"]` (V3-86) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| sim.m | `E` (KR per foreign unit), `border` (group border prices), `import_world` (import price index), `rain_ratio`, `rice_profile_m` |
| state.cal | `border`, `export_channel_w`, `import_world_idx`, `price_u`, `rec_idx`, `rice_idx`, `weather_year`, `world_price` |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `fx.border_mult` | 1.0 | x | policy | KRs price of foreign currency relative to the peg (1.30 = a 30 percent devaluation) |
| `world.recorded_prices` | 1 | 0/1 | policy | V3-87: follow the recorded Pink Sheet path |
| `world.import_inflation` | 0.02 | a year | policy | Drift of world import prices (recorded post-1961 path not loaded, V3-10) |
| `india.rupee` | 1.0 | x | policy | V3-201: rupee in KRs; 0.6347 from 1966-06 (devaluation of 6 June 1966) |
| `india.import_share` | 0.6 | share | calibration | V3-201: share of imports by value that are rupee-priced goods from India (GUESS) |
| `shock.rho` | [0.9, 0.88, 0.85, 0.85, 0.88] | AR(1) | calibration | Rubber, pepper, tea, cashew, coconut oil |
| `shock.sigma` | [0.065, 0.075, 0.045, 0.055, 0.06] | log sd | calibration | Same order |
| `shock.corr` | 0.3 | correlation | calibration | Pairwise correlation of price shocks (Gemini part 5) |
| `shock.corr_coconut_rubber` | 0.45 | correlation | calibration | Coconut oil and rubber |
| `shock.corr_tea` | 0.15 | correlation | calibration | Tea with the others |

## Calibration and data
The cutover is neutral: crop indices are 1.0 in the cutover year (V3-9), prices are 1.0 at the cutover, and the border price is the cutover price. Recorded prices come from the Pink Sheet file (V3-87); the rubber, tea and coconut oil series have data, pepper and cashew do not. Shock parameters are from Gemini part 5 (calibration, not verified against price histories here). `india.import_share` (0.6) is a GUESS.

## Tests
Not determined from the facts sheet: no test files importing `world_boundary` are listed.

## Known faults, held items and policy decisions
- Held item: `world.import_inflation` drift is used because the post-1961 import price path is not loaded (V3-10).
- Held item: pepper and cashew have no recorded series and are held at the cutover level (V3-87).
- Held item: `india.import_share` is a GUESS (V3-201).
- Policy decision: the 1966 rupee devaluation is a dated lever (`india.rupee`), not a war model (V3-201).
- Engine note: `world_boundary.py` says `fx.border_mult` is the peg; the `dev_mult` term is the V3-86 unattended-rule step, so the exchange rate is `fx.border_mult` x `dev_mult`.
