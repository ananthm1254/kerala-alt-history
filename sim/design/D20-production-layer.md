# D20: the production layer (goods, techniques, establishments, markets)

Status: **approved in outline by the user 2026-11-15** ("120 is fine ... start the build till completion autonomously all
phases"). The engine is built **shadow-only**: it changes no approved year and no live number until the user switches
it live (default live year 1961, the user to confirm). Build state: `sim/kerala_sim/prod/STATUS.md`.

## 1. Why
The econ engine (`sim/kerala_sim/econ/`) makes 13 sector aggregates with catch-up productivity. Since 1954 it has
needed a flat +1% a year to reach the real trend (A-EC-G3/G4). Nothing in it says *why* Kerala grows: which plant was
built, which machine replaced which hands, who lost work when the coir yards mechanised. D20 adds the layer under the
sectors: about 125 goods, the techniques that make them, the establishments that use the techniques, the markets
where goods meet demand, and the arrival and spread of new technology. It is Victoria 3's
buildings/production-methods/pops/markets loop at the detail of real classifications and real data.

## 2. Objects

| Object | What it is | Where |
|---|---|---|
| Good `g` (125) | A product or service. Volume unit: **Rs lakh at 1958 prices** (constant-price volume; physical units are a per-good conversion where known). Each belongs to one of the 13 econ sectors, is tradable or not, and maps to a household spending category | `params/prod/goods.csv` |
| Technique `τ` | A recipe for one good: inputs per unit of output (goods, from the input-output table), labour per unit by **5 skill tiers** (unskilled, semi-skilled, skilled, technical, managerial), capital per unit of capacity and its imported share, energy, minimum scale, learning rate, the real year it becomes available (world, India) and its prerequisites (power, port, road, skills, licence) | `params/prod/techniques.csv` |
| Establishment `e` | A **named works** (FACT, the tyre works, Kayamkulam) or a **bin** of identical small units (count × representative unit) by good × technique × division × owner type × size class. Carries count, capacity per unit, vintage, efficiency `z`, profit history | kernel state; opening stock built from `params/prod/` and the approved 1958 run |
| Owner | households (by class), domestic groups (the 469 firm groups), state, foreign, co-operative | |
| Market | per good: tradables at border price × exchange rate × (1 + tariff) + transport wedge; non-tradables clear by division with slowly adjusting prices | |
| Setup | an industrial setup (port, industrial estate, refinery, power station, cluster, export zone) that changes the conditions of the establishments in its area and may bring its own works | `params/prod/setups.yaml` |

## 3. The annual step (kernel, `sim/kerala_sim/prod/`)
1. **Prices.** Tradables: the border price path (drivers, world markets) × the exchange rate; until a good has its
   own world series it follows its econ sector's price. Non-tradables: last year's price.
2. **Final demand by good.** Household consumption (econ's C) split by the household categories
   (`rice, other_food, clothing, fuel_light, housing_services, other`) and fixed within-category shares moved by
   income elasticities; government purchases (public goods and construction); investment by a capital-goods
   composition (construction, machinery, electrical, vehicles); exports of tradables: base exports × world demand ×
   relative price^(−σ).
3. **Supply and clearing.** Capacity by good = Σ_e count × capacity × z. Each establishment runs when its unit
   variable cost ≤ price (merit order). Intermediate demand is `A·x`; the Leontief system is solved by a few fixed-
   point passes. Tradables: domestic output is what is profitable; the gap is imported or the surplus exported.
   Non-tradables: output = min(demand, capacity), price moves by (demand / capacity)^(1/η), partially.
4. **Labour.** Demand by skill tier = Σ labour coefficients × output. Supply by tier from population, participation
   and schooling (literacy, secondary, graduates). Wages by tier move with tightness; the educated queue shows up as
   unemployment in the upper tiers.
5. **Profit** per establishment = sales − inputs − wages − depreciation.
6. **Investment.** Expansion when the profit rate beats the hurdle (the firms engine's hurdle where it exists);
   entry of bin units by Poisson in the expected margin; exit after two loss years. Named works expand only by
   decision (steer, government agent, a setup) or by a logged reinvestment rule.
7. **Technique switching (adoption).** For each available successor technique: unit cost with annualised capital
   `κ(r + δ)`; gain `G = (c_old − c_new)/c_old`; share converted this year
   `s = s_max · logistic(k(G − g0)) · F`, where `F` is the product of the frictions: union resistance in the sector
   (labour engine), licence or reservation policy, skilled workers available, power reliability, credit. Converting
   needs the new technique's capital. Many establishments × this rule give S-shaped diffusion, backtested against
   real diffusion data.
8. **Learning.** `z_τ = (cumulative output / base)^b`, capped; a setup can add a capped cluster bonus.
9. **Environment.** Energy use, CO2 from fuels, water use and an effluent index per technique (coir retting,
   chemicals, rayon, mineral sands).
10. **Aggregation.** Value added, employment, capital and investment by econ sector and division. The kernel also runs
   a **frozen twin** (no technique switches, no learning) and publishes the **index** = real value added /
   frozen-twin real value added by sector: the part of growth that the techniques explain.

## 4. How it joins the World
- New World engine `prod` (phase `market`, cadence A, January), reading `~econ.year`, `~econ_m.sector_month`,
  `~labour.month`, `~firms_agent.hurdle`, `~development.power`, `~demography.*`, `~money.month`. Mode: **off to
  1958, shadow from 1959-01**. In shadow it posts nothing and nothing reads it.
- **Base year 1958 = the approved run.** At its first step the engine scales its opening stock so that each sector's
  value added and employment equal the approved 1958 `econ.year` exactly (shares × GDP 629.3 crore, workers 6,952k).
  Within a sector the split by good comes from the research data or, if missing, a logged assumption.
- **Going live (later, a separate approval).** (a) `prod.index` enters econ_m by the existing `output_from` /
  `mode: index` form, the same way the plantations engine does (so growth is not counted twice); (b) for the sectors
  whose index is live, the TFP addition A-EC-G3/G4 is set to zero (the techniques now carry that growth);
  (c) labour demand by tier feeds the labour engine; (d) expansions and switches post to the investment register.
  Each is its own switch in `params/prod/prod.yaml` (`live_from`, default 9999).
- **Named works** come from approved canon: the opening works of 1958 (research list, filtered to what exists in
  this world) and every project in `params/projects.yaml` when the development engine commissions it.

## 5. Real mode and backtests
The kernel runs standalone in real mode (Kerala inside India, real drivers, real technique arrivals) for 1960–1990:
sector shares, factory employment (ASI), traditional-industry employment, HYV rice share, mechanised fishing boats,
powerloom share, electricity per head. Pass bars are written before the first run and not moved.

## 6. Data and assumptions
Coefficients come from India's input-output tables (`sim/data/manual/prod_io_india.csv`), the industry base from ASI
and Census 1961 (`prod_kerala_industry_1958_61.csv`, `prod_large_works_1958.csv`), technology dates and diffusion from
`prod_tech_catalogue.csv` and `prod_tech_diffusion.csv` (research notes in `research/prod/`). Where a number is not
sourced it is a logged assumption `A-PD-n` in `sim/ENGINES.md` with a range. Nothing is invented as fact.

## 7. Phases
| Phase | Content |
|---|---|
| P0 | This design, the goods list, the data research |
| P1 | Kernel (goods, techniques, establishments, market, labour, aggregation, frozen twin); 1958 calibration; World engine `prod` in shadow from 1959 |
| P2 | Traditional industries: coir, cashew, handloom, beedi, tiles, fishing craft, with mechanisation and union resistance |
| P3 | Technology catalogue and adoption; diffusion backtests |
| P4 | Services and transport (trade margins, road, water, ports, hotels, tourism, banking, IT dormant) |
| P5 | Agricultural techniques (HYV, fertiliser, tractors) joined with the agriculture engine's tonnes |
| P6 | Industrial setups, clusters and linkages, named projects; environment accounts |
| P7 | Real-mode backtest 1960–90, `sim-validator` review, the live switches proposed to the user |

## 8. Decisions for the user (later)
1. The live year (default 1961) and which of the four live links to switch on.
2. Whether the TFP addition A-EC-G3/G4 is retired for sectors that go live.
3. Any named works or setups that are new canon (they come as steer or year-proposal items, never silently).
