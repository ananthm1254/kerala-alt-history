# infra_core (`sim/kerala_sim/core_v3/infra_core.py`)

**Switch:** `infra.on` (default 1; 0 = nothing computed or applied, and no `m["infra"]`). Other switches: `works.on` (opened works add MW), `infra.maint` (maintenance adequacy by asset; a policy lever).
**V3-n:** V3-104 (stocks, additions, constraints), V3-106 (irrigation path), V3-108 (outside additions), V3-110 (reporting). The facts sheet found no ASSUMPTIONS entries for V3-104, V3-108 or V3-110 (not checked further here). **Design source:** `collab/core-v3/GROWTH-3.md` section 3 (Neon round 9 A; Hydrogen round 9 for the 1961 series).

## Purpose
Holds Kerala's physical infrastructure as stocks (power, grid, roads, rail, ports, irrigation, piped water, telephones), adds to them from the Plan's completions in construction and transport, lets them wear out or be looked after, and turns them into constraints on output: power cuts on industry, irrigation on the rice crop and HYV adoption, and port congestion on exports. Each constraint is exactly neutral at the cutover, so the 1961 path is unchanged until a stock or a flow moves.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `mw` | MW installed hydro | installed capacity (cutover `infra.power.mw0`, 190 MW) |
| `grid` | index | grid stock (cutover 1.0) |
| `roads`, `surf` | km total, km surfaced | road length and surfaced km (cutover 30,000 km and 38%) |
| `rail` | route-km | rail (cutover 1,200 route-km) |
| `port` | units of cutover traffic | port capacity (cutover 1 / `port.u0`, i.e. 1.67) |
| `nia` | thousand ha | net irrigated area (cutover 377) |
| `wat` | MLD | piped water (cutover `water.cov0` x 135 l x population / 1e6) |
| `tel` | thousand lines | telephone lines (cutover 27) |
| `cond` | 8 vector, 0.5 to 1 | condition index by asset (`q`), falls with unmaintained use |
| `rain` | last 12 months | rain ratio (for hydro energy) |
| `e_sup0`, `ind0`, `pop0` | scalars | cutover supply over demand (`slack0`), electricity-using output and population |
| `h["infra_irr_rel"]` | index | irrigated area against its real path (for crop_core) |
| `h["infra_trade_real"]`, `h["infra_traffic0"]` | index, real traffic | port traffic against its base |

## Model
- Perpetual-inventory stocks with depreciation: `S_t = (1 - d_m) S_{t-1} + additions` (ad hoc, Neon round 9 A table).
- Maintenance penalty: `d_a = min(dep0 (1 + psi (1 - mu)^1.5), 0.95)`; `d_m = 1 - (1 - d_a)^(1/12)` (Neon A 6.1; exponent 1.5).
- Condition: `q_t = clip(q_{t-1} - alpha_deg (1 - mu), q_min, 1)` (ad hoc decay, no recovery; see Known faults).
- Cost-based additions: `units_j = add_j / cost_j`, with an escalating hydro supply curve `esc = 1 + cost_escal max(0, MW - MW0)/potential_MW` (Neon A 2.4, ad hoc).
- Power demand: Cobb-Douglas-type elasticities (`eps_dom`, `eps_ind`) times a trend `(1 + g_elec)^(n/12)` (ad hoc; GUESS elasticities).
- Firm hydro energy: `e_sup = slack0 (MW q/MW0) rain_f (1 - tdl)/(1 - tdl0)`, with `rain_f = mean(rain)^rain_elast` (Neon A 1.2; reservoir balance held).
- Transmission loss: `tdl = min(tdl_max, tdl0 + tdl_beta max(0, gl - 1) + tdl_cond (1 - q_grid))`, where `gl` is the load on the grid stock (ad hoc linear).
- Priority rationing (Neon A 3.5): `rho_dom = min(1, e_sup/e_dom)`; `rho_ind = clip(max(e_sup - rho_dom e_dom, 0)/e_ind, rho_min, 1)`; output factor `f_pow = 1 - omega (1 - rho_ind)` per sector.
- Irrigation: `irr_rel = clip(nia q_irr / (kha0 x irr_ref_t/irr_ref_cut), 0.2, 3)` (ad hoc clip).
- Port congestion: utilisation `u = trade_real / cap_eff`, `cap_eff = port q_ports min(hint^eps_hint, hint_max)`, `hint = (surf/surf0)^0.7 (rail/rail0)^0.3` (Cobb-Douglas hinterland, ad hoc); `f_port = clip(1 - loss max(0, u - u_free)/(1 - u_free), f_min, 1)` (M/M/1 queue of Neon A 3.5 reduced to a linear loss; source as stated in the lever notes).
- Water coverage: `cov = min(1, wat q 1e6 / (lpcd persons) (1 - loss (1 - q_w)))` (ad hoc).
- Telephone waiting list: `max(0, demand0 (Y/pop)^eps pop - 0.9 tel q)` (ad hoc; reporter).
- Electrification: `v = 1 - (1 - v0) exp(-rate max(0, grid/grid0 - 1))` (ad hoc saturation; reporter).

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once; only when `infra.on` is 1): the stocks are set to the cutover values above; `h["infra_irr_rel"] = 1`; `h["infra_nia_ref0"] = irr_ref at the cut`; the asset depreciation and `psi` read in; a stability assert (the worst monthly rate under 0.05 at mu = 0).

**Each month (`step`):**
1. Depreciation: `d_a` and `d_m` as above, from `dep0`, `psi` and `infra.maint` (mu, clipped to [0, 1]).
2. Condition: `q -= alpha_deg (1 - mu)`, clipped to [`q_min`, 1].
3. Wear: power and grid, rail, ports, irrigation, water, telecom multiplied by `(1 - d_m)`; roads total by `(1 - 0.5 d_m)`, surfaced km by `(1 - d_m)`.
4. Additions from the Plan: for each sector 8 (construction_utilities) and 9 (trade_transport) in `gate_compl_j`, `add += compl_s x plan_share x split_s` (`split8` or `split9`).
5. Units: `units = add / cost` (lakh at 1961 prices per unit: MW, 100 ckt-km, km, route-km, 100 kt a year, thousand ha, MLD, thousand lines). Power units are divided by `esc` instead.
6. Works' MW: for each work opened this month (`m["works"]["opened"]`), `units[power] += mw` (see Known faults).
7. Outside additions (V3-108): `ext/12` a share of each cutover stock (power, grid, rail, roads, ports, irrigation, water, telecom); their money is held, not posted.
8. Stock updates: `mw += units_power + ext_power mw0`; `grid += ext_grid grid0 + units_grid 100/unit_ckt_km`; `rail += ext_rail rail0 + units_rail`; `roads += (ext_roads + units_roads km_per_unit) roads0`, with `surf` rising by `surfaced_add`; `port += ext_ports/u0 + units_ports 100/traffic0_kt`; `nia`, `wat`, `tel` likewise.
9. Demand (monthly): `Y = sum(q_sa_ema)/sum(n0)`, `pop = persons/pop0`; `e_dom = dom_share pop (Y/pop)^eps_dom trend`; `e_ind = (1 - dom_share) ind^eps_ind trend`, with `ind` the omega-weighted output index.
10. Supply: `rain_f` (12-month mean rain ratio ^ `rain_elast`); `gl = e_dem / (grid/grid0 slack0)`; `tdl` as above; `e_sup` as above.
11. Rationing: `rho_dom`, `rho_ind`, `f_pow` as above. `f_pow` is published (`pow_mult`); production applies it (per the docstring).
12. Irrigation: `irr_rel` (published to `h["infra_irr_rel"]` for crop_core).
13. Ports: `u = h["infra_trade_real"]/cap_eff`; `f_port` (published; the docstring places its effect on market_trade export volume).
14. Reports: water coverage, telephone waiting, villages electrified, gwh a year (`mw x 8.76 x cf x q x rain_f`), roads, surfaced share, rail, port capacity, nia, tel lines, adds and units.
15. Publishes `m["infra"]` (mw, rho_ind, rho_dom, pow_mult, e_dem, e_sup, tdl, cut_index, gwh_year, roads_km, surfaced_share, rail_km, port_cap, port_util, f_port, nia, irr_rel, water_cov, tel_lines, tel_wait, villages_electrified, add, units, grid).

**After the month (`after`):** real traffic `tr = sum(X_s/p) + imports_total/(E import_world)`; `h["infra_trade_real"] = tr / h["infra_traffic0"]`, where `infra_traffic0` is set at the first month's traffic.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `gate_compl_j` (project gate) | completions by selling sector; only sectors 8 and 9 are used |
| `works` (works core) | `opened` ids this month and each work's `mw` (rows in `sim.works`) |
| `rain_ratio` | monthly rain ratio (12-month window) |
| `q_sa_ema` | sector output EMA |
| `state.cal["n0"]` | cutover sector output |
| `cells.persons`, `marks["pop_total"]` | population and cutover population |
| `p`, `X_s`, `imports_total`, `E`, `import_world` | prices, exports, imports (for port traffic) |
| `infra.*` | see Levers |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| production | `m["infra"]["pow_mult"]` (sector output factor from power cuts; per the docstring) |
| crop_core | `h["infra_irr_rel"]` (irrigation against path) |
| market_trade | `m["infra"]["f_port"]` (export volume factor; per the docstring) |
| reports | `m["infra"]` (full block: stocks, rho, tdl, units, adds) |
| held | water coverage (health reads it later: not wired), outside additions money (not posted) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `infra.on` | 1 | switch | policy | 1 = the infrastructure core runs |
| `infra.maint` | 1.0 each asset | share | policy | maintenance adequacy mu (1 = fully maintained) |
| `infra.split8` | [0.4, 0.1, 0, 0, 0, 0.25, 0.2, 0.05] | share | policy | split of sector 8 completions over the assets (Plan choice) |
| `infra.split9` | [0, 0, 0.5, 0.15, 0.3, 0, 0, 0.05] | share | policy | split of sector 9 completions (Plan choice) |
| `infra.ext` | [0.06, 0.05, 0.08, 0.003, 0.03, 0.02, 0.03, 0.06] | a year, share of stock | policy | outside additions (V3-108) |
| `infra.plan_share` | 0.8 | share | calibration | infrastructure proper share of sectors 8 and 9 completions (rest: housing and buildings; GUESS) |
| `infra.cost` | [18, 10, 1, 11.5, 57.5, 14, 5, 27.5] | lakh a unit | calibration | 1961 unit costs (roads a blend; GUESS) |
| `infra.cost_escal` | 0.8 | x | calibration | hydro supply curve slope (GUESS) |
| `infra.dep0` | [0.02, 0.03, 0.045, 0.025, 0.03, 0.035, 0.03, 0.05] | a year | calibration | annual depreciation by asset (Neon A table) |
| `infra.psi` | [2.0, 3.0, 5.0, 3.5, 3.0, 3.5, 3.5, 3.0] | x | calibration | under-maintenance penalty (Neon A table) |
| `infra.alpha_deg` | 0.003 each | a month | calibration | condition loss a month per unit of maintenance shortfall (GUESS) |
| `infra.q_min` | 0.5 each | index | calibration | condition floor |
| `infra.power.mw0` | 190 | MW | calibration | installed hydro at the cutover (Kerala 148 MW x 1.35; the legacy 116.5 MW firm is the legacy opening) |
| `infra.power.potential_mw` | 3250 | MW | calibration | technical potential (Neon A 2.4) |
| `infra.power.cf` | 0.45 | share | calibration | gross load factor |
| `infra.power.slack0` | 1.12 | index | calibration | firm energy over demand at the cutover |
| `infra.power.dom_share` | 0.35 | share | calibration | domestic and commercial share of demand (GUESS) |
| `infra.power.eps_dom`, `eps_ind` | 1.0, 1.0 | elasticity | calibration | demand elasticities (GUESS) |
| `infra.power.g_elec` | 0.045 | a year | calibration | electrification trend in demand (GUESS) |
| `infra.power.omega` | by sector (electricity-dependent share) | share | calibration | Neon A 3.1 by sector (heavy 0.85-0.95; traditional 0.1-0.25) |
| `infra.power.rain_elast` | 0.4 | elasticity | calibration | hydro energy against rain (GUESS) |
| `infra.power.tdl`, `tdl_beta`, `tdl_cond`, `tdl_max` | 0.18, 0.5, 0.3, 0.45 | share | calibration | transmission loss and its drivers (GUESS, Neon 6.1 cap) |
| `infra.power.rho_min` | 0.4 | share | calibration | floor of the industry supply ratio (policy floor) |
| `infra.grid.idx0`, `slack0`, `unit_ckt_km` | 1.0, 1.15, 30,000 | index, index, ckt-km | calibration | grid stock, slack, circuit-km per index point (GUESS) |
| `infra.roads.km0`, `surfaced0`, `surfaced_add`, `km_per_unit` | 30,000, 0.38, 0.55, 1.0 | km, share, share, km | calibration | road stock and surfacing (Neon A 5; GUESS for surfaced_add) |
| `infra.rail.km0` | 1,200 | km | calibration | rail route-km (ESTIMATE, no source) |
| `infra.port.u0`, `u_free`, `loss`, `f_min`, `eps_hint`, `hint_max`, `traffic0_kt` | 0.6, 0.85, 0.5, 0.6, 0.3, 1.3, 1600 | share, share, share, share, elasticity, x, kt | calibration | port utilisation, congestion and hinterland (GUESS; traffic ESTIMATE) |
| `infra.irr_ref` | 1.0 (1962), 1.07 (1966), 1.18 (1971), 1.06 (1976), 0.93 (1981), 1.1 (1986) | index | calibration | dated real path of net irrigated area (Neon A section 5 data) |
| `infra.irrig.kha0` | 377 | thousand ha | calibration | irrigated area at the cutover (Neon A 365 to 390) |
| `infra.water.cov0`, `lpcd`, `loss` | 0.18, 135, 0.3 | share, litres, share | calibration | piped water (GUESS; health not yet reading it) |
| `infra.tel.k0`, `demand0`, `eps` | 27, 24, 1.2 | thousand, thousand, elasticity | calibration | telephone lines and demand (ESTIMATE, GUESS) |
| `infra.elec.v0`, `rate` | 0.46, 0.8 | share, x | calibration | villages electrified (reporter; GUESS rate) |
| `works.on` | 1 | 0/1 | policy | opened works add MW here |
| `works.pace` | 1.0 | x | policy | (works progress; affects when MW opens) |

## Calibration and data
- 1961 seeds: the legacy opening (`development.power` 116.5 MW firm) and the Kerala 1961 series of Neon round 9 A and Hydrogen round 9, scaled to the 1.35x polity.
- Power: 148 MW installed in 1960-61 x 1.35 = 190 MW (Neon A section 5 gives 185 to 200); `potential_mw` 3,100 to 3,400 in Neon A 2.4 (3,250 used).
- Roads: Neon A section 5, 29,500 to 32,000 km for the polity (30,000 used). Surfaced share 37 to 40%.
- Irrigation: Neon A 365 to 390 thousand ha (377 used); the legacy 110,704 acres counts only the Plan-built part. The dated real path from Neon A section 5 (256, 302, 238 and 333 thousand ha in 1960-61, 1970-71, 1980-81 and 199x; the facts sheet truncates the last year).
- Rail (1,200 route-km) and telephones (27 thousand lines) are ESTIMATES (Kerala 900 and 20 thousand, times 1.35).
- Ports: Cochin about 1.2 Mt in 1961 x 1.35 gives 1,600 kt (ESTIMATE).
- GUESS values: the unit costs, `cost_escal`, the power demand elasticities, `tdl` terms, `irr` clip, `eps_hint`, water and telephone demand, `plan_share`, `alpha_deg`.

## Tests
- The facts sheet lists no test importing `infra_core.py`. The module asserts the monthly depreciation bound at calibration (line 68). Tests: none recorded.

## Known faults, held items and policy decisions
- **Engine fault (condition never recovers):** `cond` only falls (line 85) and additions do not restore it. Under a maintenance shortfall (`infra.maint` below 1) the loss is permanent, and new assets enter at the same condition. At the default `mu` of 1 the condition does not move. Decide how new assets reset condition.
- **Engine fault (no Plan additions when the gate is off):** additions come from `m["gate_compl_j"]` (line 93). The project gate writes that key only when `gate.on` is 1, so on the flow path (`gate.on` 0) infrastructure gets no Plan additions at all. Confirm on the flow path or wire the flow's completions by sector.
- **Conflict (works' hydro MW):** `works.py`'s docstring says the Neriamangalam 45 MW is held, but this core adds each opened work's `mw` (lines 99 to 103). The register gives `power_mw: 45.0` for `hydro_neriamangalam` (`sim/params/projects.yaml`, line 77). So the 45 MW is applied here at the opening month. Decide whether it should be (a policy decision with a canon effect) and correct the works docstring or this line.
- **Bug (minor):** the port traffic base `h["infra_traffic0"]` is the first month's traffic, not the cutover traffic (`traffic0_kt`, 1,600 kt, is used only for unit conversion). So `trade_real` is 1 only at month 1 and the congestion is measured from there.
- **Policy decision:** `infra.power.rho_min` (0.4 floor) and the irrigation clip (0.2 to 3.0) are ad hoc floors; the Neon anchors (formal cuts reach 100%) are not reached.
- **Held:** outside additions (`infra.ext`) are published, not posted; water coverage is not read by health; telephone waiting and villages electrified are reports only.
- **G4 (open, V3-1962-PLAN section 4):** the Plan's capital reaches infrastructure only as completions in sectors 8 and 9 (80% through `plan_share`, split by `split8` and `split9`). Plan spending in other sectors builds no infrastructure here, and the 20% housing share is not posted to any stock. Sector capacity from Plan spending is not built by this core either; see the works and project gate pages.
- **Check:** `pow_mult`, `f_port` and `irr_rel` consumers (production, market_trade, crop_core) were not verified in this pass; the docstring is the source for them.
