# informal_credit_core (`sim/kerala_sim/core_v3/informal.py`)

**Switch:** `inf.on` (default 1; 0 freezes the INF stocks) and `bank.port.on` (V3-233; when on, the portfolio sets the chitty target and the core's chitty flow is zeroed).
**V3 numbers:** V3-53 (informal credit, INF), V3-233 (households' money portfolio, which overrides the chitty flow). **Design source:** Neon round 2, section 4b; Hydrogen round 2 (AIRDIS 1961-62 informal share, branch counts).

## Purpose
Puts the informal moneylending and chitty (rotating savings) sector on the signed balance sheet as a sub-sector INF of households. Kerala's informal loans were about 80 percent of household debt at the cutover (AIRDIS 1961-62). The core lets the informal rate, defaults and formalisation respond to the cycle, so the share of credit that is informal moves with bank reach and with the debt-service burden.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `inst inf` (cal `cal["inf"]`) | dict | `F` formal household debt (held constant), `L0` informal loans at cutover, `T0 = L0 + F`, `Dch0`, `NW0`, `r0`, `dsr0` |
| `inf_loans` (INF asset, hh liability) | Rs lakh | informal loan stock `Lo` |
| `chitty` (hh asset, INF liability) | Rs lakh | chitty subscriptions `Dch` |
| `equity` (INF) | Rs lakh | owners' net worth claim `NW` |
| `deposits` (INF) | Rs lakh | INF deposits in banks (`Dinf`) |
| `h["inf_y_ema"]` | Rs lakh a month | EMA of cell gross income (income index) |
| `h["inf_ag_ring"]` | 13-month list | agricultural output (first two sectors of `m["out"]`) for the 12-month growth |
| `h["inf_phi"]` | index | branch-reach index |
| `h["inf_r"]`, `h["inf_d"]`, `h["inf_idx_prev"]`, `h["inf_gapshare"]` | rate / share | last rate, default rate, lagged income index, rationed share of demand |

## Model
- **Logit default rate (ad hoc logistic response).** `d = logistic(logit(d0) + a_dsr (dsr - dsr0) - a_ag dag) + default_shock`, clipped to [0, 1]. Default rises with the debt-service ratio and falls with agricultural growth.
- **Interest-rate pass-through with rationing premium (ad hoc, Neon).** The informal rate is a spread over Bank Rate plus default and rationing premia.
- **Chitty subscriptions with nominal-income growth (ad hoc).** Subscriptions grow with the log change in income.
- **Partial adjustment of lending (EMA / partial-adjustment form).** Loans move a fraction `speed` of the gap to a target, capped by a share of deposits.
- **Logistic-style formalisation with branch reach (ad hoc linear rule with clip).** Chitty moves to bank deposits in proportion to branch growth and the deposit-chitty rate gap.
- **Constant-elasticity credit demand (ad hoc).** `L* = T0 idx^eta (r/r0)^(-epsilon_r) - F`, a power demand curve in the income index and the rate ratio.

## How it works (each month; runs after the finance post)
1. **Income index.** `y = sum(cells.gross)`; `inf_y_ema += (y - inf_y_ema)/12`; `idx = inf_y_ema / sum(gross0)`.
2. **Informal rate.** `r_inf = min(r_cap, BankRate + s_inf + kappa_d d + kappa_gap gapshare)` (`step`). Uses the stocks at the start of the month and last month's default rate `d` and rationed share.
3. **Current flows.** `i_in = r_inf/12 x Lo` (hh to INF); `i_ch = r_chitty/12 x Dch` (INF to hh); owners' payout `payout x max(0, i_in - i_ch)` (INF to hh).
4. **Default and revaluation.** `dsr = r_inf Lo / (12 inf_y_ema)`; `dag` = 12-month growth of agricultural output; `d` as Model. Write-off `w = min(d/12 x Lo, Lo)` moves from INF's loans and equity to hh. If INF net worth is below zero, `hair = min(-NW, Dch)` reduces chitty (INF's liability), and `gamma_cont x hair` (off by default) runs from INF deposits to currency.
5. **Formalisation and new subscriptions.** `dphi = reach_growth/12`; `g = ln(idx / idx_prev)`; `sub = max(0, Dch g)`; `form = min(clip(lambda_br dphi + lambda_r (r_dep - r_chitty)/12, -0.02, 0.2) Dch, Dinf + sub)`; net chitty flow `net_ch = sub - form`. With the portfolio on (`bank.port.on`), `net_ch = 0` and `form` is taken from the portfolio's C flow.
6. **Residual lending.** `rr = r_inf / r0`; `demand = T0 idx^demand_elast rr^(-rate_elast)`; `L* = max(0, demand - F)`; `want = speed (L* - Lo)`; `dL = min(want, psi max(0, Dinf))` when `want > 0`, else `want`. Loans move from INF to hh.
7. **Gap and record.** `gapshare = max(0, L* - Lo)/L*` feeds next month's rate (step 2). `m["inf"]` records `L`, `F`, informal share `L/(L+F)`, `r`, `d`, `dsr`, `Dch`, `NW`, `Dinf`, write-off, haircut, formalisation, new loans, `L*`, gap and `phi`.

Cutover (`calibrate`): `L0 = share0/(1 - share0) x F`; `Dch0 = chitty_ratio x L0`; `NW0 = L0 - Dch0`; `r0 = BankRate0 + s_inf + kappa_d d0`; `dsr0 = r0 L0 / (12 gross0)`.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| finance (before this core) | `m["bank_rate"]`, `m["r_dep"]`; `state.cal["bank_rate0"]`, `state.cal["gross0"]` |
| production / cells | `sum(cells.gross)`; `m["out"]` (first two sectors, agriculture) |
| `portfolio` (V3-233) | `h["port"]["flows"]["C"]`; `sim.portfolio.active(sim)` |
| Levers | `inf.*` (see Levers) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| sim.m | `m["inf"]` (dict, see step 7); `m["inf"]` is read by households and the ledger checks |
| ledger | `interest:informal`, `interest:chitty`, `dividend:inf` (flows, no cash); `inf_loans`, `chitty`, `equity`, `deposits` postings; `pay` moves for net chitty and lending |
| state | `state.cal["inf"]`; `state.hist` keys listed under State |
| checks | I-1 to I-4, HH-3 (invariants, tested) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `inf.on` | 1 | switch | policy | 0 freezes INF stocks |
| `inf.share0` | 0.8 | share | calibration | informal share of household debt at cutover (AIRDIS 1961-62) |
| `inf.chitty_ratio` | 0.3 | share | calibration | chitty subscriptions as a share of informal loans (estimate) |
| `inf.d0` | 0.03 | rate | calibration | annual default rate at cutover (estimate) |
| `inf.default_shock` | 0.0 | rate | policy | additive shock to the annual default rate |
| `inf.a_dsr` | 5.0 | x | calibration | logit slope on debt-service ratio vs cutover (Neon a1; estimate) |
| `inf.a_ag` | 3.0 | x | calibration | logit slope on agricultural output growth (Neon a2; estimate) |
| `inf.kappa_d` | 1.0 | x | calibration | rate pass-through of default rate (estimate) |
| `inf.kappa_gap` | 0.05 | x | calibration | rate premium on the unserved share of demand (estimate) |
| `inf.s_inf` | 0.15 | rate | calibration | informal spread over Bank Rate (Neon, range 10-25 percent) |
| `inf.r_cap` | 0.6 | rate | calibration | ceiling on informal rate (60 percent a year; rationed beyond) |
| `inf.r_chitty` | 0.05 | rate | calibration | annual return on chitty subscriptions (estimate) |
| `inf.demand_elast` | 1.0 | elasticity | calibration | household credit demand to nominal income |
| `inf.rate_elast` | 0.3 | elasticity | calibration | household credit demand to informal rate (estimate) |
| `inf.speed` | 0.25 | share a month | calibration | monthly speed of loan stock to target |
| `inf.psi` | 0.9 | share | calibration | largest share of INF deposits lent in a month (Neon, at most 0.90) |
| `inf.payout` | 0.85 | share | calibration | share of INF net interest paid to owners (estimate) |
| `inf.lambda_br` | 0.5 | x | calibration | chitty moved to banks per unit of branch growth (Neon) |
| `inf.lambda_r` | 0.2 | x | calibration | formalisation response to deposit rate less chitty return (estimate) |
| `inf.reach_growth` | 0.077 | rate a year | policy | bank-branch reach growth (Hydrogen round 2: about 230-250 offices in 1960 to 400-420 in 1967) |
| `inf.gamma_cont` | 0.0 | share | policy | share of chitty haircut running from deposits to notes (Neon 0.25, range 0.10-0.50; off) |

## Calibration and data
- Informal share 0.8: AIRDIS 1961-62 for Kerala, moneylenders, traders and relatives 80-83 percent (Hydrogen round 2).
- Branch reach: 230-250 offices in 1960 to 400-420 in 1967, about 7.7 percent a year (Hydrogen round 2).
- Chitty ratio 0.3: estimate from registered chit turnover of Rs 15-25 crore a year in the mid-1960s (estimate).
- Chitty return 5 percent: estimate, above the 2.8 percent deposit rate at cutover.
- Neon values (`s_inf`, `a1`, `a2`, `kappa_d`, `psi`, `lambda_r`, `gamma_cont`): Neon round 2 section 4b; the others are marked estimates in the facts sheet.
- The default slope, rate elasticity and payout share are estimates with no source beyond the note.

## Tests
- `sim/tests/test_core_v3_informal.py`: cutover share is 0.80 and INF is square (every instrument column nets to zero); two-year invariants I-1 to I-4 and HH-3 hold; the INF rate stays at or below 60 percent; a default shock is a revaluation with chitty haircut and an optional currency run; off by default, deterministic, and the CPI effect of the core alone is tiny.
- Also imports the core: `test_core_v3_portfolio.py`, `test_d22_g4.py`, `test_d22_g9.py`, `test_finance_live.py`.

## Known faults, held items and policy decisions
- **Policy decision:** `inf.gamma_cont` is off by default (Neon range 0.10-0.50); turning it on is a canon-level choice of what a chitty haircut does to bank reserves.
- **Policy decision:** the calibration values marked estimate (`chitty_ratio`, `d0`, `r_chitty`, `payout`, `a_dsr`, `a_ag`, `rate_elast`) have no real-data anchor beyond their notes.
- **Engine fault (noted, within tolerance):** with the portfolio on (V3-233), the CPI gap versus the core-off path is 0.4 percent at 18 months (test tolerance 1e-2), because the licence path differs (the cover-rule threshold). Not a bug per the test comment.
- **Engine detail:** the chitty subscription rule uses `max(0, Dch g)` (a log-change approximation) and the rationed-share premium uses the previous month's gap; both are design choices, not faults.
- **Engine detail:** formal household debt `F` is held constant (docstring); any change to the formal coop stock would need the core to be revisited.
