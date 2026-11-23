# Urban core (BRIEF section 11, Neon round 4; V3-207 to V3-226)

Design note and "Built" record. Code: `sim/kerala_sim/core_v3/urban_core.py` (U1), `urban_ext.py` (U2 to U4 plugins), `urban_data.py` (taluk table and geography);
data `sim/data/manual/urban_taluk.csv` (built by `tools/build_urban_taluk.py`; every estimate carries a source flag); levers `urban.*` in `sim/policy/params/core_v3.yaml`;
tests `sim/tests/test_core_v3_urban.py`; assumptions V3-207 to V3-226 in ASSUMPTIONS.md.

## 1. Rules followed
- Stocks are keyed on the 80 taluk slots (rows 0 to 75 are the 1961 taluks, 76 to 79 empty); a division is only `slot_division(year)`, used for reporting.
- `urban.on` 1 by default; `urban.on` 0 computes nothing; `urban.core` 0 is the old V3-204 reporter (publishes, applies nothing). Both are bit-identical to commit 509c8cf8.
- No 76 production functions: agglomeration enters the statewide sector TFP only as the employment-weighted mean of A_i,s over its cutover value, through `h["urban_tfp"]`.
- The cohort array is not edited: inter-taluk moves are a published zero-sum overlay (`net_migration`) until the migration core exists (deferred by the user).
- Stabilisers (primacy, public housing, FAR, municipal stress) publish flags in `m["urban"]["flags"]` and apply nothing.
- Missing taluk data is ESTIMATED, flagged in the data file and logged (user, 2026-11-23); no further research on those gaps.

## 2. Equations and where they depart from Neon
U1 (annual, December; slow stocks monthly).
- Population: Nu_i grows with its taluk (cohort births and deaths); the in-situ logit channel (beta_insitu .4 of the old .8) moves the share with the non-farm share of output; Harris-Todaro moves add the rest. Total taluk people = cohort + the zero-sum overlay.
- Effective size E_i = sum_j U_j exp(-lambda tau_ij), U = non-farm employment located in the slot, tau = shortest path on the graph (U3). Neon: same; employment by taluk is an estimate (V3-210).
- A_i,s = (E_i/E_ref)^eps_s (dens_i/dens_ref)^eta_s (q_wat MA_i pole_i)^gamma_s / C_i^c_s. Departures: power left out of the infrastructure term (infra_core already rations output); the references scale with the kingdom's totals (no double count with prod_core's trend); congestion load is relative to the cutover and its level is the knob `cong_x0`.
- Firm location: s_i,s proportional to w0_i,s exp(beta_s Pi_i,s). Departure: Neon's pure logit has no memory of existing sites; the cutover share is the site supply. Pole money designates a share of the sector's yearly investment (Plan money is located, never added).
- Migration: V = ln(y_exp) - omega_h ln(rent) - phi_am ln C + phi_net ln(1 + M/N) - phi_dist tau; flow = mu N^r exp(sigma (V - V_stay)) / (1 + sum exp(...)); out-migration capped at 5 percent a year. Departure: only rural to urban moves; urban-to-urban step migration is held.
- TFP multiplier: 1 + pass (A_bar/A_bar_0 - 1), clipped .9 to 1.1, interpolated through the year.
U2 (`LandHousing`): land conversion with lambda_pad, paddy shadow stock against the real path, dwellings, rents, prices, mortgages published. U3: graph (kNN roads plus open rail lines, Dijkstra) and `Muni` (property tax, bonds at 1.5 x revenue, rho rations road growth). U4 (`Census`): Beta village non-farm shares, the three census tests, census-urban overlay from 1981-12, event log, proposals.

## 3. Calibration, honestly
- Fitted: `urban.stay_cost` 3.72 on the 1961 to 1971 urban share only. The 1981 share missed (about 16.9 against 18.74) because the 1970s Gulf and construction pull is not built; a dated change to 3.65 from 1972-01 is fitted to it, so 1981 is in-sample and 1991 onwards is the check.
- Everything else is a Neon mid-range value or a logged guess. Nothing was changed to move an output other than `stay_cost` and the diagnostic `agg_share`.

## 4. Backtest (kingdom 22.89 M against real 18.5 M: shares and ranks, not sizes)
| Year | Census urban share (Kerala; real) | Model functional | Model census basis | Note |
|---|---|---|---|---|
| 1961 | 15.11 (kingdom 15.35) | 15.37 (end of 1962) | same | seeded |
| 1971 | 16.24 | 16.18 | same | fitted |
| 1981 | 18.74 | 18.72 | same | fitted (dated change) |
| 1991 | 26.39 | 21.2 | 24.9 | out of sample |
| 2001 | 25.97 | 22.2 | 25.2 | out of sample |
| 2011 | 47.72 | 23.3 | 27.5 | out of sample: no remittance wave, no 2001-11 census-town reclassification |

Agglomeration ranks, 1981 (Neon UA table, thousands, and model share of the kingdom's urban people):
| Rank real | Real UA 1981 | Model rank | Model share |
|---|---|---|---|
| 1 Kochi 686 | 13.7 percent (est.) | 1 Ernakulam (Kochi + Kanayannur) | 8.5 percent |
| 2 Kozhikode 546 | 10.9 | 2 Kozhikode | 8.4 |
| 3 Thiruvananthapuram 520 | 10.4 | 3 Thiruvananthapuram | 7.7 |
| 4 Mangaluru 306 | 6.1 | 4 Mangalore | 5.1 |
| 5= Kollam 220, Kannur 220 | 4.4 each | 5 Kollam, 7 Kannur | 3.8, 3.0 |
| 7 Thrissur 170 | 3.4 | 9 Thrissur | 2.5 |
The top four ranks match the real order. Model extras that are not in Neon's table: Alappuzha (6), Nagercoil (8), Palakkad (10), real towns of 100,000 or more in the file. The model is flatter than the real top: Kochi holds 8.5 percent of urban people, the real UA about 14.
- Zipf zeta: 1.72 (1962), 1.66 (1981), 1.84 (2011 at agg_share .45); Neon's German target 1.15 to 1.30, real Indian UAs .85 to .95. Primacy rho1 .085 (1981) to .072 (2011); the cap .22 is never reached, so no halt flag fires in the default run.
- Growth, 1965-71 per year (seed 1962, `core_v3_out/sens.py`): urban off +1.9, urban on +1.8; 1962-66 +2.8 against +2.9. (GROWTH-3.md states +1.7; the same measurement on the commit before the urban core gives +1.9, so the base moved before this work.) The effect is about a tenth of a point, no stacking: sector multipliers at 1981 are factory 1.016, trade 1.004, public .983, cashew and other traditional .99, drifting to .97 by 2011 as congestion outgrows the statewide road stock.
- Housing and land (default): urban land price index 2.53 in 1981 then falling to .94 by 2011 as conversion (699 km2) catches up; rent .81, price 1.19 (1981) and .88 (2011); informal share 8 to 13 percent; no cobweb.

## 5. Findings and held items
- Finance and IT have zero employment at the v3 cutover, so their (largest) agglomeration terms are inert (HELD: needs the labour core to give them workers and an IT start date).
- Mortgage, informal housing loans, municipal bonds and pole money are published, not posted (HELD, needs a housing term in the investment function).
- Taluk-keyed infrastructure (roads, rail, water by taluk) does not exist: shares by 1961 area and urban people.
- The cohort write-back of moves; urban-to-urban migration; new taluks (slots 76 to 79 have no coordinates).
- The 2001-11 census-town wave and the Gulf pull (migration and remittances deferred).
- Public-sector location (`div_capital_dispersion`), universities (`univ_spread`) and `fiscal_decent_share` as levers: only `muni_transfer` and `corridor_speed` exist.

## 6. Proposed canon and questions for the user
- Proposals only (no names are made): the engine's census-town and agglomeration events carry real taluks and candidate real settlements from the Hydrogen registry, marked PROPOSED.
- Plan window for T-0132 (1959-01 to 1963-06) is assumed; please confirm or give the dates.
- Dated levers for the year cycle to set: `urban.lambda_pad` (default the real 2008 Act, 0.8 from 2008-01), `urban.rail.lines_open` (Konkan, Kanyakumari and coastal Ernakulam-Alleppey lines closed by default), `urban.corridor_speed`, `urban.far`, `urban.pub_housing_budget`, `urban.muni_transfer`.

## Built
- Commits: see git log (U1 `4ab47cc6`; the U2-U4 and docs commits follow it).
- V3 numbers: V3-207 to V3-226. Switches: `urban.on`, `urban.core`, `urban.land.on`, `urban.muni.on`, `urban.census.on`, `urban.graph.on`.
- Bit identity: `urban.on` 0 and `urban.core` 0 equal commit 509c8cf8 over 60 months, plain and with shocks (seed 7), GDP, CPI, cover with ==. Cutover month: multipliers exactly 1, GDP ratio 1 to 1e-12. With `tfp_pass` 0 and default paddy the run equals urban off exactly.
- Hooks outside the core: `production.py` (supply-led output), `market_trade.py` (unit cost), `crop_core.py` (rice response), each only when the key exists.
- Held: section 5.
