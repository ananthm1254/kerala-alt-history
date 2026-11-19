# D41. Health links, small links, sport (D25 packets K7, K8, K9)

*Status: **proposed 2026-11-19**, phase 5 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase5-fisheries-environment-health-sport.md`
(P5, sections K7-K9, with tags); its "(snippet)" figures are graded **C** here. NEEDS-DATA marks a parameter with no source. Assumption
ids **A-HL-n** (K7), **A-SL-n** (K8), **A-SG-n** (K9), all unused. Interaction rows **HL01-HL06**, **SL01-SL04**, **SG01-SG06**. Every
piece is an addition to an existing engine behind a dated switch, except K9's `sport_talent`, a small new engine.*

**The opening rule for every link here (A-HL-0).** A link's reference values (x_open) are captured in the month **before** the link's
`live_from` and saved with the engine's state, so each term is exactly 1 (or 0) in its first live month whatever year the user picks.
Reads of a shadow engine's output go through `world.lag` (the A-LK-0 pattern), never `world.get` (which raises ShadowLeak).

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `health` | malaria stock, cholera and smallpox foci, the mortality factor `health.mort_mult` = malaria × other causes × epidemic excess; other causes = (1 − development's CDR cut / 17.8) × (beds per 1,000 / opening)^−0.15 (A-HE-3); sanitation enters cholera's beta only; I1's water and latrine index replaces the programme's sanitation while `infra.links.health_water` is live | poverty, staff, research and sanitation do not touch the other causes |
| `agriculture` | `agriculture.mort_mult` = 1 + excess × the statewide food shortfall (A06) | supply only: who cannot buy food is not seen |
| `households` | `households.month.deprived_by_division_pct`, `households.deprivation` (above its baseline, division × community × class) | read by politics only |
| `payroll` | cadres `hospital_staff` (posts per bed) and `dispensary_staff` (8 a dispensary); filled moves toward posts; `payroll.year` (posts, filled, pay_index, da_pct); registered doctors 808 (1958) to 1,451 (1962) (B, in its comment) | no doctors or nurses as such |
| `research` (D24) | `research.year.lnZ` by field, including `public_admin_edu_health` | nothing reads the health field |
| `capacity_state` | department stocks normalised to 1.0 at 1952 (NEEDS-DATA R-C-CAP); target from the real budget head^0.8; **real pay = 1 / CPI** (A-SC4) | **bug (SL-B1):** payroll's DA and pay revisions since 1959 never reach it, so real pay falls with every price rise, corruption drifts up and every domain's index drifts down with no cause in the model |
| `foreign` | leverage = dependence × (1 − relation/2); dependence a constant per country since 1952 (A-FO3) | trade and emigrants do not move it (N02 partial) |
| `worldmarkets` (D17 W2, shadow) | the world price delta by good (pepper, cardamom, cashew, coir, tea, copra) from Kerala's shipments against the twin and Kerala's world share (`kerala_export_shares.csv`) | nothing reads it; `drivers.month.prices` stay the real series |
| `sport` | the Kerala Football League (8 clubs, Elo drifts with results) and the inter-division championship (fixed Elo 1560/1550/1530/1450, A-SP3); **the rotation table ends at 1952**, so from 1953 the same semi-final pairs and the Thrissur venue repeat every year (SG-B1, minor) | no talent, no other sport; international Games are one-off period scripts (`periods/games_1954.py`, `games_1956.py`, medal odds 1 in 100 an entrant, A-SPG9) |
| `actors` | registry deaths: real dates for real people, else a Gompertz table (a 0.0006, b 0.085 from 30, cap 0.5) with one draw a person a month | the life table never changes with health or period |
| canon | Kerala Olympic Committee (IOC, April 1953), Commonwealth Games Federation (June 1953), Asian Games Federation (founder); Melbourne 1956: an athletics bronze (event and athlete open); AFC application pending (1958); Trivandrum Medical College (opened 1954), Calicut Medical College under way | no sports body, budget or cricket in canon |

## 2. Scope
K7: poverty, staffing, sanitation and research into the other-causes mortality; an infant mortality indicator. K8: payroll into
capacity_state; trade and emigrants into foreign's dependence; the world price delta into the prices Kerala's growers see. K9: a talent
pool by sport and division; the international Games inside the World; the inter-division championship from talent; health into the
actors' life table. Out: doctors and nurses as their own cadres with a medical-college supply (later, HL-U2); cricket competitions
(canon question SG-U3); culture beyond sport (X4 religion, X5 media).

## 3A. K7 health links (in `health`, about 60 lines; params `params/health_links.yaml`, levers `health_links.*`)
`params/health.yaml` is not used for these: `policy/params/health.yaml` already holds the canon programme levers (`health.spray_coverage.*`)
and `tools/gen_levers.py health` would overwrite them (SL-B3). Each month, after today's other-causes term `o_d`:
1. **Poverty (HL01, A-HL-1).** `o_d ×= 1 + k_pov × (dep_d − dep_d,open) / 100`, dep = `households.month.deprived_by_division_pct`
   (lagged one month: health runs before households), applied by age band with `band_w` (children 1.5, adults 1.0, old 1.2, C). k_pov C
   0.5 (a 10-point rise in the deprived share raises other-causes mortality 5%; NEEDS-DATA, researcher brief R-K7-E). Distinct from A06,
   which sees the statewide supply shortfall, not access.
2. **Staffing (HL02, A-HL-2).** beds_eff = beds × (s / s_open)^θ, s = filled / posts of `hospital_staff` + `dispensary_staff` in
   `payroll.year`; θ C 1.0. A pay freeze or a hiring stop now costs lives through vacancies.
3. **Sanitation (HL03, A-HL-3).** `o_d ×= 1 − k_san × (san_d − san_d,open)`, san the same index cholera uses (I1's when its link is live,
   else the programme lever); k_san C 0.3 (diarrhoeal deaths beyond cholera; NEEDS-DATA).
4. **Medical research (HL04, A-HL-4).** `o_d ×= exp(−k_res × lnZ_health)`, lnZ from `research.year` (field `public_admin_edu_health`,
   0 at base research by D24's construction); k_res C 0.5.
5. **Vitals (HL05).** demography gains an indicator `demog_imr` (age-0 deaths / births × 1,000) and `demog_cdr` (already published as
   `demog_cdr_ann`), written from 1959-01 only, so approved years' indicator files are unchanged.
6. **Channels (HL06):** `imr`, `cdr`, `deprived_mort_term`, `staffing_ratio` for the catalogue's `when`.
Switches `health_links.links.{poverty, staffing, sanitation, research, channels}.live_from` = 9999.

## 3B. K8 small links (each on its engine, about 30-40 lines; params in `params/links.yaml` under `k8`, levers `links.k8.*`)
1. **Payroll into capacity_state (SL01, A-SL-1).** Department d's stock = stock_d,open × Σ filled of its cadres / the same at the opening,
   with the map `k8.cadres.<department>` as explicit leaves (administration: administration, police; revenue: administration; education:
   teachers_govt, teachers_aided; health: hospital_staff, dispensary_staff; works: engineering; food: development_staff; all C). Real pay
   = pay_d,open × (pay_index × (1 + da_pct/100) / CPI) / the same at the opening, **which fixes SL-B1** once live. The budget-head target
   and recruitment steps are skipped for a department while the link is live (payroll owns headcount: one owner per number).
2. **Trade and emigrants into foreign (SL02, A-SL-2).** dependence_c = dep_c,0 × (1 + w_t × (x_c / x_c,open − 1) + w_m × (m_c / m_c,open
   − 1)), floored at 0.01: x_c = country c's share of Kerala's exports (econ_m's four-partner split until T1's partner split is built;
   map `k8.trade_map.<country>` explicit leaves), m_c = K2's emigrant stock in c (`abroad.month`, map `k8.mig_map.<country>`: india,
   ceylon, burma, britain from uk, usa from north_america; malaya_singapore, gulf and other have no foreign-engine country and are named
   as gaps, SL-U3). w_t 0.5, w_m 0.3 (C). Emigrants raise dependence (remittances at stake and nationals to protect; N02).
3. **World price delta into growers' prices (SL03, A-SL-3).** drivers keeps `prices_real` and, while live, publishes
   `prices[p] = real × (1 + delta_g)` for the goods in `k8.price_goods` (`{pepper: pepper, tea: tea, cardamom: cardamom, copra: coconut oil}`
   explicit leaves; the drivers key the builder confirms) with delta from lagged `worldmarkets.month.price_delta`, only where
   `kerala_export_shares.csv` marks the decade `over_line`. One place, so commodities, plantations, econ_m, exchanges and finance all see the
   same price. **Rubber is excluded** (India 1.2-3.6% of world output 1955-74 [P], a price-taker); cashew and coir have no drivers price
   series yet (commodities already skips coir), so their delta is published as a gap until a series exists.
4. **Channels (SL04):** `capacity_state_index_mean`, `dependence_india`, `world_price_delta_pepper`.
Switches `links.k8.{capacity_payroll, foreign_dependence, world_price, channels}.live_from` = 9999.

## 3C. K9 sport (new engine `sport_talent`, about 200 lines; `sport` and `actors` get small reads)
Key `sport_talent`, phase `social`, after demography, education, households; monthly (talent each January, Games in their months). Off to
1958, shadow from 1959-01. **All draws** on its own hashed generator (`sport_talent:{label}:{salt}`); `sport` keeps its stream.
- **State (A-SG-1):** talent T by sport {athletics, football, hockey, swimming} × division; programme stock (coaches, hostels: a lever
  path); national ratings by sport; the Games calendar from `sim/calendar/real/{olympics_summer, asian_games, commonwealth_games}.csv`
  (real dates, already in the repo).
- **Talent (January, A-SG-2):** T_s,d = youth 15-29 (demography) × participation_s (C) × school_s (enrolment ratio, education)^a ×
  (income per head / open)^b × health (1 / mean child mort_mult)^c × (1 + programme / open)^g; a, b, c, g C. Rating_s = R_s,open +
  β_s × ln(Σ_d T_s,d / open), β C 40 Elo points a log unit.
- **Games (A-SG-3):** for each Games whose dates fall in the month and in which Kerala takes part (`entry.<games>` 1 by default, as the
  memberships are canon; a session may set 0), entrants per sport (lever) draw results: P(medal) = logistic((Rating_s − W_s,t) / 100), W
  the world medal level rising `w_drift` a year (C); R_s,open solved so 1959's P equals A-SPG9 (1 in 100 an athletics entrant; hockey from
  `games_1956.py`'s Elo, Kerala 1430). Medals, finals and the team list become events; named athletes are proposals (the user's).
- **Links (`sport_talent.links.<name>.live_from` = 9999):** `championship` (SG01): sport's inter-division Elo = A-SP3's values + β ×
  ln(T_football,d / open), so the four divisions drift with their youth, schools and income; `games` (SG02): the engine's Games results
  are written as events (until live they are records only and the year cycle may still use a period script); `actors_life` (SG03):
  actors' Gompertz q × (health mort_mult at the person's age band and division, statewide mean if none) / the same at the opening, the
  uniform still drawn (stream unchanged); `budget` (SG04): the programme's cost (`programme.cost_lakh_per_unit`, C) as a head; `channels`
  (SG05); `proposals` (SG06): `sports_body` (a sports council or a national sports school: the real Kerala State Sports Council of 1954
  and G. V. Raja Sports School of 1974 [W] as templates), `afc_entry` follow-ups, `cricket` (SG-U3).

## 4. Levers (each file's every leaf a lever; maps as explicit leaves)
```
# params/health_links.yaml
links: {poverty, staffing, sanitation, research, channels: {live_from: 9999}}
poverty: {k_pov: 0.5, band_w: {child: 1.5, adult: 1.0, old: 1.2}}
staffing: {theta: 1.0}
sanitation: {k_san: 0.3}
research: {k_res: 0.5, field: public_admin_edu_health}
# params/links.yaml, new block
k8: {capacity_payroll: {live_from: 9999}, foreign_dependence: {live_from: 9999}, world_price: {live_from: 9999}, channels: {live_from: 9999},
     cadres: {administration: [administration, police], revenue: [administration], education: [teachers_govt, teachers_aided],
              health: [hospital_staff, dispensary_staff], works: [engineering], food: [development_staff]},
     w_trade: 0.5, w_mig: 0.3, dep_floor: 0.01, trade_map: {<country>: <partner>}, mig_map: {<country>: <destination>},
     price_goods: {pepper: pepper, tea: tea, cardamom: cardamom, copra: coconut_oil}}
# params/sport_talent.yaml
shadow_from: "1959-01"
links: {championship, games, actors_life, budget, channels, proposals: {live_from: 9999}}
talent: {participation: {athletics, football, hockey, swimming}, a_school: 0.5, b_income: 0.3, c_health: 0.5, g_programme: 0.3, beta_elo: 40}
games: {entry: {olympics_summer: 1, asian_games: 1, commonwealth_games: 1}, entrants: {athletics: 4, hockey: 1, swimming: 2},
        w_drift: 5, p_medal_open: {athletics: 0.01, swimming: 0.01}, hockey_elo_open: 1430}
programme: {units: 0, cost_lakh_per_unit: 1.0}
```
All C (ranges in the YAML comments). Acts (catalogue options, never canon until approved): a health staffing act (posts per bed), a
sports council act (`programme.units`), a sports school (a `build`); none dated.

## 5. Opening
By A-HL-0 every term is 1 at its first live month. `sport_talent` at 1959-01: ratings solved to A-SPG9 and `games_1956.py`'s Elo; the
championship term 0. With every switch at 9999, approved years and 1959 replay exactly (the K7 indicator additions start at 1959-01).

## 6. Calibration and backtest
- **K7 (real mode):** Kerala IMR about 40 (1971-76 average, snippet) and about 25 (1991-96, snippet; **flag:** 1991 is 17, 25 or 42 across
  sources, P5 flag 4, so no single 1991 target); 2011-2020 RBI series 12 to 6 (snippet of [S]); CDR 7.47 (2018, [W]). Doctors about
  1,200 (1960) and 36,000 (2010) and health facilities 369 to 1,356 (1960-2004) (snippets of Kutty 2000) check HL02's staffing path;
  tap water 17.7/20.4/29.3% and wells 76.2/71.9/62.0% (1991/2001/2011 census via snippet) check I1's safe-water path. Only k_pov is fitted
  (to the 1971-76 IMR level given the real poverty path), the others C with a sensitivity table; the alternate's demography must also
  carry the IMR fall without K7 (the decade e0 path), so K7 is judged on the gap it explains, not the level.
- **K8:** SL01 replays capacity_state's 1952-58 path when payroll is flat (unit test); SL03's real-mode check: India's pepper share
  (about 25% of world output and 20% of exports in the 1960s, snippet; 56% to 23% 1951-91 in another source: **inconsistent bases**, P5
  flag 5) is already inside `kerala_export_shares.csv`; no new target.
- **K9:** no comparable real series (real Kerala was an Indian state: Santosh Trophy titles 1973-74, 1991-92, 1992-93, ...; P. T. Usha's
  fourth place in the 1984 400 m hurdles in 55.42 s [W/P]); these are shape checks of how long a talent programme takes to produce a
  finalist, never targets. The medal rate per decade is reported against Sri Lanka and India from the repo's world data where present
  (NEEDS-DATA otherwise).

## 7. Build phases
| Phase | What | Tests |
|---|---|---|
| H0 | `health_links.yaml`, levers, HL01-HL04, the opening capture, HL05 indicators from 1959 | 1958 replay exact; each switch on at 1960-01 leaves 1960-01 mort_mult equal to 1e-12; a staffing cut raises it next month |
| S0 | K8 SL01-SL03 and the drivers `prices_real` key | capacity_state with SL01 live and a constant real pay keeps its index; SL03 off leaves drivers byte-identical; rubber never moves |
| G0 | `sport_talent` engine, rows, levers, calendar read, talent, ratings, Games draws on its own generator | sport's and actors' draw counts unchanged; 1959 medal probability = A-SPG9 |
| G1 | links `championship`, `actors_life`, `games`, `channels`, `proposals` | each link on changes nothing in its first month |
| R | reports with proposed live dates | |
**First cut = H0, S0, G0, G1 without `budget`.** Not built: doctors and nurses cadres, `budget`, cricket, culture.

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| HL-U1 | Where K7 lives | (a) inside `health`, params in a new `health_links.yaml`; (b) a new engine | **(a)** |
| HL-U2 | Doctors and nurses | (a) staffing ratio of today's cadres now, carve `doctors` and `nurses` with a medical-college supply later; (b) carve now | **(a)**: the cadre split has no 1959 data (NEEDS-DATA) |
| HL-U3 | Poverty in mortality | (a) by division from households' deprived share, k C until R-K7-E; (b) wait for research | **(a)** |
| SL-U1 | Payroll and capacity_state | (a) payroll owns the headcount and pay (fixes SL-B1); (b) keep the budget-head model | **(a)** |
| SL-U2 | World price delta | (a) in `drivers` for every reader, rubber excluded, `prices_real` kept; (b) only in commodities and plantations | **(a)**: one price per good, or econ's export values and growers disagree |
| SL-U3 | Gulf and other emigrant destinations with no foreign-engine country | (a) a gap now, countries added when X-foreign is next touched; (b) add countries now | **(a)** |
| SG-U1 | Engine | (a) new `sport_talent`, football untouched except the championship Elo; (b) rebuild `sport` | **(a)** |
| SG-U2 | International Games | (a) inside the World from 1959 by default entry (memberships are canon), athletes named by the user; (b) period scripts each time | **(a)** |
| SG-U3 | Cricket | Kingdom cricket has no canon: (a) none until the user decides (ICC membership, or a Ranji-type arrangement with India: canon); (b) model it now | **(a)** |
| SG-U4 | Championship rotation | (a) extend the rotation table each year by the A-SP4 rule (SG-B1); (b) leave the fallback | **(a)**, at the next sport touch; approved years keep their record |
| X-U1 | `tests/test_d22_g0.py` halts at 1959-06: `trade.india_import_rules_1957` needs build B-import-rules, assigned to T1's unbuilt `border` link | (a) build T1's `border` first cut with enforcement 1 for barred goods (canon's "no re-export boom", today's behaviour) and mark the build done; (b) a test-only fixture marking it done | **(a)**: it is a few lines in `trade` and closes the halt for every run |
| K-U1 | Live dates | proposed after the reports | **yes** |

**Bugs and faults found (for the builder's note in `sim/ENGINES.md`):** SL-B1 (capacity_state real pay = 1/CPI, ignores payroll's DA
and revisions; fixed by SL01 when live; until then the drift stands in the approved path and is reported, not changed); SL-B2
(capacity_state stocks normalised to 1952, NEEDS-DATA R-C-CAP, unchanged); SL-B3 (`gen_levers.py health` would overwrite the canon
programme levers in `policy/params/health.yaml`; never run it on `health`); SG-B1 (sport rotation table ends 1952).

## 9. As built
First cut, 2026-11-19 (builder Claude in the main session, every recommended decision taken).
- **K7 (H0 without HL05):** module `world/engines/health_links.py`, parameters `params/health_links.yaml` (levers `health_links.*`, 13; the
  canon `policy/params/health.yaml` untouched). Health multiplies a (division x band) factor into `health.mort_mult` from 1959-01; each
  term is 1 in its switch's first live month (the openings are saved in health.json as `k7_open`); health.month carries `k7` while a
  switch is live. Tests `tests/test_health_links.py`. **Finding:** with every K7 switch live from 1959 the mean mortality factor swings
  0.93 to 0.976 each June (the poverty term follows households' seasonal deprivation): check in a one-link pilot before a live date.
  **Not built:** HL05 (demography's IMR indicator), the `channels` records beyond health.month.
- **K8 (SL01, SL03):** block `k8` in `params/links.yaml` (levers `links.k8.*`). SL01 in `capacity_state` (stock from payroll's filled
  posts, real pay from pay_index x DA / CPI; fixes SL-B1 once live; the opening saved as `k8_open`); SL03 in `drivers_m` (prices x (1 +
  worldmarkets' lagged delta) for pepper, tea and copra (coconut oil) where the decade is over the line; `prices_real` kept; rubber never).
  Tests `tests/test_k8_links.py`. Smoke 1959-1962 with both live: the capacity index stays near 1.21-1.25 instead of drifting to 1.33.
  **Not built:** SL02 (trade and emigrants into foreign dependence), SL04 channels; cardamom, cashew and coir have no drivers price series.
- **K9 (G0 plus `championship`):** engine `world/engines/sport_talent.py` (phase social; off to 1958, shadow from 1959-01; own hashed
  generator), parameters `params/sport_talent.yaml` (levers `sport_talent.*`, 45), tests `tests/test_sport_talent.py`. Talent by sport and
  division from youth (a lever share of population, A-SG-2b), literacy, real income, health and a programme lever; ratings; the Games from
  `calendar/real` (Olympics, Asian, Commonwealth) with medal draws as records; `sport` adds the divisions' Elo drift while `championship`
  is live. Smoke 1959-1962: talent +8% by 1962 (income and literacy); one shadow medal at Rome 1960 (a record only, never canon).
  **Not built:** `games` as events, `actors_life`, `budget`, cricket, named athletes (proposals), SG-B1's rotation table.
Assumptions A-HL-*, A-SL-*, A-SG-* in `sim/ENGINES.md`.
