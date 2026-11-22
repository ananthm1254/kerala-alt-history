# Neon, round 8: health and education engine (SFC design)

Source: Gemini Neon (medium), https://share.gemini.google/Y5V4AGTds93n, created 22 November 2026.
Full text: `raw/neon-round8.txt`. Condensed by Claude (Haiku); equations are copied as plain text. Neon's own citations are kept and marked "Neon"; they have not been checked. The execution order and transaction matrices are in `NEON-ROUND8-EXTRA.md`.

## 0. Conventions
- Monthly step t. Household cells i in 0..449 (division x settlement x community x class), taluks u in 0..79, sex g, cohorts a in 0..100+ (monthly for a < 5, annual with 1/12 ageing for a >= 5).
- Each policy parameter is a dated schedule theta(t) = theta_r for t in [t_r, t_r+1), with theta(0) = theta_1961.
- Behavioural drivers enter as ratios or deviations from 1961 (X(t)/X0 or X(t) - X0), so every multiplier equals 1.0 at t = 0.
- Stochastic draws only when ensemble_id > 0.1 (see the inconsistency note in section 9).

## 1. Health

### 1.1 Age-specific mortality
Brackets B: inf (<1), chd (1-4), mat (per birth, 15-49), adu (5+).

mu(a,g,i,u,t) = mu0(a,g,i,u) * (Aeff_ui(t)/Aeff_ui,0)^(-bA_B) * (W_u(t)/W_u,0)^(-bW_B) * (Neff_i(t)/Neff_i,0)^(-bN_B) * exp(-bL_B * (L_F,i(t) - L_F,i,0)) * (y_i(t)/y_i,0)^(-by_B) + h_epi_au(t)

Bounds: mu in [mu_min_a, 0.25 per month].

Parameter ranges (Neon's sources):

| Parameter | Infant | Child | Maternal | Adult | Source (Neon) |
|---|---|---|---|---|---|
| bA (access and capital) | 0.28-0.38 | 0.22-0.30 | 0.45-0.60 | 0.18-0.25 | Panikar & Soman (1984); Krishnan (1976) |
| bW (water and sanitation) | 0.20-0.30 | 0.25-0.35 | 0.05-0.10 | 0.10-0.15 | Preston (1975); Cutler & Miller (2005) |
| bN (nutrition) | 0.35-0.50 | 0.45-0.60 | 0.25-0.35 | 0.20-0.30 | UN/CDS (1975); Fogel caloric curve |
| bL (female literacy, per +1.0) | 0.65-0.85 | 0.55-0.75 | 0.40-0.55 | 0.15-0.25 | Caldwell (1979); Zachariah (1984) |
| by (direct income, net) | 0.04-0.08 | 0.04-0.08 | 0.03-0.06 | 0.05-0.10 | Deliberately low: income acts through N, W, A |

Neon's note: a 10-point rise in female literacy gives a proportional fall in IMR/CMR.

### 1.2 Taluk health access
- Capacity: Kcap_u(t) = psi_drug(t) * min(aB*B_u + aP*P_u, aD*D_u + aN*Nst_u). Beds B, PHCs P, doctors D, nurses and midwives Nst. The min() is Leontief: beds without staff, or clinics without drugs, do not lower mortality.
- Catchment: Aeff_ui(t) = [sum over v in N(u) of exp(-kappa_uv) * Kcap_v(t)] / Popcatch_u(t) * phi_afford_iu(t). kappa_uv is travel decay; phi_afford is the fee-burden weight of the cell.
- Water: W_u(t) = 0.6 * w_water + 0.4 * w_san, bounded in [0.1, 1.0]. Driven by Plan water and sanitation capital.
- Nutrition: C_i = C_ration + C_market (kcal per head per day). Neon_i(t) = 1 / (1 + exp(-eta_N * (C_i - C*))), with C* = 1850 kcal/day and eta_N = 0.004. This saturating form stops gains above sufficiency.
- Female literacy L_F,i: adult female literacy, ages 15-49.
- Drug availability: psi_drug = 1 - omega_imp * (1 - FXalloc_health / FXreq_health), omega_imp in [0.5, 0.7]. Import share of drugs m_FX starts at 0.35-0.50 in 1961 and falls slowly.

### 1.3 Epidemics (cholera, smallpox, malaria, filaria)
- Hazard at taluk level: lambda_vu(t) = lambda0_vu * sigma_v(month) * R_vu(t) * (1 - E_vu(t)).
- Seasonality sigma: monsoon peak (June-September) for cholera and malaria; dry-season peak (January-April) for smallpox; low-amplitude cycle for filaria.
- Risk R: (1 - W_u) for cholera; density and unvaccinated share for smallpox; stagnant-water index for malaria and filaria.
- Campaign effectiveness E_vu in [0, 0.99]: E(t+1) = (1 - delta_v) * E(t) + theta_v * Spend_camp_vu * psi_FX_v / Pop_u * (P_u / P_u,0)^0.3.
- Smallpox: once E > 0.95 in all 80 taluks for 24 consecutive months, lambda = 0 (irreversible unless re-imported).
- Deterministic (omega = 0): expected cases = lambda * Pop. Ensemble: Poisson outbreak trigger with a 3-6 month gamma-shaped wave and spatial spillover.
- Mortality: excess h_epi = CFR * cases / Pop. CFRs: smallpox 0.15-0.30; cholera 0.05-0.15 (falls with ORS and PHC access); malaria 0.005-0.02. Filaria CFR near 0, but it builds a chronic disability stock in coastal taluks that lowers adult productivity.

### 1.4 Fertility transition
- Monthly age-specific fertility: f(a,i,u,t) = (1/12) * m(a,i; M_F,i) * g0(a,i) * exp(-gY*(YF_i - YF_i,0) - gS*(Sbar_inf_i - Sbar_inf_i,0) - gFP*(FP_u - FP_u,0)).
- Mean age at female marriage: M_F,i(t) = M0_F,i + aM*(YF_i - YF_i,0) + aemp*(FLFP_i - FLFP_i,0). 1961 baseline about 19.9 years; about 17.5-18.5 in Malabar and South Canara. aM in [0.25, 0.40] years per school-year.
- Infant survival expectation: Sbar_inf updated with lag lambda_S = 1/48 per month. gS in [1.8, 2.8] per +0.10 survival gain.
- Family planning outlay: gFP in [0.15, 0.30] per log-unit real per-capita outlay, with diminishing returns through ln(1 + FP_u).
- Female schooling direct effect: gY in [0.06, 0.10] per completed year.

### 1.5 Providers, fees and Ayurveda
- Multinomial logit over public, mission, private and Ayurveda: s_piu = exp(theta_pi + aQ*Q_p - aP*P_pu/y_i - aW*Wait_pu) / sum over q.
- Public: fee about zero; wait rises steeply above 0.85 of capacity.
- Mission: 30-50% of the private fee; concentrated in Travancore, Cochin and South Canara.
- Private: market-clearing fee; capacity grows when operating surplus exceeds the required return. Accelerates with remittances (1970s-80s).
- Ayurveda: FX import intensity about 0.02 (allopathic 0.25-0.45). Efficacy 0.75 of allopathic on chronic conditions; 0.20 on acute trauma, obstetrics and epidemics. A buffer during drug shortages, not a substitute.

### 1.6 Health money flows and capital
- Public health wages: W_health = sum over (doctor, nurse, paramedic, admin) of w_r * L_r,pub, booked to REV_HEALTH.
- Private and mission wages come from fee revenue: F_p = sum of s_piu * Visits_iu * P_pu.
- Drugs: domestic share (1 - m_FX) bought from Manufacturing; imported share m_FX bought through FX.
- Capital passes through the Plan project gate. Lags: PHCs 12-18 months; district hospitals and piped water 24-48 months. K(t+1) = (1 - delta_K) * K(t) + Completions(t), delta_K about 0.0025 per month (about 3% a year). Accelerated depreciation below a maintenance threshold.

### 1.7 Health stability conditions
- Hazard bounded: mu in [mu_min_a, 0.25 per month].
- Congestion: the wait term is Lipschitz-bounded (tanh or capped rational), so provider shares do not oscillate month to month.
- Fertility floor: TFR >= 0.8 unless overridden.

## 2. Education

### 2.1 Enrolment by stage and sex
Stages e: LP (1-4), UP (5-7), HS (8-10), UG (11-15), Tech, Med.

logit(p_des) = nu0_egi - phiF*(F_eu - Sub_ei)/y_i - phiW*w_child_eu/y_i + phiL*(Lpar_i - Lpar_i,0) + phiR*(rexp_eg - r0_eg) + gamma_cge(t)

- Fees F_eu: zero by dated lever for LP, UP and HS when free schooling extends. Sub_ei: stipends and mid-day meals.
- Opportunity cost of child labour: phiW about 0.1 for LP, 0.8-1.4 for UP and HS.
- Parents' literacy (ages 25-54): phiL in [1.2, 2.0].
- Caste and community term gamma_cge: Syrian Christian, Nair, Ezhava, Muslim, SC/ST and South Canara differentials, plus dated reform convergence (e.g. Muslim female UP/HS gap in Malabar).
- Capacity: Enr = min(p_des * Elig, Cseat_eu), where Cseat allows a shift-system stretch to 1.25 times nominal seats at a quality cost.

### 2.2 Management, grants and politics (1957-59 Act type)
- Management m: gov, aided, unaided. Aided split by body b: Church, NSS, SNDP, Muslim, Other.
- Levers: phi_direct in [0, 1] (share of aided salaries paid direct from the Treasury); pi_parity in [0.5, 1.0] (aided pay scale relative to government); rho_appt in [0, 1] (state control of aided appointments); g_maint (per-pupil maintenance grant).
- Agitation index for body b: Apol_b = Share_aid_b * max(0, lam_appt*(rho_appt - rho_tol_b) + lam_fee*(Fcap - Freq_b) - lam_grant*Delta g_maint).
- If the sum of Apol crosses a threshold: (1) instructional days in aided schools fall; (2) new aided openings by that body freeze; (3) a coalition-instability signal goes to the Politics engine.
- Neon's note: high phi_direct without high rho_appt buys teacher support with much less managerial backlash.

### 2.3 Teachers and training lags
- Stock: T(t+1) = (1 - delta_T) * T(t) + H(t). Hiring is bounded by the trained pool and by the budget or grant ceiling.
- Training lags: TTC for LP and UP, 24 months; B.Ed for HS, 12 months after UG.
- Quality: q = 1 / (1 + (PTR / PTR*)^2) * (K_sch / K_sch*)^0.2, with PTR* about 35.

### 2.4 Literacy as a cohort stock
- At age 10 (LP completion): L_10,g,i = min(1, Comp_LP * (0.75 + 0.25 * q_LP)).
- Cohorts age monthly; mortality removes less-literate older cohorts.
- Adult campaign for ages 15-55 (funded months only): L(t+1) = L(t) + theta_lit * C_lit_u * (1 - L(t)).
- Aggregate literacy moves through cohort replacement; it jumps only when a funded campaign runs.

### 2.5 Colleges and skill stocks
Four skill stocks S_q: q1 matriculates and clerical (no extra lag); q2 general graduates (lag 36-60 months); q3 technical, engineering and ITI (lag 24-48 months); q4 medical and nursing (lag 36-60 months; feeds the health engine's doctors and nurses).

S_q(t+1) = (1 - delta_ret_q) * S_q(t) + Grad_q - Emig_q + RetMig_q.
Graduate unemployment: u_q = max(0, 1 - Emp_q / S_q).
Perceived return: rexp_eg = (w_q / w_unsk) * (1 - psi_u * ubar_q), with adaptation lambda_r = 1/36 per month. psi_u in [0.4, 0.6] (credential queuing: degrees stay a lottery ticket).

### 2.6 Emigration
Emig_qi = S_qi * pi_q * eta_mig(t) * (w_ext_q / w_q)^eps_w * (1 + eps_u * u_q).
- pi_q (portability) is highest for nurses, technicians and matriculates; lower for arts graduates.
- Emigration relieves graduate unemployment and sends remittances back to households (which boosts private health and unaided school demand). It also drains q4 and tightens staffing.

### 2.7 Education stability conditions
- Probabilities bounded in [0, 1] (p_des, L, u_q).
- Adaptation lambda_r <= 1/24 per month, and seat inertia, to avoid four-year boom-bust cycles.
- Teacher payroll ceiling: aided plus government payroll cannot exceed a solvency cap without a hiring freeze, a pay-parity lag or Treasury deficit finance.

## 3. Links to other engines (interface contracts)

| From | To | Variables | Form |
|---|---|---|---|
| Health | Production (13 sectors) | labour efficiency h_prod | h_prod = (1 - sick_days/30) * Neon^thetaN * (1 - thetafil * Fil_u); thetaN in [0.15, 0.25] |
| Health | Demography kernel | mu(a,g,i,u), f(a,i,u) | monthly deaths and births update cohorts |
| Education | Health | L_F,i, YF_i, S_q4 | female literacy lowers IMR; schooling raises marriage age; nurses and doctors supply staff |
| Education | Politics, Diffusion, Culture, State capacity | cohort literacy, graduate share, Apol_b | literacy drives readership, turnout and tech adoption; graduate unemployment raises radicalisation; Apol destabilises coalitions; S_q1 and S_q2 cap administrative capacity |
| Both | Budget heads | REV_HEALTH, REV_EDU_GOV, REV_EDU_AID, REV_FP_CAMP | recurring wages, grants, domestic drugs, stipends, campaigns |
| Both | Plan and project gate | CAP_HOSP, CAP_WATER, CAP_SCH, CAP_COL | queue for capital-goods capacity |
| Both | FX budget | FX_DRUGS, FX_VACCINE, FX_LAB_EQUIPMENT | imported drugs, DDT and vaccines, lab equipment |

## 4. Calibration targets (1961-1991)

Neon's table; scale about 1.35 times real Kerala for stocks; rates transfer directly, with a 1961 drag of 1-3 points on literacy and 2-4 on IMR for South Canara.

| Indicator | 1961 | 1971 | 1981 | 1991 | Neon's note |
|---|---|---|---|---|---|
| Population (millions, real Kerala) | 16.90 | 21.35 | 25.45 | 29.10 | Kingdom 22.8M (1961) to about 39.3M (1991) |
| IMR per 1,000 | about 66 (60-70) | 58-61 | 37 | 16-17 | ±4 (1961-71), ±2 (1981-91) |
| CBR per 1,000 | 36-39 | 31.1 | 25.6 | 18.3 | ±1.5 |
| CDR per 1,000 | 12-16 | 9.0 | 6.6 | 6.0 | ±1.0 |
| Life expectancy M / F | 48 / 50 | 60 / 62 | 65 / 69 | 68.8 / 74.4 | female advantage from 1961-71 |
| Literacy total (5+ / 7+) | 55.1 (5+) | 69.8 (5+) | 78.9 (7+) | 89.8 (7+) | kingdom 1961 about 52-54 |
| Literacy M / F | 65 / 46 (5+) | 77 / 63 (5+) | 85 / 73 (7+) | 94 / 86 (7+) | gap from about 19 points to under 8 |
| GER LP / UP / HS (%) | 105 / 60 / 28 | 110 / 78 / 45 | 105 / 92 / 65 | 102 / 98 / 82 | LP near-universal by 1965 |
| School teachers (thousands) | about 110 (LP about 62) | 145 | 175 | 195 | scaled 148k to 263k |
| Govt allopathic beds | about 13,000 | 22,000 | 32,000 | 38,000 (+ about 60k private) | scaled 17.5k to 51k |
| PHCs and public health institutions | about 370 | 550 | 850 | 1,150+ | scaled 500 to 1,550 |

Sources listed by Neon: Census of India; SRS abridged life tables; Dreze and Sen; Kerala Education Commission and KSSP; Tharakan; Raman Kutty (2000); Kabir and Krishnan; C.R. Soman (2007); Panikar and Soman (1984); Zachariah (1984); Mari Bhat (1987) (Neon's source list, not checked).

## 5. The "Kerala model" puzzle

The engine must reproduce these mechanisms endogenously:
- Low-wage public provision: teacher, nurse and PHC wages scale with local income, so a modest tax base buys large real service volumes, provided the budget protects REV_EDU and REV_HEALTH.
- Female literacy, then health, then fertility: high female literacy drives IMR down and marriage age up, even while income stagnates.
- Density and ration floor: short taluk distances and the ration system keep C_i above the lethal lean-season cliff.
- Regional catch-up: public investment tilted to Malabar and South Canara closes outcome gaps (IMR, literacy) faster than bed gaps.
- Shadow side: education expansion without industrial growth gives graduate unemployment, aided-salary fiscal stress and emigration.

Must not be hard-wired:
- No "Kerala exceptionalism" dummy: no exogenous trend in IMR, CDR or TFR, and no constant lift to literacy. If REV_EDU_AID is cut, the ration is dismantled or FX_DRUGS is starved, IMR and fertility must stall or reverse.
- No costless social spending: teacher pay and hospital expansion must crowd out Plan projects, raise taxes or widen the deficit.
- No automatic private rescue: private hospitals and unaided schools appear only when household income, remittances and public congestion make them viable.

## 6. Failure modes (Neon's list)
1. Cohort literacy leakage: literacy from a static regression gives jumps when budgets change. Guard: cohort conservation; log the annual literacy change split into cohort entry, mortality exit and adult campaign.
2. Aided-salary blowout (Baumol trap): direct pay and parity with unrestricted new divisions push REV_EDU_AID above 35-40% of revenue. Guard: a state-sanction lever on new aided divisions tied to the budget ceiling.
3. Brain-drain hollowing: high external nurse and doctor wages drain S_q4, so new hospitals have zero effective capacity under the Leontief rule. Guard: a staffing-ratio monitor; nursing-college lever; service bonds.
4. FX drug starvation spiral: drug cuts raise morbidity, lower productivity and worsen FX. Guard: priority import floor for essential medicines; Ayurveda substitution for non-acute care.
5. Epidemic ensemble explosion: unbounded spillover can wipe out 5% of population in one draw. Guard: cap outbreak duration through local depletion; emergency quarantine and budget reallocation triggers.
6. Political deadlock: a permanent Apol freeze on aided expansion collapses UP and HS enrolment when the Plan cannot fund government schools. Guard: decay or negotiation term on Apol when concessions are enacted.

## 7. Outputs an encyclopaedia would cite (indicators only; no names generated)

Structured tuples (event_code, date, region_scope, trigger_metric, baseline_delta):
- Acts (policy-state transitions): governance reform (phi_direct or rho_appt >= 0.50 for 12 months, with peak Apol); universal free stage[e] (fees zero in all 80 taluks, with the enrolment jump over 36 months); public health and sanitation (vaccination code plus a 25% jump in water and sanitation per-capita allocation); aided pay parity (pi_parity = 1.00 and phi_direct = 1.00, with the aided share of REV_EDU).
- Campaigns: eradication of disease v (E >= 0.90 across 90% of taluks for 24 months, or zero smallpox cases; with averted deaths); total literacy (7+ above 90.0%, or +5 points in 36 months; with the gender gap at crossing); demographic transition (TFR below 2.1, or IMR below 20; with elapsed months and GDP per head).
- Institutions: medical college opened (project-gate completion in division d; with added S_q4 capacity); university-tier expansion (+10,000 seats over 1961; with graduate unemployment); taluk PHC saturation (all 80 taluks with a staffed PHC and psi_drug >= 0.80); Ayurveda formalised (beds and intake at 2.0 times 1961).

## 8. Implementation items Neon asked for
- The monthly update loop and SFC transaction matrix: see NEON-ROUND8-EXTRA.md.
- The 1961 regional baseline split across the four divisions: not in this answer.

## 9. Inconsistencies and gaps to check
- Ensemble switch: the spec says stochastic draws when ensemble_id > 0.1, but the pseudocode (EXTRA) uses ensemble_id == 0. Use one rule.
- Calibration IMR 1961 (about 66) differs from Hydrogen's 1960 (98) and 1965 (74). Both are estimates.
- PHC and teacher figures in section 4 differ from Hydrogen round 8 (see HYDROGEN-ROUND8.md). PHC counts differ by a factor of three or more.
- The literature citations (Panikar and Soman, Krishnan, Preston, Cutler and Miller, Caldwell, Zachariah, Fogel) are Neon's and are unchecked. Parameter ranges are Neon's estimates, not calibrated values.
- Equations give no value for the 1961 baselines (mu0, nu0, g0, M0_F). These must come from the census and SRS data.
