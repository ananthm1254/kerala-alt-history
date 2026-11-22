# Facades, shocks and reporters (worker B, 2026-11-22; V3-200 to V3-206)

Branch `exp/core-v3-b`, cut from `exp/core-v3` at 5a981d46. Every item is on by default (`<core>.on` 1), the off path is bit-identical to 5a981d46 (120 months, seed 1962, plain and with shocks; output, CPI, reserves, X, M, unemployment, population, investment, consumption, revenue, poverty, cover compared with `==`), has a test and a V3-2nn assumption. The user's rule (2026-11-22) is followed: a mechanism only where the result must come from state; a scenario choice is a dated lever with its reason.

| Item | Core / files | Lever | V3 | Effect on the economy |
|---|---|---|---|---|
| Society facades | `facades_core.py` (community, identity, society_v2 as libraries behind a World facade) | `facades.on` | V3-200 | none (the only reader is the government agent: its movement press term, org_* channels, identity pressure are live again, one month late); no change in a 5-year government run |
| World events 1962-66 | `worldev.py`, `india.py`, `world_boundary.py`, `news_v3.py`, `core_v3_world_events.yaml`; dated levers | `india.rupee`, `india.demand`, `india.import_share`, `politics.news.world`; dated `aid.scale`, `india.pol_stress`, `india.settle_share` | V3-201 | see below |
| Light disasters | `hazard_core.py` | `hazard.on`, `hazard.*` | V3-202 | plain 1962-66 within 0.5 percent of GDP; a 1961-size flood (pulse) costs 1 percent of capacity |
| Exchanges, negotiations | levers only | `india.*`, `fx.border_mult` | V3-203 | none built |
| Urban reporter | `urban_core.py` | `urban.on` | V3-204 | none; share 15.4 percent (1962), 16.5 (1971, census 16.24) |
| Sport reporter | `sport_core.py` | `sport.on` | V3-205 | none |
| Real health paths | dated `health.fp_index`, `health.campaign` | (levers exist) | V3-206 | CBR, CDR, IMR move; see HEALTH-EDUCATION.md section 7 |

## Effects on 1962-66 against the old run (default, seed 1962, December values)
| Run (old / with events and hazards) | 1963 | 1965 | 1966 |
|---|---|---|---|
| Nominal GDP (lakh a month) | 7,753 / 7,744 | 9,315 / 9,224 (-1.0 percent) | 11,355 / 10,898 (-4.0 percent) |
| CPI | 444.8 / 444.7 | 540.6 / 534.3 (-1.2 percent) | 640.7 / 614.7 (-4.1 percent) |
| Reserves (lakh) | 4,635 / 4,614 | 5,166 / 4,572 (aid cut, pol_stress) | 3,553 / 2,493 |
| X, M | same | same | X 1,361 / 968; M 2,081 / 1,406 (rupee 0.6347, peg held) |
No seats move (politics is off in the default build; the news entries reach politics when it runs). Following India's devaluation (`fx.border_mult` 1.575 from 1966-06) reverses it: X 2,163, reserves 6,595, GDP +10 percent, CPI +3 percent against the old run. The peg is the user's choice and the default holds it.

## World events (V3-201): dates and certainty
- China war 20 Oct to 21 Nov 1962 (`sim/data/world/event.csv`), 6 June 1966 devaluation Rs 4.76 to 7.50 (`research/real-1955-1975-kerala-india.md` section 4): in the repo.
- Nehru's death 27 May 1964 and the India-Pakistan war 5 Aug to 23 Sep 1965: **from memory, not in the repo's sources**: confirm.
- The 1965-66 monsoon failure and India's food shortage are already carried (`india.h`, `india.p_rel`, `india.q_bar`, rationing and allotment levers, V3-50); added India inflation was tried and dropped (it double-counted the old CPI path).
- Every size (0.98, 0.96, 0.8, 1.15, 0.9, 0.05, 0.10 and the news sizes) is a GUESS in the assumption.

## Disasters (V3-202): what was resolved
Landslide rate (0.3 a year in the base against 1.5-2.5 in the calibration): 0.8 a year for the 1960s, a dated lever to raise after 1975. Cyclone strike rate: 0.15 a year in place of 0.05. The flattened flow matrix is not used: relief is the two existing flows (`transfers`, `G_purch`) so the ledger and its checks hold. Only the deviation from the baseline is applied (no double count with depreciation and the budget).

## Held
Deaths from disasters into the cohort demography; insurance; coastal erosion; the monsoon copula and certainty-equivalent multiplier; the Nash bargaining module (levers only); payroll posts by community in society_v2; protest events from identity and community into politics news; the football league and championship link in sport; Neon round 4 migration, land, housing, census-town tests and the agglomeration productivity term (the urban reporter only reports).
