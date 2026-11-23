# sport_core (`sim/kerala_sim/core_v3/sport_core.py`)

**Switch:** `sport.on` (default 1; 0 = nothing computed, the path before it) and the legacy kernel's inputs.
**V3 numbers:** V3-205. **Design source:** Neon round 9 (D answer, which lacks an international results draw); legacy kernel `world/engines/sport_talent.py`.

## Purpose
A minimal sport reporter. It runs the legacy sport-talent kernel from the v3 state to give talent by sport and division, turns it into a rating shift, and adds
the international results draw (medals and placings at the Olympics, Asian Games, Commonwealth Games and, from 1984, the South Asian Federation Games). It reports
Kerala's sporting position as a function of its youth, literacy, real income and mortality. It applies nothing to the economy.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `k` (SportTalent kernel) | legacy kernel state, cached at the cutover (1961-12) | talent `T`, opening `T0`, `open` (opening ratios: pop, lit, mort, inc) |
| `gdp` | list of up to 12 monthly GDP values | trailing 12-month base for real income |
| `gdp0`, `n0`, `cpi0` | scalars | the first 12-month mean GDP, population and CPI at the start of the run (ratio base) |
| `year` | dict: `medals_exp` (float), `games` (int), `results` (list) | the running year's medal expectation, Games count and results; rolled over each December |
| `w` (`_World` facade) | dict of values the kernel reads | population, literacy, mortality multiplier, `econ.year` |

## Model
- **Legacy talent kernel (not re-derived here):** talent by sport and division from youth, literacy, real income per head and mortality (`sport_talent.py`). Used as given.
- **Rating shift (logit form):** the entrant's strength is the logit of its opening medal probability, moved by talent and drift. Ad hoc rule with a Thurstone-type
  normal-noise placing model for the results.
- **Tournament placing model (Thurstone / pairwise normal comparison):** the field's strengths are normal quantiles, so the expected placing is the sum of normal
  CDFs of the pairwise differences. A shocks run draws performances as normal noise around the same strength.
- **Medal probability:** logistic in the entrant's strength (Bernoulli per entrant in a shocks run).

## How it works (each month; yearly steps marked)
1. Stop if `sport.on` <= 0.
2. Inputs (`_inputs`): population ratio `pop/n0` (cohorts); literacy `lit` = the society core's `literacy` if present, else the cutover `lit` x `lit_scale(sim)` from the education core; mortality `mort` = the cutover `mort` x the mean of the health core's `mort_extra` when the health core is acting; real income `rel_inc = (mean GDP over 12 months / gdp0) / (CPI / cpi0) / (pop / n0)`; income target `inc_target = inc0 x rel_inc`.
3. Advance the kernel one month (`SportTalent.step`) on the facade inputs; per sport `lnT = ln( sum T / sum T0 )`.
4. Entrant strength for each Games and sport (`step`):
   `z = logit(p0) + (beta_elo x lnT - w_drift x (year - 1959)) / 100`, with `pm = 1 / (1 + exp(-z))`.
   `p0` is the Games' `p_medal_open`, or `sport.p_open_sag[k]` at the South Asian Federation Games.
5. Field (`step`, `_ppf`): `z_j = z_mean + z_sd x Phi^-1((j + 0.5) / n)` for `j = 0..n-1`, with `n = sport.field_n[g]`, `z_mean = sport.field_z_mean[g]`, `z_sd = sport.field_z_sd[g]`.
6. Plain run (expected values):
   `placing = 1 + sum_j Phi((z_j - z) / sqrt 2)`; `medals = entrants x pm`.
   Shocks run: `y = z + N(0,1)`; `placing = 1 + #{ z_j + N(0,1) > y }`; `medals = #{ U < pm }` over the entrants, on the stream `sim.rng("sport")`.
7. Publish `m['sport']`: `talent_rel = exp(lnT)`, `rating_delta = beta_elo x lnT`, the results list, and the running year totals.
8. December: the year's medal expectation, Games count and results are copied to `m['sport']['year']` and the running totals reset.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `cpi`, `gdp`, `literacy` (sim.m) | real income ratio and literacy (read, written elsewhere) |
| society core / education core | literacy (`literacy` key, else `lit_scale`) |
| health core | mortality factor (`mort_extra`, when acting) |
| population (`state.cells.persons`) | population ratio |
| legacy kernel parameters (read via `par()`, not core_v3 levers) | `talent.beta_elo`, `games.w_drift`, `games.p_medal_open`, `games.entrants` |
| calendar (`games_in`, `calendar/real/south_asian_games.csv`) | which Games fall in the month |
| levers | `sport.on`, `sport.field_n`, `sport.field_z_mean`, `sport.field_z_sd`, `sport.p_open_sag` |

## Outputs
| To | What (sim.m key, state field or lever) |
|---|---|
| `m['sport']` | `talent_rel`, `rating_delta`, `results` (game, sport, entrants, p_medal, placing, medals), `year_medals`, `year_games` |
| `m['sport']['year']` | December roll-up: `medals`, `games`, `results` |
| Ledger | none (applies nothing to the economy) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `sport.on` | 1 | switch | calibration | 1 = publish `m['sport']`; 0 = nothing computed |
| `sport.field_n` | [93, 16, 35, 7] | nations | calibration | field size per Games (olympics_summer, asian_games, commonwealth_games, south_asian_games) |
| `sport.field_z_mean` | [-4.0, -2.0, -2.8, -1.2] | logit | calibration | median nation's entrant strength per Games (GUESS) |
| `sport.field_z_sd` | [1.8, 1.5, 1.6, 1.0] | logit | calibration | spread of field strength (GUESS) |
| `sport.p_open_sag` | [0.20, 0.10, 0.30, 0.10] | probability | calibration | opening medal probability at the South Asian Federation Games, by sport (athletics, football, hockey, swimming) (GUESS) |

## Calibration and data
- Kernel state is cached at the 1961-12 cutover (`load_sport`). The cutover values are the legacy kernel's own opening ratios (`open`).
- Field levers are GUESS (V3-205), ordered as the Games list. Kerala's own entrants start at the kernel's `p_medal_open`.
- Real-income and population inputs are ratios on the cutover, so the kernel's opening values stand.
- No athlete names are generated; results are counts and placings by sport.

## Tests
- `sim/tests/test_core_v3_sport.py`:
  - `test_off_publishes_nothing_and_applies_nothing`: `sport.on` 0 publishes no `m['sport']` and applies nothing.
  - `test_asian_games_1962_expected_placings_and_keyed_draws`: expected placings and medals for the 1962 Asian Games, and that shocks draws are keyed by `sim.rng("sport")`.

## Known faults, held items and policy decisions
- Policy decision: the football league (`world/engines/sport.py`), the championship Elo link, cricket and the programme budget are held (not in this core). Source: V3-205.
- Held: the legacy `sport_talent` `links` are all dated 9999, so the kernel's own links are inactive. Source: V3-205.
- Calibration (GUESS): all five field levers are unverified estimates. Source: V3-205.
