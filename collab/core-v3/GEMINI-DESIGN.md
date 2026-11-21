# Gemini design input for Core v3 (condensed by Claude, 2026-11-22)

Source: Gemini's reply to the combined research prompt (user, 2026-11-22: "you can kind of partially trust it"). Its display
equations were lost in the paste; equations marked **[R]** are Claude's reconstruction from the surrounding text. Ask the lead if one
looks wrong. Gemini wrote for the **existing** engines (households, politics, finance, trade). In the trial, the same logic goes into
the v3 cores (households_core, politics_core, finance_ledger_core, market_trade_core, world_boundary). **Check every legacy state path,
assumption id and value it names (e.g. perm_weight 0.3, habit 0.5, finance.hh.own_draw 0.50, cash_share 0.6079) against the code
before relying on it.** All grades are Gemini's (A sourced, B derived, C calibration guess).

Gemini's build order: **Part 4 (external) → 1 (households) → 3 (credit) → 2 (opinion) → 5 (stochastic)**. Shared kits:
`price_basket` (one function for the 450-cell effective price index and subsistence floor, used by Parts 1, 2, 4), `smooth` (EMA,
12-month ring buffer, seasonal index), `stochastic` (keyed SeedSequence per channel, Cholesky AR(1)).

## Part 1. Households: buffer-stock consumption (450 cells i = division x settlement x community x class)
- Seasonal index S_{i,m} from the trailing 12 months of cell income, mean 1.
- Expected income **[R]**: Y^e_t = (1-theta_y)·Y^e_{t-1}·(1+pi^e_t) + theta_y·(Y^d_t / S_{i,m(t)}), with pi^e = trailing 12-month CPI
  growth / 12; Y^e excludes remittances R.
- Floor F_{i,t} = N·f_s·P^floor (f_s rural Rs 8.11 at 1952 prices, town +6%, city +12%).
- Spending **[R]**: C = F + alpha1_k·max(0, Y^e - F) + alpha2_k·(V_{t-1} - lambda_k·12·Y^e) + (1 - s_rem)·R, plus an Onam pulse
  phi_fest·max(0, V - 0.5·lambda·12·Y^e) in the festival month. Liquidity constraint **[R]**: C ≤ Y^d + R + psi_draw·V_{t-1}
  (psi_draw 0.50). V_t = V_{t-1} + Y^d + R - C.
- LES split of C - F over the six goods; deprived share = lognormal CDF at the floor (as now).
- Levers: alpha1 owner 0.86, tenant 0.94, labourer 0.97, worker 0.93, middle 0.84, business 0.76 (C); alpha2 (monthly) labourer and
  tenant 0.08, worker 0.06, owner and middle 0.04, business 0.03 (C); lambda (years of income) labourer 0.10, tenant 0.15, worker
  0.22, owner 0.35, middle 0.45, business 0.65 (B); theta_y 0.25; remit_save 0.25; onam_pulse 0.12.
- Stability: v_{t+1} ≈ (1-alpha2)/(1+g_m)·v_t + const; monotone for 0 < alpha2 < 1. Steady-state financial saving about 3% at 8%
  nominal growth, 5% at 15%.
- Initialise: V from the 1961-12 deposit memo + currency share; Y^e = de-seasonalised 1961-12 income; one calibration offset so
  1962-01 consumption equals the legacy LES within 0.5%.
- Tests: cutover within ±1%; 15% nominal growth for 10 years keeps gross household saving in 6-14% of GDP; a 2x harvest month raises
  consumption by < 25% of the spike; HH-1, HH-2, I-1..I-3 to 1e-9.
- Watch: the subsistence trap (V hits 0: informal credit must step in); loan-created firm deposits must not inflate household V.

## Part 2. Living standards into opinion
- P^eff_i: Laspeyres index over the six goods at the cell's trailing 12-month budget shares; rice at the blended price
  **[R]** q_rat·P_ration + (1-q_rat)·P_open; non-rice goods × (1 + sales tax).
- SoL_i = C_i / (N^ae_i · P^eff_i) (adult-equivalent weights 0.6 / 1.0 / 0.8). dSoL = ln(SoL_t / mean SoL_{t-12..t-1}).
- Map cells to seats by the seat's division and settlement mix.
- Loss aversion **[R]**: L = kappa_loss·max(0, -dSoL), Gain = kappa_gain·max(0, dSoL). Price grievance **[R]**
  += gamma_p·max(0, dln P^eff - pi_tol); wage grievance += gamma_w·max(0, -dln(C/N^ae)). These **replace** (do not add to) the macro
  CPI and food-premium terms for those two issues.
- Approval **[R]**: G = G^base + G^sol; G^base persistence rho_m = 0.75^(1/12) = 0.9763; G^sol_t = delta·G^sol_{t-1} - L + Gain, with
  delta = 0.5^(1/halflife). Cap the monthly change so a permanent 10% SoL drop peaks at -10 to -14 points.
- Levers: kappa_loss 1.20, kappa_gain 0.45, halflife 4 months, gamma_p 1.80, gamma_w 1.50, pi_tol 0.005 (all C).
- Initialise G^sol = 0; reconstruct 1961 SoL so 1962-01 dSoL ≈ 0. A change of government resets G^sol.
- Tests: ration +Rs 4 a maund in 1962-03 → labourer and worker approval -3 to -5 points in 2 months, business < 1 point; tripling the
  ration price crosses the hartal threshold (0.25) in 2 months; steady 3% CPI gives no grievance drift; sales tax 0.05 → 0.08 moves
  urban and middle approval.
- Watch: lean-season dips read as crises (use Part 1's smoothed C; optionally year-on-year for rural rice cells).

## Part 3. Credit created by demand
- Candidate causes of the 35% shortfall (verify, don't assume): money's separate deposit base (~Rs 4,500 lakh against ledger deposits
  ~Rs 8,200 lakh); the company leverage cap 1.0 with under-scaled 1959 equity; working-capital demand 3.4% of output, with small
  enterprises dropped; treasury paper deducted twice (money's ceiling and finance's paper market). The unified design rules out
  causes 1, 3 and 4.
- Demand **[R]**: L^d = sum over named companies (internal funds first, then up to leverage_cap × equity) + wc_share × bin sector
  output + project finance from the investment register + formal household credit.
- Supply per bank b (18 tier-A + a small-bank bin, summing to the ledger): L^CAR = E_b / cap_req; **[R]** L^LIQ = D_b·(1 - CRR - SLR)
  - max(0, B_b - SLR·D_b); L^max = min(L^CAR, L^LIQ)·(1 - phi_panic·panic).
- Target L* = min(L^d, sum L^max); **[R]** L_t = L_{t-1} + psi_L·(L* - L_{t-1}); each new loan creates an equal deposit; banks share
  new loans by headroom. Rate **[R]** r_L = bank rate + base_spread + tight_spread·max(0, L/sum L^max - 0.85).
- Kuris and informal loans stay intra-household (net zero).
- Levers: CRR 0.05 (A: the RBI Act section 42 range), SLR 0.20 (A: the Banking Companies Act 1949 s.24; raised to 0.25 in Sept 1964),
  cap_req 0.10, wc_share 0.045, rate_elast 0.40, speed 0.25, base_spread 0.025, tight_spread 0.04 (C).
- Initialise: deposits from the ledger; wc_share scaled once so 1961-12 demand = 1961-12 loans.
- Tests: credit within ±5% of trend and credit-deposit ratio in 0.50-0.70 over 1962-66; doubled government borrowing crowds out;
  sum of bank deposits and loans = ledger totals; an NPL shock to one bank shrinks it while others take up the headroom.

## Part 4. External accounts
- Imports by nine non-rice goods (sugar, other food, cloth, kerosene, fuel inputs, raw cashew, machinery, intermediates, other
  consumer). Landed price P^M = P^world·E·(1 + tariff). Armington **[R]**: M^dem_g = mu_g·D_g·(P^M_g / P^D_g)^(-sigma_g); under the
  peg **[R]** M_g = min(M^dem_g, l_g·Mbar_g) with Mbar the trailing 12-month volume; rationed demand spills into domestic demand.
- Pass-through by group, phased in at 0.30 a month: fuel and kerosene import share 0.90 × phi 0.70; capital goods and intermediates
  0.50 × 0.65; cloth and manufactures 0.25 × 0.50; open-market rice 0.30 × 0.60; services 0.03. Rationed rice: zero (Parliament moves
  it; the subsidy absorbs the cost). Target: a 30% devaluation raises CPI 7-11% over 12 months.
- BoP **[R]**: dR = X - M + remittances + aid and credits - debt service - net services; every term is a ledger post.
- RBK rule (peg): cover < 4 months → bank rate +100 bp a quarter (to +300) and consumer licences -10% (to -40%); cover < 2.5 → a
  devaluation **halt** for the user (never automatic in canon). Float (regime 1, a policy lever): **[R]** dln E = clamp(-gamma·BoP/M,
  ±0.03 a month).
- Levers: regime 0; sigma food and fuel 0.8, cloth and consumer 2.0, machinery 1.2; passthrough speed 0.30; float_gamma 0.15;
  float cap 0.03.
- Initialise mu_g so 1961-12 imports by good match the imports engine; E = par.
- Tests: a 30% devaluation in 1962-06 → 12-month CPI +6-12%, fuel and machinery +18-22%, rationed rice fixed; BoP = change in reserves
  to 1e-9; a 40% export cut tightens at cover < 4 and halts before zero.
- Watch: the ration subsidy jumps on devaluation (realistic; it must show in the budget); explicit India and RoW cross-rates.
- Facts cited (Claude checked from memory, not sourced): India 6 June 1966 Rs 4.76 → 7.50 per USD; Ceylon 21 Nov 1967 Rs 4.76 → 5.95;
  Ceylon ration rice 25 → 70 cents a measure, July 1953, and the August hartal; Kerala Congress 36 of 133 seats in 1965. Gemini's
  "21+ dead" in 1953 is uncertain (often given as about 9-10); India CPI +10.8% (1966), +13.9% (1967) unverified.

## Part 5. Stochastic economy
- mode 0 (canon): recorded weather and world prices exactly; internal hazards (projects, bank and kuri failure) still draw from the
  canon seed. mode 1 (ensemble): the climate epoch block bootstrap for the monsoon; world prices for rubber, pepper, tea, cashew and
  coconut oil **[R]** ln P^sim = ln P^rec + u_t - sigma_u²/2, u_t = rho·u_{t-1} + e_t, e ~ N(0, Sigma = D R D), |u| ≤ 3 sigma_u.
- Levers: rho rubber 0.90, pepper 0.88, tea 0.85, cashew 0.85, coconut oil 0.88; sigma 0.065, 0.075, 0.045, 0.055, 0.060; pairwise
  correlation 0.30 (coconut oil-rubber 0.45, tea 0.15) (C: fit on the world price CSV when there is time).
- Each channel its own SeedSequence([seed, tag, year, month]).
- Target p90-p10 spreads at 1/5/10 years: real GDP 1.5-3 / 4.5-8 / 7-13%; CPI 2-4 / 3-6 / 4-7.5 points; reserve cover 1-2.5 / 2.5-5 /
  3.5-7 months; poverty 1.5-3 / 3-5.5 / 4-7.5 points; approval 3-6 / 6-12 / 8-15 points.
- Tests: canon mode bit-for-bit deterministic; 30 seeds inside the bands; mean of 100 seeds within ±2% of recorded prices; toggling
  one channel shifts no politics draw.
- Watch: weather noise only in climate (no second draw in agriculture); autonomous ensembles resolve halts by rule.

## Conflicts Gemini flagged
1. Loan-created deposits must stay with firms until paid as wages (else a credit boom inflates household V and consumption).
2. Smoothing vs crisis sensitivity: keep labourer lambda low (0.10) and feed P^eff straight into the price grievance.
3. Rationed imports: spill into domestic demand; any unspent residual is explicit forced saving (I-1 holds).
4. During transition the January plan is a reference only; the ledger and accounts own realised totals.

## Gemini's original equations (from its shared page, 2026-11-22): these OVERRIDE the [R] reconstructions above
Part 1:
- Ỹ = Y^d / S_{i,m(t)};  Y^e_t = (1-θ_y)·Ỹ^e_{t-1}·(1+π^e_t) + θ_y·Ỹ_t
- C^raw = F + α1_k·max(0, Y^e - F) + α2_k·(V_{t-1} - λ_k·12·Y^e) + (1 - s_rem)·R
- C = clip(C^raw, lower = min(F, Y^d + ψ_draw·V_{t-1}), upper = Y^d + ψ_draw·V_{t-1})   (a lower bound too, not only a cap)
- deprived = Φ( [ln(f_s·P^floor) - (ln(C/N) - σ̃_k²/2)] / σ̃_k )
- v_t = (1-α2)/(1+g_m)·v_{t-1} + [(1-α1)/12 + α2·λ]/(1+g_m);  s* ≈ (1-α1)·g_m/(g_m+α2) + 12·g_m·λ·α2/(g_m+α2)
Part 2:
- P^rice_i = q_rat·P^issue + (1-q_rat)·P^open_{d(i)}
- SoL = (C/N^ae)/P^eff;  ΔSoL = ln(SoL_t / mean_{τ=1..12} SoL_{t-τ})
- L = max(0, -ΔSoL);  G+ = max(0, ΔSoL)
- h_prices = γ_p·max(0, Δln P^eff - π_tol);  h_wages = γ_w·max(0, -Δln(C/N^ae))
- G^sol_t = δ_sol·G^sol_{t-1} - κ_loss·L_t + κ_gain·G+_t;  G^eff = clip(G^base + G^sol, 0.05, 0.95)
Part 3:
- L^d = L^d_named + ω_wc·Y^bin·(r_L/r_L0)^(-ε_L) + L^d_bin_capex + L^d_hh_formal   (demand falls with the lending rate)
- L^CAR_b = E_{b,t-1}/CAR_min · (1 - φ_npl·NPL_{b,t-1})
- L^LIQ_b = max(0, (1 - CRR - SLR)·D_{b,t-1} - max(0, B_{b,t-1} - SLR·D_{b,t-1}) + Refin_b)   (RBK refinance adds headroom)
- L_t = L_{t-1} + ψ_L·(L* - L_{t-1});  credit_fill = L/L^d
- r_L = r_rbk + s0 + s_tight·max(0, L^d/Σ_b L^max - 0.85) + s_npl·mean NPL   (tightness on demand over supply)
- Stability: CRR + SLR > 0 and CAR_min > 0
Part 4:
- M^dem_g = μ_g0·D_g·(P^M_g/P^D_g)^(-σ_g);  M_g = min(M^dem_g, ℓ_g·M̄_g)
- Δln P_g = θ^imp_g·φ_g·Δln(P^world_g·E·(1+τ_g)) + (1 - θ^imp_g)·Δln P^dom_cost_g
- ΔR^FX = ΣX_g - ΣM_g - M^rice + Remit + Aid_Credits + FDI - Ext_Debt_Service - Services_Foreign
- Float: Δln E = clip(-γ_fx·ΔR^FX,unmanaged/M̄ + γ_cov·(C^target - C^cov), -ē_m, +ē_m)
Part 5:
- u_t = ρ_g·u_{t-1} + ε_t, ε ~ N(0, Σ);  P^sim = P^rec·exp(u - σ²_u/2)
