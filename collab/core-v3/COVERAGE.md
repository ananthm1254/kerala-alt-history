# Coverage: every engine key in sim/params/engines.yaml (79). Refreshed on 2026-11-22 (after steps 4 to 6c)

Status at the end of step 6c (first written at the end of domain 1; refreshed on 2026-11-22). Step numbers below are those of BRIEF section 12. v3 owner = the core that carries it. replaced = rewritten in v3; wrapped = the legacy kernel driven from v3 state as a library; held = not yet covered, the cutover value is kept. The status column says what is done and what comes next.

| Engine key | v3 owner | Kind | Status |
|---|---|---|---|
| worldfate | boundary: dated levers (V3-201) | replaced | 1962-66 events as dated levers and news; later years by the year cycle |
| canon | boundary: dated levers (V3-201) | held | not built; the year cycle supplies canon through steering and levers |
| params | levers (core_v3.yaml, Levers.set) | replaced | done; steering set_param and bills through legislature_core.steer (domain 2) |
| acts | legislature_core (apply_due, register, effects contract) | wrapped | done (domain 2): set_param to v3 levers, institution/programme to Plan spending; switch and build effects logged held (no v3 owner) |
| drivers | world_boundary | replaced | done (rain, world prices, peg); recorded post-1961 world prices are not loaded (V3-10); ensemble mode has keyed AR(1) prices and a keyed weather year |
| climate | world_boundary (rain to rice indices) | replaced | done |
| population | demography_core (cohort kernel stepped each month, V3-43) | wrapped | done (domain 3b): 1962-66 population within 0.1 percent of legacy; migration inflow and event deaths held |
| society | land_society_core.SocietyCore (periodkit.society_year each January) | wrapped | done (domain 3c): literacy and caste agitation hazards; education-stock link and education spend held |
| agriculture | production (rice, 13 sectors) | replaced | slice: aggregate; rice trend and allotment in domain 1b; crop detail in step 3; the rice crop path, ration requirement and India legs are done (V3-46, V3-48, V3-50) |
| agriculture_v2 | production | replaced | slice: aggregate; step 3 |
| health | health_core (HEALTH-EDUCATION.md) | built, kernel hook | done (6b, V3-79 to V3-82, on by default): mortality by age and division, fertility, epidemics, capital; held: provider logit, drugs as money, filaria |
| money | finance_ledger | replaced | done |
| money_v2 | finance_ledger | replaced | done |
| plantations | production | replaced | slice: one sector; step 3 |
| labour | households (labour demand, unemployment) + production (wages) | replaced | done (domain 1c): unemployment from labour demand and age participation (V3-38, V3-47), wages by EMA indexation to prices (V3-45); bargaining and strikes in `labour_core` (V3-68, off by default) |
| government | government_core (agent decision passes wrapped behind a World facade) + fiscal | wrapped | done (domain 3a): bills and executive measures into legislature_core; the agent budget and finance passes are replaced by fiscal; channels it cannot read are left out; interest-group clout can bias the agent's bill choice, off by default (groups_core, V3-57) |
| community | facades_core (V3-200) | wrapped | done: organisation stocks step monthly from the agent's adopted and queued policies; hazards expected in a plain run; channels reach government_core one month late |
| firms_agent | production + finance (firms) | replaced | slice |
| foreign | market_trade, BoP | replaced | done (step 6): india.py (India's harvest, relations, rice quota, border friction, export tariff, rice legs) and the real-rate export response (V3-50, V3-56); BoP posts on the ledger |
| capacity_state | infrastructure core | held | not yet (step 5) |
| identity | facades_core (V3-200) | wrapped | done: loyalty and grievance by division, fed by the politics identity axis and siting; protest events held (not handed to politics news) |
| capacity | infrastructure core | partly wrapped | physical stocks of teachers and beds are in the education and health cores; the roads and irrigation schemes are in infra_core (V3-104) |
| payroll | fiscal (pay bill) | replaced | done |
| transport | infrastructure core | wrapped as stocks | infra_core (V3-104 to V3-108): power, grid, roads, rail, ports, irrigation, water, telecom; taluk keying held |
| migration | demography (migration) | wrapped | not yet (step 6, with remittances abroad) |
| commodities | market_trade (prices, rice stock) | replaced | done (flex rice price, V3-45) |
| development | infrastructure core | wrapped as stocks | infra_core (V3-104 to V3-108): power, grid, roads, rail, ports, irrigation, water, telecom; taluk keying held |
| builds | fiscal / levers | held | not yet (build effects are logged held: no v3 owner) |
| exchanges | levers only (V3-203) | replaced | levers (india.*, fx.border_mult, tariffs); no engine, by the user's rule |
| festivals | society core | held | not yet (step 8) |
| hazards | hazard_core (V3-202) | replaced | light: floods, landslides, cyclones; strikes in labour_core, epidemics in health_core, news hazards in news_v3 |
| disasters | hazard_core (V3-202) | replaced | light: capacity damage by deviation from the baseline, relief on the ledger as transfers and purchases; deaths into demography, insurance and erosion held |
| negotiations | levers only (V3-203) | replaced | the labour core's settlements and the dated india levers; the Nash module is not built |
| effects | legislature_core (effects contract) | wrapped | done for the D28 contract; the K7 treaty-effects engine is not wired |
| econ_plan | fiscal (Annual Plan, July step) | replaced | done (domain 1a) |
| sport | sport_core (V3-205) | wrapped | reporter: talent kernel from v3 state and international placings; the football league is held |
| people | actors core | held | not yet (step 8) |
| actors | actors core | held | not yet (step 8) |
| flows | ledger settlement legs | replaced | done |
| households | households core (450 cells) | replaced | done |
| econ | tick.record (annual figures) | replaced | slice |
| politics | politics_core | wrapped | done (V3-34): the cells' living-standard signal and grievances drive the kernel; the legislature is wired separately (legislature_core, V3-41) |
| legislature | legislature_core (the kernel, state cached from the World) | wrapped | done (domain 2): sessions, votes, Acts; the House sync after elections is done with the government agent (V3-42); held: Senate election, ordinances |
| demography | demography_core (cohort kernel) | wrapped | done (domain 3b) |
| econ_m | production + market_trade | replaced | done (V3-45 price formation: flex rice, cost-push non-tradables, EMA wages; V3-50 rice legs; V3-56 real-rate channels) |
| rbk | finance_ledger (RBK block) | replaced | done |
| ledger | ledger.py (the signed balance sheet) | replaced | done (I-1..I-4, I-6) |
| imports | market_trade (Armington imports) | replaced | done |
| rbk_policy | finance_ledger (cover rule, Bank Rate) | replaced | done (V3-52, V3-58, V3-60): dated Bank Rate, CRR, SLR and lending-rate ceilings; the cover rule keeps its licence cuts and halt, its Bank Rate steps are off by default |
| accounts | tick.record and annual close | replaced | slice |
| finance | finance_ledger | replaced | done; the informal credit sector INF (chitties, moneylenders) sits on the ledger (V3-53) |
| toyclock | n/a (toy test engine) | held | not needed |
| toyreader | n/a (toy test engine) | held | not needed |
| toyrandom | n/a (toy test engine) | held | not needed |
| toylag | n/a (toy test engine) | held | not needed |
| toyannual | n/a (toy test engine) | held | not needed |
| toycanon | n/a (toy test engine) | held | not needed |
| phase3 | n/a (retired phase marker) | held | not needed |
| phase4 | n/a (retired phase marker) | held | not needed |
| worlddelta | tick (world boundary) | held | not yet (step 7) |
| worldmarkets | world_boundary | replaced | done |
| worldtrade | market_trade (exports and imports) | replaced | done (step 6): India as neighbour (V3-50) and the real exchange rate on exports (V3-56); commodity and destination detail in step 3 |
| prod | prod_core (kernel.step each December, wrapped from the cached World engine state) | wrapped | growth step done: real value added by sector sets supply-led capacity growth (V3-39); technique and entry detail not yet used by the monthly sectors; the kernel input is the EMA trend of real output with rice left out (V3-49, V3-60); completed Plan projects feed its investment input (V3-55) |
| education | education_core (HEALTH-EDUCATION.md) | built, legacy stock.py wrapped | done (6b, V3-79 to V3-84, on by default): enrolment, teachers, aided rules, literacy cohort stock, colleges; held: emigration, aided money routing |
| research | research core | held | not yet (step 8) |
| land | land_society_core.LandCore (land.core.month, state cached from the World) | wrapped | done (domain 3c): tenure state stepped monthly with Act land.* parameters overlaid; results published, not fed back (links hh_rent, hh_class, agri_tenure, finance_price, politics, budget held as in legacy where they are dated 9999) |
| tax | fiscal (assessment and collection, buoyancy) | replaced | done (domain 1a) |
| abkari | fiscal (excise) | replaced | excise yield in the slice; policy in step 8 |
| infra | infrastructure core | wrapped as stocks | infra_core (V3-104 to V3-108): power, grid, roads, rail, ports, irrigation, water, telecom; taluk keying held |
| distribution | fiscal (ration, rice) | replaced | done: ration requirement, central rice and PL 480 wheat, unmet need bought in the open market (V3-46, V3-48, V3-50, V3-60); leakage reported by `statecap_core` (V3-69, reporter, off by default) |
| abroad | remittances (households) | replaced | slice: remittance flow from the cutover (lever remit.growth); emigrant stocks and the Kannan and Hari shape (V3-61) in step 6 |
| trade | market_trade | replaced | done as worldtrade (step 6); commodity and destination split in step 3 |
| society_v2 | facades_core (V3-200) | wrapped | done: caste exclusion, communal tension, hurt; payroll posts by community held (no cadre register) |
| justice | justice core | held | not yet (step 8) |
| fisheries | production | replaced | slice: one sector; step 3 |
| environment | environment core | held | not yet (step 8) |
| sport_talent | sport_core (V3-205) | wrapped | reporter, as sport |
| investment | market_trade (investment demand) feeding prod_core inputs | replaced | slice; investment share now feeds the prod kernel; the project gate is built (project_gate.py, V3-55: rolling generic programmes, FX, skill and finance rationing); named projects not built |
| worldresponse | world_boundary | held | not yet (step 7) |

Counts: {'held': 33, 'replaced': 33, 'wrapped': 13}. Honest note: replaced for most keys means the slice aggregate version, not the legacy detail; those entries name the section 12 step that adds detail. The kinds, and so the counts, are unchanged by the 2026-11-22 refresh.
