# Neon answer: price formation in a monthly SFC model (2026-11-22)

Source: Gemini Neon (medium), share link https://share.gemini.google/MXKSBful68D5 (prompt 2 in PROMPTS.md).
Condensed by Claude; equations and parameters are copied as given. Claude's notes are at the end.

## Diagnosis
1960s Kerala had two pricing regimes. Surplus labour kept demand-pull weak in services. Rice deficits drove a flex-price food
shock, and that shock reached the fixed-price non-tradables through wage indexation and construction bottlenecks.

## Recommended blend
- **Domestic food (P_Fd):** flex-price. It is driven by the rice inventory gap and the flow gap, and anchored to import parity plus a
  Food Zone wedge tau_fz.
- **Non-tradables (P_NT):** about 80% cost-push and 20% demand. A partial-adjustment mark-up over nominal unit labour and input cost;
  the mark-up widens asymmetrically when utilisation is above normal.

## Equations (monthly)
- **CPI (geometric):** P_CPI = P_F^wF · P_NT^wNT · P_T^wT, with weights summing to 1.
- **Food composite:** P_F = θd·P_Fd + θr·P_ration + (1−θd−θr)·P_Fm, where P_Fm = E·P*_F (import or inter-state parity).
- **Domestic food price:**
  - π_Fd = φs·(s* − s_{t−1})/s* + φd·(D_F − S_F)/S_F + φm·ln((1+τ_fz)·P_Fm / P_Fd,t−1)
  - P_Fd = P_Fd,t−1 · exp(clip(π_Fd, ±π̄_F))
  - s is the rice stock in months of consumption; s* = 2.0.
  - τ_fz is 0.05 in normal years and 0.25-0.40 under the 1964-66 movement controls.
- **Unit cost of non-tradables:** UC_NT = W/A_NT + a_T·P_T + a_F·P_F.
- **Mark-up:** μ = μ0 + γu+·max(0, u−u*) − γu−·max(0, u*−u), using lagged, smoothed utilisation.
- **NT price:** target P̃_NT = (1+μ)·UC_NT; P_NT = P_NT,t−1 + λNT·(P̃_NT − P_NT,t−1), with a cap on the monthly change.
- **Wages:**
  - π̄_CPI = ηW·ln(P_CPI,t−1/P_CPI,t−2) + (1−ηW)·π̄_CPI,t−1 (an exponential moving average)
  - W = W_{t−1} · exp(β·π̄_CPI + ψL·(u−u*) + g_A)

## Parameters (monthly)

| Param | Meaning | Value | Range | Calibrate from |
|---|---|---|---|---|
| wF, wNT, wT | CPI weights | 0.62, 0.25, 0.13 | wF 0.55-0.68 | CPI-AL Kerala weighting diagram |
| μ0 | Base NT mark-up | 0.25 | 0.15-0.35 | SDP operating surplus over the wage bill |
| λNT | NT adjustment speed | 0.15 (half-life about 4 months) | 0.10-0.25 | Lag from rice to the CPI-AL miscellaneous sub-index |
| γu+, γu− | Utilisation mark-up | 0.30, 0.08 | γu+ 0.15-0.50 | Plan capital outlay vs building prices |
| φs, φd | Food stock and flow gaps | 0.08, 0.10 | 0.04-0.15 | Rice prices vs arrivals |
| φm | Pull to import parity | 0.06 | 0.03-0.12 | Kerala vs Andhra/Madras spread |
| β | Wage indexation | 0.70 | 0.55-0.85 | Paddy wage growth / CPI-AL growth |
| ηW | Indexation lag weight | 0.25 (3-4 month lag) | 0.15-0.35 | DA revision frequency |
| ψL | Labour tightness | 0.01 | 0-0.02 | Kept low (surplus labour) |
| g_A | Trend productivity, monthly | 0.0005-0.001 | | |
| π̄_F, π̄_NT | Monthly log caps | 0.05, 0.03 | | |

## How the spiral plays out
1. **Months 1-12:** paddy output falls 15-20% and τ_fz rises from 0.05 to 0.30. Open-market rice rises 35-40% over 12-18 months, and composite food rises 28-32% (the ration softens it). The CPI rises about 18% on impact.
2. **Months 4-30:** wages rise about 13% in the first round (β 0.70, lag 3-4 months), and P_NT rises 9-10% over the next year.
3. **Months 24-48:** the second round adds about 2.5% to the CPI. Once stocks recover, food inflation stops, and the CPI settles at a higher level.

Gemini's claim: the CPI ends about 30-32% higher and nominal output about 40-45% higher. The 1966 devaluation enters through E.

**Stability condition**
- The loop gain is ρ = β·(wNT·αL + wF·θd·αL,F).
- It must be below 1, and should stay at or below 0.70 for clean damping.
- At the baseline, ρ ≈ 0.70 × (0.175 + 0.124) ≈ 0.21, so the multiplier is 1.27.
- Stability breaks if import parity or expectations are indexed at weight 1 or more, or if γu+ runs on credit that is fully accommodated.
- The anchors are β < 1 and exogenous tradable prices.

## SFC feedbacks
1. **Money demand:** M_d = κ·P_CPI·C. A jump in prices cuts real balances, buffer-stock households trim spending, and utilisation falls.
   Inventory revaluation (P_t − P_{t−1})·INV_{t−1} goes to the revaluation account only.
2. **Credit:** firms borrow working capital to cover nominal costs. Lending is capped at L_max = min(K_bank/CAR, (1−CRR−SLR)·D),
   and rationing caps investment and utilisation.
3. **Interest:** the base rate is administered and stepwise. The effective rate is r_eff = r_base + ν·max(0, L/L_max − 0.85).
4. **Fiscal:**
   - Ad valorem taxes (sales tax, agricultural income tax) scale with P·Y; specific levies (land revenue, fees) stay flat in nominal terms.
   - Government DA is indexed with β_G ≈ 0.75.
   - Plan capital outlay is fixed in the nominal budget.
   - The deficit is financed by central grants and loans plus state bonds held by banks under the SLR.

## Failure modes and guard rails

| Failure mode | Cause | Guard rail |
|---|---|---|
| Oscillation | λNT above 0.35 or φs above 0.20 | Cap λNT ≤ 0.25; ηW ≤ 0.30; smooth utilisation over 3 months |
| Runaway inflation | ρ ≥ 1, or no food anchor, or unlimited credit | Keep β ≤ 0.85 and φm > 0; clamp monthly price changes; enforce hard credit ceilings |
| Stickiness (the current fault) | Real instead of nominal wage in unit cost, food weight too low, ration share too high, or λ too low | Use nominal W; set wF ≈ 0.62 and θd ≥ 0.45; keep λNT ≥ 0.12 |
| SFC leak | Prices changed in mid-step, or revaluation missing | Freeze prices at the start of the step; book revaluations; assert all sums are under 1e-9 |

**Monthly step order (Gemini's pseudocode)**
1. Set tradable and import prices from E.
2. Set the domestic food price.
3. Set the food composite.
4. Update the CPI EMA and wages.
5. Set unit cost, mark-up and P_NT, with the cap.
6. Compute the CPI.
7. Book revaluations.
8. Compute the credit ceiling, rationing and r_eff.
9. Run household buffer consumption, investment and the goods market with the BoP.
10. Collect taxes (ad valorem plus specific) and pay DA-indexed government wages.
11. Update the balance sheet and run the SFC asserts.
12. Roll the state forward.

## Claude's notes for the build
- **The arithmetic does not reach +30%.**
  - An impact of about +18% times a multiplier of 1.27 gives about +23% from food alone.
  - The rest has to come from three things: the larger open-market rise in the real record (+76% over 1964-66, Hydrogen), a lower ration share, and the June 1966 devaluation.
  - Calibrate θd and τ_fz to the Hydrogen rice prices instead of trusting the narrative.
- **Check v3's own unit cost first.** "Real wage in unit cost" and "food weight too low" are the two causes of stickiness it names.
- **Map to v3 levers:** wF, wNT, wT; μ0; λNT; γu+ and γu−; φs, φd, φm; β (the existing wage-indexation lever); ηW; τ_fz (dated, a new Food Zone lever); θd and θr (from the ration volume).
