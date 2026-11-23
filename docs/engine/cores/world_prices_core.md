# world_prices_core (`sim/kerala_sim/core_v3/world_prices_core.py`)

**Switch:** `wp.on` (default 1; 0 = the world boundary's recorded paths and shocks stand, bit-identical).
**V3 numbers:** V3-257 (see `collab/core-v3/ASSUMPTIONS.md`). **Design source:** Neon round 12 section 7 (review points 1 and 8 of `collab/core-v3/NEW-CORES-R12.md`) and Hydrogen round 12 item 7.

## Purpose
Makes the world prices of Kerala's four export commodities (cashew, pepper, coir, rubber) respond to Kerala's own supply. Kerala's export volume and the rivals' lagged supply set a price factor against the price the world boundary would give. Cashew, pepper and coir are price-makers; rubber is nearly a price-taker (Kerala about 0.1 percent of world exports), so its effect is small.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `buf[i]` (object) | LagBuffer(96), price level | history of the final price per commodity (lagged 12-month means for rivals' planting) |
| `qbuf[i]` (object) | LagBuffer(12), volume ratio | 12-month history of Kerala's export volume over its first-month value |
| `dev[i]` (object) | index, start 1 | rivals' supply deviation from their reference path (Nerlove partial adjustment) |
| `qk[i]` (object) | index, start 1 | Kerala's 12-month mean volume index |
| `off[i]` (object) | share | offered volume after duty and quota (the `quota` step output) |
| `q0` (object) | volume | first-month volume per commodity (the base for the index) |
| `cal["world_price"]` (state.cal) | 4 vector (channels: rubber 0, pepper 1, cashew 3) | final world price level handed on (ones at the start) |
| `hist["wp"]` | f, qk, dev | last price factor, volume index and rival deviation |

## Model
- **Inverse-demand world price with a constant-elasticity demand curve** (Hydrogen item 7; Neon section 7): the price factor f_i = (supply_i / D_i)^(-1/eps_d_i), where supply mixes Kerala's volume index and the rivals' supply, and D_i is the reference demand. Clipped to [wp.clamp]. Source: Neon section 7.
- **Share-weighted supply aggregate** (ad hoc rule with a Hydrogen share): supply = s0 qK + (1 - s0) QRref dev; s0 is Kerala's cutover share of world exports (`wp.share0`).
- **Reference demand with synthetic substitution** (Hydrogen item 7): D = (s0 qKref + (1 - s0) QRref) exp(-g_synth t).
- **Nerlove supply response with gestation** (`common.nerlove`, Nerlove 1958 partial adjustment): dev' = dev + (lam/12)(entry x Pbar^eps_s - dev), where Pbar is the 12-month mean price that ended `lag` months ago (`LagBuffer.lagged_mean`). Source: Neon section 7 (Nerlove with gestation).
- **Reference paths** (ad hoc rule): qKref = (1 + gk_ref)^t and QRref = (1 + gk_ref + g_r_rel)^t, with t = (n - 1)/12. The baseline price is flat because the reference paths cancel.
- **Lagged 12-month mean volume** (ad hoc rule): Kerala's volume index is a 12-month mean so one bad month does not move the price (Neon).
- **Duty and quota trims** (ad hoc rule): offered volume off_i = (1 - duty_i)^kel x quota_i for cashew (duty channel 3) and pepper (channel 1); off_coir = quota_coir; applied to the export multiplier `xs_mult`.

## How it works (each month; yearly steps marked)
Order: `step` runs right after world.step; `quota` after support.step; `after` at the end of the month.
1. **Gate.** If `wp.on` <= 0, return.
2. **Time.** t = max(n - 1, 0)/12; month 1 is the reference (qK = 1 there).
3. **Reference paths.** qkref = (1 + gk_ref)^t; qrref = (1 + gk_ref + g_r_rel)^t.
4. **Reference demand.** D = (s0 qkref + (1 - s0) qrref) exp(-g_synth t).
5. **Rivals (Nerlove).** For each commodity i: pbar = mean of the 12 months of price that ended lag_i months ago; dev_i <- dev_i + (lam_i/12)(rival_entry_i x pbar^eps_s_i - dev_i).
6. **Supply and price factor.** supply = s0 qK + (1 - s0) qrref dev; f_i = clip((supply_i / D_i)^(-1/eps_d_i), wp.clamp_lo, wp.clamp_hi); f = 1 in the cutover month (n <= 1).
7. **Final price.** final_i = exog_i f_i, where exog = [cashew channel, pepper channel, 1.0 (coir), rubber channel] from the world boundary; pushed to buf_i.
8. **Channel prices.** cal["world_price"] for channels rubber, pepper and cashew = final.
9. **Border prices.** m["border"][g] = (w . wp + (1 - sum w) cf) x E for each export channel group g, with cf = f_coir for coconut_coir and 1 otherwise; E is the rupee exchange rate.
10. **Quota and duty (`quota`).** off = [(1 - duty_cashew)^kel q_cashew, (1 - duty_pepper)^kel q_pepper, q_coir, 1]; mult on the export multiplier `xs_mult` is off_cashew (sector 3), off_coir (sector 2), and 1 - w_pepper (1 - off_pepper) on the plantations line; applied only if any entry differs from 1.
11. **Volume index (`after`).** vol = [X_s[3]/bd[3] (cashew), spice_idx x off_pepper (pepper), X_s[2]/bd[2] (coir), rubber tonnes from the plantations output]; q0 is the first-month value; qbuf_i gets vol_i/q0_i; qk_i = 12-month mean of qbuf_i (used next month).
12. **Published.** `m["world_prices"]`: f, price, qk, rival (qrref x dev), share_k (s0 qK / supply), dev, D, offered (off).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| state.cal (set by world_boundary) | `cal["world_price"]` (exogenous channel prices; ones at the cutover) |
| state.cal (set at calibration) | `cal["export_channel_w"]` (channel weights by sector group) |
| sim.m (set elsewhere) | `m["export_duty_eff"]` (sliding duty; pepper channel 1, cashew channel 3) |
| sim.m (set elsewhere) | `m["E"]` (rupee exchange rate), `m["X_s"]` (sector exports), `m["bd"]` (base volumes; producer module not checked) |
| crop | `m["crop"]["pl_tonnes"]` (rubber tonnes), `crop.spice_idx` (lever) |
| levers | all `wp.*` (eps_d, eps_s, lag, lam, gk_ref, g_r_rel, g_synth, share0, rival_entry, clamp, quota, kel), `crop.spice_idx` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| sim.m | `m["border"][g]` (border prices by export group, rupee terms; updated in place; the facts sheet lists `border` as read) |
| export volumes | `m["xs_mult"]` (multiplier on exports: cashew, coir, pepper line) |
| sim.m | `m["world_prices"]` (detail) |
| state.cal | `world_price` (carried to next month) |
| state.hist | `wp` (f, qk, dev) |
| ledger | none directly; trade and fiscal carry the money |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `wp.on` | 1 | switch | calibration | 1 = the core runs; 0 = boundary path |
| `wp.eps_d` | [0.65, 0.43, 1.05, 0.275] | elasticity | calibration | world demand price elasticity (cashew, pepper, coir, rubber; Hydrogen midpoints) |
| `wp.eps_s` | [0.5, 0.65, 0.3, 0.0] | elasticity | calibration | rivals' long-run supply elasticity; rubber 0.0 (see Known faults) |
| `wp.lag` | [48, 36, 12, 72] | months | calibration | gestation lag before a price reaches rival planting (Neon) |
| `wp.lam` | [0.35, 0.35, 0.35, 0.35] | a year | calibration | rivals' annual adjustment speed (GUESS; half-life about two years) |
| `wp.gk_ref` | [0.035, 0.0, 0.03, 0.07] | a year | calibration | reference growth of Kerala's export volume (old path) |
| `wp.g_r_rel` | [0.111, 0.052, 0.036, 0.0] | a year | calibration | rivals' reference growth over Kerala's (from the falling Kerala share, Hydrogen item 7) |
| `wp.g_synth` | [0, 0, 0.01, 0] | a year | calibration | synthetic substitution (fall in world demand); coir 0.01 is GUESS |
| `wp.share0` | [0.81, 0.36, 0.63, 0.001] | share | calibration | Kerala's share of world exports at cutover (Hydrogen item 7; India 1960 shares) |
| `wp.kel` | 0.3 | elasticity | calibration | offered volume to net-of-duty price elasticity |
| `wp.clamp` | [0.3, 3.0] | bounds | calibration | price factor bounds (Neon: no explosion above five times the base; positive price) |
| `wp.quota` | [1, 1, 1, 1] | share | policy | share of exportable surplus released (marketing board or cartel) |
| `wp.rival_entry` | [1, 1, 1, 1] | x | policy | dated shift of rivals' target supply (Neon rival entry shock) |
| `crop.spice_idx` | 1.0 | index | calibration | pepper and cardamom volume index inside plantations (V3-63) |

Dated changes: none recorded in the facts sheet.

## Calibration and data
- `wp.share0`: Hydrogen item 7 (India's 1960 shares: cashew 88, pepper 38, coir and rubber per the lever note).
- `wp.g_r_rel`: from the falling Kerala share (ratio of rivals to Kerala, 1960 to 1975) in Hydrogen item 7.
- `wp.eps_d`: midpoints of the Hydrogen item 7 ranges (cashew 0.45 to 0.85; pepper 0.25 to 0.6; others per lever note).
- `wp.lag`: Neon's gestation values (cashew 48, pepper 36, coir 12, rubber 72).
- `wp.gk_ref`, `wp.lam`, `wp.g_synth` (coir 0.01), `wp.kel`: GUESS or Neon values, marked in the lever notes.
- Starting prices are ones (`world_boundary` sets `cal["world_price"] = ones`), so the rival target is 1 at the start and the buffer fill of 1.0 matches.

## Tests
- `sim/tests/test_core_v3_wp.py` (9 tests): `test_off_publishes_nothing_and_prices_stay_the_boundary_s`; `test_cutover_month_is_neutral`; `test_baseline_price_is_flat_and_shares_follow_hydrogen`; `test_red_flags_prices_positive_bounded_share_below_one_rubber_taker`; `test_quota_raises_price_then_rivals_erode_it_after_the_gestation_lag`; `test_rival_entry_enters_through_the_adjustment_not_a_jump`; `test_duty_is_read_from_the_sliding_duty_not_levied_again`; `test_ensemble_balances_and_stays_bounded`.
- `sim/tests/test_core_v3_r12cores.py` covers the switch-off path (`wp.on`).
- Note: the brief said this core had no test file of its own. `test_core_v3_wp.py` exists and should be cited instead. `sim/tests/test_econ_world_prices.py` also exists; not read here.

## Known faults, held items and policy decisions
- Held (docstring): pepper's own physical supply response in crop_core (spice_idx is a lever only); Kerala's coir volume is the whole coconut_coir sector; the export slide's value weights use the boundary price.
- Held (docstring): the coir factor reprices the border of coconut_coir's coir part, since no recorded coir price series exists.
- Policy decision: `wp.rival_entry` = 1 and `wp.quota` = 1 (no dated shock; no cartel) by default.
- Unresolved (lever value vs note): `wp.eps_s` rubber default is 0.0, while the lever note cites Hydrogen's long-run rubber value of 0.45 (the note is truncated in the facts sheet). Rubber is a near-taker, so the 0.0 may be intended; not confirmed. Check the full note in the lever file.
- Bug (doc drift): the docstring says the pepper volume is `crop.spice_idx` x the quota. The code uses `spice_idx` x `self.off[1]`, which is the quota times the duty trim (1 - duty)^kel. Decide which is meant; the code is not changed here.
- Note (code): cashew and coir volumes come from X_s / bd, so the quota enters them only through `xs_mult`; pepper uses the offered volume directly. Flag only.
