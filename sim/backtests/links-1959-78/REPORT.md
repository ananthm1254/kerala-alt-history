# Linked engines, 5, 10 and 20 years: 1959-1978 (2026-11-20, not canon)

User (2026-11-20): "Run a 5-year, 10-year and 20-year run with everything switched on and linked ... See what you observe, note down
for future cases." One 20-year run per scenario gives all three horizons (1963, 1968, 1978). From the approved end-1958 World,
autonomous, branch `claude/brave-rubin-22qp6n` after D42 (no 1959 steering: the Plan spending, budget pins and Soviet credit of
`adv/1959-spending` are not here). Command: `python tools/pilot_run.py <out> 1978 nolinks|off|all`; table:
`python tools/longrun_table.py nolinks.json dated.json all.json --years 1963,1968,1978`.

- `nolinks`: every switch at 9999 (the old engines alone, with the D42 one-owner fixes).
- `dated`: the D42 section 8 set, live from 1960 (C2 1961); C1, K3, K1 class and politics, K7 poverty, D23 hh_income, D1 ration off.
- `all`: every switch on from 1959, production included.

## December figures
| | nolinks 1963 | dated 1963 | all 1963 | nolinks 1968 | dated 1968 | all 1968 | nolinks 1978 | dated 1978 | all 1978 |
|---|---|---|---|---|---|---|---|---|---|
| GDP, crore | 792 | 801 | 799 | 1,165 | 1,192 | 1,559 | 2,742 | 2,891 | 3,341 |
| real growth, % | 1.5 | 1.9 | 2.7 | -0.6 | 1.1 | 2.4 | 0.1 | 0.6 | 0.1 |
| population, m | 23.84 | 23.82 | 23.79 | 26.24 | 26.15 | 26.08 | 31.62 | 31.19 | 31.04 |
| CPI (1939 = 100) | 483 | 483 | 483 | 592 | 653 | 788 | 1,396 | 1,367 | 1,650 |
| food share, % | 56.1 | 55.8 | 58.7 | 54.9 | 54.8 | 64.4 | 56.6 | 53.0 | 72.6 |
| deprived, % | 14.1 | 12.5 | 11.6 | 12.9 | 11.3 | 8.3 | 19.0 | 9.2 | 9.1 |
| poverty (econ), % | 50.2 | 49.2 | 48.2 | 50.6 | 48.6 | 44.9 | 59.5 | 52.2 | 54.2 |
| unemployment, % | 6.6 | 6.3 | 6.1 | 12.1 | 11.9 | 12.0 | 14.1 | 13.0 | 14.6 |
| household saving, Rs lakh a month | 112 | 129 | 652 | 317 | 403 | 3,125 | 1,089 | 1,578 | 4,730 |
| bank loans, Rs lakh | 3,898 | 3,944 | 2,627 | 4,970 | 4,938 | 4,390 | 12,020 | 13,490 | 11,250 |
| RBK cover, months | 2.2 | 2.7 | 2.1 | 3.0 | 4.7 | 14.2 | 9.9 | 15.5 | 41.0 |
| current account, Rs lakh | -356 | -327 | -210 | 243 | 364 | 770 | 773 | 764 | 3,418 |
| rice imports, t a month | 49,970 | 48,650 | 48,410 | 60,000 | 60,000 | 60,000 | 60,000 | 92,530 | 91,890 |
| remittances, % GDP | 1.6 | 1.6 | 1.6 | 1.4 | 1.4 | 1.3 | 1.1 | 1.0 | 1.0 |

Real growth by year (econ.year, %):
- nolinks: 4.8 4.3 1.2 3.1 1.5 1.4 1.4 2.4 5.5 -0.6 2.9 0.8 0.1 1.5 1.4 -4.2 -0.4 -0.7 0.2 0.1
- dated: 4.8 4.3 1.4 3.5 1.9 1.3 0.0 2.7 6.4 1.1 2.6 0.3 0.9 1.8 3.3 -3.3 -0.3 -1.4 0.9 0.6
- all: 5.9 3.0 1.2 3.1 2.7 3.0 0.1 -0.3 4.8 2.4 0.9 0.2 0.7 1.6 3.1 -2.1 0.0 -2.4 -0.2 0.1

## Observations
1. **All three run 20 years with no error, no halt and no NaN.** Production live (in `all`) triples a year's run time (about 40-60 s).
2. **The dated set is a modest improvement on the old engines alone, and stable.** GDP +1% by 1963, +2% by 1968, +5% by 1978;
   deprivation 9.2% against 19.0% in 1978 (K1's rents and the land links), poverty 52% against 60%; CPI and unemployment close. Nothing
   in it oscillates. Its one new risk: the RBK cover reaches 15 months by 1978 (the reserve pile-up, TD-U10).
3. **`all` diverges, through the links held off.** C1's saving swings year to year (3,176 to 1,162 to 3,125 lakh a month in 1966-68;
   7,038 to 2,821 to 5,708 in 1975-77): an unstable saving rule, not a trend. The food share climbs to 72.6% (C1 and D1's ration
   quantity, as handover 3.1 suspected). The CPI is 18% above the others by 1978 and the RBK cover 41 months, with a current-account
   surplus four times larger. These are the reasons the D42 section 8 list keeps C1, D1 and K3 off.
4. **Every run stalls after the mid-1960s.** Real growth averages under 1% a year from 1968 and turns negative in 1974-77 (the oil
   shock, the world drivers), with unemployment doubling to 12-15%. The links do not cause it and do not cure it: the old faults stand
   (development stops when the canon Plans run out; handover 3.9). Each year proposal from the 1960s needs Plans steered in, or the
   engines need autonomous origination for every head (D42 section 5, overhauls).
5. **Remittances stay near 1% of GDP to 1978 in every run**, K2 live or not. Either K2's Gulf flow has not taken off by 1978 (its
   backtest under-predicts 1990-2010; handover 3.5), or `econ.year remit_gdp_pct` still reports the legacy ratio and not K2's posts.
   **Uncertain: check which before the 1970s are simulated**; real Kerala's remittances were 10.5% of NSDP in 1980.
6. **Rice imports sit at the 60,000 t cap from the mid-1960s** in every run; with I1's `import_cap` live (dated, all) the cap lifts and
   imports reach 92,000 t by 1978 instead of the stock running down.
7. **Population is 31.0-31.6 m in 1978** (the kingdom includes Malabar and Canara; demography's own path). The links lower it slightly
   (mortality and fertility links).

## For future runs (also in the project memory)
- Use `nolinks`, not `off`, as the baseline: `off` now carries the dated links.
- A pilot that sets a lever already holding a later dated change must clear it first (`tools/pilot_run.py` does for `all` and
  `nolinks`), or the tree refuses with "Cannot rewrite history".
- Read 1963/1968/1978 from one 20-year run; the three horizons are the same path.
- Before dating C1, D1 or K3: fix C1's saving rule (it oscillates), then pilot D1 alone on the food share, then K3 with C1 live.
- The mid-1960s stall is the first thing a 1960s year review will meet; it is not a link problem.
