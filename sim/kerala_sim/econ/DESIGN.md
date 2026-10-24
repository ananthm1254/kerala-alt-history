# Kerala economic engine (`kerala_sim.econ`): design v2, lean

Status: **DRAFT for the user's approval** (2026-10-21). Replaces design v1 (`archive/DESIGN-v1.md`), which kept the
same model but at a scale (30 sectors × 60 household cells × 77 taluks × 10,000 draws, GPU, ABC-SMC, a statistics
office) that would take many expensive sessions to build. v2 keeps v1's economics and cuts the size, and builds
**only what the next canon year needs**.

## 1. What stays from v1
- **An accounting core.** A SAM-lite that is stock-flow consistent. Every flow has a payer and a payee, stocks are
  the previous stock plus flows, and regions sum to the national total. Checked every step; a broken identity raises.
- **A structuralist small-open-economy closure.** Tradables are set by supply at world price × exchange rate ×
  tariff. Non-tradables are set by demand through a small input–output matrix. Under the peg, the non-tradable price
  is the real exchange rate, which gives remittance-led growth and Dutch disease.
- **Catch-up TFP** per sector toward India's or the world's frontier, driven by schooling, openness, infrastructure
  and the policy regime (v1 §4.2 equation, unchanged). `macro.py` v1 is the one-sector special case.
- **Real mode and sovereign mode.** Every sovereign difference is a named switch in `params/econ_ledger.yaml`.
  Backtests run in real mode; canon runs in sovereign mode.
- **The 1947–48 canon rule** (v1 §7): `economy_m` runs unchanged for Aug 1947–Dec 1948; the 1948 accounts are
  balanced to the approved figures; any difference goes to the user.

## 2. What changes
| v1 | v2 | Saves |
|---|---|---|
| 30 sectors | **13 sectors**: rice and food crops · plantations (rubber, tea, coffee, spices) · coconut and coir · cashew · fisheries · forestry and mining (mineral sands) · other traditional (handloom, tiles, beedi) · modern manufacturing · construction and utilities · trade, transport, hotels and tourism · finance and real estate · public administration, education and health · IT and business services (dormant until switched on). Split a sector only when an article needs it | most of the IO and data work |
| 77 taluks simulated | **Simulate 5 regions** (four divisions and, if approved, the islands). Districts and taluks are **downscaled** from fixed shares (Census 2011 workers, DES district GVA) moved by each region's sector mix; this is derived output, not simulation | the regional solver, RAS, gravity between regions |
| 60 household cells per region | **15 cells**: quintiles × 3 communities. Poverty and the Gini come from a lognormal inside each quintile | the Engel system and re-ranking |
| 22 commodities × 9 partners, gravity | **8 export commodities × 4 partners** (India, Gulf, UK and Europe, rest of the world), with fixed partner shares moved by relative demand and the India border effect | the gravity model |
| Monthly blocks for prices, money, trade | **Annual core.** Monthly = the existing `economy_m` (rice, CPI, notes) plus Denton spreading of annual totals for the month files. Quarterly dropped | the multi-frequency machinery |
| numpy / numba / torch-CUDA backends | **numpy only, float64, CPU.** The benchmark (`research/bench`) showed numpy does 1,000 draws in about 80 s; that is enough. No second venv | the backend layer and the GPU tests |
| 10,000-draw ensembles, SMM then ABC-SMC | **Ensembles up to 500 draws.** Calibration by simulated method of moments with `scipy.optimize`; ranges from perturbing the fitted parameters | the posterior machinery |
| Statistics-as-published layer | **Deferred** | a whole module |
| Sri Lanka out-of-sample test, BT4–BT12 up front | **BT1–3, BT6, BT9 in E1**; each other backtest lands with its own module | early data work |
| Five parallel research subagents | **No more research sweeps.** Data is fetched one module at a time, only when that module is built | most of the usage |

## 3. State and dimensions
| Axis | Size |
|---|---|
| D draws | 1 (canon) to 500, always first |
| R regions | 1 or 5 |
| S sectors | 13 |
| H household cells | 15 per region |
| I institutions | 6: households, firms (private), state enterprises, banks (incl. the Reserve Bank), government, rest of world |
| C export commodities | 8 |
| P partners | 4 |

`EconState` is a dataclass of named numpy arrays with dimension tuples and units, saved as `.npz` plus a JSON header.

## 4. Modules (one file each, each ≤ ~300 lines with its own test)
| File | Content | Wave |
|---|---|---|
| `state.py` | `EconState`, save/load | E0 |
| `accounts.py` | SAM-lite, invariant checks | E0 |
| `regions.py` | region axis and downscaling, from `politics/geography.at(year)` | E0 |
| `inputs.py` | reads **only** `sim/data/processed/econ_inputs.csv` (the digest) | E0 |
| `legacy.py` | wraps `monthly/economy_m.py` for 1947–48 | E0 |
| `drivers.py` | the world's and India's real paths (exchange rate, deflator, world prices, frontier TFP, Kerala population and schooling) | E1 |
| `production.py` | capacity, catch-up TFP, tradable supply, non-tradable IO demand, the fixed point | E1 |
| `prices.py` | traded and non-traded prices, CPI by quintile, real exchange rate | E1 |
| `fiscal.py` | revenue heads (fiscal v2 rules), spending by type and COFOG, debt, the budget document for `legislature/money.py` | E1 |
| `external.py` | trade, BoP, reserves under the peg, the Reserve Bank balance sheet, crisis hazard → proposal | E1 |
| `labour.py` | supply from demography, Harris–Todaro educated unemployment, wages | E1 |
| `households.py` | income by cell, consumption, saving, poverty, Gini | E1 |
| `firms2.py` | wraps `engines/firms.py`: investment, entry and exit, named groups and state enterprises | E1 |
| `migration.py` | pre-Gulf emigration (E1); Gulf demand and remittances (E2) | E1/E2 |
| `feeds.py` | politics sentiment, demography, legislature, `state/indicators.csv`, wiki tables | E1 |
| `backtest.py` | real-mode harness | E1 |
| `fishery.py`, `treecrops.py` | Schaefer stock; planting lags | E2 |
| `__main__.py` | `python -m kerala_sim.econ run | ensemble | backtest | report | budget` | E0 |

## 5. Backtests (pass bars fixed now, v1 §8)
BT1 GSDP growth by decade within 1.0 pt · BT2 sector shares within 5 pts · BT3 CPI inflation by decade within 1.5 pts ·
BT6 own tax/GSDP within 2 pts, committed spending share within 10 pts, debt/GSDP within 5 pts · BT9 workforce shares
within 5 pts. Real mode, 1960–61 to 1990–91 in E1, extended to 2023–24 in E2–E3. The rest of v1 §8 lands with its
module. Failures are reported honestly; bars are not moved.

## 6. Build waves
- **E0 framework**: a no-op year passes every invariant; 1947–48 reproduced exactly.
- **E1 (canon 1949–56)**: canon 1949 runs; BT1–3, 6, 9 reported; `sim-validator` review.
- **E2 (Gulf era)**, **E3 (IT era)**: detailed in `STATUS.md` once E1 is done.

Work is split into session-sized packets in `STATUS.md`.

## 7. Decisions for the user
1. Approve the v2 cuts in §2. Each can be reversed later, module by module.
2. v1's other decisions still stand: real/sovereign mode, the 1948 benchmarking rule, the islands as a fifth region,
   and the pass bars in §5.
