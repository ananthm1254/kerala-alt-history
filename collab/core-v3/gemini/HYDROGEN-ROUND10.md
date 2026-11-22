# Hydrogen, round 10: growth comparators and Kerala's industry (prompt B)

Source: Gemini Hydrogen (medium), https://share.gemini.google/2vrGnxu09Cwj, created 22 November 2026.
Full text: `raw/hydrogen-round10.txt`. Tables: `hydrogen-r10/` (10 CSVs, 227 data rows, split by script).
Split by `C:/Users/anant/AppData/Local/Temp/claude/4d1b5d278d1e03e0/4ecb60e5-d961-4266-868c-b0b38901bb60/scratchpad/split_r10.py`, with the repairs noted below.
Condensed by Claude (Haiku). Values are copied as Gemini gave them; they have not been checked against the printed sources. The scout notes at the end are internal-consistency checks and magnitude checks only.

Notes on the split:
- The splitter dropped three real data rows because each has an unquoted comma inside a field. They were added back by hand with the comma-containing text quoted, values unchanged: `2C_devaluations_and_literacy.csv` (Sri Lanka, 1968-05-06, the FEEC row) and `3B_aid_conditions_1966_devaluation.csv` (COND-05 and COND-06). The one other dropped line is the footer "Continue this chat ...", which is not data.
- Every table keeps Gemini's `status` and `source_or_method` columns.
- The 2A count is 80 rows (16 years × 5 countries). The 1A to 1E counts are 21 rows each (1955-56 to 1975-76, or 1955 to 1975 for 1B and 1C).

## 1. Kerala, 1955-75 (`1A` to `1E`)

Files: `1A_net_state_domestic_product_sector.csv`, `1B_factory_output_employment.csv`, `1C_industrial_production_by_product.csv`, `1D_exports_by_commodity_abroad_vs_india.csv`, `1E_investment_share.csv`.

- Years: 1A 1955-56 to 1975-76 (fiscal). 1B 1955 to 1975. 1C 1955 to 1975. 1D 1955-56 to 1975-76. 1E 1955-56 to 1975-76.
- Reported vs estimated: 1A 11 reported, 10 estimated. 1B 16 reported, 5 estimated. 1C 20 reported, 1 estimated. 1D 20 reported, 1 estimated. 1E 0 reported, 21 estimated. Total 67 reported, 38 estimated.
- Key figures:
  - 1A total_nsdp_rs_cr: 432.2 (1960-61, reported), 580.7 (1969-70, reported), 722.7 (1975-76, estimated). Per-capita 259.0 (1960-61) and 283.3 (1969-70).
  - 1B 1959 (first ASI year): 2273 factories, 166.5 thousand workers, gross output Rs 91.8 crore. 1975: 3895 factories, 246.2 thousand workers, gross output Rs 865.3 crore, net value added Rs 196.4 crore.
  - 1C 1962 (Premier Tyres): auto_tyres 48.0 thousand nos. 1975: 418.0 thousand nos of tyres, 138.2 thousand tonnes of fertiliser (nutrient), 18.4 thousand tonnes of aluminium ingots, 42.5 thousand tonnes of cement.
  - 1D total_abroad_rs_cr: 135.2 (1966-67) against 90.5 (1965-66). Rest of India 114.5 (1966-67) against 96.8 (1965-66). 1975-76: 376.6 abroad, 306.0 rest of India.
  - 1E total_gfcf_pct_sdp: 16.2 (1965-66), 15.1 (1966-67), 16.7 (1975-76). All estimated.

## 2. Comparators, 1960-75 (`2A` to `2C`)

Files: `2A_comparator_macro_panel_1960_75.csv`, `2B_tfp_growth_accounting.csv`, `2C_devaluations_and_literacy.csv`.

- Years: 2A 1960 to 1975, five countries (South Korea, Taiwan, Singapore, Sri Lanka, India). 2B: Young (1966-90 and subperiods), Kim & Lau (periods of 1953-90 to 1964-90), Collins & Bosworth (1960-73). 2C: devaluations 1960-1974, literacy around 1960.
- Reported vs estimated: 2A 80 reported, 0 estimated. 2B 0 reported, 17 estimated. 2C 14 reported, 0 estimated. Total 94 reported, 17 estimated.
- Key figures:
  - 2A real_gdp_growth_pct, South Korea 1966 to 1973: 12.2, 5.9, 11.3, 13.8, 8.8, 9.2, 5.9, 14.4. Investment_pct_gdp 1966 to 1973: 21.6, 21.9, 25.9, 28.8, 24.7, 25.1, 20.9, 25.2.
  - 2A India 1966: real_gdp_growth_pct -0.1, investment 18.4, saving 15.6. India 1965: real_gdp_growth_pct -3.7.
  - 2A Singapore 1964: real_gdp_growth_pct -3.8, export_growth_pct -20.2. Singapore 1974: investment 44.6, fdi_pct_gdp 11.4.
  - 2B tfp_growth_pct_pa: South Korea 1.7 of 10.3 output growth (Young, 1966-90). Taiwan 2.1 of 9.4 (Young, 1966-90). Singapore 0.2 of 8.7 (Young, 1966-90). Kim & Lau give 0.0 for all three NICs. Collins & Bosworth India 0.1 of 3.3 (1960-73).
  - 2C devaluations: India 1966-06-06, 4.76 to 7.50 INR per USD, 36.5%. Sri Lanka 1967-11-22, 4.76 to 5.95 LKR, 20.0%. South Korea 1964-05-03, 130.0 to 255.0 Won, 49.0%. Taiwan 1960-07-01, 36.38 to 40.00 NT$, 9.1%.
  - 2C literacy_rate_1960_pct: South Korea 70.6, Sri Lanka 75.0, Taiwan 54.0, Singapore 52.6, India 27.8.
- Means I computed from 2A (1966-73, not in the source): South Korea growth 10.2%, investment 24.3%; Taiwan 11.0%, 25.4%; Singapore 12.6%, 32.1%; Sri Lanka 4.2%, 16.2%; India 3.4%, 17.4%.

## 3. India's 1966 devaluation (`3A` to `3B`)

Files: `3A_india_1966_trade_prices_inflation.csv`, `3B_aid_conditions_1966_devaluation.csv`.

- Years: 3A fiscal 1965-66 to 1969-70. 3B the conditions attached to the June 1966 devaluation, 1965-69.
- Reported vs estimated: 3A 5 reported, 0 estimated. 3B 6 reported, 0 estimated. Total 11 reported.
- Key figures:
  - 3A exports_rs_cr and exports_usd_mn: 805.6 and 1692.4 (1965-66), 1156.5 and 1624.3 (1966-67), 1198.7 and 1598.3 (1967-68). Implied Rs/USD is 4.76, 7.12 and 7.50, matching the file's note.
  - 3A export_unit_value_inr_index_1958_100: 113.0 (1965-66) to 169.0 (1966-67). The US$ index stays at 113.0 across the same change.
  - 3A wpi_inflation_pct: 13.9 (1966-67), 11.6 (1967-68), -1.1 (1968-69). cpi_inflation_pct: 12.9, 11.5, -0.6 for the same years.
  - 3B COND-01: 36.5% devaluation (Rs. 4.76 to 7.50 per USD, +57.6% in rupee price of FX). Net effective devaluation estimated at about 21-25% for exports and 40-45% for imports.
  - 3B COND-02: US$ 900 million a year pledged for 3 years, US$ 2.7 billion in total.
  - 3B COND-06: fertiliser imports from about 413k to about 898k nutrient tonnes (1965-66 to 1966-67).

## Gaps Hydrogen listed

Hydrogen gave no separate gaps section. The gaps below are the ones the answer states in its own notes:
- 1E: Kerala GFCF was not published annually by the BES before the late 1970s. All 21 rows are estimates from plan outlays plus ASI capital and construction proxies.
- 1B: no ASI survey for 1972. The 1972 row is interpolated. The 1955-58 rows come from Census of Manufactures and Factories Act returns, with a coverage break at 1959.
- 1A: 1955-56 to 1959-60 are backcasts. 1971-72 to 1975-76 are spliced to the 1960-61 price base using 1970-71 growth rates.
- 2B: TFP figures come from three papers (Young 1995; Kim & Lau 1994; Collins & Bosworth 1996), not from annual series. Kim & Lau give one 0.0 value per country.
- 2C: literacy is a single figure per country around 1960, not an annual series.

## Scout notes

- PASS: every 1A row sums (primary + secondary + tertiary = total), and every 1D abroad row sums to its total. 1E public + private equals total in every row.
- PASS: Kerala SDP grows about 3.3% a year from 1960-61 to 1969-70 (432.2 to 580.7 crore). Per-capita grows about 1.0% a year. The implied population rises about 2.3% a year, which fits Kerala's growth.
- FLAG: 1E public shares do not match the outlays cited in its source column. 1955-56 gives 5.2% of SDP, about Rs 19.6 crore, against a cited outlay of Rs 25.9 crore over five years. 1973-74 gives about Rs 50.7 crore against Rs 73.2 crore, and 1975-76 gives about Rs 54.9 crore against Rs 95.6 crore. The basis is unclear.
- FLAG: 1A 1970-71 is labelled reported, but its note says it is on the 1970-71 base (Rs 1254.64 crore), while the rest of the series is in 1960-61 prices. Tertiary output also jumps 21.8% in that one year (175.8 to 214.1). Check the price base at this splice.
- FLAG: 1B 1959 is a coverage break, not growth. Gross output rises 9.3% and net value added 9.8% in the first ASI year.
- PASS: 2A Korea's 1966-73 growth averages 10.2%, a little above the 8-10% band. Taiwan, Singapore and the others are plausible for their periods. Singapore 1964 (-3.8% growth, -20.2% export growth) is attributed to Konfrontasi, so it is worth confirming if used.
- FLAG: 2A India 1965 -3.7% and 1966 -0.1%, then 1967 +8.1%. The pattern fits the 1965-66 drought, but the years may be calendar against fiscal. 2A India 1966 US$ export growth is -8.2%, while 3A 1966-67 US$ exports fall 4.0%. The two bases do not reconcile.
- PASS: the rupee moves 4.76 to 7.50 in June 1966 (36.5% fall in USD value; +57.6% in rupees per dollar), as expected. 3A implied rates match. 2C percentage changes recompute from the old and new rates.
- FLAG: 2C South Korea row dated 1961-02-02 says "100.0 Hwan to 130.0 Hwan (130 Won post-1962 reform)". It mixes Hwan and Won in a 1961 row, and the 1962 reform comes later. Check the unit and date.
- PASS: 2B tfp_share_of_growth_pct equals TFP / output growth in all 17 rows (checked by script).
- FLAG: 1C cement drops from 55.8 (1958) to 48.4 (1959) and back to 62.5 (1960). It may be real or noise, so check before using.
