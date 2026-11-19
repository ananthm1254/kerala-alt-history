# D40. Environment, forests and water (D27 row X2)

*Status: **proposed 2026-11-19**, phase 5 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase5-fisheries-environment-health-sport.md`
(P5, section X2, with its tags); figures marked "(snippet)" there are graded **C** here, never sourced. NEEDS-DATA marks a parameter with
no source. Assumption ids are **A-EV-n** (unused). Interaction rows **EV01-EV12**.*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `climate` | the real IMD rain by division and month (`climate.month`, `by_div` ratios) | real data: nothing on the ground changes it (kept so, EV-U8) |
| `disasters` | floods (monsoon month ratio ≥ 1.8, belt taluks of Kuttanad and Vembanad, A-DS-1/2) and landslides in eight hill taluks (`p = p_per_x × x`, p_per_x 0.25, deaths lognormal median 14, A-DS-9); three uniforms a hill division a month from the World's generator, drawn whether or not anything fires | the hills never change: forest loss, roads and settlement do not move the landslide or flood odds |
| `plantations` | rubber, tea and coffee vintages; `plantations.area` (planted ha by crop) moves with price and the land sales | the land comes from nowhere |
| `builds` | the W-1E land sales (100,000 acres over five years from 1954-08, `builds.plantings`) and the High Range Colonisation Scheme's colony plots (`builds.new_land`; canon: 48 colonies, 7,698 families by October 1958, five-acre plots) | no forest is cleared by them |
| `infra` (I1, D33) | hydro sites (`params/infra/sites.csv`: Panniar, Sholayar, Sabarigiri, Kuttiyadi, Idukki I and II, Idamalayar, ...), storage flag, MW; projects ordered each July; `infra.power` own MW by kind | no reservoir area, no submergence, no catchment |
| `agriculture` | rice by season (virippu, mundakan, puncha 0.15 of the year, harvest March-April) by division, taluk weights | Kuttanad's dry-season (puncha) crop does not see salinity or a barrage |
| `econ` | `forestry_mining` and `construction_utilities` sectors | no timber or sand quantity |
| canon | the Thottappally Spillway (Kuttanad, opened 5 December 1954, protects 125,000 acres, `params/projects.yaml`); the High Range scheme (its language aim hidden) | nothing on forest law, protected areas, sand or a salt barrier |

## 2. Scope
In: natural forest cover by division and zone (hill, midland); its loss to plantations, colony plots, encroachment and reservoirs, and its
regrowth and planting; a degradation index from logging; the recorded (legal) forest area beside the cover; the Kuttanad salinity regime
and a barrage as a lever; river sand extraction; the links into disasters (landslides, floods), agriculture (Kuttanad's puncha crop) and
later hydro (siltation); the proposals forest law raises; the wiki tables (forest by division, causes of loss, salinity, sand).

Out: rainfall and climate change (climate stays the real record, EV-U8); wildlife and named protected areas as fact (proposals only);
tribal land alienation (K4 society later, a flagged gap); air and water pollution (later); coastal erosion (later).

## 3. The engine (`environment`)
Key `environment`, module `kerala_sim/world/engines/environment.py`, model `kerala_sim/environment/` (`forest.py`, `kuttanad.py`,
`sand.py`), pure functions. Phase `physical`, `after = ("climate", "plantations", "builds")`; reads lagged `~econ.year`,
`~households.class_share`, `~demography.N` and, through `world.lag` (infra is shadow), `infra.power`. Monthly; the forest moves monthly,
acts and drives each January. Off 1947-1958, shadow from 1959-01. Deterministic in the first cut (no draws); a later eviction-drive draw
would use the engine's own hashed generator (`environment:{label}:{salt}`).

### 3.1 State
| Stock | Shape | Meaning |
|---|---|---|
| cover F | division (4) × zone {hill, mid} × tenure {reserved, private} | km² of natural forest canopy (the map-based meaning, EV-U2) |
| recorded R | division | km² of legally recorded forest (administrative; moves only by acts: vesting, de-reservation, regularisation) |
| cleared | division × cause {plantation, colony, encroachment, reservoir} | cumulative km² since 1959-01 (and the opening's pre-1959 totals as a published memo) |
| degradation D | division | 0-1 canopy quality index from timber removals |
| settlers | division | cumulative encroaching households since 1959-01 |
| salinity S | Kuttanad (one) | dry-season salt index, 1.0 at the opening (no barrage) |
| sand | division | cumulative extraction (t) and a riverbed index |

### 3.2 Each month
1. **Plantations (A-EV-1).** cleared_plantation = Σ_crop max(0, Δ planted ha of `plantations.area` since last month) × `from_forest.<crop>`
   (C: tea 0.9, coffee 0.8, rubber 0.3, since much rubber went onto midland gardens; NEEDS-DATA), split hill/mid by crop (`zone.<crop>`).
   Only increments after 1959-01 count: the opening holds everything before.
2. **Land sales and colonies (A-EV-2).** cleared_colony = the month's planted hectares of `builds.plantings` not already in
   `plantations.area` (the cardamom and pepper part) plus colony plots of `builds.new_land` × `from_forest.colony` (C 0.9), all hill
   zone of the division the scheme names (Travancore for the High Range).
3. **Encroachment (A-EV-3).** Settler households a month h_d = h0 × P_d × hunger^a × (1 − enforcement), where P_d = landless and tenant
   share of the plains divisions (households class shares, weighted by `source_weight.<from>.<to>`, C: Travancore and Cochin feed the
   High Range, Travancore and Malabar feed Wayanad) and hunger = rice price relative (money) × (rural population / opening)
   (C exponent a 1.0); enforcement a lever (0.3 at the opening, C). Cleared km² = h × `ha_per_settler` (C 2.0, NEEDS-DATA) / 100. h0 solved
   (3.4). The real record has "about 70,000 Malayalis" to the high ranges by 1951 under Grow More Food ([W/P], several sources that may
   cite one another): a shape check of the opening's settler flow, not a target.
4. **Reservoirs (A-EV-4).** Submergence = new storage-hydro MW in `infra.power.own_mw.hydro_storage` (only I1's own, opened since 1959)
   × `km2_per_mw` (C 0.077: Idukki's about 60 km² for 780 MW, [W], one point) × `forest_share_reservoir` (C 0.8). A named site's area
   overrides it when a sourced value is added to a new `sites.csv` column `area_km2` (NEEDS-DATA except Idukki).
5. **Regrowth and planting (A-EV-5).** Natural regrowth on cleared land that is abandoned (C 0); departmental planting `plant_ha_year`
   (lever, 0 at the opening; teak and eucalyptus plantations are not natural cover and go to the recorded area only).
6. **Degradation (A-EV-6).** D moves toward `forestry_mining` real output / opening × `logging_k` (C), with recovery τ (C 10 years);
   published only (no hazard effect in the first cut).
7. **Kuttanad (A-EV-7).** In December to May, S = (inflow deficit)^b × (1 − barrage × `barrage_cut`) × (1 − spillway term), inflow deficit =
   the mean rain ratio of the last June-November in Travancore and Cochin over 1 (dry monsoons let the sea further in; C b 1.0); `barrage`
   is a 0/1 lever (0 at the opening; the real Thanneermukkom bund was built 1974 and in use from 1976, [W], a template, not a date);
   the Thottappally spillway (canon) is in the opening. Puncha factor k = 1 − `salt_loss` × (S − 1) + barrage × `barrage_crop_gain`
   (C, NEEDS-DATA; the real bund allowed a second crop, [W]); a hyacinth and brackish-fish index rises with the barrage (for FH09).
8. **Sand (A-EV-8).** Extraction t = `sand_t_per_lakh` × construction_utilities real output (C, solved to a stated opening, NEEDS-DATA:
   no extraction history before 2001 was found; today's demand about 3 crore t a year is a snippet); riverbed index = cumulative / `bed_ref`.
9. **Publish.** `environment.month` (cover by division, zone and tenure; recorded; cleared by cause; settlers; D; S and the puncha factor;
   sand; channels), `environment.hazard` ({division: landslide_mult, flood_mult}, exactly 1.0 at the opening) and `environment.year`
   (December: the wiki tables: forest share of land, causes of loss, settlers, reservoir area, salinity, sand).

### 3.3 What it feeds (each behind `environment.links.<name>.live_from`, 9999 until the user sets a year)
| Switch | Into | What |
|---|---|---|
| `landslide` | disasters | p = p_per_x × x × `landslide_mult_d`, mult = (F_hill,d,0 / F_hill,d)^κ (C κ 1.0, NEEDS-DATA R-X2-E); the three uniforms are still drawn, so the World stream is unchanged; read from `world.lag` (EV01) |
| `flood` | disasters | the flood severity's effective ratio × `flood_mult_d` = 1 + φ × (1 − F_d / F_d,0) (C φ 0.2) (EV02) |
| `kuttanad` | agriculture | the puncha season's output in Travancore and Cochin × (1 + kuttanad share × (k − 1)), share C 0.5 of the season (NEEDS-DATA: Kuttanad's share of puncha) (EV03) |
| `hydro_silt` | infra | storage availability × (1 − silt × cleared catchment share) (EV04, not first cut) |
| `timber` | econ_m | `forestry_mining` output × the timber index from cover and D (EV05, not first cut) |
| `fisheries` | fisheries | the brackish index into D39's FH09 (EV06, not first cut) |
| `land` | land (K1) | settlers as untitled holders; regularisation acts move them to owners (EV07, not first cut) |
| `politics` | politics | settler and evicted grievance by division (k = 0 at build) (EV08, not first cut) |
| `proposals` | the year's proposal | kinds `forest_encroachment` (settlers over a threshold: regularise, evict or tolerate, the user picks), `private_forest_vesting` (a vesting act, the real 1971 act as template), `reservoir_in_forest` (an I1 site whose submergence would clear more than `protect_km2` of hill forest: proceed, relocate or protect; the Silent Valley pattern, never named as fact), `kuttanad_barrage` (salinity over a threshold), `sand_regulation` (riverbed index over a level) (EV09) |
| `channels` | government `when` | `forest_share`, `forest_loss_km2_12m`, `settlers_12m`, `kuttanad_salinity`, `sand_t_12m` (EV10) |
| `infra_sites` | infra | a site flagged `protected` (by an act or a session) is not ordered (EV11, not first cut) |
| `health` | health | malaria receptivity × cover change in hill divisions (EV12, not first cut; the sign is not obvious, NEEDS-DATA) |

### 3.4 Solving the opening (January 1959)
Cover: the map-based series (44.4% of land in 1905, 27.7% in 1965, 0.27 points a year 1905-65; KAU land-use paper, snippet, **C**)
interpolated to 1959 gives about 29.4% of 38,863 km² (about 11,400 km²) for the real state's area (Travancore, Cochin, Malabar);
Canara's is `canara_km2` (NEEDS-DATA lever). Division and zone split by hill-taluk area (C). Recorded R from the official series' earliest
point (9,400 km², 1973 Resource Survey, [W]) held back to 1959 (C). The opening clearing rate is the 1905-65 mean (about 108 km² a year,
C); the model's plantation and colony parts at their January 1959 pace are subtracted and h0 is solved so encroachment fills the rest.
Every multiplier is 1 at the opening, so switching a link on changes nothing in its first month.

## 4. Decisions, laws and levers
`params/environment.yaml` (every leaf a lever `environment.<path>`, `tools/gen_levers.py environment`, `levers.overlay` each month, a
`policy/readers.yaml` line `overlay.environment`); table `params/environment/opening_1959.csv` (division × zone × tenure km²). Layout:

```
shadow_from: "1959-01"
links: {landslide, flood, kuttanad, hydro_silt, timber, fisheries, land, politics, proposals, channels, infra_sites, health: {live_from: 9999}}
opening: {cover_share_1959: 0.294, canara_km2: NEEDS-DATA-C, recorded_km2: 9400, clearing_km2_year: 108, private_share: {travancore, cochin, malabar, canara}}
from_forest: {tea: 0.9, coffee: 0.8, rubber: 0.3, colony: 0.9}
zone: {tea: {hill: 1.0}, coffee: {hill: 0.8}, rubber: {hill: 0.2}}
encroach: {h0: solve_opening, a_hunger: 1.0, enforcement: 0.3, ha_per_settler: 2.0,
           source_weight: {travancore: {travancore, malabar}, cochin: {travancore, malabar}, malabar: {travancore, malabar}, canara: {travancore, malabar}}}
reservoir: {km2_per_mw: 0.077, forest_share: 0.8}
regrowth: {natural_rate: 0.0, plant_ha_year: 0}
degradation: {logging_k: 1.0, recover_years: 10}
kuttanad: {b: 1.0, barrage: 0, barrage_cut: 0.8, salt_loss: 0.3, barrage_crop_gain: NEEDS-DATA-C, share_of_puncha: 0.5}
sand: {t_per_lakh: solve_opening, bed_ref: NEEDS-DATA-C}
hazard: {kappa_landslide: 1.0, phi_flood: 0.2}
proposals: {settlers_12m: 2000, protect_km2: 20, salinity: 1.3}
```
Acts (catalogue options to add, never canon until the user approves): a forest act (reservation, `enforcement`, de-reservation); a private
forests vesting act (moves `private` to `reserved` in R and raises enforcement there; the real 1971 act is the template, and P5 notes that
part of the 1970-80 loss is attributed to it); an encroachment regularisation act (settlers become owners in K1, enforcement falls); a
departmental planting programme (`plant_ha_year`); a Kuttanad barrage project (`barrage` from its opening month, a `build` with cost; the
1954 proposal queue listed "Kuttanad bunds", the builder checks the catalogue before adding a duplicate); a river sand act (cap on
extraction; the real 2001 act as template). **Ledger:** no new kinds; the barrage and planting are `build` and existing heads.

## 5. Opening (1 January 1959)
As 3.4. Pre-1959 clearing by the land sales and the High Range colonies (canon) is inside the opening cover and published as a memo
(acres sold, colony acres), not cleared again. Kuttanad S = 1 with the spillway in place. With every link off, approved years and 1959
reproduce exactly; with every link on, January 1959 is unchanged.

## 6. Calibration and backtest
Real mode (non-canon), from 1959, with the real shocks entered as logged shocks (the 1971 vesting act, Idukki's reservoir filling from
February 1973, the bund in 1974-76), never fitted:
- **Cover (map-based, C snippets):** 27.7% (1965), 17.1% (1973), 14.7% (1983); natural forest decline about 0.90% a year 1961-88 (Prasad
  et al. 1998, cited in the snippet). Error by point. **The recorded series is not mixed in** (P5 flag 1): 9,400 km² (1973), 10,815
  (1980), 11,279.6 (1981) [W], about 11,221 (2001) and 11,265 (2011) [W] are checked against R only.
- **Landslides:** 73 dead at Attappadi on 4 July 1961 (snippet) and the existing disasters calibration (A-DS-9) as order checks; the
  2018 floods (an interim 324 dead, [W]) only as a far shape check. With the link live, the frequency of fatal landslides in the hill
  taluks per decade is reported against the base engine.
- **Settlers:** Malabar's Christian population 31,191 (1931) to 442,510 (1971) ([W], a mirror) and the district censuses (NEEDS-DATA) as
  the shape of the hill migration.
- **Kuttanad:** no series (NEEDS-DATA: puncha area before and after the bund); Karimeen landings down 90% 1969-2013 after the bund
  (museum snippet) as the sign of FH09.
- Fitted: only h0 (solved, not fitted) and κ, φ through R-X2-E when sources exist; until then C with ranges in a sensitivity table.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| V0 | params, levers, readers line, engines.yaml, world_modes and schema rows (`environment.month`, `environment.hazard`, `environment.year`); the opening; plantation, colony, reservoir clearing; publish | 1958 replay exact; cover at 1959-01 equals the opening table; no clearing when every driver is flat except the solved encroachment |
| V1 | encroachment with enforcement; degradation; sand; links `landslide`, `flood` (disasters reads `world.lag`) | the World's draw count unchanged with the links live; halving cover in a hill division raises its landslide p by 2^κ |
| V2 | Kuttanad salinity and link `kuttanad`; `channels`, `proposals` | a dry monsoon raises S; `barrage` = 1 lowers S and raises the puncha factor; January 1959 agriculture unchanged with the link live |
| V3 | real-mode backtest; report with proposed live dates | |
**First cut = V0 to V2** (about 300 lines). Not in the first cut: `hydro_silt`, `timber`, `fisheries`, `land`, `politics`,
`infra_sites`, `health`; eviction draws; tribal land; coastal erosion.

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| EV-U1 | Engine | (a) a new `environment` engine, hazards and crops read it by multipliers; (b) fold forest into plantations and Kuttanad into agriculture | **(a)** |
| EV-U2 | Which forest | (a) natural canopy (map-based) as the state, the recorded legal area published beside it; (b) the recorded area only | **(a)**: hazards follow canopy; the two series diverge after 1970 (P5 flag 1) |
| EV-U3 | Encroachment | (a) driven by land hunger and prices with an enforcement lever, opening solved; (b) an exogenous path | **(a)** |
| EV-U4 | Hazard links | (a) multipliers on disasters' probability and severity, the draws unchanged; (b) a new landslide model | **(a)** |
| EV-U5 | A Kuttanad barrage | (a) a lever and a proposal kind the user dates; (b) the real 1974-76 dates | **(a)**: a project is canon |
| EV-U6 | Private forests, protected areas, Silent Valley-type disputes | (a) proposal kinds only; (b) dated in the engine | **(a)** |
| EV-U7 | Canara | (a) included with a NEEDS-DATA cover lever; (b) excluded | **(a)** |
| EV-U8 | Forest feedback on rainfall | (a) none: climate stays the real IMD record; (b) a local rain term | **(a)**: no sourced effect, and P5 finds no Western Ghats rain trend 1901-2010 (snippet) |
| EV-U9 | Live dates | proposed after V3 | **yes** |

## 9. As built
First cut V0-V2, 2026-11-19 (builder Claude in the main session, every recommended decision taken). Engine
`world/engines/environment.py` (phase physical, after climate, plantations and builds; off to 1958, shadow from 1959-01; deterministic),
parameters `params/environment.yaml` (levers `environment.*`, 79), tests `tests/test_environment.py` (7). Built in one module (not the
`kerala_sim/environment/` package of section 3, to keep it small): the opening cover (29.4% of the real state's land, split by division,
zone and tenure); plantation clearing from `plantations.area` increments; a colony lever; encroachment; reservoirs from I1's own storage
hydro; degradation from forestry output; Kuttanad salinity and the puncha factor with the barrage lever; sand from construction output;
`environment.hazard` multipliers. Links built: `landslide` and `flood` (disasters: the landslide p and the flood rain ratio; the draws are
unchanged, `damage.landslide_month` takes `mult`), `kuttanad` (agriculture's puncha tonnes in Travancore and Cochin), `channels`,
`proposals` (`forest_encroachment`, `kuttanad_barrage`, `sand_regulation`). Smoke 1959-1964: about 6.5 km2 cleared a month, forest share
29.4% to 28.1% (0.22 points a year, near the 1905-65 pace of 0.27), Travancore's landslide multiplier 1.04 by 1964.
**Deviations:** h0 is set from a lever share of the opening loss (`opening.encroach_share` 0.5, A-EV-3b), not solved against the
plantation pace; hunger = CPI x population over the opening (households' class shares not read); colonies are a lever, `builds.new_land`
is not read (A-EV-2b); the recorded area moves with reserved cover (no acts yet); Canara's land and cover are C. **Not built yet:**
`hydro_silt`, `timber`, `fisheries` (FH09), `land`, `politics`, `infra_sites`, `health`; eviction draws; tribal land; coastal erosion;
the real-mode backtest; the `reservoir_in_forest` proposal. Assumptions A-EV-* in `sim/ENGINES.md`.
