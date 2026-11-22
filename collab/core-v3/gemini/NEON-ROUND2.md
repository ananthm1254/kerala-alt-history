# Neon answer, round 2: project gate, RER and Dutch disease, India, interest groups, informal credit (2026-11-22)

Source: Gemini Neon (medium), https://share.gemini.google/a4czepmEBQbN (prompt 4 in PROMPTS-ROUND2.md). Condensed by Claude;
equations and parameters are copied as given. Claude's notes are at the end of each section. Conventions: monthly step; annual rates are divided by 12; levers are θ(t).

## 1. Project gate
**Blueprint.** Each project has a real local cost C_loc, an FX cost C_fx, a build time T, construction labour by grade (E engineers,
T technicians, S skilled), operating labour, and on completion either added capacity ΔȲ_j or a TFP boost η_j (dams, ports,
hospitals). Its state is progress p ∈ [0,1], work in progress (WIP) and a status: queued, active or done.

**Admission.**
- Each month every queued project gets a score: U = w_plan·PlanPrio + w_gap·max(0, u_j − u*) + w_pol·PolBoost − w_fx·(C_fx/T)/R_free.
- The best-scoring projects are admitted while the committed FX per month stays at or below φ_fx·R_free and the sponsor has budget or credit room.

**Rationing.**
- Available FX: S_fx = max(0, R_free − essential imports). Available labour: S_L,g = max(0, N_g − L_op,g).
- ρ_fx = min(1, S_fx/D_fx) and ρ_L,g = min(1, S_L,g/D_L,g), where D is the total demand of active projects.
- Speed: v = min(ρ_fx, min_g ρ_L,g, ρ_fin). Progress: p += v/T.
- Spending:
  - local: (C_loc/T)·P_NT·[α_oh + (1−α_oh)·v], so overheads still burn during delays;
  - FX: (C_fx/T)·v.

**Accounting.**
- Local spending goes to construction demand and FX spending to capital imports; both build up WIP on the sponsor's balance sheet.
- On completion, WIP is moved to sector capital (no net financial effect) and the production table is updated (capacity or TFP).
- Operating labour is added; if skills are short, utilisation is capped at min_g N_g/L_op,g.

**Skills.** N_g = (1−δ_g)N_g + Grad_g + upgrades − Emig_g + Ret_g, where:
- Grad_g = σ_g·Enroll from τ_g months earlier, with enrolment set by the education lever;
- Emig_g = θ_gulf(t)·μ_g·N_g·max(0, e·W_for/W_dom − r̄_g)^γ_g;
- Ret_g = λ_g·M_abroad,g.

| Param | Value (range) | Calibrate from |
|---|---|---|
| α_oh, overhead share | 0.25 (0.15-0.35) | PWD and Plan overrun audits |
| φ_fx, FX cap | 0.08 of free reserves a month (0.04-0.15) | Import licensing caps |
| Training lags τ_E, τ_T, τ_S | 48, 24, 12 months | Course lengths |
| δ_g, attrition | 3% a year | Census |
| γ_g, migration elasticity | 1.2 (0.8-1.8) | Kerala Migration Survey |
| λ_g, return rate | about 10% a year | Kerala Migration Survey |

**Stability.** Completions must outpace depreciation, and graduation plus return must cover attrition plus emigration.

**Guard rails.**
- **Zombie pipeline:** if the tightest ρ falls below 0.5, freeze admissions and mothball the lowest-priority projects (overhead 0.05) until speed is back to 0.7 or more.
- **Brain drain:** cap emigration at 2% of N_g a month; pay a domestic skill premium when N_g/L_op,g < 1.05.

*Claude's notes:*
- In v3, φ_fx·R_free should use the existing reserves and BoP, and P_NT the new pricing core.
- The project register can extend the D28 `build` effect.
- Before the 1970s, θ_gulf is about 0 (Hydrogen round 2: remittances were not material).

## 2. Real exchange rate and Dutch disease
**Remittances.** Rem_fx = Σ_g M_abroad,g·w_for,g·s_rem(t). Gulf households spend more on non-tradables: β_NT^rem 0.68 against β_NT^dom 0.45.

**Prices.**
- P_T = e·P*_T·(1+τ_T).
- P_NT = (1 + m̄ + κ_u·max(0, u_NT − u*))·(W_NT/a + input costs).
- This matches the step-4 pricing core.

**Wages.**
- Each sector's wage grows at ω_cpi·π_cpi,lag + ω_u·(u − u*) + a spillover term.
- The spillover acts only from NT wages to T wages: ω_spill^T·max(0, W_NT/W_T − ψ̄).

**Labour reallocation.**
- L_s moves towards L_tot·α_s·W_s^σL / Σ_k α_k·W_k^σL at speed λ_L.

**Real exchange rate and the squeeze.**
- q = e·P*_T/P_NT, the real exchange rate.
- μ_T = 1 − unit cost/P_T, the tradable margin.
- Tradable investment ∝ max(0, μ_T − μ_min).
- Exports X = X̄·(q/q0)^εX.

**Managed exchange rate.**
- The rate crawls with Δe/e = clamp(χ1·(π_NT − π*) − χ2·(R/M − m̄_res), ±band).
- Reserve inflows add ΔH = (1−ζ)·e·ΔR to base money, where ζ is the sterilization lever.

| Param | Value (range) |
|---|---|
| β_NT^rem / β_NT^dom | 0.68 (0.60-0.75) / 0.45 (0.40-0.52) |
| σ_L, λ_L | 1.5 (0.8-2.5), 0.03 a month |
| ω_cpi | 0.65 (0.5-0.85) |
| ω_spill^T | 0.04 a month (0.02-0.08) |
| κ_u | 0.40 (0.2-0.7) |
| ε_X | 0.85 (0.5-1.3) |
| χ1, χ2 | 0.30, 0.005 |

**Stability.**
- The wage-price loop is stable if ω_cpi × the wage share in NT × the NT share of the CPI is below 1 (about 0.18).
- The Marshall-Lerner condition εX + εM > 1 must hold.

**Guard rails.**
- Floor tradable output at 0.15 of its starting level; when q < 0.65·q0, allow an export subsidy or a depreciation override.
- Cap sterilization bills at 0.25 of GDP; above that, raise the CRR or let the currency appreciate.

*Claude's notes:*
- The 1966 export duties (Hydrogen round 2) are an example of τ_T being used against the devaluation; keep τ_T as a dated lever.
- In the alternate Kerala, Kerala has its own currency, so e is Kerala's own rate. Check the canon before setting crawl rules.

## 3. India as a neighbour that makes decisions
**India's state.**
- Harvest anomaly: h = ρ_h·h + monsoon shock.
- Food stress: z = max(0, −h) + PolStress(t).
- Relations: B ∈ [−1, 1], moving towards B̄(t) and changed by Kerala's enacted bills (ι_b).

**India's decisions.**
- Rice quota:
  - Q = 0 if h < h_crit (a drought ban);
  - otherwise Q = Q̄(t)·clamp(1 + γ_h·h + γ_B·B − γ_z·z, q_min, q_max).
- Tariff: τ_IN = clamp(τ̄ − θ_B·B + θ_retal·τ_KL, 0, τ_max).
- Border friction: f = clamp(f̄ + ψ_B·max(0, −B) + border shock, 0, f_max).

**Kerala's rice balance.**
- Requirement: req = max(0, target consumption + target stock − stock − home output).
- Bought from India: min(req, Q), at e·P_IN·(1 + c_f·f).
- The rest comes from Burma and Thailand at world prices, arriving 1-2 months later.
- Stock: I += home output + India rice + rest-of-world arrivals − consumption.
- Price: P_rice·(1 + η_I·(d̄ − I/C)/d̄), with d̄ = 2.0 months.
- PDS releases damp the price. At zero stock, consumption is rationed.

**Exports to India.** Armington: X_IN = X̄·(P_X,IN/P_comp)^−σ, where P_X,IN carries the tariff and the border friction.

| Param | Value (range) |
|---|---|
| ρ_h, h_crit | 0.85 a month, −0.12 |
| γ_h, γ_B, γ_z | 2.5, 0.4, 0.8 |
| θ_retal | 0.6 (0.3-1.0) |
| c_f | 0.15 (0.08-0.25) |
| η_I, d̄ | 0.18, 2.0 months |
| σ_arm^IN | 1.8 (1.2-3.0) |

**Stability.** η_I × the price elasticity of rice demand must be below 2, or prices cycle like a cobweb.

**Guard rails.**
- Emergency purchases from the rest of the world at 1.25× the price with no lag when cover falls below 0.5 months; cap the monthly rice price change at ±25%.
- Keep θ_retal below 0.8 and τ_IN at or below 0.60.

*Claude's notes:*
- This is the private-inflow channel the step-5 report found missing; in the alternate history Kerala's "private inflow" is rice bought from India.
- The 1964 Southern Zone closure maps to a cut in Q̄(t) or a rise in f.
- Neon's rice price rule here (stock cover) is simpler than the step-4 rule; keep the step-4 rule and add the India and rest-of-world legs as supply.

## 4a. Interest groups
**Groups.** Landlords, planters, industrial unions, agricultural unions, tenants, caste and religious communities, Gulf households.

**Clout.** C_i = (1−δ_C)·C_i + δ_C·[α_w·(W_i/W)^νw + α_n·(N_i·F_i/N)^νn + α_o·O_i], normalised to sum to 1.
- W_i is wealth from the SFC balance sheet, N_i·F_i is the voting population, and O_i is mobilisation.
- Mobilisation: O_i = clamp((1−δ_O)·O_i + β_gr·grievance + β_lit·literacy, 0, 1).

**Bills.**
- Each bill has a stance vector s_i,b. The government picks the bill with the highest V_b = Σ Ω_i·C̃_i·s_i,b − λ_fisc·DeficitHit.
- It passes if Σ C̃_i·s_i,b + GovWhip ≥ the threshold.
- Enactment flips the dated levers and moves balance-sheet items (for example, land from landlords to tenants).

**Parameters.** α_w, α_n, α_o = 0.35, 0.35, 0.30; δ_C 0.02 a month; δ_O 0.015 a month (a half-life of about 4-5 years).

**Stability.** Keep δ_C in 0.01-0.05, and allow at most one bill per policy domain every 6 months.

*Claude's notes:*
- v3 already has a legislature kernel with seat-based votes, and the government agent.
- Use clout to weight the agent's bill choice and community sentiment, not to replace the seat-based vote, which canon relies on.
- This is a design choice for the user.

## 4b. Informal credit (chitties and moneylenders)
**A new sector, INF,** sits on the signed balance sheet. Rows: chitty subscriptions D_ch (an asset of households, a liability of INF); informal loans L_inf (a liability of households, an asset of INF); INF deposits in banks; INF net worth, owned by moneylender households.

**Lending.**
- New informal loans = min(max(0, demand − formal supply), ψ_inf·(D_ch + NW_inf)).
- Formal supply is capped by branch reach φ_br(t), the CRR, the SLR and capital.

**Formalisation.** Deposits move from chitties to banks at [λ_br·Δφ_br + λ_r·(r_dep − r_ch)]·D_ch.

**Interest rate.** r_inf = r_bank + s̄_inf + κ_d·default rate + κ_gap·max(0, gap/L_inf − 1), capped at 60% a year.

**Default.**
- The default rate d = sigmoid(a0 + a1·DSR − a2·Δy_ag).
- Write-offs are a revaluation of L_inf and of NW_inf.
- If NW_inf < 0, chitty subscriptions take a haircut, and γ_cont·haircut of small-bank deposits run.
- The central bank lends as a last resort at a penalty rate, or the bank fails.

**Parameters.**
- Informal share of rural debt in 1961: 65-75% (Hydrogen round 2 gives 80-83% for Kerala).
- s̄_inf 15% a year (10-25%); λ_br 0.5; γ_cont 0.25 (0.10-0.50).
- ψ_inf at most 0.90.

**Guard rails.** Assert the SFC rows and columns every step; cap the rate at 60% and ration quantity beyond it.

*Claude's notes:*
- The Palai Central Bank collapse (Aug 1960) predates the 1962 cutover, but the contagion channel is a ready lever for later crises.
- Calibrate the informal share to the 80-83% from AIRDIS 1961-62.
