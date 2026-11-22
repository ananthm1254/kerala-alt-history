# Neon answer, round 9 C: shocks and the world boundary (2026-11-22)

Source: Gemini Neon (deeper analysis), https://share.gemini.google/12cJO0epVoRK (prompt C in PROMPTS-ROUND9.md). Condensed by a Haiku scout from `raw/neon-round9-C.txt`, with equations and parameters copied as given. Chatter and the restated prompt are dropped. Scout notes are at the end.

## 0. Conventions, ledger invariants and monthly slot order
- Every parameter is a dated lever L_x[t], t >= 1 (t=0 is December 1961, the baseline). Every state effect is measured against the 1961 baseline B_{1961}.
- Indices: m in {PLAIN, ENSEMBLE}; s in {1..13} sectors; k in {1..80} taluks; c in {1..450} household cells (division x settlement x community x class).
- Territory factor kappa_pop[0] = 1.35 scales population-proportional benchmarks. Coastal and highland weights are normalised so that sum over k=1..80 of w_{h,k,t} = 1.
- Slot order within one monthly SFC tick t:
  - **Slot 0, World Boundary and Fate Resolution:** read dated paths (P^W_{s,t}, D^W_{s,t}, E_{j,t}, aid tranches), evaluate Tier 0-2 world-fate triggers, update external terms of trade.
  - **Slot 1, Hazard Realisation and Shock Registry:** draw (or take expected values of) hazards h in {1..16} using common latent factors (monsoon, credit stress, political tension); write all shock multipliers to a read-only Shock Registry R_t.
  - **Slot 2, Pre-Production Capital and Demography Write-Off:** apply physical capital destruction DeltaK (balance-sheet revaluation), immediate fatalities and displacement to the cohort demography kernel, and bank and chit balance-sheet impairments.
  - **Slot 3, Production, Rationing and Plan Gate (core SFC):** sectors produce with shock-adjusted capacity and labour; Plan gate rations FX, skills and finance; ration system allocates rice; famine module checks household calorie deficits.
  - **Slot 4, Bargaining and Institutional Settlement:** resolve active negotiations; settle insurance payouts, relief transfers, reconstruction disbursements and external aid through the Transaction Flow Matrix (TFM).
  - **Slot 5, End-of-Month Feedback and Accounting Check:** verify TFM row and column sums are zero; update political sentiment from realised shock severity and relief adequacy; log encyclopaedia indicators.

## 1. Unified hazard catalogue as one mechanism
All 16 hazards share one Non-Homogeneous Marked Compound Process with latent common factors Z_t = (Z^rain_t, Z^cred_t, Z^pol_t, Z^epi_t)^T.

**Arrival intensity** (log-linear in state drivers, relative to 1961):

    lambda_{h,t} = lambda_{h,0}[t] * sigma_{h,seas}[m(t)] * exp( sum_j beta_{h,j}[t] * xtilde_{j,t-1} + gamma_h[t] * Z^{(f(h))}_t )

- lambda_{h,0}[t] is the dated baseline monthly rate.
- sigma_{h,seas}[m] is the calendar-month seasonal multiplier, with (1/12) sum_{m=1..12} sigma_{h,seas}[m] = 1.
- xtilde_{j,t-1} = ln(x_{j,t-1}/x_{j,1961}) or (x_{j,t-1} - x_{j,1961}) is a lagged endogenous driver.
- Z^{(f(h))}_t ~ N(0,1) is the shared latent factor for hazard family f(h).

**Ensemble draw (m = ENSEMBLE):**
- Event count: N_{h,t} ~ Poisson(lambda_{h,t}), or Bernoulli(1 - e^{-lambda_{h,t}}) for mutually exclusive political events.
- Severity of each event i: S_{h,i,t} ~ F_h(theta_h[t]), where F_h is Lognormal, Generalised Pareto (GPD) or Beta.
- Duration: D_{h,i,t} = max(1, round(Geom(p_{h,D}[t]))), with decay kernel phi_h(tau) = e^{-eta_h tau} for tau = 0..D-1.
- Spatial allocation: select n_{h,t} impacted taluks by multinomial or weighted sampling without replacement, using weights w_{h,k,t} = v_{h,k,t} / sum_{k'=1..80} v_{h,k',t}.

**Plain run (m = PLAIN):** no stochastic draws. Latent factors fixed at Z_t = 0, except dated historical world-fate pulses (section 3). Effective shock load in taluk k is the certainty-equivalent expected flow (section 6.2):

    Ibar_{h,k,t} = lambda_{h,t} * E[S_h] * E[ sum_{tau=0..D-1} phi_h(tau) ] * w_{h,k,t} * psi^CE_h[t]

For discrete political or regime shocks (assassinations, defections), the plain run applies Ibar strictly as a continuous political stability or coalition-cohesion drag, not as a discrete leadership vacancy.

### 1.1 Hazard parameters (1961 baseline, scaled to 1.35x Kerala)
Ranges reflect calibration to 1924-1991 Kerala and South Canara records. All parameters are dated levers.

| Family | Hazard | Base rate lambda_{h,0} (/mo) | Drivers and elasticities beta_{h,j} | Severity F_h (unit) | Spatial weights w_{h,k,t} | Duration D (mo) | Plain-run treatment |
|---|---|---|---|---|---|---|---|
| Natural | Floods | 0.035 (Jun-Aug, sigma=3.2) | Rainfall anomaly (+1.8), forest cover loss (+0.6), dam-release ratio (+0.5) | GPD: xi=0.28, mu=0.05 (fraction of area or capital) | River-basin and Kuttanad/lowland index | 1-2 | Continuous flood drag on capital and paddy |
| Natural | Droughts | 0.014 (Jan-May, sigma=2.0) | SW/NE monsoon deficit (+2.2), groundwater depletion (+0.5) | Lognormal: mu_S=-2.1, sigma_S=0.55 (crop yield loss) | Palakkad gap, rain-shadow and upland taluks | 3-6 | Continuous moisture-deficit yield multiplier |
| Natural | Landslides | 0.025 (Jun-Sep, sigma=2.8) | 7-day rain intensity (+2.1), highland slope clearing (+0.9) | GPD: xi=0.35 (fatalities and road km) | Western Ghats highland taluks (Wayanad, Idukki, S. Canara ghats) | 1 | Expected road and plantation maintenance and mortality drag |
| Natural | Cyclones | 0.004 (Oct-Dec, sigma=2.5) | Sea-surface and basin index (+1.0), exogenous | GPD: xi=0.22 (wind and surge damage) | Coastal taluks (latitudinal weight) | 1 | Small expected coastal asset and fisheries drag |
| Natural | Coastal erosion | 0.12 (Jun-Aug, sigma=2.6) | Monsoon wave energy (+1.2), sea-wall coverage (-0.8) | Beta(1.5, 40) (fraction of coastal land and dwellings) | 28 coastal taluks (Alappuzha, Kollam, Kozhikode, Mangalore) | 1-3 | Chronic annual shoreline and housing depreciation |
| Epidemic | Infectious outbreak | 0.018 (post-flood lag +1) | Vaccination coverage (-2.5), sanitation (-1.2), crowd density (+0.7), flood indicator (+1.1) | Lognormal: mu_S=-6.5, sigma_S=0.9 (excess crude mortality) | Urban slums, coastal dense taluks, flood-hit taluks | 2-5 | Expected morbidity (labour loss) and age-weighted mortality |
| Industrial | Strikes | 0.25 (plant-level events aggregated) | Real wage gap (+1.6), union density (+0.9), inflation (+1.1), leftist vote share (+0.5) | Lognormal: mu_S=9.8, sigma_S=1.1 (mandays lost) | Industrial, plantation, coir and cashew taluks | 1-3 | Expected mandays-lost fraction delta^L_{s,k,t} |
| Industrial | Lockouts | 0.06 | Profit-margin squeeze (+1.8), credit tightness (+1.0), strike intensity (+0.7) | Lognormal: mu_S=10.2, sigma_S=1.0 (mandays lost) | Organised manufacturing and plantation taluks | 2-6 | Expected capacity idling delta^K_{s,k,t} |
| Industrial | Factory accidents | 0.04 | Capacity utilisation > 0.9 (+1.4), safety inspection spend (-1.1) | GPD: xi=0.30 (capital loss and casualties) | Port, chemical, tile, cashew and timber taluks | 1 | Expected industrial depreciation and injury flow |
| Social | Communal incidents | 0.012 | Community-cell inequality (+1.3), unemployment (+0.9), election proximity (+0.8) | GPD: xi=0.25 (curfew days and shop loss) | Multi-community urban and coastal or border taluks | 1-2 | Expected retail and transport disruption and sentiment shift |
| Social | Language agitation | 0.008 | Administrative language policy gap (+2.0), youth unemployment (+0.8) | Beta(2, 18) (local administration and transit halt) | Border taluks (South Canara/Kasaragod, Palakkad, southern border) | 1-4 | Continuous border-taluk compliance and tax-collection drag |
| Financial | Bank failures | 0.005 | Non-performing loan ratio (+3.5), liquidity ratio (-2.8), deposit-run contagion (+1.5) | GPD: xi=0.40 (fraction of regional bank deposits) | Taluks weighted by private and non-scheduled bank share | 3-12 | Expected credit-spread widening and deposit-insurance drain |
| Financial | Chit fund collapses | 0.020 | Informal credit share (+1.5), chitty regulation enforcement (-1.4), household distress (+1.2) | Lognormal: mu_S=-4.2, sigma_S=0.8 (fraction of informal savings) | Thrissur, Kottayam, Ernakulam, Mangalore, semi-urban taluks | 2-6 | Expected household informal-wealth write-off |
| Political | Scandals | 0.015 | Off-budget rent share (+1.5), press freedom (+0.8), tenure length (+0.4) | Beta(2, 8) (incumbent sentiment drop) | Capital taluk and national broadcast weight | 2-6 | Continuous incumbent popularity decay |
| Political | Assassinations | 0.0008 | Political polarisation (+2.0), insurgency or extremism index (+2.2) | Discrete (tier 1-3) | Targeted taluk and national shockwave | 1-3 | Continuous security-spend and instability risk premium |
| Political | Defections | 0.018 | Coalition seat margin (-2.5), patronage shortfall (+1.6) | Discrete (seats shifted) | Marginal constituency taluks | 1 | Continuous coalition-fragility drift toward early election |

## 2. Damage, recovery, insurance and famine

### 2.1 Capital stock destruction and lost output
Each physical shock h maps to sector-by-taluk destruction through a vulnerability matrix V_{h,s} in [0,1]:

    DeltaK^dest_{s,k,t} = K_{s,k,t-1} * (1 - exp( - sum_{h in H_phys} V_{h,s}[t] * I_{h,k,t} ))

- SFC rule: DeltaK^dest is not a transaction flow. It enters the Revaluation / Other Changes in Volume account. Real fixed assets fall by P^K_{s,t} * DeltaK^dest, and owning-sector net worth falls by the same amount. No money is created or destroyed.
- Lost output: Y_{s,k,t} = min( A_{s,t} K^eff_{s,k,t}, L^eff_{s,k,t} / a^L_{s,t} ), with K^eff_{s,k,t} = (K_{s,k,t-1} - DeltaK^dest_{s,k,t}) (1 - delta^K_{s,k,t}) and L^eff_{s,k,t} = L_{s,k,t} (1 - delta^L_{s,k,t}).
- delta^K captures temporary downtime (inundation, lockouts, power outages). delta^L captures mandays lost.

### 2.2 Deaths and displacement through demography
Excess mortality for cohort (a, g) in cell c and taluk k:

    mu_{a,g,c,k,t} = mu^base_{a,g,c,t} + sum_h omega^age_{h,a} * omega^cell_{h,c} * I^mort_{h,k,t} + mu^fam_{a,c,k,t}

Deaths remove individuals from cohort stock N. Household financial assets and land remain inside cell c through intra-cell inheritance (zero net financial leakage).

Displacement:

    Disp_{c,k,t} = N_{c,k,t} * min( 0.35, theta^disp_c * sum_h chi_h * I_{h,k,t} )

- Displaced households split into relief-camp stock R^camp_{c,k,t}, returning at rate rho_ret[t] in [0.15, 0.40] per month as housing rebuilds.
- Permanent urban and inter-taluk migrants are allocated by the gravity matrix M_{k->k',t} into the urban system.

### 2.3 Relief, reconstruction and aid as ledger flows
All relief, insurance, reconstruction and foreign aid clear through the double-entry TFM:

Neon's TFM table (columns Households 450 cells, Firms 13 sectors, Insurers/Banks, Kingdom Govt, Central Bank, Rest of World, Row sum). The raw text flattens the matrix, so entries are listed per flow in the order given, with the Row sum of 0 on every row:

| Flow | Entries as given (signs as given) |
|---|---|
| Cash and food relief | +TR^rel; -TR^rel; row sum 0 |
| Reconstruction capex | +G^rec; -G^rec; row sum 0 |
| Insurance payouts | +INS^St_H; +INS^St_F; -(INS^St_H + INS^St_F); row sum 0 |
| Deposit insurance payout | +DIC_t; -DIC_t; row sum 0 |
| Foreign aid grants | +AID^gr_t * E_t; -DeltaFX^aid_t; -AID^gr_t * E_t; +DeltaFX^aid_t; row sum 0 |
| Concessional loans | +DeltaL^ext_t * E_t; -DeltaFX^loan_t; -DeltaL^ext_t * E_t; +DeltaFX^loan_t; row sum 0 |

Column placement of each entry is not explicit in the raw text (see scout notes).

- Government deficits from relief and reconstruction are financed strictly by Treasury bill or bond issue to banks and households, or by Central Bank advances.
- External FX inflows enter Central Bank reserves (DeltaFX) and relax the Plan's FX project gate.

### 2.4 Insurance and historical precursor bodies
Coverage is a dated institutional lever kappa^ins_{h,s}[t] in [0,1].
- **Deposit insurance (DICGC analogue):** after the 1960 Palai Central Bank liquidation, the kingdom activates a deposit insurance lever at t >= 1 (1962), with a dated insured cap per depositor (baseline Rs 1,500 in 1962, rising stepwise). Bank failures write off uninsured deposits above the cap from household and firm net worth. Insured deposits transfer as a liability from the failed bank to the insurance fund, funded by quarterly bank premia.
- **Chit fund regulation:** the pre-1962 Travancore Chitties Act (1945) and Cochin Kuri statutes govern registered chits. A dated state-enterprise lever (KSFE analogue, 1969) and a unified Chitties Act lever (1975) reduce the chit collapse hazard lambda_{chit,t} through mandatory foreman security bonds (twice the chit value).
- **General and marine insurance:** private and state fire, marine and plantation insurers, nationalised or consolidated through a dated GIC-analogue lever (e.g. 1972), cover organised-sector physical capital (kappa^ins approx 0.15-0.45 for plantations, ports and factories; < 0.03 for smallholder housing).
- **Crop insurance:** near zero in 1962 (kappa^crop[1962] = 0). Activated only by dated policy levers matching historical pilots: 1972 individual-farm pilot; 1979 area-yield Pilot Crop Insurance Scheme; 1985 Comprehensive Crop Insurance Scheme linked to cooperative crop loans. Payouts trigger when taluk yield falls below 80% of the 5-year moving average.

### 2.5 Famine dynamics when rice is short
Kerala is structurally rice-deficit. Famine is an entitlement crisis (Sen), not merely a harvest shock. For household cell c in taluk k:

    Cal_{c,k,t} = q^own_{c,k,t} * eps_rice + q^rat_{c,k,t} * eps_rice + ( (Y^disp_{c,k,t} - P^rat_t * q^rat_{c,k,t}) / P^mkt_{rice,k,t} ) * eps_rice + q^sub_{c,k,t} * eps_tap

- q^rat is the statutory ration allocation, constrained by public buffer stocks and imports.
- P^mkt_{rice,k,t} clears the open market.
- q^sub is tapioca and root-crop substitution, capped by local tapioca supply and substitution elasticity sigma_sub in [0.35, 0.65].

Calorie deficit and excess mortality:

    d_{c,k,t} = max(0, 1 - Cal_{c,k,t} / Cal^min_c), Cal^min_c = 1,800 kcal/day (adult equivalent)
    D^cal_{c,k,t} = 0.6 D^cal_{c,k,t-1} + 0.4 d_{c,k,t}
    mu^fam_{a,c,k,t} = gamma^fam_a * max(0, D^cal_{c,k,t} - tau_fam)^2.2, with tau_fam = 0.25

- gamma^fam_a is highest for ages 0-4 and 65+.
- When D^cal > 0.20, political grievance surges and distress migration into urban taluks spikes.

## 3. The world boundary and "world fate"

### 3.1 Dated paths with shock overlays
    ln P^W_{s,t} = ln P^{W,path}_{s,t} + u^P_{s,t},  u^P_{s,t} = rho^P_s u^P_{s,t-1} + eps^P_{s,t}

Key dated world-boundary levers (indexed to 1961 = 100):
- **Oil shocks:** crude import price lever jumps +280% (Oct 1973 to Mar 1974) and +160% (1979-1980). This tightens the Plan's FX gate, raises transport and fertiliser costs, and triggers the Gulf remittance demand boom D^W_{remit,t}.
- **1966 rupee devaluation:** on 6 June 1966 the INR devalued 36.5% (Rs 4.75 to 7.50 per USD). The kingdom holds its own currency or a pegged par value as a dated lever E_{KLR/USD}[t]. If it does not match India's devaluation, its real exchange rate against India appreciates sharply: Indian rice becomes cheaper in KLR, while Kerala's pepper, rubber, coir and cashew competitiveness against Indian exports is crushed.
- **Commodity booms and busts:** dated world price indices for Kerala's export basket (natural rubber, black pepper, cardamom, tea, coffee, cashew kernels, coir, marine products), with AR(1) persistence rho^P_s in [0.75, 0.92].

### 3.2 India as a negotiating neighbour
India is a stateful external actor with a bilateral relationship index R^IND_t in [-1, 1] and four live dossiers:
- **Water sharing:** inter-state basins (Periyar/Mullaperiyar, Bharathapuzha/Parambikulam-Aliyar, Kabini/Cauvery, Netravati). Disputed allocations scale hydro generation (Power) and paddy irrigation (Agriculture) in affected taluks.
- **Trade treaties:** bilateral rice-supply quotas (replacing India's historical Central Pool allotment), customs-union and tariff schedules, port-transit rights (Cochin and Mangalore serving Mysore and Madras hinterlands).
- **Border disputes:** territory-specific friction levers on the South Canara/Kasaragod northern frontier, the Palakkad/Coimbatore corridor, and the Devikulam/Peermade/Kanyakumari southern frontier. These feed language agitation and border customs friction.
- **Refugees:** cross-border inflows from regional crises (1964 and 1971 repatriate flows; 1983 Sri Lanka conflict) enter coastal and border taluks as demographic inflows, with temporary relief-camp ledger liabilities and optional UNHCR or bilateral aid offsets.

### 3.3 Foreign aid and loans
Dated commitment pipelines C^aid_{g,t} across donor blocs g in {US/PL-480, Commonwealth/Colombo, IBRD/IDA, Eastern Bloc, OPEC/Gulf}:

    Disb_{g,t} = C^aid_{g,t} * Lambda_{g,t}(geopolitics_t) * min(1, absorptive_cap_t)

- Lambda_{g,t} in [0,1] is political alignment. Disbursement is conditional on Plan project-gate absorption.
- All grants and loans enter Central Bank FX reserves and the Government's external debt stock B^ext_{g,t}, with dated interest rates r^ext_{g,t} and grace and amortisation schedules.

### 3.4 "World fate": separating exogenous history from endogenous conditioning
Every external event is tagged into one of three tiers, so the engine does not confuse global history with kingdom choices.

| Tier | Class | Rule | Conditioning on kingdom state X_t | Examples |
|---|---|---|---|---|
| 0 | Pure world fate | Occurs on its exact historical date regardless of Kerala | Zero feedback from X_t to trigger or global magnitude | 1973/1979 OPEC oil shocks; 1971 Bretton Woods end; global rubber and tea prices; Indian monsoon |
| 1 | Exogenous trigger, endogenous transmission | Trigger date is exogenous; local impact is filtered by X_t | Magnitude = f(Trigger_t, X_t) | 1966 INR devaluation (impact depends on Kerala's FX peg); Gulf migration boom (depends on Kerala literacy and passport policy); smallpox eradication (depends on vaccination spend) |
| 2 | Endogenous bilateral or state-conditioned | Trigger probability and terms depend directly on X_t | lambda^text_t = lambda_0 exp(beta^T X_t) | India trade embargo or rice cutoff; IMF/IDA structural conditionality; border flare-ups; sovereign debt default |

## 4. Negotiations: unified bargaining engine
Treaties with India, sector wage settlements and centre-province or regional fiscal disputes all run through one asymmetric Nash or alternating-offers bargaining module. Players i in {1, 2}: Kingdom vs India; Employers vs Unions; Crown or Cabinet vs Regional Division.

- U_i(x) is player i's utility over agreement vector x in X (tariff rate, water share, nominal wage growth, or regional revenue share). d_i(X_t) is the outside option (disagreement payoff).
- Wage bargaining: d_union = strike fund + ration-shop safety net + rural fallback wage; d_firm = inventory buffer + lockout capacity + credit line.
- India treaties: d_Kerala = world-market rice import cost (at FX shadow price) + alternative port traffic; d_India = domestic grain surplus + alternative coastal port capacity (Madras, Bombay).
- Regional disputes: d_region = tax-withholding and agitation leverage + parliamentary seat pivotalness; d_centre = fiscal transfer freeze + administrative intervention cost.

Bargaining power, with alpha_2 = 1 - alpha_1:

    alpha_1(X_t) = [ L_1(X_t) / (1 - delta_1) ] / [ L_1(X_t) / (1 - delta_1) + L_2(X_t) / (1 - delta_2) ]

- delta_i are discount factors (relative patience); L_i(X_t) is state-dependent leverage.
- Surplus set S = { x in X : U_1(x) >= d_1, U_2(x) >= d_2 }. If S is non-empty, the settlement maximises the generalised Nash product:

    x* = argmax over x in S of (U_1(x) - d_1)^{alpha_1} (U_2(x) - d_2)^{1 - alpha_1}

- If S is empty, or in ensemble mode with asymmetric-information breakdown probability p_fail = logit^{-1}(zeta_0 - zeta_1 * surplus_t), negotiations stall for one month and trigger the corresponding conflict hazard (strike or lockout, trade or water restriction, regional agitation). This erodes both players' outside options until S is non-empty.

## 5. Calibration: Kerala's historical record (1924-1991)
Population-dependent figures are shown as historical Kerala actuals and their 1.35x kingdom equivalents.

| Event or series | Historical Kerala record | Kingdom equivalent (x1.35 where pop-scaled) | Primary calibration target |
|---|---|---|---|
| 1924 Great Flood (Vellappokkam, Jul 1924) | Monsoon rainfall 3,368 mm (+64% above normal); >= 1,000 deaths; Kuttanad and Parur submerged; Kundala Valley railway and Munnar and Aluva roads destroyed | Tail-event benchmark (return period approx. 50-80 yr); sets flood GPD shape xi_flood = 0.28 | Extreme flood capital destruction (3-5% of regional fixed stock) and displacement |
| 1961 flood and landslides (Jun-Aug 1961) | Rainfall +56% above normal; 115 deaths (floods and landslides); >50,000 houses damaged; 115,000-200,000 acres paddy submerged; Attappadi village wiped out by landslide | approx. 155 deaths; approx. 67,500 houses damaged; approx. 155,000-270,000 acres paddy (baseline t=0 shock calibration) | Sets 1961 baseline flood and landslide vulnerability matrix V_{h,s} |
| Landslides inventory (1961-1991 trend) | 63 fatal landslides (1961-2009), 257 deaths; 55% in SW monsoon; sharp upward trend after 1975 from highland forest clearing | approx. 1.5-2.5 fatal events per year across Ghats taluks (incl. South Canara); elasticity +0.9 on forest-cover loss | Highland road and plantation disruption and mortality |
| Severe droughts (1982-83, 1986-87, 1989) | 1983: summer rain -80%, 323,000 ha paddy lost (Rs 106.9 cr). 1987: 982,000 ha cropland and 600,000 cattle affected; 30% rabi paddy lost (Rs 1,000 cr total loss) | Return period approx. 6-8 yr for severe drought; -15% to -30% paddy and -10% to -20% cash crop (pepper, tea, coconut) output | Drought severity Lognormal (mu_S=-2.1, sigma_S=0.55) and rice-import spike |
| Industrial disputes (1965-1985) | High militancy in late 1960s and 1970s (Labour Bureau state series); typical annual range 0.5M-3.5M mandays lost, spiking in 1967-70 and 1978-82 wage-inflation cycles | 0.7M-4.7M mandays per year (approx. 0.4%-2.5% of organised-sector labour days) | Strike and lockout arrival lambda_{h,0} and real-wage elasticity beta = +1.6 |
| Banking crisis (1960 Palai Central Bank) | Liquidation triggered runs across Travancore-Cochin banks; scheduled bank deposits fell >10% in 6 months; catalysed 1962 deposit insurance and bank mergers | Pre-DICGC contagion multiplier +1.5; post-1962 DICGC lever cuts run elasticity by 60% | Bank-failure tail xi = 0.40 and credit-crunch duration (3-12 months) |
| Epidemic mortality (1955-1975) | India-wide smallpox case-fatality 13%-30% before 1975 eradication; Kerala had higher vaccination than the Indian average but still had localised smallpox (until late 1960s) and post-flood cholera and diarrhoeal spikes | 0.05-0.40 excess deaths per 1,000 population in outbreak years, declining exponentially as the vaccination lever approaches 0.95 | Epidemic severity Lognormal and vaccination elasticity -2.5 |

## 6. Stability conditions and failure modes

### 6.1 Stability conditions
- **Strict ledger conservation:** at every month t, sum_i TFM_{r,i,t} = 0 for every row r, and sum_r TFM_{r,i,t} = 0 for every column i. Physical destruction enters only through the balance-sheet revaluation vector Omega_t, preserving Assets_t - Liabilities_t = NetWorth_t.
- **Stock non-negativity:** K_{s,k,t} >= 0, N_{a,g,c,k,t} >= 0, FX_t >= 0 (enforced by the Plan FX gate and emergency IMF or bilateral borrowing, or forced import compression).
- **Shock-feedback spectral bound:** shocks raise grievances and NPLs, which raise future hazard rates lambda_{h,t+1}. The Jacobian of the state-to-hazard loop J_{lambda,X} = (d lambda_{t+1} / d X_t)(d X_t / d lambda_t) must satisfy spectral radius rho(J_{lambda,X}) < 1. Enforced in calibration by capping beta_{h,j} and bounding lambda_{h,t} <= lambda^max_h[t].
- **Drought and famine damping:** relief and emergency rice imports activate automatically when D^cal > 0.15 (subject to FX availability), to prevent runaway demographic collapse under moderate shocks.

### 6.2 Three failure modes and architectural fixes
- **Correlated shocks (variance blow-up or missing cascades).** Failure: drawing floods, landslides and waterborne epidemics independently misses monsoon cascades; naively chaining deterministic triggers causes explosive feedback. Fix: shared latent factor vector Z_t (Gaussian copula) in Slot 1. A monsoon draw Z^rain_t > 2 simultaneously raises lambda_flood, lambda_landslide, lambda_erosion, and (at lag t+1) lambda_epidemic, while preserving the marginal distributions calibrated in section 5.
- **Double-counting a shock across engines.** Failure: a flood reduces agricultural capital in the capital module, paddy yield in the production module, and labour hours in the demography module, triple-counting the same lost crop. Fix: a single-source-of-truth Shock Registry R_t with orthogonal channels:
  - Channel A (stock): destroys standing physical capital K_{s,k} (affects multi-month capacity).
  - Channel B (flow or utilisation): reduces current-month output through delta^K or delta^L, only on surviving capital and labour.
  - Channel C (price or boundary): shifts world and market prices without altering physical productivity.
  Each hazard writes to a disjoint subset of channels. Droughts write to agricultural yield TFP, not fixed capital. Floods write to fixed capital and temporary inundation delta^K, not an extra TFP penalty on already-destroyed acreage.
- **Plain-run bias (Jensen's inequality).** Failure: plugging E[I] into convex nonlinear functions (famine mortality max(0, D^cal - tau)^2.2, bank-run thresholds, GPD tail damage) gives zero famine and zero bank runs. The plain run then looks richer and more stable than the ensemble mean, since E[g(X)] > g(E[X]). Fix: a dated certainty-equivalent multiplier psi^CE_h[t] >= 1, pre-computed by 5-point Gauss-Hermite quadrature over the ensemble severity distribution at the 1961 baseline and periodically re-estimated:

    psi^CE_h = E_{S ~ F_h}[g_h(S)] / g_h(E[S])

  For hard-threshold mechanisms (famine mortality, bank runs), evaluate the plain run with a smooth expected-exceedance integral E[max(0, X - tau)^gamma] rather than the point value at E[X].

## 7. Encyclopaedia outputs (indicators only, no generated names)
All outputs are aggregated annually and decadally from the monthly ledger and Shock Registry, indexed to 1961 = 100 where applicable.

| Domain | Encyclopaedia indicator | Unit or definition |
|---|---|---|
| Natural and climate | Annual disaster capital loss ratio | sum over t,s,k of P^K_{s,t} DeltaK^dest_{s,k,t} / GDP_annual (%) |
| Natural and climate | Disaster mortality and displacement rate | deaths and displaced persons per 100,000 population |
| Natural and climate | Monsoon anomaly and drought-affected cropland share | % departure from 1961 normal; % of cropped area affected |
| Health and food | Epidemic excess mortality rate | excess deaths per 1,000 population (vs 1961 baseline) |
| Health and food | Ration coverage and severe calorie-deficit prevalence | % of target kcal met by public rations; % of population with D^cal > 0.25 |
| Labour and industry | Industrial disputes intensity | total mandays lost (millions) and % of organised-sector labour days |
| Finance | Banking and informal-credit distress index | impaired deposits as % of M2; chit-fund default loss as % of household financial wealth |
| Fiscal and insurance | Relief and reconstruction fiscal burden | (TR^rel + G^rec) / Govt expenditure (%); insured share of total disaster losses (%) |
| World boundary | Terms-of-trade and effective exchange rate index | P^export_W / P^import_W (1961 = 100); real effective exchange rate vs USD and INR (1961 = 100) |
| World boundary | External financing and dependency ratios | foreign aid plus concessional loans as % of Plan capex; food-import share of total FX outlays (%) |
| Negotiations and stability | Bilateral friction and bargaining settlement index | months in trade, water or border breakdown; average negotiated surplus share alpha_1; political instability index (1961 = 100) |

## Scout notes
- **Landslide rate contradicts its calibration:** lambda_0 = 0.025/mo with the seasonal multiplier averaging 1 gives about 0.3 events/yr, but the calibration row says about 1.5-2.5 fatal events/yr. Check whether 0.025 is an in-season rate.
- **Strike series is internally inconsistent:** the calibration row gives "typical annual range 0.5M-3.5M" and "0.7M-4.7M" (kingdom equivalent) in the same line; the kingdom figure is not 1.35x the Kerala range. The 0.25/mo strike rate is also undefined ("plant-level events aggregated").
- **Doubtful real facts to check before use:** the 1924 flood name and "≥1,000 deaths"; 1961 flood deaths and the Attappadi detail; the 1983 and 1987 drought Rs losses; "63 fatal landslides (1961-2009), 257 deaths" is unsourced and runs past the 1991 horizon.
- **1966 devaluation figure:** the pre-devaluation rate is given as Rs 4.75 per USD; the commonly cited par is Rs 4.76 (36.5% devaluation to Rs 7.50). Check.
- **Coastal erosion rate looks high:** 0.12/mo in Jun-Aug gives multiple events a year across 28 taluks, which sits oddly with a "chronic" description.
- **Unanswered prompt items:** no calibration for cyclones, coastal erosion, chit-fund collapses, scandals, assassinations or defections (only the flood, landslide, drought, strike, bank and epidemic rows are anchored); no numeric dated paths for world prices, demand or the E_{j,t} exchange rates (only the oil and 1966 points and AR(1) persistence); no CFR or source for the smallpox range.
- **Ledger table defect:** the TFM in section 2.3 is flattened in the raw text, so column placement of each entry is not explicit (Neon's grid is not recoverable). Confirm the matrix against the TFM before implementation.
- **Sources not given:** the sea-surface and basin index for cyclones, and the Labour Bureau and Central Bank citations are named but no series or page is referenced; Neon gave no source for most elasticities in section 1.1 (only the calibration rows carry historical figures).
