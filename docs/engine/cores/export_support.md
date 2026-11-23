# Export support: promotion and export credit (`sim/kerala_sim/core_v3/export_support.py`)

**Switches:** `export.promo.on` (default 1) and `export.credit.on` (default 1). Both 0 = the step returns at once (bit-identical).
**V3-numbers:** V3-250 (AUDIT-OLD-ENGINE row 14). See `collab/core-v3/ASSUMPTIONS.md`. **Design source:** legacy World `kits/export_promo.py` (T-0079 J4) and `kits/export_credit.py` (T-0112).

## Purpose
Two state supports for exporters. Promotion: the Export Promotion Board's spending builds a stock that raises Kerala's share of Western demand by sector, with diminishing returns. Export credit: the Reserve Bank refinances bank loans against export orders at a concessional rate, which the exporters receive as a subsidy and which lowers their effective price abroad.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.S` | Rs lakh | promotion stock (decays with a half-life) |
| `self.b0` | Rs lakh a year | the cutover board budget (first month's value) |
| `self.x0` | share | cutover saturation effect `x0 = S0 / (S0 + half_stock)` |
| `self.ring` | list of 12 | last 12 months of total exports (Rs lakh; the credit ceiling base) |
| `self.Xp` | vector of 13 | last month's sector exports |
| `self.cred0` | vector of 13 | cutover credit ratio (relief over exports) |

## Model
- **Goodwill stock with decay and saturation (Nerlove-Arrow type):** promotion spending builds a stock `S` that decays with half-life
  `export.promo.half_life`; its effect saturates as `S / (S + export.promo.half_stock)`. Standard advertising-stock form (the legacy kit `export_promo.py` is the source named in the header).
- **Concessional refinance (ad hoc):** the subsidy is the rate gap `max(lend - bank, 0)` times `export.credit.gap_cut` on the outstanding finance;
  outstanding finance is a take-up and financed-share rule, capped at `export.credit.ceiling_share` of 12-month exports.
- **Price response (ad hoc):** a multiplier on each sector's export share, `(1 + elast x relief/X) / (1 + elast x cred0)`, with `export.credit.elast`.
  A ratio-linear multiplier normalised to 1 at the cutover (not a named elasticity form).

Equations with their levers:
- Stock: `S <- S x 0.5^(1/export.promo.half_life) + export.promo.annual_lakh/12`; effect `x = S / (S + export.promo.half_stock)`.
- Share multiplier: `mult_s = (1 + ceiling_s x x) / (1 + ceiling_s x x0)`, `ceiling_s = export.promo.ceiling[s]`.
- Relief: `relief = export.credit.gap_cut x max(lend - bank, 0) / 12 x demand x scale`.
- Outstanding: `dem_s = export.credit.financed_share x export.credit.takeup x min(1, (X_s / output_s) / export.credit.ref_share) x X_s x export.credit.eligible_s x export.credit.loan_months`.
- Ceiling: `scale = min(1, export.credit.ceiling_share x sum(12-month exports) / sum(dem))`.

## How it works (each month; yearly steps marked)
1. **Promotion (if `export.promo.on`).**
   - Stock: `S = S x 0.5^(1/half_life) + annual_lakh/12` (half-life 48 months).
   - Effect: `x = S / (S + half_stock)` (half_stock 60 Rs lakh).
   - Share multiplier by sector: `mult = (1 + ceiling_s x x) / (1 + ceiling_s x x0)`, so the cutover is 1.
   - Extra spending: `extra = (annual_lakh - b0)/12` added to `G_purch`; only the change from the cutover budget is new spending (the rest is in the calibrated Plan).
2. **Credit (if `export.credit.on`).**
   - Interest concession: `relief = gap_cut x max(lend - bank, 0)/12 x demand x scale`, where `lend` is the lending rate (`m["r_L"]`), `bank` the Bank Rate (`m["bank_rate"]`), and `gap_cut` (2/3) is the share of the gap the RBK pays.
   - Demand (outstanding): `dem_s = financed_share x takeup x min(1, (X_s/output_s)/ref_share) x X_s x eligible_s x loan_months`.
   - Ceiling: `ceil = ceiling_share x sum(12-month exports)`; `scale = min(1, ceil/sum(dem))`, applied to all sectors together.
   - Posts `subsidy:export_credit` (RBK to firms) for `sum(relief)`.
   - Price effect: `ratio_s = relief_s / X_s`; `mult *= (1 + elast x ratio_s)/(1 + elast x cred0_s)` (elasticity 2.0).
3. **Output.** `m["xs_mult"] = mult` (read by `market_trade` only when this core is on). `m["export_support"]` reports stock, x, spend, extra, outstanding, relief, scale, ceiling.
4. **After (month end).** `Xp` is set to this month's exports; the 12-month ring is extended with the total.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `finance` | `m["r_L"]`, `m["bank_rate"]` (or `sc["lending_rate"]`, `sc["bank_rate"]` before the first month) |
| `market_trade` | `m["X_s"]` (end of month), `s.sec.output` |
| `load_promo` cache | `OUT/promo_1961-12.pkl` (the approved World's promotion stock at the cut: 18.43 lakh) |
| `ledger` | posts list `m["posts"]` (the subsidy post) |
| Levers | `export.promo.*`, `export.credit.*` (see Levers) |

## Outputs
| To | What |
|---|---|
| `market_trade` | `m["xs_mult"]` (sector export multiplier) |
| `fiscal` / `finance` | `m["G_purch"]` raised by `extra` (promotion); `subsidy:export_credit` post (RBK to firm) |
| report | `m["export_support"]` |

## Levers
Defaults from `sim/policy/params/core_v3.yaml`.

| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `export.promo.on` | 1 | switch | policy | Export Promotion Board stock on (V3-250) |
| `export.promo.annual_lakh` | 3.17 | Rs lakh a year | policy | board's budget as paid at the cutover (dated changes allowed) |
| `export.promo.half_life` | 48 | months | calibration | half-life of the promotion stock (legacy) |
| `export.promo.half_stock` | 60.0 | Rs lakh | calibration | stock at which the effect is half its ceiling |
| `export.promo.ceiling` | [0, 0.03, 0.08, 0.08, 0, ..., 0.06, ...] | share | calibration | ceiling of the share gain by sector (coir and cashew 0.08, plantations 0.03, modern manufacturing 0.06; weak) |
| `export.credit.on` | 1 | switch | policy | RBK export refinance on (V3-250) |
| `export.credit.eligible` | [0, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0] | 0/1 by sector | policy | sectors whose exporters can borrow on the concession |
| `export.credit.financed_share` | 0.9 | share | calibration | share of order value financed (legacy) |
| `export.credit.takeup` | 0.6 | share | calibration | take-up among eligible firms (legacy) |
| `export.credit.ref_share` | 0.15 | share | calibration | export share of output at which take-up is full |
| `export.credit.loan_months` | 3 | months | calibration | months of financed orders outstanding (90 days) |
| `export.credit.ceiling_share` | 0.084 | share | calibration | ceiling on outstanding as a share of 12-month exports |
| `export.credit.gap_cut` | 0.6667 | share | policy | share of the rate gap (lending over bank) paid by the RBK |
| `export.credit.elast` | 2.0 | x | calibration | price elasticity of exports to the concession |

## Calibration and data
- Promotion stock 18.43 lakh at the cut is read from the approved World (`commodities.promo_stock`, cached); the board's budget 3.17 lakh a year is the amount paid at the cutover.
- Sector share gains (`export.promo.ceiling`) are the legacy A-J4d values (weak, per ASSUMPTIONS V3-250).
- Credit parameters (financed share 0.9, take-up 0.6, loan months 3, ceiling 0.084, elasticity 2.0) are the legacy values from `export_credit.py`. `gap_cut` 0.6667 is the legacy two-thirds.
- No external data files are read here.

## Tests
Not determined from the permitted sources. The off path returns before any change (both switches 0).

## Known faults, held items and policy decisions
- **Policy decision (held):** the RBK concession (`gap_cut`, `eligible`) is a canon question: whether the 1960s RBK refinanced export orders in Kerala's form is not established here.
- **Estimate (held):** the promotion ceiling by sector is weak (legacy A-J4d, ASSUMPTIONS V3-250).
- **Note:** the credit and promotion blocks share one step. Setting only one switch to 0 leaves the other running.
- **Note (interaction):** the subsidy is posted to the ledger through `m["posts"]`, so it enters the reserve-floor backstop like any other flow (see `finance.md`).
