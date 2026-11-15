# 1958 Planning Board working session (G2), with the user

*Opened 2026-11-15 by Claude (Opus 5.5), pilot method. Nothing here is canon until the user decides. Evidence: the provisional run
`world-1958-01_1958-12-steer-s1958` (state at July 1958, the plan's last month, unless stated), the approved year pages 1953-57,
`canon/proposals/first-five-year-plan-1953.md` (the plan document, approved 2026-11-03).*

## Engine fact found first
The engine has **no Second Plan**. `kits/plan.py` knows one plan (`first`, 1953-08..1958-07). After July 1958 the First Plan's
sector shares (social 40.8%, industry 22.0%, works 37.2%) simply keep pulling the budget; nothing is drafted. So the provisional
run's "engine's own Second Plan" is the First Plan carried on. Whatever the user decides needs a build (a second plan object with
its period, outlay, shares and project list), inline, with a test and an ENGINES.md assumption.

## Item 1 (user, 2026-11-15): the Board's review of the First Plan
*"The board does a review of the first plan and what has been done with it and what other additional elements were done which
were not in the plan."*

### 1a. Targets against the outcome (plan period Aug 1953 - Jul 1958)
| Target, 1957-58 | Base (1952-53) | Target | Outcome (World) | Verdict |
|---|---:|---:|---:|---|
| Real growth, a year | 1.3% | 3.2% | **2.1% average** (1953 1.84 rev., 1954 2.62, 1955 1.70 rev., 1956 3.00, 1957 1.18; 1958 about 2.0) | short by a third |
| Income per head, constant prices | Rs 281 | Rs 285 | **about 3% lower** (falls every year but 1956; population +2.6-2.8% a year) | missed: the fall was not stopped |
| Population | 18.45 M | 21.0 M | 21.25 M (Jul 1958; new demography series from 1957) | above |
| Investment, % of national income | 8.2% | 10.8% | about 8-9% (inv_total about Rs 420-490 lakh a month against GDP Rs 629 crore; rough) | short |
| Revenue, % of national income | tax 5.2% | tax 6.0% | revenue Rs 3,497 lakh = 5.6% of GDP (revenue, not tax alone) | short |
| Exports, % of national income | 12.6% | 13.5% | 18.8% (series break 1956: fuller trade coverage) | not comparable |
| Rice harvest | 1.06 Mt | 1.25 Mt | 1.11 Mt (1957), 1.19 at best (1955) | missed |
| Rice imports | about 0.30 Mt | 0.15 Mt | **0.40 Mt** (1958) | missed, worse than base |
| Newly irrigated | - | 60,000 acres | **51,300 acres** (Malampuzha, Thottappally; the T-C batch 78% built, due late 1959) | 85% |
| Protected from flood and salt | - | 120,000 acres | 125,000 acres | met |
| Installed power | 38.5 MW | 86.5 MW | **86.5 MW** (Sengulam Oct 1954); base load 51 MW, 35 MW spare | met |
| Transmission (Sengulam-Alwaye-Trivandrum) | - | built | opened Nov 1957 | met |
| Road miles | 7,500 | 8,500 | 8,580 | met |
| Teachers | 27,300 | 33,000 | **27,810** | badly missed (+500 of +5,700) |
| Hospital beds | 7,000 | 8,600 | **7,100** | badly missed |
| Dispensaries | 240 | 300 | **244** | badly missed |
| Rural health centres | 20 (+10 building) | 60 | four batches open (rhc 1-4) | short |
| Medical colleges | Trivandrum building | both | Trivandrum (Nov 1954), Calicut (Oct 1956) | met |
| Polytechnics, teacher training | building | open | all open 1953-54 | met |
| Engineering college (Malabar) | - | built | 40 of 46 months, stalled 13 months for money | late |
| Death rate | 17.7 | 14 | 16.3 (new series; the legacy series showed 14.3 in 1956) | not comparable |
| Adult literacy | 62.4% | towards 66% by 1961 | 63.8% | slow |
| FACT ammonium sulphate | - | doubled (23,000 t) | 23,000 t | met |
| Titanium dioxide | - | 1,660 t | 1,660 t | met |
| Monazite processed | 1,500 t | 3,000 t | **1,500 t** (second stage never built) | missed |
| Cochin dry dock | - | complete or nearly | 59 of 62 months, opens about Oct 1958; cost Rs 261 lakh against Rs 200 | nearly, over cost |
| Neriamangalam hydro | - | investigation, first works | investigation done 1956; construction from 1955, 48 of 135 months | ahead of plan, long build |
| State land sold / planted (W-1E) | - | 100,000 acres | **80,000 acres sold**, Rs 160 lakh | 80% |
| Plantation credit line | - | Rs 500 lakh | Rs 302 lakh drawn | 60% |
| New external debt | - | about Rs 13 crore | about **Rs 4.4 crore** (plan loans Rs 172 lakh principal: World Bank dock, London line, partner; PFC Rs 302 lakh) | far under |
| Debt service, % of exports | - | under 5% | 0.19% | far inside the ceiling |
| Deficit financing over the plan | - | Rs 490 lakh at most | budget deficits Rs 519 lakh (ME 1133) and Rs 596 lakh (ME 1134) **each** exceed the whole plan ceiling; RBK share not split (F7 open) | over |
| Unemployment | 5.8% | 6% or below | 5.2% | met |
| Poverty headcount | 42.8% (econ, 1952) | - | 51% (household measure, 12-month) | worse; partly a change of measure |
| Development Fund | industry account overdrawn Rs 106 lakh | - | education and health account empty; industry account **overdrawn Rs 230 lakh** | strained |
| Plan fulfilment (engine: budget shares against plan shares) | - | - | 72% (departure 7%) | fair |

**What the engine does not track:** plan spending against the outlay. The Rs 7,751 lakh headline is a projection of budget heads plus
Fund spending (A-J3i), not money counted out. The Board can say what was built and what the shares were, not "x% of the outlay spent".

**Laws and institutions the plan recommended:** done: the State Financial Corporation (1956, the plan's Industrial Finance Corporation),
the Panchayat and Municipalities codes, the paddy levy, malaria and smallpox/cholera drives, the equalisation account, the Export
Promotion Board (1952). **Not done:** an Electricity Board, a Coir Board, a Plantations Labour Act (only the 1952 welfare rules), a Public
Health Act, the West Coast Canal, rural electrification, the Punalur newsprint study, the ceiling inquiry (only now, as the 1958 Land
Reforms Commission), the education bill (the 1958 teachers' service code instead).

### 1b. Done outside the plan
| Element | When | Cost / size | Note |
|---|---|---|---|
| Travancore-Cochin Chemicals | Mar 1956 | | not a plan scheme |
| Universal ration cards | Jan 1957 | ration subsidy outside the plan | |
| High Range Colonisation Scheme | to Oct 1957 | 36 colonies, 29,433 acres, 5,886 families | beside W-1E land sales |
| Industrial Policy Statement 1957, KIDC | Aug 1957 | KIDC Rs 300 lakh over five years | the 1957 industrial turn |
| Foreign Investment Act | Feb 1958 | | |
| Kayamkulam thermal station, unit 1 (30 MW) | from Jul 1957 | **Rs 447 lakh** (proposal Rs 300); 18 of 47 months; power about mid-1961 | no supplier credit |
| Aluva tyre works | from Sep 1957 | **Rs 323 lakh** (proposal Rs 232); 16 of 25 months; about Oct 1959 | no foreign partner |
| Export composite mill | from Oct 1957 | Rs 189 lakh; 15 of 27; about late 1959 | |
| Kottayam rubber-goods estate | from Oct 1957 | Rs 23 lakh; 15 of 25 | |
| Vizhinjam fishing harbour | from Oct 1957 | Rs 31 lakh; 15 of 22; about mid-1959 | |
| Vizhinjam port study | Oct 1957 - Dec 1958 | Rs 5 lakh | reports in December (this run: feasible at high cost) |
| Handloom export scheme, training institutes, Colombo Plan fellowships | 1957-58 | about Rs 15 lakh a year (training) | 100 fellows abroad; skills stock counts from 1959 |
| Kerala Family Planning Board | Aug 1957 | 60 clinics (plan: a Rs 10 lakh pilot) | far beyond the plan |
| Kerala Development Loan | 1957 | | pays the state's share of the new projects |

**Carried into the Second Plan whatever it decides (cost still to pay, rough: cost x months left / months):** Neriamangalam about Rs 290 lakh,
Kayamkulam about Rs 275 lakh, the T-C irrigation batch about Rs 190 lakh, the tyre works about Rs 115 lakh, the export mill about Rs 85 lakh,
the dry dock, engineering college, estate and fishing harbour about Rs 40 lakh: **about Rs 1,000 lakh committed** before any new scheme.

### 1c. Two more findings from the July 1958 budget (ME 1134, Rs 4,026 lakh of heads)
- **General administration and police take Rs 1,971 lakh, 49% of spending**; schools Rs 611 lakh; public works only Rs 99 lakh.
- **The food department's handling loss is Rs 409 lakh** a year. The First Plan aimed to cut it from about Rs 300 lakh to Rs 180 lakh, but it rose.
- At the engine's own method (plan heads Rs 1,276 lakh plus Fund spending about Rs 355 lakh, five years at 4%), a carry-on Second Plan would be **about Rs 8,800 lakh**.
- **Exports in 1958 are Rs 11,610 lakh, of which manufactures are Rs 7 lakh and traditional manufactures Rs 90 lakh.** Cashew 1,621, coir 1,482, tea 1,248, pepper 832, and the rest primary goods.
- Power: 86.5 MW, base load 51 MW. Neriamangalam (45 MW; engine 48 of 135 months) and Kayamkulam unit 1 (30 MW, about 1961) take it to about 161.5 MW. The Alupuram aluminium smelter is already a load (development.yaml).
- The reserves are at 6.9 months against the six-month floor, so the margin for deficit financing is under a month of imports (about Rs 8-9 crore). The present budget deficit (about Rs 600 lakh a year) uses it up on its own.

## Item 2 (user, 2026-11-15): the user's proposals, assessed by the Board
User: "1. Industrial expansion to capture manufacturing in sectors where there is limited competition and possibility of exports.
2. Heavy industry development for infra and machinery inputs - steel, aluminium, cement, etc. 3. Something similar to the Korean and
Taiwan model to extract more value in exports, as well as closer relations with western countries for favourable licensing and export
deals. 4. Agriculture: research into higher-yield and more resistant varieties, all crops, more focus on rice. 5. Expanding education
to meet the growing population. ... add anything which might improve ... set realistic targets or reject anything which looks unfeasible."

Costs marked (B) are the Board's estimates (Claude, weak: no sourced 1958 unit cost yet), researched before the engines use them.

### P1. Export manufacturing in niches: ACCEPT
- **Niches.** Each uses a raw material Kerala already has and few competitors process for export:
  - rubber goods: tyres (Aluva), footwear, belting, latex goods (the Kottayam estate);
  - frozen and processed seafood (prawns) for the US and Japan, using the Neendakara fleet, ice and freezing plants;
  - finished coir: mats, matting and rugs, with mechanised finishing and export grading; hand-spinning is kept, as the First Plan required;
  - spice processing: ground, sterilised and graded spices, and an oleoresin pilot plant;
  - processed cashew grades, with East African raw nuts on contract;
  - ceramics and china clay, plywood and wood goods, titanium pigment and mineral-sand products.
- **Means.** KIDC stakes and loans (Rs 600 lakh), freezing plants and a cold chain (Rs 100 lakh), processing and grading centres (Rs 100 lakh), standards and inspection (in P3).
- **Target, 1962-63:** manufactured and processed exports from about Rs 100 lakh to **about Rs 700 lakh a year** (about 5-6% of exports). The Board's split: tyres and mill cloth about 300, seafood about 200, rubber goods, finished coir and the rest about 200.
- **Rejected:** export textiles beyond the one mill until the Lancashire and US quota position is known.

### P2. Heavy and basic industry: ACCEPT IN PART
- **Integrated steel works: REJECT.** Kerala has no usable iron ore and no coking coal. Each of India's three 1 Mt plants cost more than this whole plan (well over Rs 100 crore each, pending check).
- **Electric steel and re-rolling: ACCEPT.** An arc furnace on scrap (ship-breaking and the dock) with a re-rolling mill, about 30,000 t a year from 1962. It uses about 3-4 MW. About Rs 350 lakh (B), with a private or foreign partner.
- **Aluminium: ACCEPT, sized to the power.** The Alupuram smelter is enlarged by about 10,000 t a year with its owner or a foreign partner. That needs about 23 MW of continuous power, so it waits for Neriamangalam and Kayamkulam (1961). State share about Rs 300 lakh of about Rs 1,000-1,200 lakh (B). A larger smelter waits for a large hydro scheme (Idukki investigation, A2).
- **Cement: ACCEPT.** About 200,000 t a year on the Walayar limestone (Palghat), from about 1962. About Rs 350 lakh (B). It serves the plan's own building.
- **Machinery: ACCEPT, small.** A light-engineering works under licence for diesel engines, pumps, agricultural implements and spares, about Rs 200 lakh (state stake, B). **Machine tools and shipbuilding: a study only.** A Cochin trawler and coaster yard next to the dock is studied and decided at the mid-term review.
- State share in P2 about **Rs 1,200 lakh**. Partners' equity and supplier credit add about Rs 1,500 lakh outside the public outlay.

### P3. The Korean and Taiwanese route: ACCEPT, without changing the exchange rate
- **Export-performance incentives:**
  - exporters of manufactures keep an entitlement to import a share of their foreign-exchange earnings;
  - packing credit at a preferential rate (the RBK already refinances it);
  - KIDC finance and tax holidays tied to export results.
- **A Cochin export processing zone** on Willingdon Island: duty-free imports for goods made to re-export, and single-window licensing. It would open about 1961. About Rs 150 lakh (B). The Shannon free zone (1959) is the one real precedent (pending check). Taiwan's Kaohsiung zone came in 1966, so here Kerala is early.
- **Licensing and partners:**
  - a technical-collaboration office;
  - investment-guarantee and double-taxation agreements with Britain, the US, West Germany and Japan;
  - Japanese partners sought especially, since Japan was Taiwan's and Korea's licensor;
  - quality standards and pre-shipment inspection (Rs 100 lakh).
- **Closer to the West: economic, not military.** Armed neutrality stands. The Colombo Plan, the World Bank and the US Development Loan Fund (est. 1957, pending check) finance it. Risks: the CPK's campaign, and Soviet offers (a stop).
- **Not in the plan:** leaving par with the Indian rupee, or a devaluation. It would raise the price of rice imports and touch the Treaty of Friendship's trade. The Board asks the RBK for a study only.
- **Precondition the Board notes:** Taiwan's land-to-the-tiller reform came before its export drive. The Land Reforms Commission (1959 report) is the place for it here.

### P4. Agricultural research: ACCEPT, with honest rice targets
- **Rice first:**
  - a rice research network (a central station plus divisional stations);
  - Kerala joins the FAO indica-japonica crossing programme (Cuttack) and trials Taiwan's Taichung Native 1 (released 1956);
  - fertiliser through the cooperatives, using FACT's output at home;
  - salt- and flood-tolerant varieties for Kuttanad.
- **Other crops:** high-yielding rubber clones for replanting (Malayan clones); coconut hybrids and root wilt; pepper wilt; cardamom mosaic; tapioca; cashew planting to cut raw-nut imports; fodder and cattle. These sit in an Agricultural Research Council with crop institutes, and an agricultural college in Malabar.
- **Cost:** research about Rs 300 lakh; extension, seed and fertiliser distribution about Rs 400 lakh (B).
- **Targets, 1962-63:** rice **1.30 Mt** (1.11-1.19 Mt now), from yield +8-10% plus newly irrigated land. Rice imports **held at about 0.35-0.40 Mt**, not halved: population grows about 12% over the plan.
- **Rejected:** rice self-sufficiency, or halving imports, in this plan. The real high-yield breakthrough (IR8) comes in 1966.

### P5. Education to keep pace with population: ACCEPT
- **Why it is needed:** teachers rose by about 500 in the First Plan against a target of 5,700, while the population grew about 15%.
- **Teachers: 35,500 by 1963** (+7,700). The schools head rises from Rs 611 lakh to about Rs 800 lakh a year. The extra over the plan is about Rs 650 lakh, buildings included (all-in about Rs 2,200 a teacher-year, from the head).
- **Targets:** universal enrolment at 6-11 (from about four in five); secondary places +30%; two more industrial training institutes; the engineering college finished. A Malabar university is studied and decided at the mid-term review.
- **Engine note:** the capacity engine grows teachers only from the schools head. Unless the plan's heads are pinned (build), the target will not bind.

### The Board's additions (A)
- **A1. A Kerala Electricity Board by statute** (recommended in the First Plan, never done): bulk tariffs for the aluminium, steel and cement loads.
- **A2. Power:**
  - Neriamangalam and Kayamkulam unit 1 finished first;
  - **Kayamkulam unit 2 decided at the mid-term review (1960-61)**, once the new load is known;
  - **the Idukki investigation**;
  - rural electrification of about 300 villages and the Kuttanad pumps.
  
  About Rs 1,000 lakh with the carry-over.
- **A3. Fisheries:** mechanised boats, harbours and freezing plants (P1), the trawler-yard study (P2). About Rs 200 lakh.
- **A4. The West Coast Canal, Quilon to Kayamkulam first:** barges carry coal to the thermal station (the delivered-coal route was the 1957 decision's weak point). About Rs 100 lakh.
- **A5. Health:** the First Plan's missed targets met now (8,600 beds, 300 dispensaries, 60 rural health centres). Family planning grows to about 140 clinics (U6). About Rs 1,450 lakh with running costs.
- **A6. Paying for it:** a general sales tax from the 1959 budget, and the agricultural income tax extended to Malabar and Canara. Revenue rises from 5.6% to about 6.8% of GDP by 1963, which also closes the Rs 600 lakh deficit.
- **A7. A non-plan economy committee:** general administration and police (49% of spending) and the food handling loss (Rs 409 lakh). Target: handling loss under Rs 300 lakh.
- **A8. Plan monitoring:** the Board reports spending against outlay each year. The First Plan review could not, so the engine needs it too.
- **A9. The overdue Acts:** an Electricity Board Act, a Coir Board, a Plantations Labour Act and a Public Health Act.

### The open items
- **Vizhinjam.** The fishing harbour is finished (mid-1959). The deep-water port is **not in the core plan**. A provision of about Rs 50 lakh pays for detailed engineering if the December report is favourable; the port is decided at the mid-term review.
- **U7, the coastal urban-industrial centre: the Cochin-Alwaye belt.** It has the export zone, the port, FACT, the tyre works, the dock, aluminium, rare earths and the engineering works. Quilon-Kayamkulam (thermal, mineral sands, cashew, the canal) comes second; Vizhinjam only if the port proves out.
- **The lagging First Plan schemes are a first charge** (about Rs 1,000 lakh): Neriamangalam, Kayamkulam unit 1, the T-C irrigation batch, the engineering college, the dock, the tyre works and the mill. **Dropped:** the Alwaye monazite second stage (no market case shown) and the Punalur newsprint study (deferred).

### Size and shape: three options
| | (a) Carry on | (b) Board's plan (recommended) | (c) Big push |
|---|---:|---:|---:|
| Public outlay 1958-63, Rs lakh (First Plan count: running costs included) | about 8,800 | **about 14,000** | about 18,000 |
| Social / works and agriculture / industry and power | First Plan shares (41/37/22) | **41 / 32 / 27** | 35 / 28 / 37 |
| New external borrowing | about 1,000 | **about 2,600** | about 5,000 |
| Debt service, % of exports, 1963 | under 1% | **about 2.5%** | about 4.5% (near the 5% ceiling) |
| Deficit financing | the present deficit runs on | **500 at most** (the RBK's six-month floor) | about 1,500: reserves fall below six months |
| Growth target | about 2% (the record) | **3.0% a year** (income per head about +0.5% a year) | 3.5-4% |
| What it buys | commitments only | P1-P5 as above, A1-A9 | (b) plus a larger smelter, machine tools and a shipyard now |

Financing of (b), Rs lakh:
| Source | Amount |
|---|---:|
| Budget plan heads at present scale | 6,900 |
| Additional taxation (A6) | 2,000 |
| Development Fund | 500 |
| Kerala Development Loans and small savings | 1,500 |
| External borrowing | 2,600 |
| Deficit financing | 500 |
| **Total** | **14,000** |

Partners' equity and supplier credit outside the outlay come to about Rs 2,000-2,500 lakh.

### When it happens
The period is **1 August 1958 to 31 July 1963**. This is approved canon (1956/07: "to begin in August 1958").
- **August-November 1958:** the Board drafts.
- **December 1958:** the Plan Frame goes to the cabinet.
- **About March 1959:** the Plan is published.
- **July 1959:** the first budget pulled by its shares.

In the 1958 rerun the plan object is created with these shares and outlay, and the pages narrate the drafting. The new projects start in 1959 through the 1959 proposal.

### Build this needs (after the user decides)
- `kits/plan.py` and `government.py` get a second plan (id, period, shares and outlay from the steer instead of drafted).
- A `plan` entry in the steer, with a test and an ENGINES.md assumption.
- Pinning budget heads, which the teacher and bed targets need, is a 1959 build.

## Decision (user, 2026-11-15)
- **Size: "(c) Big push".** The Board pointed out that, as drafted, it breaks the RBK's six-month floor.
- **Financing: "Core + reserve (Recommended)".** The core is financed without breaching the floor. The reserve list starts only as each foreign credit or partner is signed.
- **The rest: "Yes, as recommended":**
  - P1-P5 as assessed (no integrated steel works, no change of the rupee's par, rice 1.30 Mt, 35,500 teachers);
  - A1-A9;
  - Vizhinjam: the fishing harbour, plus Rs 50 lakh for engineering if the report is favourable;
  - the lagging schemes paid first, and the monazite second stage dropped;
  - Kayamkulam unit 2 started in this plan, on the reserve list.
- **Added by the user (two messages):**
  - "Coastal urban centre expansion and investment as part of the push";
  - "Pick one region from each division so now it is Trivandrum, Cochin, Calicut and Mangalore".
  
  U7 becomes four coastal centres with their own investment line. The Board's sizing is Rs 1,200 lakh, in the core.

### The Second Five-Year Plan, 1 Aug 1958 - 31 Jul 1963 (the Board's heads; shares and sizes are Claude's, weak)
**Outlay Rs 19,200 lakh: core Rs 15,700 lakh, reserve Rs 3,500 lakh.** It is counted as the First Plan was, running costs included.

| Sector and head | Core | Reserve | Total |
|---|---:|---:|---:|
| **Industry and power (34.5%)** | **4,124** | **2,500** | **6,624** |
| Power: Neriamangalam and Kayamkulam unit 1 finished, transmission, rural electrification (about 300 villages, Kuttanad pumps), Idukki investigation | 1,040 | | 1,040 |
| Kayamkulam unit 2 (30 MW) | | 450 | 450 |
| Export manufacturing (P1): KIDC stakes and loans, freezing plants and cold chain, processing and grading centres | 1,000 | 650 | 1,650 |
| Cochin export processing zone, standards and inspection, technical-collaboration office (P3) | 250 | | 250 |
| Basic industry (P2), state shares: electric steel and re-rolling, aluminium (+10,000 t), Walayar cement, light engineering | 1,200 | | 1,200 |
| Larger aluminium smelter (state share) | | 500 | 500 |
| Machine-tool works | | 500 | 500 |
| Cochin shipyard (trawlers and coasters) | | 400 | 400 |
| Fisheries: mechanised boats, harbours (A3) | 200 | | 200 |
| The 1957 projects finished (tyres, mill, estate) | 200 | | 200 |
| Industrial research and estates | 234 | | 234 |
| **Social services (33%)** | **6,336** | | **6,336** |
| Schools and teachers (P5): 35,500 teachers, every child aged 6-11 in school, secondary places +30% | 3,700 | | 3,700 |
| Technical and higher: two industrial training institutes, the engineering college, fellowships, Malabar university study | 450 | | 450 |
| Health (A5): 8,600 beds, 300 dispensaries, 60 rural health centres, disease control, water supply | 1,500 | | 1,500 |
| Family planning (about 140 clinics) | 200 | | 200 |
| Backward classes, labour welfare and housing | 486 | | 486 |
| **Works, agriculture and the coastal centres (32.5%)** | **5,240** | **1,000** | **6,240** |
| Agricultural research (P4) 300; extension, seed and fertiliser 400 | 700 | | 700 |
| Irrigation and flood control (the T-C batch finished first) | 500 | 500 | 1,000 |
| Food department: handling loss cut below Rs 300 lakh a year (A7) | 1,600 | | 1,600 |
| Roads and bridges | 600 | 300 | 900 |
| Ports and the canal: Cochin berths, minor ports, Vizhinjam fishing harbour and its Rs 50 lakh, canal Quilon-Kayamkulam (A4); extension north in the reserve | 300 | 200 | 500 |
| Community development and panchayats | 240 | | 240 |
| **The four coastal centres (U7):** industrial land and sheds, water and drainage, workers' housing, town roads and port-side works, a town-planning trust in each. **Cochin 450** (the Ernakulam-Alwaye corridor, Willingdon Island links, the export zone's town); **Trivandrum 250** (the capital, water supply, the Vizhinjam road); **Calicut 280** (port and Beypore, an industrial estate); **Mangalore 220** (port works, an industrial estate) | 1,200 | | 1,200 |
| Export crops and land (W-1E continued: nurseries, survey) | 100 | | 100 |
| **Total** | **15,700** | **3,500** | **19,200** |

**Financing of the core**, Rs lakh:

| Source | Amount |
|---|---:|
| Budget plan heads at present scale | 6,900 |
| Additional taxation (A6: general sales tax from 1959; agricultural income tax extended) | 2,200 |
| Development Fund | 500 |
| Kerala Development Loans and small savings | 1,800 |
| Municipal and housing loans for the centres | 500 |
| Land leases and betterment levies in the centres | 400 |
| External borrowing | 2,900 |
| Deficit financing (the RBK floor) | 500 at most |
| **Total** | **15,700** |

**The reserve** starts item by item, as supplier credit and partners' loans of about Rs 2,800 lakh are signed, with a state share of about Rs 700 lakh from loans. With the whole reserve drawn, debt service is about 4% of exports in 1963 (inside the 5% ceiling).

**Targets, 1962-63:**
- growth 3.5% a year;
- manufactured and processed exports about Rs 700 lakh a year (more if the reserve's KIDC line is drawn);
- power 161.5 MW, and 191.5 MW once unit 2 is in service;
- rice 1.30 Mt, imports held at 0.35-0.40 Mt;
- 35,500 teachers, 8,600 beds;
- revenue about 6.8% of GDP;
- cement about 200,000 t, electric steel about 30,000 t, aluminium +10,000 t.

**In the engines (A-J3j, T-0132):** the plan is adopted 1958-12 with shares social 0.33, industry 0.345, works 0.325, and review year 1961. Only the shares act (the July 1959 budget onward). The project list, the reserve's triggers and pinning the heads are builds for the 1959 cycle.
