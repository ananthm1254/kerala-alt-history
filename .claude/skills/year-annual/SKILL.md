---
name: year-annual
description: Fill a year page's "Annual engines" and "Progress against neighbours" sections from the World run — population and vitals, literacy, GDP, real growth and income per head, poverty, budget, trade, harvests, plantations, capacity, development, sport — and compare Kerala with India and Ceylon on one consistent sourced series, explaining any shift. Use in phase 5 of the year cycle (skill simulate), or when asked how Kerala's economy or society moved in a year.
argument-hint: <year>
---

# Annual engines and the neighbours

Since 1952 the annual engines (demography, econ, education, agriculture, capacity, development) run **inside** the
World and close their year in December. Nothing copies their output to the year page, so this step does. The 1950–53
pages missed it until the user asked.

## Steps
1. **The table:** `python tools/year_annual.py YYYY` (a 1962+ Core v3 run shows only the columns v3 owns; the rest are dashes, listed in the run's `summary.md`; do not fill them from memory). Paste it under `## Annual engines` with a one-line source
   (the run and the comparison run).
2. **Read before you write.**
   - Know what each number is. Real growth is **total** real GDP growth (chained); income per head is GDP over the
     year's mean population; real income per head is real growth less population growth (A-EC-G1).
   - Export price indicators (`export_price_rel_*`) are against the Stabilisation Fund's base: 1949 until July 1952,
     then the trailing 36-month average.
   - Where a number comes from the World state rather than `indicators.csv`, the tool names the source; see its
     docstring.
   - **The second table, "National accounts"** (T-0094), is built from the month's ledger posts: the World's
     `accounts.year` from 1956, and for earlier years the flows rebuilt from `months.json` (no stocks or welfare).
     Its note column shows the econ engine's own figure where the two engines hold the same thing (reserves, public
     debt, the budget balance, the current account, poverty, Gini, unemployment). The main table and the published
     series stay on econ's figures until the user decides the switch (`sim/design/D15-econ-integration.md` section 5).
     Paste the table under "Annual engines", and when the two figures differ enough to change a sentence, say which
     one the sentence uses. The household balance is not saving: consumption is not posted yet (D15 phase 1).
3. **Neighbours** (`## Progress against neighbours`): income per head (current prices), Kerala/India for each year
   so far, real income per head, literacy, death rate, infant mortality.
   - **One series for India across all years**, naming the table and base. Example: Economic Survey 1999–2000,
     App. Table 1.1, old series (base 1980–81): per capita NNP at current prices 238.8, 247.5, 238.8 and 255.8 for
     1950–51 to 1953–54; at constant prices 1,126.9, 1,135.4, 1,145.5 and 1,195.1.
   - Kerala's calendar year sits against India's April–March year; say so.
   - Ceylon: from its census and statistical abstract. "Not found" is better than a remembered number. Unchecked
     figures are marked unchecked.
   - Get comparators from `research/real/YYYY.md` (skill year-research). Run a web search for the gaps and record the
     source.
4. **Explain the movement** in a short note when Kerala's position moves. Separate:
   - prices: terms of trade, the boom and bust;
   - volumes: real growth, the harvests;
   - population: growth against India's.

   Name the engine fields behind each claim. If the cause is a model question rather than history (e.g. a growth trend
   below the population's, A-EC-G2), say so, log it, and raise it with the user.
5. **Sport:** the league and inter-division results, from the run's sport state (the tool's last line) and the month
   pages.
6. Carry the headline numbers into "The year in brief" and, at approval, into "State at 1 January".

## Conventions since 1959
- Run the tool with `PYTHONIOENCODING=utf-8` when its output is redirected.
- **Poverty** on the pages is the household cells' **12-month mean**; the table's econ headcount is the other owner (C2). Say which.
- **Unemployment** is the labour engine's figure; econ's is higher (C2).
- **The budget:** calendar-year accounts reflect the previous July's budget (rows book to the next ledger year); until A7 the speech's
  deficit leaves out the year's new tax measures, so give it before and after them.
- Give each comparator's source in the table and keep India on one series across years (1959: Kerala/India 1.03 on the old-series
  per capita NNP).

## From 1962 (v3 with the Rust engine)
- **Sources:** Rust's figures by default (user, 2026-12-05); see `../simulate/v3-rust-notes.md`.
  - The year's extras are in `months.json` under each month's record: `annual_rs` holds real GDP and growth, the between-cell Gini,
    paddy tonnes, remittances and the current account.
  - The Corporation's `fsc_*` and `ration_stock_months` are in `indicators.csv`.
- **Unemployment:** the engines' measure (about 8-9%), with the prior year restated on that basis and the old narrow figure kept as a
  note.
- **Budget:** Rust's Treasury is by economic type and excludes the ration (the Corporation's books). Give the department view only where a
  canon budget page needs it, with the bases named.
- **GDP:** the plain steering run's sum of months. Never use the kickoff ensemble's level, which is biased low until the 1963 builds' A8.

## Checks
- Population in the table matches `indicators.csv` (`population_m`). The birth and death rates come from the
  population engine for both years: don't mix the demography engine's `demog_*` with the population engine's
  `vitals`.
- No comparison mixes series, bases or definitions (adult against all-ages literacy) without saying so.
