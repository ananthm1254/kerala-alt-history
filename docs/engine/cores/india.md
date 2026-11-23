# india_core (`sim/kerala_sim/core_v3/india.py`)

**Switch:** "always on" (no `*.on` switch in the core; the rice legs run with the v3 demand core).
**V3 numbers:** V3-50 (India as a decision-maker; the rice balance recalibrated), V3-201 (world events 1962-66 as they reach Kerala), V3-103 and V3-113 (food aid and import floor), V3-100 (rest-of-world rice ceiling), V3-85 (stall fix; rationing). See `collab/core-v3/ASSUMPTIONS.md`. **Design source:** Gemini Neon round 2, section 3 ("India as a neighbour that makes decisions").

## Purpose
Treats India as a neighbour that decides things Kerala cannot control: how much rice it releases through the quota, how hard the border is, and how much it taxes Kerala's exports. It also supplies the rice legs of Kerala's food balance (India's arbitrage inflow, and rice ordered from Burma and Thailand). The core is the political channel for the 1962-66 events: dated levers move India's relations and harvest rather than a war model (user rule, 2026-11-22).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `hist["india_h"]` | scalar, log anomaly | Harvest anomaly h (set at calibration to 0; the path comes from `india.h` or the AR(1)) |
| `hist["india_h_ar"]` | scalar, log anomaly | AR(1) harvest shock (ensemble mode only) |
| `hist["india_B"]` | scalar, relations in [-1, 1] | Relations B, from `india.B`; moved by `india_dB` (bill or event hook) |
| `hist["rice_in_prev"]` | rice units, a month | India's inflow last month (set by `rice_legs`) |
| `hist["rice_bind"]` | share 0-1 | How far the quota binds: 1 - I_in / I_des |
| `hist["row_queue"]` | list of rice units | Rest-of-world rice ordered, arriving after `row.lag_months` |
| `cal["I0_in"]`, `cal["phi_in0"]`, `cal["Dm0"]`, `cal["P_im_rice_rel"]` | rice units / shares | 1961 cutover calibration (set elsewhere; read here) |

## Model
- **Ad hoc rule for the rice quota.** A threshold drought ban (`Q = 0` below `h_crit`), otherwise a clamped linear response to the harvest, relations and stress. Source: Neon round 2, section 3.
- **Ad hoc rule for border friction and retaliatory tariff.** Linear in relations and Kerala's own tariff change, clamped; source Neon round 2.
- **Armington (CES-type) export demand.** Export demand falls with the relative landed price, elasticity `india.sigma_x` (Neon round 2 range 1.2-3.0). Source Neon round 2.
- **Arbitrage elasticity for the India rice leg.** The inflow share responds to the open price over the landed price with elasticity `india.sigma_arb` (estimate).
- **AR(1) harvest anomaly** (ensemble mode only): `h_t = rho_h h_{t-1} + sigma_h e_t`. Source: Neon round 2 (`rho_h`); the monsoon shock is an estimate.
- **Queue with a fixed lag** for rest-of-world rice (ad hoc).

## How it works (each month; yearly steps marked)
1. Harvest anomaly: `h = india.h` (dated canon path); in ensemble mode `h = h + AR(1)` term (`IndiaCore.step`).
2. Relations: `B = clip(india.B + india_dB, -1, 1)`. Stress: `z = max(0, -h) + india.pol_stress`.
3. Drought ban: `ban = 1` if `h < india.h_crit`, else 0.
4. Quota multiple: `qmult = india.q_bar x clip(1 + india.g_h h + india.g_B B - india.g_z z, india.q_min, india.q_max) x (1 - ban (1 - india.ban_leak))`.
5. Border friction: `f = clip(india.f_bar + india.psi_B max(0, -B), 0, india.f_max)`.
6. Kerala's tariff rise over the cutover, `tau_kl = max(0, (1 + mean tariff)/(1 + mean cutover tariff) - 1)`, provokes retaliation: `tau_x = clip(india.tau_bar - india.th_B B + india.th_retal tau_kl, 0, india.tau_max)`.
7. Landed price of India's rice, in KRs: `landed = E x india.p_rel x (1 + india.c_f f)/(1 + india.c_f f0) x india.rupee`, where `f0` is the cutover friction.
8. Export factor (`export_factor`, used by the export side): `rel = (1 + tau_x)(1 + f_export_pass c_f f)/(1 + f_export_pass c_f f0)/rupee`, and the factor is `1 - s + s x india.demand x rel^(-india.sigma_x)`, with `s = india.export_share` by sector.
9. India leg of rice (`rice_legs`): `arb = clip((p0/landed)^india.sigma_arb, 0, india.arb_max)`; desired inflow `I_des = phi_in0 x D x arb`; cap `I0_in x pop_idx x qmult`; `I_in = min(I_des, cap, 0.95 D)`; `rice_bind = 1 - I_in/I_des`.
10. Rest-of-world rice (`rice_legs`): short-fall `short = max(0, rice.import_speed x (rice.cover_min x EMA_sales - (stock + quota + I_in + aid - D)))`. Ceiling `cap_row = row.cap_share x Dm0 x pop_idx`, opened by the price premium when `row.parity_on` is 1: `x clip(1 + row.cap_gain x max(0, prem - row.prem_free), 1, row.cap_mult_max)`. Order `= min(short, cap_row)`, raised to `rice.import_floor x Dm0 x pop_idx` if the floor is above zero. Arrival is the order `row.lag_months` months earlier.
11. Food aid (V3-103): `aid = aid.food_share x Dm0[0] x pop_idx`, a grant at the landed world price.

Yearly steps: none in this core.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| sim.m | `E`, `import_world`, `p` (home rice price) |
| state.cal | `Dm0`, `I0_in`, `P_im_rice_rel`, `phi_in0` |
| Levers | `india.h`, `india.B`, `india.rho_h`, `india.sigma_h`, `india.pol_stress`, `india.h_crit`, `india.q_bar`, `india.g_h`, `india.g_z`, `india.q_min`, `india.q_max`, `india.ban_leak`, `india.f_bar`, `india.psi_B`, `india.f_max`, `india.c_f`, `india.p_rel`, `india.rupee`, `india.tau_bar`, `india.th_retal`, `india.tau_max`, `india.sigma_x`, `india.export_share`, `india.demand`, `india.f_export_pass`, `india.sigma_arb`, `india.arb_max`, `import.tariff`, `aid.food_share`, `rice.*`, `row.*` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| sim.m `india` | `h`, `B`, `z`, `ban`, `qmult`, `f`, `tau_x`, `landed` (read by `rice_legs` and the export side) |
| sim.m `rice_aid_q` | food aid this month (rice units) |
| DemandCore | `I_in` (India leg) and rest-of-world arrivals |
| Export side | `export_factor` (Armington cut on India-bound exports) |
| state.hist | `rice_in_prev`, `rice_bind`, `row_queue` |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `india.h` | 0.0 | log anomaly | policy | V3-50: canon path (dated; 1965-07 -0.18, 1966-07 -0.14) |
| `india.q_bar` | 1.35 | x cutover inflow | policy | V3-50: quota ceiling; cut 1964-11 (0.2) and 1965-11 (0.25) |
| `india.f_bar` | 0.0 | x | policy | V3-50: border friction; 0.5 from 1964-11 (Southern Zone closure) |
| `india.p_rel` | 1.0 | x cutover | policy | V3-50: India's rice price relative to cutover (estimate) |
| `india.rupee` | 1.0 | x | policy | V3-201: the rupee in KRs; 0.6347 from 1966-06 |
| `india.demand` | 1.0 | x | policy | V3-201: India's demand for Kerala exports; dated (1962-11 0.98, 1965-08 0.96) |
| `india.pol_stress` | 0.0 | x | policy | V3-50: political food stress, dated |
| `india.tau_bar` | 0.0 | share | policy | V3-50: baseline tariff on Kerala exports |
| `india.h_crit` | -0.12 | log anomaly | calibration | Neon round 2: drought-ban threshold |
| `india.g_h` | 2.5 | x | calibration | Neon round 2: quota response to harvest |
| `india.g_z` | 0.8 | x | calibration | Neon round 2: quota response to stress |
| `india.q_min` / `india.q_max` | 0.1 / 1.5 | x | calibration | Clamp bounds (Neon names the clamp, not the bounds) |
| `india.ban_leak` | 0.3 | share | calibration | V3-50: share of quota still crossing in a ban (estimate) |
| `india.c_f` | 0.15 | x | calibration | Neon round 2: border friction cost on landed price |
| `india.f_max` | 1.5 | x | calibration | V3-50: friction ceiling (estimate) |
| `india.f_export_pass` | 0.0 | share | calibration | V3-50: share of friction that also falls on exports to India |
| `india.sigma_x` | 1.8 | x | calibration | Neon round 2: Armington elasticity (1.2-3.0) |
| `india.sigma_arb` | 2.0 | x | calibration | V3-50: arbitrage elasticity (estimate) |
| `india.arb_max` | 3.0 | x | calibration | V3-50: arbitrage ceiling (estimate) |
| `india.th_retal` | 0.6 | x | calibration | Neon round 2: retaliation to Kerala's tariff (0.3-1.0) |
| `india.tau_max` | 0.6 | share | calibration | Neon round 2 guard rail |
| `india.rho_h` / `india.sigma_h` | 0.85 / 0.03 | AR(1) / log | calibration | Neon round 2 / estimate (ensemble only) |
| `india.export_share` | per sector list | share | calibration | V3-50: India-bound share of exports (plantations 0.55, coir 0.10, cashew 0.05 estimates) |
| `india.B`, `india.g_B`, `india.psi_B`, `india.th_B` | not in facts sheet | | | Read by the code; defaults not recorded in the facts sheet (not looked up) |
| `rice.cover_min` / `rice.import_speed` / `rice.import_floor` | 1.5 / 0.5 / 0.0 | months / share | policy / calibration | V3-113: rice import rules |
| `row.cap_share` / `row.cap_gain` / `row.cap_mult_max` / `row.prem_free` / `row.lag_months` / `row.parity_on` | 0.08 / 2.0 / 4.0 / 0.25 / 2 / 1 | various | calibration | V3-100: rest-of-world rice ceiling and lag |
| `aid.food_share` | 0.0 | share | policy | V3-103: food aid in kind, a share of cutover monthly demand |

## Calibration and data
The cutover values (`I0_in`, `phi_in0`, `Dm0`, `P_im_rice_rel`) are set by the demand and cutover calibration. The India harvest path (`india.h`) is an estimate from recalled all-India foodgrain output (89.4 Mt in 1964-65, 72.3 in 1965-66, 74.2 in 1966-67); the price path (`india.p_rel`) is an estimate of the all-India foodgrain wholesale rise (about +50 percent 1961-66, unverified). Neon round 2 gives the response parameters (`g_h`, `g_z`, `c_f`, `sigma_x`, `th_retal`, `h_crit`).

## Tests
Not determined from the facts sheet: no test files importing `india` are listed.

## Known faults, held items and policy decisions
- Policy decision: the 1964-65 and 1965-66 India events (Food Zone closure 1 Nov 1964, statutory rationing from 24 Oct 1965) are dated levers (`india.q_bar`, `india.f_bar`), not a war model (V3-201; user rule 2026-11-22).
- Policy decision: `india.demand` and `india.rupee` dated from 1962 and 1966 (V3-201; devaluation 6 June 1966).
- Held estimate: `india.p_rel`, `india.h`, `india.ban_leak`, `india.arb_max`, `india.f_max`, `india.sigma_arb`, `india.sigma_h` are estimates (V3-50), not verified against sources.
- Engine note: the facts sheet omits `india.B`, `india.g_B`, `india.psi_B` and `india.th_B` from its lever list although the code reads them (the lever index should be regenerated).
