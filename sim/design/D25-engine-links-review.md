# D25. Engine links review: which engines to link or deepen next (approved 2026-11-18)

*Status: **approved 2026-11-18** (user: "Yes take recommended": D25-U1 to U4 as recommended; `state/decisions.md`). Proposed the same day; asked by the user: "go through the full engine list and determine if any of those can be
interlinked or enhanced like the new production or finance engines". Nothing here is built.*

## 1. How the review was done
Four sources, merged into one graph of who reads whom (60 enabled engines, 243 links between engines):
1. **Traced reads.** A 1959-60 run from the approved 1958 World with every D20/D23/D24 switch on, with `World.get` and `World.put`
   wrapped to record each engine's reads and writes (182 links).
2. **Declared reads.** Each engine's `reads = (...)` tuple.
3. **Direct reads.** `world.by_key["x"]` access (43 links) and the D23/D24 link reads of the lag table (`links.read`), which bypass
   `World.get`.
4. **The bus.** Each engine's `handles = (...)` against the event kinds (22 kinds: floods, strikes, acts, bank failures and so on).

Then each engine was checked for the D20-D24 pattern (section 2), and each suspected gap was read in the code before it went in here.
The interaction matrix (`design/interaction_matrix.csv`) was the starting list; section 7 lists where it is out of date.

## 2. What "like production and finance" means
The pattern D20 to D24 settled on:
- **Shadow first.** The engine computes and publishes, nothing reads it, approved runs replay exactly.
- **Dated switches.** Each link to another engine is a `live_from` lever, 9999 (off) until the user sets a date.
- **Every number is a lever.** `params/<engine>.yaml` mirrored by `policy/params/<engine>.yaml` (`tools/gen_levers.py`), read through
  `world/levers.py overlay` each step, so a steering `set_param`, a catalogue instrument or an event can move it.
- **Logged assumptions** (A-xx-n in `ENGINES.md`) and a non-canon all-links check before any date is set.

Lever coverage today:

| Coverage | Engines |
|---|---|
| Every parameter a lever | prod, finance, education, research, the D23 links |
| A few hand-picked levers | government and public finance (`fiscal.*`, tax), payroll, capacity, econ, politics (`adapter.*`, `food.*`), labour (minimum wages), health (programmes) |
| Only the D23/D24 link switches | agriculture, demography, households, migration |
| None | the other 44 of the 60 enabled engines (hazard levers are read by the catalogue, not the engine) |

## 3. What the graph shows
**Isolated or dead-end engines** (compute things nothing uses):

| Engine | Reads | Read by | Note |
|---|---|---|---|
| `transport` | capacity (roads) | **nobody** | travel hours by mode and taluk price wedges are computed each January and unused |
| `sport` | nothing | nobody | football only (league and championship); matrix row SP01 (talent pool) missing |
| `people`, `festivals` | nothing | nobody (people: review tools only) | |
| `foreign` | **nothing** (`reads = ()`) | government, negotiations | relations move only on events; no trade, migrant or aid input |
| `identity` | nothing declared; government, politics by trace | government only | overlaps the legacy society engine's identity block |
| `capacity_state` | econ budget, money | government only | civil service "normalised to 1.0, no headcounts (NEEDS-DATA)"; payroll now has posts by cadre |
| `finance` (D22 G0-G9) | ledger, drivers, posts | finance_era, the development kit | built through G9, all shadow; banks, credit, household balance sheets reach no other engine |
| `worldmarkets`, `worldtrade`, `worldresponse`, `worldfate` (D17) | | each other | shadow by design |

**Legacy engines still in the live path:**
- `society` advances literacy, caste tension and identity each January with **policy paths held at 1947** (state school spending,
  "open" places, abolitions, the economic-mobility index). Its literacy is now anchored to education (D24 link `society_literacy`), but
  caste tension, which politics and government read, still ignores every policy since 1947.
- `population` is the legacy annual projection. Since 1957 it passes demography's totals on (A-DM2-12), but demography still takes its
  group anchors from `population.groups`, and agriculture reads `population.total` through it.
- `agriculture` / `agriculture_v2` and `money` / `money_v2` are pairs: a live engine and its shadow twin.

**Missing domains that the economy already implies:**
- **International migration.** Emigration lives inside the old annual econ package (`econ/migration.py`): Ceylon and Malaya-Burma only,
  the Gulf hook returns zero, and "population is the demography engine's, not reduced here": emigrants are never taken out of the
  population. `worldresponse` reports the gap: "the Kerala engines publish no emigrant flow by destination".
- **Land and tenure.** Households have owner, tenant and labourer classes, but nothing moves tenants to owners; the only class moves are
  labourer-to-worker, into the middle class, and distress sales. Canon: the Land Reforms Commission reports in 1959.
- **Power.** A kit inside development: base load grows at a fixed rate, supply is a list of hydro plants, rain does not touch hydro
  (matrix C02 missing), and demand is not read from the economy. Load-shedding events reach politics only.

## 4. Proposed packets, in suggested order
Each is built the D23/D24 way: shadow, switches at 9999, all parameters levers, assumptions logged, an all-links check.

| # | Packet | What it links | Why now | Size |
|---|---|---|---|---|
| **K1** | **Land and tenure** | a tenure stock by division x community x class on the households cells (owners, tenants by tenure type, labourers); acts (fixity, fair rent, ceilings, ownership transfer) as dated levers that move cells between classes; links: households incomes (rent no longer paid), agriculture (yields and investment by tenure), finance G4 (land price, collateral), politics and community (tenant and landlord grievance), legislature (bills from the Commission) | the Land Reforms Commission reports in 1959, the year about to run; D4 loop 6 has no engine | M |
| **K2** | **International migration** | an emigrant stock by destination (Ceylon, Malaya, Gulf states, Britain and the West) and by origin on demography's grid (division, community, sex, age, schooling); flows from wage gaps, networks and access; links: demography (removes and returns people: MG02), education (skills raise access: E04), foreign (visa and labour regimes: N03), households and finance (remittances by cell, deposits, land and building prices: MG01, D22 9.6), politics (MG03), worldresponse (the emigrant flow it asks for) | Kerala's largest story after 1970 and partly before; the twin and households already expect the flows | L |
| **K3** | **Finance live links** | D22's own deferred step: bank credit and the RBK rate into the firms' hurdle and investment; household credit access and debt into consumption and distress sales; branches into deposits by cell; land and gold prices into households and K1 | D22 suggests 1960-01 for G0-G3 live; finance is the largest built engine that changes nothing | M |
| **K4** | **Society v2: caste and community** | replaces the 1947-frozen society engine: caste distance, mobility and tension by division x community, driven by education attainment by community (D24), class and income by community (households), acts (temple entry, reservations, land reform), community organisations; feeds politics' caste grievance (S01), community endorsements (S02), communal-riot hazard (S03); merges identity's overlap | caste is a firm domain in the goals; today it runs on 1947 policy | M |
| **K5** | **Power and energy** | rain into hydro inflow (C02), demand from production's energy inputs and household electrification, plant building as projects (K6 kit), load shedding into production utilisation and the firms' hurdle | KSEB hydro is the backbone of 1950s-60s Kerala industry | M |
| **K6** | **Transport live** | the existing hours and wedges into prices by taluk, production's location of new capacity (D23 L5), migration's town pull, farm-gate prices (U10), relief logistics | an engine whose output is already computed and unused | S |
| **K7** | **Health links** | poverty and food deprivation by household cell into disease and mortality, payroll doctors and nurses into service capacity, water and sanitation (a small new stock), research into medical adaptation | health reads only climate, food, capacity and development today | S-M |
| **K8** | **Small links** | payroll headcounts into `capacity_state` (removes its NEEDS-DATA normalisation); trade dependence and the emigrant stock into `foreign`'s relations and leverage (N02); the D17 world price delta into commodities and plantations for goods where Kerala is a large exporter (rubber, pepper, coir, cashew) | each is a few dozen lines on an existing engine | S each |
| **K9** | **Sport and culture** | sport beyond football (cricket, athletics; the K2 tournament kit), a talent pool from demography, schooling, income and club finance (SP01); people's deaths into actors | matters for the encyclopaedia more than the numbers | M |

## 5. A lever sweep (independent of the packets)
44 engines read their parameters straight from YAML, so a steering file can only move the few hand-picked levers. A sweep would, engine
by engine: generate `policy/params/<engine>.yaml` with `tools/gen_levers.py`, read the engine's parameters through `levers.overlay` each
step, and add a test that a dated change acts in its month (the check made by hand for education, research and links on 2026-11-18).
With every lever's changes empty, runs replay exactly. Suggested: do it as each engine is next touched, or as one mechanical pass by a
cheap agent with a replay test after each engine.

## 6. Clean-up worth doing alongside
- Retire `population`: give demography its own group anchors and point agriculture at `demography`'s total.
- Decide whether the shadow twins (`agriculture_v2`, `money_v2`) are still needed after 1951 conditioning.
- Make `identity` the one home of identity (society v2 drops its identity block).

## 7. The interaction matrix is out of date
Rows marked missing or partial that are now built (some behind D23/D24 switches at 9999): **E03** (women's schooling lowers fertility:
`education.links.fertility`), **H04** (cohorts set enrolment: education reads demography), **E02** (graduates into the educated queue:
`education.links.graduates_middle`, D23 L3 skills), **G01** (bills from the government: legislature handles `bill_introduced`), **G02**
(passed acts set params: the params engine handles `act_passed`). Suggested: refresh the matrix from the traced graph (section 1)
and add the D20-D24 links as rows, so `world check --coupling` reports against the real wiring.

## 8. Decisions for the user
| Id | Question | Recommendation |
|---|---|---|
| D25-U1 | Which packets, and in what order? | K1 land and tenure first (needed for 1959), then K3 finance live (cheapest large gain), K2 migration, K4 society v2; K5-K8 as their years need them; K9 later |
| D25-U2 | The lever sweep: one pass now, or engine by engine? | engine by engine, with each packet; a one-pass sweep only if steering files keep needing levers that do not exist |
| D25-U3 | Refresh the interaction matrix from the traced graph? | yes, as part of the first packet |
| D25-U4 | Retire the legacy `population` engine? | yes, with K2 (migration needs demography as the one population) |
