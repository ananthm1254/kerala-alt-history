# Politics engine backtests

*Generated 2026-10-20 by `sim/backtests/bt_politics.py`. Fitted values frozen in `sim/params/politics.yaml`.*

| Id | Test | Result | Verdict |
|---|---|---|---|
| B1 | seat winners from real statewide front shares, 2016/2021/2026 (140 seats) | engine-like 75% vs uniform swing 79%; worst front total error 19 seats | **FAIL** |
| B2 | community front preferences (ecological) | Muslims lean UDF: yes; Christians lean UDF: yes; NDA strongest among Hindus: yes | **WEAK (direction only; data gap D-PO-2)** |
| B3 | incumbent-front swing 1991-2026 | incumbent lost share in 75%; LOO MAE 3.9 pts | **FAIL** |
| B4 | 60-year dynamics run (synthetic inputs) | turnout 75%-78%; top share max 41%; ENP 3.4-4.7 | **PASS** |
| B5 | unit properties | 3/3 | **PASS** |
| B6 | Bundestag 2013/2017/2021/2025 seat allocation | 4/4 exact | **PASS** |

## Fitted values

- `sigma_seat` = 0.238
- `sigma_div` = 0.075
- `rho_seat` = 0.222
- `sigma_nat` = 0.122
- `cost_of_ruling` = 0.0189

Seat-residual persistence between elections (2011->16, 16->21, 21->26): [0.111, 0.31, 0.244]. Seat noise: 0.4 x the residual SD 0.594 (the rest of the residual is local structure the taluk-level census mix cannot see; the multiplier minimises the front seat-total error, below).

| pair | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.8 | 1.0 |
|---|---|---|---|---|---|---|---|
| 2011->2016 | 0.6 | 3.4 | 6.4 | 8.8 | 10.5 | 14.2 | 17.2 |
| 2016->2021 | 7.1 | 9.1 | 11.4 | 13.7 | 15.8 | 18.9 | 21.7 |
| 2021->2026 | 19.1 | 10.4 | 3.4 | 5.3 | 9.2 | 13.8 | 18.3 |


## B1 seat layer

| pair | model | winners_right | seats LDF/UDF/NDA | real | max_total_err |
|---|---|---|---|---|---|
| 2011->2016 | uniform swing | 0.721 | 90/47/3 | 91/48/1 | 2 |
| 2011->2016 | structural (no seat memory) | 0.7 | 89/51/0 | 91/48/1 | 3 |
| 2011->2016 | engine-like (structure + rho x residual) [MC expected seats] | 0.736 | 86/53/0 | 91/48/1 | 5 |
| 2016->2021 | uniform swing | 0.829 | 95/44/1 | 99/41/0 | 4 |
| 2016->2021 | structural (no seat memory) | 0.736 | 88/52/0 | 99/41/0 | 11 |
| 2016->2021 | engine-like (structure + rho x residual) [MC expected seats] | 0.779 | 87/53/0 | 99/41/0 | 12 |
| 2021->2026 | uniform swing | 0.807 | 31/108/1 | 35/101/3 | 7 |
| 2021->2026 | structural (no seat memory) | 0.729 | 1/139/0 | 35/101/3 | 38 |
| 2021->2026 | engine-like (structure + rho x residual) [MC expected seats] | 0.743 | 20/120/0 | 35/101/3 | 19 |

Uniform swing uses each seat's own previous result; the engine-like model knows only the seat's census mix plus a decaying share (rho_seat) of its previous residual, which is what the engine carries between elections (`seat_err`). Composition is taluk-level (2011), so seats sharing a taluk look alike.


## B2 community layer (ecological)

| year | community | LDF | UDF | NDA | OTH |
|---|---|---|---|---|---|
| 2011 | Hindu (non-SC) | 0.69 | 0.26 | 0.04 | 0.01 |
| 2011 | SC | 0.46 | 0.48 | 0.01 | 0.05 |
| 2011 | Muslim | 0.19 | 0.66 | 0.06 | 0.09 |
| 2011 | Christian | 0.12 | 0.73 | 0.08 | 0.07 |
| 2016 | Hindu (non-SC) | 0.55 | 0.26 | 0.18 | 0.02 |
| 2016 | SC | 0.25 | 0 | 0.72 | 0.03 |
| 2016 | Muslim | 0.21 | 0.68 | 0.04 | 0.07 |
| 2016 | Christian | 0.13 | 0.81 | 0.04 | 0.02 |
| 2021 | Hindu (non-SC) | 0.53 | 0.28 | 0.18 | 0.01 |
| 2021 | SC | 0.31 | 0.14 | 0.54 | 0.01 |
| 2021 | Muslim | 0.37 | 0.57 | 0.03 | 0.04 |
| 2021 | Christian | 0.31 | 0.53 | 0.04 | 0.11 |
| 2026 | Hindu (non-SC) | 0.43 | 0.35 | 0.21 | 0.01 |
| 2026 | SC | 0.19 | 0.06 | 0.73 | 0.02 |
| 2026 | Muslim | 0.17 | 0.76 | 0.03 | 0.03 |
| 2026 | Christian | 0.24 | 0.69 | 0.06 | 0.02 |

Implied shares for a hypothetical seat of one community; extrapolation, so only the direction is read.


## B3 incumbent swing

| election | incumbent | share_before | share_after | swing | LDF | UDF | NDA |
|---|---|---|---|---|---|---|---|
| 1991 | LDF | 0.451 | 0.46 | 0.009 | 0.46 | 0.478 | 0.048 |
| 1996 | UDF | 0.478 | 0.444 | -0.034 | 0.457 | 0.444 | 0.055 |
| 2001 | LDF | 0.457 | 0.437 | -0.02 | 0.437 | 0.49 | 0.05 |
| 2006 | UDF | 0.49 | 0.426 | -0.063 | 0.483 | 0.426 | 0.048 |
| 2011 | LDF | 0.483 | 0.434 | -0.049 | 0.434 | 0.458 | 0.061 |
| 2016 | UDF | 0.458 | 0.378 | -0.08 | 0.422 | 0.378 | 0.146 |
| 2021 | LDF | 0.422 | 0.453 | 0.03 | 0.453 | 0.394 | 0.125 |
| 2026 | LDF | 0.453 | 0.359 | -0.094 | 0.359 | 0.463 | 0.142 |

cost_of_ruling = -mean swing / (beta_inc x 5 x s(1-s)) = 0.0189; sigma_nat = SD(swing) / (s(1-s) sqrt 2) = 0.122; sigma_div from the regional swings beyond the statewide swing (LDF share, 2011-2026, by division): [-0.054, 0.017, 0.002, -0.015, 0.047, -0.001, -0.007, 0.001, 0.039, -0.016, 0.024, 0.008]. No real Kerala economic series is used (fundamentals beyond the cost of ruling are untested: data gap D-PO-3).


## B4 dynamics run

| year | turnout | top_share | enp | gov | approval | x_sd |
|---|---|---|---|---|---|---|
| 1951 | 0.748 | 0.384 | 4.25 | kerala_state_congress | 0.417 | 0.232 |
| 1956 | 0.765 | 0.33 | 4.28 | kerala_state_congress | 0.358 | 0.189 |
| 1961 | 0.768 | 0.331 | 3.99 | kerala_state_congress/community_lists | 0.235 | 0.173 |
| 1966 | 0.764 | 0.278 | 4.67 | kerala_state_congress/community_lists | 0.213 | 0.172 |
| 1971 | 0.76 | 0.363 | 3.95 | kerala_state_congress | 0.143 | 0.178 |
| 1976 | 0.777 | 0.296 | 4 | community_lists/kerala_state_congress | 0.051 | 0.191 |
| 1981 | 0.757 | 0.401 | 3.75 | communist_party | 0.03 | 0.203 |
| 1986 | 0.782 | 0.409 | 3.45 | kerala_state_congress | 0.345 | 0.216 |
| 1991 | 0.777 | 0.354 | 3.67 | kerala_state_congress | 0.449 | 0.224 |
| 1996 | 0.779 | 0.337 | 3.75 | kerala_state_congress/community_lists | 0.364 | 0.233 |
| 2001 | 0.775 | 0.366 | 3.36 | kerala_state_congress | 0.367 | 0.241 |
| 2006 | 0.783 | 0.311 | 3.66 | community_lists/kerala_state_congress | 0.2 | 0.25 |

## B5

- Sainte-Laguë (53/24/23 into 7 -> 3/2/2): pass
- D'Hondt textbook (100k/80k/30k/20k into 8 -> 4/3/1/0): pass
- largest remainder sums: pass

## B6 MMP allocation

| year | rule | house | exact | seats | uncovered | overhang |
|---|---|---|---|---|---|---|
| 2013 | germany_2013 | 631 | True | CDU 255, SPD 193, LINKE 64, GRUENE 63, CSU 56 | 0 | 4 |
| 2017 | germany_2013 | 709 | True | CDU 200, SPD 153, AfD 94, FDP 80, LINKE 69, GRUENE 67, CSU 46 | 0 | 46 |
| 2021 | germany_2020 | 736 | True | SPD 206, CDU 152, GRUENE 118, FDP 92, AfD 83, CSU 45, LINKE 39, SSW 1 | 0 | 34 |
| 2025 | germany_2023 | 630 | True | CDU 164, AfD 152, SPD 120, GRUENE 85, LINKE 64, CSU 44, SSW 1 | 23 | 0 |

Ticket-splitting lower bound (1 - sum min(first, second vote share), mean over constituencies; the same estimator the engine reports):

| year | split_lower_bound |
|---|---|
| 2013 | 0.094 |
| 2017 | 0.104 |
| 2021 | 0.091 |
| 2025 | 0.107 |
