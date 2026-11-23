# Independent Kerala: engine and year-cycle documentation

These pages document Core v3, the monthly simulation engine of the Kingdom of Kerala, and how to run a year of the history on it. They
travel with the code on branch `exp/core-v3`. They were drafted on 2026-11-23 from the code, the design notes and the assumption log.
Where a page and the code disagree, the code is right: fix the page, or list the mismatch in `engine/faults.md`.

## Start here
| If you want to | Read |
|---|---|
| Run the next year | [year-cycle/running-a-year.md](year-cycle/running-a-year.md) |
| Find or set a lever | [year-cycle/levers.md](year-cycle/levers.md), [year-cycle/policy-levers.md](year-cycle/policy-levers.md) (generated) |
| Fix something that went wrong | [year-cycle/troubleshooting.md](year-cycle/troubleshooting.md) |
| Understand the engine | [engine/overview.md](engine/overview.md) |
| See what is broken or waiting for a decision | [engine/faults.md](engine/faults.md) |
| See what data it uses | [engine/data.md](engine/data.md) |
| Read about one core | `engine/cores/<module>.md` (below) |

## The cores (`engine/cores/`)
Each page has the same sections (`engine/cores/_TEMPLATE.md`): switch, V3 numbers, design source; purpose; **model** (the named
economic or statistical model); state; how it works (equations with lever names); inputs; outputs; levers; calibration and data;
tests; known faults. `engine/cores/_facts/<module>.md` are generated facts sheets for each module (levers with values and notes, the
`sim.m` keys written and read, V3 numbers with their assumption text, tests). Regenerate them with `python tools/doc_facts.py` after any
change. Where a core page and its facts sheet disagree on a lever value, the facts sheet is current.

| Area | Cores |
|---|---|
| World and boundary | [world_boundary](engine/cores/world_boundary.md), [world_prices_core](engine/cores/world_prices_core.md), [india](engine/cores/india.md), [worldev](engine/cores/worldev.md) |
| Production and markets | [production](engine/cores/production.md), [prod_core](engine/cores/prod_core.md), [market_trade](engine/cores/market_trade.md) (pricing, demand, trade, rice), [crop_core](engine/cores/crop_core.md), [fisheries_core](engine/cores/fisheries_core.md), [abkari_core](engine/cores/abkari_core.md) |
| Households and labour | [households](engine/cores/households.md), [labour_core](engine/cores/labour_core.md), [payroll_core](engine/cores/payroll_core.md), [hartals_core](engine/cores/hartals_core.md), [informal](engine/cores/informal.md) |
| Money, finance and the external sector | [finance](engine/cores/finance.md), [portfolio](engine/cores/portfolio.md), [ledger](engine/cores/ledger.md), [rer](engine/cores/rer.md), [fdi_core](engine/cores/fdi_core.md), [ownership](engine/cores/ownership.md), [export_slide](engine/cores/export_slide.md), [export_support](engine/cores/export_support.md) |
| The state | [fiscal](engine/cores/fiscal.md), [works](engine/cores/works.md), [project_gate](engine/cores/project_gate.md), [infra_core](engine/cores/infra_core.md), [statecap_core](engine/cores/statecap_core.md) |
| People | [demography](engine/cores/demography.md), [health_core](engine/cores/health_core.md), [education_core](engine/cores/education_core.md), [urban_core](engine/cores/urban_core.md), [diffusion_core](engine/cores/diffusion_core.md) |
| Environment, hazards, law | [environment_core](engine/cores/environment_core.md), [hazard_core](engine/cores/hazard_core.md), [justice_core](engine/cores/justice_core.md) |
| Politics and society | [politics_core](engine/cores/politics_core.md), [legislature_core](engine/cores/legislature_core.md), [government_core](engine/cores/government_core.md), [elections_v3](engine/cores/elections_v3.md), [news_v3](engine/cores/news_v3.md), [groups_core](engine/cores/groups_core.md), [facades_core](engine/cores/facades_core.md), [land_society_core](engine/cores/land_society_core.md), [culture_core](engine/cores/culture_core.md), [sport_core](engine/cores/sport_core.md) |
| Running it | [year](engine/cores/year.md), [steer_v3](engine/cores/steer_v3.md), [cutover](engine/cores/cutover.md), [support modules](engine/cores/support-modules.md) |

## Conventions
- **Levers:** every number a session, proposal or event might move is a dated lever in `sim/policy/params/core_v3.yaml`, tier `policy`
  (the user's and the year cycle's) or `calibration` (fitted to data, changed only in a build).
- **Switches and the off path:** every core has `<core>.on` (default 1). At 0 the run is bit-identical to the run before the core
  existed.
- **V3-n:** each assumption has an entry in `collab/core-v3/ASSUMPTIONS.md`; pages and lever notes cite the numbers.
- **Issue classes:** bug, engine fault, policy decision (with the lever), doc mismatch.
- **Canon markers** in the history pages: (R) real, (◇) real but altered, (◆) alternate, (S) simulation output with the run id.
  Canon belongs to the user. The engine produces simulation output; a year becomes canon when the user approves it.

## Status of these docs (2026-11-23)
- The core pages were drafted by Haiku scouts from the code and the facts sheets, and spot-checked. Some name a legacy kernel's equations
  as "see code" rather than writing them out (the World kernels that v3 wraps: the growth kernel, demography's cohort step, politics'
  sentiment, the legislature and the land engine).
- The skills in `.claude/skills/` still give the World engine's commands; `year-cycle/running-a-year.md` has the v3 ones.
