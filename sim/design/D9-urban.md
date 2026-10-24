# D9. Towns, cities and urbanisation (proposed addendum, 2026-10-24)

*Status: **approved by the user 2026-10-24** (with the city identities of §4.4a). Raised by the user ("the engine also
doesn't have urban rural divisions and main city centre economic impact, urbanisation").*

## 1. What exists today (checked in the code)
| Where | What it does | Problem |
|---|---|---|
| `politics/geography.py`, A-PO-E8 | Each taluk's **2011** urban share × a fixed factor by year (0.30 in 1947, 0.35 in 1961, 0.50 in 1981, 0.70 in 2001, 1.0 in 2011, 1.25 in 2026), used to fill town seats and the middle-class share | Urbanisation is a fixed path, the same in every possible world. Industrialisation, Gulf money or a land reform cannot change it |
| `econ/households.py` | The real urban share series (DES: 15.1% 1961, 16.3% 1971, 18.7% 1981) only to weight the NSS survey mean in real mode | The economy has no urban sector, no urban households, no urban prices |
| `econ/` design v1 (archived) | Had urban/rural household cells; cut in the lean v2 | — |
| `econ/simulation-points.csv` MG06 | Internal migration and urbanisation marked "derived" | Never built |
| D0 design (D1 §1) | `geo.urban[t]` as a taluk share and municipalities as entities | Too thin for city economies |

So you are right. There is no rural/urban split in the population or the economy, no cities with their own
economy, and urbanisation is not simulated.

## 2. Why it matters here (the knock-on effects)
Towns are not a separate domain. They change almost every other engine:
- **Jobs and productivity.** Modern industry, finance, trade and government cluster in towns, and workers in large
  cities are more productive (agglomeration).
- **Migration.** Rural people move for the urban wage premium. That drains farm labour and raises rural wages.
- **Land and housing.** City growth, incomes and remittances push up land prices and rents. Where housing lags,
  informal settlements grow.
- **Health.** Density and poor sanitation spread cholera and other epidemics faster. Piped water and sewers cut
  deaths.
- **Prices.** Urban households spend more on housing and services, so urban and rural CPIs diverge.
- **Politics.** Town seats have more salaried workers, students and unions: different ideology, turnout and
  protest. Hartals and riots concentrate in cities.
- **Public money.** Municipalities raise property and professional taxes and run water, roads and markets, and
  hold their own elections.
- **Disasters.** Urban flooding (Kochi's low-lying wards) and landslides on hill towns are exposure questions.
- **Special cities.** A capital (Thiruvananthapuram: ministries, missions, the university), ports (Kochi,
  Mangaluru) and trading towns (Kozhikode, Alappuzha) have their own drivers.

## 3. A Kerala-specific point: what counts as "urban"
- **The 2011 jump.** Real Kerala's census urban share went from 18.7% (1981, DES) to **47.7% in 2011**, computed
  here from the Census 2011 taluk table for the 14 Kerala districts. Most of that jump is usually attributed to the
  reclassification of dense villages as census towns. That is Kerala's rural–urban continuum, where settlement is
  dense and spread along the coast and the midlands. This attribution is to be checked in the fact-check pass.
- **The choice it implies.** A sovereign Kerala runs its own census, so its definition of a town is a choice. I
  suggest the World tracks two numbers:
  - **statutory urban**: people inside municipalities and corporations;
  - **functional urban**: places above density and non-farm-work thresholds.

  The census reports whichever the Kerala Census Act defines. That definition is a small canon decision. The 1951
  census has already been held in canon, so the question first arises for the 1961 census.

## 4. Proposal
### 4.1 Schema (D1), now, cheap
Add a **settlement class** axis `u` = rural, town, city. The place axis becomes taluk × u: 80 × 3 = 240 places, and
the cohort array 242,400 cells (2 MB).
- The cohort kit (T-0039) already treats places generically, so nothing changes there.
- **`city`** is non-zero only in taluks holding a designated city. The candidate list, by 1951 size, is to be fixed
  from the 1951 census in research R-U1: Thiruvananthapuram, Kochi (Ernakulam–Mattancherry–Fort Kochi), Kozhikode,
  Mangaluru, Kollam, Thrissur, Alappuzha, Kannur, Palakkad, Kottayam.
- **`town`** is the other statutory towns and places above the functional thresholds.
- **Cities are also entities** (`place` kind), spanning one or more taluks. Each has: land area, density, the
  housing stock, a land price index, service capacities (water, sewer, power, transport), the municipality's
  accounts, and functions (`capital`, `port`, `industrial`, `trade`, `pilgrimage`).

### 4.2 Urbanisation (phase B, new task B-9)
- **Internal migration** between places, a monthly rate per cell:
  - **Driver**: expected income gap, Harris–Todaro style (the urban wage × the job-finding chance against the rural
    wage), plus amenities (schools, hospitals) and the network of earlier movers, minus distance.
  - **Calibration**: real Kerala urban shares 1961–1981 (15.1, 16.3, 18.7) and the census migration tables.
- **Reclassification**: a place moves from rural to town when it crosses the definition's thresholds. This is the
  census-town effect, now explicit and switchable.
- **Natural increase**: urban fertility and mortality differ through the existing drivers (schooling, income,
  services), not through a fixed urban effect.
- **Replacement**: A-PO-E8's fixed path is retired. Politics reads the urban shares of the seats from the
  population array.

### 4.3 City economics (phase D, new engine D-urban; a first slice in B through `econ_m`)
- **Where output is made.** Sector output is split by settlement class from location shares. Modern
  manufacturing, finance, trade, IT and government are town- and city-heavy; farming is rural. The shares move with
  where new firms locate (K3: power, port access, labour, land price).
- **Agglomeration.** TFP in a city sector rises with city size, by an elasticity of about 0.02–0.05. That range is
  the usual one in the literature reviews and is to be confirmed with sources in R-U1. A wage premium follows.
- **Hinterland.** Taluks near a city gain market access: farm-gate prices are higher and cash crops more likely.
  This needs a simple distance or road-time matrix between taluks (the infrastructure engine improves it).
- **Land and housing.**
  - The land price index moves with population growth, income, remittances and credit, against the supply of
    housing (construction).
  - A housing shortfall raises the informal-settlement share. That feeds health (sanitation) and grievance among
    the urban poor.
- **Services and congestion.** Municipal and state spending builds capacity (water, sewers, buses). Demand above
  capacity lowers health, raises grievance and raises the cost of doing business.
- **Municipal finance.** Municipalities are a `gov` sub-institution in the ledger (D2 §1, "local bodies later"),
  with property and professional taxes, state grants and spending, and **local-body elections** run by the politics
  engine at the calendar's dates.
- **Special functions.**
  - The capital's government jobs follow the budget.
  - Port cities' activity follows trade volumes.
  - Pilgrimage towns (Guruvayur, Sabarimala's base towns) follow festival calendars.

### 4.4a Cities with their own identity (added 2026-10-24 at the user's request)
§4.1–4.3 give every city the same machinery, with only a list of functions to tell them apart. A real city has a
character: who lives there, what it makes, its institutions, festivals and clubs, its politics, and its rivals. That
character shapes what happens to it, and the encyclopaedia needs it. So each major city gets a **profile** and a
**memory**.

**Profile** (`sim/places/cities/<id>.yaml`, one file per city, sourced):
- **Names.**
  - `id` and `wiki` follow the existing place pages, which use the period names: `trivandrum`, `cochin`,
    `calicut`, `quilon`, `mangalore`, `thrissur`, `alappuzha`, `cannanore`, `tellicherry`, `kottayam`, `palakkad`.
  - `names_by_era` covers renaming, which is itself a possible event.
- **Baseline 1947.** Population, area, community and language mix, sector location quotients (the economic base),
  the port and rail links. From the 1951 census and research task R-U1, scaled to canon.
- **Functions with weights.** Capital, port, trade, industry, education, pilgrimage, military, plantation service
  town. For example, the capital's weight comes from the ministries; the port's from tonnage.
- **Institutions.** The entity ids of the city's university and colleges, hospitals, the port trust, newspapers,
  clubs, temples, churches and mosques of note, and the big firms.
- **Cultural signature.** Recurring events tied to the city: its festivals (the calendar already has Thrissur Pooram
  and the Punnamada boat race), arts, sport (clubs, grounds), cuisine and crafts where documented. Each event is a
  calendar entry, so the city's year has its own rhythm.
- **Political profile.** Party base, unions, the community organisations that are strong there, and the seats
  inside it.
- **Relations.** Rivalries and pairings, such as the capital against the commercial port city, or a regional
  centre's pull on its hinterland. Each comes with its reason.
- Every real fact carries a source. The canon facts come from the existing `wiki/places/*.md` pages, so profiles
  and pages never disagree.

**Memory and dynamics** (the `cities` engine, in D-urban):
- **City state.** Population by cell (the `city` places), output by sector, the land price, service capacity, the
  municipality's accounts and council (the mayor or chairman is a K8 person), and a **civic identity** index.
- **Functions drift with what happens.** Port tonnage, a new university, an IT park or the capital's payroll each
  change a function's weight, so a city can become something new, and the profile records when.
- **Competition for siting.** When the government agent places a port, a university, a plant or an institute, the
  candidate cities compete. The score combines:
  - fit (functions, land, power, labour);
  - cost;
  - lobbying (the weight of the city's MLAs in the coalition, its community organisations, its business groups).

  Losing cities accumulate grievance. This is how a "Malabar is neglected" or "Canara is left out" feeling arises
  from causes. It feeds the regional identity axis (D10, G-12) and politics.
- **Signature events persist and can change.** A festival's size follows the economy and religious life. A club's
  strength follows the K2 ratings. A disaster or a riot becomes part of the city's history.
- **Its own page.** Every event carries a place, so each city page gets an auto-built infobox (population, mayor,
  economy, institutions) and a history timeline. Writers turn that into prose.

**Starting cities**: the eleven above. Smaller towns get a light profile (functions and population) and can be
promoted to the full profile when they pass a size or function threshold.

### 4.4 Prices and households
- An urban/rural CPI pair, with urban baskets heavier in rent and services. The household income cells gain the
  settlement class: `hh.income[t, u, c, q]`.

## 5. New interaction-matrix rows (added to `interaction_matrix.csv` on approval)
| Id | From → to | Effect |
|---|---|---|
| U01 | econ_m → migration | urban jobs and wages pull rural movers |
| U02 | migration → demography | people move between places |
| U03 | demography → econ_m | city size raises productivity |
| U04 | demography and services → health | density × sanitation raises transmission |
| U05 | demography, income, remittances → land | land prices, rents and construction |
| U06 | land → health and politics | a housing shortfall means informal settlements, grievance and disease |
| U07 | fiscal and municipal → services | capacity, congestion and the cost of business |
| U08 | demography → politics | urban shares of seats (replaces A-PO-E8) |
| U09 | settlement class → prices | urban and rural CPI baskets |
| U10 | cities → agriculture and households | hinterland market access |
| U11 | disasters → cities | urban flood and landslide exposure |
| U12 | municipal finance → politics | local-body elections and services |

## 6. What changes in the phase-A tasks
| Task | Change |
|---|---|
| T-0035 (A-1, running) | none. The `u` dim (`{size: 3, labels: [rural, town, city]}`) is added at review, one line in `schema.yaml` |
| T-0039 (cohort kit) | none; it is generic over places |
| T-0043 (demography v2) | places = 80 × 3. The 1947 settlement split is back-cast from the 1951 census urban populations (research R-U1), scaled to the canon division totals |

**A canon note.** Canon has no 1947–51 urban figures, so the starting split is new detail. It comes to you as part
of the demography retro-fill amendment (D7).

## 7. Research needed (one agy task, R-U1)
0. A profile per starting city (§4.4a): 1951 population, area, community and language mix, economic base,
   institutions, signature festivals and clubs, port and rail; each line sourced.
1. The 1951 census populations of every town in Travancore-Cochin, Malabar and South Canara, with the urban
   share by district.
2. Real Kerala city populations 1961–2011.
3. Real Kerala municipal finance around 1960 (receipts by head).
4. The urban–rural wage and consumption gap (NSS).
5. Agglomeration elasticities from published reviews, with sources.

## 8. Other structural gaps of the same kind (superseded by the full audit in `D10-coverage-gaps.md`)
These are smaller and cheap now, harder to add later. Each is a suggestion for the user.
| Gap | Suggestion | Where |
|---|---|---|
| **The three natural zones** (coast, midland, highland) | A taluk attribute: zone shares by area. Drives crops, fisheries, landslides, settlement and the plantation frontier | D1 schema (one field), B-1 |
| **Transport and market access between taluks** | A taluk-to-taluk travel-time matrix that roads, rail and ports improve; used by cities, trade and migration | D-infra, needed by D-urban |
| **The informal sector** | A formal/informal split inside the activity axis (most Kerala workers were self-employed or casual); unions and minimum wages reach only the formal part | labour (B-4) |
| **Local government** | Panchayats and municipalities as ledger sub-institutions with their own elections; matters later for decentralisation choices | D2, politics |
