# Finance and ledger core (`sim/kerala_sim/core_v3/finance.py`)

**Switch:** always on. Sub-switches: `ration.on` (V3-85 reserve floor and import rationing), `dev.auto` (V3-86 unattended devaluation), `credit.terms` (V3-94 external credit with terms), `fdi.endo.on` (V3-253), `fx.cover.smooth.on` (V3-251), `ration.gold.on` (V3-252), `rer.zeta` (off).
**V3 numbers:** V3-18, V3-19, V3-52, V3-53, V3-58, V3-60, V3-85, V3-86, V3-93, V3-94, V3-95, V3-96, V3-251, V3-252, V3-253 (see `collab/core-v3/ASSUMPTIONS.md`). **Design source:** Gemini part 3 (credit: demand, capital and liquidity caps), Gemini part 4 (peg and cover rule), Neon round 10 section 4 (reserve floor, devaluation stages), Growth 2 and GROWTH-CHECK-NEON section 5 (cover band).

## Purpose
Runs the one balance sheet of core v3. Every month the flows that every other core appends to `sim.m["posts"]` are executed on `LedgerV3` (see `ledger.md`), and the financial side is set: government borrowing and redemptions, bank credit, notes, bank reserves, the open-market rule, the cover rule (Bank Rate and consumer licence cuts), the peg rule and the reserve floor. Interest rates are read by households and firms before they act (`pre`).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| Balance sheet | `ledger.pos` (institutions x instruments), lakh Rs | every position; signed, assets positive |
| `h["out_ema"]` | Rs lakh a month | 12-month EMA of non-public output (credit demand base) |
| `h["imports_hist"]` | list, Rs lakh | monthly import bill, for cover and the floor |
| `h["dev_mult"]`, `h["dev_below"]`, `h["dev_last"]`, `h["dev_log"]` | multiplier, months | peg realignments (E = `fx.border_mult` x `dev_mult`) |
| `h["dev_credit_due"]`, `h["proj_credit_due"]`, `h["tr"]` | Rs lakh; list | stabilisation and project credit tranches with their own schedules |
| `h["lic"]`, `h["bank_rate_add"]` | share; rate | consumer licence cut and Bank Rate add from the cover rule |
| `h["fdi_stock"]` | Rs lakh | foreign direct investment stock (profits remitted at `fdi.repat`) |
| `h["ster"]`, `h["E_float"]`, `h["credit_room"]` | Rs lakh; index; Rs lakh | sterilisation stock (off), float index, room for firms' borrowing |
| `s.sc["npl"]`, `s.sc["lending_rate"]` | ratio; rate | bad-loan ratio; the lending rate (set by the credit step) |
| `cal["fin"]`, `cal["wc_share"]`, `cal["res_ratio0"]`, `cal["s0"]` | calibrated constants | spreads, working-capital share, cutover reserve ratio, base lending spread |

## Model
- **Stock-flow-consistent ledger.** Every post is settled on one balance sheet (`ledger.md`); I-1 to I-3 hold by construction.
- **Bank credit: supply capped by capital and liquidity, demand isoelastic in the lending rate (Gemini part 3).** Demand `Ld = wc_share x out_ema x (r_L / lending_rate)^(-credit.rate_elast)`; supply `Lmax = min(Lcar, Lliq)` with `Lcar = eq/car_min x (1 - phi_npl x npl)` and `Lliq = (1 - crr - slr) x D - max(0, B - slr x D) + credit.refinance`. Target `Lstar = min(Ld, Lmax)`.
- **Partial adjustment of loans:** `Lnew = L + credit.speed x (Lstar - L)`.
- **Lending rate:** `r_eff = br + s0 + credit.s_tight x max(0, Ld/Lmax - credit.tight_knee) + credit.s_npl x npl`, capped at `credit.rate_ceiling` when positive.
- **Open-market reserve rule (ad hoc rule):** `want = rbk.reserve_target_mult x res_ratio0 x D`; the RBK buys or sells paper for the gap `d = want - bank reserves`.
- **Cover rule (ad hoc rule, step-wise):** `cover = reserves / mean(imports[-12:])`; below `rbk.cover_trigger` the licence cut and Bank Rate add rise by `rbk.lic_step` and `rbk.rate_step` (or, with `fx.cover.smooth.on`, move toward `rbk.lic_max x sev` and `rbk.rate_max x sev`, with `sev = clip((rbk.cover_trigger - cover)/rbk.cover_band, 0, 1)`). A halt for the user is raised below `rbk.cover_halt` (2.5 months); no automatic devaluation.
- **Peg and float rules.** Peg (`dev.auto` 1, `fx.regime` 0): the peg steps after `dev.months` months of low cover or RER gap, at least `dev.min_interval` months apart, up to `dev.max_total`. Float (`fx.regime` 1): `dln = -fx.float_gamma x bop_dR/M + fx.cover_gamma x (fx.cover_target - cover)`, clipped to `±fx.float_cap`; `E_float *= exp(dln)`.

## How it works (each month; yearly steps marked)
1. **pre (before households read rates).** Optional dated Bank Rate: `br = rbk.bank_rate + bank_rate_add (cover rule) + rbk.bank_rate_add`. Deposit rate `r_dep = br − r_dep_spread`. Interest: `int_hh = r_dep/12 x hh deposits`; `int_loans = r_L/12 x bank loans`; `int_gb = (br + r_gb_spread)/12 x bank domestic gov paper`; `int_wm = r_wm/12 x RBK paper`; `int_ext = r_ext/12 x external debt x E` (with `credit.terms` the tranches carry their own rate, see step 2 of `post`). `fdi_in = fdi.lakh_pa/12`; `fdi_repat = fdi.repat/12 x fdi_stock`. Calls `sim.fdi.pre` (if `fdi.endo.on`) and `sim.ownership.pre`. Bank profit and dividend: `bank_div = (1 - bank.retain) x max(0, profit)`; `excess_payout = firm.excess_payout x max(0, firm deposits - cutover firm deposits x out_ratio)` (`h_out_ratio` = out_ema / cutover output).
2. **post, posts executed.** Household, firm and external flows (wages, profit drawings, consumption, investment, imports, exports, interest, FDI, own_posts) are appended and then all of `P` is flowed on the ledger (`L.flow`). Settlement of each post moves deposits, currency, bank reserves and foreign exchange (see `ledger.md`).
3. **Reserve floor backstop (V3-85, `ration.on` 1).** `floor = rbk.reserve_floor_months x mean(imports_hist[-12:])`. Projected net foreign inflow `net = rows_in - rows_out + aid - red_ext + dev/proj credit`. If `over = floor - (fx0 + net - gold_pr) > 0`, the firms' import post is cut by `min(over, 0.9 x import)` (`m["ration_backstop"]`). `gold_pr` is last month's household gold import (V3-252).
4. **Government borrowing (external and domestic).** Aid `aid = aid0 x aid.scale x E`; redemptions `red_dom = gov_debt_dom x red share`, paid to the bank and the RBK in proportion to holdings; `red_ext = red_ext_rate x external debt` (or the tranche schedule). Stabilisation credit (V3-86) and project credit (V3-94) are bonds on the external row. Treasury target: `target = treas_months x max(1, government outflows + redemptions)`; `need = target - gov deposits`. If `need > 0`: market paper `mkt = min(need x gov.market_share, bank paper room)` to banks, the rest to the RBK. If `need < 0`: the RBK takes back paper.
5. **Credit (`_credit`).** Loans `L_p`, deposits `D`, bank paper `B`:
   - Capital cap `Lcar = eq/car_min x (1 - phi_npl x npl)`, equity `eq` = bank positions + `bank_nonfin`.
   - Liquidity cap `Lliq = max(0, (1 - crr - slr) x D - max(0, B - slr x D) + credit.refinance)`.
   - Cap `Lmax = min(Lcar, Lliq)`.
   - Demand `Ld = wc_share x out_ema x (max(r_L, 1e-4)/lending_rate)^(-credit.rate_elast) + max(0, firm_dep_min - firm deposits)`.
   - Target `Lstar = min(Ld, Lmax)`; move `Lnew = loans + credit.speed x (Lstar - loans)`; an overdraft top-up if firm deposits are negative and `Lnew + short <= 1.05 Lmax`.
   - Rate `r_eff = br + s0 + credit.s_tight x max(0, Ld/Lmax - credit.tight_knee) + credit.s_npl x npl`; capped at `credit.rate_ceiling` when that is > 0. `m["r_L_next"]` is read next month (step 1).
   - `h["credit_room"] = max(0, Lmax - loans)`.
6. **Notes (`_notes`).** Firms' notes held at the cutover share (`cal["cur_share"]`). Households are skipped when `portfolio` is active (see `portfolio.md`).
7. **Portfolio** (if `bank.port.on`): `sim.portfolio.step(sim)` sets households' notes, deposits, chitty and gold.
8. **Open-market rule (`_reserves`).** `want = rbk.reserve_target_mult x res_ratio0 x D`; with `rer.zeta` > 0 the reserves are reduced by the sterilisation stock. The RBK buys paper from banks (or sells it) by `d = want - bank reserves`, limited by its own holdings. `m["omo"] = d`.
9. **Balance of payments.** `m["bop_dR"] = change in fx reserves`; `h["proj_credit_due"]` for next month: `credit.proj.share x Plan + credit.proj.lakh_pa/12` (if `credit.terms`).
10. **Cover rule (`_cover_rule`).** Imports `imp` (firm, household direct, government, rice, less aid); `cover = reserves / mean(imports[-12:])` (`m["cover12"]`) and a 3-month cover for reporting. At quarter ends (months 3, 6, 9, 12):
    - With `fx.cover.smooth.on` 1 (V3-251): `sev = clip((rbk.cover_trigger - cover)/rbk.cover_band, 0, 1)`; licence cut `h["lic"]` moves toward `rbk.lic_max x sev` by at most `rbk.lic_step`; Bank Rate add moves toward `rbk.rate_max x sev` by `rbk.rate_step` (if `rbk.cover_rate_steps` 1).
    - Otherwise (hard rule): below `rbk.cover_trigger` the licence cut rises by `lic_step` and the Bank Rate add by `rate_step`; above `trigger + cover_release` both fall.
    - `m["halt"] = "devaluation"` when cover < `rbk.cover_halt` (2.5). No automatic devaluation here.
11. **Peg rule (`_devalue`, V3-86/93, `dev.auto` 1, `fx.regime` 0).** `dev_below` counts months with `cover3 < dev.cover` or the RER gap trigger (`rer_q`). When `dev_below >= dev.months` (3), `n - dev_last >= dev.min_interval` (12) and `E < dev.max_total`, the peg steps: `step = clip(dev.step_base + dev.step_rer x (1 - rer_q), dev.step_min, dev.step_max)`; `E_new = min(max_total, E x (1 + step))`; reserves are revalued at the new peg next month (`reval_frac`); a stabilisation credit of `dev.credit_months` x mean imports is drawn next month. Separate credit-only draw when `cover3 < dev.credit_cover` and `dev.credit_cooldown` has passed.
12. **Float (`fx.regime` 1).** `dln = -fx.float_gamma x bop_dR/M + fx.cover_gamma x (fx.cover_target - cover)`, clipped to `±fx.float_cap`; `E_float *= exp(dln)`.
13. **pre-next-month.** Rates in step 1 use the values set here.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `rer_core` | `h["rer_q"]` (used by the peg rule trigger); `m["rer"]` |
| `world_boundary` | `m["E"]`, `m["import_world"]` (via `border` prices) |
| `fiscal` | `m["G_purch"]`, `m["transfers"]`, `m["W_pub"]`, `m["Plan"]`, `m["svc"]`, `m["proc"]`, `m["M_gov"]`, `m["revenue"]`, the `posts` list |
| `ownership` / `fdi_core` | `m["own_posts"]`, `m["own_row_net"]`, `m["fdi"]` (endogenous FDI) |
| `portfolio` | `m["gold_import"]` (via `h["port_gold_out_prev"]`) |
| `india_core` | `m["rice_imp_val"]`, `m["rice_imp_val_row"]`, `india.settle_share` (lever) |
| `export_slide` | `m["slide_fund_move"]` (V3-249) |
| Levers | `bank.*`, `credit.*`, `firm.excess_payout`, `rbk.*`, `fx.*`, `dev.*`, `ration.*`, `gov.*`, `aid.scale`, `fdi.*` (see Levers) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| ledger | posts `wage:private`, `profit:drawings`, `dividend:*`, `transfer:remittance`, `interest:*`, `consumption`, `investment:hh`, `import*`, `export`, `transfer:fdi`, `transfer:fdi_repat`, `transfer:fdi_exit`, `transfer:india_settlement`, `subsidy:export_credit` (from `export_support`); bonds `gov_debt_dom`, `gov_debt_ext`; `fund_move` |
| households, firms (next month) | `m["r_dep"]`, `m["bank_rate"]`, `m["r_L"]`, `m["r_L_next"]`, `m["credit"]` (Ld, Lcar, Lliq, Lmax, fill, tight, rate_binds), `m["bank_capital"]` |
| fiscal (next month) | `m["gov_need"]`, `m["gov_deficit"]`, `m["ration"]` (allowance, bill, short, cut), `m["ration_backstop"]` |
| report | `m["cover"]`, `m["cover12"]`, `m["lic"]`, `m["halt"]`, `m["dev"]` (fired, E, proposed step, log), `m["bop_flows"]`, `m["bop_dR"]`, `m["omo"]`, `m["imports_total"]`, `m["reval_gain"]`, `m["int_*"]` |

## Levers
Lever values are the defaults in `sim/policy/params/core_v3.yaml`. Grouped where one note covers several. Units from the file.

| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `bank.crr`, `bank.slr` | 0.05, 0.2 | share of deposits | policy | cash reserve and liquidity ratios (dated in the note: V3-52) |
| `bank.car_min` | 0.04 | capital / loans | calibration | capital-adequacy minimum; Gemini 0.10 would cap loans below the cutover level |
| `bank.reserve_buffer` | 0.1 | share of deposits | calibration | reserves above CRR; half is room for buying paper |
| `bank.retain` | 0.5 | share | calibration | share of bank profit retained as capital |
| `credit.speed` | 0.25 | share a month | calibration | loans move to target (Gemini psi_L) |
| `credit.rate_elast` | 0.4 | elasticity | calibration | credit demand falls with the lending rate |
| `credit.s_npl`, `credit.s_tight`, `credit.tight_knee` | 0.1, 0.04, 0.85 | x, rate, share | calibration | rate spreads on bad loans and on tightness |
| `credit.phi_npl` | 1.0 | x | calibration | weight of bad loans in the capital cap |
| `credit.refinance` | 0 | Rs lakh | policy | RBK refinance added to the liquidity cap (no effect: see faults) |
| `credit.rate_ceiling` | 0 | rate | policy | RBI-style ceiling on advance rates (0 = none) |
| `credit.firm_dep_min` | 0.5 | share of cutover firm deposits | calibration | firms' minimum deposit floor |
| `credit.terms`, `credit.proj.share`, `credit.proj.lakh_pa`, `credit.proj.rate`, `credit.proj.grace`, `credit.proj.maturity` | 1, 0, 0, 0.03, 60, 300 | switch, share, Rs lakh a year, rate, months | policy | external credit tranches with terms (GUESS grace and maturity) |
| `firm.excess_payout` | 0.05 | share a month | calibration | payout of deposits above the cutover level |
| `rbk.bank_rate`, `rbk.bank_rate_add` | 0.04, 0 | rate | policy | dated Bank Rate; RBK discretionary add |
| `rbk.reserve_target_mult` | 1.0 | x | policy | reserves held at this multiple of the cutover ratio |
| `rbk.reserve_floor_months` | 1.0 | months of imports | policy | reserve floor (V3-85) |
| `rbk.cover_trigger`, `rbk.cover_halt`, `rbk.cover_release`, `rbk.cover_band` | 3.25, 2.5, 0.5, 0.5 | months of imports | calibration / policy | cover trigger, halt, release, smooth band |
| `rbk.cover_rate_steps`, `rbk.rate_max`, `rbk.rate_step` | 0, 0.03, 0.01 | switch, rate | policy | Bank Rate steps by the cover rule (off by default, V3-58) |
| `rbk.lic_max`, `rbk.lic_step` | 0.4, 0.1 | share | policy | consumer licence cut and its quarterly step |
| `fx.cover.smooth.on` | 1 | switch | policy | smooth band instead of the hard trigger (V3-251) |
| `fx.regime` | 0 | 0 peg / 1 float | policy | exchange-rate regime |
| `fx.border_mult` | 1.0 | x | policy | KRs price of foreign currency over the peg |
| `fx.float_gamma`, `fx.float_cap`, `fx.cover_gamma`, `fx.cover_target` | 0.15, 0.03, 0.01, 4.0 | x, share a month, per month, months | calibration / policy | float rule |
| `dev.auto` | 1 | 0/1 | policy | unattended devaluation answer to the halt |
| `dev.cover`, `dev.months`, `dev.min_interval` | 1.25, 3, 12 | months | policy | peg realignment trigger, run length, cooldown |
| `dev.step_base`, `dev.step_rer`, `dev.step_min`, `dev.step_max`, `dev.max_total` | 0.2, 0.5, 0.15, 0.35, 1.58 | share, x | policy | step size and ceiling on E |
| `dev.rer_gap`, `dev.rer_cover` | 0.1, 2.5 | share, months | policy | RER-gap trigger (V3-93) |
| `dev.credit_cover`, `dev.credit_months`, `dev.credit_cooldown` | 1.5, 1.5, 12 | months of imports, months | policy | stabilisation credit |
| `dev.imf_rate`, `dev.imf_grace`, `dev.imf_maturity` | 0.04, 12, 48 | a year, months | policy | stabilisation credit terms (GUESS grace) |
| `fdi.lakh_pa`, `fdi.repat`, `fdi.endo.on` | 0, 0.08, 1 | Rs lakh a year; share a year; switch | policy / calibration | FDI inflow (dated), profit remittance, endogenous FDI (V3-253) |
| `gov.market_share`, `gov.red_ext_rate` | 0.24, 0.0045 | share; share a month | calibration | market-paper share of borrowing; external redemption |
| `aid.scale` | 1.0 | x | policy | aid and external credits, 1.0 = the 1961-12 level |
| `india.settle_share` | 1.0 | share | calibration | share of the India rice bill settled by inflows |
| `ration.on`, `ration.draw` | 1, 0.25 | switch, share a month | policy / calibration | reserve floor backstop; share of reserves above the floor spendable (GUESS) |
| `ration.max_cut`, `ration.tier`, `ration.tier_other` | [0.9, 0.7, 0.4], [1,3,1,2,3,2,2,3,1], 2 | share, tier | policy | cut shares by tier; tier of each import group (1 cut first) |
| `ration.gold.on` | 1 | switch | policy | backstop counts the households' gold import (V3-252) |
| `rer.zeta`, `rer.ster_cap_gdp` | 0, 0.25 | share | policy / calibration | sterilisation of reserve inflows (off; canon question) |

## Calibration and data
- All cutover values come from the 1961-12 position: the ledger (`LedgerV3` built from the approved World's balance) and the flows of month `cut` (`marks["flows_1961"]`), with `fl(prefix)` summing the 1961 posts. Spreads are solved so the cutover rates are unchanged: `r_dep_spread = bank_rate0 - 12 x interest:bank_deposits / hh deposits`; `r_gb_spread`, `r_wm`, `r_ext` likewise (V3-52: the Bank Rate at the cutover is 0.04, not the legacy 0.03).
- `wc_share = loans / out_exc` (V3-18): scaled once so credit demand equals the cutover loans (3,530 Rs lakh). `s0` is solved from the cutover lending rate, the Bank Rate and the NPL ratio (`s.sc["bank_bad"] / loans`).
- `res_ratio0` is the cutover reserves to deposits ratio; `treas_months` is the cutover government deposits over monthly outflow.
- Data: 1961 flows and tax yields in `marks`; the Gemini credit and cover designs (parts 3 and 4); Hydrogen round 2 for Bank Rate and CRR/SLR dates (V3-52); the GROWTH-CHECK-NEON section 5 cover band (V3-251).
- GUESS or estimate: `dev.imf_grace`, `dev.credit_cooldown`, `credit.proj.grace`, `credit.proj.maturity`, `ration.draw`, `rbk.cover_band`, `dev.imf_maturity` (Neon range 36-60), the `gov.market_share` 1961 mix is measured (618 of 2,536).

## Tests
Not determined from the permitted sources. The month-level invariants I-1 to I-3 (`ledger.check`) run every month and are tested as stated in the module docstring. V3-252 cites `test_reserve_floor_holds_plain` (failed at 1970-09 before the fix). Tests for the stall fix are in `tests/test_core_v3_stall.py` (ASSUMPTIONS V3-85 to V3-91). See `sim/tests/` for the full list.

## Known faults, held items and policy decisions
- **Engine fault (known, user-supplied):** bank lending is working capital only: `Ld = wc_share x out_ema` (times the rate term) plus the firms' deposit gap. Credit supply never binds (`Lmax` stays above `Ld`), so `credit.refinance` and the capital and liquidity caps change nothing. Source: `collab/core-v3/GROWTH-LEVERS-1962-71.md` plan G2; `collab/core-v3/GROWTH-CHECK-NEON.md` line 19 ("the cap never binds"). Fix planned, not built here.
- **Bug (harmless, noticed here):** `_credit` ends with `s.sc["lending_rate"] = s.sc["lending_rate"] if ... else s.sc["lending_rate"]`, a no-op. No effect on results; remove when the file is next touched.
- **Policy decision (held):** the RBK refinance and the rate ceiling are levers at 0 (no canon position on them). `rer.zeta` (sterilisation) is off: a canon question for the user (V3-56).
- **Policy decision (held):** the peg rule's unattended answer (`dev.auto`) is a stand-in for the halt card; the user's own `fx.border_mult` overrides it (V3-86).
- **Engine fault, fixed (V3-252):** the household gold import was posted after the reserve-floor backstop, so the floor was breached in 1970-09. The fix projects last month's gold import (`ration.gold.on`).
- **Note (V3-231):** the July tax ratchet can now fall (in `fiscal.py`, not here); this core is unaffected.
