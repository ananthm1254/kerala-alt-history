# politics_core (`sim/kerala_sim/core_v3/politics_core.py`)

**Switch:** always on (no `.on` lever on the core itself). Its news and election parts have their own switches: `politics.news.on` (news_v3) and the steer's `elections` entry (elections_v3).
**V3 numbers:** V3-34 (the core), V3-27 (seasonal consumption divided out), V3-73 (cut-keyed cache), V3-74 and V3-78 (see those pages). **Design source:** Gemini part 2 (living-standard signal, original equations, per the module docstring); the kernel is the legacy `kerala_sim.politics.PoliticalWorld`.

## Purpose
Drives the legacy political world (sentiment, movements, parties, approval, unrest) from the v3 economy. A living-standard signal per cell (real consumption per adult equivalent, with rice at the blended ration and open price) replaces the legacy macro price and food inputs, so approval reacts to what the cells actually consume, not to the World's macro series.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `pw` | PoliticalWorld object (seats, members, grievances `pw.griev`, `pw.G` grievance tensor (S,C,K,L)) | The legacy kernel, loaded from the approved World at the cut and cached (`core_v3_out/pw_<cut>.pkl`). |
| `cal["Gsol"]` | (S,C,K) | The seat-level living-standard tilt G^sol, carried month to month. |
| `hist["sol_ring"]` | 12 arrays (D,U,C,K) | Last 12 months of the living-standard level SoL, for the 12-month mean. |
| `hist["peff_prev"]`, `hist["csa_prev"]` | (D,U,C,K) | Last month's effective price index and consumption per adult equivalent. |
| `hist["gdp_hist"]` | list of monthly output | Feeds the growth input (needs 24 months for a true 12-month growth). |
| `self.elections`, `self.steer_events`, `self.news` | objects / lists | Election driver, steer opinion events, news reporter. |

## Model
- Living-standard signal: log change of consumption per adult equivalent against its 12-month mean (ad hoc rule, Gemini part 2 original equations), with a loss/gain asymmetry (`politics.kappa_loss`, `politics.kappa_gain`) and a decaying tilt (`politics.halflife`).
- Grievance: partial-adjustment accumulator with decay `griev_decay` (legacy kernel), fed by excess price rise over tolerance (`politics.gamma_p`, `politics.pi_tol`) and falls in real consumption (`politics.gamma_w`).
- Approval, parties and seats: the legacy `PoliticalWorld` (kerala_sim.politics), sentiment as partial adjustment; the model is the kernel's own, see code: `kerala_sim.politics.PoliticalWorld.step`.

## How it works (each month; yearly steps marked)
1. **Effective price index** (`step`): `P^eff_i = sum_k w0_k * Pc_k` over goods; 1.0 at the cutover.
2. **Consumption per adult equivalent**: `csa = (C / seasf) / P`, where `seasf` is the seasonal factor (V3-27, so the lean season is not read as a crisis).
3. **Living-standard level**: `SoL = (C / seasf) * 1e5 / (n_ae * P * P^eff)`, with `n_ae = politics.adult_equiv`.
4. **Change against the 12-month mean**: `dSoL = ln(SoL / mean of last 12 months)` (0 where the mean is 0). `loss = max(0, -dSoL)`, `gain = max(0, dSoL)`.
5. **Grievance drivers**: `dlnP = ln(P^eff / P^eff_prev)`, `dlnc = ln(csa / csa_prev)`; `h_prices = gamma_p * max(0, dlnP - pi_tol)`, `h_wages = gamma_w * max(0, -dlnc)`.
6. **Tilt**: `delta = 0.5^(1 / halflife)`; cell increment `-kappa_loss * loss + kappa_gain * gain`, mapped to seats by `_to_seats` (persons-weighted over settlements, then the seat's division). Yearly steps: none.
7. **Macro inputs of the legacy kernel** (`inp`): `growth = (1 + g_total) / (1 + pg) - 1`, where `g_total` is the 12-month real output growth (sum of last 12 over prior 12, from month 24; before that the cut's own growth, 0.0145 at 1961-12) and `pg = (cbr - cdr) / 1000`. `inflation = 0`, `food = 0` (as at the cutover). `unemployment = politics.unemployment_default * unemp_rate / u_ref`, `union = politics.union`. `events` = steer opinion events plus `news_v3` events for the month.
8. **One kernel month**: the old tilt is removed from `pw.G` (clipped to [0, 1]); `pw.step(1/12, inp, rng("politics"), auto=True, legitimacy=...)`.
9. **Grievances**: `a = 1 - exp(-griev_decay / 12)`; `griev.prices` and `griev.wages` each += `a * seat values of h_prices / h_wages`, clipped to [0, 2].
10. **Tilt back**: `Gsol = delta * Gsol + gain_seat`; `pw.G = clip(pw.G + Gsol, 0.02, 0.98)`.
11. **Elections** (only if a steer names one): `elections.after_step` (campaign decay and momentum), then `elections.maybe_run` in the election month (see elections_v3).
12. **Outputs**: `approval = pw.approval()`, `approval_class` (class-weighted G), `unrest = pw.unrest()`, `gov` = governing parties.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| cells (`state.cells`) | persons `P`, consumption `cons` (C), seasonal factor `m["seasf"]`, price basket `m["Pc"]`, `cal["w0"]` (cutover budget shares) |
| economy | `m["q"]` (output), `m["unemp_rate"]`, `s.marks["pop_total"]`, `cal["cbr0"]`, `cal["cdr0"]` |
| `politics_news` (news_v3) | `_news(sim)` events (only if `politics.news.on` is 1) |
| levers | `politics.adult_equiv`, `politics.gamma_p`, `politics.gamma_w`, `politics.pi_tol`, `politics.halflife`, `politics.kappa_loss`, `politics.kappa_gain`, `politics.unemployment_default`, `politics.union`, `politics.news.on` |
| `land_society`/`labour` | none directly (the unemployment rate comes from the labour state in `m`) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `legislature_core` | `pw` (members, seats, approval through `house.approval`, `house.unrest`), `m["approval"]`, `m["unrest"]` |
| `government_core` | `pw` as `by_key["politics"]`; `m["unrest"]` through the facade |
| `facades_core` | `pw` (identity weights) |
| `year.py` indicators | `intention_*`, `govt_approval_pct` (from `indicators()`) |
| `elections_v3` | `m["election"]`, `hist["elections"]` |
| No ledger posts. The core does not touch the economy. |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| politics.adult_equiv | 0.8 | x | calibration | adult equivalents per person (Gemini weights 0.6, 1.0, 0.8) |
| politics.gamma_p | 1.8 | x | calibration | price grievance per unit of monthly effective price rise above tolerance |
| politics.gamma_w | 1.5 | x | calibration | wage grievance per unit fall in real consumption per adult equivalent |
| politics.pi_tol | 0.005 | a month | calibration | monthly price rise tolerated without grievance |
| politics.halflife | 4.0 | months | calibration | half-life of the living-standard tilt of approval |
| politics.kappa_gain | 0.14 | x | calibration | approval gained per unit rise in living standard |
| politics.kappa_loss | 0.38 | x | calibration | approval lost per unit fall (the note records the scaling to -0.12, V3-34) |
| politics.unemployment_default | see yaml | rate | calibration | legacy unemployment input at the handover, scaled by the v3 rate over its cutover rate |
| politics.union | 0.3 | share | calibration | union density input of the legacy wage grievance |

The news levers are on `news_v3.md`.

## Calibration and data
- The kernel state (`pw`) is the approved 1961-12 World's politics engine, cached. The cut is keyed through `cuts.cache("pw", cut)`.
- Initial `Gsol` is zero; the ring is seeded with the cutover level, so the first months have no spurious change.
- `g_cut` = 0.0145 (the World's 1961 real growth) at the default cut; for other cuts, the cut year's `real_growth_pct` from `prod_core.load_prod`.
- `politics.adult_equiv`, gamma, kappa, halflife and pi_tol are calibration values (no source given beyond the note text); treat them as estimates.

## Tests
- `sim/tests/test_core_v3_politics.py` (3 tests): ration price rise lowers labourer and worker approval more than business (c18); cutover approval matches the World; poverty and unemployment have one writer each (c2).
- `sim/tests/test_core_v3_government.py` and `test_core_v3_news.py` exercise the same `pw` path indirectly.

## Known faults, held items and policy decisions
- **Bug (doc/code mismatch):** the module docstring says `G^eff = clip(G^base + G^sol, 0.05, 0.95)`; the code clips to [0.02, 0.98] (line 117). The code is what runs; the docstring needs correcting (or the clip needs a decision).
- **Engine fault, held (V3-74):** `pw.year` never advances past the cut; the election sets it only in its month. Left as is because fixing it would move the default path.
- **Held (V3-34):** the legacy inflation and food inputs are 0 (as at the cutover), so cost-of-living pressure enters only through the cells' own prices.
- **Policy decision:** the steer's opinion events and news feed the sentiment step; these are user-set, not computed.
- **Open (RERUN-1961 section 7):** the rice price cycle at a December cut feeds `P^eff` and so the grievance; the cut level-neutrality question is tracked there.
- Sources: ASSUMPTIONS V3-27, V3-34, V3-73, V3-74; RERUN-1961.md.
