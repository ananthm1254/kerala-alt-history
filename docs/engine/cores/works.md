# works_core (`sim/kerala_sim/core_v3/works.py`)

**Switch:** `works.on` (default 1; 0 stops the works pipeline and publishes zeros, but the TFP and exporter steps still run; see Known faults). **Gate:** `gate.on` sets the speed `v` the works follow.
**V3-n:** V3-88 (the named works), V3-90 (productivity of the demand-led sectors), V3-91 (exporter mass), V3-95 (FDI term in catch-up). **Design source:** none named in the code beyond V3-88, V3-90 and V3-91; the exporter margin cites Neon round 10 section 1.

## Purpose
Carries the Second Plan's named works that were under construction at the cutover (electric steel, Walayar cement, light engineering, the Cochin export processing zone, the Alupuram smelter enlargement, the Neriamangalam hydro scheme) across the cut as a project pipeline. Their completion adds capacity and demand to modern manufacturing, replaces imports, and opens an export line. The module also holds two growth channels for the demand-led sectors: the productivity level (catch-up, learning by doing, stock of finished projects) and the exporter mass.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `rows` | list of dicts, one per work | id, kind, `remaining` (months), `out_lakh_pa`, `ramp` (months), `jobs`, `export_share`, `mw`, `cost_actual`, `start`; plus `done` (months of progress) and `age` (None until open, then months since opening) |
| `prev_out`, `prev_epz` | Rs lakh a month | last month's works output and export-zone output, for the capacity change |
| `lnA` | 5 vector | log productivity of other_traditional, modern_mfg, construction_utilities, trade_transport, finance_realestate (sectors 6 to 10) |
| `q_prev` | 5 vector | last month's sector output, for the Verdoorn growth term |
| `N` | 13 vector | exporter mass by sector (used for other_traditional and modern_mfg, sectors 6 and 7) |
| `log` | list of (label, id) | opening record |

## Model
- Project pipeline with gestation: each work is a fixed remaining-months count drawn down at the gate's speed `v`; linear ramp to full run over its own ramp months (ad hoc; the engine's only gestation mechanism).
- Cost overruns: none modelled. `cost_actual` is loaded from the register but not read in `step`.
- Nelson-Phelps logistic catch-up (`logi`): productivity gap closes at a rate proportional to the remaining gap share `(1 - ratio) ratio`, with the literacy ratio as a multiplier. Source: the docstring of `_tfp`.
- Kaldor-Verdoorn learning by doing (`verd`): output growth times a sector coefficient.
- Stock of finished Plan projects: `K^eps_K` enters the productivity level (`_tfp`), with `K` the project gate's finished-capital index.
- Extensive-margin exporter entry with sunk-cost hysteresis (`_exporters`): normal-CDF probit entry `Phi` on the real exchange rate, exit hazard when the margin is negative. Source: Neon round 10 section 1.

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once): the rows come from `load_works(cut)`, which reads the approved World's development register at the cut (status "building" and a total month count) and caches the result at `core_v3_out/works_<cut>.pkl`. Each row starts with `done = 0`, `age = None`. `lnA = 0`, `N = growth.N0` in every sector.

**Productivity (`_tfp`, every month):**
1. Ratio to frontier: `ratio = clip(growth.ratio0 x exp(lnA - growth.frontier_g x n/12), 1e-3, 0.999)`, with `n` the month count.
2. Output growth of the five sectors against last month, annualised and clipped to [0, 0.15]: `gY`.
3. Verdoorn term `verd = growth.verdoorn x gY`.
4. Logistic catch-up `logi = (growth.alpha_H + growth.alpha_fdi x fdi_gdp) x lit x (1 - ratio) x ratio` (`lit` = `lit_scale`, the literacy ratio; `fdi_gdp` is the held FDI share, V3-95).
5. `lnA += (growth.g_inn + logi + verd) / 12`.
6. `tfp = exp(lnA + growth.eps_K x ln K)` for sectors 6 to 10, with `K` the gate's finished-capital index (1 if `gate.on` is 0). Published as `growth_tfp`; the pricing core reads it the next month as a lower unit cost.

**Exporters (`_exporters`, every month, sectors 6 and 7):**
7. Real exchange rate times the subsidy: `lq = ln(rer_q x (1 + export.subsidy_j))`.
8. Sunk cost `F = growth.F0 x exp(-growth.theta_epz)` once an export processing zone (kind "estate") is open, else `F0`.
9. `phi = Phi((lq - F)/growth.sigma_F)`; `N += growth.entry_eta x (1 - N) x phi - growth.exit_delta x N x 1[lq < 0]`; clipped to [0.02, 1]. Published as `exporters`.

**The works (`step`, every month, only when `works.on` > 0):**
10. Speed `v = gate.v` (1 if `gate.on` is 0) times `works.pace`.
11. Unopened work: `done += v`; it opens (`age = 0`) when `done >= remaining`. Otherwise it is counted as building.
12. Open work: `age += 1`; ramp `r = min(1, (age + 1)/ramp_months)`.
13. The export zone (kind "estate"): `epz_m = works.epz_export_lakh/12 x min(1, (age + 1)/works.epz_ramp)`; it adds no output to `out_m`.
14. Other works: `o = out_lakh_pa/12 x r`; `out_m += o`; `exp_m += o x export_share`.
15. Domestic part `dom_m = out_m - exp_m`.
16. Capacity (modern manufacturing, sector 7): `cap_7 += ((out_m + epz_m) - (last month's out + epz)) / uref_7`.
17. Demand: `works_Nom_7 = dom_m x p_7`; exports `works_X = (exp_m + epz_m) x p_7`.
18. Import substitution: `works_Msub = works.import_subst x dom_m x p_7`.
19. Jobs: `sum(jobs x r)` over open, non-zone works.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| World register (`load_works`) | the building works at the cut: status, months done and total, cost, start label |
| `sim/params/projects.yaml` | output, ramp months, jobs, export share, MW per work (read at load) |
| `gate` (project gate) | `m["gate"]["v"]` (speed), `gate.on`, `state.cal["gate"]["K"]` |
| `p` | sector prices (`p_7`) |
| `rer_q` | real exchange rate (`state.hist`) |
| `fdi_gdp`, `q_sa_ema`, `lit_scale` | FDI share, sector output, literacy ratio |
| `state.cal["uref"]` | the sector's utilisation norm (capacity conversion) |
| levers | `works.*`, `growth.*`, `export.subsidy` (see Levers) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `sim.m["works"]` | `out_m`, `epz_m`, `opened` (ids opened this month), `building` (count), `jobs` |
| `sim.m["works_Nom"]` | domestic sales of the works' output, sector 7 (nominal) |
| `sim.m["works_X"]` | export sales of the works and zone (nominal) |
| `sim.m["works_Msub"]` | import substitution (nominal) |
| `sim.m["growth_tfp"]` | productivity by sector, sectors 6 to 10 (read by pricing next month) |
| `sim.m["exporters"]` | exporter mass, sectors 6 and 7 |
| `sec.cap[7]` | modern manufacturing capacity (change in full-run output over `uref`) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `works.on` | 1 | 0/1 | policy | 1 = the named works run |
| `works.pace` | 1.0 | x | policy | works progress as a multiple of the gate's speed |
| `works.epz_export_lakh` | 100.0 | lakh a year | calibration | export zone's full-run exports (GUESS) |
| `works.epz_ramp` | 36.0 | months | calibration | zone ramp to full run (GUESS) |
| `works.import_subst` | 0.5 | share | calibration | share of domestic sales that replaces imports (GUESS) |
| `gate.on` | 1 | switch | policy | sets whether `v` and `K` come from the gate |
| `export.subsidy` | 0 (13 sectors) | share | policy | export subsidy by sector; raises `q_eff` in `_exporters` |
| `growth.alpha_fdi` | 0.3 | x | calibration | FDI term in catch-up (V3-95) |
| `growth.entry_eta` | 0.0275 | a month | calibration | exporter entry hazard |
| `growth.exit_delta` | 0.01 | a month | calibration | exporter exit hazard when the margin is negative |
| `growth.frontier_g` | 0.0175 | a year | calibration | frontier productivity growth |
| `growth.g_inn` | 0.003 | a year | calibration | own-innovation growth of productivity |
| `growth.ratio0` | 0.35 | ratio | calibration | productivity over the frontier at the cutover |
| `growth.theta_epz` | 0.5 | x | calibration | cut in sunk entry cost once the zone is open |
| `growth.verdoorn` | [0, 0.375, 0, 0, 0] | x | calibration | Verdoorn coefficient by sector (6 to 10) |
| `growth.alpha_H`, `growth.eps_K`, `growth.F0`, `growth.sigma_F`, `growth.N0` | not in this facts sheet | various | calibration | read by the code; value not captured here |

## Calibration and data
- The six works and their 1961-12 status come from the approved World's development register (`development.state["projects"]`) at the cut. Output, ramp, jobs, export share and MW per work come from `sim/params/projects.yaml`.
- The Neriamangalam hydro's 45 MW (`power_mw: 45.0` in `sim/params/projects.yaml`) is held by this module's docstring, but `infra_core` adds each opened work's `mw` to installed power (infra_core.py lines 99-103). So the MW is applied in the month the work opens. See the infra page.
- GUESS values: `works.epz_export_lakh`, `works.epz_ramp`, `works.import_subst`, `growth.ratio0`, `growth.g_inn`, `growth.theta_epz`, the exporter hazards (Neon ranges, mid-points).

## Tests
- The facts sheet lists no test importing `works.py`. Tests: none recorded.

## Known faults, held items and policy decisions
- **Bug (to confirm):** the docstring says `works.on` 0 is "nothing", but `step` runs `_tfp` and `_exporters` before the `works.on` check. With the switch off, `growth_tfp` and `exporters` still move (the catch-up and exporter margin are not switched off). Check against the off path before changing.
- **Bug (minor):** `cost_actual` is loaded into each row and never used. No cost overrun is modelled.
- **Engine fault G4 (open, V3-1962-PLAN section 4):** the Plan's capital does not build sector capacity. In this core, only the named works add capacity (modern manufacturing, through `cap_7`). The generic Plan spending reaches production only as investment input (`gate_compl_real` from `project_gate`), and sector capacity from Plan spending is not built by this core. The plan document names G4 without a design; the link is not settled here.
- **Conflict:** the hydro 45 MW is "held" in this docstring but applied by `infra_core` at opening (see Calibration). Decide and align the two (a policy decision with a canon effect).
- **Policy decision:** `works.pace`, `export.subsidy` and the dated sector coefficients are user-facing levers. `works.epz_export_lakh` (100 lakh a year) is a GUESS that canon may want to set.
