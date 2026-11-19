# D27. Programme plan: new engines and links, in phases (approved 2026-11-18)

*Status: **approved 2026-11-18** (user: "take the recommended": Q-U1 to Q-U7; `state/decisions.md`). Asked by the user on 2026-11-18, after approving D26: crime, police and justice; a
parliamentary sessions engine with a halt at each sitting and the user acting as a minister or the Speaker, where acts have real
effects (levers, switches and, if needed, engine changes in the year they come into force; "a core change"); a dynamic household
consumption engine; an infrastructure engine; alcohol and tobacco; goods movement and retail; a detailed trade engine fed by real world
and local demand; a phased plan; and any other engines worth adding. This note merges those with the approved D25 packages (K1 land, K3
finance live, K2 migration, K4 society, in that order) and D26. Each engine still gets its own design note for approval before it is
built, as D26 did. Nothing here is built.*

## 1. What exists for each new area (checked 2026-11-18)
| Area | Today | Gap |
|---|---|---|
| **Acts and parliament** | `government` chooses catalogue entries and runs a bill flow; `legislature` takes `bill_introduced` and passes or fails bills on seats; the `params` engine applies a passed act's `instrument` (dated parameter changes); steering files can halt a run at a month (`autonomy.stop_at`) | an act can only set parameters that already exist; most acts set parameters **no engine reads** (all of `land.*`, D26); no sittings, no order paper, no role for the user inside the House; a halt is per month, not per sitting |
| **Crime, police, justice** | hazards for riots, police firings and land clashes (`params/hazards.yaml`); police posts in the payroll kit (population per policeman) | no crime rates, no policing, no courts, no prisons; ENGINES-ROADMAP's `justice` and `public_order` were never built |
| **Household consumption** | `households` (D13): a Linear Expenditure System on 6 goods (rice, other food, clothing, fuel and light, housing, other), a fixed marginal propensity by class (owner 0.85 to labourer 0.96), a subsistence floor; D23 L4 passes spending into production's demand mix | no response to inflation, expected wages, credit, wealth, interest or durables; 6 goods against production's 126 |
| **Alcohol and tobacco** | production has **one** good "Toddy and arrack" and **one** "Beedi"; households fold both into "other"; excise is a budget revenue head; one lever (`excise.*`) | no IMFL, beer, cigarettes or leaf tobacco; no excise rates, licensing, shops, prohibition, illicit market, toddy-tapping livelihood or health effect (D10 gap G-14) |
| **Goods movement and retail** | production has one good "Wholesale and retail trade" (a margin), transport goods by mode, storage; tradables priced at the border plus a transport wedge; the `transport` engine's taluk wedges are computed and unused (D25) | no flows of goods between divisions, no wholesale and retail chain, no ration shops (public distribution) as a channel, no retail prices by place |
| **Infrastructure** | spread over five engines: `development` (hydro plants and a fixed-growth power base load), `capacity` (road miles from spending), `transport` (the 1951 network, travel hours), `builds` (institutions), `investment` (the register) | no single owner; rain does not reach hydro; demand for power, freight and travel is not read from the economy; ports, rail, urban transport, telecoms, water supply and irrigation have no stock that changes |
| **Trade** | `econ_m` exports (world prices, Kerala export shares), `imports` (non-rice imports by good as a fixed content share of a driver, partners "judgement (weak)"), the D17 world engines (shadow); real data builders exist for UN Comtrade, FAOSTAT, the World Bank pink sheet, WDI | no partner-by-good export demand from real world imports, no substitution between home and foreign goods by price, tariffs and quotas only as parameters, no port capacity |

## 2. The core change: acts with real effects
Every act in the catalogue, in a steering file or written by the user gets an **effects contract**, checked when it is introduced and
carried out on the dates it comes into force:

| Effect | What it does | Example |
|---|---|---|
| `set_param` | a dated change to any lever (every engine's numbers become levers through the D25 sweep) | the fair rent in Travancore from 1960-07 |
| `switch` | a dated `live_from` for an engine link or mode | `land.links.hh_class` live from the act's date |
| `institution` | creates a named body with a budget head and posts (payroll) | Taluk Land Boards; a Prohibition and Excise Commissioner |
| `programme` | a costed scheme with a capacity build-up (the K6 project kit) | rural electrification; ration shops |
| `build` | a **build request**: the act needs behaviour no engine has. The request is filed when the act is introduced; the run halts at the act's commencement date if the build is not done and tested, and resumes when it is | the first ceiling act before the land engine has ceilings; a new tax the fiscal engine has no base for |

So an act is never "just paper": a bill that cannot be expressed as these effects cannot be introduced. The legislature records which
effects each act carried; the wiki page of the act lists them. Approved runs replay exactly (the effects of approved acts are part of
canon).

## 3. The engines and packets
Sizes: S about a session, M two to three, L more. Each new engine follows the D20-D24 pattern (shadow first, dated switches, every number
a lever, logged assumptions, an all-links check).

| Id | Engine or packet | Scope | Size |
|---|---|---|---|
| **P1** | **Act effects contract** (section 2) | the effects schema; the catalogue's 160 entries converted; the `build` halt; the legislature records effects | M |
| **P2** | **Parliament** (replaces the monthly `legislature` adapter's bill flow) | sessions and sittings (the budget, monsoon and winter sessions); the order paper; bill stages in both Houses (the Popular Assembly and the Senate); committees; question hour and motions (no-confidence, adjournment); ordinances between sessions; **the user's role**: a halt at each sitting (or each session or each bill stage, a choice), with the user as a minister (their portfolio's bills), the Leader of the House (the whole government agenda) or the Speaker (admission, scheduling, the casting vote); without a halt the government agent and the simulated members act as now | L |
| **K1** | Land and tenure (D26, approved) | | M |
| **K3** | Finance live links (D25) | | M |
| **C1** | **Household consumption v2** | an almost-ideal or quadratic demand system on production's consumer goods (grouped to about 25), with prices from production; spending out of permanent income with habit; expected inflation and real-wage expectations from the wage and price record; credit and interest (finance G4); wealth (land, gold, deposits); durables bought in lumps; demography (age and household size); remittance households | L |
| **C2** | **Alcohol and tobacco** | goods split (toddy, arrack, foreign-made liquor, beer; leaf tobacco, beedi, cigarettes, snuff and chewing tobacco); tapping, distilling and beedi rolling as production with their workers (toddy tappers, beedi rollers: large Ezhava and Muslim livelihoods); excise duties, licence auctions and shop counts as levers; prohibition and its illicit market; health (cirrhosis, cancers) and crime links | M |
| **K2** | International migration (D25) | | L |
| **I1** | **Infrastructure** (absorbs K5 power and K6 transport) | one engine with sub-stocks, each a capacity, a use and a quality: power (hydro by reservoir with rain inflow, thermal later, the grid, connections, load shedding), roads (by class), rail, ports (berths, tonnage), inland water, airports, urban transport (buses, later metro), telecoms (post, telegraph, telephone, later mobile), water supply and sanitation, irrigation; projects through the K6 kit; feeds production (power and freight costs, location), households (electrification, travel), health (water, sanitation), agriculture (irrigation), trade (port capacity), migration (travel time) | L |
| **D1** | **Distribution and retail** | goods moving between divisions and taluks on the infrastructure network (a transport model by mode); wholesale and retail margins by good and place; markets and shops; ration shops (public distribution) as a channel the government can widen; storage and the seasonal price; retail prices by division feeding the CPI by place | M |
| **T1** | **Trade** | exports by good and partner from **real** partner import demand (UN Comtrade, FAOSTAT and the existing world tables) with Kerala's share moving by its price against competitors (Armington); imports by good and partner from home demand (production and consumption) with substitution by price, tariffs, quotas, licences and exchange controls as levers; the border with India; port capacity from I1; feeds the balance of payments, the RBK reserves and the D17 world engines | L |
| **K4** | Society v2: caste and community (D25) | | M |
| **J1** | **Crime, police and justice** | crime by type (violent, property, economic, excise, communal, political) by taluk, from poverty, inequality, unemployment, alcohol, land disputes, communal tension, urbanisation and policing; police (strength from payroll, stations, reach, the use of force, custodial deaths) and their interaction with protests, strikes and riots; courts (filings, disposals, backlog by court level, appeals), land tribunals (K1), prisons; feeds politics (law and order grievance), firms (the risk hurdle), the wiki (crime statistics) | L |

## 4. Other engines I suggest
| Id | Engine | Why | Size |
|---|---|---|---|
| X1 | **Fisheries and the coast** | a large Kerala livelihood (Latin Catholic and Muslim fishing communities); the monsoon season (matrix C05 missing), mechanised trawling and its conflict with country boats, exports of prawns | M |
| X2 | **Environment, forests and water** | the plantation and settler frontier into the Western Ghats, forest cover, dams and their submergence, river sand, Kuttanad's water regime; feeds disasters (landslides, floods), agriculture, power | M |
| X3 | **Tourism** | a service export already in production; the backwaters, hill stations, pilgrim and foreign visitors; feeds trade, hotels, employment | S |
| X4 | **Religion and pilgrimage** | devaswom boards and their money, church and mosque institutions, Sabarimala and Guruvayur flows, festivals' size (D10 G-13); feeds community, transport, health | M |
| X5 | **Media and public opinion** | newspapers' circulation by language, radio, cinema; agenda-setting into politics; press laws as acts | M |
| X6 | **Defence and internal security** | armed neutrality, the coast guard, evacuations, budget share (ENGINES-ROADMAP `defence`); shares the police with J1 | M |
| X7 | **Social security and welfare boards** | pensions, provident funds, the welfare-board model Kerala invented (toddy workers 1969 in real Kerala [W]); feeds households and the budget | S |

## 5. Phases
Each phase ends with an all-links check and a report with proposed live dates; the year cycle can run between phases on whatever is live.

| Phase | Packets | Why this order |
|---|---|---|
| **1** | **P1** act effects contract; **K1** land (approved); **P2** parliament | acts drive everything after; land is the first act-heavy domain and the 1959 Commission reports this year; P2 needs P1 |
| **2** | **K3** finance live; **C1** consumption; **C2** alcohol and tobacco | consumption needs finance's credit and wealth; alcohol and tobacco are goods inside the consumption and production split |
| **3** | **I1** infrastructure; **D1** distribution; **K2** migration | distribution runs on the infrastructure network; migration needs travel time and feeds remittances into consumption |
| **4** | **T1** trade; **K4** society v2; **J1** crime and justice | trade needs production, consumption, distribution and ports; crime needs society, land disputes, alcohol and policing from payroll |
| **5** | X1-X7 as their years need them; K7 health links, K8 small links, K9 sport (D25) | |

The lever sweep (D25 U2) goes with each packet: every engine a packet touches gets its levers.

## 6. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| Q-U1 | The order of phases | as section 5; or trade earlier (phase 2) | **as section 5**: trade without consumption, distribution and ports would be rebuilt twice |
| Q-U2 | The act effects contract | (a) every act must carry effects, and an act needing new behaviour halts the run at commencement until it is built; (b) effects optional | **(a)**: the user's "not just papers" |
| Q-U3 | Your role in parliament | (a) chosen per session: a minister, the Leader of the House or the Speaker; (b) fixed | **(a)**; the named canon office-holder stays in canon, you direct their choices |
| Q-U4 | How often parliament halts | (a) each sitting; (b) each session, with a halt at each bill stage you mark; (c) each session only | **(b)** as the default, (a) when you ask for it: sittings run to many dozens a year, most of them routine |
| Q-U5 | The year cycle while this is built | (a) pause after 1958 until phase 1 is built; (b) run 1959 on today's engines | **(a)**: 1959's land question needs K1 and acts with effects |
| Q-U6 | Which extra engines (section 4) | | **X1 fisheries and X2 environment** into phase 5 first; the rest when their years come |
| Q-U7 | Consumption granularity | (a) about 25 groups of production's goods; (b) all 126 | **(a)**: enough for alcohol, tobacco and durables, with stable estimates |

## 7. Build progress (user direction 2026-11-19: phases 3-5 without stopping between them)
| Phase | Research | Design | Build | Notes |
|---|---|---|---|---|
| 1 | done | D28, D26, D29 | done | |
| 2 | done | D30, D31, D32 | done | pilot fixes 2026-11-19 |
| 3 | done | D33, D34, D35 | first cuts done (shadow, links 9999) | I1 infrastructure, D1 distribution, K2 migration; K2 Gulf backtest; phase-3 pilot found the K1 land price explosion (A-LD-28b) |
| 4 | done | D36, D37, D38 | first cuts done (shadow, links 9999) | T1 trade, K4 society v2, J1 crime and justice; each As-built lists what is not built |
| 5 | done | D39, D40, D41 | first cuts done (shadow, links 9999) | X1 fisheries, X2 environment, K7 health links, K8 (SL01, SL03), K9 sport talent; X3-X7 when their years need them. Handover: `state/handover-2026-11-19.md` |

## 8. Going live and retiring the old engines (user, 2026-11-19)
A new engine never switches itself on. Each link has its own `live_from` (9999 = off). A date is proposed in a year proposal after the
link's one-link pilot (`PILOT_ONLY`) and the all-links check, and takes effect only once the user approves it; an act's `switch` effect
(D28) can date a link from the act's commencement. Approved years must keep replaying exactly, and nothing is deleted (CLAUDE.md), so an
old engine is retired by date, in four stages:

| Stage | When | What the old engine does |
|---|---|---|
| 1. live | before the new link's date | everything, as today |
| 2. partly replaced | from the date of a link that takes over one of its flows | still runs, but skips each flow a live link now owns; one owner per flow (test below) |
| 3. replay only | once every flow it owned has moved | a `params/world_modes.yaml` row turns it off from that year; it still runs for the years before, so the approved years replay |
| 4. archived | once the years it ran are covered by saved approved Worlds (`world_approved`) and its replay tests start from those | the code moves to an archive folder with a note of the years it produced; never deleted |

**Rules.**
- **Each go-live proposal says what it retires:** the old engine, the flow or channel, and the stage it reaches.
- **One owner per flow:** for every ledger kind and every channel, exactly one engine posts or writes it in a month. A new link that
  takes a flow over silences the old poster from the same month (the D36 `imports` pattern). A test checks this over a month in which
  the link is live; it is built with the first such link.
- **The date switch lives in the old engine**, as `money`'s legacy/v2 split (`world.v2(key, label)`), not in a copy of it.
- **`econ_m` stays the sector core.** It shrinks as pieces leave it, but it does not retire wholesale while production, trade and
  consumption still plug into it.

**Replacement map** (what each new link takes from what; updated as links are built):

| New link | Old owner | What moves | Old engine's stage after |
|---|---|---|---|
| `trade.links.imports` | `imports` | every import post (rice stays agriculture's) | 3 |
| `trade.links.exports` | `econ_m` `_export_factor` (A-TR-1) | the export volume factor and partner split; the export posts stay econ_m's | 2 |
| `trade.links.fx_prices` | money's price block | nothing retires: money reads the peg in its prices | 1 |
| `trade.links.rbk_licences` | `imports` licence truncation (A-TR-5) | the import cut becomes T1's quotas | 2, then 3 with `imports` |
| `households_v2.live_from` | `households`' LES spending | total spending and group shares | 2 |
| `abkari.links.revenue` | econ's A-TX3 excise take | the gap row on the excise head (A-AB-10); the head stays | 1 |
| `land.links.*` (K1) | households' fixed rent shares (A-HH-4), finance G4's land price | rents, class moves, one land price | 2 |
| `distribution.links.ration_qty` | agriculture (`kits/ration.month_line`, need × `food.ration.share`) | the ration channel's quantity | 2 |
| `abroad.links.remittance` | `econ/migration.py` (legacy stocks, `remit_gdp`) | the `transfer:remittance` flow | 3 for the migration block |
| `prod.live.index_to_econ_m` (+ `retire_trend_add`) | econ's TFP path for `prod.live_sectors` (A-EC-G3/G4) | technique growth of cashew, other traditional, modern manufacturing | 2 (econ_m stays the core) |
| `prod.live.investment_posts` | firms_agent's spend and light units in the investment register | not built: one owner first | - |

Rows are checked against each design's section 3 when the link is built; a row that turns out wrong is corrected here and noted in
`state/decisions.md`.
