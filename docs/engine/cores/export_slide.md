# Sliding-scale export duty and Commodity Stabilisation Fund (`sim/kerala_sim/core_v3/export_slide.py`)

**Switch:** `export.slide.on` (default 1; 0 = nothing is computed and the fund stays at its cutover balance).
**V3-numbers:** V3-249 and its Neon amendment (`export.slide.deflate` 1). See `collab/core-v3/ASSUMPTIONS.md`. **Design source:** the old World commodities engine (A-M50d, A-CM1, A-CM2; `kits/commodity.month_step`), the 1950 rule for rubber, pepper and tea; Neon review of the sliding duty.

## Purpose
Models the windfall export duty of the 1950s: when a commodity's world price rises above its base, exporters pay part of the excess to the government, and when it falls below the base for long enough the fund pays growers the shortfall. It is the commodity-stabilisation mechanism of the legacy engine, rebuilt on v3's relative world prices.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.fund` | vector of 5 channels, Rs lakh | the Commodity Stabilisation Fund by channel (rubber, pepper, tea, cashew, coconut oil); scaled so the total equals the ledger's `gov fund` account |
| `self.fund0` | vector | the cutover fund |
| `self.below` | vector of run lengths, months | months running below base, per channel |
| `self.ring` | list of 36 per channel | price relative to the cutover, last 36 months (the moving base) |
| `h["slide_X"]` | vector of 13 sectors | last month's exports (duty base) |

## Model
- **Sliding-scale windfall duty (price-band rule):** a share of the price above a moving base is taxed away. With `rel = wp / b` the duty is
  `rate x V x (1 - 1/rel)` above the base (`export.slide.rate`, 1950 rule for rubber, pepper and tea). Ad hoc rule with a 1950 source.
- **Commodity stabilisation fund (buffer stock with a moving base):** the fund takes `export.slide.reserve_share` of the duty and pays the shortfall
  after `export.slide.release_after` months below base, the base being the mean of the last `export.slide.months` months (or `export.slide.base` if fixed). Ad hoc rule.
- **Ledger instrument:** the fund is a reclassification of government deposits (`fund` account), so it is stock-flow consistent with the fiscal core.

Equations with their levers:
- Duty (above base): `duty_c = rate_c x V_c x (1 - 1/rel_c)`, with `rate_c = export.slide.rate[c]` and `rel_c = wr_c / base_c`.
- Release (below base for `export.slide.release_after` months): `want_c = rate_c x V_c x (1/rel_c - 1)`, paid `min(want, fund + into)`.
- Fund: `into_c = export.slide.reserve_share x duty_c`; `fund_c <- fund_c + into_c - rel_amt_c`.

## How it works (each month; yearly steps marked)
1. **Calibration (once).** Legacy fund (`fund`), below-base runs and 36 months of price history are read from the approved World at the cut (`load_slide`, cached). The fund is scaled to the ledger's `gov fund` balance (the ledger is authoritative).
2. **Channel value.** Export value `val_c = sum over groups g of X_g x (w_gc x wp_c) / p_g`, where `X_g` is last month's exports of the group (plantations, coir and coconut, cashew), `w_gc` the channel weight, `wp_c` the world price, and `p_g` the group's border price. Last month's exports because the duty is fixed before this month's exports exist.
3. **Prices.** With `export.slide.deflate` 1, `wr = wp / import_world_idx` (the price against the world price level). `rel = wr / base`, where `base` = the mean of the last `export.slide.months` (36) months of `wr`, or a fixed base from `export.slide.base` if set.
4. **Duty (windfall).** `duty_c = rate_c x val_c x (1 - 1/rel_c)` when `rel_c > 1`, else 0. Half the price above the base (`rate` 0.5) for rubber, pepper and tea; 0 for cashew and coconut oil.
5. **Release.** `below_c` counts consecutive months with `rel_c < 1`. When `below_c >= export.slide.release_after` (3): `want_c = rate_c x val_c x (1/rel_c - 1)`.
6. **Fund.** `into_c = reserve_share (0.3) x duty_c`. `rel_amt = min(want, fund + into)`. `fund += into - rel_amt`.
7. **Payments.** The total duty `d` is paid by exporters to government (`tax:windfall_duty`). The total release `r` is paid to growers through `m["transfers"]` before households read their income. The ledger moves `into - r` from treasury deposits into the fund account (`fund_move`, V3-249).
8. **Revenue.** `slide_revenue = d - into` (the duty not put into the fund) is added to fiscal revenue (`fiscal.settle`).
9. **Effective rate.** `m["export_duty_eff"] = duty_c / val_c` by channel (read by the world-price core instead of stacking its own rate).
10. **After (month end).** `h["slide_X"]` is set to this month's exports (`m["X_s"]`); the ring of relative prices is extended with `wr`.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `world_boundary` | `cal["world_price"]`, `cal["import_world_idx"]`, `cal["export_channel_w"]` |
| production / market_trade | `h["slide_X"]` (last month's exports by sector), `m["X_s"]` (month end) |
| `ledger` | the `gov fund` balance at calibration |
| `load_slide` cache | `OUT/slide_1961-12.pkl` (legacy fund, below-base runs, 36-month price ring) |
| Levers | `export.slide.on`, `export.slide.deflate`, `export.slide.base`, `export.slide.months`, `export.slide.rate`, `export.slide.release_after`, `export.slide.reserve_share` |

## Outputs
| To | What |
|---|---|
| `fiscal` | `m["slide_duty"]` (posted as `tax:windfall_duty`), `m["slide_revenue"]` |
| `finance` | `m["slide_fund_move"]` (ledger `fund_move`) |
| `fiscal` / households | `m["transfers"]` increased by the release `r` (paid to growers) |
| report | `m["slide"]` (duty, release, to_fund, fund, eff, rel, base, value), `m["export_duty_eff"]` |

## Levers
Defaults from `sim/policy/params/core_v3.yaml`.

| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `export.slide.on` | 1 | switch | policy | sliding duty and fund on (V3-249) |
| `export.slide.deflate` | 1 | switch | calibration | price deflated by world price level (Neon review) |
| `export.slide.base` | [0, 0, 0, 0, 0] | price relative (0 = moving) | policy | fixed base by channel; 0 = moving base |
| `export.slide.months` | 36 | months | calibration | length of the moving base (legacy 36) |
| `export.slide.rate` | [0.5, 0.5, 0.5, 0, 0] | share of the excess | policy | duty and release rate by channel (rubber, pepper, tea; cashew and coconut oil 0) |
| `export.slide.release_after` | 3 | months | policy | months below base before the fund pays out |
| `export.slide.reserve_share` | 0.3 | share | policy | share of duty put into the fund (rest is revenue) |

## Calibration and data
- Fund at the cutover: 67.27 lakh (V3-249; from the approved World's legacy `fund`, by channel; scaled to the ledger).
- Below-base runs and the 36-month price history of the five channels come from the approved World's commodities engine (`world.by_key["commodities"]`) relative to the cut month. Prices are from the drivers of the World (`drivers.price`).
- The rates (0.5 for rubber, pepper, tea) are the 1950 rule. Cashew and coconut oil are 0 (no legacy rule). The reserve share 0.3 and the "rest is ordinary revenue" split are GUESS (the old engine sent the duty to a Development Fund, which v3 does not have).

## Tests
Not determined from the permitted sources. The docstring says the off path leaves the fund at the cutover balance. See `sim/tests/` for the list.

## Known faults, held items and policy decisions
- **Policy decision (held):** the split of duty between fund and revenue (`export.slide.reserve_share` 0.3) is a GUESS; the Development Fund of the old engine is not in v3. Canon question for the user.
- **Policy decision (held):** cashew and coconut oil have no duty (rate 0). No legacy rule; canon question.
- **Engine note (V3-249 amendment):** `export.slide.deflate` 1 treats a structural fall in world prices as not a cycle (Neon review).
- **Note:** `m["export_duty_eff"]` replaces the rate stack in the world-price core; the two must not both apply the duty.
