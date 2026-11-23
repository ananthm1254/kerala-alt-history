# Neon review G of the growth build (2026-11-24) and what follows from it

Prompt: `gemini/PROMPT-G-GROWTH-BUILD-REVIEW.md`, sent to Neon High in the notebook's Neon F chat
(`gemini.google.com/app/8f559ad8ae2c6abd`). The raw answer (about 34,000 characters) stays in that chat. The clipboard copy failed with
the browser pane hidden, so this file condenses it. Every claim was checked against the code before any build.

## Neon's verdict
- B0 (V3-267), B5 (V3-272) and V3-274 are sound; keep them as built.
- B1-B4 work; growth now answers the Plan: a 5% Plan gives +8.9% output by 1971 and a bad Plan -1.0%.
- Four design faults remain, and they explain the dead and perverse responses (ranked below).

## Ranked findings, with the classification (bug / engine fault / policy decision)

| # | Finding (Neon) | Class | Fix (levers) | Route |
|---|---|---|---|---|
| G1 | **Demand-led utilisation trap.** In 6, 7 and 12, new capacity only lowers utilisation, which cuts investment. | engine fault | Capacity-driven export supply for tradable demand-led sectors: dX = chi x max(0, cap - cap_fdi - cap0) x rho_comp^eps x (N/N0)^psi x f_port, where rho_comp is the border price over the home price. Import substitution: phi_sub = clip(r_cap^-sigma, floor, 1.25) by import group, and the substituted volume goes to home demand. Infrastructure M_inf divides unit labour cost in the cost-push block. Levers: `cap.open_dl.on`, `cap.exp_share` [6: 0.15, 7: 0.30, 12: 0.35], `cap.exp_ftz_add` 0.15, `cap.exp_comp_elast` 1.5, `cap.exp_mass_elast` 0.5, `cap.msub_sigma`, `cap.msub_floor` 0.45 | build |
| G2 | The destination-share rule overreacts to this month's utilisation. | calibration | 12-month smoothed utilisation, `cap.g_u` 1.0 -> 0.4; directed weight term `cap.dest_gamma_dir` 0.6 | build (small) |
| G3 | **Lcar binds, not liquidity.** Indian banks had no capital rule in the 1960s, so SLR is dead. | engine fault | `credit.rbi1960.on`: Lmax = min(L_LIQ, L_CDR) with L_LIQ = (1 - crr - slr - cash_buf) D - excess bonds + Refin, and L_CDR = `bank.cdr_max` 0.72 x D x (1 - phi_npl dNPL) + Refin. `bank.car_on` 0; `bank.cash_buf` 0.03; cutover L0/Lmax0 solved to about 0.82; `credit.tight_knee` 0.80 | build |
| G4 | **Own funds cover all cutover investment, so term credit never binds and DFI does nothing.** | engine fault | Cutover debt share `credit.debt_share0` (13-vector, 0.25-0.45) with L_term0 set so amortisation matches it; DFI crowd-in, I* += `credit.dfi.crowd_in` 1.35 x DFI room; `credit.dfi.sector_w` | build |
| G5 | **Extra aid trips the July tax ratchet:** aid x2 on a 5% Plan lowered I/Y and growth. | BUG | The deficit gap in fiscal.py deducts extra aid (above the cutover) and project credit: `fiscal.aid_in_gap.on` 1, `aid.grant_share` 0.70 | build (small) |
| G6 | **The FDI zone is inert.** The US+Japan pool excludes UK, Commonwealth, Hong Kong and overseas-Indian capital; zone betas are weak; kbar dilutes agglomeration. | calibration + engine fault | `fdi.pool.scale` 1.6 (cutover kept by the c bisection); export-class betas bz 1.4, bt 2.2, beq 1.0, bA 0.75; `fdi.kbar_lakh` 150; bonded imports `fdi.ftz.imp_share` 0.65; domestic co-investment `fdi.ftz.dom_crowd` 0.35. Benchmarks: Kaohsiung Rs 400-750 lakh a year, Masan 1,500-1,900, Penang 900-1,350, Kandla under 70. A full-reform Kerala zone: 200-450 lakh a year in 1963-66 and 700-1,400 in 1967-71 | build |
| G7 | **Half maintenance costs -11%, about double the plausible drag.** The wear penalty `infra.psi` erases stock, condition q is counted twice (in pow_mult, f_port and irr_rel, then again in B4), and electrification `infra.power.g_elec` 0.045 is too fast. | engine fault | psi [1.2, 1.8, 2.2, 1.5, 1.8, 1.8, 1.8, 1.5]; wear exponent `infra.maint_exp` 2.0; B4 downside scale `infra.prod.dn_scale` [power 0.35, transport 0.70, port 0.40] on log X < 0; `g_elec` 0.025. Target: -3% to -6.5% by 1971 | build |
| G8 | **A 5% Plan with CPI 2.13x is plausible for deficit finance.** What is missing is a non-inflationary financing instrument. | new instrument (policy) | Provident Fund: `pf.on` 0, `pf.rate_ee` 0.05, `pf.rate_er` 0.05, `pf.formal_share` 0.35, `pf.crowd_out` 0.35, `plan.pf_pass` 0.85 (payroll -> small savings -> Plan) | build |
| P1 | The package lacked the real East-Asian levers: devaluation in 1966 (`fx.border_mult` 1.35-1.50), protecting machinery imports from licensing (`rbk.lic_pattern[6]` 0.15) and the full-reform zone (qadm 0.9, ucurb 0.75, eq 0.10) | policy decision | scenario and steer levers, not engine | user, at the halts |
| P2 | The baseline Plan is 1.8% of output against a real 5-6% | policy decision | `plan.target_gdp` or `plan.scale` | user, 1962 June halt |

## Updated bands (Neon 8; unemployment loose)
- **Baseline 1963-71:** g 2.0-3.0%; I/Y 5.5-8.5%; CPI 71/62 1.55-1.95; u 1971 7-14% with u_ed > u_gen.
- **Signs that must hold:**
  - aid x2 on a 5% Plan beats the 5% Plan alone (GDP and cover);
  - DFI 500 gives at least +1.0%;
  - SLR 0.35 (RBI ceiling on) gives -0.8% or worse;
  - a full-reform zone beats a Kandla-style zone by at least 2.5%, with FDI under 0.6% of GDP before 1966;
  - a bad Plan falls below the baseline with higher CPI.
- **Full package (5% Plan, aid x2, PF, full zone, DFI 500, devaluation 1.40, machinery protected, HYV x2, extension, rubber 8,000):**
  - g 4.8-6.5% over 1963-71 and 5.8-7.8% over 1966-71; I/Y 1971 14-24%;
  - CPI 71/62 under 2.25; cover at least 1.8 months; u 1971 3-9%.
- **Half maintenance:** -2.5% to -7.5% by 1971.
- **1962 at 1961 levers:** within 0.2% of the pre-build path. (Today it is up to 0.6% a month, from B1; to check.)

## Status
- All of G1-G8 are proposed builds (engine changes, no canon); this fits the standing permission to improve the sim.
- P1 and P2 are the user's decisions.
