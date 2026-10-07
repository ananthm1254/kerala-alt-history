# Backtest report

*Generated 2026-10-07 by `sim/backtests/run_all.py`. Fitted parameters frozen in `sim/params/`.*

| Engine | Test | Result | Verdict |
|---|---|---|---|
| Demography | census totals, fit ≤1921, holdout 1931–41 (±5%) | fit RMSE 3.13%, holdout MAE 8.42% | **FAIL** |
| Climate | leave-one-epoch-out coverage; 1924 flood flagged | 3/4 epochs covered | **PASS** |
| Fiscal | Travancore revenue, fit 1807–1855, holdout 1903 (±15%) | 1903 error -10.8% | **PASS** |
| Military | 17 battles 1746–1803, leave-one-out Brier vs baselines | 0.229 vs 0.246 (headcount) / 0.25 (coin) | **PASS** |

## Demography

![demography](figures/demography.png)

Parameters: cbr=0.04, cdr_floor=0.012, cdr_pre=0.03509, T0=2025.83276, D=53.74501, w=60.0, e_famine=0.02326, e_flu=0.08433, k_flu=0.62961, f_christian=0.28067, f_muslim=0.1129, conv=0.0

| unit | year | census | model | error_pct | set |
|---|---|---|---|---|---|
| travancore | 1891 | 2557736 | 2705972 | 5.8 | fit |
| travancore | 1901 | 2952157 | 3075000 | 4.16 | fit |
| travancore | 1911 | 3428975 | 3525955 | 2.83 | fit |
| travancore | 1921 | 4006062 | 3956795 | -1.23 | fit |
| travancore | 1931 | 5095973 | 4954958 | -2.77 | HOLDOUT |
| travancore | 1941 | 6070018 | 6272500 | 3.34 | HOLDOUT |
| cochin | 1891 | 722906 | 680212 | -5.91 | fit |
| cochin | 1901 | 812025 | 773919 | -4.69 | fit |
| cochin | 1911 | 918110 | 888382 | -3.24 | fit |
| cochin | 1921 | 979080 | 992501 | 1.37 | fit |
| cochin | 1931 | 1205016 | 1243889 | 3.23 | HOLDOUT |
| cochin | 1941 | 1422875 | 1575741 | 10.7 | HOLDOUT |
| malabar | 1891 | 2652565 | 2563724 | -3.35 | fit |
| malabar | 1901 | 2800555 | 2797660 | -0.1 | fit |
| malabar | 1911 | 3015119 | 3066203 | 1.69 | fit |
| malabar | 1921 | 3098871 | 3094884 | -0.13 | fit |
| malabar | 1931 | 3533944 | 3669833 | 3.85 | HOLDOUT |
| malabar | 1941 | 3929425 | 4377688 | 11.4 | HOLDOUT |
| south_canara | 1881 | 959514 | 954338 | -0.54 | fit |
| south_canara | 1891 | 1056081 | 1046050 | -0.95 | fit |
| south_canara | 1901 | 1134713 | 1151810 | 1.51 | fit |
| south_canara | 1941 | 1523516 | 1883047 | 23.6 | HOLDOUT |

**Religion shares (%)**

| unit | year | group | census_share | model_share | set |
|---|---|---|---|---|---|
| travancore | 1901 | christian | 23.6 | 24.5 | fit |
| travancore | 1901 | muslim | 6.46 | 6.33 | fit |
| travancore | 1921 | christian | 29.3 | 28.7 | fit |
| travancore | 1921 | muslim | 6.75 | 6.49 | fit |
| travancore | 1931 | christian | 31.5 | 30.9 | HOLDOUT |
| travancore | 1931 | muslim | 6.93 | 6.54 | HOLDOUT |
| travancore | 1941 | christian | 32.4 | 33.1 | HOLDOUT |
| travancore | 1941 | muslim | 7.15 | 6.59 | HOLDOUT |
| malabar | 1951 | muslim | 33.5 | 32.6 | OUT-OF-SAMPLE |

## Climate

Single-year bootstrap KS p-values: early split 0.034, late split 0.007 (both reject stationarity → epoch sampling).

| held-out epoch | real mean | envelope mean | real sd | envelope sd | covered |
|---|---|---|---|---|---|
| 1901-1930 | 0.06 | [-0.103, 0.049] | 0.209 | [0.118, 0.244] | False |
| 1931-1960 | -0.002 | [-0.098, 0.117] | 0.159 | [0.129, 0.262] | True |
| 1961-1990 | -0.051 | [-0.060, 0.116] | 0.2 | [0.120, 0.257] | True |
| 1991-2015 | -0.008 | [-0.099, 0.112] | 0.183 | [0.116, 0.261] | True |


| pool | n | Kerala mean anomaly | Canara mean anomaly |
|---|---|---|---|
| all-India drought years | 25 | -0.055 | -0.113 |
| other years | 90 | 0.015 | 0.031 |

## Fiscal

rho = 2.106 rupees (1810 prices) per head; CV across 1807–55 points 11.0%; measured 'Madhava Rao step' = 0.965 (no real per-head change). Six-heads→total ratio 0.749 (assumption).

| year | kind | quality | pop | cpi_rel | real_rs | model_no_reform | model | error_pct | set |
|---|---|---|---|---|---|---|---|---|---|
| 1807 | gross | low | 1,408,000 | 1.02 | 3,000,000 | 3,013,000 | 3,013,000 | 0.436 | fit |
| 1809 | gross | medium | 1,426,000 | 1.21 | 2,850,000 | 3,628,000 | 3,628,000 | 27.3 | fit |
| 1812 | gross | medium | 1,453,000 | 1.08 | 3,400,000 | 3,303,000 | 3,303,000 | -2.86 | fit |
| 1821 | gross | medium | 1,540,000 | 1.06 | 3,900,000 | 3,437,000 | 3,437,000 | -11.9 | fit |
| 1835 | gross_mid | low | 1,694,000 | 0.953 | 3,725,000 | 3,399,000 | 3,399,000 | -8.75 | fit |
| 1845 | gross_mid | low | 1,820,000 | 1.04 | 4,000,000 | 3,993,000 | 3,993,000 | -0.176 | fit |
| 1855 | gross_min | medium | 1,962,000 | 0.824 | 3,397,000 | 3,408,000 | 3,408,000 | 0.316 | fit |
| 1875 | six_heads | medium | 2,311,000 | 1.17 | 5,518,000 | 5,716,000 | 5,518,000 | 0 | reform step |
| 1903 | gross | high | 3,042,000 | 1.47 | 10,202,000 | 9,431,000 | 9,103,000 | -10.8 | HOLDOUT |
| 1931 | gross | low | 5,096,000 | 3.62 | 25,000,000 | 38,849,000 | 37,499,000 | 50 | HOLDOUT |

## Military

Parameters: q=0.21, F=2.27, Qe=4.77, beta=1.65

| battle | year | a_won | p_model | p_headcount |
|---|---|---|---|---|
| Adyar | 1746 | 1 | 0.769 | 0.413 |
| Ambur | 1749 | 1 | 0.774 | 0.54 |
| Arcot (siege) | 1751 | 0 | 0.364 | 0.586 |
| Plassey | 1757 | 1 | 0.519 | 0.37 |
| Wandiwash | 1760 | 1 | 0.534 | 0.492 |
| Panipat III | 1761 | 1 | 0.352 | 0.511 |
| Buxar | 1764 | 1 | 0.975 | 0.517 |
| Pollilur | 1780 | 1 | 0.018 | 0.497 |
| Porto Novo | 1781 | 1 | 0.777 | 0.463 |
| Siege of Mangalore | 1783 | 1 | 0.359 | 0.65 |
| Siege of Cuddalore | 1783 | 0.5 | 0.234 | 0.519 |
| Kharda | 1795 | 1 | 0.42 | 0.487 |
| Nedumkotta | 1789 | 0 | 0.744 | 0.535 |
| Seringapatam (siege) | 1799 | 1 | 0.839 | 0.589 |
| Assaye | 1803 | 1 | 0.764 | 0.451 |
| Laswari | 1803 | 1 | 0.861 | 0.551 |
| Delhi | 1803 | 1 | 0.452 | 0.476 |
