# D39. Fisheries and the coast (D27 row X1)

*Status: **proposed 2026-11-19**, phase 5 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase5-fisheries-environment-health-sport.md`
(P5, section X1, with its tags) and `research/real-twin-1956-2025-partB.md` (fish exports). Most P5 landings figures are search snippets:
they are graded **C** here (calibration targets that may move), never sourced facts; NEEDS-DATA marks a parameter with no source.
Assumption ids are **A-FH-n** (unused). Interaction rows **FH01-FH10**, and the matrix's missing row **C05** (climate into fisheries) is
closed by FH01.*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `econ_m` / `econ` | a `fisheries` sector (one of 13): factor shares 0.30/0.50, Engel 0.8, price from the Pink Sheet "Shrimps, Mexican" (A-EC15), output = the plan's month output (no physical engine; `phase34` says fishing "follows the physical engines", but none exists) | catch, fleet, monsoon and stocks do not exist; output is the plan's trend |
| `econ_m.exports` | line `fish` (econ_external: sector share 1.0, export share 0.15; partner split 0.60 India, 0.40 Ceylon) | exports are a fixed share of the plan's output |
| `worlddelta` / twin | `fish` is one of the three twin export goods (A-WD-X1) | compares the plan's line with India's series |
| `trade` (T1, D36) | `fish` is an Armington (differentiated) good; partner demand from region imports (A-TD-6) | supply capacity is econ's line |
| `households_v2` | a `fish` consumer good (Rs 3.40 base, income e 0.90, own price −0.80; community shifts) | no fish price of its own |
| `households` | fisheries' workers by class (labourer 0.50, worker 0.10, owner 0.20, tenant 0.20) and by community | no fisher community or fleet class |
| `params/projects.yaml` | `vizhinjam_fishing_harbour` (canon; start 1957-10, 24 months, Rs 25 lakh, "mid-1959") | a harbour that feeds nothing |
| research | `fisheries` field (0.10-0.15 of the stations' spending) | no fisheries outcome to move |
| canon | the [[Indo-Norwegian Fisheries Project]]: Kerala's own agreement with Norway, in force November 1952, trawlers, ice plants and cold stores at Neendakara and Sakthikulangara (`wiki/economy/indo-norwegian-fisheries-project.md`, user-approved 2026-11-01); no fleet size, money or term in canon | |

**Canon in force at 1 January 1959.** The INP (above) and the Vizhinjam fishing harbour (opening about mid-1959). Nothing in canon on
trawl licensing, a monsoon ban, fishermen's organisations or fishing clashes. Any of these is a proposal or a lever (section 4, 8).

## 2. Scope
In: marine fish stocks (three groups) and their dynamics; effort by fleet class and division; the monsoon season; catch, landings by
division, the prawn export catch; mechanised fleet entry and exit driven by profit and programmes; the conflict between mechanised and
country craft over inshore grounds (clashes, deaths); fishers' crew and incomes; the fisheries index econ reads; regulation levers (a
monsoon ban, an inshore zone, licences, mesh); proposals the user decides; the wiki tables (landings, fleet, clashes).

Out (first cut and possibly later packets): inland fisheries and aquaculture (P5 X1.7: about 11% of production, year unknown, C); the
Vembanad and Kuttanad brackish fishery (X2 owns the water regime and publishes salinity; a later FH link reads it); processing plants as
firms (prod owns them); fishers' politics beyond a hurt term; cyclones at sea (hazards).

## 3. The engine (`fisheries`)
Key `fisheries`, module `kerala_sim/world/engines/fisheries.py`, model `kerala_sim/fisheries/` (`stocks.py`, `fleet.py`, `conflict.py`),
pure functions the backtest reuses. Phase `physical`, `after = ("climate",)`; reads `climate.month` (same month), `drivers.month`
(the shrimp price, the rupee rate), `money.month` (CPI) and lagged `~econ.year`. Monthly; fleet decisions each January. Off 1947-1958,
shadow from 1959-01. **All draws** (recruitment shocks, clashes, clash deaths) use the engine's own generator seeded by the month and a salt
(`fisheries:{label}:{salt}`, the abkari pattern), never the World's.

### 3.1 State
| Stock | Shape | Meaning |
|---|---|---|
| biomass B | group (3: `pelagic` oil sardine and mackerel, `prawn` penaeid prawns, `demersal` other) | tonnes on the Kerala shelf (one shared stock: fish cross division lines) |
| recruitment shock z | group | AR(1) log deviation, drawn each January |
| effort E | fleet (3: `country` non-motorised, `motorised` outboard, `mechanised` trawlers) × division (4) | boat-days a month = boats × days fished |
| boats N | fleet × division | the fleet; `motorised` is 0 at the opening (outboards came later in real Kerala, NEEDS-DATA date) and enters only by a lever or programme |
| crew | fleet × division | workers = boats × crew per boat (C) |
| profit memory π | fleet × division | the last 12 months' profit per boat |
| conflict memory H | division | decaying sum of clashes (raises the next rate, as justice's Hawkes) |

### 3.2 Each month
1. **Season and effort (A-FH-1, C05).** Days fished = base days × `season.<fleet>.m<k>` (12 explicit leaves per fleet, C: country craft
   lose most of June-August to the sea, mechanised boats fish through unless banned) × (1 − ban share of the month for mechanised boats).
   Effort E = N × days. The monsoon months come from the calendar; the rain ratio of `climate.month` (by division) adds a storm factor
   `(1 − storm_k × max(0, ratio − 1))` for country craft (C).
2. **Catch (A-FH-2).** `C_{g,f,d} = q_{g,f} × E_{f,d} × B_g / Σ_d area_d` with a zone split: mechanised trawl effort catches `prawn` and
   `demersal` at q (C, solved, 3.4) and pelagics at a small q; country and motorised craft catch all three. An inshore zone (lever
   `regulation.inshore_km`, 0 at the opening) moves mechanised effort offshore, where its prawn q is `offshore_q_mult` (C) of the inshore q.
3. **Stocks (A-FH-3).** Schaefer surplus production, monthly: `B += (r_g/12) B (1 − B/K_g) × exp(z_g) × rec_season_g(m) − Σ C_g`, with
   z_g ~ AR(1) N(0, σ_g) drawn each January (C ranges; oil sardine is known for large swings, P5 snippet) and a monsoon term
   `z_g += ρ_g × ln(June-September rain ratio)` (ρ default **0**, NEEDS-DATA: a researcher brief R-X1-E on the sardine-monsoon link;
   the lever exists so a sourced value can enter without code).
4. **Prices (A-FH-4).** Export prawn price = the drivers' "Shrimps, Mexican" US$/kg × the rupee rate × `prawn_price_ratio` (C, solved so the
   1959 prawn value matches the export line's opening). Home fish price = CPI × (landings for home use / opening)^(−1/0.80) (households_v2's
   own-price −0.80, already C there), smoothed over 3 months.
5. **Exports (A-FH-5).** Prawn export tonnes = min(prawn catch × export share, freezing capacity), capacity = `cold_chain.t_month` (a
   lever; opening solved from the 1955-56 point: 42,731 cwt of fish and prawns abroad, Rs 31.85 lakh, research partB, about 2,170 t).
   The INP's ice plants and cold stores (canon) are inside the opening capacity; a programme or act raises the lever.
6. **Incomes (A-FH-6).** Revenue per boat by fleet; owner share 0.35 and crew share 0.65 (the share system of a CPPR student survey,
   [W] secondary, applied as C); costs per boat-day (fuel for mechanised and motorised, C, NEEDS-DATA); profit per boat into π.
7. **Fleet (January, A-FH-7).** Mechanised entry = κ × N × max(0, π/π* − 1) + `programme.boats.<division>` (levers; the INP's boats and a
   session's programme), exit = χ × N × max(0, 1 − π/π_min); cap `regulation.licence_cap` (inf at the opening); berths
   (`harbour.berths.<division>`, a lever a harbour project raises; Vizhinjam's opening a dated change the builder sets from the project
   register, not a fixed date in the engine). Country craft: N moves with the crew pool (econ's fisheries employment share) and with
   country profit (slow, χ_c C). New mechanised owners come from outside the fishing community in share `outsider_share` (C 0.5; the CPPR
   claim is [W] secondary; NEEDS-DATA).
8. **Conflict (A-FH-8).** Overlap O_d = inshore mechanised effort / (inshore mechanised + country effort). Clash rate
   `λ_d = c0 × O_d × (1 + max(0, 1 − cpue_country_d / cpue0_d)) × (1 + α H_d)` a month (Poisson on the engine's generator); deaths per
   clash capped negative binomial (C). The scale c0 is C and checked against the one real count found ("more than 50 fishermen killed
   1970-85", single secondary source, snippet: a shape check, never a fit target). Each clash is a record (division, sides, deaths);
   named victims, organisations and leaders are proposals only.
9. **Publish.** `fisheries.month` (biomass, catch by group, fleet and division, effort, cpue by fleet, prices, exports, crew, incomes,
   clashes, channels), `fisheries.index` ({fisheries: catch value at opening prices / opening}, exactly 1.0 in January 1959 by 3.4) and
   `fisheries.year` (December: the wiki tables).

### 3.3 What it feeds (each behind `fisheries.links.<name>.live_from`, 9999 until the user sets a year)
| Switch | Into | What |
|---|---|---|
| `econ_output` | econ_m | the fisheries sector's month output = plan × `fisheries.index` (read from `world.lag`, the A-LK-0 pattern, since a lagged read of a shadow path through `world.get` raises ShadowLeak); a few lines beside the `output_from` index branch (FH01) |
| `exports` | econ_m exports | the `fish` line × prawn export value / opening (FH02); T1's `fish` Armington capacity reads the same ratio when T1's `exports` is live |
| `c1_price` | households_v2 | the fish good's price relative = home fish price / opening (FH03) |
| `justice` | justice | each clash enters J1's riot cases and deaths in its division (J1 already counts bus riots; this is a published-record read, no bus kind needed while shadow) (FH04) |
| `politics` | politics hurt | `inp["fish_hurt"]` = k × (1 − cpue_country / cpue0) on the coastal cells of christian, muslim and avarna communities, weights by `community_share.<division>.<community>` (C, NEEDS-DATA: P5 X1.6 has only qualitative shares); k = 0 at build (FH05) |
| `proposals` | the year's proposal | kinds `trawl_regulation_demanded` (clashes over a threshold in 12 months or country cpue down by a share), `harbour_programme` (berths binding), `fisheries_board` (exports over a level); the user picks (FH06) |
| `channels` | government `when` | `fish_landings_t`, `mechanised_boats`, `cpue_country_rel`, `fish_clashes_12m`, `prawn_exports_t` (FH07) |
| `research` | — | the research `fisheries` field's lnZ multiplies q of mechanised craft by exp(lnZ) (gear technique) (FH08, not first cut) |
| `x2_brackish` | — | X2's Vembanad salinity into an inland group (FH09, not first cut) |
| `labour` | labour | fishers as a bargaining unit (FH10, not first cut) |

### 3.4 Solving the opening (January 1959)
Given the 1959 target landings L0 by group and fleet shares, the opening biomass ratio β0 = B0/K (C) and r_g (C), K_g = L0_g /
(r_g β0 (1 − β0)) so the stock is at its surplus-production equilibrium, and q_{g,f} = L0_g × share_f / (E_f,0 × B0_g) per fleet. Then the
first month's catch equals the target exactly, `fisheries.index` = 1 and every link reproduces today's numbers.

## 4. Decisions, laws and levers
`params/fisheries.yaml` (every leaf a lever `fisheries.<path>`, `tools/gen_levers.py fisheries`, `levers.overlay` each month, a
`policy/readers.yaml` line `overlay.fisheries`); tables `params/fisheries/opening_1959.csv` (boats and crew by fleet and division). Layout:

```
shadow_from: "1959-01"
links: {econ_output, exports, c1_price, justice, politics, proposals, channels, research, x2_brackish, labour: {live_from: 9999}}
opening: {landings_t: 195000, canara_add_share: NEEDS-DATA-C, beta0: 0.8,
          group_share: {pelagic: 0.55, prawn: 0.10, demersal: 0.35}, fleet_share: {country: 0.97, motorised: 0.0, mechanised: 0.03}}
stocks: {r: {pelagic: 1.0, prawn: 1.5, demersal: 0.5}, sigma: {pelagic: 0.5, prawn: 0.3, demersal: 0.2}, ar1: {pelagic: 0.3, prawn: 0.2, demersal: 0.5},
         rho_monsoon: {pelagic: 0.0, prawn: 0.0, demersal: 0.0}, rec_season: {pelagic: {m1..m12}, prawn: {m1..m12}, demersal: {m1..m12}}}
season: {country: {m1..m12}, motorised: {m1..m12}, mechanised: {m1..m12}}, storm_k: 0.5
fleet: {crew_per_boat: {country: 4, motorised: 5, mechanised: 6}, days_base: {country: 20, motorised: 20, mechanised: 22},
        kappa: 0.3, chi: 0.2, chi_country: 0.05, pi_star_rs: solve_opening, cost_per_day_rs: {country, motorised, mechanised}, outsider_share: 0.5}
programme: {boats: {travancore: 0, cochin: 0, malabar: 0, canara: 0}}
harbour: {berths: {travancore: solve_opening, cochin, malabar, canara}}
regulation: {monsoon_ban_days: 0, ban_start_month: 6, inshore_km: 0, offshore_q_mult: 0.5, licence_cap: .inf, mesh_mm: 0}
cold_chain: {t_month: solve_opening, export_share_prawn: solve_opening}
prices: {prawn_price_ratio: solve_opening, home_smooth_months: 3}
conflict: {c0: NEEDS-DATA-C, alpha: 0.3, tau_months: 12, deaths: {mean: 1.0, cap: 6}}
community_share: {<division>: {christian, muslim, avarna}}     # 12 explicit leaves, C
politics: {k_fish: 0.0}
proposals: {clashes_12m: 5, cpue_fall: 0.2}
```
All values above are **C** (stylised, ranges in the YAML comments), except the landings target (C from a snippet) and the export point
(partB). Acts and programmes (catalogue options to add, never canon until the user approves): a Marine Fishing Regulation Act
(`inshore_km`, `licence_cap`, `mesh_mm`; the real Kerala act of 1980 or 1981, P5 X1.5, as a template, its year and zones disputed in the
sources); a monsoon trawl ban order (`monsoon_ban_days`; the real 1988 notification as a template); a fishing harbours programme
(`build` berths); a mechanisation programme (`programme.boats`, the INP's continuation); a cold-chain or export board (`cold_chain`;
MPEDA 1972 [W] as a template); a fishermen's welfare fund (X7). **Ledger:** no new kinds; boat programmes and harbours are existing
project and `build` heads; fishers' incomes reach households through econ's sector when `econ_output` is live.

## 5. Opening (1 January 1959)
- **Landings (A-FH-9).** 195,000 t a year (the CMFRI 1950-60 average 195,426 t, a snippet of a bulletin, graded **C**; the bulletin's 1955
  point is corrupt, P5 flag 6). The Kingdom's coast includes Canara: `canara_add_share` (C, NEEDS-DATA: South Canara landings) adds to it.
- **Groups.** Oil sardine "about half" of Kerala's catch (snippet, period unspecified): pelagic 0.55 with mackerel (C); prawns 0.10 (C,
  NEEDS-DATA). β0 = 0.8 (lightly fished before mechanisation, C).
- **Fleet.** Mechanised boats: the INP's boats only (a small number; canon gives none; C 0.03 of catch, NEEDS-DATA); country craft and crew
  from econ's fisheries employment at the plan view (the builder reads `econ_m._employment`) over crew per boat.
- **Exports.** About 2,170 t and Rs 31.85 lakh in 1955-56 (partB) moved to 1959 by the export line's own growth; capacity solved to bind
  at 1.1 × the opening exports (C).
- **Continuity.** `fisheries.index` = 1 and every price relative = 1 at 1959-01; with every link off, approved years and 1959 reproduce
  exactly; with every link on, January 1959 is unchanged except the engine's own draws.

## 6. Calibration and backtest
Real mode (non-canon), a run from 1959 with the real shocks entered as logged shocks (never fitted): mechanisation by the real INP path
and the 1960s-70s trawler boom (fleet counts NEEDS-DATA: the builder enters only what P5 has), the 1988 ban (P5 X1.5).
- **Landings:** 1980s mean 3.72 lakh t, 1990s 5.44 (snippets, C), 2001-08 mean 5.98 (snippet), 2013 6.71 and 2014 5.76 lakh t (CMFRI,
  read [P]); mechanised 61% and pelagics 66% of 2014 landings (read [P]). Error by decade reported. The shape (rise 1970-75, fall
  1975-80, rise 1980-90, flat 1990s; [W]/[P] secondary) is checked as signs.
- **Fleet and people:** 2010: 21,781 craft, 4,722 mechanised (read [P]); active fishermen 140,222 (2005) and 145,396 (2010) (read [P]).
- **India scale:** FAO FishStat India marine capture and oil sardine 1950-2023 through `data/build_econ_fao_fishstat.py` (the processed
  CSV is not in the repo; the builder runs the script if the raw zip is present, else NEEDS-DATA) for the timing of the boom and the
  sardine swings, as shape only (India, not Kerala).
- **Clashes:** "more than 50 killed 1970-85" (single snippet) as an order-of-magnitude check.
- Only κ (fleet entry speed) and σ_g are fitted; r, β0 and the season stay C with their ranges in a sensitivity table.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| F0 | params, levers, readers line, engines.yaml, world_modes and schema rows (`fisheries.month`, `fisheries.index`, `fisheries.year`); stocks, season, catch, the opening solve; publish | 1958 replay exact (World draw count unchanged); January 1959 catch = target to 1e-9; index = 1; with zero effort the stock rises to K |
| F1 | prices, exports, incomes, the January fleet with programme boats and berths; regulation levers | a monsoon ban cuts mechanised catch in its months and raises the stock; doubling the shrimp price raises entry next January |
| F2 | conflict; links `econ_output`, `exports`, `channels`, `proposals` | no World draws; with `econ_output` live from 1959 January 1959 econ is identical |
| F3 | links `justice`, `politics` (k = 0), `c1_price` | turning each on changes nothing in its first month |
| F4 | the real-mode backtest; report with proposed live dates | |
**First cut = F0 to F2** (about 300 lines of engine and model). Not in the first cut: F3 links, `research`, `x2_brackish`, `labour`,
inland fisheries, the backtest's FishStat leg if the raw file is missing.

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| FH-U1 | Engine | (a) a new `fisheries` engine feeding econ's sector by an index; (b) a module inside agriculture | **(a)**: the stock, fleet and conflict have nothing in common with crops |
| FH-U2 | Stock model | (a) Schaefer surplus production for three groups; (b) age-structured stocks by species | **(a)**: the data (decadal landings, snippets) cannot support (b) |
| FH-U3 | Trawl regulation | (a) levers and proposals only (ban days, inshore zone, licences), the user dates any act; (b) the real 1980-81 act and 1988 ban dated in the engine | **(a)**: a ban year is canon; the real dates are disputed (P5 X1.5) |
| FH-U4 | Fleet growth | (a) profit-driven entry and exit plus programme boats; (b) an exogenous fleet path | **(a)**: the conflict and the boom must come from prawn prices and policy |
| FH-U5 | Canara's coast | (a) included with a NEEDS-DATA share; (b) excluded | **(a)**: Canara is a division of the Kingdom |
| FH-U6 | Mechanised owners | (a) an `outsider_share` lever (C 0.5) so the conflict has a class and community side; (b) owners from the fishing community | **(a)**, flagged as secondary-sourced |
| FH-U7 | The INP | (a) its boats and cold stores are inside the opening, later boats by programme levers a session sets; (b) invent a fleet path for it | **(a)**: canon has no numbers |
| FH-U8 | Organisations | fishers' unions, a federation, named leaders | proposals only, never drawn as fact |
| FH-U9 | Live dates | proposed after F4 | **yes** |

## 9. As built
First cut F0-F2, 2026-11-19 (builder Claude in the main session, every recommended decision taken). Engine `world/engines/fisheries.py`
(phase physical, after climate; off to 1958, shadow from 1959-01; every draw on its own hashed generator, tested), parameters
`params/fisheries.yaml` (levers `fisheries.*`, 114), tests `tests/test_fisheries.py` (7). Built: three stocks (pelagic, prawn, demersal)
with Schaefer dynamics and an AR(1) recruitment shock drawn each January, K and q solved so 1959 is at the opening landings (195,000 t x
1.1 for Canara); three fleets by division with season shares and storm days (country craft, May-November only, A-FH-1); the monsoon ban
and the inshore zone; the home fish price by landings (elasticity -0.8, smoothed 3 months); prawn exports capped by cold-chain capacity;
profit per boat and January entry and exit of mechanised boats against the opening year's profit, berths and the licence cap; trawler
clashes as Poisson with memory; proposals `trawl_regulation_demanded` and `harbour_programme`; `fisheries.index` (1.0 in January 1959) and
the `econ_output` link in econ_m (the fisheries sector = plan x index while live). Smoke 1959-1963: landings 21-23 thousand t a month, the
index 0.97-1.06, mechanised boats 20 to 23, no clashes (overlap is tiny at 20 trawlers); prawn exports sit at the cold-chain cap from the
start (the cap is 1.1 x the opening, so any good season binds: lever `cold_chain.add_t_month`).
**Deviations:** the prawn export price follows the CPI (drivers has no shrimp series, A-FH-4b); motorised craft are 0 at the opening and
their q is 1.5 x country craft's (C). **Not built yet:** links `exports` (econ_m's export lines), `c1_price`, `justice`, `politics`,
`research`, `x2_brackish`, `labour`; inland fisheries; the real-mode backtest; named harbours. Assumptions A-FH-* in `sim/ENGINES.md`.
