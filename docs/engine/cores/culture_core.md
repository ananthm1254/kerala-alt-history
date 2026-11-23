# culture_core (`sim/kerala_sim/core_v3/culture_core.py`)

**Switch:** `culture.on` (lever default 1; user 2026-11-22: on by default, V3-77). Indicators only: the macro run is identical with it on or off (tested).
**V3 numbers:** V3-71 (culture industries). V3-77 (the default-on decision, per the lever note). **Design source:** `collab/core-v3/ROUND3-ENGINES.md` section 4 (Neon round 3, engine 4).

## Purpose
Culture industries for the kingdom: cinema spending and films, Malayalam's share of the film market, press circulation, libraries, book titles and theatre troupes. It publishes indicators in `m["culture"]`; it posts nothing and re-splits no demand. `press_idx` (newspaper circulation against 1961) is read by `statecap_core`.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.ready` | bool | Set after the first month's setup. |
| `self.x0` | dict | Inputs of the first month (lit, urb, pop, y), the base for the scales. |
| `self.H`, `self.H0` | halls | Cinema halls now, and the 1961 level. |
| `self.circ` | copies a day | Press circulation now (1961 base from `culture.base`). |
| `self.lib`, `self.troupes` | count | Libraries and theatre troupes now. |
| `self.b0` | logit | Malayalam share intercept, fixed at setup. |
| `self.k_press`, `self.psi`, `self.kap_t`, `self.films0` | scales | Constants fixed at setup (below). |
| `self.lit_pop_prev` | persons | Literate population last month (drives new libraries). |
| `self.press_idx` | index | Circulation against 1961. |
| `self.events` | list | Culture events `{label, type, name: None, metrics}` (shocks runs). Not in `sim.m`. |
| `sim.state.hist["cpi_hist"]` | list | Read only (fallback for the price index). |

Most state is kept on the core object, not in `sim.state`.

## Model
- **Cinema spending as a power-law tax response (Neon round 3):** `C_cin = theta Y (1 + eta_u Urb) (1 - tax)^eps_tax`, linear in real income, scaled to 1961.
- **Malayalam share as a logistic (logit) function:** `S_dom = sigma(b0 + b_lit Lit + b_subsidy subsidy + b_awards awards - b_censor censorship - b_compete competition)`.
- **Film output as a rate with a floor (ad hoc rule over Neon's form):** `lambda = max(0.2/12, films0 (S_dom C_cin + subsidy) / S_base x min(1.5, H / H0))`. Films feed the landmark-film hazard.
- **Partial adjustment (EMA with speed `s`):** halls, circulation and troupes each move toward a target at monthly speed `culture.speed`.
- **Press as a function of literate population and income:** `P_raw = Lit x Pop x (Y / Y0)^eps_press x (1 + 0.15 election) x max(0.35, newsprint share)`.
- **Libraries as cumulative grants plus new literates (ad hoc rule).**
- **Book titles as a power law:** `B = psi LIB^0.4 (circ / 1e5)^0.5 (1 - 0.3 censorship)`.
- **Troupes as a target with a hall-competition offset:** `T* = kappa LIB^0.5 (1 + 0.25 competition) - gamma (H - H0)`.
- **Event hazards (Bernoulli draws, capped):** each event is a Bernoulli draw with probability `min(cap, h x driver)`.

## How it works (each month; yearly steps marked)
1. **Gate:** if `culture.on` <= 0, return.
2. **Inputs** (`_inputs`): `Lit = (society literacy, else labour.literacy_fallback) x lit_scale(sim)`; `Urb` = urban share of persons (else `culture.urb_fallback`); `Pop` = persons; `Y = C_total / cpi` (`m["C_total"]`, `m["cpi"]` or `cpi_hist`).
3. **Setup** (first month only, `_setup`): the 1961 scales are fixed from the base table `culture.base` and the first month's inputs:
   - `cin0 = Cin_raw(x0)`; `b0 = logit(s_dom_base) - S_x(x0)` (line 56);
   - `films0 = films_year / 12`; `k_press = circ_base / P_raw(x0)` (line 58);
   - `psi = books_month / (LIB0^0.4 (circ_base/1e5)^0.5 (1 - 0.3 censorship))` (line 59);
   - `kap_t = troupes_base / (LIB0^0.5 (1 + 0.25 competition))` (line 60).
4. **Cinema spending:** `cin = Cin_raw / cin0`, with `Cin_raw = Y (1 + eta_u Urb)(1 - ent_tax)^eps_tax` (lines 64-66, 86).
5. **Malayalam share:** `S_x = b_lit Lit + b_subsidy film_subsidy + b_awards awards - b_censor censorship - b_compete competition` (lines 68-71); `s_dom = sigma(b0 + S_x)` (line 87).
6. **Films per month:** `lam = max(0.2/12, films0 (s_dom cin + subsidy) / s_base x min(1.5, H/H0))` (line 89).
7. **Halls:** `H <- H + speed (H0 cin - H)` (line 91).
8. **Press circulation:** `P_raw = Lit Pop (Y/Y0)^eps_press (1 + 0.15 labour.election) max(0.35, newsprint_fx)` (lines 73-76); `circ <- circ + speed (k_press P_raw - circ)` (lines 92-93); `press_idx = circ / circ_base` (line 94).
9. **Libraries:** `LIB <- LIB + lib_grant + lib_per_literate max(0, LitPop - LitPop_prev)` (line 96).
10. **Book titles:** `B = psi LIB^0.4 (circ/1e5)^0.5 (1 - 0.3 censorship)` (line 98).
11. **Troupes:** `T <- T + speed (max(0, kap_t LIB^0.5 (1 + 0.25 competition) - troupe_hall (H - H0)) - T)` (lines 99-100).
12. **Indicators:** `m["culture"] = {cinema_spend_idx, s_dom, films_month, halls, circulation, press_idx, libraries, books_month, troupes}` (lines 101-102, 111).
13. **Event hazards** (shocks runs only; `sim.rng("culture")`): `landmark_film = min(cap, h_film lam s_dom)`; `literary_movement = min(cap, h_letters B / B_base)`; `censorship_row = min(cap, h_censor censorship)`; `studio_collapse = min(cap, h_collapse max(0, 1 - cin))`. Each fires if `rng.random() < p`, appended to `self.events` with `name: None` (lines 103-110).
14. **Yearly steps:** none.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `sim.society.lit` | adult literacy (else `labour.literacy_fallback`) |
| `education_core.lit_scale` | literacy scale |
| `state.cells.persons` | population and urban share |
| `m["C_total"]`, `m["cpi"]`, `state.hist["cpi_hist"]` | household consumption and price index |
| `labour.election` | election dummy in press |
| `statecap.competition` | party competition (troupes and the lever default) |
| `culture.*` | levers (see table) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `m["culture"]` | the nine indicators above |
| `statecap_core` | `press_idx` (read from the core) |
| `self.events` | culture events (shocks runs), not in `sim.m` |
| Ledger | none |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| culture.awards | 0 | switch | policy | state film awards in place (real Kerala from 1969; canon-facing) |
| culture.b_awards | 0.5 | logit | calibration | Neon beta3 (guess) |
| culture.b_censor | 1.0 | logit | calibration | Neon beta4 (guess) |
| culture.b_compete | 1.0 | logit | calibration | Neon beta5, other-language competition (guess) |
| culture.b_lit | 2.0 | logit | calibration | Neon beta1, Malayalam share per unit of literacy (guess) |
| culture.b_subsidy | 2.0 | logit | calibration | Neon beta2 (guess) |
| culture.base | table | table | calibration | 1961 levels for the kingdom (Neon 1960 anchors x 1.354) |
| culture.censorship | 0.2 | index | policy | censorship strictness (1961 level = baseline) |
| culture.competition | 0.0 | index | policy | other-language film competition above 1961 |
| culture.ent_tax | 0.2 | share | policy | entertainment tax rate (Neon: 0.20 in 1960, 0.25 in 1970) |
| culture.eps_press | 0.5 | elasticity | calibration | Neon epsilon, circulation on real income (guess) |
| culture.eps_tax | 1.0 | elasticity | calibration | Neon epsilon, cinema spending on (1 - tax) (guess) |
| culture.eta_u | 1.0 | elasticity | calibration | Neon eta_u, urban lift on cinema spending (guess) |
| culture.event_cap | 0.15 | per month | calibration | cap on each event hazard |
| culture.film_subsidy | 0.0 | share | policy | film subsidy as a share of 1961 Malayalam box office |
| culture.h_censor | 0.05 | per month | calibration | censorship-row hazard per unit of censorship (guess) |
| culture.h_collapse | 0.2 | per month | calibration | studio-collapse hazard per unit fall of cinema spending (guess) |
| culture.h_film | 0.1 | per film | calibration | landmark-film hazard per Malayalam film (guess) |
| culture.h_letters | 0.02 | per month | calibration | literary-movement hazard at the 1961 book output (guess) |
| culture.lib_grant | 4.0 | libraries a month | policy | new libraries a month from grants (real Kerala 2,600 to 3,600 in 1960-70) |
| culture.lib_per_literate | 0.0003 | per literate | calibration | new libraries per new literate person (guess) |
| culture.newsprint_fx | 1.0 | share | policy | share of newsprint needs licensed (floor 0.35 from domestic mills) |
| culture.on | 1 | switch | policy | culture core switch; indicators only (V3-77) |
| culture.speed | 0.03 | per month | calibration | monthly speed of halls, circulation and troupes toward target (guess) |
| culture.troupe_hall | 0.5 | per hall | calibration | troupes lost per cinema hall above 1961 (guess) |
| culture.urb_fallback | 0.15 | share | calibration | urban share when cells have no settlement axis |
| labour.election | 0 | switch | policy | 1 in an election campaign period (set at the halts) |
| labour.literacy_fallback | 0.55 | share | calibration | adult literacy when the society core is off |
| statecap.competition | 0.0 | index | policy | party competition above 1961 |

## Calibration and data
- `culture.base` holds the 1961 levels: Neon's 1960 anchors (unchecked) times 1.354 for the counts that are real Kerala (about 250 halls, 2,600 libraries). Neon round 3, engine 4.
- Every scale is fixed at setup so that the 1961 values reproduce the base (`_setup`).
- GUESS values (marked "guess" in the table): `b_*`, `eps_*`, `eta_u`, `h_*`, `lib_per_literate`, `speed`, `troupe_hall`.
- `lib_grant` and `ent_tax` come from the Neon round 3 notes and real figures as noted.
- No names are generated; the real works and people of Malayalam cinema and letters are for the year cycle to fill from the record or approved canon.

## Tests
`sim/tests/test_core_v3_culture.py` (3 tests): `test_indicators_only` (macro run identical on and off); `test_starts_at_the_base` (first month at the 1961 levels); `test_events_keyed_and_unnamed` (events keyed by type, `name: None`).

## Known faults, held items and policy decisions
- **Doc mismatch:** `culture.on` default. The lever in `core_v3.yaml` is 1 (note cites V3-77), while the V3-71 entry in ASSUMPTIONS says default 0. The code and the lever use 1 (user 2026-11-22). The ASSUMPTIONS text is out of date. (Source: facts sheet and scout note.)
- **Doc mismatch:** the docstring gives the film rate as `phi (S_dom C_cin + subsidy) / film cost x min(1.5, H/H_ref)`. The code (line 89) divides by `culture.base` `s_dom` (the 1961 share), not a film cost; the film cost is folded into `films0 = films_year / 12`.
- **Policy decision:** culture events are logged only in `self.events` and not in `sim.m`; the lever table gives no switch for that. Names are left to the year cycle (docstring).
- **Policy decision:** `culture.on` = 1 by default (V3-77, user 2026-11-22).
- **Policy decision:** `culture.awards` and `culture.film_subsidy` are canon-facing levers (tier policy); their defaults (0) are set by the user, not by calibration.
