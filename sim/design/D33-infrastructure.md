# D33. Infrastructure engine (D27 packet I1; absorbs D25 K5 power and K6 transport live)

*Status: **proposed 2026-11-19**, phase 3 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase3-infra-distribution-migration.md` (P3),
`research/real-power-travancore-cochin-1948-1956.md` (PW), `research/real-project-costs-1945-1960.md` (PC) and the CSVs they list, with their
tags; [VERIFY] marks a fact to look up at build; NEEDS-DATA marks a number that is an explicit calibration parameter, never a fact.
Assumption ids are **A-IF-n** (the brief's `A-IN-*` is already used 13 times in ENGINES.md by the investment register and the 1957 works).*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `development` (kit `kits/development.py`) | power supply = `base_mw` 38.5 (Pallivasal, canon) + open Fund hydro and thermal projects + a default path (Sengulam 48 MW, 1954-07); base load 30 MW in 1951 grown 8% a year (A-51m); `development.power` {shortfall, supply_mw, base_load_mw, factor}; thermal dispatch only when hydro is short (`dry_hydro_factor`); irrigation and flood-control acres (`development.irrigation`); the transmission line | demand is a fixed growth rate; rain never reaches hydro (matrix C02 missing); only canon Fund projects add plant |
| `capacity` | road miles (7,500, T-C only) from the public-works head; the bus `load_shedding` when `development.power` shortfall >= 0.10 | Malabar and Canara roads absent; no road classes, vehicles or quality |
| `capacity._schemes` + `params/plan.yaml` (D21 F3) | the Annual Plan from 1959-07 splits its capital by head of development: works = agriculture 0.38, irrigation 0.26, **power 0.26**, transport 0.10 (A-PF-P7); `road_miles` and `irrigated_acres` buy stock | **the power head buys nothing**: the money is spent as public capital outlay and no plant appears |
| `transport` | 11-node network (1951), travel hours, rice price wedges, each January | read by nobody (D25) |
| `prod` (D20), `links.yaml` (D23 L5) | `power_ok` from `development.power`; electricity a production good ("development engine owns MW"); location logit with fixed `power_share` and `port` by division, `travel` weight acting on 0 | no stocks behind them |
| `health` | `sanitation_index` by division (a lever, 0.30 status quo) scales epidemic transmission; other causes fall with beds | no water or sanitation stock |
| `agriculture` | rice imports capped at 60,000 t a month ("the ports' and shipping limit; weak", A-AG6) | a fixed number, not a port |

**Pilot 1959-1978 (fault 4).** Power is flat at 161.5 MW from 1966: 38.5 + 48 (Sengulam) + 45 (Neriamangalam) + 30 (Kayamkulam unit 1).
Every one is a canon Fund project; after them nothing originates projects, while the Plan's power head keeps being spent on nothing.
Real Kerala, by contrast, went 147.5 (1960), 192.5 (1965), 546.5 (1970), 1,011.5 MW (1976) [W, `kerala_power_capacity_1950_2020.csv`].

**Canon in force at 1 January 1959:** the 1948 Industrial Policy Statement keeps power, the railways and the harbour public; the Second
Plan (Rs 19,200 lakh, 1958-63; only its sector shares act, from the July 1959 budget); Kayamkulam unit 1 (30 MW, about 1961) and
Neriamangalam under construction; the Vizhinjam fishing harbour (mid-1959); the **Vizhinjam deep-water port is to be decided at the 1961
mid-term review** (Rs 50 lakh for detailed engineering released). Catalogue entries waiting on this packet: `B-power-board` (a State
Electricity Board), `B-road-transport` (a State Road Transport Corporation), `B-state-enterprise` (the project kit), `B-nuclear-programme`.

## 2. Scope
In: power (hydro by reservoir with rain inflow, thermal, the grid, connections and electrification, tariffs, the Board, load shedding);
roads by class and vehicles; rail; ports (Cochin, minor ports, a deep-water port if decided); inland water; airports and air services;
urban buses; telecoms (post, telegraph, telephone); water supply and sanitation; irrigation; **project origination** from the Plan's heads,
the demand gap and external credit, with a generic project kit; the links to production, households, health, agriculture, distribution
(D1), migration (K2) and the budget.

Out: goods flows, margins and retail prices (D1, D34); trade volumes through the ports (T1); housing (C1/B-housing-scheme); forests,
dams' submergence and sand (X2); the nuclear programme beyond a placeholder project kind (`B-nuclear-programme` stays open).

## 3. The engine (`infra`)
Key `infra`, module `kerala_sim/world/engines/infra.py`, model `kerala_sim/infra/` (`power.py`, `transport.py`, `water.py`), the project kit
`kerala_sim/world/kits/projects.py`. Phase `public`, `after = ("development", "capacity", "government")`, monthly (power each month; stocks
of roads, rail, ports, telecoms, water, irrigation advance monthly from projects and yearly from depreciation and the January network).
Mode: off 1947-1958, shadow from 1959-01 (`params/world_modes.yaml`); every link below 9999.

### 3.1 State
| Sub-stock | Capacity | Use (demand) | Quality |
|---|---|---|---|
| power: plants | units: id, kind (hydro storage / run-of-river / thermal coal / oil), MW, division, reservoir MU, design energy MU a year, age | dispatch MU by month | availability; storage share |
| power: grid | transmission circuit-km; inter-division transfer MW (lever); connections by category (domestic, commercial, industrial LT, industrial HT, agricultural pumps, public) by division | sales MU by category | T&D loss share; waiting list |
| roads | km by class (highway, district, village) and surface (black-topped, other) by division | vehicle-km | surfaced share; condition index (maintenance vs depreciation) |
| vehicles | buses (state, private), lorries, cars and jeeps, two-wheelers | | |
| rail | route km by gauge (BG, MG) by link; wagons | tonne-km, passenger-km | speed by link |
| ports | by port: berths, capacity Mt a year, grain-handling t a month, draught class | traffic Mt (from D1/T1; until then exports and imports by tonnes) | congestion = use / capacity |
| inland water | navigable km by class; launches | tonne-km | |
| air | airports with runway class; seats a week by route group (domestic, Gulf, other) | passengers | |
| telecom | post offices; telegraph offices; telephone lines and exchange capacity | lines demanded (waiting list) | |
| water and sanitation | population with safe water (piped, protected well) and with a latrine, by division × settlement | | |
| irrigation | net irrigated hectares by division and source (major-medium, minor, lift) | | |
| projects | the kit's register: proposed, approved, building, complete, open; cost, spent, months, finance, draws | | |

### 3.2 Each month
1. **Power demand** (MU) by category and division. Industrial = econ_m's real value added of the electricity-using sectors (modern_mfg,
   construction_utilities, plantations, other_traditional) × an intensity by sector, solved at the opening so that 1959-01 demand equals
   development's base load plus the Fund plants' `power_need_mw` (A-IF-1: continuity; the 1951 and 1956 sales by category [S, PW] fix the
   mix: industrial 84.7% and 83.4%). Behind `infra.links.prod_demand` it reads production's electricity purchases instead (A-LK-0 pattern).
   Domestic = connections × kWh per connection × (real income per head)^ε (A-IF-2); pumps = pump connections × kWh, growing with minor
   irrigation; public = a share. Peak MW = demand / (hours × load factor); load factor 0.79 at the opening, derived from Pallivasal's
   121.29 MU at a 17.5 MW peak [S, PW] (A-IF-3).
2. **Hydro inflow.** Each plant's month inflow = design energy × the normal monthly rain share of its division (the IMD 1901-46 table the
   crops kit already reads) × (the month's rain ratio from `climate.month`)^1.2 (A-IF-4, C), lagged one month for storage plants (A-IF-5).
   This is matrix row **C02**.
3. **Dispatch.** Run-of-river first; storage plants release along a rule curve that keeps `dry_reserve_months` of the dry season's demand
   at the monsoon's end (A-IF-6); thermal fills the gap up to availability (coal burned as development's A-TH2..4 already price it); imports
   from India up to `power.india_import_mw` (default 0, decision IF-U7). Unserved energy and unserved peak give
   **shortfall = max(energy share unserved, peak share unserved)**, the same meaning as today's `power_shortfall`.
4. **Connections and electrification.** New connections each month = the rural electrification and distribution spending (section 3.3) /
   cost per connection, rationed to zero new HT and domestic connections while the shortfall is above `connection_freeze` (a waiting list
   accumulates, A-IF-7).
5. **Transport, water, telecom, irrigation stocks** add what projects commission and depreciate monthly at their `delta`; vehicles grow
   with real income per head (elasticity by type, A-IF-8); telephone lines demanded grow with income and towns (A-IF-9); the gap is the
   waiting list.
6. **January:** the network. Each road, rail and waterway link's speed comes from its class, surface and condition (roads), its gauge
   (rail) and congestion; hours and freight costs by mode between the 11 nodes are recomputed with `kits/network.py` (wrapped, not
   rewritten) and published as `infra.network`; `infra.access` gives D23 L5 its `power_share` (connected MW by division), `port` (port
   capacity reachable within a freight cost) and `travel` (population-weighted hours to the nearest major port and to the capital).
7. **July:** origination (section 3.3), after the government's budget publishes the Annual Plan.

### 3.3 Projects and origination (the K6 project kit)
`kits/projects.py` is pure functions over a register of project dicts: `candidates`, `select`, `start`, `month` (spend, delay and overrun
draws, completion, commissioning ramp) and `commission` (what a project adds to which stock). Kinds: hydro, thermal, transmission,
distribution, rural electrification, road, bridge, rail line, gauge conversion, berth, port, airport, bus fleet, telephone exchange,
water scheme (urban, rural), sanitation, irrigation (major-medium, minor, lift), and `enterprise` (for `B-state-enterprise`, phase I5).
Delay and overrun draws reuse development's lognormal `risk` by kind (A-51o) with the World's rng and a per-project stream, so a rerun is
exact.

**Money.** No new money is created for projects paid by the Plan: the July budget already spends the Annual Plan's capital
(`government.budget` `annual_plan.by_head`). From `infra.links.plan_heads` I1 **commits** that money to projects instead of letting it vanish:
- envelopes by sub-sector = the head × the split in `projects.plan_split` (power → generation, transmission, distribution, rural
  electrification; transport → roads, rail, ports, inland water, air, urban transport, telecom; irrigation → major-medium, minor;
  `housing_other` → water supply, sanitation), each a lever;
- projects in construction draw their monthly spend from their envelope first; what is left starts new projects; what no project can use
  goes to the kind's **minor works** at the unit cost (distribution lines, village roads, wells), so Plan money always becomes some
  capacity, as `capacity._schemes` does for roads today (A-IF-10);
- capacity's `road_miles` and `irrigated_acres` schemes stop while the link is live (no double count; one test).

**The demand gap.** Each sub-sector forecasts its need `horizon_years` ahead (power 6, ports 5, roads 5, water 5, telecom 3): the trailing
five-year growth of use extrapolated, against capacity plus the pipeline, with a reserve margin (power 0.15, firm MW = hydro at a dry-year
inflow plus thermal availability; ports 0.20). The gap orders the candidates.

**Candidates.** `params/infra/sites.csv`: the real hydro sites as **geography** (river, division, design MW, storage where known:
Sholayar, Panniar, Sabarigiri, Kuttiyadi, Idukki, Idamalayar, Lower Periyar, Kakkad and others [W, P3 I1.1]) with their real start and
commissioning years in `real_*` columns used **only** by the real-mode backtest; `params/infra/templates.csv`: generic projects by kind
(a 30 MW coal unit, a 2-berth extension, 100 km of state highway, a town water scheme by population band, a 10,000-line exchange) with unit
cost at 1958 prices, build months, O&M share, jobs and imported share. Unit cost of hydro: Rs 12.5 lakh a MW (Sengulam Rs 600 lakh for 48
MW, canon; Poringalkuthu Rs 399 lakh for 32 MW [S, PC]; Koyna Rs 3,322 lakh for 240 MW, 13.8 [S, PC]), × (MW/50)^-0.15 scale economy (A-IF-11,
C) × the CPI over `cpi_ref`; build months 36 × (MW/50)^0.3 (A-IF-12, C, checked against Sengulam 36 and Neriamangalam 72 months, canon).
Costs of the later real schemes (Sabarigiri, Idukki, Kuttiyadi, Idamalayar) are NEEDS-DATA (P3); the rule prices them. Cochin's four
wharf berths cost Rs 224 lakh in 1955-59 [S, PC] (A-IF-13 per-berth cost). Telecom, water and sanitation unit costs: NEEDS-DATA (C).

**Selection.** Candidates by benefit per rupee (gap closed in the horizon year per lakh of cost, a lever weight for a division's own
gap so that Malabar is not starved, A-IF-14), started while the projected envelope over the build years covers their spending.

**Who decides (IF-U1).** A candidate costing more than `approval_threshold_lakh` (500 at 1958 prices) or creating a new kind of asset (a
new port, airport, rail line, a hydro scheme over 50 MW, nuclear) is **proposed**, not started: it waits in `infra.proposals` and appears in
the month's `Result.proposals` (kind `project`), never a halt. A steering file or the year proposal approves it with the open-map lever
`infra.projects.approve.<id>: 1` (or rejects with 0). With `projects.origination.autonomous: 1` (the pilots and ensembles) the engine
approves its own proposals after `decision_lag_months` (12). Smaller projects start on their own in every mode. **Canon decisions stay
canon:** Vizhinjam's deep-water port is never originated by the rule before the 1961 review answers it (`sites.csv` row `vizhinjam_deep`,
`canon_gate: 1961-review`).

**Extra external credit (IF-U5).** Behind `infra.links.credit`: a proposal over the threshold may carry a project loan offer (World Bank
type: share 0.40, rate 4.75%, 25 years, 4 grace, the terms of the canon Sengulam loan) with probability `credit.p_offer` (A-IF-15, C). The
loan adds to the envelope and posts `loan` (instrument gov_debt_ext), `gov_purchase:infra`, then `interest:external_debt` and `repay`:
every kind already has a leg rule in `params/ledger_legs.yaml` and a line in `world/accounts.py` KIND_BLOCK; the investment register adds
`infra` to its `EXISTING` tuple so the spending is counted once. In canon runs the offer is a proposal like the project.

**Salience (IF-U4).** Behind `infra.links.salience`: the power shortfall feeds the government's `industry` issue as an `extra` (norm 0.10,
`params/government.yaml` A-GV28 pattern), and the Plan's works split tilts toward the sub-sector with the largest gap, at most `tilt_cap`
0.30 relative (the A-J3b form), so a growing shortfall moves money to power without anyone hand-picking it.

### 3.4 Development Fund projects
Development keeps running its canon Fund projects and its accounts. I1 reads development's project register each month: an opened `hydro`,
`thermal`, `transmission`, `irrigation`, `flood_control` or `harbour` project becomes an I1 asset with id `dev:<id>`; I1's own are
`infra:<id>`. One test: the 1959-01 opening supply equals `development.power.supply_mw` exactly, and no plant is counted twice.

### 3.5 What it feeds (each behind a dated switch, `infra.links.<name>.live_from`, 9999 until the user sets a year)
| Switch | Into | What |
|---|---|---|
| `power` | capacity, prod, development, D23 links | `infra.power` (same keys as `development.power` plus `peak_mw`, `firm_mw`, `storage_share`, `by_division`) replaces it for the load-shedding bus, `power_ok` and the Fund plants' power factor (rows C02, W02) |
| `plan_heads` | government's Plan, capacity | the Plan heads become projects (3.3); capacity's road and irrigation schemes stop |
| `prod_demand` | infra itself | industrial demand from production's electricity purchases instead of econ_m |
| `irrigation` | agriculture | `infra.irrigation` (same keys as `development.irrigation`) replaces it |
| `network` | D1, D23 links, migration | `infra.network` hours and freight costs by mode; the transport engine is off from 1959-01 (IF-U9) and I1 republishes its two indicators |
| `import_cap` | agriculture, D1 | the rice import cap = grain-handling capacity of the ports a month × `ports.food_share` (A-IF-16) instead of 60,000 t |
| `location` | prod (D23 L5) | `power_share`, `port`, `travel` by division from `infra.access` instead of the fixed `links.location` values |
| `health_water` | health | `sanitation_index` by division = 0.30 + k_index × the change in safe-water and latrine coverage since the opening; other-causes mortality × (1 − k_wash × that change) (A-IF-17, weak prior, reported, IF-U8) |
| `hh_electric` | households C1 | electric durables' ownership ceiling × the cell's electrified share; electricity's price in fuel_light from the domestic tariff |
| `air` | K2 (abroad) | Gulf seats a week as K2's travel-access term |
| `budget` | econ ledger | December rows `set_head` "Infrastructure: operation and maintenance (I1)" for next year = O&M share × cost of assets opened since 1959 (A-IF-18) |
| `salience` | government | 3.3 |
| `credit` | ledger | 3.3 |
| `channels` | government `when` | `power_shortfall`, `load_shedding_hours`, `port_congestion`, `phone_waiting_k`, `safe_water_share`, `electrified_share` |

## 4. Decisions, laws and levers
`params/infra.yaml` (every leaf a lever `infra.<path>` via `tools/gen_levers.py infra`, read through `levers.overlay` each month;
`infra.projects.approve` is an open map); the tables `params/infra/sites.csv`, `templates.csv`, `ports.csv`, `opening_1959.csv` are data,
not levers (a project's numbers move through its template's lever `infra.templates.<kind>.<field>` multipliers). Layout:

```
shadow_from: "1959-01"
links: {power, plan_heads, prod_demand, irrigation, network, import_cap, location, health_water, hh_electric, air, budget, salience,
        credit, channels: {live_from: 9999}}
divisions: [travancore, cochin, malabar, canara, islands]
cpi_ref: 430.0
power: {demand: {intensity_solve: 1, hh_kwh_elasticity, kwh_per_connection, pump_kwh, public_share, load_factor: 0.79},
        hydro: {rain_elasticity: 1.2, storage_lag_months: 1, dry_reserve_months, design_load_factor: {storage: 0.5, ror: 0.35}},
        thermal: {availability: 0.80}, india_import_mw: 0, india_price_rs_kwh, td_loss: {opening, floor, per_lakh},
        connection_freeze: 0.10, tariff_rs_kwh: {domestic, commercial, lt, ht, pumps},
        board: {in_force: 0, licensee_share: {travancore: 0, cochin, malabar, canara}, takeover_years}}
roads: {delta, maintenance_need_share, speed_by_class_surface, vehicles: {elasticity: {bus, lorry, car, two_wheeler}}}
rail: {...}  ports: {food_share: 0.5, reserve: 0.20, ...}  air: {...}  telecom: {...}  water: {...}  sanitation: {...}  irrigation: {...}
projects: {origination: {autonomous: 0, approval_threshold_lakh: 500, decision_lag_months: 12, horizon_years: {...},
           reserve_margin: {power: 0.15, ports: 0.20}, region_weight: 0.3, tilt_cap: 0.30},
           plan_split: {power: {...}, transport: {...}, irrigation: {...}, housing_other: {water: 0.5, sanitation: 0.3}},
           hydro_cost_lakh_mw: 12.5, scale_exponent: -0.15, build_months: {base: 36, exponent: 0.3}, om_share: {...},
           credit: {p_offer: 0.3, share: 0.40, rate: 0.0475, years: 25, grace: 4}}
templates: {<kind>: {cost_mult: 1.0, months_mult: 1.0}}
```

Catalogue builds made **done** by this packet (with their tests): `B-power-board` (phase I1b: `board.in_force` and the licensee takeover
are the Board's levers; its institution head is already in the entry), `B-road-transport` (phase I2: the state bus fleet and nationalised
routes as `roads.vehicles.bus_state_share`, buses bought through the kit), `B-state-enterprise` (phase I5). `B-nuclear-programme` stays open.
New `policy/readers.yaml` lines: `overlay.infra` (engine infra) and the `infra.projects.approve.` prefix.

## 5. Opening (1 January 1959)
- **Power:** every plant in `development.power` (Pallivasal 38.5, Sengulam 48, Poringalkuthu as canon has it [VERIFY whether canon counts
  Poringalkuthu inside `base_mw`]) plus the plants under construction (Neriamangalam, Kayamkulam) from development's register; demand
  equal to development's base load (A-IF-1). Real check: 1960 capacity 147.5 MW [W].
- **Connections:** domestic connections = 1956 domestic sales 14.2 MU [S, PW] / kWh per connection (NEEDS-DATA, calibration parameter);
  pumps from 17.6 MU [S, PW] likewise; Malabar's private licensees' share NEEDS-DATA (PW: they existed and charged more).
- **Roads:** T-C 7,500 miles from capacity (unit: road miles, A-FC); Malabar and Canara km NEEDS-DATA (`opening_1959.csv`, flagged); classes
  and surfaced shares C. Vehicles: transport.yaml's 1951 stock (T-C 12,000, Malabar 40% of that, A-TT-7, weak) grown to 1959 by income.
- **Rail:** the 1951 network edges (Shoranur-Cochin BG; Quilon-Trivandrum MG; the Malabar line) from `data/manual/network_1951.csv`.
- **Ports:** Cochin at 2.0 Mt a year (it crossed 2 million t in 1959-60 [S, PC]); the four 1955-59 berths in it; minor ports NEEDS-DATA;
  the grain-handling cap solved so that today's 60,000 t a month is the opening `import_cap` (continuity, A-IF-16).
- **Water, sanitation:** NEEDS-DATA for 1959 (the first census figures are 1991: tap 17.7%, well 76.2% [W, P3]); opening = health's
  `sanitation_status_quo` 0.30 read as coverage of safe water and latrines (A-IF-19, C), so the link starts neutral.
- **Irrigation:** development's irrigated acres plus capacity's Plan stock (both 0 or canon at 1959-01), as hectares.
- **Telecom, air:** NEEDS-DATA (C, flagged); Trivandrum airport exists [W]; Cochin's Willingdon Island airstrip and naval airfield [W, P3].

## 6. Calibration and backtest
- **Demand (offline, on approved years).** Run the demand block over the approved World's 1952-58 econ_m sector series and compare its
  growth with real T-C sales, 156.9 MU (1951) to 269.2 MU (1956), 11.4% a year [S, PW]. Report the error; the intensities are not tuned
  to it (the alternate economy differs), the gap is a finding.
- **Hydro and rain.** The 1951 generation of 163.8 MU (18.7 MW average) [S, PW] against Pallivasal's capacity gives a load factor check;
  a dry year in the IMD record must lower generation (test, sign only). Load-shedding years are NEEDS-DATA (P3), so no level is fitted.
- **Origination, real mode.** A non-canon replay with `sites.csv`'s `real_*` dates forced and the real Plan split: capacity must follow the
  real path (147.5, 192.5, 546.5, 1,011.5 MW) by construction; the test is the **demand side**: the shortfall in 1965-75 and kWh a head in
  1980-81 (112 kWh, all-India 120.5 [W, P3]). Then the **free** run (the rule chooses): report the log error of capacity against real by
  year, without tuning; the expected difference (the alternate Plan is smaller or larger) is explained, not fitted.
- **Later anchors** (reported when years arrive): Cochin 13.1 Mt in 2000-01 [P]; net irrigated 333,000 ha in 1990-91 [P, RBI]; electricity
  as main lighting 70.2% (2001), 94.4% (2011) [W]; tap water 17.7% (1991) [W]; 229,892 telephone connections by March 1990 [P, summary].
- **Mortality.** `k_wash` is a weak prior with a range (A-IF-17); the 1959-78 pilot rerun reports the death-rate path with the link on and
  off. It is not tuned to break the 13.5 plateau.
- **All-links check:** each link alone from 1959-01 against infra off, 1959-66, as D23/D24/D26.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| I0 | `params/infra.yaml`, the CSVs, levers, readers line, engines.yaml row, world_modes rows (off to 1958, shadow 1959-); engine skeleton reading development, capacity, transport and the Plan into its opening; transport engine off from 1959-01 with its indicators republished; interaction matrix rows IF01-IF14 (C02, W02 rewired) | opening supply equals `development.power.supply_mw`; replay of 1958 exact; every link off reproduces today's 1959 |
| I1a | power: demand, inflow, storage, dispatch, peak, shortfall, connections, tariffs; Fund plants absorbed | a drought year lowers hydro MU; `power` off: capacity and prod unchanged; on: the bus fires on infra's shortfall |
| I1b | `kits/projects.py`; origination for power; envelopes; proposals and approvals; extra credit; Board (`B-power-board` done) | spend never exceeds envelope; no double count with capacity schemes; a large project waits in canon mode and starts in autonomous mode; ledger balances with credit on |
| I2 | roads, vehicles, rail, ports, inland water, air, urban buses (`B-road-transport` done), telecom; network and access; links network, import_cap, location, air | the 1959 import cap equals 60,000 t; network hours equal transport's at the opening |
| I3 | water, sanitation, irrigation; links health_water, irrigation, hh_electric, budget, salience, channels | health's index unchanged at the opening; irrigation acres equal development's |
| I4 | all-links check 1959-66; the 1959-78 pilot rerun with I1 live (and with D1, K2), against faults 4 and 5; report with proposed live dates | |
| I5 | `B-state-enterprise`: a catalogue `programme`-like `project` spec built by the kit, commissioned into production's works table | an enterprise entry halts no run once done |

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| IF-U1 | Who starts projects | (a) the engine, all; (b) the engine starts small ones, large or new-kind ones are proposals the user approves (autonomous runs approve by rule after 12 months); (c) only canon | **(b)**: the economy needs a pipeline, and big dams and ports are history the user should own |
| IF-U2 | Real projects | (a) real sites as geography, real dates and costs only in the backtest; (b) real projects at real dates as canon | **(a)**: an alternate Kerala builds in its own order and time |
| IF-U3 | The Plan's heads | (a) I1 turns the power, irrigation, transport and water money into projects and capacity's schemes stop; (b) keep generic schemes | **(a)**: today the power head buys nothing (pilot fault 4) |
| IF-U4 | Plan split | (a) the works split tilts toward the largest gap (capped at 30% relative); (b) fixed A-PF-P7 shares | **(a)** |
| IF-U5 | External project loans | (a) offers drawn for large projects (a proposal in canon runs); (b) only the Plan's 20% credit | **(a)** |
| IF-U6 | Conflicting real figures | Neriamangalam: canon's 45 MW stands; Kuttiyadi: 75 MW first stage (CEA) with a later extension template; Sholayar 54 MW | **as stated**; only the backtest uses them |
| IF-U7 | Power from India (Madras supplied 19.28 MU to Travancore in 1948-49 [S, PW]) | (a) a lever, 0 until a canon agreement; (b) on at the 1949 level | **(a)**: no power agreement is in canon; a proposal can add one |
| IF-U8 | Water, sanitation and mortality | (a) a weak prior with a range, reported; (b) none | **(a)** |
| IF-U9 | The transport engine | (a) off from 1959-01, superseded by `infra.network`; (b) keep both | **(a)**: nothing reads it |
| IF-U10 | Live dates | proposed after I4 | **yes** |

## 9. As built

Built 2026-11-19 (D27 phase 3) taking every recommended decision (IF-U1 b, U2 a, U3, U4, U7 a, U8 a, U9 a; live dates IF-U10 stay
proposals). Engine `kerala_sim/world/engines/infra.py`, kit `kits/projects.py`, parameters `params/infra.yaml` (levers `infra.*`, 107),
sites `params/infra/sites.csv`, channels `infra.power`, `infra.month`, `infra.network`, `infra.irrigation`, `infra.water`, `infra.air`,
`infra.proposals`, `infra.ledger`. Off to 1958, shadow from 1959-01; the `transport` engine is off from 1959-01 (IF-U9). Tests
`tests/test_infra.py`. Assumptions A-IF-1..19 in ENGINES.md.

**Links built** (each 9999): `power` (capacity's load-shedding bus, firms' `power_ok`, government's issue), `plan_heads` (capacity's
`road_miles` and `irrigated_acres` schemes stop), `irrigation` (agriculture's yield multiplier), `import_cap` (agriculture, both paths),
`health_water` (health's sanitation index + I1's change), `budget` and `channels` (published; the econ ledger reader is not yet wired:
nothing reads `infra.ledger` until the link is live, so the wiring waits for the live date), `network` and `air` (published for D1 and
K2; D1 reads `infra.network` in shadow).

**Simplifications against the note** (each a later step, none changes the opening):
- **Approvals** are one lever per site (`infra.projects.approve.<site>`: 1, 0, or -1 undecided) plus `thermal` and `berth` for template
  projects, because the param tree has no open maps.
- **Not built:** the credit offers (IF-U5, A-IF-15), `location`, `salience`, `hh_electric`, `prod_demand`, the regional weight in the
  origination order, rail and telecom projects (telecom and air are bought as minor works only), road condition decay.
- **Demand** follows the real value added of the electricity-using sectors and domestic connections x income per head, from an opening
  equal to development's base load + need. Development's canon plants are read each month and counted once.

**Shadow report, 1959-1975 (autonomous approvals, non-canon):** opening supply 86.5 MW = development's; firm supply moves with rain
(storage window 12 months); demand 69 MW (1959) to 125 MW (1975), about 4% a year, because the electricity-using sectors grow slowly in the
pilot economy (fault 4 of the pilot); real Kerala's demand grew much faster. With the Plan's power head at about Rs 93 lakh a year, the
generation envelope pays about Rs 60 lakh a year, so the projects started (Lower Periyar 1965; a 30 MW thermal unit; a Cochin berth
extension) build at the money's pace: the thermal unit opened about 1971, the berth about 1972 (Cochin 2.0 to 2.7 Mt, import cap
60,000 to 81,000 t a month). No shortfall in any month. Connections 60,000 to 291,000; roads +4%; safe water 0.30 to 0.33. **The binding
constraint is the Plan's money, not the rule**: a proposal for the user is the size of the power head (or IF-U5's credit offers).
