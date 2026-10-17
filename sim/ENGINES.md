# Engine Registry

Python package `sim/kerala_sim` (Python 3.14, venv at `.venv`, deps in `requirements.txt`).
Full backtest output: `sim/backtests/REPORT.md`. Frozen parameters: `sim/params/*.yaml`.

## How to run (from `sim/`)
```
../.venv/Scripts/python backtests/run_all.py        # all backtests -> REPORT.md, refreezes params
../.venv/Scripts/python -m pytest tests -q          # unit tests
PYTHONPATH=. ../.venv/Scripts/python -m kerala_sim.calibrate   # 1757 starting state (init-1757-s1757)
```
Canon runs use `kerala_sim.runlog.Run` (run id, seed, inputs, outputs in `sim/runs/<id>/`, row in
`sim/runs/LOG.md`). Narrative enters only as shocks (`sim/shocks/*.yaml`, see `kerala_sim/shocks.py`):
`real.yaml` holds real-world shocks; alternate and policy shocks need user approval.

## Registry

| Engine | Covers | Main data sources | Backtest result | Last changed |
|---|---|---|---|---|
| `engines/demography.py` v1 | Population by division × community (Hindu/Christian/Muslim), births, deaths, conversion, migration shocks; public-health index (PHI) sets mortality-transition timing | Travancore censuses 1816–1941, Cochin 1875–1941, Malabar & South Canara 1871–1941, Imperial Gazetteer 1901 taluks & religion, Maddison India pop (1921 divide) | Fit RMSE 3.1% (≤1921). Holdout 1931/41: Travancore −2.8/+3.3%, Cochin +3.2/+10.7%, Malabar +3.9/+11.4%, S. Canara 1941 +23.6% → **FAIL at ±5%** for 20–40-yr horizons in British districts. Religion shares within ~1 pt; Malabar Muslim 1951 out-of-sample 32.6% vs 33.5% | 2026-10-07 |
| `engines/climate.py` v1.2 (epochs carried across periods, 2026-10-17) | SW monsoon anomaly Kerala & Canara; flood/drought flags; real 1901–2015, epoch block-bootstrap otherwise, famine years from drought pool | IMD subdivision rainfall 1901–2015, all-India area-weighted rainfall, famine timeline | Leave-one-epoch-out: 3/4 epochs inside 95% envelope; 1924 flood flagged → **PASS**. Finding: single-year bootstrap rejected (KS p=0.03, 0.007) — multidecadal epochs and post-1959 drying | 2026-10-07 |
| `engines/economy.py` v1 | Fiscal revenue (rho × capacity × pop × CPI); rice output/price and food-crisis mortality (assumption-based); pepper prices | Nagam Aiya, *Travancore State Manual* (1906) revenue 1807–1903; Allen–Studer S. India CPI & rice; VOC Amsterdam pepper 1650–1790 | Fiscal: real revenue/head stable at Rs 2.1 (1810 prices) 1807–1903; holdout 1903 −10.8% → **PASS (±15%)**. 1931 +50% → model invalid after ~1910 (needs v2). Agriculture/food: **untested** (no pre-1950 Kerala yield data yet) | 2026-10-07 |
| `engines/military.py` v1.2 | Battle/siege outcome probability, casualties; modifiers for monsoon, supply, surprise | 17 real engagements 1746–1803 (Wikipedia infoboxes) | LOO Brier 0.229 vs 0.246 (headcount) / 0.25 (coin) → **PASS, weak**. Key fitted fact: European-officered regulars ≈ 4.8× other drilled regulars. Misses Nedumkotta 1789 (predicted Tipu 74%) | 2026-10-07 |
| `calibrate.py` | 1757 starting conditions | all of the above | Travancore 1.03M (0.73–1.23), Cochin 0.25M, Malabar 1.02M, Canara(S) 0.26M; revenue ~Rs 23 lakh | 2026-10-07 |

## Planned (build when the story reaches them)
| Engine | Needed by | Notes |
|---|---|---|
| Agrarian unrest (butterfly P-3) | ~1800 (Malabar settlement) | rent burden × price × harvest → outbreak hazard; calibrate on real Mappila outbreaks 1836–1921 under British tenure, then run under Kerala tenure |
| Literacy and schooling | ~1817 rescript | diffusion by community & division driven by education spending; data: census literacy 1875–1951 |
| Elections (restricted franchise) | **1904–05** (user canon: elections from early 1900s) | constituency model with property/education franchise widening over time; communal electorates after 1932 |
| PHI from spending | ~1800 | map health/education spend per head to PHI; calibrate on real Travancore vs Madras spending |
| Migration | ~1830 (plantations), 1900+ (Ceylon/Malaya/Bombay) | fixes the British-district holdout failure |
| Trade & pepper 1790–1947 | 1790 | data gap D-2: 19th-century pepper/coffee/coir price series |
| Fiscal v2 | ~1910 | income, customs, excise; 20th-century price index |

## Assumption register
| Id | Assumption | Where |
|---|---|---|
| A-D1 | CBR 40‰ constant until fertility decline (post-1950) | demography |
| A-D2 | No net migration between divisions unless a shock says so | demography |
| A-D3 | Religion differentials constant, fitted on Travancore 1881–1921 | demography |
| A-D4 | 1816–1857 counts are undercounts (implied coverage ~55–65%); lower bounds only | demography, calibrate |
| A-D5 | Cochin 1881 composition = 1901 shares; South Canara = 1951 shares | demography backtest |
| A-D6 | Christian differential starts with the 1813 Charter Act | demography |
| A-F1 | Real revenue per head constant (Rs 2.1, 1810 prices) unless a reform shock changes it | economy |
| A-F2 | Annexed divisions start at 50% administrative capacity, half-life 8 years | economy |
| A-E1–3 | Rice output elasticities, price response, food-crisis mortality (untested) | economy |
| A-M1–4 | Monsoon attacker ×0.6, poor supply ×0.75, surprise ×1.3, casualty ranges | military |
| A-F4 | Total revenue scaled by min(1, rice output index) in bad harvest years (ad hoc) | y1758_1767 |
| A-P1 | Zamorin 1763 force: 9,000–16,000 irregular; Travancore field force 4,000–6,000 drilled + 9,000–16,000 irregular | y1758_1767 |
| A-P2 | Hyder 1766: 4,000–10,000 drilled + 8,000–25,000 irregular (low end = the one reported figure, 12,000); European-led 50% | y1758_1767 |
| A-P3 | Cochin pledge 50% of revenue 1758–63; standing garrison 2,000 drilled + 3,000 irregular; Rs 1.26 lakh/yr | y1758_1767 |
| A-P4 | P(Travancore drilled core counts as European-led) = 0.5 in 1763 and 1766 (both canon draws: not European-led). From 1768 held False (carried forward; user to review) | y1758_1767, y1768_1777 |
| A-P5 | Defenders' dead split Travancore:Cochin 80:20 (1763), 50:50 (1766); Zamorin's dead come off Malabar | y1758_1767 |
| A-P6 | 0.5% of Malabar population dead or fled in the 1766 conquest (unsourced) | y1758_1767 |
| A-P7 | Cochin war-damage capacity 0.7/0.8/0.9 in 1758–60 | y1758_1767 |
| A-P8 | Tribute to Hyder Rs 2 lakh a year, 1766–67, paid only if the line falls (weak source) | y1758_1767 |
| A-F3 | Campaign and garrison cost Rs 3.0 per drilled and Rs 1.5 per irregular man-month (unsourced) | y1757, y1758_1767, y1768_1777 |
| A-F3b | From 1768, costs are indexed to the Allen–Studer CPI like revenue (before 1768 they were nominal) | y1768_1777 |
| A-F5 | Pepper income is inside ρ (fitted on total revenue including monopolies); price deviations from average are not modelled | economy |
| A-M5 | 3% campaign attrition between stages | military |
| A-M6 | (v1.2) Loser casualties ≤ 0.5 × winner headcount; used from 1768 | military |
| A-Q1 | Tribute: paid 1768–69, withheld 1770–75 (Hyder at war with the Marathas, then reconquering Malabar); 1776 demand for arrears | y1768_1777 |
| A-Q2 | Sardar Khan 1776: 9,000–11,000 (real ~10,000), 30–60% drilled; Mysore European-led 50%; monsoon modifier 0.6–1.0 | y1768_1777 |
| A-Q3 | Thrissur outpost 800–1,800 drilled + 2,000–4,000 irregular; line 4,500–7,000 + 10,000–20,000; Travancore not European-led (A-P4 carried) | y1768_1777 |
| A-Q4 | Malabar refugees 1773–74: 10,000–30,000 (40/60 split by year), 70% to Travancore, 30% to Cochin; A-Q4b mix 95% Hindu, 3% Muslim, 2% Christian | y1768_1777 |
| A-Q5 | Nedumkotta rebuild and Thrissur works Rs 30,000–60,000 a year 1768–75 (drawn once, seed 1775) | y1768_1777 |
| A-R1 | 1778–87 war stance policies: ally / ally-retake / neutral (canon: ally) | y1778_1787 |
| A-R2 | Contingent with Fullarton: 1,000–2,000 drilled and 1,000–2,000 irregular, 5 months 1783 and 1 month 1784, losses 2–6% | y1778_1787 |
| A-R3 | 1782 retake option: Travancore 3,000–5,000 drilled and 6,000–12,000 irregular against Chettuva (300–1,000 and 1,000–3,000, fortified) and the Cranganore lands (500–1,500 and 2,000–5,000); P(Mysore garrison European-led) 0.2 | y1778_1787 |
| A-R4 | Malabar war losses 1780–82: 0.3–1.0% of the population | y1778_1787 |
| A-R5 | Canara 1783 war losses 0.2–0.5%; 1784 deportation removes 70–90% of modelled Canara Christians at the start of the year; a third die on the march | y1778_1787 |
| A-R6 | Escapees 500–3,000 by sea: 50% Malabar (Tellicherry), 30% Cochin, 20% Travancore | y1778_1787 |
| A-R7 | Northern mobilisation 1780–84: 1,000–2,000 drilled and 2,000–4,000 irregular above the garrison | y1778_1787 |
| A-F6 | From 1778, revenue and costs follow a 5-year trailing mean CPI (`cpi_window=5`) | economy, y1778_1787 |
| D-4 (data gap) | Allen–Studer rice prices for the 1780s look thin or interpolated (1782 = 1785) | economy |
| C-1 | 1757 Malabar back-projection ignores 1766–92 war/flight losses; true 1757 figure likely in upper band | calibrate |

## Data gaps
| Id | Gap | Effect |
|---|---|---|
| D-1 | Cochin 1911/1921 order to verify against census report | small |
| D-2 | Pepper and other export prices 1790–1947 | trade/fiscal after 1790 |
| D-3 | Literacy series by division 1875–1951 | needed for literacy engine and 1947 target |
| D-4 | Travancore revenue 1910–1947 by head (Administration Reports on archive.org, see SOURCES) | fiscal v2 |
| D-5 | 1918 influenza mortality by district (to check the fitted 8.4%/3.1%) | demography |
