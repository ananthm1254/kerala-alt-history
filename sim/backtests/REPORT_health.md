# Health v1 backtests (T-0054)

## Ceylon 1945-55 (malaria stock model on DDT)

### A. The kit's own parameters (eff_spray 0.9, tau 6.0 months, malaria share of deaths in an endemic population 0.25), island-wide

Level constant on the Kerala base mx (set so the 1945 CDR is 21.5): 1.2244.

| Year | Real CDR | Model CDR | Error | r (mean) | Cases/1,000 real | Cases/1,000 model |
|---|---|---|---|---|---|---|
| 1945 | 21.5 | 21.5 | +0.0 | 1.00 | 391 | 391 |
| 1946 | 19.8 | 19.8 | -0.0 | 0.75 | 413 | 294 |
| 1947 | 14.0 | 16.9 | +2.9 | 0.25 | 212 | 98 |
| 1948 | 13.0 | 16.1 | +3.1 | 0.12 | 109 | 47 |
| 1949 | 12.4 | 15.9 | +3.5 | 0.10 | 100 | 40 |
| 1950 | 12.6 | 15.8 | +3.2 | 0.10 | 81 | 39 |
| 1951 | 12.9 | 15.8 | +2.9 | 0.10 | 58 | 39 |
| 1952 | 12.0 | 15.7 | +3.7 | 0.10 | 34 | 39 |
| 1953 | 10.9 | 15.6 | +4.7 | 0.10 | 11 | 39 |
| 1954 | 10.4 | 15.6 | +5.2 | 0.10 |  | 39 |
| 1955 | 11.0 | 15.5 | +4.5 | 0.10 |  | 39 |

- Bar: each year within 2.0 points: **FAIL** (largest miss 5.2 points)
- Bar: the 1946-48 fall (real 6.8, model 3.7) within 25%: **FAIL**

### B. Named parameters `backtest.ceylon.run_b`: malaria share of deaths 0.4 (FITTED to the 1946-48 fall), eff_spray 0.97, tau 12.0 months (read off Ceylon's malaria table)

The share is fitted to the 1946-48 fall, so that bar is met by construction. The path in the other years is a check on the shape, not an out-of-sample test: the prevalence this run gives falls 3-5 times faster than Ceylon's case data after 1948 (31 against 100 cases per 1,000 in 1949, 13 against 34 in 1952).

Level constant: 1.2243.

| Year | Real CDR | Model CDR | Error | r (mean) | Cases/1,000 real | Cases/1,000 model |
|---|---|---|---|---|---|---|
| 1945 | 21.5 | 21.5 | -0.0 | 1.00 | 391 | 391 |
| 1946 | 19.8 | 19.7 | -0.1 | 0.83 | 413 | 326 |
| 1947 | 14.0 | 15.8 | +1.8 | 0.39 | 212 | 153 |
| 1948 | 13.0 | 13.7 | +0.7 | 0.16 | 109 | 64 |
| 1949 | 12.4 | 12.9 | +0.5 | 0.08 | 100 | 31 |
| 1950 | 12.6 | 12.6 | -0.0 | 0.05 | 81 | 19 |
| 1951 | 12.9 | 12.4 | -0.5 | 0.04 | 58 | 14 |
| 1952 | 12.0 | 12.3 | +0.3 | 0.03 | 34 | 13 |
| 1953 | 10.9 | 12.3 | +1.4 | 0.03 | 11 | 12 |
| 1954 | 10.4 | 12.2 | +1.8 | 0.03 |  | 12 |
| 1955 | 11.0 | 12.1 | +1.1 | 0.03 |  | 12 |

- Bar: each year within 2.0 points: **PASS** (largest miss 1.8 points)
- Bar: the 1946-48 fall (real 6.8, model 6.0) within 25%: **PASS**

### C. The kit's share 0.25 with the non-malaria trend as the fitted named parameter (`backtest.ceylon.run_c.other_trend` = 0.1900 a year, fitted to the 1946-48 fall); eff_spray and tau as in B

The trend stands for everything that cut Ceylon's mortality besides malaria (food, drugs, services). It is a free parameter here and is not used for Kerala.

Level constant: 1.2242.

| Year | Real CDR | Model CDR | Error | r (mean) | Cases/1,000 real | Cases/1,000 model |
|---|---|---|---|---|---|---|
| 1945 | 21.5 | 19.6 | -1.9 | 1.00 | 391 | 391 |
| 1946 | 19.8 | 15.1 | -4.7 | 0.83 | 413 | 326 |
| 1947 | 14.0 | 10.8 | -3.2 | 0.39 | 212 | 153 |
| 1948 | 13.0 | 8.3 | -4.7 | 0.16 | 109 | 64 |
| 1949 | 12.4 | 6.6 | -5.8 | 0.08 | 100 | 31 |
| 1950 | 12.6 | 5.4 | -7.2 | 0.05 | 81 | 19 |
| 1951 | 12.9 | 4.4 | -8.5 | 0.04 | 58 | 14 |
| 1952 | 12.0 | 3.7 | -8.3 | 0.03 | 34 | 13 |
| 1953 | 10.9 | 3.0 | -7.9 | 0.03 | 11 | 12 |
| 1954 | 10.4 | 2.5 | -7.9 | 0.03 |  | 12 |
| 1955 | 11.0 | 2.1 | -8.9 | 0.03 |  | 12 |

- Bar: each year within 2.0 points: **FAIL** (largest miss 8.9 points)
- Bar: the 1946-48 fall (real 6.8, model 6.8) within 25%: **PASS**

## Kerala 1951-61 (circular)

The level of this run is the demography base rate (e0 48.3/46.3 for 1951-60), set from the same decade's death rate, so the test cannot fail on the kit. It checks only that the kit does not move the level.

- Mean CDR 1951-60 with the canon programmes at their status quo: 17.2 (real intercensal 16.1 [W], bar +/-2.0): **PASS**
- Sensitivity, the real history's DDT roll-out (analogue, not canon; no spraying until April 1953, so the hills' malaria deaths start higher): 17.4
- A-HE-7: demography's real 1951-60 base rate already contains the real DDT roll-out, so canon's earlier spraying gains about 0.2 points of CDR less than it should (the gap between the two columns in 1951-55).

| Year | CDR (canon programmes) | CDR (real DDT roll-out) |
|---|---|---|
| 1951 | 17.7 | 17.9 |
| 1952 | 17.4 | 17.8 |
| 1953 | 17.3 | 17.7 |
| 1954 | 17.2 | 17.6 |
| 1955 | 17.2 | 17.5 |
| 1956 | 17.2 | 17.4 |
| 1957 | 17.1 | 17.3 |
| 1958 | 17.1 | 17.2 |
| 1959 | 17.0 | 17.1 |
| 1960 | 17.0 | 17.0 |
| 1961 | 16.9 | 16.9 |

## Sensitivity: all spraying stops in 1952 (Kerala, 1956)

| Malaria share of deaths in an endemic population | CDR rise (points) | Extra deaths a year |
|---|---|---|
| 0.18 | 0.254 | 4485 |
| 0.25 | 0.353 | 6222 |
| 0.4 | 0.564 | 9935 |
