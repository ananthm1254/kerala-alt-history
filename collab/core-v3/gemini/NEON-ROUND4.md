# Neon answer, round 4: urban system engine (2026-11-22)

Source: Gemini Neon (medium), https://share.gemini.google/MckriC9sOveU (prompt 7 in PROMPTS-ROUND4.md). Condensed by Claude, with equations
and parameters copied as given. Claude's notes and the build plan are at the end.

## 1. State and agglomerations
Every taluk i carries these stocks; there are 76 taluks in 4 divisions.

| Group | Variables |
|---|---|
| People | N^u, N^r, employment L_i,s by sector (adding finance and IT), informal workers L^inf, migrant stock M_j→i |
| Land | Z^u (urban), Z^pad (paddy), Z^dry, Z^prot (protected), Z^trust (planning trust land bank), urban land price p^z |
| Housing | H^f formal and H^s informal stock, house price p^h, rents r^f and r^s, mortgages D^mort, informal housing loans D^infh |
| Infrastructure | K^wat, K^sew, K^rd, K^pwr, K^swm, K^tr (real capital), each with a quality q^k ∈ [0,1] |
| Network | edge stocks for rail and highway, port capacity K^port, travel time τ_ij on a sparse 76-node graph |
| Municipal | debt B^muni, cash, property revenue, state transfers |
| Flags | is_CT, pole_i(t) (an active Plan package), a university stock |

**Agglomerations** (annual).
- An edge (i,j) is active when both taluks are urbanised (urban share ≥ 0.25 or a census town) and the peak travel time τ_ij ≤ τ̄_comm (0.75 h, a lever).
- Connected components with 100,000 or more urban people are tracked as agglomerations, for example Greater Cochin: Kanayannur, Kochi, Aluva, Paravur, Kunnathunad.

**Effective size**, which is continuous, so there are no jumps when clusters merge:
- E_i = Σ_j (urban-sector employment_j)·exp(−λ·τ_ij);
- λ is 1.5-2.5 per hour, a half-life of 20-30 minutes;
- the own-taluk commute is τ_ii = d̄_i / v_i^intra, with d̄_i ∝ √Z^u_i.

Faster transport raises E without raising density.

## 2. Agglomeration productivity and congestion
A_i,s = A0_s(t) · (E_i/E_ref)^ε_s · (dens_i/dens_ref)^η_s · Ω_i,s · C_i^−1

**Infrastructure term.** Ω = (q^pwr)^γ · (q^wat)^γ · (MA_i/MA_ref)^γ, where:
- market access MA_i = Σ_j Y_j·τ_ij^−θ + φ_port·K^port·τ_i,port^−θ;
- θ is about 1.2.

**Congestion.** C_i = 1 + κ1·(N^u / (K^rd + ψ_tr·K^tr))^κ2. ψ_tr is 2.5-4.0, because transit carries more people per rupee of capital than roads.

| Sector | ε (size) | η (density) | Infrastructure sensitivity |
|---|---|---|---|
| IT and software (after 1990) | 0.08-0.10 | 0.03 | high: power, universities |
| Finance and higher services | 0.07-0.09 | 0.03 | high: transit, power |
| Factory industry | 0.04-0.06 | 0.01 | very high: power, port, road |
| Trade and transport | 0.03-0.05 | 0.01 | high: roads, port |
| Coir, cashew, agro-processing | 0.01-0.02 | 0 | moderate: port, water |
| Construction and public services | 0-0.01 | 0 | low |

- Congestion κ1 is 0.05-0.12 and κ2 is 1.5-2.0. Without rail or metro, the net gain from size falls to zero at about 4-6 million.
- Sources cited:
  - Chauvin et al. (2017): India's wage elasticity to density is 0.076;
  - Lall et al. (2010) and Hasan et al. (2017): 0.01-0.02 net of infrastructure deficits;
  - Ahlfeldt and Pietrostefani (2019) meta-analysis: 0.04;
  - Combes and Gobillon (2015); Ghani et al. (2014).

## 3. Growth drivers
**Firm location** (annual).
- Each sector's private investment I_s, from the firm block, is shared across taluks by a logit: s_i,s = exp(β_s·Π_i,s) / Σ_j exp(β_s·Π_j,s).
- Profitability: Π_i,s = ln A_i,s − α_w·ln w_i,s − α_z·ln p^z_i + α_pole·pole_i.
- β_s is 2-5, higher for footloose sectors (IT, factories).
- Plan and project-gate capital lands directly in the designated taluks.
- Installed capital is immobile and depreciates, so the map changes only through new investment.

**Migration** (annual; Harris-Todaro with informal absorption and networks).
- Expected income: y^exp = p^form·w^f + (1 − p^form)·w^inf.
  - p^form = min(1, (formal jobs + vacancies) / urban labour supply);
  - informal earnings fall as the informal sector crowds.
- Utility of moving from j to i: V_j→i = ln(y^exp / (P_cpi·r^ω_h)) + φ_am·ln Q^am + φ_net·ln(1 + M_j→i/N_j) − φ_dist·τ_ij.
  - ω_h, the housing share, is 0.15-0.25;
  - Q^am is a geometric mean of water, sewerage, health and education access;
  - φ_net is 0.2-0.4.
- Flow: ΔN_j→i = μ·N_j·exp(σ·V_j→i) / (Σ_k exp(σ·V_j→k) + exp(σ·(V_jj + stay cost))).
  - μ is 0.015-0.035 a year;
  - σ is 1.5-3.0.

**Growth poles.**
- `pole_package(i, t_start, t_end)` routes a dated slice of Plan money through the project gate into trust land and sheds, water, sewerage, roads, port, public housing and a planning authority (pole = 1).
- After t_end, α_pole expires. If A and MA have not caught up with wages and land costs, private investment collapses and the pole stalls as an underused estate.

**Census towns** (the Kerala continuum).
- The functional urban stock N^u is continuous and drives the economics.
- Census status uses the real three tests:
  - population ≥ 5,000;
  - density ≥ 400 per km²;
  - male non-farm work share ≥ 0.75, a lever `ct_nonag_thresh`.
- Kerala's density was already about 435 per km² in 1961 (860 in 2011), so the non-farm test binds. In-situ change (remittances, construction, trade) then produces the 2001-11 census-town wave on its own: 99 → 461 census towns, and the urban share from 25.97% to 47.72%.

## 4. Urban mechanics
All physical stocks follow K = (1 − δ/12)·K + I / P_const.

**Housing**
- Rents: r = r_−1·(D/H)^ξ_r, with ξ_r 0.02-0.06 a month.
  - Formal demand comes from households that pass the bank's LTV and debt-service tests;
  - the rest spills into informal demand.
- House price: p^h = θ_h·12r^f/(i_mort + δ_h + τ_prop) + (1 − θ_h)·(c·P_const + p^z/FAR). FAR is a dated zoning lever.
- Formal starts: φ_h·(p^h / build cost − 1)·H^f, funded by household saving and mortgages (under the bank CAR and LTV levers).
- Informal building is funded by informal credit and cash.
- Public housing (`pub_housing_budget`) is state capital spent through construction.

**Land and paddy**
- Conversion: ΔZ^u = min(Z^dry + (1 − λ_pad)·Z^pad, χ_z·Z^u·max(0, p^z/p^agri − m̄)^ν_z).
- λ_pad is the paddy-protection lever (as in the Paddy Land and Wetland Act); at 1 it blocks conversion.
- Town-planning schemes pool land: a share φ_tp of 0.25-0.40 of converted land goes to the trust at farm value. The trust sells plots at p^z and uses the land-value capture to fund roads, water and sewerage.

**Transport**
- Intra-urban speed: v = v_max / C_i.
- Transit capital by mode, with ψ_tr of 2.0 for buses, 3.2 for suburban rail and 4.0 for metro. Metro is high-capex and gated by foreign exchange and skills.
- Inter-urban: τ_ij = dist / v(highway, rail). Shortest paths are recomputed when a link is completed.

**Infrastructure**
- Quality: q^k = (K/N^u) / (K/N^u + k̄_req).
- Low quality lowers amenity (slower migration), firm TFP (power, water) and health (water, sewerage, waste).

**Municipal finance**
- Deficit = O&M + capex + interest − (τ_prop·(p^h·H^f + p^z·Z^u) + transfers + trust land sales + fees).
- It is funded by municipal bonds held by banks, capped at b̄_muni × revenue; when the cap binds, capex is rationed.

## 5. SFC links
| Flow | Counterparties | Macro link |
|---|---|---|
| Housing investment | households or developers buy construction; mortgages (bank → household) or informal loans | construction output |
| Infrastructure | state and municipalities buy construction and factory goods through the project gate | construction, factory output; imports to the BoP |
| Rents | households → households, or households → firms | taluk CPI and wage indexation |
| Land sales | asset swap, not value added (only stamp duty) | paddy area falls, so does rice capacity |
| House and land prices | revaluation account (wealth effect) | none in the income-expenditure matrix |
| A_i,s | Y_s = Σ_i A_i,s·F(K,L) | production table |
| Municipal finance | property tax, land sales, bonds | consolidated in state net lending |

## 6. City-size distribution
**Target.**
- Germany: Zipf ζ about 1.15-1.30, and the top city holds 25-35% of the top four's population.
- The contrast is Korea and Japan, with ζ below 0.9-0.95 and a capital region holding 30-45%+ of people.

**Forces towards polycentrism**, each a lever:
1. `fiscal_decent_share`: transfers to towns by population and infrastructure gap, not by where tax is raised.
2. `div_capital_dispersion`: ministries, courts and public-sector head offices spread across the four division capitals.
3. `univ_spread`: universities and technical institutes in second-tier taluks, so skills are not concentrated in one city.
4. `corridor_inv_share`: a fast north-south coastal spine (Trivandrum-Kochi-Kozhikode-Mangalore), giving market access without megacity land prices.

**Diagnostics** (annual).
- ζ by OLS of ln(rank − 0.5) on ln(pop), over agglomerations of 100,000 or more.
- Primacy ρ1 = the top agglomeration's share of the urban population.

**Guard rail without clipping.** When ρ1 > `target_primacy_cap` (for example 0.22), the government agent triggers real instruments:
- a property tax surcharge on the primate city;
- a freeze on new Plan industrial gates there, with +20% of transfers moved to second-tier cities;
- tighter green-belt and paddy protection on its fringe.

## 7. Stability and failure modes
**Stability**
- **No black hole:** ε_s + η_s < α_z·∂ln p^z/∂ln N + ∂ln C/∂ln N. This holds with κ1 ≥ 0.05 and finite land supply; the largest ε + η is about 0.13 (IT).
- **No housing cobweb:** ξ_r·φ_h·lag < 0.5, with a construction lag of at least 12 months.
- **Migration:** net out-migration is capped at 5% of a taluk a year.

| Failure | Guard rail |
|---|---|
| Primate runaway (one city above 40% of urban population) | κ2 ≥ 1.5 plus the primacy feedback |
| House price bubble (p^h/y > 15) | LTV and debt-service caps (DSR ≤ 0.40); FAR relaxation |
| Paddy collapse, leading to a rice-price spiral | λ_pad and a wetland floor Z^prot |
| Slum explosion (H^s/H > 0.6) | public housing triggered above a 0.25 slum share, if fiscal space allows |
| Municipal insolvency | debt-to-revenue cap; capex rationed first |
| Ghost growth pole | project-gate sunset; phase 2 halts if phase 1 occupancy is below 40% |

## 8. Calibration data (as given)
| Census | Kerala pop (M) | Urban % | Statutory towns | Census towns |
|---|---|---|---|---|
| 1951 | 13.55 | 13.48 | | |
| 1961 | 16.90 | 15.11 | | |
| 1971 | 21.35 | 16.24 | | |
| 1981 | 25.45 | 18.74 | | |
| 1991 | 29.10 | 26.39 | 65 | 132 |
| 2001 | 31.84 | 25.97 | 59 | 99 |
| 2011 | 33.41 | 47.72 | 59 | 461 |

South Canara (Dakshina Kannada plus Udupi):
- population 1.56 M (1961), 1.94 M (1971), 2.38 M (1981), 2.69 M (1991), 3.01 M (2001), 3.27 M (2011);
- urban share about 18% (1961) to about 42% (2011).

Urban agglomerations (thousands):

| UA | 1961 (approx.) | 1981 | 1991 | 2001 | 2011 | 2011 corporation |
|---|---|---|---|---|---|---|
| Kochi | 313 | 686 | 1,141 | 1,356 | 2,120 | 602 |
| Kozhikode | 249 | 546 | 801 | 880 | 2,028 | 609 |
| Thrissur | 105 | 170 | 275 | 330 | 1,861 | 316 |
| Thiruvananthapuram | 302 | 520 | 826 | 890 | 1,680 | 969 |
| Kannur | 120 | 220 | 464 | 498 | 1,641 | 232 |
| Kollam | 130 | 220 | 363 | 380 | 1,111 | 388 |
| Mangaluru | 170 | 306 | 426 | 539 | 620 | 489 |

The jumps from 2001 to 2011 come from census towns merging into the UAs.

**Prices and rents**
- RESIDEX (Kochi and Trivandrum, from 2007) and the RBI house price index (Kochi, from 2010-11).
- Kerala Registration fair values (2010, 2014, 2020, 2023): a coast-and-highway to highland gradient of 5:1 to 15:1.
- NSS: urban rent is about 10-15% of spending; owner-occupancy is 88-90%.
- Gulf boom: real land prices rose 6-9% a year in high-remittance decades and 2-4% otherwise.

**Zipf exponents**
- Global about 1.11; Europe above 1.2; India 1.05-1.15 (cities) and 0.85-0.95 (UAs).
- Korea 0.85-0.91; Japan 0.85-0.95; Germany 1.15-1.30.
- Germany's top four cities are about 10% of the national population; P1/P2 is about 1.9 and P1/P4 about 3.4.

**Target for the kingdom by 2025** (about 38 M people, 20-24 M urban):
- top agglomeration (for example Greater Cochin) 3.0-4.5 M, 15-20% of the urban population;
- ranks 2-5 at 1.5-3.0 M each;
- ζ 1.15-1.30 and ρ1 ≤ 0.22.

## 9. Encyclopaedia outputs
- **Tables:** `city_populations(run_id, year, agg_id, name, pop, rank, zeta, primacy)` and `taluk_urban_state(...)`.
- **Events:** NEW_CENSUS_TOWN, AGGLOMERATION_FORMED, SUBURB_ABSORBED, GROWTH_POLE_LAUNCHED, GROWTH_POLE_STALLED, RANK_FLIP.
- **Names:** a curated registry of real towns, suburbs, junctions and ports per taluk, tagged by feature (port, highway, industrial, campus). Examples: Kakkanad, Kalamassery, Tripunithura, Edappally; Beypore, Feroke; Surathkal, Panambur, Ullal, Mulki.
  - Draws are seeded by SHA256(run_id, taluk, year, event type) and weighted by feature match.

## Claude's notes
1. **Facts spot-checked against what I know:**
   - Kerala's census populations and urban shares match the benchmark file (16,903,715 in 1961).
   - The census-town counts (99 → 461) and the 400 per km² and 75% tests are right.
   - The 2011 UA figures look right.
   - The 1961 UA figures are marked approximate; use them as guides.
   - I have not checked the South Canara series or the Zipf values. Per the project rule, they are good enough as estimates.
2. **Population scale.**
   - Real Kerala plus South Canara was about 18.5 M in 1961; the kingdom has 22.89 M (world state).
   - Calibrate urban shares and city ranks, not absolute city sizes; scale UAs by the kingdom's own taluk populations.
   - Gemini's 2025 target of about 38 M is its own guess. The engine will produce its own figure.
3. **The production table stays statewide in v3.**
   - Do not build 76 production functions.
   - Each sector's TFP is multiplied by the employment-weighted mean of A_i,s / A0_s, normalised to 1 at the cutover, so the cutover is unchanged.
   - The taluk shares of sector employment come from the firm logit.
4. **The primacy guard rail must not be automatic policy.** Canon and policy belong to the user, who acts at halts. When ρ1 breaches the cap, the engine raises a halt card item that offers the instruments; it applies nothing by itself. Same for the public-housing and FAR "auto-stabilisers".
5. **Census towns at taluk level are too coarse:** a taluk is much larger than 5,000 people.
   - Give each taluk a distribution of village non-farm shares (for example a beta distribution around the taluk mean).
   - The census-town share is then the population share of villages past the thresholds. This reproduces a smooth wave.
6. **Migration replaces the legacy statewide rates.**
   - μ and σ are calibrated to the census urban shares: 15.1% in 1961, 16.3% in 1971, 18.7% in 1981, and then the 1991-2011 path.
   - Before 1973, Gulf remittances are negligible (Hydrogen round 2).
7. **New data needed** (a Hydrogen prompt later):
   - taluk areas, and the 1961 and 1971 urban populations by taluk;
   - a taluk road-distance matrix or centroids;
   - ports;
   - the real town registry by taluk.
   - Some can come from `data/politics/geography/taluks_base.csv` (2011) and the atlas build.
8. **Canon**
   - The four Second Plan centres are `pole_package` instances, dated from the canon (Rs 1,200 lakh, T-0132).
   - Generated new towns, suburbs and events are proposed canon.
   - Division capitals and any `div_capital_dispersion` choices need the user.

## Build plan (proposed; Claude)
- **U1, core** (with infrastructure step 3):
  - taluk urban and rural populations;
  - E_i on a centroid-distance graph;
  - A_i,s scaling the statewide sector TFP;
  - the firm logit;
  - Harris-Todaro migration replacing the legacy rates;
  - pole packages;
  - Zipf and primacy diagnostics.
- **U2, housing and land:** formal and informal stock, rents, prices, paddy conversion with λ_pad, mortgages and informal housing loans on the ledger, and a revaluation account.
- **U3, transport and services:** infrastructure stocks and quality, the transit mode mix, the inter-urban graph with Dijkstra, and municipal finance.
- **U4, outputs:** census-town distributions, agglomeration tracking, the event log and the name registry (proposed canon).
