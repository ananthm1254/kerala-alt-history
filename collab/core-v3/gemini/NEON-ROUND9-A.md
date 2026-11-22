# Neon answer, round 9 A: infrastructure engine (2026-11-22)

Source: Gemini Neon (deeper analysis), https://share.gemini.google/lSCwmRX56hG0 (prompt A in `PROMPTS-ROUND9.md`). Condensed by the scout (Haiku) from `raw/neon-round9-A.txt`. Equations, parameter values, ranges, sources, stability conditions, monthly slots and calibration figures are copied as given. Chatter and repeated prompt text are dropped. Doubtful points are in the scout notes at the end.

## 0. Monthly slot order and indexing

Indices: taluk k in {1..80}, asset class a, production sector s in {1..13}, month t >= 1 (t = 0 is December 1961, the baseline). Every policy, tariff or technical coefficient is a dated lever θ(t) with a 1961 anchor θ_0. Plain run: stochastic terms take their analytical expectations. Ensemble runs draw from the stated distributions with a seeded RNG per run.

Slot order in the monthly tick:
1. **Exogenous climate and external prices.** Monsoon anomaly R_{k,t} and reservoir inflow I_{h,t} realised; grid export tariff p^exp_t and world capital-goods FX prices updated.
2. **Infrastructure operations (pre-production).** Hydro dispatch and reservoir mass balance give E^avail_t and taluk rationing ratios ρ^pow_{k,s,t}. Transport graph update gives τ_{k,k',t} and port queue Q^port_{p,t}. Irrigation delivery gives A^eff_{k,t}. Piped-water coverage gives morbidity and mortality modifiers for the Cohort Demography Kernel.
3. **Production and urban engines.** 13 sectors produce, capped by ρ^pow, A^eff and τ. The urban engine updates land use and density.
4. **Markets, rationing and household accounts.** Inter-taluk clearing bounded by τ; ration distribution; 450-cell household expenditure including utility bills and user charges.
5. **Plan and project gate.** Treasury and utility budgets close; FX, engineering skills and capital finance are rationed across queued projects.
6. **Accumulation and maintenance (post-production).** Maintenance applied; depreciation and under-maintenance decay run; active projects advance; completed projects step up K_{a,k,t+1}.
7. **SFC ledger closure.** All flows reconcile to zero net error.
8. **Political sentiment and elections.** Power cuts, road quality, water access and dam-displacement indicators feed the Political Sentiment and Election Engine.

## 1. Physical stocks by taluk

### 1.1 Unified stock, maintenance and effective capacity law

For any stock K_{a,k,t} (asset a in taluk k), the required monthly maintenance in current money is
M*_{a,k,t} = ω*_a · c_{a,1961} · P^cap_t · K_{a,k,t}, with P^cap_{1961} = 1 (P^cap is the domestic construction and capital price index).

Maintenance adequacy: μ_{a,k,t} = min(1, M^actual_{a,k,t} / M*_{a,k,t}) in [0, 1].

When μ < 1 two penalties apply:
- (i) accelerated depreciation: δ_{a,k,t} = δ^0_a [1 + ψ_a (1 − μ_{a,k,t})^{γ_a}], with γ_a = 1.5 for every asset class;
- (ii) loss of service quality through a condition index q_{a,k,t} in [q_{min,a}, 1]:
  q_{a,k,t+1} = clip( q_{a,k,t} − α^deg_a (1 − μ_{a,k,t}) + α^rep_a max(0, μ^rehab_{a,k,t} − 1), q_{min,a}, 1 ).

Stock update: K_{a,k,t+1} = K_{a,k,t} (1 − δ_{a,k,t}) + ΔK^comp_{a,k,t}.
Effective capacity: K^eff_{a,k,t} = q_{a,k,t} K_{a,k,t}.
Backlog rehabilitation (μ^rehab > 1) restores q at 1.5 to 2.5 times the unit cost of routine maintenance.

### 1.2 Asset-specific state equations

**A. Power (grid-pooled generation, taluk distribution)**

- *Hydro capacity and reservoir.* Installed hydro in taluk k is K^hyd_{k,t} (MW), linked to active storage S_{h,t} (million cubic metres, MCM), converted to GWh-equivalent by head factor η_h.
- *Inflow:* I_{h,t} = Ī_{h,m(t)} (1 + β^rain_h R_{k(h),t}), where m(t) in {1..12} gives the bimodal monsoon. Shares of annual inflow: SW monsoon Jun–Sep about 65–70%; NE monsoon Oct–Nov about 15–20%; dry season Dec–May about 10–15%.
- *Storage:* S_{h,t+1} = min( S^max_h, max( S^dead_h, S_{h,t} + I_{h,t} − D_{h,t} − ν^evap_{m(t)} S_{h,t} ) ).
- *Spillage:* Spill_{h,t} = max(0, S_{h,t} + I_{h,t} − D_{h,t} − ν^evap_{m(t)} S_{h,t} − S^max_h).
- *Monthly generation (GWh):* G^hyd_{h,t} = min( 0.730 · CF^max_h · q^pow_{h,t} K^hyd_{h,t} , η_h (S_{h,t} + I_{h,t} − S^dead_h) · θ^rule_{m(t)} ), where 0.730 = 730 h / 1000 and θ^rule_{m(t)} in (0, 1] is the utility's dated dry-season drawdown rule curve (conserving head for Feb–May).
- *Thermal backup* K^th_{k,t} is optional. It generates at a higher, FX-linked fuel cost when hydro falls short.
- *Grid and T&D losses.* Grid stock K^grid_{k,t} (circuit-km of HT/LT lines and substation MVA). System T&D loss rate l^TD_t in [0.10, 0.35]:
  l^TD_t = l_0 + β_1 s^LT_t + β_2 (1 − q^grid_t) + β_3 max(0, G^tot_t / K^sub_t − 0.85),
  where s^LT is the rural LT line share.
- *Net deliverable energy:* E^net_t = (1 − l^TD_t) Σ_h G^hyd_{h,t} + E^th_t + E^imp_t − E^exp_t.
- *Rural electrification.* Share of villages electrified v^elec_{k,t} in [0, 1]:
  v^elec_{k,t} = 1 − exp( −λ^elec K^LT_{k,t} / N^vil_k ).
  Household connection within electrified villages follows a logistic adoption curve driven by cell income and the connection fee (no equation given).

**B. Roads by class**

- Three classes per taluk: r = 1 arterial/trunk; r = 2 district/secondary; r = 3 rural/feeder.
- Stocks: total length K^rd_{r,k,t} (km) and surfaced share σ^surf_{r,k,t} in [0, 1].
- Upgrading unsurfaced to surfaced changes σ^surf and leaves total km unchanged.
- Monsoon decay: during heavy rain (R_{k,t} > 0), pothole and washout decay in q^rd_{r,k,t} is multiplied by (1 + 0.5 max(0, R_{k,t})).

**C. Rail**

- Route-km K^rail_{k,t}, in broad-gauge equivalent capacity. Meter-gauge links carry a break-of-gauge penalty τ^bog.
- Traffic capacity T^cap_{k,t} (million net tonne-km per month) scales with route-km, a doubling/signalling factor, and locomotive and wagon stock (a shared national pool).

**D. Ports**

- Major deep-water port(s) p in P^maj (anchored at the central estuary) and minor lighterage ports p in P^min (coastal taluks).
- Effective handling capacity (thousand tonnes per month):
  K^port,eff_{p,t} = q^port_{p,t} K^port_{p,t} · I^monsoon_{p,m(t)}.
  I^monsoon = 1 for major all-weather ports; 0.15 to 0.25 in Jun–Sep for minor open-roadstead ports.
- Dredging under-maintenance causes siltation (α^deg), which cuts draft and berth throughput.

**E. Irrigation**

Four source stocks in taluk k, in thousand hectares of net irrigated area (NIA_{i,k,t}), i in {canal, tank, well, lift}:
- *Canal:* public major and medium gravity projects. High lag, high reliability in normal monsoons; vulnerable to siltation and tail-end loss when q^canal < 1.
- *Tank:* traditional surface storage. Effective area scales with the monsoon anomaly: (1 + β^tank R_{k,t}).
- *Well (dug or tube):* private capital; short lag; needs electricity or diesel; capped by the taluk groundwater ceiling Ā^gw_k.
- *Lift (river or backwater):* public or cooperative electric or diesel pumps; coupled to power rationing ρ^pow_{k,agr,t}.
- *Gross irrigated area:* GIA_{k,t} = Σ_i κ_{i,k,t} NIA^eff_{i,k,t}, with cropping-intensity multiplier κ in [1.0, 2.2] for multi-season paddy and garden watering.

**F. Piped water**

- Treatment and distribution capacity K^wat_{k,t} (MLD, million litres a day), split between urban and rural settlements in taluk k.
- Effective coverage: c^wat_{k,t} = min( 1, K^wat,eff_{k,t} (1 − l^wat_{k,t}) / (d^norm Pop_{k,t}) ). Non-revenue loss l^wat rises linearly with (1 − q^wat).

**G. Telephones**

- Exchange capacity K^tel_{k,t} (direct exchange lines, DELs) and working connections:
  N^tel_{k,t} = min( D^tel_{k,t}, 0.90 K^tel,eff_{k,t} ).
- Waiting list: W^tel_{k,t} = max(0, D^tel_{k,t} − N^tel_{k,t}). This is a visible urban-commercial rationing indicator.

### 1.3 Parameter table (1961 real prices, monthly rates)

Currency: 1961 rupees. Ranges follow the Indian Third and Fourth Five-Year Plan norms, Kerala State Planning Board and KSEB accounts, and CWPC schedules. The header says "monthly rates", but the deprecation and O&M columns are labelled annual (see scout notes).

| Asset (a) | Unit | Lag τ_a (months) | 1961 unit cost c_{a,1961} (₹) | FX share φ^FX_a | Annual deprec. 12δ^0_a | Annual O&M 12ω*_a | Shortfall penalty ψ_a (γ_a = 1.5) | Source |
|---|---|---|---|---|---|---|---|---|
| Hydro power | 1 MW | 60–108 | 1.4M – 2.2M | 0.30–0.45 | 0.020 | 0.015 | 2.0 | CWPC / KSEB 1960s projects |
| HT/LT grid | 100 ckt-km | 12–24 | 0.6M – 1.4M | 0.15–0.25 | 0.030 | 0.025 | 3.0 | KSEB / REC norms |
| Arterial road | 1 km (surfaced) | 18–36 | 90k – 150k | 0.05–0.10 | 0.035 | 0.040 | 4.5 | IRC / Kerala PWD schedules |
| District road | 1 km (surfaced) | 12–24 | 45k – 80k | 0.02–0.05 | 0.045 | 0.045 | 5.0 | IRC / Kerala PWD schedules |
| Rural road | 1 km (unsurfaced) | 6–12 | 12k – 25k | 0.00 | 0.060 | 0.050 | 5.5 | Panchayat / block norms |
| Rail (BG) | 1 route-km | 36–60 | 0.8M – 1.5M | 0.20–0.35 | 0.025 | 0.035 | 3.5 | Indian Railways Third Plan |
| Major port | 100k t/yr capacity | 36–72 | 4.0M – 7.5M | 0.35–0.50 | 0.030 | 0.030 | 3.0 | Cochin Port Trust norms |
| Minor port | 100k t/yr capacity | 12–24 | 0.6M – 1.2M | 0.10–0.20 | 0.040 | 0.045 | 4.0 | Kerala Port Department |
| Canal irrigation | 1,000 ha NIA | 48–96 | 1.5M – 2.8M | 0.05–0.10 | 0.020 | 0.020 | 3.5 | Third and Fourth Plan major irrigation |
| Tank / lift | 1,000 ha NIA | 12–24 | 0.4M – 0.9M | 0.05–0.15 | 0.040 | 0.035 | 3.5 | Minor irrigation norms |
| Well (private) | 1,000 ha NIA | 3–6 | 0.5M – 0.8M | 0.00–0.05 | 0.050 | 0.030 | 2.5 | ARDC / land development bank |
| Piped water | 1 MLD | 18–36 | 0.35M – 0.65M | 0.15–0.25 | 0.030 | 0.035 | 3.5 | PHE Department / WHO 1960s |
| Telephones | 1,000 DELs | 18–36 | 2.0M – 3.5M | 0.40–0.55 | 0.050 | 0.040 | 3.0 | P&T Department, Third Plan |

## 2. The build process and project gate

### 2.1 Project pipeline and gate rationing

Each approved project p has state (a_p, k_p, K̄_p, C^rem_{p,t}, τ^rem_{p,t}, W_{p,t}): target capacity, remaining real cost, remaining months, and accumulated real work-in-progress.

Gated demands in month t:
- Domestic finance: F^req_{p,t} = (1 − φ^FX_{a_p}) (C^rem_{p,t} / τ^rem_{p,t}) P^cap_t
- Foreign exchange: FX^req_{p,t} = φ^FX_{a_p} (C^rem_{p,t} / τ^rem_{p,t}) P^imp_t
- Skills (engineers and skilled artisans): L^req_{p,t} = σ_{a_p} (C^rem_{p,t} / τ^rem_{p,t})

The gate allocates rations (r^fin, r^FX, r^skl) in [0, 1]^3 by the Plan's dated priority weights. Progress is Leontief-constrained by the tightest bottleneck:
- v_{p,t} = min( r^fin_{p,t}, r^FX_{p,t}, r^skl_{p,t} )
- ΔW_{p,t} = v_{p,t} C^rem_{p,t} / τ^rem_{p,t}
- Effective time advances by v_{p,t} months. A 50% FX cut therefore stretches the remaining schedule by 2 times.

### 2.2 Commissioning rule

- **Lumpy projects** (hydro stations, major port berths, rail links, water treatment plants, telephone exchanges): zero capacity is added while W_{p,t} < C^tot_{p,t}. On completion (W ≥ C^tot) the full unit steps into stock: ΔK^comp_{a,k,t} = K̄_p. Staged hydro projects are separate sequential stages p_1, p_2.
- **Divisible programmes** (rural roads, LT electrification, private wells, minor irrigation): output commissions continuously, ΔK^comp_{a,k,t} = ΔW_{p,t} / c_{a,1961}, once a minimum mobilisation lag τ^min_a has elapsed.

### 2.3 Cost overruns and delay hazards

Hazard per active project-month:
λ_{p,t} = λ^0_a (1 + θ^scale ln(K̄_p / K̄^ref_a)) (1 + θ^mon max(0, R_{k,t})) (1 + θ^lab Strike_{k,t}).
Covers geological surprises, contractor failure, labour strikes and monsoon washouts.

- **Ensemble run:** draw Z_{p,t} ~ Bernoulli(λ_{p,t}). If Z = 1, remaining time extends by Δτ ~ Geometric(1/d_a), and remaining real cost rises by ΔC^rem = ξ_a C^rem_{p,t}, with ξ_a ~ LogNormal(μ_ξ, σ_ξ).
- **Plain run (expected drift per month):** τ^rem decrements by (v − λ d̄_a), floored at 0.1 v unless halted. C^rem inflates by λ E[ξ_a] C^rem.

### 2.4 Finite hydro sites and environmental opposition

- The Western Ghats hold a finite ordered catalogue of H hydro sites (h = 1..H), covering Travancore-Cochin-Malabar basins and South Canara ghat basins. Technical potential is about 3,100 to 3,400 MW at 60% load factor for the 1.35 times territory.
- Each site has: potential capacity K̄_h (MW); firm power ratio FPC_h / K̄_h in [0.35, 0.65]; unit cost c_h, rising along the supply curve as prime high-head sites run out; submerged forest and biodiversity area F_h (ha); displaced households N^disp_h.

Opposition index O_{h,t} in [0, 1]:
O_{h,t} = sigmoid( α_0 + α_1 ln(1 + F_h) + α_2 ln(1 + N^disp_h) + α_3 Lit_t + α_4 EnvPol_t ).
Lit_t is adult literacy from Demography. EnvPol_t is a dated lever for statutory protection and civil-society mobilisation, from the late 1970s.

Two channels:
- **Hazard and cost:** λ_{p,t} is multiplied by (1 + θ^opp O_{h,t}); rehabilitation compensation c^rehab_t N^disp_h is added to project capital cost.
- **Moratorium gate:** if O_{h,t} exceeds the threshold Ō(Coalition_t) set by the ruling coalition in the Political Engine, the site is blocked at the Project Gate. The Plan then turns to thermal, imported power or higher-cost run-of-river sites.

## 3. Real-economy effects (measured against the 1961 baseline)

All multipliers are normalised so that M_{a,k,0} = 1.0 at t = 0.

### 3.1 Power to manufacturing capacity and pump and machine diffusion

- **Short run:** Y^act_{s,k,t} = Y^pot_{s,k,t} [ (1 − ω^elec_s) + ω^elec_s ρ^pow_{k,s,t} ], where e_{s,t} is kWh per real rupee of output and ω^elec_s in [0, 1] is the electricity-dependent share.
  - ω^elec: about 0.85 to 0.95 for heavy, chemical and metals; 0.50 to 0.70 for light manufacturing and agro-processing; 0.10 to 0.25 for traditional and handloom.
- **Long run (Bass/logistic diffusion):** adoption share u^mach_{k,t} of electric pumpsets and small power-driven workshops (hullers, oil mills, powerlooms):
  Δu^mach_{k,t} = β^diff u^mach_{k,t} ( v^elec_{k,t} u^max_k − u^mach_{k,t} ) (ρ̄^pow_{k,t})^2 (p^diesel_t / p^elec_{agr,t})^{ε_sub},
  with ρ̄^pow the 12-month moving average of reliability. Chronic cuts (ρ̄^pow < 0.8) stall private mechanisation even where lines exist.

### 3.2 Roads and rail to transport costs and market integration

- **Edge cost** on an 80 × 80 taluk graph between adjacent taluks (k, k'):
  c^edge_{k,k',t} = d_{k,k'} · min( c^rd_0 cong^rd_{k,t} / ( q^rd_{k,t} [1 + θ^surf σ^surf_{k,t} + θ^art s^art_{k,t}] ), c^rail_0 cong^rail_t / q^rail_{k,t} + τ^bog_{k,k'} ).
- **Generalised cost** τ_{k,k',t} (₹ per tonne) by Dijkstra or Floyd–Warshall, whenever stocks change materially or quarterly.
- **Price band (arbitrage):** |P_{g,k,t} − P_{g,k',t}| ≤ τ_{k,k',t} + margin_{g,t}, for tradable farm and manufactured goods.
- Lower τ narrows the coefficient of variation of rice, coconut and rubber prices across taluks. It raises farm-gate prices in hinterland, Malabar and South Canara taluks, and widens the market for urban manufacturing.

### 3.3 Irrigation to rice yields and second crops

- **Paddy yield:** y^rice_{k,t} = y^rain_{k,0} (1 + θ^rain R_{k,t}) [ 1 + φ^irr_t NIA^eff_{k,t} / NSA_{k,t} ], with φ^irr_t in [0.35, 0.55]. φ rises modestly after 1966 as high-yielding varieties enter.
- **Cropping intensity** (second and third crops, Mundakan and Punja paddy):
  CI_{k,t} = CI_{k,1961} + β^CI ( NIA^assured_{k,t} / NSA_{k,t} − NIA^assured_{k,1961} / NSA_{k,1961} ).
  Assured irrigation is canal plus well plus lift.

### 3.4 Piped water to health and demography

- Under-5 mortality: m^u5_{k,t} = m^u5_{k,1961} exp( −γ^wat (c^wat_{k,t} − c^wat_{k,1961}) ) M^other health_{k,t}, with γ^wat in [0.20, 0.35].
- A 50-point rise in safe-water coverage lowers waterborne-sensitive under-5 mortality by about 10 to 16%.
- Adult sick-days lost fall by 0.5 γ^wat Δc^wat.

### 3.5 Congestion and shortages as rationing

- **Power cuts (priority rationing):** when E^dem_t > E^net_t, the utility applies dated statutory tiers, not spot prices:
  - priority 1: essential services and traction, protected up to 95%;
  - priority 2: domestic and commercial, voltage brownouts and load-shedding;
  - priority 3: HT/EHT energy-intensive industry and agriculture, formal cuts of 25 to 100%. Historical examples: Kerala 1965–66 and 1983–88.
- Result: ρ^pow_{k,s,t} = E^alloc_{k,s,t} / E^dem_{k,s,t} in [0, 1]. It enters production and feeds voter dissatisfaction.
- **Port congestion (M/M/1-style):** W^ship_{p,t} = W_0 + κ^port / max(0.05, 1 − V^port_{p,t} / K^port,eff_{p,t}). Excess waiting adds an ad-valorem demurrage surcharge to prices and delays FX receipts by floor(W^ship / 30) months.
- **Road congestion** (Bureau of Public Roads form): cong^rd_{k,t} = 1 + 0.15 (Traffic_{k,t} / K^rd,eff_{k,t})^4. It raises fuel use and wear per km.

## 4. Stock-flow-consistent money flows

Institutional sectors: households (H); firms (F, 13 sectors); state electricity utility (U); public transport, port and telecom enterprises (E); state treasury (G); banking and central bank (B); rest of world and India (RoW).

### 4.1 State electricity utility (U)

- **Operating revenue:** Rev^U_t = Σ_{c in {dom, com, agr, LT, HT}} p^tar_{c,t} E^sold_{c,t} + p^exp_t E^exp_t e^FX_t.
  - p^tar are dated block tariffs. They can cross-subsidise domestic and agricultural users from HT industry, or the reverse, as a policy lever.
  - E^exp is surplus power sold to India (Tamil Nadu and Karnataka grids).
- **Operating outflows:** Cost^U_t = W^U_t + M^actual_{pow,t} + Fuel^th_t + Int^U_t + ImpPower_t.
  - Wages go to households. Maintenance goes to construction and machinery. Interest Int^U_t = r^debt_t D^U_t goes to treasury and banks.
- **Balance:** Surplus^U_t = Rev^U_t − Cost^U_t − CapEx^U_t.
- A deficit is closed explicitly by either (a) a treasury subvention Sub^{G→U}_t charged to the state budget, or (b) new utility debt ΔD^U_t bought by treasury or banks. No unbacked cash is created.

### 4.2 User charges, capital heads, FX and exports

| Flow item | Paying sector | Receiving sector | Ledger treatment and dated lever |
|---|---|---|---|
| Electricity tariffs | H, F | U | Metered billed energy × (1 − theft_t) × dated tariff schedule |
| Power sold to India | RoW (India) | U (₹) / B (FX) | Surplus E^exp_t = max(0, E^net_t − E^dem_t); credits FX reserve R^FX_t; B credits U's domestic account |
| Water and irrigation cess | H, F (agr) | G | Per-connection fee plus per-ha canal and lift cess; collection efficiency η^coll_t in [0.4, 0.95] |
| Port dues, rail fares, telecom | H, F, RoW | E | Traffic volume × dated user tariff; net operating surplus remitted to G |
| Road user levies | H, F | G | Motor vehicle tax plus fuel excise surcharge; earmarked share θ^trd funds PWD maintenance |
| Public capex (domestic) | G, U, E | F (construction, machinery) | Disbursed only for gated progress v_{p,t} F^req_{p,t}; creates a capital asset on the G/U/E balance sheet |
| Private irrigation capex | H (farm cells) | F (construction, machinery) | Financed from household savings or agricultural credit from B |
| Imported equipment | G, U, E | RoW (via B) | v_{p,t} FX^req_{p,t} debits official FX reserves R^FX_t and domestic deposits of G/U/E at the same time |

**SFC identity check (every tick):** Σ_{j in {H, F, U, E, G, B, RoW}} (Sources_{j,t} − Uses_{j,t} − ΔNetFinancialAssets_{j,t}) ≡ 0.

## 5. Calibration for Kerala, 1961–1991

Historical real benchmarks from the State Planning Board Economic Reviews, KSEB (Kannan and Pillai), and Census and PWD. The 1961 polity baseline is 1.35 times the territory. Targets are ranges.

| Indicator | 1960–61 | 1970–71 | 1980–81 | 1990–91 | 1961 polity baseline (1.35×) | 1991 polity target range |
|---|---|---|---|---|---|---|
| Population (millions) | 16.90 | 21.35 | 25.45 | 29.10 | 22.8 | 38.5 – 40.0 |
| Installed power (MW) | 148 | 547 | 1,012 | 1,477 | 185 – 200 | 1,950 – 2,250 |
| Gross generation (GWh/yr) | 582 | 2,126 | 5,242 | 5,491 | 750 – 820 | 7,400 – 8,800 |
| Per-capita consumption (kWh/yr) | 30 | 76 | 112 | 183 | 31 – 34 | 180 – 225 |
| Total road length ('000 km) | 21.5 | 58.0 | 94.1 | 135.7 | 29.5 – 32.0 | 175 – 190 |
| Surfaced road share (%) | 38% | 34% | 26% | 29% | 37% – 40% | 30% – 42% |
| Net irrigated area ('000 ha) | 256 | 302 | 238 | 333 | 365 – 390 | 470 – 530 |
| Gross irrigated area ('000 ha) | 356 | 428 | 381 | 385 | 495 – 530 | 550 – 650 |
| Villages electrified (%) | 48% | 76% | 100% (1979) | 100% | 44% – 48% | 98% – 100% |

Historical regimes to reproduce endogenously, not hard-coded:
- **1962–66 firm power deficit:** load growth outruns hydro commissioning, causing cuts until large mid-1960s hydro comes online.
- **1976–82 hydro surplus and export window:** a flagship high-head project creates a temporary surplus. Up to 35 to 45% of sales go to neighbouring Indian states.
- **1983–91 investment inertia and drought:** environmental opposition, delays and under-investment in firm capacity meet the 1982–83 and 1986–87 monsoon failures. The system flips from net exporter to rationed deficit.
- **Road density versus surface quality:** rapid unsurfaced rural and panchayat road expansion lifts total km and temporarily lowers the surfaced share.

## 6. Stability, indicators and failure modes

### 6.1 Numerical and economic stability conditions

- **Non-negativity and step bound:** δ_{a,k,t} < 0.05, which requires ψ_a δ^0_a < 0.04, so no stock collapses in a year of zero maintenance.
- **Reservoir conservation:** S^dead_h ≥ 0 and θ^rule_{m(t)} ≤ 1. Enforce S_{h,t+1} in [S^dead_h, S^max_h] every tick.
- **Arbitrage convergence:** spatial price adjustment speed η^arb ≤ 0.5 per month. This avoids cobweb cycles in taluk prices when a road or rail link opens.
- **Utility solvency bound:** if utility debt over GSDP exceeds a dated ceiling (e.g. 15%), or interest exceeds 50% of operating revenue, trigger a policy signal (tariff revision or capex freeze) rather than unbounded debt growth.
- **T&D loss ceiling:** clamp l^TD_t ≤ 0.45, to prevent a loss spiral (losses cut revenue, cut maintenance, raise losses).

### 6.2 Encyclopaedia output indicators (no generated names)

- **Power:** installed hydro and thermal (MW); firm capacity (MW); annual generation (GWh); T&D loss (%); per-capita consumption (kWh/yr); villages electrified (%); power-cut index (hours a month, or % HT curtailment); net power exports (GWh and FX earned).
- **Transport:** road density (km per 100 km²); surfaced share (%); rail route-km; freight tonnage, rail vs road share; major and minor port throughput (MT/yr); average ship turnaround (days); inter-taluk rice price dispersion (CV %).
- **Water, irrigation, telecom:** net and gross irrigated area by source ('000 ha and % of NSA and GCA); piped-water coverage (% urban, % rural); working lines per 1,000 population; telephone waiting-list ratio.
- **Finance:** infrastructure capex (% of GSDP); maintenance adequacy ratio μ̄_t; utility operating ratio (cost over revenue); infrastructure FX absorption (% of the FX budget).

### 6.3 Failure modes and what not to hard-wire

Common failure modes:
- **"Free maintenance" mirage:** treating public capex as permanent stock without enforcing M*. The model then over-builds roads and canals that never decay, inflating long-run GDP.
- **Nameplate versus firm power:** multiplying installed MW by a flat capacity factor hides the core vulnerability, which is monsoon seasonality and dry-season (March–May) storage exhaustion.
- **Instant stock jumps:** omitting the construction pipeline W_{p,t} and the project gate lets the state solve a 1983 drought by buying a dam in 1984.
- **Double-counted capital goods:** paying for infrastructure capex without debiting the construction and machinery sector and the FX reserve creates phantom growth with no inflation or balance-of-payments strain.

What the engine must not hard-wire:
- the 1983 power crisis, or the 1979 date for 100% village electrification. Both must emerge from Plan allocations, the hydro site queue, monsoon draws and opposition parameters;
- a permanent hydro-only grid. Allow the Plan to choose thermal, diesel or cross-border imports if opposition blocks ghat sites or firm capacity lags load growth;
- fixed inter-taluk trade patterns. Let τ_{k,k',t} redirect produce between major and minor ports or overland rail as links are upgraded;
- tariff subsidies or utility deficits. Keep tariff blocks, collection efficiency and subvention rules as dated levers, so alternative fiscal regimes can be tested.

## Scout notes

- **Stability bound contradicts the table.** The rural road δ^0 is 0.060, above the stated δ < 0.05 limit even at μ = 1. Several rows also break ψ δ^0 < 0.04 (rural road 0.33, arterial 0.16, district 0.23). Check how the bound is meant to apply.
- **Monthly and annual rates are mixed.** Section 1.3 says "monthly rates" but the columns are "annual" (12δ, 12ω). The update K(1 − δ) runs monthly. Confirm which one the table holds.
- **T&D losses versus the per-capita target.** 1990–91 generation of 5,491 GWh over 29.1 M people is about 189 kWh a head, against 183 consumed. That implies almost no loss, while l^TD is in [0.10, 0.35]. The 1991 targets show the same pattern (7,400–8,800 GWh over 38.5–40 M is about 185–230 kWh a head).
- **Irrigated area falls.** NIA goes from 302 to 238 ('000 ha) and GIA from 428 to 381 between 1970–71 and 1980–81. Check whether this fall is intended.
- **Many coefficients have no value or range.** These include l_0, β_1–β_3 (T&D); λ^elec, β^diff, ε_sub; θ^surf, θ^art, c^rd_0, c^rail_0; α_0–α_4 (opposition); λ^0_a, θ^scale, θ^mon, θ^lab, θ^opp, d_a, ξ; κ^port, W_0; β^CI, β^tank, θ^rain; σ_a (skills), d^norm, and the theft rate.
- **Hydro potential units.** "3,100–3,400 MW at 60% load factor" mixes capacity and energy, so it is unclear what the figure is.
- **Minor ports.** The text says they operate "only" in Oct–May, but gives a non-zero factor (0.15–0.25) for Jun–Sep. The port cost is per 100k t/yr of capacity, while K^port is in thousand tonnes a month. Check the units.
- **Prompt items not answered.** No equation for the household connection logistic. Rail traffic is given only as capacity, not as traffic flows. The thermal or diesel backup has no unit cost row. The 1976–82 export share of 35–45% of sales is high, so check it.
