# worldev (`sim/kerala_sim/core_v3/worldev.py`)

**Switch:** no switch of its own. The "off" path is `strip(levers)`, which removes the dated changes listed here and sets `politics.news.world` to 0 at 1961-12. The bit-identical test compares with the commit before the item.
**V3 numbers:** V3-201 (world events as levers, not a war model), V3-206 (dated family-planning and campaign paths). **Design source:** user rule 2026-11-22, "levers, not a war model".

## Purpose
A data module, not a step-by-step core. It lists the world-event levers (the 1962-66 shocks from the India-China and India-Pakistan wars, Nehru's death, the 1966 rupee devaluation, US aid suspension) as dated changes on the existing boundary channels, and the dated family-planning and campaign paths of V3-206. Keeping the list in one place lets `strip()` recover the old path exactly.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `WORLDEV` | dict: lever name to a tuple of `from` labels (YYYY-MM) | which dated changes belong to the world-event set |
| levers store `levers.t[name]["changes"]` | list of `{from, value}` | the dated changes the store holds; `strip()` filters them |

## Model
Ad hoc rule with dated exogenous paths: each world-event lever is a step function of time (the latest dated change on or before the month sets the value).
No war model, no stochastic draw (user rule 2026-11-22).

## How it works (each month; yearly steps marked)
This module has no monthly step. Its one function is:
1. `strip(levers)`: for each lever in `WORLDEV`, keep only the changes whose `from` is not in that lever's label tuple (exactly the dated world-event changes are removed; the lever's own default is neutral).
2. `levers.set("politics.news.world", 0, "1961-12")`: the dated world-event news is switched off from the cutover.

Value of a lever at month `t` (used by the engines; the same rule as the `ext_params` lookup in `land_society_core.py`): `v(t) = value of the latest change with from <= t`, else the default.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| levers store | the `changes` lists of the eight levers below |
| `core_v3_world_events.yaml` | the dated world-event news read by `politics.news.world` (named in the lever note) |

## Outputs
| To | What (sim.m key, state field or lever) |
|---|---|
| levers store | the `strip()` result (dated changes removed; `politics.news.world` 0 from 1961-12) |
| boundary channels | `aid.scale`, `india.demand`, `india.pol_stress`, `india.rupee`, `india.settle_share` (trade, aid and India channels); `health.fp_index`, `health.campaign` (health core); `politics.news.world` (politics news) |
| sim.m | none written by this module |

## Levers
| Lever | Default | Unit | Tier | Dated changes (summary) |
|---|---|---|---|---|
| `aid.scale` | 1.0 | x | policy | 1965-09 0.8; 1966-03 1.0; 1966-06 1.15; 1967-01 1.0 (US aid suspension and return; 1.0 = 1961-12 level) |
| `health.campaign` | 1.0 each (cholera, malaria, smallpox) | effort against 1961 | policy | 1962-01 raised (cholera 1.5 and others); V3-79 effort formula |
| `health.fp_index` | 1.0 | index (1961 = 1) | policy | 1962-01 2.0; 1964-01 3.5; 1966-01 5.0; 1969-01 5.5; 1973-01 10.0 (V3-206) |
| `india.demand` | 1.0 | x | policy | 1962-11 0.98; 1963-04 1.0; 1965-08 0.96; 1965-11 1.0 (India-China and India-Pakistan war effects on India-bound demand) |
| `india.pol_stress` | 0.0 | x | policy | 1962-11 0.05; 1963-04 0.0; 1964-06 0.05; 1964-12 0.0; 1965-09 0.1; 1966-04 0.0 (V3-50) |
| `india.rupee` | 1.0 | x | policy | 1966-06 0.6347 (devaluation of 6 June 1966: Rs 4.76 to Rs 7.50 a dollar) |
| `india.settle_share` | 1.0 | share | calibration | 1965-10 0.9; 1966-06 1.0 (V3-50) |
| `politics.news.world` | 1 | switch | policy | no dated change; 1 = world-event news enters politics; `strip()` sets 0 from 1961-12 |

## Calibration and data
- Dated values are from the sources in the V3-201 and V3-206 notes (real dates and figures; the rupee devaluation and the 1962-65 war dates are real history).
- `aid.scale` 1.0 = 56.7 lakh a month, the 680 lakh external line of the 1961 financing mix.
- `health.fp_index` path: Hydrogen 1C acceptors rose from 21.5k (1960) to 118.6k (1970) and 242.8k (1975); the path is a backtest reading (V3-206).
- `india.demand` and `india.pol_stress` dated values are estimates (no source beyond the V3-201 and V3-50 notes).

## Tests
- `sim/tests/test_core_v3_shocks.py` (6 tests) imports this module (the facts sheet does not list the individual tests; check the file before relying on the strip() off path).

## Known faults, held items and policy decisions
- Doc mismatch (bug, docstring only): the module docstring says the dated levers are 1962-66, but `health.fp_index` runs to 1973 (V3-206) and `strip()` also resets `politics.news.world`, which the docstring does not mention. Source: `worldev.py` docstring and `WORLDEV`.
- Policy decision: the dated paths are "real paths" (user, 2026-11-22; V3-206). Source: V3-206.
- Estimate: `india.demand` and `india.pol_stress` dated values are estimates. Source: V3-201, V3-50.
