# Neon answer, round 9 B: migration and remittances engine (2026-11-22)

Source: Gemini Neon, https://share.gemini.google/L1AthxWwv9lz (Prompt B, PROMPTS-ROUND9.md). Condensed by Haiku (scout); equations and parameters as given, LaTeX rewritten in Unicode.

## 0. Index sets, ledger, monthly slot

- Destinations d: CEY, MLS (Malaya and Singapore), BOM (Bombay and Madras), ROI (rest of India), GLF (Gulf/GCC), WST (UK, US, Europe). BOM and ROI are foreign, with INR remittances converted to Kerala Currency (KC) via the bilateral clearing/FX market.
- Skills k: U (unskilled manual), S (semi-skilled, clerical, technical; SSLC/ITI), P (professional, degree).
- Origin z = 1..80 taluks; household cells h = 1..450 (division × settlement × community × class); W_zh fixed, Σ_z W_zh = 1.
- Every exogenous parameter is a dated lever θ(t) (step or piecewise-linear). Ratios normalised to t0 = 1961-12: X̃_t = X_t / X_1961.
- Stochastic counts: N ~ Poisson(λ) or Binomial(M, p). Plain run: N = λ or Mp. Ensemble: seeded PRNG per (run_id, month, module).

Monthly slot order:

| Slot | Engine | Role |
|---|---|---|
| 1 | Cohort demography kernel | Ages cohorts; supplies L^pop_h,k,t, μ_k,t |
| 2 | Migration stocks and flows (A) | Outflows O, returns R, deaths D, internal shifts; updates L^dom, urban pop |
| 3 | Production and domestic labour market | Clears w_z,k,t and employment given L^dom |
| 4 | Remittances, channels, FX clearing (B) | Gross remittances, formal/hawala split, CB FX inflow; credits Y^disp_h,t |
| 5 | Plan project gate and FX rationing | Observes F^CB_t, skill slack; rations projects and import licences |
| 6 | Ration system, consumption, asset markets | Spending of Y^disp; clears construction and P^land |
| 7 | Banking, fiscal, SFC close | Row and column sums = 0 |
| 8 | Urban system and political sentiment | Rural-urban flows, returnee unemployment, remittance inequality |

Order rule: migration before production clears; remittances before consumption and asset markets; FX before the Plan gate.

## 1. Emigrant stocks, networks, agents, world levers

- Stock: M_z,k,d,t = M_z,k,d,t−1 + O − R − D. Stored as 80 × 3 × 6 = 1,440 cells; cell shares ω_h|z,k,d,t by flow weighting.
- Deaths: D = μ^abr_k,d(t) · M_t−1, μ^abr = φ^mort_d · μ^age20-49_t; φ^mort_GLF ≈ 1.15 (unskilled construction), φ^mort_WST = 0.85.
- Baseline returns: R^base = δ_k,d(t) · M_t−1 (shocks in section 5).
- Desired outflow: O^des = L^elig_z,k,t · λ0_k,d(t) · (e^eff_d,t · w*_k,d(t) / w_z,k,t−1)^η_w · (1 + γ_net · M_z,k,d,t−1 / L^pop_z,t−1)^β_net · exp(−θ_f · C^fee_k,d,t / (12 · w_z,k,t−1)).
- Visa cap (lever V_k,d(t)): O = O^des · min(1, V_k,d / (Σ_z' O^des + ε)).
- Agent fee (months of domestic wage): C^fee_k,d,t = C̄_k,d(t) · (Σ_z O^des / (V_k,d + ε))^ψ_f, capped at C^max_k,d(t).
- Fee flow F^ag = O · C^fee, paid from (a) deposits, (b) gold or land sales, or (c) migration loan L^mig_h,t (liability of h; asset of banking or informal finance). Share τ^for_d(t) leaks abroad as kafeel visa payments (FX outflow); (1 − τ^for) is Trade and Services income.

| Parameter | Symbol | Range | Basis |
|---|---|---|---|
| Wage-ratio elasticity | η_w | 1.2–1.8 | Gravity / Harris-Todaro |
| Network elasticity | β_net | 0.55–0.85 (γ_net = 25) | Malappuram, Pathanamthitta, Kasaragod clustering |
| Fee sensitivity | θ_f | 0.40–0.70 | Credit rationing, lowest class quintiles |
| Return hazard δ_k,d (monthly) | GLF 0.012–0.018 (stay 4.5–7 yr); WST 0.002–0.004; BOM/ROI 0.006–0.010 | GCC temporary vs Western settlement |
| Agent fee C̄ (months of local wage) | GLF 8–18 (rising 1978–91); BOM/ROI 0.5–1.5; WST 4–10 | Nair (1986); Prakash (1998) |
| Visa leakage τ^for | GLF 0.35–0.55; others 0.05–0.15 | Kafeel trading share |
| World: CEY, MLS visas V_k,CEY, V_k,MLS | Collapse −70% to −90% vs 1950s by 1962–68; negative net flow (repatriation pulses) | Ceylon Citizenship Acts; 1964 Sirima-Shastri Pact; Malayanisation and Singapore permits |
| World: GLF visas V_k,GLF, wage w*_GLF | V ×4 (1974–78), ×2.5 (1979–83); flat/dip 1986–88; w*_GLF 3.5–5.5× Kerala wage | 1973 and 1979 oil shocks; Gulf construction |

## 2. Selection, home labour market, human capital

- Cell selection (logit within z, k): s_h|z,k,d,t = L^elig_h,k,t · exp(α^comm_c(h),d + α^cls_q(h),d + α^edu_k,d + α^gen_g(h),d + γ^cell · ln(1 + M_h,d,t−1)) / Σ_h' in z.
- Community (qualitative): Muslims over-represented in GLF (Malabar, Kasaragod, South Canara coast; ~45–50% of early Gulf flows); Syrian and Latin Christians in WST and BOM; Ezhavas and Nairs balanced; SC/ST under-represented (α^cls penalty).
- Class: inverted U. Lowest class lacks collateral for C^fee; highest selects into WST professional work; lower-middle and middle dominate GLF and BOM.
- Gender: GLF 95–99% male in 1970–91 (Nair 1986: 99.7% in 1985 returnee sample); BOM/ROI and WST 25–45% female.
- Home labour: L^dom_z,k,t = L^pop_z,k,t · LFPR_z,k,t − Σ_d M_z,k,d,t + I^in_z,k,t; LFPR_h,k,t = LFPR_h,k,1961 · (1 + Rem_h,t−1 / (Y^dom_h,t−1 + ε))^(−ε_LFPR), ε_LFPR ∈ [0.05, 0.12].
- Wages (slot 3): u_z,k,t = 1 − E_z,k,t / L^dom_z,k,t; w_z,k,t / w_z,k,t−1 = (P^CPI_t / P^CPI_t−1)^π_w · (u*_k / (u_z,k,t + ε))^φ_w,k · (1 + κ_res · Rem_z,t−1 / W^bill_z,t−1).
- Construction φ_w,U, φ_w,S high (0.03–0.06 per month). Agriculture gets the same unskilled wage floor without an output price rise: margins squeezed, switching (paddy to tree crops, rubber, coconut) or fallowing.
- Brain drain: emigration of P reduces skill slack S^slack_P,t, tightening the Plan skill constraint.
- Brain gain: E^enroll_h,k,t = E^base · (1 + ξ_k · p^mig_h,k,t−1 · [e^eff_t w*_k,t / w_k,t − 1]_+), ξ_S ∈ [0.25, 0.45], ξ_P ∈ [0.15, 0.35]. Graduation lag 24–48 months.

## 3. Remittances, channels, FX, spending

- Per emigrant, monthly: r*_k,d,t = ρ_k,d(t) · w*_k,d(t) · (w̃_k,d,t / w̃_k,d,1961)^0 · (1 − ν_stay · τ̄^dur_k,d,t). Total: R*_d,t = Σ_z,k M_z,k,d,t · r*_k,d,t.

| Destination, skill | ρ (share sent) | ν_stay (decay /yr) | Anchor |
|---|---|---|---|
| GLF unskilled/semi | 0.55–0.70 | 0.01–0.02 | Temporary single earner; DES 1987: Rs 10,455/yr per migrant |
| GLF professional | 0.35–0.50 | 0.03–0.05 | Dependants accompany |
| BOM/ROI | 0.25–0.40 | 0.02–0.04 | Lower wage gap, higher living cost |
| WST | 0.10–0.25 | 0.06–0.10 | Permanent settlement, reunification |
| CEY/MLS | 0.20–0.35 | 0.04–0.07 | Declining legacy diaspora |

- Premium: π^fx_d,t = (e^par − e^off) / e^off. Formal share: σ^form_d,t = 1 / (1 + exp(−β0(t) + β_π (π^fx − τ^haw_d) − β_NRE (i^NRE_t − i*_t))). β_π ∈ [12, 20] (a 20% premium shifts ~60–75% into hawala, pre-1991); τ^haw_d ≈ 0.02–0.04; β0(t) rises with rural branch density (lever).
- Effective rate: e^eff = σ^form · e^off + (1 − σ^form) · e^par.
- Ledger (RoW | CB | Commercial banks | Hawala pool | Household):
  - Formal σ^form R*: −R^form (FX) | +R^form (FX res), −e^off R^form (HPM) | +e^off R^form (res), −e^off R^form (dep) | 0 | +e^off R^form (dep/income). Sums to 0.
  - NRE θ^NRE σ^form R*: −R^NRE (FX) | +R^NRE (FX res), −e^off R^NRE (HPM) | +e^off R^NRE (res), −e^off R^NRE (NRE liability) | 0 | 0. Does not sum to 0 as extracted (scout note 6).
  - Hawala (1 − σ^form) R*: −R^haw (FX) | 0 (bypasses reserves) | −e^par R^haw (broker deposit) | +R^haw (offshore FX), −e^par R^haw (KC) | +e^par R^haw (household deposit and cash). Last entries' column split unclear.
  - Gold: +M^gold (FX) | 0 | 0 | −M^gold (offshore FX) | +P^gold Q^gold (KC), −P^gold Q^gold (KC), +P^gold Q^gold (gold). Split unclear.
- Hawala creates no domestic money: the broker pays household h from existing KC balances and keeps offshore FX, draining the Plan's official pool.
- Incidence: Rem_h,t mapped via ω. Lumpy spending: ΔSpend_h,j,t = m_j,q(h) · Rem_h,t, Σ_j m_j = 1.

| Use | Share m_j | SFC destination |
|---|---|---|
| Debt repayment | 0.10–0.25 (front-loaded, yrs 1–2) | Reduces L^mig (not GDP) |
| Residential construction, renovation | 0.20–0.35 | Construction (drives w_z,U, w_z,S) |
| Land | 0.10–0.20 | Asset transfer (raises P^land, not GDP) |
| Gold, jewellery | 0.05–0.12 | Fabrication; smuggled or official gold |
| Education, health | 0.05–0.10 | Services; raises E^enroll |
| Consumption | 0.25–0.40 | Domestic sectors, consumer imports |
| Savings (bank, NRE deposits) | residual ~0.05–0.15 | Commercial bank deposits |

## 4. Internal migration, seasonal labour, in-migrants

- Gravity (lagged): T_i→j,k,t = L^dom_i,k,t−1 · λ^int_k · exp(β_w ln[w_j(1−u_j) / w_i(1−u_i)] − β_p ln(P^hous_j / P^hous_i) − β_dist ln d_ij + β_urb 1[j ∈ Urb]) / Σ_l=1..80 (same term).
- Rural to urban: T^RU_z,k,t moves population when urban expected wage exceeds rural wage net of housing cost; feeds slot 8.
- Seasonal: deterministic harmonic Θ^seas_z,m (m = 1..12) shifts labour between surplus taluks (Palakkad, Kuttanad, South Canara) at Virippu, Mundakan and dry-season construction, without changing residence.
- In-migrants: I^in_z,U,t = I^in_z,U,t−1 (1 − δ^in) + λ^in(t) · BorderWeight_z · max(0, w_z,U,t−1 / (e^eff_ROI,t · w^ext_U(t)) − θ^gap)^η_in. θ^gap ∈ [1.35, 1.50]; η_in ∈ [1.4, 2.0]; λ^in gated by a work-permit lever.
- In-migrants remit ρ^in ∈ [0.40, 0.55] of Kerala wages to ROI/TN (outward BoP transfer).

## 5. Return migration, shocks, reintegration, land

- Shock returns: R = min(M_t−1, [δ_k,d(t) + δ^shock_d,t] · M_t−1); δ^shock zero except in lever shocks.
- Benchmarks: 1964–68 Ceylon, Burma, Malaya repatriations, δ^shock pulses over 36–60 months. 1990–91 Gulf War: δ^shock_GLF ≈ 0.12–0.18 in Aug–Nov 1990; ~1.5–1.7 lakh Indians evacuated from Kuwait, 50–60% Keralite: ~80,000–100,000 returnees in Kerala, ~1.1–1.35 lakh in the 1.35× kingdom.
- Reintegration: γ^self ∈ [0.25, 0.40] start self-employment, funded by repatriated savings S^ret (discounted by (1 − λ^loss), λ^loss ∈ [0.3, 0.6] in war or expulsion). Others seek wage work at reservation wage 1.25 · w_z,k,t, decaying 5% per month of unemployment. Mass return spikes educated and semi-skilled unemployment (slot 8).
- Land: supply Ā_z fixed (or + ΔA^res_z): ln P^land_z,t = ln P^land_z,t−1 + κ_L · (Σ_h∈z m_land,h Rem_h,t + I^dom,land_z,t − S^land_z,t−1) / (P^land_z,t−1 · Ā^mkt_z) + κ_exp · Δln P^land_z,t−1 − κ_rev · ln(P^land_z,t−1 / P̄^fund_z,t−1).
- Cycle: Gulf boom raises Rem; momentum buying (κ_exp ∈ [0.20, 0.40]) and collateral expansion. Stall or reversal (1986, 1990): turnover freezes, collateral falls, construction unemployment spikes.

## 6. Calibration, Kerala 1961–91, under 2–3× uncertainty

Territory scale ×1.35. DES surveys undercount whole households and hawala; macro BOP and NRI-deposit estimates run high (Gulati and Mody 1983; Kannan and Hari 2002; Prakash 1998).

| Year | Real emigrant stock (low–high) | Scaled ×1.35 | Remittances % NSDP | Sources |
|---|---|---|---|---|
| 1961 | 0.5–0.8 lakh (mostly CEY, MLS, BOM) | 0.7–1.1 lakh | 0.3–0.6% | Census 1961 |
| 1972–73 | 0.8–1.2 lakh | 1.1–1.6 lakh | 0.5–0.8% | Kannan and Hari: 0.57% |
| 1979–80 | 1.87 lakh (DES 1980) to 3.5 lakh (macro) | 2.5–4.7 lakh | 6.9–11.0% | DES 1980; Kannan and Hari 6.88%, 9.11% |
| 1987 | 3.01 lakh (DES 1987) to 6.5 lakh (macro) | 4.1–8.8 lakh | 11.8–20.0% | DES 1987; Kannan and Hari 11.77% |
| 1991–92 | 6.41 lakh (DES 1992–93) to 10.5 lakh (back-cast from KMS 13.6 lakh, 1998) | 8.7–14.2 lakh | 16.8–22.0% | DES 1992–93; Kannan and Hari 16.80%; Prakash 1998 |

Method (bounded envelope, no point estimate):
1. Anchor formal remittances σ^form R* to macro BOP and NRE series (Kannan and Hari: 0.6% of NSDP 1972, 9.1% 1980, 11.8% 1987, 16.8% 1991–92); absorb DES divergence in hawala share (1 − σ^form) and household undercount.
2. Cross-check: (a) rural construction wage inflation 1975–85; (b) cement, brick, housing growth; (c) NRE share of deposits (~15–35% late 1980s); (d) consumption vs NSDP growth (consumption outpaces production by 10–18%).
3. Central track: DES micro-stocks +25%, interpolated with Kannan–Hari flows. Low: DES-strict. High: Gulati and Prakash macro. Low and High are lever bundles for ensemble sweeps.

## 7. Failure modes, guards, stability

- Dutch disease: FX inflows appreciate the real rate, raising non-tradable prices P^NT and squeezing coir, cashew, spices, textiles, Plan import substitutes. Guard: sterilisation (accumulate F^CB; sterilisation bonds, reserve requirements); Plan FX to capital goods.
- Construction boom and bust: lending against P^land plus oil-boom overallocation leaves NPLs after 1986 or 1990. Guard: loan-to-value cap; non-negative construction depreciation.
- SFC double counting: GDP = Σ_s=1..13 VA_s,t (no remittances); GNDI = GDP + net factor income + net private transfers. Remittances enter only the secondary income account and Y^disp. Land purchases are asset swaps (zero GDP; brokerage in services VA). NRE deposits enter Y^disp only on withdrawal and conversion to KC.
- Stability: O ≤ φ̄_max · L^elig with φ̄_max = 0.025 per month, and L^dom > 0. Land: 0 ≤ κ_exp < 1 − κ_rev (e.g. κ_exp ≤ 0.35, κ_rev ∈ [0.02, 0.06]). Wages: π_w ∈ [0.4, 0.7], monthly nominal jumps capped at ±5%. Monthly: |ΔF^CB + ΔF^haw − (CAB + KAB)| < 10^−6; Σ_sectors Net Lending = 0.

## 8. Output indicators (no names)

Monthly, aggregated annually as indices (1961 = 100) or shares: MIG_STOCK_TOT and MIG_STOCK_BY_DEST[d] (% of population); MIG_NET_FLOW_RATE (per 1,000 working-age, by k); MIG_GULF_SHARE; MIG_CELL_GINI; REM_PCT_GDP and REM_PCT_GNDI; REM_FORMAL_SHARE (σ^form); REM_FX_COVER_MO (months of imports covered by formal-remittance reserves); REM_NRE_DEP_SHARE; LAB_REAL_WAGE_IDX[k]; LAB_INMIG_SHARE; LAB_BRAIN_NET_IDX (induced graduations ÷ professional emigration); ASSET_LAND_PRICE_IDX; MACRO_RER_IDX (Dutch disease monitor); MACRO_CONS_GDP_GAP; SHOCK_RET_UNEMP_DELTA (peak pp rise in returnee-taluk unemployment after δ^shock).

## Scout notes

1. Gulf War: δ_GLF 0.12–0.18 per month over four months returns ~40–55% of the whole GLF stock (~3.5–7.8 lakh on 8.7–14.2 lakh), far above the 1.1–1.35 lakh Kuwait-only target. Check scope.
2. Spending shares: midpoints of the six named uses sum to ~1.09 (~1.19 with savings); Σ m_j = 1 needs an explicit constraint.
3. r* term (w̃ / w̃_1961)^0 is identically 1.
4. κ_exp given as [0.20, 0.40] in section 5 but ≤ 0.35 in stability.
5. φ̄_max = 0.025 per month is ~26% a year of eligible workers, so the cap rarely binds.
6. NRE ledger row does not sum to zero as extracted; hawala and gold rows do not map to five columns.
7. Unverified real facts: Nair 1986 (99.7% male); DES 1987 (Rs 10,455); Kannan and Hari series; 1.5–1.7 lakh Kuwait evacuees, 50–60% Keralite; Muslims 45–50% of early Gulf flows; NRE 15–35%; consumption gap 10–18%. The 1964 Sirima-Shastri Pact concerned Indian estate Tamils in Ceylon, not Malayali flows; Ceylon citizenship acts date from 1948–49. No dated Malaya or Singapore restriction beyond "1962–68".
8. Unanswered: internal-migration β's and λ^int; seasonal values; selection α's (qualitative only); κ_L, κ_res, u*, δ^in, λ^in, γ_cell; φ^mort for CEY, MLS, BOM, ROI; w* outside GLF; rupee anchors for CEY, MLS, BOM, ROI; Gulf build-up series. Oil-boom timing: 1973 shock vs 1974–78 step.
