# Neon, round 8, extra answer: monthly execution order and transaction matrices

Source: Gemini Neon (medium), https://share.gemini.google/h04vJMu6ZkgV, created 22 November 2026.
Full text: `raw/gemini-round8-extra.txt`. Condensed by Claude (Haiku). The pseudocode's function names are Neon's; the logic is condensed, not copied line by line. Read with `NEON-ROUND8.md`, which holds the equations.

## 1. Monthly execution order (tick t to t+1)

Cadence: begin-of-month stocks, then within-month flows that all clear together, then end-of-month stocks. Every behavioural multiplier reads begin-of-month stocks or prior-month signals.

**Phase 0. Load levers and read-only snapshots**
1. Load the dated levers at t (fees, phi_direct, pi_parity, rho_appt, grants, campaign budgets, FX floors). Set the calendar month m = t mod 12.
2. Read the disposable income of the cells (lagged one month), calorie intake (ration plus market), unskilled wages by taluk, skill wages by tier, and external wages (Neon's lever).
3. Allocate FX across drugs, vaccines and lab equipment against requirements, with an essential-drug floor.

**Phase 1. Supply capacity, FX bottlenecks and aided-school politics**
4. FX availability multipliers: psi_drug from the drugs allocation (section 1.2 of NEON-ROUND8); psi_vacc from the vaccine allocation.
5. Taluk capacity: Kcap_u = psi_drug * min(beds and PHCs term, doctors and nurses term). Catchment access: Aeff_raw_u = (decay matrix times Kcap) / max(1, decay matrix times population).
6. Aided politics: compute Apol_b for each management body. If the total crosses the threshold, cut aided instructional days (floor 0.5) and freeze expansion for bodies above their own threshold.
7. Seats and quality: Cseat = 1.25 times nominal seats. PTR per level and taluk, then q = 1 / (1 + (PTR/PTR*)^2) * (K_sch / K*)^0.2, scaled by the aided-day multiplier.

**Phase 2. Health demand, epidemics and enrolment**
8. Provider choice: wait time = wait_max * tanh(last month's utilisation / scale). Multinomial logit shares over the four providers. Visits = share * base visit rate * population. Out-of-pocket fees by provider. Affordability weight phi_afford; Aeff = Aeff_raw * phi_afford.
9. Epidemics: risk R from water, density and unvaccinated share. Hazard lambda = base * monsoon or dry-season factor * R * (1 - E). Smallpox hazard set to zero where eradicated.
10. Cases: expected value in the deterministic run (ensemble 0); Poisson outbreak draws in ensemble runs. Excess mortality from cases and the PHC base. Morbidity (sick days) from cases, the filaria stock and Aeff.
11. Enrolment: in June (academic-year start) the logistic demand is computed and rationed by seats. In other months only monthly dropout applies, driven by income, wage shocks and stipends.

**Phase 3. Rates and exports to other engines**
12. Nutrition index Neon_i = 1 / (1 + exp(-eta_N * (calories - C*))).
13. Mortality hazards by age and sex relative to the 1961 baseline (access, water, nutrition, female literacy, income, epidemics), clipped to [mu_min, 0.25 per month].
14. Fertility: marriage age from schooling and female labour participation; age-specific fertility via the Coale-Trussell structure with the infant-survival lag and family-planning terms; TFR floor 0.8.
15. Labour productivity multiplier h_prod = (1 - sick days/30) * Neon^thetaN * (1 - thetafil * filaria stock). Exported to the 13 production sectors.
16. Export to Politics: aided agitation indices, total literacy by taluk, graduate unemployment by skill tier.

**Phase 4. SFC flows, budget heads and project gate**
17. Compute all monthly transaction flows (section 2 of this file) from the state at t and the Phase 1 to 3 values.
18. Post revenue flows to the budget heads REV_HEALTH, REV_EDU_GOV, REV_EDU_AID, REV_FP_CAMP and REV_STIPEND.
19. Advance the Plan project gate with capital tranches (CAP_HOSP, CAP_WATER, CAP_SCH, CAP_COL). Completions come back from the gate; aided expansion freezes are applied here.
20. Post sector purchases (construction, manufacturing and pharma, agriculture and meals), FX imports, household wages, stipends, fees and donations, and provider ledgers.
21. Run the SFC invariant check (zero-sum rows and columns to within 1e-9). Hard-fail on error.

**Phase 5. Stock updates and logging (t to t+1)**
22. Demography kernel advances population with the exported mortality and fertility.
23. Cohort literacy advection: LP completers enter at age 10; the adult campaign adds literacy to ages 15-55 if funded. No macro leakage.
24. Teachers: pipeline advances; new hires are capped by the hiring budget; stock updated with delta_T.
25. Colleges and skill stocks: graduates by skill tier; emigration by tier; stock update with retention and return migrants; graduate unemployment recomputed.
26. Physical stocks: health and education capital updated with completions and depreciation; water index updated and clipped to [0.1, 1.0].
27. Campaign effectiveness E updated and clipped to [0, 0.99]. Perceived infant survival (lag 1/48 per month). Realised returns for the education expectations (lag 1/36 per month). Provider utilisation for the next month's wait term.
28. Log encyclopaedia milestone tuples (section 6 of NEON-ROUND8: acts, campaigns, institutions; indicators only).

## 2. Transaction-flow matrix (monthly rupees)

Sign convention (Godley-Lavoie): + is a source of funds or a liability increase; - is a use of funds or an asset acquisition. Rows should sum to 0. Columns are the institutional sectors, with the 13 production sectors tagged by target code ([Agri], [Mfg], [Const], [Util]). "Non-state providers" combines mission, private allopathic and private Ayurveda health, and aided, mission and unaided schools.

| # | Flow | Households (450 cells) | 13 production sectors | Non-state providers | Treasury, revenue budget | Plan, capital gate | Central bank, FX and RoW | Row sum |
|---|---|---|---|---|---|---|---|---|
| 1 | Public health and govt school wages (REV_HEALTH, REV_EDU_GOV) | +W_H+E,pub | | | -W_H+E,pub | | | 0 |
| 2 | Aided teacher wages, direct treasury pay (phi_direct, REV_EDU_AID) | +W_aid,dir | | | -W_aid,dir | | | 0 |
| 3 | Aided (manager-routed), mission and private wages | +W_priv | | -W_priv | | | | 0 |
| 4 | Grants-in-aid, maintenance and non-direct salary (REV_EDU_AID) | | | +G_aid | -G_aid | | | 0 |
| 5 | Out-of-pocket fees, private and mission health, unaided tuition | -F_oop | | +F_oop | | | | 0 |
| 6 | Targeted stipends and scholarships (REV_STIPEND) | +Sub_edu | | | -Sub_edu | | | 0 |
| 7 | Mid-day meals and hospital diets [Agri/Food] | | +C_meal | -C_priv,meal | -C_pub,meal | | | 0 |
| 8 | Domestic drugs, Ayurveda, textbooks and supplies [Mfg/Print] | | +D_dom | -D_priv,dom | -D_pub,dom | | | 0 |
| 9 | Imported drugs, vaccines, DDT, lab equipment (FX_DRUGS, FX_VACC, FX_LAB) | | | -M_priv,FX | -M_pub,FX | -M_cap,FX | +M_tot,FX | 0 |
| 10 | Plan capital tranches (hospitals, PHCs, schools, water) [Const/Util] | | +I_H+E+W | | | -I_H+E+W | | 0 |
| 11 | Private and mission capital formation (beds, unaided schools) [Const] | | +I_H+E,priv | -I_H+E,priv | | | | 0 |
| 12 | Domestic charitable and community donations | -Don_dom | | +Don_dom | | | | 0 |
| 13 | Foreign mission grants and emigrant remittances | +Rem_FX | | +Don_FX | | | -(Rem_FX + Don_FX) | 0 |
| 14 | Revenue-to-Plan transfer and general macro funding | | -Pi_H&E (I-O value added) | | +T_alloc,tax | +T_alloc,plan | | **Delta macro\* (not zero by construction)** |
| 15 | Change in financial balances (cash, deposits, bonds, FX) | -ΔFA_HH | -ΔFA_Sec | -ΔFA_Prov | +ΔB_rev | +ΔB_cap | +ΔFX_res | 0 |
| | **Column sum** | 0 | 0 | 0 | 0 | 0 | 0 | |

Budget-head routing (Neon's equations):
- REV_HEALTH = W_pub + C_meal,hosp,pub + D_dom,drug,pub + M_FX,drug,pub
- REV_FP_CAMP = W_camp + D_dom,camp + M_FX,vacc,DDT
- REV_EDU_GOV = W_pub,edu + C_meal,sch + D_dom,textbook
- REV_EDU_AID = phi_direct * pi_parity * W_aid,full + (1 - phi_direct) * G_sal + g_maint * Enr_aid
- CAP_HOSP + CAP_WATER + CAP_SCH + CAP_COL = I_Plan,(H+E+W) + M_FX,cap

## 3. Balance-sheet matrix (end of month, rupees and memorandum stocks)

Financial assets (+) and liabilities (-) sum to 0 across each row. Physical capital is a positive asset with no liability, so it appears in the net-worth column. Human and epidemiological stocks are not monetised; they sit in a memorandum ledger.

| Stock | Households | 13 production sectors | Non-state providers | Treasury and Plan | Central bank, FX and RoW | Row sum |
|---|---|---|---|---|---|---|
| Physical: hospitals, PHCs, beds (K_health) | | | +K_priv,health | +K_pub,health | | +K_tot,health |
| Physical: water and sanitation (K_water) | | | | +K_pub,water | | +K_tot,water |
| Physical: schools, colleges, labs (K_edu) | | | +K_aid+unaided | +K_govt | | +K_tot,edu |
| Project-gate work in progress (WIP_Plan) | | | +WIP_priv | +WIP_pub | | +WIP_tot |
| Drug, vaccine and supply inventories (INV) | | +INV_mfg | +INV_priv | +INV_pub | | +INV_tot |
| Money and deposits (M) | +M_HH | +M_Sec | +M_Prov | 0 | -M_tot | 0 |
| Treasury bills and Plan debt (B) | +B_HH | | +B_Prov | -B_tot | +B_CB | 0 |
| FX reserves | | | | | +FX, -FX_RoW | 0 |
| Net worth (V) | -V_HH | -V_Sec | -V_Prov | -V_State | -V_CB/RoW | -sum K_tot |

Memorandum ledger (non-financial, never monetised):
- Demography and literacy: population P(a,g,i,u); cohort literacy L(a,g,i) in [0,1]; mean completed schooling years.
- Education and skill pipelines: enrolment; active teachers; teacher trainees; college cohorts by months to graduation; skill stocks S_q1 to S_q4.
- Epidemiology: campaign effectiveness E in [0, 0.99]; filaria disability stock; perceived infant survival.

## 4. Invariants (checked at the end of Phases 4 and 5, every tick)
1. Horizontal conservation: each row of the flow matrix sums to 0 within 1e-9 (row 14 excepted, see the note below).
2. WIP conservation: WIP(t+1) = WIP(t) + I_Plan,(H+E+W) + M_FX,cap - Completions_cost. Physical capital rises only when completions leave WIP. Cancelled projects are written off to a revaluation account.
3. FX identity: change in FX from H&E = (Rem_FX + Don_FX) - (M_FX,pub + M_FX,priv + M_FX,cap), checked against the central bank's monthly ledger.
4. Literacy and skill conservation: change in the sum of population times literacy = LP inflow at age 10 + adult campaign inflow - deaths outflow - net migration literacy outflow. No phantom literacy.

Note on row 14: the matrix has a residual term (Delta macro\*) in the row sum, and the I-O value-added term is not defined as a flow in this answer. Neon says the row collapses into standard tax, wage and I-O rows in the full-economy matrix. That is a claim to check when the full matrix is built, not a closed row.

## 5. What this adds beyond NEON-ROUND8.md
- It fixes the order of operations. Income and utilisation enter with a lag, FX allocation runs before supply, and enrolment is decided only in June, so there is no within-month feedback loop.
- It gives the matrix that routes every health and education rupee to a budget head, a sector, a provider, FX or the Plan, and the four invariants that the build should check each tick.
- It adds a memorandum ledger, so human and epidemiological stocks are tracked without being counted as wealth.
- It names the hard-fail rule: a rupee created or lost stops the run.
- Open points for the build: the ensemble switch (`> 0.1` in the spec, `== 0` in the pseudocode); row 14's residual; the one-month lag on utilisation; and function names such as `ration_by_seats`, which is probably a typo for rationing by seats.
