# Neon answer, round 11: financial deepening (2026-11-23)

Source: Gemini Neon, https://share.gemini.google/Dm94Exk9Ahnx (prompt A in `PROMPTS-ROUND11.md`; Neon was also given
`GROWTH-CHECK-NEON.md`). Full text: `raw/neon-round11.txt`. Condensed by Claude, with the equations and parameters copied as given. Claude's
notes and the build plan are at the end.

## 1. The household money portfolio

**Assets.** A = {N notes, G gold, C chitty and informal, D bank deposits, P postal and small savings}, with wealth V = N + G + C + D + P, by
cell or in total.

**Shares: a softmax with partial adjustment.**
- Target share: s*_a = exp(u_a) / Σ_k exp(u_k); actual share: s_a,t = s_a,t-1 + λ_p (s*_a − s_a,t-1).
- λ_p is 0.02-0.06 a month (≤ 0.08 for stability).
- Notes are the numéraire (u_N ≡ 0), and u_a,0 = ln(s_a,0 / s_N,0), so the 1961-12 shares are reproduced exactly.

**Attractiveness of each asset against notes.**
- u_D = α_D0 + β_r,D (r_d − π^e) + β_b ln((B + b0)/(B0 + b0)) + β_τ (τ − τ0) + β_rem (R/Yd − ρ_R0) + β_lit (Lit − Lit0)
- u_P = α_P0 + β_r,P (r_p − π^e) + β_b,P ln(branch-post term) + β_τ,P (τ_sov − τ_sov0)
- u_C = α_C0 + β_r,C (r_c − π^e) − γ_b,C ln((B + b0)/(B0 + b0))
- u_G = α_G0 + β_π,G (π^e − π^e_0) − β_τ,G (τ − τ0)

**Variables.**
- π^e is trend inflation: adaptive, π^e = 0.85 π^e_−1 + 0.15 π. It is not the month's rate, so the 1966 spike does not move real rates.
- The real-rate term is clipped to [−0.15, +0.20].
- B is branch density, in offices per 100,000 people. Neon: Kerala about 2.5-3.5 in 1961 against about 1.1 for all India, rising to about
  7-9 by 1975. b0 is about 1.0.

**Trust, a state variable.**
- τ_t = τ_t-1 + κ_ins DI (τ̄ − τ_t-1) + κ_calm (τ̄_base − τ_t-1) − κ_fail Fail_t
- DI is the insured share of deposits; Fail is the share of deposits in failed banks.
- τ0 is about 0.45-0.55, after the Travancore National and Quilon Bank collapse of 1938 and Palai Central Bank in 1960. τ̄ is 0.90.

**Ledger entries.**
- **Notes → deposits.** Bank reserves rise one for one, so lending capacity rises. Base money is unchanged.
- **Gold → deposits.** Gold buying is a quasi-import leak, so less hoarding saves foreign exchange.
- **Chitty → deposits.** Only the chitty money held as cash or informal loans adds bank liquidity. The part the foremen already keep in banks
  is a transfer (as in the code now). This needs the informal sector's cash ratio θ_c, about 0.15-0.25.
- **Small savings.** They are a liability of the government and fund the budget outside the SLR.

| Parameter | Range | Grounding (as Neon cited it) |
|---|---|---|
| β_r,D | 4-8 (logit); ∂s_D/∂r about 0.8-1.6 per 100 bp at s_D about 0.25 | Cole and Park 1983; Fry 1988, 1995 (Korea 1965: time deposits 15% to 30% nominal; real time deposits doubled in 12 months; M2/GDP about 12% in 1965 to about 32% in 1970) |
| β_b | 0.45-0.85 | Burgess and Pande 2005; Athukorala and Sen 2002, 2004 |
| β_τ | 0.8-1.5 | after Palai, deposits fell more than 10% in 6 months; recovery took 3-4 years |
| β_rem | 1.5-3.0 | remittances settled through formal drafts |
| β_lit | 0.5-1.0 | secondary for Kerala |
| Speed and ceiling | Δ(D/GDP) about 1.5-2.5 points a year (India, Malaysia), up to 4-5 (Korea 1965-69); s_D at most 0.65-0.75; notes floor about 0.12-0.18 | currency/M2 was about 15-20% in 1970s Taiwan and Malaysia, about 25-30% in India |

**Failure modes.**
- **The negative-spread squeeze** (Korea 1965-68: deposits at 30%, general loans 26%, export loans 6%). The bank margin turns negative and
  equity erodes unless the RBK pays on reserves or subsidises the spread.
- **A run.** A failure while DI is 0 sends τ down, deposits go back to notes and gold, and solvent banks are squeezed too.

## 2. The saving rate

**Consensus: real rates move the portfolio more than the saving rate.**
- Fry (1980, 1988) found a strong effect, driven by Korea.
- Giovannini (1983, 1985) finds about zero without Korea 1965-66.
- Ogaki, Ostry and Reinhart (1996): the intertemporal elasticity is about 0.1 near subsistence.
- Loayza, Schmidt-Hebbel and Servén (2000) find the effect insignificant.
- Athukorala and Sen (India) find a semi-elasticity of about 0.15-0.20.

**Equation.**
- s*_y,h = s_y,h,0 + η_r φ(y_h) clip(r_d − π^e − (r_d0 − π^e_0), −0.10, 0.15) + η_b ln((B + b0)/(B0 + b0)) + η_g (g^e − g0)
- Partial adjustment: λ_s is about 0.04 a month.
- φ is a logistic subsistence gate: poor cells cannot save more.

**Parameters.**
- η_r: central 0.12, sweep [0, 0.25], never above 0.20 without the credit channel.
- η_b: 0.01-0.025.

**Failure.** The paradox of thrift: with a high η_r and no credit transmission, demand falls.

## 3. Credit-constrained investment

**Constrained share of each sector's investment, ω^cc_i.**
- 0.65-0.85: small manufacturing, coir and cashew processing, fisheries, trade, household housing.
- 0.35-0.55: smallholders, transport and services.
- 0.10-0.25: corporate plantations and large modern manufacturing.

**Realised investment.**
- I_i = (1 − ω^cc_i) I^des_i + ω^cc_i min(I^des_i, (IF_i + ΔL^inv,avail_i + ΔL^inf_i) / P^I)
- I^des comes from the Kaleckian function, with the real rate taken on trend inflation and clipped.
- All the money terms are nominal, divided by P^I.

**Bank caps.**
- L^max,liq = (1 − CRR − SLR − ρ^exc) D + Refin + OwnFunds
- L^max,cap = E_b / CAR, with CAR about 0.06-0.08
- L^max = min of the two.

**Term credit.**
- Working capital has the first claim.
- ΔL^inv,avail = max(0, ψ_term (L^max − L^wc − L^term_−1 (1 − δ_L))), with δ_L about 1/60 a month.
- ψ_term is 0.25-0.50, about 0.10-0.20 in 1961. Refinance and guarantees raise it.

**Lending rate.**
- r_l = r_bank + m0 + m1 (L/L^max)^γ, with γ 4-8 and m1 0.04-0.08.
- Under a rate ceiling, quantity rationing takes over.

**Calibration, neutral in 1961.**
- Excess liquidity ρ^exc0 is about 0.25-0.30 (after Palai), and ψ_term0 about 0.10-0.15.
- An access factor α^acc = clip(α0 + α_b ln((B + b0)/(B0 + b0)), α0, 1).
- Internal funds and ψ_term0 are calibrated so the constrained segment is just at its cap in 1961 (ratio 0.98-1.00), with I/Q 0.086 and
  L/GDP 0.040.

**Failure modes.**
- ω^cc too high for corporate and FDI sectors.
- An idle-liquidity trap: deposits rise while desired investment is weak, or power is short (ρ_ind < 0.75).

## 4. Directed credit and development banks

**A. Priority-sector lending.**
- A share φ^pri (0-0.40) of bank credit goes to named sectors (weights w^pri_i) at r_l − s^pri.
- A credit guarantee covers g^cov (0-0.75) of losses. It cuts the bank's expected loss to (1 − g^cov) npl and raises ψ_term for those
  sectors. Payouts are spending of the government (or the RBK).

**B. A development bank** (for example an Industrial Development Bank of Kerala).
- Funding: budget equity E^db, SLR-eligible development bonds B^db bought by banks, and RBK refinance up to a cap (base money, so
  inflationary if overused).
- L^db,max = min(lev_db E^db, E^db + B^db + Refin^db).
- Loans of 7-12 years at r^db to named sectors.

**Allocation quality.** q^alloc = 1 − θ_mis max(0, φ^dir − φ̄_safe)² − θ_sub max(0, r_l − r^dir) + θ_exp ExportTest, in [0.55, 1.05].
- φ̄_safe is 0.20-0.25.
- θ_mis is 1.5-2.5. At φ^dir 0.55, efficiency is 15-22% lower.
- θ_exp is 0.08-0.12 when credit is tied to export receipts (Korea, Taiwan).
- Sources as Neon cited them: Cho and Kim 1995; Joshi and Little 1994; Jomo 1990; World Bank 1993; Amsden 1989.

**Endogenous NPLs.** npl = npl0 + α_u max(0, 0.80 − u) + α_dir max(0, φ^dir − φ̄_safe) + α_guar g^cov + α_speed max(0, g_L − 0.25).
- The baseline is 1.5-2.5% a year, rising to 8-15% under stress.
- Historical cases, as Neon gave them: Indian SFC and priority arrears of 15-30% by the late 1970s; Korea's HCI restructuring in 1980-82;
  Bank Bumiputra in the early 1980s.
- Uninsured write-offs cut bank equity, which tightens the CAR cap. Insured losses become government spending.

## 5. Investment that builds capacity

**Capacity accumulation.**
- K_i = (1 − δ_i) K_i,−1 + [q^alloc I^priv+dir_i,t−ℓ + q^fdi I^fdi_i,t−ℓ + q^plan I^plan,comp_i] / ICOR_i0 + TFP^pure_i K_i,−1
- A small utilisation accelerator only for labour-intensive services: χ_i 0.005-0.015 a month (0 for manufacturing and the supply-led sectors).

**Gestation lags ℓ.**
- 3-6 months: trade and light agro-processing.
- 9-18 months: modern manufacturing.
- 18-36 months: plantations and power.
- Plan completions arrive through the gate.

**ICOR.**
- 2-3: agriculture, agro-processing, light manufacturing, services.
- 3.5-4.5: modern manufacturing.
- 5-7: heavy industry and infrastructure.

**No double count.** Drop the investment-share term from the productivity kernel, keeping only pure TFP: literacy, infrastructure and yield
trends.

**Neutral cutover.**
- TFP^cal_i = g^base_i0 − (I_i0 / ICOR_i0 / K_i0 − δ_i).
- Seed the gestation pipeline at I_i0.
- On the 1961 path, capacity then grows at the base rate, and only investment above 1961 adds to it.

## 6. Plan finance and financial repression

**The Plan borrowing requirement.** PBR = ΔB^mkt + ΔP + ΔAdv^rbk + ΔF^gov.
- **Market loans.** A share μ^mkt sold to banks at r_g. Banks hold at least SLR·D. If r_g is below market, there is no voluntary demand:
  more issue needs a higher SLR, a higher r_g, or RBK monetisation.
- **Crowding out.** When the liquidity cap binds, each rupee of SLR comes rupee for rupee out of private term credit.
- **The repression tax.** RepTax = max(0, r_mkt − r_g) SLR·D, logged. Banks pass it on as wider private spreads, repressed deposit rates
  or lower equity. Neon cites India's SLR rising from 25% to 38.5% (Joshi and Little 1994; Fry 1995).
- **Small savings** fund the Plan without the SLR or money creation. If r_p > r_d, they compete with bank deposits.
- **RBK advances** are the residual. They add to base money and to inflation when capacity binds, which erodes the real deposit rate and
  reverses formalisation.

## 7. The monthly order and the levers

**Order.**
1. Levers, π^e, branch density B, trust τ.
2. Capacity from lagged completions and pure TFP; the power, FX and port limits.
3. Production, incomes, saving rates.
4. The portfolio, with the notes, reserves and informal books cleared.
5. Plan finance: small savings, market bonds, RBK advances.
6. Credit: the caps and the development-bank limit; working capital first, then priority and development-bank credit, then other term
   credit; the lending rate.
7. Realised investment, NPLs and guarantees, the ledger close.

| Lever | 1961 | Range 1962-79 | When plausible (Neon) |
|---|---|---|---|
| Branch growth; unbanked rule | about 4% a year; 1:1 | 4-18% a year; up to 1:4 | from 1963-65; the 1:4 rule India 1969-77 |
| Deposit-rate floor and ceiling | 3.5% / 4.5% | 3.5-10%; Korea 15-25%; for Kerala on the peg with 4-8% inflation, 6-11% nominal is the realistic top | 1962 on |
| Deposit insurance cover | 0 | 0-0.75 (small accounts, Rs 1,500-5,000) | 1962 (India's DIC, January 1962, after Palai) |
| CRR | 0.03 | 0.03-0.08 (0.12 in spikes) | 1962 on |
| SLR | 0.20 | 0.20-0.38 | 1962 on |
| Priority share | 0 | 0-0.40 | 1966-70 (India 33.3% by 1974; Malaysia 1975) |
| Development-bank equity and refinance | 0 | equity 0.2-0.8% of GDP a year; refinance 0-3% of GDP | 1963-65 (IDBI 1964; MIDF 1960; Bank Bumiputra 1965; KDB 1954) |
| Guarantee cover | 0 | 0-0.75 | 1962 on (India's small-industry scheme from July 1960; Malaysia CGC 1972) |
| Small-savings rate | 0.040 | 0.04-0.10 | 1962 on |
| Plan market-loan share | 0.25 | 0.20-0.65 | 1962 on |

## 8. Expected results, 1962-72, and red flags

| Metric | India and Ceylon social banking | Malaysia and Taiwan balanced | Korea 1965 push | Lag |
|---|---|---|---|---|
| Deposits/GDP (from 14%) | 22-27% | 26-34% | 30-38% | 1-2 years for rates and DI; 4-8 years for branches |
| Credit/GDP (from 4%) | 11-16% | 16-22% | 22-30% | 2-4 years |
| I/Q (from 8.6%) | 11.5-14% | 13.5-17% | 16-21% | 2-5 years |
| Extra growth over passive banking | +0.3 to +0.8 points a year | +0.8 to +1.5 | +1.2 to +2.2 (bottlenecks cleared) | 3-6 years |

On v2: about +0.5 to +1.2 points a year (5.7-6.5%; 6.5-7.2% with more power), not 10%+.

**Red flags: the model overstates the effect if any of these appear.**
- Deposits/GDP rise more than 3.5 points a year without a real deposit rate above 10%.
- The saving rate rises more than 3 points from rates alone.
- Growth jumps in years 1-2 of branch expansion.
- Heavy directed credit or a high SLR has no cost.
- Banking lifts industrial output more than 1.5 points a year while ρ_ind is about 0.70.

## Claude's notes

1. **Facts spot-checked from memory:**
   - Palai Central Bank was liquidated in August 1960.
   - India's Deposit Insurance Corporation started in January 1962.
   - Korea's September 1965 rate reform: time deposits about 15% to 30%.
   - India's Credit Guarantee Scheme for small industry began in July 1960.
   - IDBI was founded in 1964.

   The branch density for 1961 Kerala and the M2/GDP path go to Hydrogen round 11 (`HYDROGEN-ROUND11.md`); use those where they differ.
2. **Canon questions.** Every policy lever's default is history with no policy, because the user says the kingdom had none.
   - India's 1962 deposit insurance is India's; the kingdom's RBK would need its own.
   - The 1960 Palai failure, if it happened in the kingdom, is a real (◇) event for the user to confirm, as are any bank failures in 1960-61.
   - Each lever (DI, branch licensing, deposit rate, priority share, a development bank) is the user's choice at a halt.
3. **What is new against v3.**
   - The portfolio replaces `_notes`' fixed share and the informal core's transfer-only formalisation.
   - Credit-constrained investment replaces the finance cap that never binds.
   - Capacity from investment (section 5) is the largest change. It touches `market_trade` (V3-29 accelerator), `prod_core`
     (`prod.cap_pull` 1, the kernel's investment share) and the urban core's TFP hook, which is being built now.
4. **Keep.**
   - The Kaleckian desired investment, with the real rate on trend inflation. This also fixes the 1966 investment surge riding on the
     devaluation spike (GROWTH-CHECK-NEON section 2).
   - The bank's margin and the repression tax on the ledger.
   - The red flags become tests.
5. **Neon's expected bands are guides, not targets** (memory: comparators are guides).

## Build plan (proposed; Claude)

The six bug fixes in `GROWTH-CHECK-NEON.md` come first: the five from Neon's growth check, and the lending-rate carry-over found in section 4.
They go in after the urban build lands.

| Stage | Content | Depends on |
|---|---|---|
| F1 | Portfolio (N, G, C, D, P), trust with DI and failures, branch density as a lever path, small savings as a government liability, gold as an import leak | the bug fixes |
| F2 | Saving-rate response with the subsistence gate (η_r 0.12, sweep 0-0.25) | F1 |
| F3 | Credit-constrained investment: ω^cc by sector, term credit ψ_term with refinance, excess liquidity ρ^exc, the binding spread, a neutral 1961 calibration | F1 |
| F4 | Capacity from investment by sector, with gestation lags and ICORs; the kernel's investment term dropped (pure TFP); a neutral cutover | F3; the urban core's TFP hook |
| F5 | Directed credit: priority share, development bank, guarantees, allocation quality with an export test, endogenous NPLs on bank equity | F3, F4 |
| F6 | Plan finance: market-loan share against the SLR, crowding out, the repression tax, RBK advances to base money; a provident fund (payroll levy invested in government bonds; MALAYSIA-POLICIES.md) | F1, F3 |

Each stage follows BRIEF section 14:
- a design note;
- an on-lever, default 1, with an off path that is bit-identical;
- a neutral cutover;
- logged V3 assumptions;
- tests, including the red flags.

Then a run of the scenario table against the bands in section 8.
