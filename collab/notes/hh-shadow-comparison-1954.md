# Household cells v2 against the old engine, 1954 (for the 1954 proposal)

Runs: new `sim/runs/_p1954_hh` (households native from 1954-01), old `_p1954_preview` (main session). Both 30 seeds (1954-1983), steer/1954.yaml, to the 1956 election.
Branch `hh/T-0083`. Cells calibrated by explicit assumptions A-HH-1..19 (sim/ENGINES.md); R-HH-1..3 are user-accepted, not source-checked.

| Measure (seed mean) | 1954 | 1955 | 1956 |
|---|---|---|---|
| Poverty %, old engine (econ) | 43.7 | 44.6 | 45.6 |
| Poverty %, cells | 41.3 | 42.1 | 45.4 |
| Gini, old engine | 0.303 | 0.301 | 0.303 |
| Gini, cells | 0.346 | 0.350 | 0.348 |
| Deprived (below the Rs 7.7 a head a month floor), thousand | 2,174 | 2,255 | 2,672 |
| Deprived % of people | 11.2 | 11.3 | 13.0 |
| Food share of spending % (cells only) | 53.8 | 53.7 | 54.4 |
| econ consumption scale kappa (1 = LES matches econ) | 1.06 | 1.04 | 1.04 |
| Worker + labourer deprivation above 1952 level (to politics) | 0.011 | 0.015 | 0.032 |

Poverty tracks the old engine within 2.4 points. The Gini is 0.045 higher because the 450 cells add spread between classes and divisions
(econ's single lognormal has none). The food share is well below the NSS 8th round (T-C rural 71%): the basket is a thin Rs 8.1; BT-HH (T-0085) should fix it.
Deprivation is seasonal (harvest months 10-23%); politics sees only the change against the same months of 1952.

**Seats, 1956 election (mean over 30 seeds): identical to one decimal.** KSC 74.3, CPK 41.3, community lists 30.1, Muslim League 4.6, TTNC 9.8;
government types 15 majority and 15 coalition in both runs; CPK intention differs by at most 0.0001 a month. Old `bust_distress` is already 0 in 1954-56, so the handover
removes nothing and `deprivation` adds only 0.01-0.03 of grievance; the class shares move little in 1954-55. The cells therefore change the 1954 figures for poverty,
Gini and deprivation, not the politics.

Shadow check: with the engine in shadow, 1952 and 1953 equal the engine off, month by month (test_households.py).
