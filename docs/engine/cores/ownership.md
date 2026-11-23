# ownership (`sim/kerala_sim/core_v3/ownership.py`)

**Switch:** `own.on` (default 1; 0 = the path before it, bit-identical) or "always on".
**V3 numbers:** V3-239 to V3-243 (see `collab/core-v3/ASSUMPTIONS.md`). V3-253 closes V3-242 (the FDI response core). **Design source:** `collab/core-v3/MALAYSIA-POLICIES.md`, "Update (2026-11-23): foreign ownership for every sector"; decision log 2026-11-23 (foreign ownership restored in v3; estates bought by domestic groups during the year runs).

## Purpose
Says who owns the operating surplus of each of the 13 sectors, and what a change of owner does to the money that leaves the kingdom. Foreign ownership was restored in v3: European and Indian-from-outside-Kerala owners keep a share of each sector's profit, and the share changes when estates or firms are sold, diluted by a rule, or added to by new FDI. The core does not model the sales market itself; sales are dated rows in `own.sale`.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `state.hist["own"]["dom"]` | {eu, in} each length-13 array, share | Foreign share sold to Kerala domestic groups, cumulative |
| `state.hist["own"]["state"]` | {eu, in} each length-13 array, share | Foreign share sold to the state, cumulative |
| `state.hist["own"]["queue"]` | list of dicts {buyer, left, each, n, sector, owner} | Unpaid instalments of sale prices (paid to the seller in foreign exchange) |
| `state.hist["own"]["log"]` | list of dicts {label, sector, owner, share, price, buyer} | Record of every sale that has happened |
| `m["own"]` (sim.m, per month) | dict | Profits by owner, state receipt, sale payments, FDI profit, effective shares by sector |

## Model
- **Stock-flow profit rule (ad hoc rule).** Profit outflow is the owners' payout ratio times the change in foreign share against the cutover share, applied to each sector's surplus. No behavioural model of owners.
- **Dilution cap (ad hoc rule, after India's FERA 1973 band).** If European plus Indian shares in a sector exceed `own.cap`, the excess is sold to domestic groups at `own.cap_mult`.
- **Sale price (ad hoc rule).** A price multiple of the annual profit the share sent abroad, paid in equal monthly instalments (a queue, not an interest-bearing debt).
- **Lever-driven shares (no endogenous ownership model).** New foreign stakes are set by levers `own.foreign_share.<sector>` and `own.india_share.<sector>`; new FDI feeds the foreign share through `own.fdi_sector`.

## How it works (each month; yearly steps marked)
1. Posts are cleared; the layer does nothing if `own.on` is 0 (`Ownership.active`). The surplus of each sector is taken as `max(surplus, 0)`, with the public administration, education and health sector set to zero (`Ownership.pre`).
2. Sales dated to this month (`own.sale` rows whose `date` matches the label) are added to the sale list. If `own.cap` is below 1, the excess over the cap is added as a further sale to domestic groups (`Ownership.pre`, cap block).
3. For each sale, with `eff_i` the share still foreign in sector i: `amt = clip(share, 0, 1) x eff_i`. Price: `price = mult x 12 x own.payout x surplus_i x amt`, where `mult` is the row's `mult`, else `own.price_mult`. The amount is added to the `state` or `dom` bucket and the price is queued over `months` (default `own.pay_months`).
4. Effective foreign share, per owner k and sector i: `eff = lv - st - dm`, with `st = min(st_sold, lv)` and `dm = min(dm_sold, lv - st)` (`Ownership.split`), where `lv` is the lever share in force.
5. Firm-side profit change, per owner: `firm_net_k = own.payout x sum_i surplus_i x (eff_k,i + st_k,i - base_k,i)`. A negative value means profit stays in the kingdom (row to firm); a positive value leaves (row to the rest of the world).
6. State receipt: `state_in = own.payout x sum_k sum_i surplus_i x st_k,i` (row to government, non-tax revenue).
7. Instalments: each queued price pays `min(each, left)` per month, to the state or to domestic firms.
8. `own_row_net = firm_net_eu + firm_net_in - state_in + paid_dom + paid_state` (for the ration allowance).
9. New FDI by sector: `fdi_p = fdi_repat x own.fdi_sector`, and `fdi_share = fdi_p / (own.payout x surplus)`. If `fdi.endo.on` is 1 (V3-253), the completed-capital profit and share from the FDI core replace these (`fdi_core` outputs `rem_i` and `omega`). The FDI profit outflow is the one `fdi.repat` outflow, not a second one.
10. Yearly steps: none.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| Lever set | `own.on`, `own.payout`, `own.pay_months`, `own.price_mult`, `own.sale`, `own.cap`, `own.cap_mult`, `own.fdi_sector`, `own.foreign_share.<sector>`, `own.india_share.<sector>` |
| Finance | `s.sec.surplus` (sector operating surplus), `s.label` (month) |
| FDI | `m["fdi_repat"]`, `m["fdi"]["rem_i"]`, `m["fdi"]["omega"]` (when `fdi.endo.on`), `m["fdi_endo"]` |
| State | `state.hist["own"]` (prior shares, queue) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| Ledger | `m["own_posts"]`: `transfer:profit_abroad` (firm to row, European), `transfer:profit_india` (firm to row, Indian), `transfer:own_profit_state` (row to government), `transfer:own_sale` (firm to row, or government to row when the state buys) |
| Ration allowance | `m["own_row_net"]` |
| Reporting | `m["own"]` (profits, state receipt, sale payments, FDI profit, `fdi_share`, `eu_share`, `in_share`, sales this month) |
| History | `state.hist["own"]` |

Finance calls `Ownership.pre` after the FDI lines (`Finance.pre`).

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `own.on` | 1 | 0/1 | policy | V3-239: the ownership layer (profit on a change of foreign shares, sales, cap, FDI profit by sector) |
| `own.payout` | 0.5 | share | calibration | V3-239: share of a sector's operating surplus that owners take out as profit (GUESS) |
| `own.sale` | [] | list | policy | V3-240: dated sales, rows {sector, owner eu or in, share, date YYYY-MM, mult, buyer domestic or state, months} |
| `own.price_mult` | 5.0 | x | policy | V3-240: default price multiple of a sale on the annual profit sent abroad (design value) |
| `own.pay_months` | 12 | months | policy | V3-240: months of instalments for a sale (GUESS) |
| `own.cap` | 1.0 | share | policy | V3-241: dilution cap on foreign share (1 = none); dated |
| `own.cap_mult` | 3.0 | x | policy | V3-241: price multiple of shares sold under `own.cap` (GUESS; forced sale) |
| `own.fdi_sector` | per sector list (sums to 1) | share by sector | policy | V3-242: split of new FDI over the 13 sectors (GUESS) |
| `own.foreign_share.<sector>` | 1947 register (cutover value) | share | calibration | V3-239: European share of the sector's surplus; dated values move money |
| `own.india_share.<sector>` | 1947 register (cutover value) | share | calibration | V3-239: Indian (from outside Kerala) share of the sector's surplus |

## Calibration and data
The cutover shares are the 1947 register carried to 1961 unchanged (V3-239). At the cutover month the shares move no money: the 1961 calibration of incomes and the balance of payments already contains the profit the foreign owners took out. Only changes move money. `own.payout` (0.5) and the sale multiples (`own.price_mult` 5, `own.cap_mult` 3) are GUESS values; `own.fdi_sector` is a GUESS split (factories 0.7, other traditional 0.1, transport and tourism 0.1, IT and business 0.1).

## Tests
Not determined from the facts sheet: the sheet lists no test files importing `ownership`. The off path (`own.on` 0) is recorded as tested in V3-239 (60 months, plain and shocks seed 7, bit-identical to commit d38f482b, with GDP, CPI and cover compared).

## Known faults, held items and policy decisions
- Policy decision: estates sold to domestic groups during the year runs (decision log 2026-11-23). Sales are dated rows in `own.sale`, set by the year cycle, not an endogenous market (V3-240).
- Policy decision: the `own.cap` dilution rule (V3-241; a FERA-style band) is off by default (1.0).
- Held item: `own.payout`, `own.price_mult`, `own.cap_mult`, `own.pay_months` and `own.fdi_sector` are GUESS values awaiting calibration (V3-239 to V3-242).
- Source gap: the facts sheet finds no ASSUMPTIONS entry for V3-242 and V3-243, and it cites a V3-239 to V3-244 range in its V3-239 line. Not checked here (per instruction, ASSUMPTIONS was not searched); the page uses the V3-239 to V3-243 range given in the task.
