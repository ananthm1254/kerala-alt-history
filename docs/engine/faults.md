# Open engine faults, bugs and policy decisions (Core v3, 2026-11-23)

One list for everything known to be wrong, missing or waiting for the user. Each item is classed:
- **bug**: the code does not do what its design says;
- **engine fault**: the design is missing a mechanism or misses the data;
- **policy decision**: the engine works, and the number is a choice for the user (the lever is named);
- **doc mismatch**: a docstring or note disagrees with the code (fix the text).

Sources: `collab/core-v3/V3-1962-PLAN.md` (sections 2 and 4), `GROWTH-LEVERS-1962-71.md`, `AUDIT-TRIAGE.md`, `ASSUMPTIONS.md`,
`QUIRKS.md`, and the core pages in `docs/engine/cores/`. When an item is fixed, mark it here with the commit and V3 number.

## 1. Growth and labour (build before 1962 step 4; plan section 4)
The 1963-71 default path grows 2.40% a year (0.95% a head) and unemployment falls from 9.5% to 5.6%. Real Kerala grew about 3.3% a year in
1960-70 with unemployment high and rising. Single growth levers (an export zone, revenue buoyancy, bank refinance) leave growth unchanged.
The scenario tables are in `GROWTH-LEVERS-1962-71.md`.

| Id | Class | Fault | Where | What fixes it |
|---|---|---|---|---|
| G1 | engine fault | FDI's completed capital updates only the foreign ownership share and adds no sector capacity: an export zone raises FDI about 7x with identical GDP | `fdi_core.after`, `production` | completed capital into capacity with a sector ICOR (Prompt E, E2 item 1) |
| G2 | engine fault | Bank lending is working capital only (`Ld = wc_share x output`), so credit supply never binds and refinance or directed credit changes nothing; absorbs A6 | `finance._credit`, `households` investment | term lending that funds investment; `bank.directed.<sector>` levers (E2 item 2) |
| G3 | engine fault | The Plan's size does not follow revenue; absorbs A5 (tax buoyancy) | `fiscal.plan` | a lever for the Plan's revenue link; check each tax base's buoyancy |
| G4 | engine fault | Plan capital does not build sector capacity | `fiscal`, `works`, `production` | the capacity block (with G1) |
| G5 | engine fault | Devaluation's price pass-through is not checked against Ceylon 1967 and India 1966 (C12) | `rer`, `market_trade` | calibrate pass-through |
| G6 | engine fault | Unemployment falls too far: under 2% on fast paths, 0.5% by 1971 with the East-Asia recalibration. The labour force has fixed participation by cell; `labour.informal_absorb` 0.3; the Lewis turning point `lewis.u_ltp` 0.05 | `households`, `labour_core` | ground the labour force, elasticities and the wage rule in Prompt E1 data; perhaps a separate educated-unemployed pool |
| G7 | engine fault (test gap) | No test checks that a growth lever moves growth, so dead channels passed every build | `sim/tests` | a lever-response test per growth lever and a 1962-71 unemployment band |
| cap | engine fault | Root cause of G1 and G4: `prod.cap_pull` 1.0 makes supply-led capacity (sectors 0-5) follow the older kernel's path, and `capacity.accelerator` 0.03 makes demand-led capacity (6-10) follow output, so no investment builds capacity | `market_trade` capacity step, `prod_core` | replace both with a capital stock and vintages (E2 item 1), neutral at the cutover |

The design (Neon E2) and data (Hydrogen E1) answers to `collab/core-v3/gemini/PROMPT-E-GROWTH-LABOUR.md` are waiting in the two Gemini
chats; extract them to `gemini/raw/hydrogen-e1.txt` and `gemini/raw/neon-e2.txt`.

## 2. Before 1962 (plan section 3)
| Item | Class | State |
|---|---|---|
| V3-265 rice cycle at a December cut | engine fault | work in progress (19e28b13): `foodp.cycle.on` seasonal stock norm, off path bit-identical, closure not yet within 2% |
| A3 rice economic cost jump (C18) | check | fold into the rice-cycle fix |
| A7 Food Security Corporation (canon: from 1 April 1962) | engine fault | not built: the ration on the Corporation's own balance sheet, losses carried by borrowing, a halt at the debt ceiling, the 3-month subsidy sunset |
| A2 local-body finance | engine fault | not built (`localbody_core.py`) |
| A4 Senate renewal; C21 two thirds for constitutional bills; C15 reserved seats' lapse; C20 vacant portfolios, by-elections, January rolls | engine fault | not built (`legislature_core`, `elections_v3`) |
| A9 links: land results into household class and politics (`land.feed.on`) | engine fault | not built |
| A1 goods table in the ration | engine fault | not built |
| A5, A6, C6, C7, C12, C13, C18, C22 | checks | not done (A5 and A6 go into G3 and G2) |
| Year-annual outputs (urban share, chained real growth, Gini, rice tonnes, teachers, beds, roads, remittances, current account) | engine fault | not built into `months.json` and `indicators.csv` |
| Skills' command lines | docs | still name the World engine; use `docs/year-cycle/running-a-year.md` |
| Full v3 test suite | check | not run since the year adapter (V3-264) |

## 3. Smaller engine faults and bugs found
| Class | Item | Source |
|---|---|---|
| engine fault | the distress-sale trigger never fires in v3; cell income follows the cutover shares after class moves (capped by the 5% move limit) | AUDIT-TRIAGE |
| engine fault | `urban.mu` gives only about 1,600 net moves a year (V3-214 calibration, to tune) | AUDIT-TRIAGE |
| engine fault | the export fund's cutover release is double counted (about Rs 4 lakh a month) until the fund runs dry in 1962 | AUDIT-TRIAGE |
| engine fault | nominal wage drift has no anchor | GROWTH-CHECK-NEON, `rer.md` |
| engine fault | Act switch and build effects of some kinds are held: treaty effects (K7), the Senate election, ordinances | `legislature_core.md` |
| engine fault | `justice.cap_link` and `env.cap_link` are 0 and held (V3-263): crime and environment do not yet reduce capacity | `justice_core.md`, `environment_core.md` |
| bug (candidate) | abkari: `licensed_dry` output is None for normal values; constants 0.6, 0.5 and 0.35 in the illicit-volume formula are not levers | `abkari_core.py` lines 65-66, 110 |
| bug (candidate) | environment: the bund's cost in lakh is added to a share-of-GDP term (units to check) | `environment_core.py` `pay` |
| bug | `finance._credit` reassigns `s.sc["lending_rate"]` to itself (harmless no-op) | `finance.md` |
| bug (oddity) | `year.cmd_kickoff` collects seats with `or True` (every year, not only election years) | `year.py` |
| doc mismatch | politics_core docstring says shares clip 0.05-0.95; the code clips to 0.02-0.98 | `politics_core.py` line 117 |
| doc mismatch | groups_core docstring says Gulf households are dormant before 1973, but `_wealth_voters` has no year gate (groups is off by default) | `groups_core.py` |
| doc mismatch | culture.on is 1 in core_v3.yaml; ASSUMPTIONS V3-71 says the default is 0 | V3-71, V3-77 |
| doc mismatch | hazard_core docstring and COVERAGE say hazard deaths do not reach demography; V3-245 applies them | `hazard_core.py`, COVERAGE |
| doc mismatch | HEALTH-EDUCATION.md says health and education default to 0; both are 1 since 2026-11-22 | HEALTH-EDUCATION.md |
| doc mismatch | government_core docstring still lists community pressure as held; V3-200 supplies it | `government_core.py` |
| doc mismatch | hartals docstring says 2.4 strike days a year; the lever is 2.5 | `hartals_core.py` |
| doc mismatch | worldev docstring says 1962-66; `health.fp_index` has dated changes to 1973 | `worldev.py` |
| bug (candidate) | infra: each opened work's `power_mw` is added (Neriamangalam 45 MW, `projects.yaml`) although works.py says the hydro addition is held; infra gets Plan additions only through `m["gate_compl_j"]`, which the gate writes only with `gate.on` 1; infra condition never recovers | `infra_core.py` lines 99-103, `infra_core.md` |
| bug (candidate) | works: with `works.on` 0 `_tfp` and `_exporters` still run (the docstring says off does nothing) | `works.md` |
| bug (candidate) | diffusion `bank_rate0` and statecap `ration_price0` fall back to the current lever if missing from `state.cal`; diffusion's `pin_prev` is never written | `diffusion_core.md`, `statecap_core.md` |
| bug (minor) | payroll: dead assignment of `room` (line 85, overwritten at 89) | `payroll_core.py` |
| engine fault | news: a side write to the politics kernel's `endorse_leanings` from the legacy `politics_covert.yaml` | `news_v3.py` line 142 |
| doc mismatch | world prices: the docstring says pepper volume = spice index x quota, the code uses the offered volume; `wp.eps_s` rubber is 0.0 while its note cites 0.45 | `world_prices_core.md` |
| doc mismatch | urban_core docstring says the write-back is held (on since V3-248) | `urban_core.md` |
| doc mismatch | groups: the literacy term also multiplies by `lit_scale`; V3-57 says 17 levers, the core reads 16. culture: the film rate divides by the 1961 domestic share, not a film cost | `groups_core.md`, `culture_core.md` |
| doc mismatch | land: `land.k_saving` is 2.0 in the yaml, the V3-47 note cites the legacy 0.5 | `land_society_core.md` |
| portability | `steer_v3.STEER_DIR` is a hard-coded path to the main checkout; `steer_v3.BUDGETS` is hard-coded for 1961 | `steer_v3.py` |

## 4. Policy decisions waiting for the user
| Decision | Lever | Default now |
|---|---|---|
| The state-capacity gate (Act effects scaled by capacity and leakage) | `statecap.gate.on` | 0 |
| Interest groups as voter blocs | `groups.on` | 0 |
| The estates' sale price rule, date and buyer | `own.sale`, `own.price_mult` | decided at a halt |
| Bank branch growth; the gold calibration | `bank.branch_growth`, `bank.port.gold_calib` | guesses |
| Export fund: share of the windfall duty to the fund | `export.slide.reserve_share` | 0.3 (guess) |
| Export promotion budget | `export.promo.annual_lakh` | 3.17 (holds the 1961 stock) |
| Smooth reserve-cover band | `rbk.cover_band`, `fx.cover.smooth.on` | 0.5 (guess), on |
| Hazard deaths scale; named floods | `hazard.deaths.scale`, `hazard.pulse` | record rates |
| An open Act's build effects | `leg.build.guard` | 0 (logged only) |
| The growth kernel's rice rule | `prod.trend_ex_rice` | 1 (V3-59: the user decides) |
| Halt limits | `year.halt.hazard_deaths`, `year.halt.fail_lakh`, `year.halt.campaign_lead` | 300, 100, 2 (guesses) |
| The Food Security Corporation's borrowing source | (A7, not built) | market or RBK |
| Backup of the approved pickles (the only copy, not in git) | none | none |
