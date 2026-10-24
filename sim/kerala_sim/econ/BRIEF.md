# Economic engine: brief (the facts a build session needs)

Condensed from `research/` (about 450 KB; do not read it whole, **grep it** for a specific fact).

## Canon numbers the engine must reproduce (approved 1947–48 runs)
- GDP Rs 464 crore; income per head Rs 285 (1.116 × India real; $1,097); A-MA8b rescale ×1.585.
- CPI 342 in Dec 1948 (peak 367 in Jul); Reserve Bank of Kerala notes Rs 19.6 crore; rice imports about 0.47 Mt in 1948.
- Budget ME 1124: revenue Rs 2,290 lakh, revenue spending Rs 2,133 lakh, capital Rs 100 lakh, overall +Rs 57 lakh.
- Reserve Rs 14.9 crore; debt Rs 1.83 crore.
- Modern sector Rs 29.4 crore (1913 prices); 548,000 modern workers; state share 53.5%; 469 business groups.
- Population by division: from `engines/demography.py` state at end 1948.
- Monthly series to reproduce exactly: run `month-1947-1948-s1948` (CPI, rice, imports, notes).

## Existing code to wrap, not rewrite
`engines/macro.py` (catch-up special case) · `engines/firms.py` (seeds firms2) · fiscal v2 in `periods/y1888_1947.py`
(revenue rules) · `periods/y1947_1948_canon.py::budget_1124` (budget format) · `monthly/economy_m.py` (legacy monthly) ·
`politics/sentiment.py` (wants growth, inflation, food, unemployment) · `politics/geography.py` (taluks → regions).

## Data on disk (all tidy long CSV: series, region, year, [month], value, unit, source)
`sim/data/processed/econ/` (built by `sim/data/build_econ_*.py`; raw files in `sim/data/raw/econ/`, not in git):
| File | What | Rows |
|---|---|---|
| `wdi.csv` | World Bank WDI, comparators | 48k |
| `pwt.csv` | Penn World Table 10.01, 1950–2019 (output, capital, TFP, hc) | 32k |
| `pinksheet_annual.csv` / `_monthly.csv` | World commodity prices from 1960 | 8k / 50k |
| `imf_cpi.csv`, `imf_er.csv`, `imf_dots.csv` | IMF CPI, exchange rates, trade by partner | 8k / 19k / 4k |
| `comtrade_exports.csv` | UN Comtrade exports | 17k |
| `faostat_crops.csv`, `faostat_prices.csv` | FAO crops and producer prices | 22k / 4k |
| `fishstat_capture.csv` | FAO capture fisheries | 18k |
| `ilostat.csv` | ILO participation, employment by sector, unemployment | 12k |
| `energy_institute.csv` | Energy Institute review (oil price, etc.) | 28k |
| `undesa_migrant_stock.csv` | UN migrant stock by origin | 2k |
| `cbsl.csv` | Central Bank of Sri Lanka tables | 2k |
| `mospi_nas.csv`, `mospi_cpi.csv`, `mospi_plfs.csv` | India national accounts, CPI (Kerala), PLFS | 15k / 29k / 20k |
| `rbi_states*.csv`, `rbi_hbie*.csv` | RBI Handbooks (states; Indian economy); index in `rbi_tables_index.csv` | 50k each |

`sim/data/manual/econ_kerala_*.csv` (small, hand-entered with sources): state income 1950–97, GSVA (Economic Review 2023),
DES 1989 benchmarks, district GDVA 2022–23, migration surveys, KSEB power, tourism.

**Rule:** engine modules read only the digest `sim/data/processed/econ_inputs.csv` (packet E0-2), never these big files.

## Catalogue and targets
- `simulation-points.csv`: 200 variables (v1 scope). Packet E0-1 re-marks rows outside v2 scope as `derived` or `deferred`.
- `research/04_backtest_targets.csv`: 650 real target values for the backtests (grep by id BT1…).
- Assumption ids: A-EC* go in `sim/ENGINES.md`.

## Compute (measured, `research/bench/logs/runs.jsonl`)
numpy float64 on this CPU: about 80 ms a draw for the benchmark model (10,000 draws in 13 min). The torch-CUDA path
matched to 1e-15 but is not needed at ≤ 500 draws. Decision: numpy only.
