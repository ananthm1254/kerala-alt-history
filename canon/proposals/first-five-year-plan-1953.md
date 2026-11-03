---
title: "The First Five-Year Plan (Kerala), 1953–58: the plan document in full"
status: proposal
written: 2026-11-03
by: Claude
for: the user (canon decision)
canon_base: timeline/1953/07.md (approved), wiki/economy/first-five-year-plan-kerala.md
sim_runs: [world-1953-01_1953-12-steer-s1953]
---

# The First Five-Year Plan (Kerala), 1953–58: the plan document in full

*Proposal for the user, written 2026-11-03 by Claude, at the user's request ("elaborate deeply on the planning
commission recommendations for each sector and economic outlook"; scope: plan text only, user 2026-11-03). Nothing here
is canon until approved. The decisions are in Part D.*

## What is fixed, and what this adds

**Fixed by approved canon (July 1953, approved 2026-11-03).** These are not reopened:
- the [[Kerala Planning Board]] and its team;
- the period, 1 August 1953 to 31 July 1958 (ME 1129–1133);
- an indicative plan with a mid-term review in 1956;
- the headline outlay of **Rs 7,990.47 lakh**, in three sectors:

| Sector | Rs lakh | Share |
|---|---:|---:|
| Social | 3,293.86 | 41.2% |
| Works | 2,911.51 | 36.4% |
| Industry | 1,785.10 | 22.3% |

**What this proposal adds** is the content of the published document:
- the Board's diagnosis of the economy in 1953;
- its economic outlook, with growth, investment, employment, the balance of payments and the financing plan;
- seventeen heads of development inside the three sectors, each with its outlay, schemes, physical targets and policy
  recommendations;
- a phasing by budget year.

**How the numbers were made.**
- **Base-year figures** are the World's, from run `world-1953-01_1953-12-steer-s1953` and its approved state (marked S).
  The Board, writing in mid-1953, cites 1952 where 1953 was not yet known.
- **Real-world anchors** come from India's First Plan and the Planning Commission's *Review of the First Five Year Plan*
  (1957), including its Travancore-Cochin passages (marked R). They are listed under Sources.
- **Head outlays inside each sector, the targets and the financing plan** are the Board's intentions. They are my
  judgement (◆), worked from the base year, unit costs already in `sim/params/projects.yaml` and
  `sim/params/capacity.yaml`, and the real Travancore-Cochin record. Each head sums exactly to its canon sector total.
- **Engines.** The plan is not wired into them (user, 2026-11-03: "Plan text only"). The engines still see three sector
  shares, and the Development Fund still builds only the schemes in `projects.yaml`. Where the plan names a scheme the
  engines do not have, it is marked **(new; not in the engines)**. Part D, decision P3, deals with the consequence.

**What the headline counts.** The engine built the Rs 7,990 lakh from five years of the social and works budget heads,
plus the Development Fund's spending, growing 4% a year (`kits/plan.compute_outlay`, A-J3i). Two things follow:
- **Recurring costs are counted.** The plan counts the whole cost of the development services, teachers' pay and
  hospital running costs included, not only new capital. India's First Plan counted mostly the increment. The Board
  says so in its first chapter, and comparisons with India must be read with this in mind.
- **The food department sits inside "works".** The cost of procuring, storing and distributing ration rice belongs to the
  works sector (A-J3c). The Board presents it openly as a head of its own, Food, and sets out to cut its losses.

---

## Part A. The plan's frame

### A1. The objectives (chapter 1 of the document)
The Board sets five objectives, in the order the document gives them:
1. **Food.** Halve the rice deficit: from about 0.30 Mt imported a year to about 0.15 Mt by 1957–58.
2. **Work.** Create work faster than the labour force grows, in the sectors that can absorb it: building, power-based
   industry, fisheries and the coir and cashew trades.
3. **Power and industry.** Lay the base for the power-based industry that Kerala's minerals, rivers and harbour allow.
4. **The social services.** Carry them to the whole country: schooling to age eleven for every child, a health centre
   within reach of every taluk, and malaria brought under control.
5. **Steadiness against the export cycle.** Lessen the economy's exposure to the swings in rubber, pepper, coir and
   cashew prices that the Korean boom and bust exposed.

The document puts one sentence at the head of chapter 1, which I propose as its best-known line:
> "A country whose people increase by one in forty each year must run hard to stand still; this plan is the first
> stage of learning to run." (◆)

### A2. The Board's diagnosis of the economy (chapter 2)
These are the figures the Board would cite. All come from the World (S).

| Measure | Base | Source in the World |
|---|---|---|
| Population | 18.45 M (Dec 1952); 17.56 M at the 1951 census; growth about 2.6% a year (birth rate 43.4, death rate 17.7 in 1952) | population engine |
| National income, current prices | Rs 512 crore (1952), **Rs 281 a head** | econ engine |
| Real growth | 1.3% (1952), about 1.5–1.8% a year since 1949 | econ engine |
| Investment | **8.2% of national income** | `econ.year.investment_share` |
| Tax revenue | **5.2% of national income** | `econ.year.tax_gdp_pct` |
| Exports / imports | 12.6% / 14.5% of national income; current account −0.2% | econ engine |
| Workers | 6.17 M: rice and food 19.0%, plantations 15.2%, coconut and coir 14.9%, cashew 3.4%, public services 25.5%, trade and transport 8.4%, modern manufacturing 1.6% | econ engine |
| Unemployment | 5.8% (July 1953); 55,000 educated unemployed | labour engine |
| Poverty headcount | 42.8% (1952) | econ engine |
| Rice | 1.06 Mt harvested (1952); about 0.30 Mt imported a year; ration issue price Rs 21.32 a maund | agriculture engine |
| Power | 38.5 MW installed (Pallivasal I and II) | development engine |
| Schools, health, roads | 27,300 teachers; 7,000 hospital beds; 240 dispensaries; 20 rural health centres open, 10 more building; 7,500 road miles | capacity engine |
| Development Fund | education and health account Rs 305 lakh; industry account overdrawn by Rs 106 lakh (Sengulam built ahead of its finance) | ledger, July 1953 |
| Reserves | RBK reserves Rs 50 crore, 8.3 months of imports; rupee at par with India's | RBK engine |

The document reads the record in four propositions. I propose them as its argument:
1. **Kerala is a trading economy without enough food.** One rupee in eight of national income is earned abroad. Rice is
   the largest import. The Korean boom raised income per head to about 1.2 times India's, and the bust took much of it
   back. Kerala is richer than India in its schools and its trade, not in its output per worker.
2. **Its growth is too slow for its population.** At 1.5–1.8% a year against 2.6%, income per head has been falling
   about 1% a year since the boom ended.
3. **Investment is respectable but its yield is low.** At about 8% of national income, investment is higher than India's
   (about 5% in 1950–51, R). Too much of it goes to replanting and housing, and too little to power and irrigation.
4. **The state already owns half the modern economy** (53.5% of modern capital at independence). The question is not
   whether the state invests, but whether it invests where the private sector cannot.

### A3. The economic outlook (chapter 3)
The Board's projection uses the method India's Planning Commission used (R): growth = investment rate ÷ capital-output
ratio. The Board takes a capital-output ratio of **3**, India's First Plan figure (R). The *Review* puts India's
investment at 5% of national income in 1950–51, aiming at about 7% (R).

| | 1952 (base) | 1957–58 (target) | Basis |
|---|---:|---:|---|
| Investment, % of national income | 8.2 | **10.0** | public plan Rs 16 crore a year, rising; private investment held level as a share |
| Growth of national income, % a year | 1.3 (1.5–1.8 since 1949) | **3.0** (average of the plan) | 9% average investment ÷ 3 |
| National income, constant 1952 prices | Rs 512 crore | **Rs 594 crore** | +16% over five years |
| Population | 18.45 M | **21.0 M** | 2.6% a year |
| Income per head, constant prices | Rs 281 | **Rs 283** | **+0.7% over five years**: about level |
| Tax revenue, % of national income | 5.2 | **6.0** | additional taxation (A5) |
| Unemployment | 5.8% | **6% or below** | A4 |
| Rice imports | about 0.30 Mt | **0.15 Mt** | W-2, W-3 |

The outlook makes three points:
- **The plan does not promise rising incomes.** It promises to stop the fall. The document's own words: income per head
  "held about level, and the means laid for its rise in the second plan" (◆). The Board says plainly that a death rate
  falling faster than the birth rate will add more to the population than the plan adds to output. It asks for a small
  family-planning pilot (S-9), as India's First Plan did (R; amount to be fact-checked).
- **Total investment over the five years is about Rs 245 crore**, rising from 8.2% to 10% of a growing national income.
  The public plan is Rs 80 crore of that, about a third. The rest is private: replanting rubber and tea, coir and
  cashew works, banks' lending to trade and industry, and housing. The Board counts on private investment holding its
  share. It does not plan it.
- **The export assumption is conservative.** The Board assumes export prices stay near their 1953 level, not the boom's.
  Rubber is at about twice its 1949 price and pepper near it. Any rise above that goes to the Commodity Stabilisation
  Fund and the Development Fund, not the budget (as the 1950 Act requires).

The **risks** listed in chapter 3 are:
- a further fall in export prices;
- a bad monsoon, since a harvest 10% short would double the rice imports;
- the cost of rationing, since the ration subsidy (Rs 271 lakh in ME 1129) is outside the plan and competes with it;
- slow foreign finance (the World Bank has not lent for Sengulam);
- the rising cost of schools and health once the new institutions open.

### A4. Employment (chapter 4)
The labour force grows by about 160,000 a year, about 800,000 over the plan. The Board estimates the plan's own
employment as follows (◆):

| Source | Jobs created over the plan | Note |
|---|---:|---|
| Construction under the plan (works, power, buildings) | 70,000 | at peak; about half lasting |
| Teachers, health and other public services | 12,000 | 5,700 teachers (S-1), nurses, health workers |
| Power-based and state industry | 8,000 | FACT, titanium, the Alwaye plant, the dock (projects.yaml: 1,850 direct jobs) and their suppliers |
| Village and small industries | 40,000 | coir cooperatives, handloom, cashew |
| Agriculture, irrigation and fisheries | 70,000 | newly irrigated land, Kuttanad, the Neendakara fisheries |
| **Total** | **about 200,000** | about a quarter of the new entrants |

The document is plain that the plan **will not absorb the growth of the labour force**. The rest must find work in
private trade, the plantations, the towns, and work abroad (Ceylon, Malaya, the Gulf ports). The Board recommends:
- an employment exchange in every division;
- a register of the educated unemployed, of whom there are 55,000.

### A5. Financing the plan (chapter 5)

| Source | Rs lakh | Share | Note |
|---|---:|---:|---|
| Current revenues at 1953 rates of tax, after non-plan spending | 3,500 | 43.8% | revenue about Rs 2,700 lakh a year, rising with income; non-plan spending covers administration, police, the Defence Force, the ration subsidy, foreign service and interest |
| Additional taxation | 1,000 | 12.5% | tax from 5.2% to 6.0% of national income: see below |
| Development Fund balances and future windfall duties | 300 | 3.8% | the Fund's education and health balance, less the industry overdraft |
| Internal borrowing: public loans, small savings | 1,500 | 18.8% | two public loans; a postal small-savings drive |
| External assistance | 400 | 5.0% | Canada's Colombo Plan equipment grant for Sengulam (granted October 1952); the World Bank loan sought for the Cochin dry dock (40% of Rs 200 lakh); other Colombo Plan and Point Four aid hoped for |
| Deficit financing: Reserve Bank ways-and-means advances | 1,290 | 16.1% | the gap; capped so the RBK's reserves stay above six months of imports |
| **Total** | **7,990** | 100% | |

The Board proposes these **additional taxes**. Each is a recommendation; the cabinet decides:
- extend the agricultural income tax from Travancore-Cochin's estates to Malabar's and Canara's large holdings;
- an export cess on rubber, tea and coffee for research and replanting;
- a higher general sales tax on goods that are not food;
- a betterment levy on land newly irrigated by the plan's projects.

On **deficit financing**, the document sets a ceiling of about one-sixth of the plan. India's First Plan relied on
deficit financing on a similar scale (R; India's figure to be fact-checked). The Board warns that beyond this, prices
and the reserves would suffer under a fixed rate with India.

### A6. Phasing (chapter 6)
The Board phases the outlay by budget year, rising 4% a year (A-J3i):

| Budget year | ME | Rs lakh |
|---|---|---:|
| 1953–54 | 1129 | 1,475.3 |
| 1954–55 | 1130 | 1,534.3 |
| 1955–56 | 1131 | 1,595.6 |
| 1956–57 (mid-term review) | 1132 | 1,659.5 |
| 1957–58 | 1133 | 1,725.8 |
| **Total** | | **7,990.5** |

### A7. Kerala's plan beside India's

| India's heads (R) | India, % of Rs 2,069 crore (R) | Kerala's heads | Kerala, Rs lakh | Kerala, % |
|---|---:|---|---:|---:|
| Agriculture and community development | 17.4 | W-1, W-6 | 551.5 | 6.9 |
| Irrigation and power | 27.2 | W-2, I-1 | 1,300.0 | 16.3 |
| Industry and mining | 8.4 | I-2 to I-5 | 1,135.1 | 14.2 |
| Transport and communications | 24.0 | W-4, W-5 | 660.0 | 8.3 |
| Social services | 16.6 | S-1 to S-11 | 3,293.9 | 41.2 |
| Rehabilitation | 4.1 | — | — | — |
| Other | 2.5 | — | — | — |
| (no Indian head) | — | W-3 Food | 1,050.0 | 13.1 |
| **Total** | 100 | | **7,990.5** | 100 |

**Per head:** India's plan is about Rs 57 a head (Rs 2,069 crore for 361 M people). Kerala's is about Rs 43 (Rs 79.9
crore for 18.7 M).

**How the two plans differ.** Kerala's counts teachers' and hospitals' running costs, which India's mostly did not.
Without them Kerala's per-head capital outlay would be well under India's. Kerala's plan is a plan of schools,
hospitals, food and power. India's is a plan of dams, railways and agriculture. Three things explain the difference:
- Kerala's railways were bought in 1947 and its harbour is built;
- Kerala has no great river project to make;
- its social services were already the subcontinent's best and the most costly to keep.

---

## Part B. The sector chapters

Each head below gives its outlay, aims, schemes, targets for 1957–58 and the Board's policy recommendations. Schemes
already in the Development Fund's pipeline (`sim/params/projects.yaml`) are marked **(pipeline)**. Schemes the plan
proposes that the engines do not have are marked **(new; not in the engines)**.

### Industry and power: Rs 1,785.10 lakh

| Head | Rs lakh |
|---|---:|
| I-1 Power | 650.00 |
| I-2 Large and medium industry and minerals | 520.00 |
| I-3 The Cochin ship-repair dry dock | 200.00 |
| I-4 Village and small industries | 255.00 |
| I-5 Industrial finance and research | 160.10 |
| **Total** | **1,785.10** |

#### I-1 Power (Rs 650 lakh)
**Diagnosis.** Kerala has 38.5 MW installed at Pallivasal, all of it in use. The plantations, FACT and the minerals plants
are already waiting for power.

**Schemes:**
- **Sengulam hydro-electric scheme, 48 MW** (pipeline; Rs 600 lakh in all, building since August 1951, first power due
  in 1954). The plan carries the remaining cost. Canada's equipment grant, 15% of the cost, is counted under A5.
- **Transmission:** a 66 kV line from Sengulam to Alwaye and Kalamassery, and on to Trichur and Shoranur, to carry power
  into Cochin and Malabar (new; not in the engines).
- **Neriamangalam hydro-electric scheme:** investigation and first works in the plan; construction mainly in the second
  plan (new; not in the engines). In our history Travancore-Cochin approved Neriamangalam in 1954 (R).
- **Rural electrification:** about 150 villages and the pump sets for Kuttanad dewatering (new; not in the engines).

**Targets, 1957–58:**
- installed capacity **86.5 MW** (38.5 MW plus Sengulam's 48 MW);
- Neriamangalam under construction.

For comparison, Travancore-Cochin's real installed capacity rose from about 36 MW at the start of the plan, as the
Review records (R).

**Recommendations:**
- an Electricity Board, independent of the Public Works Department, by 1955;
- bulk tariffs for power-based industry, set to recover cost over twenty years.

#### I-2 Large and medium industry and minerals (Rs 520 lakh)
**Diagnosis.** Kerala's minerals (ilmenite, monazite, rutile, zircon) and its harbour are its industrial assets. The
state holds half the modern capital and works through joint companies.

**Schemes:**
- **FACT expansion, Alwaye** (pipeline; Rs 120 lakh, the state's 51%): 23,000 t of ammonium sulphate a year. In our
  history FACT drew up a multi-phase expansion in 1954 (R).
- **Kerala Titanium pigment expansion** (pipeline; Rs 73 lakh, the state's 52%): 1,660 t of titanium dioxide a year.
- **Alwaye rare-earths and thorium plant, second stage**: double it from 1,500 t to 3,000 t of monazite a year (new;
  not in the engines). The real plant at Alwaye doubled to 3,000 t during India's First Plan (R).
- **A newsprint and paper study** at Punalur, using the hills' reeds and softwood (new; not in the engines).

**Targets, 1957–58:**
- fertiliser output doubled;
- titanium dioxide 1,660 t a year;
- monazite processed 3,000 t a year.

**Recommendations:**
- keep the joint-company model, with the state holding 51%;
- no new wholly-state factories where a partner can be found;
- a **minerals policy**: royalties, no export of raw monazite (as the Atomic Minerals Act), and processing at home.

#### I-3 The Cochin ship-repair dry dock (Rs 200 lakh)
**Scheme.** The dock is in the pipeline: 40 ships repaired a year and 600 jobs. A World Bank loan for 40% of the cost has
been sought; its answer is due in January 1954.

**Target, 1957–58.** The dock is complete or nearly so. It has a 48-month build from 1953.

**Recommendation.** Ship repair first and shipbuilding later; a training school for shipwrights at Cochin.

#### I-4 Village and small industries (Rs 255 lakh)
**Diagnosis.** Coir, cashew and handloom employ about one worker in five. The coir trade is in the hands of middlemen,
and cashew depends on imported raw nuts.

**Schemes** (new as plan schemes; not in the engines):
- **Coir cooperatives:** about 150 primary societies and two central marketing societies. In our history
  Travancore-Cochin formed 120 primary coir cooperatives, two central marketing societies and 22 husk (thondu)
  societies during the First Plan (R).
- **Handloom:** weavers' cooperatives at Balaramapuram, Kannur and Kasaragod, with dyeing and finishing centres.
- **Cashew:** a raw-nut purchase scheme to steady the factories' supply; inspection for export grades.
- **An industrial estate** at Ernakulam with sheds for small works.

**Targets, 1957–58:**
- a third of coir yarn sold through cooperatives;
- 40,000 jobs.

**Recommendations:**
- a Coir Board for Kerala;
- minimum wages in coir and cashew kept under review (raised in 1952);
- no machinery in the coir trade that would displace hand-spinners during the plan.

#### I-5 Industrial finance and research (Rs 160.10 lakh)
**Schemes:**
- a **Kerala Industrial Finance Corporation**, to lend for medium industry (new; not in the engines; the Fund's private
  credit account, Rs 116 lakh, is its seed);
- the **Kerala Industrial Reconstruction Institute (KIRI):** pilot plants for rubber goods, coconut products and
  ilmenite processing;
- the University of Travancore's applied chemistry.

**Recommendation.** Lending at a fixed margin over the RBK rate, with the state's guarantee.

### Works and food: Rs 2,911.51 lakh

| Head | Rs lakh |
|---|---:|
| W-1 Agriculture, animal husbandry and fisheries | 330.00 |
| W-2 Irrigation and flood control | 650.00 |
| W-3 Food: procurement, storage and distribution | 1,050.00 |
| W-4 Roads and bridges | 480.00 |
| W-5 Ports, inland waterways and the West Coast Canal | 180.00 |
| W-6 Community development and the panchayats | 221.51 |
| **Total** | **2,911.51** |

#### W-1 Agriculture, animal husbandry and fisheries (Rs 330 lakh)
**Diagnosis.** Paddy yields are low, and the coconut and pepper gardens are old. The fisheries are worked from
canoes.

**Schemes:**
- seed farms, one in each division;
- the Japanese method of rice growing in demonstration plots;
- distribution of manure and fertiliser through cooperatives, using FACT's output at home;
- coconut and pepper nurseries, with replanting of old gardens;
- a smallholders' rubber replanting subsidy;
- veterinary dispensaries and cattle-breeding centres;
- for fisheries, Kerala's share of the **Indo-Norwegian project** at Neendakara and Sakthikulangara (Kerala's own
  agreement with Norway, November 1952), plus fishermen's cooperatives and ice plants.

**Targets, 1957–58:**
- rice **1.25 Mt** (1.06 Mt in 1952), with W-2;
- 40,000 acres of coconut replanted;
- a mechanised fishing fleet working from Neendakara.

**Recommendations:**
- a **graduated paddy levy** (adopted January 1953) kept, with procurement prices announced before sowing;
- agricultural credit through cooperatives;
- the Board recommends **an inquiry into a ceiling on landholdings** (see P5). In our history Travancore-Cochin
  formulated ceiling proposals and introduced a bill that lapsed in 1956 (R).

#### W-2 Irrigation and flood control (Rs 650 lakh)
**Diagnosis.** Kerala's rice lands depend on the monsoon. Kuttanad, below sea level, floods and takes in salt water.

**Schemes** (new as plan schemes; not in the engines):
- **Peechi, Chalakudy, Wadakkanchery, Neyyar and the Perinchani reservoir** (Kodayar extension). These are the real
  Travancore-Cochin projects of 1951–56 (R).
- In Malabar, **Malampuzha**. In our history it was built by Madras and finished in 1955; here it is Kerala's own.
- In Kuttanad, **permanent bunds and a salt-water barrier study**.

**Targets, 1957–58:**
- **60,000 acres** newly irrigated;
- **120,000 acres** protected from flood and salt;
- **56,000 acres** given stable irrigation by Perinchani.

For comparison, the six real Travancore-Cochin projects were planned to irrigate 109,800 acres in the end, protect
121,000 and stabilise 56,000. Against a plan-period target of 17,000 acres, they irrigated 43,000 (R).

**Recommendation.** A betterment levy on newly irrigated land (A5), and water rates that recover running costs.

#### W-3 Food: procurement, storage and distribution (Rs 1,050 lakh)
**Diagnosis.** In ME 1129 the food department's handling loss is Rs 269–299 lakh a year: procurement, carriage, storage
and wastage on about 0.3 Mt of ration rice. This is apart from the ration subsidy (Rs 271 lakh), which the plan leaves
out of its count.

**The Board's aim** is to bring the handling cost down from about Rs 300 lakh a year to about Rs 180 lakh by 1957–58, so
the five-year cost is Rs 1,050 lakh rather than the Rs 1,500 lakh the present rate implies.

**Schemes:**
- warehouses and godowns at Alleppey, Cochin, Calicut and Quilon, about 60,000 t of storage;
- rice mills under cooperatives;
- moving ration rice by water rather than by road.

**Targets, 1957–58:**
- the handling loss down by 40%;
- storage for three months of the ration's needs;
- rice imports halved with W-1 and W-2.

**Recommendations:**
- keep the ration issue price under review;
- the food price-equalisation account (1953) to carry a margin in good years.

#### W-4 Roads and bridges (Rs 480 lakh)
**Diagnosis.** Kerala has 7,500 road miles. The journey from Trivandrum to Mangalore is long, and Malabar and Canara
are short of bridges.

**Schemes:**
- the **north–south trunk road** finished as an all-weather road from Trivandrum to Mangalore, with bridges over the
  Bharathapuzha, the Korapuzha and the Netravati crossings;
- feeder roads in the high ranges and Wayanad;
- village roads under the panchayats (W-6).

**Target, 1957–58.** **8,500 road miles** (+1,000). The engines' road pipeline holds about 1,000 miles of works.

**Recommendation.** The state road transport corporation (1952) to run the trunk routes.

#### W-5 Ports, inland waterways and the West Coast Canal (Rs 180 lakh)
**Schemes:**
- Cochin's berths;
- the minor ports of Alleppey, Quilon, Calicut, Tellicherry and Mangalore;
- the **West Coast Canal** from Trivandrum to Badagara cleared and deepened for country craft (new; not in the
  engines).

**Target, 1957–58.** The canal navigable from Trivandrum to Tirur all year.

#### W-6 Community development and the panchayats (Rs 221.51 lakh)
**Diagnosis.** The Panchayats Act 1953 gives Kerala elected village councils. India launched its Community Development
Programme in October 1952 (R).

**Schemes:**
- about **40 development blocks** of about 100 villages each by 1958, each with an extension officer and village-level
  workers;
- matching grants to panchayats for wells, village roads and schools.

**Target, 1957–58.** Every panchayat elected and a block covering a third of the villages.

**Recommendation.** Training for village-level workers at two centres. The Indo-Norwegian project at Neendakara serves
as the model of a community project.

### The social services: Rs 3,293.86 lakh

| Head | Rs lakh |
|---|---:|
| S-1 General education (primary and secondary, school buildings) | 1,680.00 |
| S-2 The university and colleges | 250.00 |
| S-3 Technical education and scholarships abroad | 180.00 |
| S-4 Teacher training | 70.00 |
| S-5 Medical education | 250.00 |
| S-6 Hospitals, dispensaries and rural health centres | 330.00 |
| S-7 Disease control (malaria, filaria, smallpox, cholera, tuberculosis) | 210.00 |
| S-8 Water supply and sanitation | 90.00 |
| S-9 Family planning (pilot) | 10.00 |
| S-10 Backward classes and the Harijans | 120.00 |
| S-11 Labour welfare and housing | 103.86 |
| **Total** | **3,293.86** |

#### S-1 to S-4 Education (Rs 2,180 lakh)
**Diagnosis.** Adult literacy is 62.4%: Travancore and Cochin about 65%, Malabar 60%, Canara 54%, and women well behind
men. Kerala has about 9,100 schools and 27,300 teachers. The schools head is Rs 476 lakh a year, the largest
development head in the budget.

**Schemes:**
- **Schooling to age eleven, free and universal, by 1958.** New schools go first to Canara, Malabar and the high ranges,
  and to the Scheduled Castes' settlements.
- the **school buildings programme** (pipeline; Rs 20 lakh a year);
- **teacher training colleges** (pipeline; opened December 1953) and two more in Malabar (new; not in the engines);
- the **three polytechnics** at Alwaye, Quilon and Calicut (pipeline);
- an engineering college for Malabar (new; not in the engines);
- **scholarships abroad** (pipeline; Rs 5 lakh a year);
- the University of Travancore's science departments.

**Targets, 1957–58:**
- **33,000 teachers** (+5,700);
- enrolment of the 6–11 age group from about four-fifths to all;
- adult literacy rising towards two-thirds by the 1961 census.

**Recommendations:**
- a **Kerala Education Bill** to make primary schooling free and compulsory, and to regulate teachers' pay in aided
  schools. The Board recommends; it does not draft. In our history this was the 1957 Kerala Education Bill (R).
- a separate university for Malabar and Canara studied before 1958.

#### S-5 to S-9 Health (Rs 890 lakh)
**Diagnosis.** The death rate is 17.7 (1952) and falling. Malaria in the hills and filaria on the coast are the main
endemic diseases, and cholera returns in the dry months. There are 7,000 hospital beds, about 0.38 per 1,000
people.

**Schemes:**
- **Medical education:** Trivandrum Medical College completed (pipeline; first students 1951), and **Calicut Medical
  College** (pipeline; its New Zealand grant was declined in March 1953, so the plan carries the whole cost).
- **Rural health centres:** the third batch of ten (pipeline; October 1953), then three more batches (new; not in the
  engines), to reach 60.
- **Disease control:** malaria and filaria control by DDT spraying across all endemic taluks; smallpox vaccination;
  cholera inoculation in the dry months; BCG vaccination against tuberculosis.
- **Water supply:** protected water for the main towns, and wells for 1,000 villages.
- **Family planning (S-9):** a pilot of clinics at Trivandrum and Calicut, and a study of the population's growth.

**Targets, 1957–58:**
- **8,600 hospital beds**;
- **300 dispensaries**;
- **60 rural health centres**;
- the death rate **14 per 1,000**;
- no malaria deaths in the high ranges.

**Recommendations:**
- a Public Health Act;
- notification of cholera and smallpox in every panchayat.

#### S-10 Backward classes and the Harijans (Rs 120 lakh)
**Diagnosis.** Literacy among the Scheduled Castes is far behind. The kudikidappukars are protected from eviction by the
1953 Act but own nothing.

**Schemes:**
- scholarships and hostels for Scheduled Caste and tribal students;
- **house sites for kudikidappukars**, about 10,000 families;
- tribal welfare in Wayanad and the high ranges: forest labour cooperatives, schools and dispensaries.

**Target, 1957–58.** A hostel in every taluk and 10,000 house sites.

**Recommendation.** The reserved seats due under the 1954 Act are matched by reserved places in the colleges, in the
proportion of the population.

#### S-11 Labour welfare and housing (Rs 103.86 lakh)
**Schemes:**
- **plantation labour housing** under a Plantations Labour Act (the Board recommends it);
- employment exchanges (A4);
- low-cost housing in Trivandrum, Cochin and Calicut;
- fishermen's housing on the coast.

**Recommendations:**
- a standing tripartite labour council (state, employers and unions);
- minimum wages reviewed every two years.

---

## Part C. The targets in one table

| Target, 1957–58 | Base | Target | Head |
|---|---:|---:|---|
| National income, constant prices | Rs 512 crore (1952) | Rs 594 crore | A3 |
| Growth, a year | 1.3% | 3.0% | A3 |
| Income per head, constant prices | Rs 281 | Rs 283 | A3 |
| Investment, % of national income | 8.2% | 10.0% | A3 |
| Tax, % of national income | 5.2% | 6.0% | A5 |
| Rice harvest | 1.06 Mt (1952) | 1.25 Mt | W-1, W-2 |
| Rice imports | about 0.30 Mt | 0.15 Mt | W-3 |
| Newly irrigated land | — | 60,000 acres | W-2 |
| Land protected from flood and salt | — | 120,000 acres | W-2 |
| Installed power | 38.5 MW | 86.5 MW | I-1 |
| Road miles | 7,500 | 8,500 | W-4 |
| Teachers | 27,300 | 33,000 | S-1 |
| Hospital beds | 7,000 | 8,600 | S-6 |
| Dispensaries | 240 | 300 | S-6 |
| Rural health centres | 20 (+10 building) | 60 | S-6 |
| Death rate, per 1,000 | 17.7 | 14 | S-7 |
| Coir yarn through cooperatives | — | a third | I-4 |
| Development blocks | — | 40 | W-6 |
| Jobs created by the plan | — | about 200,000 | A4 |

---

## Part D. Decisions for the user

| # | Decision | Options | Recommendation |
|---|---|---|---|
| P1 | **Make this the plan's content.** It adds detail to an approved event (July 1953). | (a) Approve, with a dated note on `timeline/1953/07.md` and the full text in the wiki page [[First Five-Year Plan (Kerala)]] and a new page for the plan document; (b) approve the outlook and sector chapters, with heads and figures to be revised; (c) not now | **(a)**. The numbers are reconciled to the canon totals, and none contradicts approved text |
| P2 | **The growth target** | (a) **3.0% a year**: investment 9% ÷ capital-output ratio 3, income per head about level; (b) 2.1% a year, as India's First Plan (R): modest, but income per head would fall; (c) 4% a year: ambitious, and per head would rise 1.4% a year | **(a)**. It follows from the Board's own method and gives the plan its honest message: stopping the fall |
| P3 | **Schemes the engines do not have** (Neriamangalam, the transmission line, the second Alwaye stage, the irrigation projects, Kuttanad, the West Coast Canal, more health centres, an engineering college). Under "Plan text only" they will not be built in the runs, so the 1956 review and later pages would find them unbuilt. | (a) Keep them, and add each to the development pipeline when its year comes, through the year proposals (1954 for Neriamangalam's investigation and the irrigation projects), with costs from research; (b) name only the pipeline schemes now and leave the rest as "studies"; (c) keep them as aims and accept the shortfall the runs produce | **(a)**. This keeps the plan text-only today, but gives each year's proposal a list to draw on. Without it, the plan's schemes and the World drift apart |
| P4 | **Family planning** | (a) a pilot, Rs 10 lakh (S-9), as India's First Plan made a small provision (R); (b) none in the first plan | **(a)**. With a 2.6% growth rate the Board would raise it, and it costs little |
| P5 | **Land ceilings** | (a) the Board recommends an inquiry; legislation is the cabinet's choice in a later year proposal; (b) it is silent | **(a)**. It records the Board's view without committing the government. Travancore-Cochin did this in our history (R) |
| P6 | **The food head** | (a) shown as its own head, W-3 Food, with an aim to cut handling losses 40%; (b) folded into "works" without comment | **(a)**. It is honest about what the canon outlay contains |

**What follows approval.** These steps are mine to do on approval:
1. Expand `wiki/economy/first-five-year-plan-kerala.md` and add a dated note under Draws and decisions on
   `timeline/1953/07.md`.
2. Add the plan's targets to the 1954 kickoff, as the yardstick the 1956 review reads.
3. Under P3(a), queue the scheme list for the 1954 year proposal.
4. Fact-check the real anchors marked "to be fact-checked" (India's family-planning provision and deficit financing).

**A-EC-G2.** It is still open. The Board's 3% target sits well above the econ engine's recent 1.5–1.8% trend. If the
trend stands, the 1956 review will find growth short of target; if A-EC-G2 is refitted at the 1954 kickoff, it may not.
Either is a fair outcome. The target is the Board's forecast, not the engine's.

## Sources
- Planning Commission, Government of India, *Review of the First Five Year Plan* (1957):
  - investment from about 5% to about 7% of national income, and a target of Rs 3,500–3,600 crore (ch. 1, para 15);
  - Travancore-Cochin's six irrigation projects and their acreages, and the provision of Rs 5.78 crore (p. 157,
    para 36);
  - Travancore-Cochin's power capacity (para 57);
  - the coir cooperatives (120 primary, two central, 22 thondu societies);
  - the Indo-Norwegian project (1953);
  - the Travancore-Cochin ceiling bill (lapsed March 1956);
  - the Alwaye monazite plant doubled to 3,000 t.

  Text: https://archive.org/download/dli.ernet.471571/471571-Review%20Of%20The%20First%20Five%20Year%20Plan_djvu.txt
- India's First Plan: outlay Rs 2,069 crore (later Rs 2,378 crore); sector shares; growth target 2.1%, achieved 3.6%.
  https://en.wikipedia.org/wiki/First_Five-Year_Plan_(India). Also `research/real/1951.md` and `research/real/1952.md`.
- Capital-output ratio of 3 in India's First Plan: secondary sources (study guides), to be fact-checked.
- Project costs and unit costs: `research/real-project-costs-1945-1960.md`, `sim/params/projects.yaml`,
  `sim/params/capacity.yaml`.
- The World: run `world-1953-01_1953-12-steer-s1953`, its `world_approved` state, `timeline/1953/_year.md`
  ("Annual engines"), `state/world-state.md` ("State at 1 January 1954").
