# prod_core (`sim/kerala_sim/core_v3/prod_core.py`)

**Switch:** always on (no `.on` lever). The kernel is run every December; `prod.trend_ex_rice` chooses whether the rice sector is left out of the trend it reads.
**V3 numbers:** V3-39 (growth step: the wrapped prod kernel), V3-49 (growth loop: 12-month EMA trend), V3-59 (`prod.trend_ex_rice`, rice out of the trend), V3-247 (kernel displaced workers, read by households' January mobility). **Design source:** `prod_core.py` docstring (V3-39); the legacy World prod kernel (`kerala_sim.prod.kernel`), not re-specified here.

## Purpose
Gives the v3 economy its annual growth path for capacity. It wraps the World's own production kernel, a legacy annual engine whose state is cached at the 1961-12 cutover, and feeds it the v3 year's real growth, investment share, workers, sector value-added and employment shares, wage level and price level. The kernel's real value added by sector then turns into a monthly capacity growth rate for the supply-led sectors for the next year. It sets how fast supply can grow, not how much is produced in a given month (that is `production_core` and `market_trade`).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.st`, `self.twin` | kernel state objects | the live kernel state and a frozen twin (run with `frozen: True` for comparison) |
| `self.real_idx` | index | kernel real index, compounded each December by `g_real` |
| `self.q_prev` | lakh Rs real | last December's trend `q_ema`, base for the next growth rate (None in 1962) |
| `self._y` | dict | the year's accumulators: `q`, `I`, `out_s` (13,), `L` (13,), `gdp`, `cpi`, `E`, `n` |
| `self.q_prev_raw` | lakh Rs real | last year's raw real output total (for the record only) |
| `h["q_ema"]` | lakh Rs real | 12-month EMA of monthly real output (rice optionally excluded) |
| `h["prod_gm"]` | (13,) monthly rate | monthly capacity growth for each sector, read by `market_trade` (zero where `cal.q0` is zero) |
| `h["va_cur"]` | (13,) | kernel real value added by sector, this year (base for next year's ratio) |
| `h["prod_idx"]`, `h["prod_g_year"]`, `h["real_growth_actual"]` | lists / dict | kernel index path, sector growth ratios by year, raw annual real growth (record) |
| `h["prod_disp"]` | dict | kernel displaced workers by division (thousands) and the year's mean workers (V3-247) |

## Model
- **Trend-driven growth input (ad hoc rule).** The kernel is fed a real growth rate taken from the change of a 12-month EMA of monthly real output, not from the year's raw total (V3-49). Partial-adjustment EMA with weight 1/12.
- **Sector value-added growth ratio (ad hoc rule).** `g_s = va_s(Y) / va_s(Y-1)`, clipped to [0.8, 1.25], converted to a monthly rate `g_s^(1/12) - 1`. This is a geometric-interpolation rule that spreads an annual ratio over twelve months.
- **Legacy production kernel (wrapped, not re-specified here).** The World's `kernel.step` (`kerala_sim.prod.kernel`) carries the establishments-by-technique and employment state. Its equations and parameters sit in the legacy prod lever file (`catalog.load_params`), not in `sim/policy/params/core_v3.yaml`; they were not read in this pass.

## How it works (each month; yearly steps marked)
1. **Accumulate (monthly, `step`).** `qt = sum(q) - q[0] * [prod.trend_ex_rice > 0]` (V3-59). The EMA: `q_ema_t = q_ema_{t-1} + (qt - q_ema_{t-1}) / 12`. Also sums `q`, `I_real`, `out`, `L_s`, `gdp`, `cpi`, employed cells, and counts months.
2. **Stop unless December** (`s.label[5:7] == "12"`). Other months end here.
3. **Yearly real growth (December).**
   - 1962 (first year, `q_prev` None): `g_real` = legacy 1961 real growth, `y1961.real_growth_pct / 100` (1.45 percent, V3-49).
   - Later years: `g_real = clip(q_ema / q_prev - 1, -0.05, 0.08)`.
   - `real_idx *= (1 + g_real)`; `q_prev = q_ema`.
4. **Build kernel inputs (`world_inputs`).** Annual record `yy` is the legacy 1961 record updated with: `gdp_crore = gdp / 100`; `real_growth_pct = 100 * g_real`; `workers_k = E / n / 1000`; `investment_share = I / q_year` (real investment over real output); `cpi = base_cpi * (mean cpi / cpi_ref)`; sector shares `va_s = 100 * out_s / sum(out_s)` and `emp_s = 100 * L_s / sum(L_s)`; `rev_spend_gdp_pct` = last 12 months' fiscal spend over GDP (fallback to the legacy value). Then `inp["wage_index"] = wage1961 * wi`, and `inp["p_border"]` = the economy sector's price level.
5. **Kernel step (December).** `st, out = kernel.step(st, cat, par, inp)`; the frozen twin is stepped with the same inputs and `frozen: True`.
6. **Sector growth (December).** `va` = kernel `va_real_s`; `g_s = va_s / prev_s` (prev = last year's `va_cur`, or the 1961 cutover value in 1962); clipped to [0.8, 1.25] inside the monthly rate. `prod_gm_s = g_s^(1/12) - 1` where `cal.q0 > 0`, else 0. This is the capacity driver `market_trade` reads (see that page for the capacity step and `prod.cap_pull`).
7. **Displaced workers (December, V3-247).** If the kernel returns `displaced_ds`, `h["prod_disp"]` gets its per-division sum (thousands) and the year's mean workers; `households` reads it in January.
8. **Reset.** The year accumulators are cleared.

Monthly capacity growth therefore takes the kernel's annual sector ratio, spread over the next twelve months; the kernel never changes a month's output directly.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `production_core` | `m["q"]` (13,), `m["out"]`, `m["L_s"]`, `m["gdp"]`, `m["cpi"]`, `m["I_real"]` (monthly, accumulated) |
| `households` / cells | `s.cells.employed` (year-average employed) |
| `fiscal` | `h["fy"]` (last 12 months' spend, `x[1]`) |
| `production_core` (wages) | `h["wi"]` (wage index) |
| `calibrate` / `cuts` | cached `prod_1961.pkl` (kernel state `st`, `twin`, `base`, `real_index`, `va_1961`, `va_1960`, `wage1961`, `y1961`), cut-keyed (V3-73) |
| `state.cal` | `cal["q0"]` (zero-q0 sectors get zero rate), `cal["cpi_ref"]` |
| Levers | `prod.trend_ex_rice` (read through `sim.L`) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `market_trade` (capacity) | `h["prod_gm"]` (13,), monthly capacity growth rate for each sector |
| `households` (mobility) | `h["prod_disp"]` (V3-247) |
| `production_core` / record | `h["q_ema"]`, `h["real_growth_actual"]`, `h["prod_idx"]`, `h["prod_g_year"]`, `h["va_cur"]`, `m["prod_year"]` (`g`, `real_growth`, `actual`) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `prod.trend_ex_rice` | 1 | switch | policy | V3-59: 1 leaves rice out of the 12-month trend that drives the kernel; lever file reads 1 (V3-59 text recorded 0 for the parity run) |

No other lever is read in this file. The kernel's own parameters (`catalog.load_params`) and the capacity blend `prod.cap_pull` are outside it.

## Calibration and data
- The 1961 cutover state is the cached kernel state from the approved World (`core_v3_out/prod_1961.pkl`, built by `load_prod` from the World's prod engine and `labour.month`'s sector wage index). The file is a cache written by `load_prod` on first use if absent; the legacy pickle is not edited.
- `h["prod_gm"]` is initialised at the cutover from `va_1961 / va_1960` (the 1961 value-added growth). 1961 real growth 1.45 percent is the legacy `y1961.real_growth_pct` value.
- The wage level `wage1961` is the mean of sector wage index over base wage (V3-39 quotes 1.055).
- Not determined in this pass: the exact kernel parameter values, and whether the cached `prod_1961.pkl` is current for the `DEFAULT` cut.

## Tests
No test file in `sim/tests/` was found that imports `prod_core` or `ProdCore` (grep for `prod_core|ProdCore` returned nothing). `test_prod.py`, `test_prod_live.py` and `test_prod_levers.py` exist but were not opened to check whether they cover the v3 wrapper. Not determined.

## Known faults, held items and policy decisions
- **Engine fault (capacity, the main known fault; the step is in `market_trade.py`):** the supply-led capacity step takes `prod_gm` from this core, and the investment term is weighted to zero by `prod.cap_pull` = 1.0, so investment builds no supply-led capacity. Growth then depends only on the kernel's value-added path. Source: V3-1962-PLAN.md section 4 (G1-G4); GROWTH-LEVERS-1962-71.md.
- **Engine fault (kernel growth input):** the kernel is driven by the 12-month trend of real output. With `prod.trend_ex_rice` 0, the weather-driven rice crop moves the growth input, which produced the 1965 growth hole in the V3-59 run. Source: V3-49, V3-59.
- **Policy decision:** `prod.trend_ex_rice` default. The V3-59 entry records 0 for the parity run and proposed 1 as the fix; the lever file now reads 1. The choice of default is a policy decision, not confirmed here.
- **Engine fault (demand-led sectors):** `prod_gm` reaches only supply-led sectors; demand-led sectors follow output through the accelerator, so productivity reaches them only through income (V3-39).
- Not checked in this pass: V3-73 (cut-keyed cache) and V3-247 mobility details beyond the lines quoted above.
