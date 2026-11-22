# Coverage: every engine key in sim/params/engines.yaml (79)

Status at the end of domain 1 (full rebuild). v3 owner = the core that carries it. replaced = rewritten in v3; wrapped = the legacy kernel driven from v3 state as a library; held = not yet covered, the cutover value is kept. The status column says what is done and what comes next.

| Engine key | v3 owner | Kind | Status |
|---|---|---|---|
| worldfate | boundary: canon-mode fate (real events) | held | not yet (domain 2 with the Acts contract) |
| canon | boundary: canon record | held | not yet |
| params | levers (core_v3.yaml, Levers.set) | replaced | done; steering set_param and bills through legislature_core.steer (domain 2) |
| acts | legislature_core (apply_due, register, effects contract) | wrapped | done (domain 2): set_param to v3 levers, institution/programme to Plan spending; switch and build effects logged held (no v3 owner) |
| drivers | world_boundary | replaced | done (rain, world prices, peg) |
| climate | world_boundary (rain to rice indices) | replaced | done |
| population | demography_core (cohort kernel stepped each month, V3-43) | wrapped | done (domain 3b): 1962-66 population within 0.1 percent of legacy; migration inflow and event deaths held |
| society | land_society_core.SocietyCore (periodkit.society_year each January) | wrapped | done (domain 3c): literacy and caste agitation hazards; education-stock link and education spend held |
| agriculture | production (rice, 13 sectors) | replaced | slice: aggregate; rice trend and allotment in domain 1b; crop detail in domain 3 (needs data) |
| agriculture_v2 | production | replaced | slice: aggregate; domain 3 |
| health | health core | wrapped | not yet (domain 5) |
| money | finance_ledger | replaced | done |
| money_v2 | finance_ledger | replaced | done |
| plantations | production | replaced | slice: one sector; domain 3 |
| labour | households (labour demand, unemployment) + production (wages) | replaced | done (domain 1c); bargaining and strikes not yet |
| government | government_core (agent decision passes wrapped behind a World facade) + fiscal | wrapped | done (domain 3a): bills and executive measures into legislature_core; the agent budget and finance passes are replaced by fiscal; channels it cannot read are left out |
| community | society core | held | not wrapped: organisation stocks read the catalogue entries stances, the agenda and the government agent policies in force (World channels, no pure step); later |
| firms_agent | production + finance (firms) | replaced | slice |
| foreign | market_trade, BoP | replaced | slice; domain 6 |
| capacity_state | infrastructure core | held | not yet (domain 8) |
| identity | society core | held | not wrapped: fed by siting choices and the politics identity axis through World channels; later |
| capacity | infrastructure core | held | not yet (domain 8) |
| payroll | fiscal (pay bill) | replaced | done |
| transport | infrastructure core | held | not yet (domain 8) |
| migration | demography (migration) | wrapped | not yet (domain 4) |
| commodities | market_trade (prices, rice stock) | replaced | done |
| development | infrastructure core | held | not yet (domain 8) |
| builds | fiscal / levers | held | not yet (domain 2) |
| exchanges | market_trade | held | not yet |
| festivals | society core | held | not yet (domain 8) |
| hazards | world_boundary (shocks, ensemble mode) | held | not yet |
| disasters | world_boundary (shocks) | held | not yet |
| negotiations | legislature_core | held | not yet |
| effects | legislature_core (effects contract) | wrapped | done for the D28 contract; the K7 treaty-effects engine is not wired |
| econ_plan | fiscal (Annual Plan, July step) | replaced | done (domain 1a) |
| sport | sport core | held | not yet (domain 8) |
| people | actors core | held | not yet (domain 8) |
| actors | actors core | held | not yet (domain 8) |
| flows | ledger settlement legs | replaced | done |
| households | households core (450 cells) | replaced | done |
| econ | tick.record (annual figures) | replaced | slice |
| politics | politics_core | wrapped | done (no legislature) |
| legislature | legislature_core (the kernel, state cached from the World) | wrapped | done (domain 2): sessions, votes, Acts; held: House sync after elections, Senate election, ordinances |
| demography | demography_core (cohort kernel) | wrapped | done (domain 3b) |
| econ_m | production + market_trade | replaced | done |
| rbk | finance_ledger (RBK block) | replaced | done |
| ledger | ledger.py (the signed balance sheet) | replaced | done (I-1..I-4, I-6) |
| imports | market_trade (Armington imports) | replaced | done |
| rbk_policy | finance_ledger (cover rule, Bank Rate) | replaced | slice: cover rule; Bank Rate and SLR wiring in domain 7 |
| accounts | tick.record and annual close | replaced | slice |
| finance | finance_ledger | replaced | done |
| toyclock | n/a (toy test engine) | held | not needed |
| toyreader | n/a (toy test engine) | held | not needed |
| toyrandom | n/a (toy test engine) | held | not needed |
| toylag | n/a (toy test engine) | held | not needed |
| toyannual | n/a (toy test engine) | held | not needed |
| toycanon | n/a (toy test engine) | held | not needed |
| phase3 | n/a (retired phase marker) | held | not needed |
| phase4 | n/a (retired phase marker) | held | not needed |
| worlddelta | tick (world boundary) | held | not yet |
| worldmarkets | world_boundary | replaced | done |
| worldtrade | market_trade (exports and imports) | replaced | slice; India as neighbour in domain 6 |
| prod | prod_core (kernel.step each December, wrapped from the cached World engine state) | wrapped | growth step done: real value added by sector sets supply-led capacity growth (V3-39); technique and entry detail not yet used by the monthly sectors |
| education | education core | wrapped | not yet (domain 5) |
| research | research core | held | not yet (domain 8) |
| land | land_society_core.LandCore (land.core.month, state cached from the World) | wrapped | done (domain 3c): tenure state stepped monthly with Act land.* parameters overlaid; results published, not fed back (links hh_rent, hh_class, agri_tenure, finance_price, politics, budget held as in legacy where they are dated 9999) |
| tax | fiscal (assessment and collection, buoyancy) | replaced | done (domain 1a) |
| abkari | fiscal (excise) | replaced | excise yield in the slice; policy in domain 8 |
| infra | infrastructure core | held | not yet (domain 8) |
| distribution | fiscal (ration, rice) | replaced | slice: ration scheme with allotment (domain 1b); leakage not yet |
| abroad | remittances (households) | replaced | slice: remittance flow from the cutover; domain 4 |
| trade | market_trade | replaced | slice; domain 6 |
| society_v2 | society core | held | not wrapped: it is a monthly engine reading households.month, payroll posts and community pressure (three World channels and shadow-mode links); needs a facade per channel; later |
| justice | justice core | held | not yet (domain 8) |
| fisheries | production | replaced | slice: one sector; domain 3 |
| environment | environment core | held | not yet (domain 8) |
| sport_talent | sport core | held | not yet (domain 8) |
| investment | market_trade (investment demand) feeding prod_core inputs | replaced | slice; investment share now feeds the prod kernel; blueprint gate in domain 7 |
| worldresponse | world_boundary | held | not yet (domain 6) |

Counts: {'held': 33, 'replaced': 33, 'wrapped': 13}. Honest note: replaced for most keys means the slice aggregate version, not the legacy detail; those entries name the domain that adds detail.
