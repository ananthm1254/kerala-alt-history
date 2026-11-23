# Prompt F (2026-11-23): how decisions reach growth in Core v3 (Neon, in the notebook "Kerala Alt History Simulation Research")

Sent in the Gemini notebook, which holds the engine docs (docs/README.md, docs/engine/overview.md, the core pages, docs/engine/faults.md).

---

You have the documentation of Core v3, the monthly stock-flow engine of an alternate-history sovereign Kerala (from 1962), in this
notebook's sources: start with README.md, overview.md, faults.md and the core pages production.md, market_trade.md, households.md,
finance.md, fiscal.md, works.md, project_gate.md, infra_core.md, fdi_core.md, labour_core.md, crop_core.md, fisheries_core.md.

**How the engine is used.** The engine is a black box. Each simulated year the user and an AI session make the decisions a government
would make: the Annual Plan and its projects (dams, power stations, ports, roads, irrigation, factories), the budget and taxes, bank
and credit policy (directed credit, refinance, term lending institutions), foreign aid and loans, export zones and FDI terms,
devaluation, land reform, education and health programmes, the ration. Those decisions enter as dated levers or named projects. The
engine must then show their impact through its mechanisms: a good Plan with productive projects and enough finance should raise growth
over years; a bad one (projects with long gestation, poor maintenance, debt) should show its cost. Outcomes must not be fitted paths.

**The problem.** In the engine today, growth is about 2.3% a year 1963-71 (1% a head) whatever the decisions are, because:
1. No investment builds capacity. Supply-led sectors (rice, plantations, coconut, cashew, fisheries, forestry: 55% of output) grow on a
   fixed path from an older annual kernel (`prod.cap_pull` = 1.0), flat or negative for plantations, coconut and cashew. Demand-led
   sectors' capacity follows their own output with an accelerator (`capacity.accelerator` 0.03).
2. Completed FDI capital only updates a foreign ownership share (an export zone raises FDI sevenfold, and GDP doesn't move).
3. Bank credit is working capital only (loans = a share of output), so more lending, refinance or directed credit changes nothing.
4. The Plan's capital (works and projects) builds infrastructure stocks (power, roads, ports, irrigation) but not sector capacity, and
   the Plan does not grow with revenue. Plan is 1.8% of output falling to 1.3%; private investment 4-6% of output.
5. The labour block lets unemployment fall from 9% to 6% by 1971 at 1% growth a head (real Kerala: high and rising), and under 2% on
   faster paths.
6. A lever sweep (every policy lever flipped or scaled x1.5, 1962-71) finds these levers with no effect on 1971 output, unemployment,
   prices or reserves: capacity.icor, capacity.share, invest.ret_share, invest.credit_share, invest.fin_on, growth.inv_beta, growth.eps_K, growth.alpha_fdi, alloc.gov/invest/plan, plan.next.alloc; credit.refinance, credit.proj.lakh_pa, credit.rate_ceiling, bank.crr, bank.slr, rbk.rate_step; crop.on and every crop.pl.* (rubber/tea/coffee replanting and new planting, grants), hyv.max_share; fdi.ftz, fdi.lakh_pa, fdi.hol.months, fdi.exp, export.subsidy, export.duty, export.promo.on, export.credit.eligible; diffusion.extension0/research0/subsidy0, infra.split9, infra.maint; wage.index, wage.phillips, wage.real_growth; tax.land.rs_per_acre. Weak: plan.scale x1.5 adds only 2.0% to 1971 output (0.2% a year), budget.real_growth +1.7%, diffusion.extension +0.3%, aid.scale +0.3%. The big movers are price and exchange-rate levers (india.rupee -6.9%, fx.border_mult -6.2%), and bank.fail_share 0.1 raises output 7.5% through a 19-fold CPI rise (a bug).

**What I need: a design that makes decisions matter, inside the existing v3 structure (13 sectors, 450 household cells, the ledger, the
levers, the monthly tick; every new piece with an on-switch, an off path identical to today, and a neutral cutover at December 1961).**
1. **Capital and capacity.** A capital stock by sector (vintages or perpetual inventory) fed by every kind of investment: private
   (Kaleckian, retained profit), credit-funded, Plan projects (by the project's sector and gestation), FDI completed capital, aid-funded,
   replanting and new area in tree crops, fishing fleets. Capacity from capital with a sector capital-output ratio, utilisation and
   depreciation. How it replaces `cap_pull` and the accelerator while keeping the 1962 path when decisions are at 1961 levels (the
   older kernel's rates as the implied 1961-trend investment?). Plausible ICORs and gestation lags for 1960s Kerala and India, and for
   Malaysia, Korea and Taiwan.
2. **Infrastructure into productivity.** How the infrastructure stocks (power, roads, ports, irrigation, already built by projects)
   should raise sector capacity or TFP (bottleneck or Cobb-Douglas share), so a dam or a port shows its impact.
3. **Finance.** Term lending and directed credit that fund investment; when finance binds and when it doesn't; how a development bank
   or refinance shows up; the link to deposits and the cover rule.
4. **The Plan.** Its size and financing (revenue, borrowing, aid) as the user's decision, with what happens when it outruns finance
   (crowding out, inflation, reserves), and project selection quality (a lever for project returns or overruns).
5. **Labour.** Labour force growth (population, rising female and educated participation, emigration), employment elasticities for a
   labour-surplus economy, a separate educated-unemployed pool queueing for public jobs, the informal absorption, and the unemployment
   path to expect 1962-71 at 2.5% and at 5% growth.
6. **Checks.** Lever-response tests (each decision moves output in the expected direction, by a band), and red-flag bands for 1962-71.
Order the pieces by impact on making decisions matter, keep the equations compact, mark guesses, and say which data series calibrate
which parameter.
