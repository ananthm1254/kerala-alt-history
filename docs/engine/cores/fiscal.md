# Fiscal core (`sim/kerala_sim/core_v3/fiscal.py`)

**Switch:** always on. Sub-switches: `payroll.on` (V3-254, public pay bill by cadres, default 1), `plan.next.on` (V3-89 placeholder, default 1), `fix.ratchet_down.on` (V3-231, default 1), `ration.cost_recovery` (V3-73, default 0), `export.slide.on` (V3-249 via `m["slide_revenue"]`).
**V3-numbers:** V3-14, V3-15, V3-32, V3-36, V3-41, V3-46, V3-48, V3-50, V3-73, V3-75, V3-89, V3-90, V3-112, V3-231, V3-254, V3-261. **Design source:** the 1961 budget (cutover marks); Hydrogen (ration price, offtake); Neon for the plan placeholder (V3-89 is not canon).

## Purpose
The state's budget. Each July it sets the spending heads and the tax rate level; monthly it spends (pay bill, transfers, purchases, Annual Plan capital, the ration scheme's rice), assesses taxes on the realised base, and collects them the month after. It also runs the ration scheme (procurement, central allotment, PL 480 wheat) and posts the government's flows to the ledger.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `h["budget_factor"]` | index | real growth of the spending heads (July) |
| `h["tax_mult"]` | index | discretionary rate level (July step) |
| `h["pay_idx"]`, `h["wi_pae_idx"]` | index | public pay index (CPI and real growth) |
| `h["tax_due"]` | Rs lakh | last month's assessments, collected this month |
| `h["fy"]` | list of tuples | last 12 months of (revenue, spending, output, net) for the July step |
| `h["gdp_ridx"]` | index | 12-month EMA of the real output index (V3-90) |
| `h["rice_ring"]`, `h["rice_ref"]` | list; Rs lakh | 12-month rice output and its 1962 reference (crop index) |
| `h["ration_unit_cost"]` | Rs lakh per maund | cost of the scheme last month (cost recovery) |
| `cal["kappa"]`, `cal["kappa_se"]`, `cal["t0"]` | yields per unit of base | tax yields calibrated to the cutover (V3-14) |
| `cal["Q_r0"]`, `cal["Q_d0"]`, `cal["Q_m0"]`, `cal["P_proc0"]` | maunds a month; Rs per maund | ration quantities and procurement price at the cutover |

## Model
- **Fiscal-rule feedback (proportional rate-setting, July):** the July budget moves the tax-rate level toward a deficit target, a proportional step with a
  ratchet on cuts (`budget.step_gain`, `budget.deficit_target_gdp`, `budget.step_max`, `fix.ratchet_down_frac`). Ad hoc rule (V3-36, V3-231).
- **Indexed spending (CPI-indexed heads with real growth):** transfers, purchases and Plan capital move with the CPI through `budget.indexation`, with real growth `budget.real_growth` and output elasticity `budget.gdp_elast` (V3-90). Ad hoc rule.
- **Tax yield (base x rate x buoyancy):** each tax is a calibrated yield `kappa` on its base, scaled by the discretionary level `tax_mult` and by output growth raised to `tax.buoyancy - 1` (V3-14, V3-36).
- **Ration allotment (quantity rationing with a min-function supply):** requirement met from own procurement, then central rice and wheat allotments, the shortfall being the cut (V3-48, V3-50). Ad hoc rule.
- **Stock-flow-consistent ledger:** every government flow posts to the ledger, with the taxes collected the month after assessment (`tax_due`). Standard SFC accounting.

Equations with their levers (the step text below gives the full form):
- `step = clip(budget.step_gain x gap / scalar_revenue, lo, budget.step_max)`; `tax_mult <- tax_mult x (1 + step)` (July).
- `a_sales = tm x kappa_sales x tax.sales.rate x base`, with `tm = tax_mult x (GDP / gdp0)^(tax.buoyancy - 1)`.
- `transfers = T0 x px x budget_factor x pop_idx`, with `px = cpi_rel^budget.indexation`.
- `q_d = min(Q_d0 x pop_idx x crop_idx^ration.proc_elast, R)`, `R = Q_r0 x pop_idx x ration.quantity x (ration.oz_day/6) x ration.coverage`.

## How it works (each month; yearly steps marked)
1. **July budget (yearly step, month 07).**
   - `budget_factor *= 1 + budget.real_growth`.
   - Gap over the last 12 months: `gap = (spend - revenue) - budget.deficit_target_gdp x gdp` (needs at least 6 months).
   - Step: `step = clip(budget.step_gain x gap / scalar_revenue, lo, budget.step_max)`, with `lo = -fix.ratchet_down_frac x budget.step_max` if `fix.ratchet_down.on` is 1, else 0 (V3-231).
   - `tax_mult *= 1 + step`.
2. **Pay and purchases (`plan`).**
   - `pay_idx *= exp(pub.pay_index x pi + pub.pay_real/12)`, where `pi` is the 3-month CPI log change (or the lagged value).
   - Public wage bill: `W_pub = W_pub0 x pay_idx x (1 + pub.emp_growth)^(n/12)`; with `payroll.on`, `sim.payroll.plan` rebuilds it.
   - Price index `px = cpi_rel^budget.indexation`, `cpi_rel = CPI / cpi_ref`.
   - Transfers: `transfers = T0 x px x budget_factor x pop_idx`.
   - Purchases: `G_purch = G_purch0 x px x budget_factor x ridx^budget.gdp_elast` (`ridx` = `gdp_ridx`).
   - Annual Plan capital: `Plan = Plan0 x px x budget_factor x plan.scale x plan_mult + acts_spend` (V3-41). With `plan.next.on` from `plan.next.start` (1963-08): `plan_mult = plan.next.size x ridx^plan.next.elast` and the allocation is `plan.next.alloc` (V3-89 placeholder).
   - Services abroad: `svc = svc0 x E x import_world`.
3. **Ration requirement.** `R = Q_r0 x pop_idx x ration.quantity x (ration.oz_day/6) x ration.coverage` (V3-48).
4. **Ration supply (`ration_costs`).**
   - Own procurement: `q_d = min(Q_d0 x pop_idx x crop_idx^ration.proc_elast, R)`, where `crop_idx` = 12-month mean rice output / 1962 level.
   - Central rice: `q_m = min(max(R - q_d, 0), rice.allotment x Q_m0 x pop_idx)`.
   - Central wheat: `q_w = min(max(R - q_d - q_m, 0), ration.wheat_allot x Q_m0 x pop_idx)` (V3-50).
   - Supplied `S = q_d + q_m + q_w`; unmet `ration_cut = max(0, R - S)`.
   - Costs: `proc = q_d x P_proc0 x p_rice / 1e5`; `M_gov = (q_m + q_w) x P_proc0 x import_discount x E x import_world / 1e5`.
   - Wheat aid in kind: `wheat_aid = ration.wheat_aid_share x q_w x (cost of wheat) / 1e5`.
   - Subsidy: `ration_subsidy = proc + M_gov - ration_sales`.
5. **Issue price.** With `ration.cost_recovery` 1 the issue price is set each month to last month's unit cost (V3-73). Otherwise it is the lever `ration.price`.
6. **Tax assessment (`settle`, every month).** `tm = tax_mult x (GDP / gdp0)^(tax.buoyancy - 1)` (V3-36).
   - Sales: `a_sales = tm x kappa_sales x tax.sales.rate x base(TAX_GOODS)`.
   - Land: `a_land = tm x kappa_land x (tax.land.rs_per_acre/3) x output of sectors 0-1`.
   - Customs: `a_cust = sum(M_g x tariff/(1 + tariff))` (from `import.tariff`).
   - Excise: `a_exc = tm x kappa_exc x (tax.excise.schedule/1.3) x base(group 5) x abkari factor`.
   - Other: `a_oth = tm x kappa_other x GDP x justice factor` (V3-261).
   - State enterprises: `tm x kappa_se x GDP`; household direct tax from the household core.
   - Collection: last month's `tax_due` is collected this month; this month's assessments become next month's `tax_due`.
7. **New taxes (V3-112, all 0 by default).** Export duty `sum(export.duty x X_s)`; plantation tax `tax.plantation.rate x output[1]`; agricultural income tax `tax.agri_income.rate x max(0, surplus[:3] sum - exempt)`. Collected in the month.
8. **Windfall duty (V3-249).** `slide_revenue` (the part of the duty not put into the fund) is added to revenue.
9. **Posts.** Wage to households (`wage:public`), transfers (`transfer:other`), purchases (`gov_purchase`), Plan (`investment:treasury`), ration procurement (`trade:ration_procurement`), government imports (`import:gov`), grain aid in (`transfer:grain_aid`), services (`services:foreign`), taxes (`tax:indirect`, `tax:state_enterprises`, `tax:direct`, `tax:windfall_duty`, `tax:export_duty`, `tax:plantation`, `tax:agri_income`), ration sales (`sales:ration`).

## Inputs
| From | What |
|---|---|
| `market_trade` | `TAX_GOODS` base (`cons_goods`), `m["cons_goods"]`, `m["M_g"]`, `m["X_s"]` |
| `world_boundary` | `m["E"]`, `m["import_world"]` |
| `rice / output` | `m["out"]`, `m["surplus"]`, `m["gdp"]`, `h["q"]` (output index), `m["crop_idx"]` |
| `finance` | `m["cpi"]`/`h["cpi_hist"]`, `m["slide_revenue"]`, `m["slide_duty"]` |
| `payroll_core` | `sim.payroll.plan` (when `payroll.on`) |
| `justice_core`, `abkari` | `m["justice_rev"]`, `m["abkari_exc"]` |
| Levers | `budget.*`, `tax.*`, `pub.*`, `plan.*`, `ration.*`, `rice.allotment`, `import.tariff`, `export.duty`, `fix.ratchet_down*` |

## Outputs
| To | What |
|---|---|
| `finance` | `m["revenue"]`, `m["W_pub"]`, `m["transfers"]`, `m["G_purch"]`, `m["Plan"]`, `m["proc"]`, `m["M_gov"]`, `m["svc"]`, `m["ration_sales"]`, the `posts` list |
| `finance` (budget) | `m["budget_step"]`, `h["tax_mult"]` |
| report | `m["assess"]`, `m["tax_new"]`, `m["ration_req"]`, `m["ration_q"]`, `m["ration_cut"]`, `m["ration_frac"]`, `m["ration_subsidy"]`, `m["wheat_aid"]`, `m["P_r"]` |
| ledger (via `finance.post`) | every government post above |

## Levers
Defaults from `sim/policy/params/core_v3.yaml`. Grouped where one note covers several.

| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `budget.deficit_target_gdp` | 0.025 | share of GDP | policy | July rate step aims at this deficit (V3-36) |
| `budget.step_gain`, `budget.step_max` | 1.0, 0.25 | x; a year | policy | share of the gap closed; largest July step |
| `budget.real_growth` | 0.0 | a year | policy | real growth of spending heads each July |
| `budget.gdp_elast` | 1.0 | elasticity | policy | purchases to real output (V3-90) |
| `budget.indexation` | 1.0 | elasticity | policy | purchases, transfers and Plan move with CPI |
| `tax.buoyancy` | 1.1 | elasticity | calibration | tax yield to nominal output (estimate, V3-36) |
| `tax.sales.rate` | 0.05 | rate | policy | sales tax rate |
| `tax.land.rs_per_acre` | 3.0 | Rs an acre | policy | land tax |
| `tax.excise.schedule`, `tax.excise.yield0_annual` | 1.3, 487.36 | x; Rs lakh a year | policy / calibration | excise schedule; abkari yield at the cutover |
| `tax.plantation.rate`, `tax.agri_income.rate`, `tax.agri_income.exempt_lakh` | 0, 0, 0 | share | policy | new taxes off (V3-112) |
| `export.duty` | [0, ...] | share of export value | policy | export duty by sector (off) |
| `fix.ratchet_down.on`, `fix.ratchet_down_frac` | 1, 0.5 | switch; share | policy | July tax step may fall to -0.5 x step_max (V3-231) |
| `pub.pay_index`, `pub.pay_real`, `pub.emp_growth` | 0.5, 0.005, 0.01 | x; a year | policy | public pay indexation, real pay growth, employment growth |
| `plan.scale` | 1.0 | x | policy | Annual Plan capital relative to 1961 |
| `plan.next.on`, `plan.next.start`, `plan.next.size`, `plan.next.elast`, `plan.next.alloc` | 1, 1963-08, 1.0, 1.0, [...] | switch, month, x, elasticity, shares | policy | PLACEHOLDER for the plan after the Second (not canon, V3-89) |
| `payroll.on` | 1 | switch | policy | public payroll by six cadres (V3-254) |
| `ration.price` | 21.3475 | Rs a maund | policy | issue price (1961-07 cost-recovery level) |
| `ration.quantity`, `ration.oz_day`, `ration.coverage` | 1.0, 6.0, 1.0 | x; oz a day; x | policy | ration size; 1966 cut dated in the note (V3-48) |
| `ration.import_discount`, `ration.proc_elast` | 0.95, 1.0 | x; elasticity | calibration | landed price of ration imports; procurement elasticity |
| `ration.cost_recovery` | 0 | switch | policy | issue price at scheme's unit cost (V3-73) |
| `ration.wheat_aid_share`, `ration.wheat_allot` | 1.0, 0.0 | share; x | calibration / policy | PL 480 wheat share; central wheat multiple (V3-50) |
| `rice.allotment` | 1.0 | x cutover imports | policy | central rice allotment (V3-46) |
| `import.tariff` | 0.1 each | rate | policy | tariff by import group (no source in the World, V3-21) |

## Calibration and data
- All yields and bases are read from the 1961-12 cutover: `marks["flows_1961"]` (monthly averages, `fa()`), `marks["tax_yield_annual"]` (sales, land), `marks["output_series_1961"]`, `cal["cons_goods0_sa"]` (seasonally adjusted consumer goods, V3-28).
- `kappa` ratios: sales `T_sales0 / (sales_rate0 x base0)`; land `T_land0 / output0`; excise `T_exc0 / group5`; other `T_oth0 / mean output`; state enterprises `se0 / mean output`. `T_oth0` is the residual of indirect tax (V3-14).
- Ration: `Q_r0 = ration_value0 x 1e5 / P_r0` (maunds, V3-15); `P_proc0` solves procurement plus imports at the discount; `Q_d0` and `Q_m0` split the cutover offtake.
- Hydrogen: ration issue price, offtake, the 1966 cut to 4-4.5 oz (V3-50). The July step parameters follow the Neon numbers in the notes.
- GUESS or estimate: `tax.buoyancy` 1.1 (legacy revenue grew 62 percent against GDP 45 percent); `plan.next.*` (placeholder, not canon); `ration.wheat_allot` derived from Hydrogen PDS series.

## Tests
Not determined from the permitted sources. `tests/test_core_v3_stall.py` covers the stall fixes (`fix.ratchet_down`, `budget.gdp_elast`, `plan.next.on`), per ASSUMPTIONS V3-85 to V3-91. See `sim/tests/` for the full list.

## Known faults, held items and policy decisions
- **Engine fault, fixed (V3-231):** the July tax step was one-way (`tax_mult` never fell), which kept growth down (GROWTH-CHECK-NEON.md line 22). `fix.ratchet_down.on` 1 lets it fall to half the largest rise.
- **Policy decision (held):** `plan.next.*` is a placeholder for the plan after the Second Five-Year Plan (ends 31 Jul 1963); not canon, user decides (V3-89).
- **Policy decision (held):** new taxes (`tax.plantation.rate`, `tax.agri_income.rate`, `export.duty`) are all 0; a default rate would count the cutover flows twice (V3-112).
- **Policy decision (held):** `ration.wheat_allot` and `rice.allotment` multiples are canon questions for the central allotment (V3-50).
- **Note (quirk, not a fault):** `h["fy"]` stores a fourth element with `* 0.0` (no effect). Left as is.
- **Note (V3-231 scope):** the tax step reads `fix.ratchet_down.on` at the July step only; revenue assessment does not change.
