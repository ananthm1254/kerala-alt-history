# project_gate_core (`sim/kerala_sim/core_v3/project_gate.py`)

**Switch:** `gate.on` (default 1; 0 = the Plan spends its budget as a flow, the old rule, and the gate writes nothing). **Gate speed:** the result `gate.v` is read by `works_core` and the Plan's completions by `infra_core`.
**V3-n:** V3-55 (the register and the 29 `gate.*` levers), V3-89 (the Plan's mix may change at the next plan), V3-92 (smooth FX factor), V3-104 (completions by selling sector, for the infrastructure core). **Design source:** Neon round 2 section 1.

## Purpose
Puts the Plan's capital spending through a project register, so that spending is a pipeline of projects with build times, not a flow of money. Projects are admitted when foreign exchange, skilled labour, the treasury's deposits and the Plan's priorities allow, and they progress at a speed set by the tightest constraint. The gate delays and withholds spending; it does not finance it. Completed projects form the finished-capital stock and the operating labour demand, and the skilled-labour stocks (engineers, technicians, skilled workers) respond to graduation, attrition and Gulf emigration.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `J`, `a` | sector indices, shares | Plan sectors (`alloc_p` > 0) and their budget shares |
| `T` | dict sector to months | build time per sector (`gate.build_months`) |
| `coh[j]` | lists `p`, `wip`, `moth` | active cohorts: progress (0-1), real spending to date (lakh), mothballed flag |
| `queue[j]` | count | cohorts waiting for admission (capped at `T`) |
| `fx_share` | share | imported share of capital spending at the cutover (machinery imports over capital spending), derived |
| `N`, `N0` | 3 vector (E, T, S) | skilled stocks now and at the cutover |
| `mix` | 3 vector | construction labour per lakh of real spending |
| `Lop0` | 3 vector | operating labour at the cutover (`op_share0` x `N0`) |
| `ring[i]` | lists of `tau_i` months | graduation pipeline per grade |
| `M_abroad` | 3 vector | emigrant stock |
| `K` | index | finished-capital stock (1 = the cutover) |
| `compl0` | lakh a month | cutover completions (`Plan0`) |
| `dm` | rate a month | attrition of skilled stocks |
| `freeze` | bool | zombie freeze (Schmitt trigger on the tightest speed ratio) |
| `gate_unspent` (hist) | lakh | budget not spent in the month |

## Model
- Project pipeline with build times: each cohort is a 1/T share of a sector's budget, advanced by `v/T` a month and completed at `p = 1` (a lag of T months at full speed). Source: Neon round 2 section 1.
- Speed as a minimum of constraint ratios (ad hoc `min`, a Leontief-type bottleneck): `v = min(rho_fx, rho_L, rho_fin)`.
- Smooth FX factor (V3-92): a linear headroom ratio with a floor, `rho_fx = fx_min + (1 - fx_min) min(1, R_free / (fx_slope x fxd))` (ad hoc).
- Cost of delay (`alpha_oh`, `alpha_moth`): a delayed project still burns an overhead share of its local spending (ad hoc, Neon 0.25).
- Stock-flow of finished capital with depreciation (perpetual inventory): `K_{t+1} = (1 - dk) K_t + dk compl_t / compl0`.
- Skills: stock-flow with lagged graduation (pipeline of `tau_i` months), attrition, return migration, and emigration as a power law in the wage ratio (`gate.gamma_emig`, Neon 1.2) with a drain cap (`gate.drain_cap`, Neon 2% of the stock, a monthly ceiling).
- Admission: a score-ranked queue with an FX commitment cap (`phi_fx` x free reserves). Score is linear (ad hoc weights `w_*`).
- Zombie freeze: hysteresis (lower trigger `zombie_lo`, release `zombie_hi`); the lower-scoring half of sectors is mothballed while frozen (ad hoc).

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once): the cohorts are seeded with k = 1 .. T-1 months of work done, WIP `k/T x a_j x Plan0`, so at speed 1 the 1962 spending and the kernel input are unchanged. `N0 = (1 + skill_slack) x D0 / (1 - op_share0)`, with `D0 = mix x Plan0`. `fx_share = M0_machinery / (I_hh0 + Plan0 + M0_machinery)`. The graduation rings start at `dm x N0`.

**Each month (`step`, returns at once when `gate.on` is 0):**
1. Budget `B = m["Plan"]` (the Plan's flow, financed as before); deflator `defl = cpi_hist[-1] / cpi_ref`.
2. Free reserves: `R_free = max(0, reserves - ref x imp)`, `imp` = 12-month mean imports, `ref = rbk.reserve_floor_months + gate.fx_margin` (smooth) or `rbk.cover_halt` (old).
3. Committed FX: `fxd = fx_share x B x sum_j a_j x (active cohorts of j / T_j)` (mothballed cohorts excluded).
4. FX factor: smooth (`gate.fx_mode` = 1) `rho_fx = fx_min + (1 - fx_min) min(1, R_free/(fx_slope x fxd))`; old `rho_fx = min(1, R_free/(fx_horizon x fxd))`.
5. Labour factor per grade: `S_L = max(N - Lop0 K, 0)`, `D_L = mix x B/defl`, `rho_L,E = min(1, S_L/D_L)`.
6. Treasury factor: `rho_fin = min(1, deposits / (fin_months x B))`.
7. Speed `v = clip(min(rho_fx, min_E rho_L, rho_fin), 0, 1)`. Published as `gate.v`.
8. Zombie freeze: set when `min ratio < zombie_lo`; released when `>= zombie_hi`.
9. Queue: each sector gains one cohort a month, capped at `T_j`.
10. Admission (not frozen): sectors in descending score `S_j = w_plan a_j + w_gap max(0, u_j - u_star) + w_pol pol_j - w_fx (fx_share B a_j/T_j)/R_free`; a queued cohort is admitted while `fxd + add <= phi_fx R_free`, with `add = fx_share B a_j/T_j`.
11. Frozen: no admissions; the lower-scoring half of sectors (by `len(J)//2`) is mothballed.
12. Spending per active cohort: `sp = B a_j / T_j x (alpha_moth if mothballed else alpha_oh + (1 - alpha_oh) v)`; WIP `w += sp / defl`.
13. Progress: `p += v/T_j` unless mothballed; completion at `p >= 1`, then the cohort's WIP is added to completions `compl` (by sector in `compl_j`).
14. Unspent budget: `B - sum(sp)` stays in the treasury.
15. Finished capital (monthly): `dk = (1 + dep_rate)^(1/12) - 1`; `K = K (1 - dk) + dk compl / compl0`.
16. Skills: enrolment `enrol_i = dm N0_i (1 + enrol_growth)^(n/12)`, graduates `grad_i` = enrolment `tau_i` months earlier.
17. Emigration: `emig = theta_gulf x mu_emig x N x max(0, gulf_wage_ratio - gulf_rbar)^gamma_emig`, capped at `drain_cap x N`; return `ret = return_rate/12 x M_abroad`.
18. Stocks: `N = (1 - dm) N + grad + ret - emig`; `M_abroad += emig - ret`.
19. Operating labour cap: `op_cap = min_E min(1, N_E / (Lop0_E K))` (reporter).
20. Publishes `m["gate"]` (v, rho_fx, rho_L, rho_fin, R_free, committed FX, freeze, admitted, active, spent, unspent, compl_real, K, N, op_cap, queue), `m["Plan"]` = spent, `m["Plan_budget"]`, `m["gate_compl_real"]`, `m["gate_defl"]`, `m["gate_compl_j"]`.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `fiscal.plan` | `m["Plan"]` (the Plan's budget for the month) |
| `state.cal` | `alloc_p`, `Plan0`, `M0`, `I_hh0`, `cpi_ref` |
| `state.hist` | `cpi_hist`, `imports_hist`, `fx_reserves` (ledger), deposits (`gov` ledger) |
| `m["u_gate"]` or `sec.util` | sector utilisation (admission score) |
| `gate.pol_boost` | political boost by sector |
| `gate.theta_gulf`, `gate.mu_emig` and the rest of `gate.*` | see Levers |
| `rbk.reserve_floor_months`, `rbk.cover_halt` | reserve floor and halt line |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `works_core` | `m["gate"]["v"]` (speed) |
| production kernel | `m["gate_compl_real"]` (completions, real; replaces the month's Plan spending as the investment input) |
| `infra_core` | `m["gate_compl_j"]` (completions by selling sector; the 8th and 9th sectors feed infrastructure) |
| `market_trade` | the FX part of the Plan (capital-import demand that follows the construction demand; the gate reports the committed FX) |
| `fiscal` (treasury) | `m["Plan"]` = spent; the unspent stays in the treasury |
| skilled-labour users (not checked here) | `state.cal["gate"]["N"]` (skilled stocks) |
| reports | `m["gate"]` block, `h["gate_unspent"]` |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `gate.on` | 1 | switch | policy | 1 = the register; 0 = flow |
| `gate.build_months` | [0,0,0,0,0,36,24,48,48,24,24,0,0] | months | calibration | build time by sector (estimate) |
| `gate.dep_rate` | 0.04 | a year | calibration | depreciation of finished capital (estimate) |
| `gate.alpha_oh` | 0.25 | share | calibration | overhead burnt while delayed (Neon 0.25) |
| `gate.alpha_moth` | 0.05 | share | calibration | overhead of a mothballed project (Neon 0.05) |
| `gate.phi_fx` | 0.08 | share | calibration | largest committed FX a month as a share of free reserves (Neon 0.08) |
| `gate.fx_mode` | 1 | 0/1 | policy | smooth FX factor (V3-92) |
| `gate.fx_min`, `gate.fx_slope` | 0.35, 6 | share, months | calibration | smooth FX floor and slope (GUESS) |
| `gate.fx_horizon` | 12 | months | calibration | old FX factor horizon (estimate) |
| `gate.fx_margin` | 0.5 | months of imports | policy | reserve margin above the floor (GUESS) |
| `gate.fin_months` | 1.0 | months | calibration | deposits cover of the Plan (estimate) |
| `gate.labour_mix` | [0.05, 0.15, 0.8] | share | calibration | construction labour by grade (estimate) |
| `gate.op_share0` | 0.6 | share | calibration | share of skilled stock in operation at the cutover (estimate) |
| `gate.skill_slack` | 0.3 | share | calibration | skilled labour slack at the cutover (estimate) |
| `gate.tau_months` | [48, 24, 12] | months | calibration | graduation lags (Neon) |
| `gate.attrition` | 0.03 | a year | calibration | attrition of skilled stocks (Neon 3%) |
| `gate.enrol_growth` | 0.03 | a year | policy | training enrolment growth (estimate) |
| `gate.theta_gulf` | 0 | x | policy | Gulf emigration intensity; 0 before 1973 |
| `gate.mu_emig`, `gate.gamma_emig` | 0.005, 1.2 | x, elasticity | calibration | emigration scale and elasticity (Neon, estimate) |
| `gate.gulf_wage_ratio`, `gate.gulf_rbar` | 3.0, 2.0 | x | calibration | Gulf wage and threshold ratio (estimate) |
| `gate.drain_cap` | 0.02 | share | calibration | largest emigration a month as a share of the stock (Neon 2%) |
| `gate.return_rate` | 0.1 | a year | calibration | return rate of emigrants (Neon 10%) |
| `gate.u_star` | 0.85 | share | calibration | utilisation above which a sector gains priority |
| `gate.w_plan`, `gate.w_gap`, `gate.w_fx`, `gate.w_pol` | 1.0, 0.5, 1.0, 1.0 | x | calibration | admission score weights |
| `gate.pol_boost` | 0 by sector | x | policy | political boost (Acts or steering) |
| `gate.zombie_lo`, `gate.zombie_hi` | 0.5, 0.7 | share | calibration | freeze trigger and release (Neon) |
| `rbk.reserve_floor_months`, `rbk.cover_halt` | 1.0 months, 2.5 months | months | policy | reserve floor and halt line (the RBK's levers) |

## Calibration and data
- The 1961 cutover: Plan budget (`Plan0`), the Plan's sector mix (`alloc_p`), machinery imports (`M0`), household investment (`I_hh0`) and the CPI reference, all from the cutover state.
- Estimates (no Kerala series for 1961): `skill_slack`, `op_share0`, `labour_mix`, `build_months`, `dep_rate`, `fin_months`, `enrol_growth`, Gulf parameters. Neon values for `alpha_oh`, `alpha_moth`, `phi_fx`, `attrition`, `tau_months`, `drain_cap`, `return_rate`, `gamma_emig`, `zombie_lo`, `zombie_hi`.
- Gulf emigration is zero before 1973 (`theta_gulf` = 0) per Hydrogen round 2.

## Tests
- The facts sheet lists no test importing `project_gate.py`. Tests: none recorded.

## Known faults, held items and policy decisions
- **Engine fault (minor):** the depreciation step uses `dk = (1 + dep_rate)^(1/12) - 1`, the growth form. `infra_core` uses the decay form `1 - (1 - d)^(1/12)`. At 4% the two differ by about 0.00007 a month. Align when next touched.
- **Engine fault G4 (open, V3-1962-PLAN section 4):** the Plan's capital does not build sector capacity. Here the completions go to production only as investment input (`gate_compl_real`) and to `infra_core` by sector (`gate_compl_j`); sector capacity is not raised by the Plan's spending. The plan document names G4 without a design; the link is not settled here.
- **Bug (to confirm):** `gate.on` 0 returns before writing anything, so `gate_compl_j` and `m["gate"]` are absent in the flow path. `infra_core` reads `gate_compl_j`; whether it handles the absence is not checked here.
- **Policy decision:** `gate.pol_boost`, `gate.fx_mode`, `gate.theta_gulf` (0 before 1973; the Gulf path is a canon-facing choice) and the RBK levers feeding `R_free`.
- **Held:** the cost overrun is not a separate term; delay is the only cost (the overhead burn, `alpha_oh`).
- **Guess values:** see Calibration.
