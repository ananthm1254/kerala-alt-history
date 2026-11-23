# Growth and economy audit (2026-11-23)

The user asked for a check of the engine for growth and economy issues, then set the principle: **the engine is a black box, and the
decisions that the user and the Claude session make (Plans, projects, government policies) must show their impact in it.** Every policy
lever should reach output, prices, jobs or the external accounts through a mechanism, not through a fitted path.

Method: a plain 1962-71 run with annual ratios and sector growth (`scratchpad/diag.py`), and a sweep that flips or scales every policy
lever and every economic calibration lever one at a time (x1.5, switches flipped) over 1962-71, recording 1971 real output, the 1963-71
growth rate, unemployment, CPI and reserve cover (`scratchpad/sweep.py`). One run takes 5 seconds.

## 1. Baseline 1962-71 (plain, seed 1962)
| | 1962 | 1966 | 1971 | Real benchmark |
|---|---|---|---|---|
| real growth | | | 2.3% a year 1963-71, about 1% a head | NSDP per head +2.9% a year 1960-61 to 1964-65 (SPB Economic Review 1967); Malaysia 1966-73 about 7.7% |
| private investment / output | 4.4% | 5.9% | 4.5% | India GFCF about 15% of GDP in the 1960s |
| Plan / output | 1.8% | 1.7% | 1.3% | real Kerala Plan outlay about 3.5-4.5% of state income (3rd Plan about Rs 170 crore over 5 years) |
| unemployment | 9.1% | 7.2% | 6.0% | high and rising into the 1970s |
| CPI | 423 | 582 | 688 (+62%) | India CPI-IW about +86% 1961-71 |
| reserve cover | | | | |

Sector growth 1962-71 (real output a year, employment a year):

| Sector | Share 1962 | Output | Employment | Note |
|---|---|---|---|---|
| rice_food | 21% | 1.8% | -0.4% | |
| plantations | 20% | 2.4% | 1.2% | capacity flat (kernel rate -0.8% a year in 1971); real rubber output rose about threefold 1961-71 |
| coconut_coir | 17% | 0.8% | 0.2% | capacity flat |
| cashew | 3% | 2.1% | 1.0% | |
| fisheries | 1% | 3.9% | 1.6% | real landings about +70% 1961-71 |
| other_traditional | 6% | 4.4% | 2.5% | |
| modern_mfg | 3% | 9.3% | 7.1% | |
| construction_utilities | 1% | 2.6% | 3.9% | productivity falls |
| trade_transport_tourism | 15% | 3.1% | 3.9% | productivity falls |
| finance_realestate | 3% | 3.1% | none | **no employment in the sector** |
| public_admin_edu_health | 11% | 1.0% | 1.7% | real output grows slower than the payroll's employment |

## 2. Faults (classed)
Already logged (`docs/engine/faults.md`, plan section 4): G1 FDI capital adds no capacity; G2 credit is working capital only, so more lending
does nothing; G3 the Plan does not follow revenue; G4 Plan capital adds no capacity; G5 devaluation pass-through; G6 unemployment falls too
far; G7 no lever-response tests; and the root cause, that no investment builds capacity (`prod.cap_pull` 1.0, `capacity.accelerator`).

New from this audit:
- **N1 engine fault:** investment and the Plan are a small and falling share of output (private 4-6%, Plan 1.8% to 1.3%). With G1-G4
  fixed, these levels set how much growth policy can buy: they need calibrating to data (Prompt E1 item 6).
- **N2 engine fault:** supply-led capacity (55% of output) follows the old kernel's fixed rates, which are near zero or negative for
  plantations, coconut and cashew; no route exists for replanting, new area, HYV, fishing fleets or estates' investment to raise it
  (crop_core and fisheries move output indices, not capacity).
- **N3 bug or engine fault:** the public sector's real output (1.0% a year) grows slower than its employment (1.7%); public output at
  cost should follow the payroll.
- **N4 bug (data):** finance_realestate has no employment.
- **N5 engine fault:** construction and trade add workers faster than output (falling productivity), which absorbs labour and helps
  push unemployment down (with G6).

## 3. Lever sweep (799 runs, no errors)
Method note: the first sweep set each lever after `build()`, so levers read at calibration (switches such as `crop.on`, starting
values ending in 0) never took effect. The rerun (`scratchpad/sweep2.py`, lever set before `build(levers=...)`) changes 73 levers by more
than 0.05% (for example `crop.on` 0 now gives +0.9% output, `infra.dep0` -2.8%, `growth.N0` -5.1% became -0.25%), and **no growth lever
below comes alive**. The figures below are from the rerun: 386 levers dead.
Base: growth 2.14% a year 1963-71, unemployment 6.0% in 1971. A lever is **dead** if 1971 output, unemployment and CPI move under 0.01%
and cover under 0.001. 372 levers are dead (122 of them policy levers); 112 more policy levers move 1971 output by under 0.3%.

**Dead levers that a growth decision would use** (the list Prompt F asks to bring to life):
- capacity and investment: `capacity.icor`, `capacity.share`, `capacity.pressure`, `invest.ret_share`, `invest.credit_share`,
  `invest.fin_on`, `invest.hi`, `invest.ramp_pts`, `invest.phi_inf`, `growth.inv_beta`, `growth.eps_K`, `growth.frontier_g`,
  `growth.alpha_fdi`, `alloc.gov`, `alloc.invest`, `alloc.plan`, `plan.next.alloc`, `fix.fin_cap.on` (engine fault: cap, G4, N1);
- credit and banking: `credit.refinance`, `credit.proj.lakh_pa`, `credit.rate_ceiling`, `credit.s_tight`, `bank.crr`, `bank.slr`,
  `bank.port.*`, `rbk.rate_step`, `rbk.rate_max` (engine fault: G2);
- tree crops: `crop.on`, all `crop.pl.*` (rubber, tea and coffee replanting and new planting, grants), `crop.coconut.plant_elast`,
  `hyv.max_share` (engine fault: N2);
- FDI and exports: `fdi.ftz`, `fdi.ftz.qadm`, `fdi.ftz.ucurb`, `fdi.lakh_pa`, `fdi.hol.months`, `fdi.exp`, `fdi.capctrl`,
  `export.subsidy`, `export.duty`, `export.promo.on`, `export.credit.eligible` (engine fault: G1);
- knowledge and infrastructure: `diffusion.extension0`, `diffusion.research0`, `diffusion.subsidy0`, `infra.split9`, `infra.maint` and
  most `infra.*` capacity levers (engine fault: infrastructure reaches neither capacity nor TFP enough to register);
- labour and wages: `wage.index`, `wage.phillips`, `wage.real_growth`, `labour.u_1961`, `hh.alpha1`, `hh.alpha2`, `hh.lambda`
  (engine fault: G6, the wage block does not feed employment or prices);
- others: `tax.land.rs_per_acre`, `tax.agri_income.exempt_lakh`, all `statecap.*`, all `own.*` switches, `urban.*` budgets, `india.on`.
  Statecap, culture, news and the halt levers are dead by design for output (their effects are elsewhere or held).

**Top movers** (change in 1971 real output, in unemployment):
| Lever | Change | Output | Unemployment | Class |
|---|---|---|---|---|
| `bank.fail_share` | 0 to 0.1 | +7.5% | +3.5 pts | **sweep artefact**: the lever is the share of deposits failing *in the month* (V3-233, a one-month pulse); 0.1 held for nine years fails banks every month, and the deposit-insurance payouts (government transfers with no ceiling) drive CPI +1,869%. Not a bug; a minor engine fault that DI payouts have no limit |
| `india.rupee` | x1.5 | -6.9% | | expected (the exchange rate) |
| `fx.border_mult` | x1.5 | -6.2% | | expected |
| `gate.on` | 1 to 0 | -5.6% | | **expected, with a caveat**: gate 0 spends the Plan as a flow (the old rule), and infra reads completions only from the gate, so no power, roads or ports get built. It shows that the project route is the Plan's main channel to output; the caveat (infra fed only through the gate) is already in faults.md section 3 |
| `infra.power.g_elec` | x1.5 | -5.4% | | check sign: faster electricity demand growth lowers output (a power shortage), plausible but large |
| `fx.regime`, `dev.auto` | flip | -4.9% | | expected |
| `rbk.lic_max` | x1.5 | +1.9% | | expected (import licences) |
| `plan.scale` | x1.5 | **+2.0%** | | engine fault G4/N1: a Plan half as large again buys 0.2% a year |
| `budget.real_growth` | 0 to 0.1 | +1.7% | | weak, same cause |
| `works.on` | 1 to 0 | -1.8% | | the only route by which projects reach output (works' TFP) |

So the sweep confirms the audit: the levers that a government uses to raise growth (investment, credit, the Plan, export zones, tree
crops, extension) are dead or weak, and the large movers are prices and exchange-rate levers. Neither large-mover oddity is a bug (`bank.fail_share` is a monthly pulse;
`gate.on` 0 removes infrastructure completions).

## 4. Next
A Neon design question in the Gemini notebook "Kerala Alt History Simulation Research" (it holds the engine docs): how to integrate
decisions into the black box (capital stock and vintages by sector fed by every kind of investment; credit-funded investment; the Plan
and projects into capacity; labour), with the sweep's dead levers as the list to bring to life. Prompt E's answers (E1 data, E2 design)
from the earlier chats are to be extracted too.
