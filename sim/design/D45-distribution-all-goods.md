# D45. Distribution of every good: the plan (D34 step 2)

*Written by Claude in the 1961 build session (2026-11-21), at the user's request: "Currently the distribution engine only does the rice
... try to add in all the goods possible. Or at least plan out." A plan, not yet built. It takes up D34 sections 3.2-3.3 ("Not built:
goods other than rice") and folds in the two ration items the user asked for in 1960 (builds C17, the dynamic subsidy; C19, the targeted
PDS), since all three are the same engine. Built in the 1962 builds (`collab/BUILDS-BEFORE-1962.md`, item A1 there), shadow first.*

## 1. What exists (checked 2026-11-21)
- **Distribution (D1, D34 first cut, 195 lines):** rice only. Price by node from the freight wedge, the storage rule on the national stock,
  the ration (cards, shops, entitlement, uptake, leakage). Links `ration_qty` (off) and `channels` (live since 1959).
- **Goods already modelled elsewhere, which this engine must reuse, not duplicate:**
  - **households_v2 (C1):** spending on 25 groups by cell (rice, other cereals, pulses, fish, meat and eggs, milk, edible oils, vegetables
    and fruit, sugar, spices, tea and coffee, prepared food, toddy and arrack, IMFL, tobacco, clothing, fuel and light, housing, durables,
    household goods, medical, education, transport, entertainment, other services). C1 is off (`households_v2.live_from` 9999).
  - **imports:** sugar, other food, cloth, kerosene and fuel, fuel inputs, raw cashew, machinery, intermediates, other consumer goods.
  - **commodity balances:** the export goods (rubber, tea, coffee, pepper, cardamom, coir, coconut oil, copra, cashew, fish, timber,
    mineral sands, manufactures) and the basket goods (rice, other food, cloth, fuel).
  - **agriculture** owns rice supply, stocks and imports; **fisheries** fish landings; **abkari** toddy and arrack; **trade** prices at
    the border.

## 2. Scope: which goods (the recommended set)
Goods are **traded groups**, not the 25 consumption groups one for one. A group whose price is set by services or rent (housing,
education, medical, transport, entertainment, other services, prepared food) has no distribution: it keeps econ's price.

| Good | Consumption groups it serves | Supply from | Ration good? | Storable (season) | Note |
|---|---|---|---|---|---|
| rice | rice | agriculture (paddy by district), imports | **yes** (as now) | yes (two harvests) | built |
| wheat and other cereals | other_cereals | imports (in real India largely US PL 480 wheat; sources for Kerala to be researched), local tapioca as a substitute | **yes** | yes | the ration's second grain; tapioca is the poor's substitute (a cross-price term in C1) |
| sugar | sugar | imports (India), a little jaggery | **yes** (levy sugar) | yes | |
| kerosene | fuel_light | imports | **yes** | yes | the lamp fuel; the largest non-food ration line in real Kerala |
| edible oil | edible_oils | coconut oil (coconut_coir sector), imports of groundnut oil | optional (a halt) | yes | local supply, price tied to copra |
| pulses | pulses | imports | optional | yes | |
| fish | fish | fisheries (landings by coast), perishable | no | no (a time cost) | the spatial case: coast to the hills |
| milk, meat and eggs, vegetables and fruit | milk, meat_eggs, veg_fruit | agriculture's other output (a share, A-DB) | no | no | perishable; local markets, small freight |
| spices, tea and coffee | spices, tea_coffee | plantations (home use) | no | yes | the export price sets the home price (trade) |
| cloth | clothing | traditional_mfg (handloom), imports | optional (controlled cloth) | yes | |
| toddy and arrack, tobacco | toddy_arrack, tobacco | abkari, imports | no | — | abkari keeps its own prices; only the freight wedge here |
| household goods, durables | household_goods, durables | manufactures, imports | no | yes | the margins matter more than freight |
| **producer goods:** cement, fertiliser, iron and steel | (prod inputs, construction) | imports, FACT (fertiliser) | controlled (permits) | yes | the D34 `location` link and the Plan's works |

**Recommended first step (the 1962 build):** the four ration goods (rice, wheat, sugar, kerosene) and four open-market goods with real
spatial spread (edible oil, fish, pulses, cloth). The rest come later, each as one row of the goods table, no new code.

## 3. The engine, per good, each month
The rice code becomes the general code; rice keeps its present numbers exactly (the 1959-60 shadow parity test).
1. **Supply by node:** production by division (the owning engine's output x its location shares) plus imports landed at the ports.
2. **Demand by node:** C1's spending on the good's groups by division and settlement, divided by the price; while C1 is off, econ's
   consumption share of the group x population (the LES groups).
3. **Prices:** the national price (econ's index for the group, or trade's border price for an export good) x the freight wedge from the
   cheapest source x (1 + the retail margin by settlement); renormalised so the national mean stays econ's (DB-U5). No gravity solve at
   first: the wedge from the nearest surplus node is enough for 11 nodes (gravity flows are step 3).
4. **Seasons:** the storage rule (A-DB-6) for storable goods, against the good's own harvest calendar (rice: two; coconut: flat; wheat,
   sugar and kerosene: none, so only the import rhythm and the stock).
5. **Ration:** for each ration good, cards, entitlement, uptake and leakage as for rice, with the good's own issue price, economic cost
   and stock.

## 4. The ration's own rules (C17, C19: the user's 1960 requests)
**The dynamic subsidy (C17; user, 1960 halt 3: "the subsidy should be a dynamic number, rather than a fixed rice price").**
- `distribution.pds.<good>.reprice`: how often the issue price is reset: `month`, `quarter` or `january` (today's rule, A-RT9c).
- `distribution.pds.<good>.subsidy_mode`: `rs_per_unit` (a set rupee subsidy, the issue price = cost - subsidy) or `share` (the issue
  price = cost x (1 - share)); `subsidy_rs` and `subsidy_share` as levers.
- **The budget's ration line** from the year's expected cost path (or the trailing twelve months, a lever), not 12 x the July month
  (A-RT8); the ledger checks what it books against what the treasury pays.

**The targeted PDS (C19; user, 1960 halt 3: subsidised grain for BPL households only, the rest at a government-controlled market price).**
- A **poverty-line card:** BPL households by the household cells' income against the line (`distribution.pds.bpl.line_rs` per head a
  month, or the share below it).
- **BPL entitlement** at the subsidised issue price; the **APL** households buy at a **fair price**: a ceiling on the open-market price
  (`distribution.pds.apl.margin` over economic cost), held by stock releases (`release_rule`: release when the open price exceeds the
  ceiling by more than `release_trigger`).
- `distribution.pds.mode`: `universal` (today) or `targeted`; a dated lever, so a halt can switch it.
- Effects: the subsidy falls; households above the line pay more (the household cells, through C1 or the LES); politics reads a
  **grievance among those who lose the universal card** (a hazard of protest by class and division) and a gain among BPL households.
- Comparators: Kerala's statutory rationing (1965, universal), India's targeted PDS (1997); research before the build.

## 5. Levers, links, steer
- **Levers** (all `distribution.*`, generated by `tools/gen_levers.py distribution` from the params file): per good the margins, the
  storage costs, the entitlement, the issue price and its repricing rule, the subsidy mode and size, the ration's coverage; for the PDS
  the mode, the line, the APL margin and the release rule. A halt moves any of them by `set_param`.
- **Links** (each `distribution.links.<name>.live_from`, 9999 until the user dates it): `ration_qty` (as now), `ration_goods` (the other
  ration goods' subsidy into the budget's ration line), `hh_prices` (relative prices by division into the household cells), `c1_prices`
  (into C1, once C1 is live), `prod_margins` (the trade sector's output from margins x flows), `location` (delivered input cost into the
  location logit), `food_need` (the import order from the PDS allotment), `politics` (the targeting grievance).
- **Catalogue:** `programme` rows for adding a ration good, opening shops, a targeted card scheme; the agent proposes them, the user decides.
- **Channels for the halt cards:** price gap by good, offtake by good, the subsidy by good, price dispersion, the lean-season rise.

## 6. Data the build needs (research first, a `researcher` brief in the 1962 build session)
- Kerala (Travancore-Cochin) open-market and ration issue prices, 1955-65, for rice, wheat, sugar and kerosene; the ration scales
  (ounces an adult a day) and the commodities on the card (Statistics for Planning; the Food Department's reports).
- Retail price spread by district for the eight first-step goods (Kerala's 1960s district price series, or the Labour Bureau's centres).
- The coconut oil and copra price link; fish price by coast and inland (the fisheries engine has landings).
- India's PDS commodities and issue prices, 1960s (the comparator).
Gaps are filled by estimate and marked (memory "fill data gaps by estimate").

## 7. Build phases (each shadow first; approved years replay exactly)
1. **Generalise to a goods table** with rice only, and prove parity with the 1959-60 shadow run.
2. **The eight first-step goods** (section 2), prices by node and season, the ration for wheat, sugar and kerosene; link `ration_goods`.
3. **C17's repricing and budget line** (levers, off until dated); then **C19's targeted PDS** (mode `universal` until dated).
4. Later: gravity flows, private and depot stocks by node, the islands' sea link, `prod_margins`, `location`, the remaining goods.

Size: steps 1-3 are about 600-900 lines with tests, a long build, so one Sonnet worker in the 1962 build session (CLAUDE.md, memory
"Lean dispatch briefs"); the research brief first.

## 8. Decisions for the user (proposed; the build takes the recommended ones)
- **DG-U1. The first-step goods:** (a) the eight in section 2 (recommended); (b) the four ration goods only; (c) all 15 at once.
- **DG-U2. Which goods the Kingdom's ration carries:** (a) rice, wheat, sugar, kerosene from the 1962 build's date, off until a halt or
  proposal dates each (recommended: a canon choice); (b) rice only.
- **DG-U3. The targeted PDS:** built off (mode `universal`), proposed about 1962-63 as the user said (recommended).
