# Neon answer, round 9 D: environment, justice, research and sport (2026-11-22)

Source: Gemini Neon, https://share.gemini.google/kzoJAkK8Arax (prompt D in `PROMPTS-ROUND9.md`). Condensed by scout (Haiku) from `raw/neon-round9-D.txt`. Equations, parameters, sources, stability conditions, slots and calibration copied as given. Gemini's chatter, repeated prompt text and footer are dropped. Scout notes are at the end.

## Conventions (Neon's, as given)
- Monthly step Δt = 1/12 yr. t=0 is December 1961; subscript 0 denotes 1961 values.
- Spatial index i ∈ {1,…,80} covers taluks, stratified highland, midland, coastal/backwater.
- Scale: 1961 population N_0 ≈ 22.82 M (1.35× real Kerala's 16.90 M); land A_0 ≈ 47,300 km² (1.22× real Kerala's 38,863 km²). Flow magnitudes scale 1.35×; rates and per-capita ratios match real Kerala 1961–1991.
- Plain runs replace stochastic counts with expectations. Ensemble runs draw from the stated distributions with a deterministic per-run seed.
- Ledger: every monetary flow is a balanced transfer among Government (G), Firms (F), Households (H), Banks (B) and Rest of World (RoW). Σ_k ΔNW_{k,t} = 0 each month.

## 1. Environment engine

**Slot:** Slot 2 (Pre-Production Physical Update), after Cohort Demography and Weather/Monsoon draw (Slot 1), before Production and Sectoral Clearing (Slot 3). Soil, fishery and pollution multipliers bind current-month output. Hydro-dam conflict scores pass to the Plan Gate (Slot 5) and Political Sentiment (Slot 8).

### 1.1 Forest cover, encroachment and plantation clearing (by taluk i)

Let F_{i,t} be forest area (ha) and F_{i,0} the 1961 baseline. Monthly clearing D_{i,t} splits into smallholder encroachment and commercial plantation/timber clearing:

$$D^{\text{enc}}_{i,t} = \Delta t \cdot \alpha_e F_{i,t} \left(\frac{L^{\text{landless}}_{i,t}}{L^{\text{landless}}_{i,0}}\right)^{\beta_1} \left(1 - \Lambda^{\text{fprot}}_{i,t}\right)$$

$$D^{\text{pl}}_{i,t} = \Delta t \cdot \alpha_p F_{i,t} \max\!\left(0, \frac{p^{\text{cash}}_t / p^{\text{food}}_t}{p^{\text{cash}}_0 / p^{\text{food}}_0} - 1\right)^{\beta_2} \left(1 - \Lambda^{\text{fprot}}_{i,t}\right) + \Delta F^{\text{dam}}_{i,t}$$

$$F_{i,t+1} = \max\!\Big(0,\; F_{i,t} - D^{\text{enc}}_{i,t} - D^{\text{pl}}_{i,t} + \Delta t \cdot \gamma_{\text{ref}} \Lambda^{\text{ref}}_{i,t} (F_{i,0} - F_{i,t})\Big)$$

- Λ^fprot ∈ [0, 0.95] is enforcement effectiveness (a concave function of forest ranger staffing per forest km²).
- Λ^ref is reforestation effort. ΔF^dam is hydro-reservoir inundation.

### 1.2 Soil erosion and yield effect (by taluk i)

Topsoil quality index S_{i,0} = 1. Monsoon erosivity R_t is normalised so (1/12)Σ_yr R_t = 1, peaking Jun–Sep. θ_i is terrain slope.

$$S_{i,t+1} = S_{i,t} + \Delta t \left[\delta_s^{\text{reg}}(1 - S_{i,t}) - \delta_s^{\text{ero}} R_t \theta_i \left(1 - \frac{F_{i,t}}{F_{i,0}}\right)^{\psi_s} S_{i,t}\right]$$

Agricultural and plantation sectoral TFP in taluk i is scaled by Φ^soil_{i,t} = (S_{i,t}/S_{i,0})^{η_s}.

### 1.3 Marine fishery (open access and mechanised trawling)

Biomass B_t (tonnes) follows a discrete Schaefer stock-recruitment model with a monsoon spawning bonus and trawl-ban lever Λ^ban_t ∈ [0,1], active only in months m ∈ {6, 7}.

$$E^{\text{eff}}_t = E^{\text{art}}_t + \kappa_{\text{trawl}} (1 - \Lambda^{\text{ban}}_t \mathbb{I}_{m \in \{6,7\}}) E^{\text{trawl}}_t$$

$$H_t = \min\!\left(0.5 B_t,\; \Delta t \cdot q_f E^{\text{eff}}_t B_t\right)$$

$$B_{t+1} = B_t + \Delta t \cdot r_f \left(1 + \nu_{\text{spawn}} \Lambda^{\text{ban}}_t \mathbb{I}_{m \in \{6,7\}}\right) B_t \left(1 - \frac{B_t}{K^{\text{fish}}_t}\right) - H_t$$

Open-access trawl fleet E^trawl adjusts to the lagged profit margin π^fish_{t−1} and the mechanisation subsidy lever Λ^mech_t:

$$E^{\text{trawl}}_{t+1} = \max\!\left(0,\; E^{\text{trawl}}_t \left[1 + \Delta t \left(\phi_E \frac{\pi^{\text{fish}}_{t-1}}{p^{\text{fish}}_{t-1} H_{t-1} + \epsilon} + \Lambda^{\text{mech}}_t - \delta_E\right)\right]\right)$$

Carrying capacity: K^fish_t = K^fish_0 (Σ_i W_{i,t} / Σ_i W_{i,0})^{η_k} (W = backwater/wetland area, §1.4).

### 1.4 Sand mining and backwater reclamation

River sand stock V^sand_{i,0} = 1, depleted by construction output Y^const_{i,t} and replenished by monsoon sediment:

$$V^{\text{sand}}_{i,t+1} = \text{clip}\!\left(V^{\text{sand}}_{i,t} + \Delta t \left[\rho_{\text{sed}} R_t (1 - V^{\text{sand}}_{i,t}) - \chi_{\text{sand}} (1 - \Lambda^{\text{sandban}}_t) \frac{Y^{\text{const}}_{i,t}}{Y^{\text{const}}_{i,0}}\right],\; 0.05,\; 1.0\right)$$

- Depletion raises construction input cost by (V^sand_{i,t})^{−η_v}.
- Depletion reduces local dry-season irrigation yield by (V^sand_{i,t})^{η_w}.

Backwater/wetland area W_{i,t} (ha) is reclaimed in response to urban land-rent pressure p^land_{i,t}/p^land_{i,0}, unless checked by wetland law Λ^wet_t:

$$W_{i,t+1} = W_{i,t} \left[1 - \Delta t \cdot \alpha_w (1 - \Lambda^{\text{wet}}_t) \max\!\left(0, \frac{p^{\text{land}}_{i,t}}{p^{\text{land}}_{i,0}} - 1\right)\right]$$

### 1.5 Water pollution (coir retting and factories)

BOD pollution index P^wat_{i,0} = 1 accumulates from coir output and chemical/pulp/industrial output, mitigated by abatement lever Λ^abate_t ∈ [0, 0.85] and monsoon flushing:

$$P^{\text{wat}}_{i,t+1} = (1 - \Delta t \cdot \mu_p R_t) P^{\text{wat}}_{i,t} + \Delta t (1 - \Lambda^{\text{abate}}_t)\left(\omega_c \frac{Y^{\text{coir}}_{i,t}}{Y^{\text{coir}}_{i,0}} + \omega_m \frac{Y^{\text{ind}}_{i,t}}{Y^{\text{ind}}_{i,0}}\right)$$

Waterborne morbidity/mortality multiplier in Demography: (P^wat_{i,t})^{η_p}.

### 1.6 Hydro-dam conflicts

When the Plan Gate queues hydro project j in taluk i, inundating ΔF^dam_{i,j} ha and displacing N^disp_{i,j} people, the opposition index is:

$$C^{\text{dam}}_{j,t} = \text{sigmoid}\!\left(a_0 + a_1 \frac{\Delta F^{\text{dam}}_{i,j}}{1000} + a_2 \frac{N^{\text{disp}}_{i,j}}{10^4} + a_3 \text{Lit}_{t} + a_4 \mathbb{I}_{\text{primary\_forest}}\right)$$

- If C^dam_{j,t} exceeds the political tolerance threshold Λ^{dam,tol}_t, execution stalls (delaying hydro MW) or the project is cancelled.
- Ensemble runs: cancellation probability per review year is Bernoulli(C^dam_{j,t} · ElecMargin_t).

### 1.7 Environment: ledger, parameters, stability, links, calibration

**Ledger flows**
- Forest protection, reforestation and wetland enforcement wages/ops: G → H, F (G^env_t).
- Timber and sand royalties: F → G (T^roy_t).
- Industrial pollution abatement compliance cost τ^abate Λ^abate_t Y^ind_t: F_ind → F_cap/serv.
- Trawl mechanisation subsidy: G → F_fish.

**Parameters and sources**

| Parameter | Value / range | Source / basis |
|---|---|---|
| α_e, α_p (deforestation rates) | 0.012 yr⁻¹, 0.008 yr⁻¹ | KFRI / Chattopadhyay (1985), Kerala forest loss 1961–83 |
| δ_s^ero, η_s (erosion, yield elasticity) | 0.035 yr⁻¹ (highlands), 0.25–0.40 | NBSS&LUP Western Ghats USLE estimates |
| r_f, K0^fish (intrinsic growth, MSY base) | r_f = 0.55 yr⁻¹, K0^fish = 1.65 M t | CMFRI Kerala + Dakshina Kannada landings (×1.35) |
| κ_trawl, ν_spawn | 4.5–6.0 per boat, 0.18–0.25 | CMFRI trawl-ban stock assessments (post-1988) |
| χ_sand, η_v | 0.025 yr⁻¹, 0.15–0.25 | CWRDM Bharathapuzha/Periyar sand audits |
| ω_c, ω_m, μ_p | 0.35, 0.65, 1.8 yr⁻¹ | Kerala PCB Periyar/Chaliyar/backwater BOD reports |
| η_p (pollution mortality elasticity) | 0.06–0.12 | Epidemiological waterborne burden estimates |

**Stability**
- Positivity and boundedness: Δt · μ_p · max(R_t) ≤ 0.85; Δt · r_f (1 + ν_spawn) ≤ 0.5 (prevents Ricker/logistic period-doubling); harvest capped at 0.5 B_t.
- Floors: forest at 0; sand index at 0.05 (prevents division by zero in cost multipliers).

**Links to core engine**
- Inputs: taluk landless HH count (450 cells), cash-to-food relative prices, sectoral outputs (agriculture, forestry, fishing, coir, manufacturing, construction), urban land rents, adult literacy (Demography), Plan Gate hydro queue.
- Outputs: taluk agricultural TFP Φ^soil_{i,t}; fishery catch H_t and fleet capex; construction cost multiplier; HH health/mortality shock; hydro MW delay; environmental protest term to Political Sentiment.

**Calibration, 1961–1991 (scaled kingdom baseline)**

| Indicator | 1961 | 1971 | 1981 | 1991 |
|---|---|---|---|---|
| Forest cover (% of total land area) | 31.0% | 26.8% | 23.5% | 22.8% |
| Marine fish landings (kt/yr) | 380 | 510 | 435 | 690 |
| Mechanised trawlers (active fleet) | 180 | 1,950 | 4,100 | 5,600 |
| Backwater/wetland index (1961 = 100) | 100 | 92 | 83 | 74 |
| Industrial/coir BOD index (1961 = 100) | 100 | 145 | 210 | 265 |

**Indicators an encyclopaedia would cite**
- Forest cover as % of total land area; annual deforestation rate (%).
- Highland topsoil retention index (1961 = 100).
- Annual marine fish catch (thousand tonnes); estimated biomass-to-MSY ratio; active monsoon trawl-ban duration (days/yr).
- Backwater wetland retention index (1961 = 100); river sand depletion index (1961 = 100).
- Mean riverine BOD pollution index (1961 = 100); number of hydro projects delayed or cancelled by ecological opposition.

## 2. Justice and policing engine

**Slot:** Slot 6 (Institutional and Fiscal Clearing), after Production, Wages and Household Income/Inequality (Slots 3–5), before Investment Expectations for t+1 (Slot 7) and Political Sentiment (Slot 8).

### 2.1 Crime incidence by type c ∈ {viol, prop, econ, order} (by taluk i)

Expected monthly incidents per 10⁵ population, relative to the 1961 baseline:

$$\ln\!\left(\frac{\lambda_{c,i,t}}{\lambda_{c,i,0}}\right) = \beta_{c,y} \ln\!\left(\frac{y_{i,t}}{y_{i,0}}\right) + \beta_{c,G} \ln\!\left(\frac{G_t}{G_0}\right) + \beta_{c,u} (u_{i,t} - u_{i,0}) + \beta_{c,U} (U^{\text{youth}}_{i,t} - U^{\text{youth}}_{i,0}) - \beta_{c,p} \ln\!\left(\frac{d^{\text{pol}}_{i,t}}{d^{\text{pol}}_{i,0}}\right) - \beta_{c,k} (p^{\text{clear}}_{c,t-1} - p^{\text{clear}}_{c,0})$$

where d^pol_{i,t} = N^pol_{i,t} / (N_{i,t}/10⁵) is police per 100k population.

- Plain run: C_{c,i,t} = λ_{c,i,t} (N_{i,t}/10⁵).
- Ensemble run: C_{c,i,t} ~ Poisson(λ_{c,i,t} (N_{i,t}/10⁵)).

### 2.2 Police clearance and staffing

Police force N^pol_t adjusts toward budgeted target Λ^pol_t. Recruits are limited by training capacity r̄_pol and attrition δ_pol. Clearance declines with caseload per officer:

$$p^{\text{clear}}_{c,t} = \bar{p}_c \cdot \frac{1}{1 + \phi_c \left(\sum_i C_{c,i,t} / N^{\text{pol}}_t\right)}$$

### 2.3 Land and tenancy litigation (from land reforms)

When land-reform lever Λ^LR_t activates (tenancy vesting, ceiling surplus, homestead rights), newly contested parcels enter the land docket L^lit_t. N^trib_t is dedicated Land Tribunal staff (dated lever Λ^trib_t).

$$L^{\text{lit}}_{t+1} = L^{\text{lit}}_t + \zeta_{\text{LR}} \Delta N^{\text{reformed}}_t - \Delta t \cdot \mu_{\text{trib}} (N^{\text{trib}}_t + \theta_j N^{\text{jud}}_t) \min\!\left(1, \frac{L^{\text{lit}}_t}{\bar{L}}\right)$$

### 2.4 Court backlogs (criminal, civil/commercial, land)

Total pending cases Q^court_t evolve as a queueing stock:

$$Q^{\text{court}}_{t+1} = \max\!\left(0,\; Q^{\text{court}}_t + \underbrace{\sum_{c,i} p^{\text{clear}}_{c,t} C_{c,i,t}}_{\text{criminal filings}} + \underbrace{\kappa_{\text{civ}} \left(\frac{Y_t}{Y_0}\right)^{\gamma_{\text{civ}}} N_t}_{\text{civil/commercial}} + \underbrace{\zeta_{\text{appeal}} L^{\text{lit}}_t}_{\text{land appeals}} - \Delta t \cdot \mu_{\text{jud}} N^{\text{jud}}_t \cdot e^{\text{proc}}_t\right)$$

Expected case wait time (years): W^court_t = Q^court_t / (μ_jud N^jud_t e^proc_t).

### 2.5 State capacity and investment risk premium

State capacity index Γ^state_0 = 1:

$$\Gamma^{\text{state}}_t = \left(\frac{p^{\text{clear}}_t}{p^{\text{clear}}_0}\right)^{w_1} \left(\frac{W^{\text{court}}_0}{W^{\text{court}}_t}\right)^{w_2} \left(\frac{N^{\text{pol}}_t / N_t}{N^{\text{pol}}_0 / N_0}\right)^{w_3}$$

Scales tax compliance efficiency and Plan project administrative throughput.

Judicial/property risk premium ρ^jur_t (percentage points added to firms' required return on capital):

$$\rho^{\text{jur}}_t = \rho_0 + \psi_1 \max\!\left(0, \frac{\lambda^{\text{prop}}_t + \lambda^{\text{order}}_t}{\lambda^{\text{prop}}_0 + \lambda^{\text{order}}_0} - 1\right) + \psi_2 \max\!\left(0, \frac{W^{\text{court}}_t}{W^{\text{court}}_0} - 1\right) + \psi_3 \frac{L^{\text{lit}}_t}{L^{\text{tot}}}$$

### 2.6 Justice: ledger, parameters, stability, links, calibration

**Ledger flows**
- Police and judicial salaries: G → H_salaried. Court and station capex and maintenance: G → F_const/serv.
- Legal fees and court stamps: H, F → H_prof (advocates) and H, F → G (court fee revenue).
- Property crime transfer: pure non-productive redistribution H_rich, F → H_informal, plus deadweight loss δ_crime reducing the capital stock.

**Parameters and sources**

| Parameter | Value / range | Source / basis |
|---|---|---|
| β_prop,G, β_prop,U | +0.65, +1.80 | Cross-state Indian panel / NCRB crime elasticities |
| β_econ,y, β_econ,u | +0.85, +1.20 | Economic crime scaling with GDP and urbanisation |
| β_c,p (police deterrence) | 0.25–0.45 | Levitt / Indian state police staffing elasticities |
| μ_jud (disposals per judge/yr) | 650–900 cases/yr | Kerala High Court and subordinate court reports |
| ζ_LR (litigation rate on reform) | 0.22–0.35 of transfers | Herring (1983) / Kerala Land Reforms Act 1969 tribunal filings |
| ψ1, ψ2, ψ3 (investment risk) | 0.4 pp, 0.3 pp, 2.5 pp | World Bank Doing Business / contract enforcement spreads |

**Stability**
- Queueing: long-run boundedness of W^court_t requires the judge-hiring lever Λ^jud_t to keep annual disposal capacity μ_jud N^jud_t at or above 85% of inflows. Otherwise the backlog diverges linearly, which Neon says is historically realistic if underfunded. W^court_t is capped at 15 yr in the risk-premium formula to prevent investment collapse.
- Crime elasticity damping: ln(λ_{c,i,t}/λ_{c,i,0}) is capped to [−1.5, +2.5].

**Links to core engine**
- Inputs: taluk per-capita income; Gini coefficient (450 HH cells); urbanisation rate (Urban engine); youth unemployment (Labour/Demography); Land Reform parcel transfer schedule; government budget allocation.
- Outputs: state capacity multiplier Γ^state_t (Tax and Plan Gate); private investment hurdle rate + ρ^jur_t (Firms); agricultural collateral haircut during L^lit_t peaks; law-and-order salience in Political Sentiment.

**Calibration, 1961–1991 (scaled kingdom baseline)**

| Indicator | 1961 | 1971 | 1981 | 1991 |
|---|---|---|---|---|
| Total cognisable crime rate (per 100k / yr) | 115 | 175 | 235 | 285 |
| Police strength (per 100k population) | 78 | 88 | 102 | 118 |
| Pending court cases (thousands) | 145 | 310 | 490 | 760 |
| Active land-reform litigation (thousands) | 40 | 420 | 185 | 45 |
| Police + judiciary spending (% of state budget) | 7.2% | 6.8% | 6.4% | 6.1% |

**Indicators an encyclopaedia would cite**
- Cognisable crime rate per 100,000 population (violent, property, economic, public order).
- Police-to-population ratio (per 100,000) and overall criminal clearance rate (%).
- Judicial pendency (total pending cases per 1,000 population) and mean case disposal time (years).
- Cumulative land-reform cases filed and resolved; policing and judicial expenditure as % of GDP and of state budget.

## 3. Science and research engine

**Slot:** Slot 7 (End-of-Month Capital, Knowledge and TFP Accumulation), after Plan Gate FX/skill rationing (Slot 5) and Fiscal Clearing (Slot 6). Updates sectoral TFP levels and agricultural diffusion curves for t+1.

### 3.1 Research institutions and spending

Total R&D spending, split by policy weights ω_ag, ω_ind, ω_basic, ω_mega (Σω = 1):

$$R^{\text{tot}}_t = \Lambda^{\text{RD,pub}}_t Y_t + \Lambda^{\text{RD,priv}}_t \Pi^{\text{firm}}_t$$

Research capital stock K^RD_{k,t}, k ∈ {ag, ind, basic}. Imported scientific equipment fraction σ^fx_k must be cleared through the Plan Gate:

$$K^{\text{RD}}_{k,t+1} = (1 - \Delta t \cdot \delta_{\text{RD}}) K^{\text{RD}}_{k,t} + \Delta t \cdot \min\!\left(I^{\text{RD}}_{k,t},\; \frac{\text{FX}^{\text{alloc}}_{k,t}}{\sigma^{\text{fx}}_k}\right)$$

### 3.2 Scientists as a skill stock (H^sci_t)

A sub-stock of the tertiary-educated cohort in Demography/Labour. Inflow is STEM graduates. Outflow is retirement δ_ret plus brain drain m^brain_t, driven by the foreign-to-domestic real wage ratio and lab capital per scientist:

$$m^{\text{brain}}_t = m_0 \left(\frac{w^{\text{for}}_t}{w^{\text{sci}}_t}\right)^{\epsilon_w} \left(\frac{K^{\text{RD}}_t / H^{\text{sci}}_t}{K^{\text{RD}}_0 / H^{\text{sci}}_0}\right)^{-\epsilon_k} (1 - \Lambda^{\text{emig,ctrl}}_t)$$

$$H^{\text{sci}}_{t+1} = H^{\text{sci}}_t + \Delta t \left(G^{\text{STEM}}_t - (\delta_{\text{ret}} + m^{\text{brain}}_t) H^{\text{sci}}_t\right)$$

Civilian research manpower: H^civ_t = H^sci_t − H^mega_t.

### 3.3 Agricultural research and extension feeding diffusion

Agrarian R&D builds a crop-frontier index A^{ag,front}_t (HYV rice, high-yielding rubber clones, disease-resistant spice cultivars). Taluk adoption share a_{i,t} ∈ [0,1] follows a Bass/Griliches logistic diffusion, driven by extension density e^ext_{i,t}, rural literacy Lit_{i,t} and irrigation/credit access ι_{i,t}:

$$\Delta a_{i,t} = \Delta t \cdot \left(p_{\text{ext}} e^{\text{ext}}_{i,t} + q_{\text{imit}} a_{i,t}\right) \text{Lit}_{i,t}^{\gamma_L} \iota_{i,t}^{\gamma_I} (1 - a_{i,t})$$

Realised taluk agricultural TFP multiplier:

$$\Phi^{\text{agRD}}_{i,t} = 1 + a_{i,t} (A^{\text{ag,front}}_t - 1)$$

### 3.4 Patents, publications and industrial TFP

Monthly knowledge output Z_t (composite of domestic patents, peer-reviewed papers and certified crop varieties), a Jones ideas function:

$$\mathbb{E}[Z_t] = \Delta t \cdot \phi_Z (H^{\text{civ}}_t)^{\lambda_H} \left(\frac{K^{\text{RD}}_t}{K^{\text{RD}}_0}\right)^{\lambda_K} \left(\frac{A^{\text{world}}_t}{A^{\text{world}}_0}\right)^{\lambda_G}$$

- Plain run: Z_t = E[Z_t]. Ensemble run: Z_t ~ Poisson(E[Z_t]).
- Industrial/manufacturing TFP growth:

$$\Delta \ln A^{\text{ind}}_t = \theta_Z (Z_t / Z_0) \cdot \left(1 - \frac{A^{\text{ind}}_t}{A^{\text{world}}_t}\right)^{\nu_g}$$

### 3.5 Space or nuclear programme option

Option Λ^mega_t ∈ {0, space, nuclear, both}. Activation is gated by the Plan Gate, which requires minimum H^sci_t ≥ H̲ and an annual FX quota FX^mega_t.

- Costs: dedicated budget G^mega_t = Λ^{mega,cost}_t Y_t (0.25–0.80% of GDP); high FX import intensity σ^fx_mega = 0.45–0.60; scientist absorption H^mega_t (crowding out H^civ_t).
- For nuclear, an optional external sanction/FX-access penalty lever Λ^sanc_t applies if weaponisation is toggled.
- Returns, with construction/R&D lag τ_mega = 72–120 months:
  - Space: launch/satellite capability index → telecom/weather-forecasting TFP boost (+0.15–0.30%/yr in services and agriculture), high-tech electronics spillover, and a national prestige pulse to Political Sentiment.
  - Nuclear: baseload electricity capacity addition (MW^nuc_t, reducing hydro-dam pressure), metallurgy/precision-engineering spillover, and a prestige pulse.

### 3.6 Science: ledger, parameters, stability, links, calibration

**Ledger flows**
- Public R&D and extension payroll: G → H_sci/ext. Lab construction and local inputs: G → F_const/mfg.
- Imported scientific hardware: G, F → RoW (debiting FX reserves).
- Private R&D: F → H_sci, F_cap.

**Parameters and sources**

| Parameter | Value / range | Source / basis |
|---|---|---|
| Λ^RD,pub (public R&D / GDP) | 0.20% (1961) → 0.65% (1991) | DST India R&D statistics (scaled to state/national tier) |
| δ_RD (lab equipment depreciation) | 0.10–0.12 yr⁻¹ | Standard OECD Frascati capital depreciation |
| λ_H, λ_K, λ_G (ideas elasticities) | 0.65, 0.25, 0.30 | Jones (1995) / Bloom et al. semi-endogenous R&D |
| p_ext, q_imit (ag diffusion) | 0.04 yr⁻¹, 0.28 yr⁻¹ | Griliches / Kerala HYV and RRII rubber clone adoption |
| m_0, ε_w (scientist brain drain) | 0.015 yr⁻¹, 1.10 | Indian STEM emigration studies (1965–1991) |
| Λ^{mega,cost} (space / nuclear) | 0.25–0.40% / 0.45–0.80% of GDP | Historical ISRO / DAE budget shares adjusted for scale |

**Stability**
- Semi-endogenous growth bound: λ_H + λ_K < 1 (here 0.90) keeps TFP growth non-explosive. The distance-to-frontier term (1 − A^ind_t/A^world_t)^{ν_g} stops domestic TFP diverging above the global frontier.
- Skill conservation: H^mega_t ≤ 0.35 H^sci_t, enforced by the Plan Gate, so mega-projects cannot zero out civilian R&D.

**Links to core engine**
- Inputs: STEM graduation flow and literacy (Demography/Education); Plan Gate FX and skill allocations; global frontier A^world_t; sectoral profits; irrigation coverage.
- Outputs: agricultural and industrial TFP growth; baseload nuclear MW (Energy/Production); weather-forecasting variance reduction (Environment/Agriculture); scientist wages (HH income); national prestige (Political Sentiment).

**Calibration, 1961–1991 (scaled kingdom baseline)**

| Indicator | 1961 | 1971 | 1981 | 1991 |
|---|---|---|---|---|
| Total R&D expenditure (% of GDP) | 0.22% | 0.38% | 0.55% | 0.72% |
| Active scientists and R&D engineers (stock) | 2,800 | 6,400 | 12,500 | 21,000 |
| HYV / improved cultivar adoption (% cropped area) | 8% | 34% | 58% | 76% |
| Annual patents and indexed scientific papers | 190 | 480 | 1,150 | 2,300 |
| Annual STEM brain-drain rate (%) | 1.2% | 2.8% | 3.5% | 3.1% |

**Indicators an encyclopaedia would cite**
- Gross domestic expenditure on R&D (GERD) as % of GDP, public vs private split.
- Researchers per million inhabitants; annual STEM emigration rate (%).
- Share of agricultural area under improved/high-yielding varieties (%).
- Annual patent filings and scientific publications per million inhabitants.
- Strategic technology programme status: space/nuclear expenditure as % of GDP; nuclear share of electricity generation (%).

## 4. Sport engine

**Slot:** Slot 7 (Household Discretionary Spending and Human-Capital Side-Ledger), after Household Disposable Income and School Enrollment are updated. Clears ticket and coaching flows in the ledger and passes tournament results to Political Sentiment (Slot 8).

### 4.1 Participation and facilities (sport s ∈ {football, athletics, volleyball, cricket})

Facility stock K^fac_{s,t} (standardised pitches, tracks, courts, stadia) accumulates from public sports capex Λ^{sport,pub}_{s,t} and private/club investment, depreciating at δ_fac. Youth participation rate p^part_{s,t} (share of ages 10–19 active in sport s):

$$p^{\text{part}}_{s,t} = \bar{p}_s \cdot \text{sigmoid}\!\left(b_{s,0} + b_{s,1} \ln\!\frac{K^{\text{fac}}_{s,t} / N^{\text{youth}}_t}{K^{\text{fac}}_{s,0} / N^{\text{youth}}_0} + b_{s,2} \text{Enroll}^{\text{sec}}_t + b_{s,3} \ln\!\frac{y^{\text{disp}}_t}{y^{\text{disp}}_0} + b_{s,4} u_t\right)$$

Note from Neon: b_{s,4} > 0 strongly for cricket, mild for football, near-zero or negative for rural volleyball and athletics.

### 4.2 Talent pipelines by sport

Three-tier cohort pyramid coupled to Demography. Youth pool P^Y_{s,t} = p^part_{s,t} N^{10–17}_t. Junior squad P^J_{s,t}. Senior elite talent stock T_{s,t} (quality-weighted athlete-equivalents):

$$P^{\text{J}}_{s,t+1} = (1 - \Delta t \cdot \delta_J) P^{\text{J}}_{s,t} + \Delta t \cdot \sigma_{s,1} \left(1 + \theta_{\text{acad}} \Lambda^{\text{acad}}_{s,t}\right) \text{Nutr}_t^{\gamma_n} P^{\text{Y}}_{s,t}$$

$$T_{s,t+1} = (1 - \Delta t \cdot (\delta_T - \alpha^{\text{ret}}_s(\Lambda^{\text{league}}_{s,t}))) T_{s,t} + \Delta t \cdot \sigma_{s,2} \left(1 + \alpha^{\text{qual}}_s(\Lambda^{\text{league}}_{s,t})\right) c^{\text{coach}}_{s,t}{}^{\gamma_c} P^{\text{J}}_{s,t}$$

- Nutr_t is the youth nutrition/stunting index from the Ration and HH food consumption block.
- Λ^acad_{s,t} is sports-school/hostel investment. c^coach_{s,t} is coaching intensity.

### 4.3 League structures

Dated lever Λ^league_{s,t} ∈ {0 (amateur/institutional), 1 (semi-pro), 2 (professional)}. Higher tiers:
- lower elite dropout: α^ret_s ∈ {0, 0.03, 0.06} yr⁻¹;
- raise skill conversion: α^qual_s ∈ {0, 0.20, 0.45};
- require a minimum club payroll funded by attendance/broadcast revenue or public/corporate subsidy. If clubs run deficits, the league tier downgrades unless bailed out.

### 4.4 International results as draws from the talent stock

**Not in the raw file.** The heading is followed directly by 4.5 (see scout notes).

### 4.5 Spending and attendance

Monthly stadium attendance A^att_{s,t} scales with urban population, discretionary HH income, league tier multiplier L^tier_{s,t} and trailing 12-month win rate w̄_{s,t}:

$$A^{\text{att}}_{s,t} = A_{s,0} \left(\frac{N^{\text{urb}}_t}{N^{\text{urb}}_0}\right) \left(\frac{y^{\text{disp}}_t}{y^{\text{disp}}_0}\right)^{\eta_a} L^{\text{tier}}_{s,t} (0.6 + 0.8 \bar{w}_{s,t})$$

- Ticket and broadcast revenue: Rev^sport_{s,t} = p^tkt_{s,t} A^att_{s,t}, flowing H → F_serv/clubs.
- Public sports spending Λ^{sport,pub}_t flows G → F_const (stadia) and G → H_coach/ath (stipends and salaries).
- Club payrolls flow F_serv/clubs → H.

### 4.6 Sport: parameters, stability, links, calibration

**Parameters and sources**

| Parameter | Value / range | Source / basis |
|---|---|---|
| Baseline youth participation p̄_s (1961) | Football 14%, athletics 11%, volleyball 9%, cricket 3% | Kerala school sports and historical participation patterns |
| δ_J, δ_T (pipeline attrition) | 0.20 yr⁻¹, 0.14 yr⁻¹ | Standard 5-yr junior / 7-yr senior athletic career span |
| γ_n (nutrition elasticity of talent) | 0.45–0.60 | Anthropometric / stature-performance literature |
| g_s^world (global benchmark drift) | 0.025–0.04 yr⁻¹ | Global sports professionalisation and record progression |
| Λ^{sport,pub} (public sports budget) | 0.03% (1961) → 0.12% (1991) of GDP | State Sports Council / national sports budget shares |
| η_a (attendance income elasticity) | 0.85–1.15 | Leisure/entertainment Engel curve estimates |

**Stability**
- Pipeline decay: δ_T must strictly exceed α^ret_s(Λ^league), with at least 0.08 yr⁻¹ net retirement, so T_{s,t} cannot grow without fresh youth inflow.
- Budget constraint: club wage bills are capped at (Rev^sport_{s,t} + Subsidy_{s,t}), preventing unbounded private debt in the SFC ledger.

**Links to core engine**
- Inputs: youth age cohorts and secondary enrolment (Demography); youth nutrition index (Ration/Consumption); urban population (Urban engine); HH discretionary income (450 HH cells); public budget allocation.
- Outputs: sports services GDP and stadium construction demand (Production/Ledger); youth fitness and minor morbidity reduction (Demography); national pride pulse (Political Sentiment).

**Calibration, 1961–1991 (scaled kingdom baseline)**

| Indicator | 1961 | 1971 | 1981 | 1991 |
|---|---|---|---|---|
| Youth active participation (all 4 sports, % ages 10–19) | 28% | 34% | 41% | 46% |
| Sport share of youth participation (Foot / Ath / Vol / Cric) | 38 / 30 / 24 / 8% | 36 / 29 / 24 / 11% | 33 / 28 / 22 / 17% | 29 / 26 / 20 / 25% |
| Public + club sports expenditure (% of GDP) | 0.04% | 0.07% | 0.11% | 0.16% |
| Annual paid league attendance (millions) | 1.1 | 2.4 | 4.2 | 6.8 |
| Continental athletics medals per Games cycle (expected) | 1.8 | 3.2 | 5.5 | 7.8 |

**Indicators an encyclopaedia would cite**
- Youth sports participation rate (% of ages 10–19) and participation share by discipline (football, athletics, volleyball, cricket).
- Public and private sports expenditure as % of GDP; standardised sports facilities per 100,000 youth.
- Domestic league professionalism tier by sport; total annual paid attendance (millions).
- International competitive ranking index by sport (football, volleyball, cricket); expected and realised continental and global athletics medal tally per cycle.

## Scout notes

- **Fishery contradiction:** with r_f = 0.55 and K0 = 1.65 Mt, MSY = r·K/4 ≈ 0.23 Mt/yr, below every calibrated landing figure (380–690 kt), and K also shrinks with wetlands. Check before use.
- **Slot conflicts:** Slot 7 is claimed by science, sport and (in the justice text) "Investment Expectations". Slot 5 is the Plan Gate in environment and science, but justice describes Slots 3–5 as production, wages and household income.
- **International results (§4.4):** the Neon heading is followed directly by the attendance equation, so the draw model is absent from the raw file. Possibly an extraction gap; recheck the share before concluding Neon did not answer. g_s^world is in the sport table with no equation using it.
- **Labelling:** p̄_s is called a baseline but is used as a ceiling (consistent with the 1961 calibration only if sigmoid ≈ 0.75). m_0 = 1.5%/yr against a calibrated 1.2% brain-drain rate in 1961 implies Λ^emig,ctrl ≈ 0.2 at baseline. Public sport spend (0.03→0.12%) and the calibration row (0.04→0.16%, public + club) use different bases.
- **Missing values or definitions:** hydro coefficients a_0–a_4 and the tolerance Λ^dam,tol have no values; the sport b, σ and θ terms, and most justice terms (κ_civ, γ_civ, φ_c, p̄_c, ρ_0, w_1–w_3), have none. E^art and τ^abate are undefined.
- **No spending equation:** police and judicial spending has a target lever, ledger flows and a budget-share calibration row, but no spending equation.
- **Sources to check (flag only):** Doing Business spreads applied to 1960s–80s; CMFRI post-1988 assessments used for 1961 calibration; Chattopadhyay (1985); the Kerala Land Reforms Act 1969 citation for tribunal filings (check the Act year); the court pendency series (145k → 760k) and 1961 trawler and landing figures are unverified.
- **Calibration vs equation:** total R&D 0.72% (1991) against a public-only lever of 0.65% is consistent only if private R&D fills the gap. Check the basis when used.
