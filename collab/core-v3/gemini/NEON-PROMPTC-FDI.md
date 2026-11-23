# Neon answer, Prompt C: FDI response (2026-11-23)

Source: Gemini Neon, https://share.gemini.google/8Zk6gwAjDmtZ (Prompt C, "FDI and policy architecture"). Full text: `raw/neon-promptC-fdi.txt`.
Condensed by Claude: equations and parameters copied as given; prose and repetition dropped. Checks are at the end.

## 1. Sectoral FDI architecture (monthly SFC)

Two stages: a conditional-logit location choice over J = 7 sites (K = Kerala, plus 6 rivals: Malaysia, Singapore, Taiwan, Korea, Ceylon, India),
then a commitment, disbursement and gestation pipeline. i = 1..13 sectors.

**A. Site attractiveness**

V_{i,j,t} = -β_{w,i} ln(RULC_{i,j,t}) - β_{τ,i} τ^eff_{i,j,t} + β_{e,i} EXP_{i,j,t} + β_{z,i} FTZ^eff_{i,j,t} - β_{eq,i} EQ_{i,j,t} + β_{fx,i} ln(REER_{j,t}) + β_{inf,i} ln(INF_{j,t}) - β_{L,i} MIL_{j,t} + β_{P,i} POL_{j,t} + β_{A,i} ln(1 + K^f_{i,j,t-1} / K̄_i)

Determinants:

- **RULC:** RULC_{i,j,t} = W_{i,j,t} (1 + s^emp_{j,t}) / (e_{j,t} q_{i,j,t}). W = nominal monthly wage; s^emp = employer payroll tax/provident fund rate; e = local currency per USD; q = sectoral labour productivity. β_w is high for export sectors (electronics, garments, rubber products), low for resource and domestic-market sectors.
- **Effective tax:** τ^eff = τ^stat (1 - θ^hol (1 - (1+ρ_m)^(-h)) / (1 - (1+ρ_m)^(-H))). H = 120 months. θ^hol in [0,1] is the eligibility share; h is the holiday length (24-60 months under Malaysia's 1958 PIO; up to 96-120 months under the 1968 IIA extensions).
- **Export incentive:** EXP = subsidy equivalent as a fraction of export value (duty drawback + double tax deduction + subsidised export credit), capped at [0, 0.25].
- **FTZ effectiveness:** FTZ^eff_{i,K,t} = FTZ_{i,K,t} Q^adm_t (0.35 + 0.65 U^curb_t). Q^adm in [0,1] is customs/single-window quality; U^curb in [0,1] is the zone labour regime (0 = full strike rights, as at Kandla and the Kerala baseline; 1 = strike ban, as in Malaysia 1967/71 and Singapore 1968). Without curbs or streamlined customs, Cochin gives about 35% of the zone premium (Kandla 1965 pattern).
- **Equity and licensing:** EQ in [0,1]. 0 = 100% foreign equity allowed (Penang, Kaohsiung, Masan, Katunayake export sectors); 0.5 = ICA-style licensing friction; 1.0 = strict minority foreign equity caps (FERA 40%).
- **Exchange rate:** REER_{j,t}, real rate (higher = more depreciated). Domestic inflation above rival inflation appreciates Kerala's REER. A devaluation (e.g. matching India's June 1966 36.5%) raises V.
- **Infrastructure:** INF_{K,t} = min(PWR_{K,t}, PORT_{K,t}); PORT_{K,t} = 1 / (1 + exp(κ_p (u^port_t - 0.85))). INF in (0,1]. PWR = grid reliability (1 - outage rate).
- **Militancy with hysteresis:** S = monthly mandays lost per 1,000 formal workers.
  MIL_t = λ_up S_t + (1 - λ_up) MIL_{t-1} if S_t > MIL_{t-1};
  MIL_t = λ_dn S_t + (1 - λ_dn) MIL_{t-1} if S_t <= MIL_{t-1}.
  λ_up ≈ 0.25/month (reputation lost in about 4 months); λ_dn ≈ 0.025/month (half-life about 28 months).
  With FTZ union curbs: MIL^FTZ = 0.3 MIL + 0.7 MIL^zone (general and port strikes still spill into the zone).
- **Political stability:** POL in [0,1]. Falls sharply on uncompensated nationalisation; slow recovery.
- **Agglomeration:** ln(1 + K^f_{i,j,t-1} / K̄_i). Penang's "Eight Samurai" cluster (1972-75) as the model case.

**B. Allocation, gate and lags**

- **Pool and share:** P^reg_{i,t} = exogenous monthly real USD pool for export-oriented South and East Asian FDI (very small 1962-66; surges after 1968 and 1971-75).
  s_{i,K,t} = Γ_{i,K,t} exp(V_{i,K,t}) / Σ_{j=1}^{7} exp(V_{i,j,t}).
- **Investability gate:**
  Γ_{i,K,t} = [1 / (1 + exp(-15 (POL_{K,t} - 0.35)))] · [1 / (1 + exp(-15 (INF_{K,t} - 0.30)))] · (1 - 1_FX_ban).
  Below the POL/INF thresholds, no tax holiday induces greenfield FDI.
- **Commitments:** C^f_{i,t} = s_{i,K,t} P^reg_{i,t} e_{K,t} (Kerala currency).
- **Approval to disbursement:** FDI^new_{i,t} = γ_{d,i} B^f_{i,t-1}; B^f_{i,t} = (1 - γ_{d,i} - χ_{i,t}) B^f_{i,t-1} + C^f_{i,t}.
  γ_{d,i} in [0.04, 0.14]/month (mean lag 9-18 months; 6-9 for garments and electronics in ready FTZ sheds; 18-30 for chemicals and engineering). χ = cancellation rate (spikes when MIL jumps or POL drops mid-construction).
- **Gestation:** WIP^f disbursed; converts to productive capital at γ_{g,i} in [0.08, 0.20]/month (5-12 months to full production).
  K^f_{i,t} = (1 - δ_i) K^f_{i,t-1} + γ_{g,i} WIP^f_{i,t-1} - DIVEST_{i,t}.

**C. SFC identities**

- Foreign share: ω_{i,t} = K^f / (K^d + K^f). Foreign-owned firms kept distinct in the TFM and BSM.
- Current account (primary income): debit Π^f_t = REM^f_t + RE^f_t (remitted dividends and retained earnings).
- Financial account: FDI^tot_t = Σ_i (FDI^new_{i,t} + RE^f_{i,t} - DIVEST_{i,t}).
- Cash BoP: retained earnings cancel out; ΔR_t moves by FDI^new_t - DIVEST_t - REM^f_t + Trade_t.
- Foreign equity liabilities: E^f_t = E^f_{t-1} + FDI^new_t + RE^f_t - DIVEST_t + CG^f_t (CG^f is not defined in the prompt).

## 2. Parameters and 1961 calibration

| Parameter | Meaning | Empirical range | Kerala calibration | Literature (as cited) |
|---|---|---|---|---|
| β_w,i | RULC elasticity | 0.5-1.8 (export mfg); 0.1-0.4 (domestic) | 1.2 (electronics, garments); 0.3 (agro, heavy) | Wheeler and Mody 1992; Coughlin et al. 1991; Blonigen 2005 |
| β_τ,i | Tax semi-elasticity (per 1 pp of τ^eff) | 1.5-4.5 (OECD mean ~3.3); 1.0-2.5 (developing) | 2.0 (export FTZ); 1.0 (non-FTZ) | de Mooij and Ederveen 2003, 2008; Klemm and Van Parys 2012 |
| β_A,i | Agglomeration | 0.4-1.2 (global); 0.5-0.9 (developing) | 0.7 (electronics); 0.4 (general mfg) | Wheeler and Mody 1992; Head, Ries and Swenson 1995; Rasiah 1995 |
| β_inf,i | Infrastructure | 0.5-1.5 | 1.0 (ports, power) | Wheeler and Mody 1992; Loree and Guisinger 1995 |
| β_fx,i | REER (depreciation) | 0.3-0.8 | 0.5 | Froot and Stein 1991; Blonigen 1997, 2005 |
| β_L,i | Militancy penalty (per SD of strike days) | -0.3 to -1.2 | -0.8 (export mfg); -0.4 (other) | Singh and Jun 1995; Kuruvilla 1996; Hilber and Voicu 2009 |
| β_eq,i | Equity/ICA penalty | -0.4 to -1.2 (full cap vs 100%) | -0.9 (export electronics); -0.4 (domestic) | Jomo 1990; Rasiah 1995 (Malaysia 1975 ICA dip) |
| β_z,i | FTZ full-package shift | +0.6 to +1.4 | +1.1 (if Q^adm = U^curb = 1) | Warr 1989; Aggarwal 2006 |

Signs: see Checks (1).

**1961 baseline (FDI near zero)**

- No FTZ: FTZ_{i,K,1961} = 0; EXP_{i,K,1961} = 0.02.
- High statutory tax and equity friction: τ^eff ≈ 0.50; EQ = 0.75.
- Militancy stock MIL_{K,1961} at the 1957-61 Kerala average (about 3-4 times Malaysian or Taiwanese strike intensity).
- Zero manufacturing agglomeration: K^f_{i,K,1961} = 0 (existing foreign capital is only in the British plantations).
- REER overvalued by about 20-30% against Taiwan and Korea after their 1960-64 reforms.
- Result: s_{i,K,1961} < 0.002; manufacturing FDI about 0 (below 0.05% of GDP).

## 3. Profit remittance, reinvestment and spillovers

**A. Profits**

- Gross foreign profit: Π^gross_{i,t} = ω_{i,t} Π_{i,t} (optional productivity markup). After tax: Π^f = (1 - τ^eff) Π^gross.
- Reinvestment share, in [0, 0.85]:
  r^f_{i,t} = clip(r_0 + ψ_1 (V_{i,K,t} - V̄_{i,C,t}) + ψ_2 ΔlnY_{i,t} - ψ_3 (1 - POL_{K,t}) - ψ_4 CAPCTRL_t, 0, 0.85).
  Penang and Singapore 1973-85: reinvested earnings were 35-55% of total FDI.
- RE^f = r^f Π^f (into WIP, 3-6 month expansion lag). REM^f = (1 - r^f) Π^f (remitted in FX).
- Transfer pricing: when τ^eff_{i,K,t} > τ^home, 10-20% of nominal FTZ electronics profit may leak via inflated import prices (Warr 1989).

**B. Spillovers to domestic firms**

Rules built in (Aitken and Harrison 1999; Javorcik 2004; Borensztein, De Gregorio and Lee 1998): horizontal spillovers within a sector are near zero or negative; positive spillovers run through backward vertical linkages and need absorptive capacity.

ΔA^d_{i,t} / A^d_{i,t-1} = g^base_i + φ_back HC_t LINK^back_{i,t} ln(A^f_{i,t-1} / A^d_{i,t-1}) + φ_horiz ω_{i,t-1}.

- LINK^back_{i,t} = Σ_k a_{i,k,t} ω_{k,t} (a = domestic input-output coefficient from domestic sector i to foreign-present sector k). Pure enclave (a ≈ 0): spillover is zero.
- HC_t in [0.4, 1.0]: absorptive capacity, increasing in secondary and technical schooling. Kerala's 1961 literacy is given as "60%+" against about 28% all-India (see Checks (4)).
- φ_back in [0.001, 0.004]/month (about 1-4% a year TFP gain in supplier sectors at 25-30% linkage; Javorcik 2004). φ_horiz in [-0.0005, +0.0002]/month.

## 4. Failure modes

**(a) Enclaves with few local links.**
- Warr (1989) local raw-material content: Penang 1972-78 under 5%; Katunayake 1978-85 about 5-10%; Kaohsiung 2% (1967) to about 28% (1979); Masan about 33% by 1979 (duty-free deemed exports; upgraded local machine shops).
- λ^dom_{i,t} = λ^dom_{i,t-1} + η_λ (λ*_{i,t} - λ^dom_{i,t-1}).
- λ*_{i,t} = λ̄_i (A^d_sup,t / A^f_{i,t})^θ_1 (1 - TAR_DTA,t)^θ_2 (1 + θ_3 SUPP_PROG_t).
- TAR_DTA = tariff and customs friction between the domestic tariff area and the FTZ. Kandla-style rules (no duty drawback for domestic suppliers) hold λ* at 5-10%: exports surge but domestic value added stays at 20-25%.

**(b) Footloose plants leaving when wages rise.**
- δ_i about 0.012-0.015/month (about 15%/year hollowing). Switching band μ_i: 15-25% (garments), 25-35% (semiconductors).
- DIVEST_{i,t} = 0 if RULC_{i,K,t} <= (1 + μ_i) min_{j in C} RULC_{i,j,t}; otherwise
  DIVEST_{i,t} = κ_exit,i (RULC_{i,K,t} / ((1 + μ_i) min_j RULC_{i,j,t}) - 1) K^f_{i,t-1}.
- Before divestment, r^f → 0 and C^f → 0. Upgrading (Singapore 1979-85, Penang 1980s) slows hollowing.

**(c) Tax competition.**
- τ^eff_{i,j,t} = τ^eff_{i,j,t-1} - φ_comp max(0, τ^eff_{i,j,t-1} - τ^eff_{i,K,t-12}), with φ_comp in [0.03, 0.08]/month; 12-24 month legislative lag.
- Rivals match a 10-year Kerala holiday within 2 years. P^reg is largely inelastic to tax, so Kerala's share gain decays to zero while revenue from infra-marginal firms falls permanently: a holiday becomes a pure transfer.

## 5. Two additional policy modules

**Item 1: buy-out of British plantation estates (1961-62 sterling estates: Kannan Devan/James Finlay, Harrisons and Crosfield, Malayalam Plantations).**

- Cost: negotiated buy-outs cost 6-10 times annual net profit (1.5-3.0% of 1962 GDP, depending on acreage). Malaysia 1981 (Guthrie via PNB) and India 1976 (Tata-Finlay) are the cases given.
- Unilateral low-compensation expropriation (Sri Lanka 1975 Land Reform Amendment, about £15-20/acre in deferred sterling instalments): fiscal bill cut 60-80%; POL shock -0.35 to -0.50 for 5-10 years; manufacturing FDI effectively killed.
- Financing:
  - A. FX reserves: ΔR_t = -V_est. Risky under the INR peg.
  - B. Deferred sterling bonds, 10-15 years at 5-7%: B^f_gov to RoW; debt service replaces dividend remittances.
  - C. Local-currency bonds or forced rupee retention: POL -0.15 to -0.25.
- Remittances saved: pre-buy-out, estates remitted about 10-15% of gross export revenue (60-75% of after-tax profit). Under B at 6% and 8x earnings: net FX negative in years 1-7; permanently positive from year 8-10 (if export output holds).
- Management and productivity:
  - Politicised state corporation (Sri Lanka 1975 model): wage bill +15-25%; deferred replanting; yields -15 to -30% over 5-10 years; net FX negative.
  - Commercialised trust or retained management contract (Malaysia PNB and Sime Darby model): 3-5% transition dip over 18 months, back to baseline if replanting capex is ring-fenced and managers kept on 5-year contracts.
  - A_plant,t is modelled by governance regime.

**Item 2: compulsory provident fund in government bonds (Malaysia EPF and Singapore CPF as models).**

- Rates in the cited models: EPF 1951 5%+5%, to 6%/7% by 1975 and 9%/11% by 1980. CPF 1955 5%+5%, to 15%+15% by 1974 and 20%+20% by 1981; employer rate cut from 25% to 10% in 1985-86.
- Coverage: formal wage employment is 25-35% of the labour force (above all-India, below Singapore).
- Inflow: PF^in_t = (s^ee_t + s^er_t) W^form_t N^form_t. Withdrawals PF^out about 10-15% of inflows for the first 15 years. Net investable surplus 1.5-3.5% of GDP a year at a combined 10-15% rate.
- Saving effect: ΔS^vol_t = -φ_crowd (s^ee_t W^form_t N^form_t). φ_crowd in [0.25, 0.45] (Husain 1995; Faruqee and Husain 1998; Asher 1994). So 55-75% of employee contributions are net new national saving.
- Cost-push: s^er above 10-12% before productivity rises erodes FTZ competitiveness; s^er enters RULC directly.
- Plan finance: the fund must hold 70-90% of its portfolio in long-term Kerala Government Plan Bonds at a regulated real rate of about 1-3%.
  ΔB^PF_t = θ_gov (PF^in_t - PF^out_t + i^PF_t B^PF_{t-1}).
  It replaces Central Bank monetisation and foreign borrowing in the SFC matrix. Finances 40-70% of Plan infrastructure (power, Cochin port, roads), feeding INF and FDI.

## 6. Levers table (dated)

| Lever | Model variable | Range | Plausible timing (independent Kerala) | Historical parallel |
|---|---|---|---|---|
| Tax holiday | h_{i,K,t} (months) | 0-120 (2-5 yr standard; 8-10 yr pioneer) | 1962-65 (Pioneer Act); 1968-72 (IIA-style export extension) | Malaysia PIO 1958; IIA 1968 |
| Export incentive | EXP_{i,K,t} | 0-0.20 | 1965-70 (as ISI limits bite on BoP) | Taiwan 1960; Korea 1964; Malaysia 1968 |
| Cochin FTZ and single window | FTZ × Q^adm | 0 (none) to 1.0 | 1966-72 (announce to open: 3-4 yr build) | Kandla 1965; Kaohsiung 1966; Masan 1970; Bayan Lepas 1972 |
| FTZ union curbs | U^curb_t | 0 to 1.0 | 1968-78 (hardest in Kerala; needs a right/centre coalition or a BoP-crisis pact) | Singapore 1968; Malaysia 1967/71; Ceylon 1978 |
| Equity and licensing | EQ_{i,K,t} | 0 (100% foreign in FTZ) to 1.0 (40% cap) | 1962-70 (high); 1970-78 (carve-out for 100% export firms) | Malaysia ICA 1975; FTZ carve-outs; India FERA 1973 |
| Exchange rate | e_{K,t} (devaluation) | 0% to +35-55% step | 1966 (follow India's 36.5%) or 1971-73 (break peg) | India 1966; Korea 1964; Sri Lanka 1977 |
| Plantation buy-out | BUYOUT_t | 0-100% of sterling estates | 1965-76 (nationalist pressure); commercial trust only under technocratic coalition | Sri Lanka 1975; India 1976; Malaysia 1981 |
| PF rate | s^ee + s^er | 10% (5+5) to 25% (12.5+12.5) | 1962-66 (start 10%, existing Indian EPF base); 15-20% in 1970s | Malaysia EPF 1951-80; Singapore CPF 1955-80 |

## 7. Expected outcomes and lags

Assumes an active reform package from about 1968-71 (ahead of the 1972-75 offshoring wave). Population base is 22.9 million at end-1961 (see Checks (2)).

| Scenario | Annual FDI / GDP | Manufactured exports (% of total) | FTZ and FDI jobs | Lag to visible take-off |
|---|---|---|---|---|
| 1. Status quo (no FTZ, high militancy, overvalued peg) | 0.0-0.15% | under 10% (stagnant coir, cashew) | under 5,000 | none |
| 2. Kandla-style FTZ (no union curbs, red tape, high EQ) | 0.2-0.5% | 12-20% | 8,000-25,000 | 5-8 yr (slow trickle) |
| 3. Katunayake / garments (FTZ + curbs + devaluation, weak power and linkages) | 0.8-1.8% | 30-45% (local VA about 20-25%) | 50,000-120,000 | 3-5 yr after opening |
| 4. Penang / Kaohsiung (FTZ + union pact + power and port via PF bonds + 100% export equity + supplier links) | 2.0-4.0% (about 5% in wave years) | 50-70% (local VA 20% to 40% over 12 yr) | 120,000-280,000 (plus 1.3-1.8x indirect jobs) | commitments 2-3 yr; exports and jobs 4-6 yr; agglomeration and spillovers 8-12 yr |

## 8. Diagnostics (signs the model overstates)

1. Manufacturing FDI above 0.5% of GDP before 1967: P^reg or β_τ too high.
2. FDI above 1% of GDP with τ^eff at 0%, MIL at 1960s levels, or INF < 0.4: Γ too weak, or β_τ dominates β_L and β_inf. (Kandla had full breaks from 1965 and stayed nearly empty for a decade.)
3. FTZ net exports above 35-40% of gross FTZ exports within 5 years: enclave leakage under-modelled (Kaohsiung and Masan started at 15-25% net local VA).
4. Domestic manufacturing TFP above 1.5%/yr within 3 years of FDI arrival: φ_horiz over-parameterised or backward-linkage lag bypassed.
5. Low-compensation estate buy-out with no effect on manufacturing FDI for 5 years: POL penalty too small.
6. Remittances tiny in years 8-15 of an FDI wave: REM should reach 40-70% of gross new FDI by year 10; capital return or remittance propensity miscalibrated.
7. PF at 20% raising national saving 1-for-1 with no wage or export effect: φ_crowd and the employer payroll wedge in RULC omitted.

## Checks

1. **Sign convention (conflict).** The V equation subtracts β_L MIL and β_eq EQ, so those β should be positive. The parameter table gives β_L and β_eq as negative (-0.3 to -1.2; -0.8; -0.9). Read literally, militancy and equity caps would raise attractiveness. Decide on one convention before building.
2. **Population.** Per the coordinator's correction, the engine's population is 22.9 million at end-1961, matching the prompt's "about 23 million". No per-head scaling flagged.
3. **Export incentive cap.** The equation caps EXP at [0, 0.25]; the lever range is 0-0.20. Not a contradiction, but the lever ceiling is tighter.
4. **Literacy figure (external, unverified).** HC cites Kerala 1961 literacy at "60%+" against about 28% all-India. My recollection of the 1961 Census is that Kerala was around 47%; check before use.
5. **Lag ranges.** γ_d in [0.04, 0.14] gives mean lags of about 7-25 months, roughly consistent with the stated 6-30 month span. No inversion.
6. **Unverified external figures.** The Sri Lanka 1975 £15-20/acre price, the Malaysia 1967 IRA strike ban and the Singapore CPF rate path are cited without sources. Not checked.
7. **Ranges and calibrations.** Every 1961 calibration value (β_w, β_τ, β_A, β_inf, β_fx, β_L, β_eq, β_z, EQ, τ^eff, EXP) sits inside its stated range. No share above 1 and no range with its low end above its high end. The ω, r^f (clip [0, 0.85]) and λ bounds are internally consistent.
8. **Undefined term.** CG^f in the E^f identity is not defined.

## Claude's notes on the checks (2026-11-23)
- Sign convention for the build: the parameter table's negative betas are the effect sizes; the build uses V = ... + beta_L*MIL + beta_eq*EQ with beta < 0 (one sign, no double negative).
- Literacy "60%+": real 1961 Kerala was about 47%, but the alternate kingdom's adult literacy is 64.7% (world-state, Dec 1961), so the figure fits this world.
- EXP cap: the lever ceiling 0.20 is used; 0.25 is the hard bound in the equation.
- CG^f (foreign capital gains) is undefined: set to 0 at first, logged as an assumption.
- Sri Lanka 1975 estate price, Malaysia 1967 strike ban, Singapore CPF path: not checked; check only if a decision rests on them.
