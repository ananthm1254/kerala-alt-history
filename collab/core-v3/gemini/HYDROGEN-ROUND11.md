# Hydrogen, round 11: banking depth 1955-1980 (prompt B)

Source: Gemini Hydrogen (medium), https://share.gemini.google/wUjEl8j0QYyC, created 23 November 2026.
Full text: `raw/hydrogen-round11.txt`. Tables: `hydrogen-r11/` (24 CSVs, 560 data rows).
Condensed by Claude (Haiku). Values are copied as Gemini gave them; they have not been checked against the printed sources. The scout notes at the end are internal-consistency checks only.

Notes on the split:
- The raw answer has no ` | ` tables. Each table is a `Code snippet` CSV block under a numbered sub-heading (1.1 to 3.3). All 24 blocks were split by `C:/Users/anant/AppData/Local/Temp/claude/4d1b5d278d1e03e0/82c4830f-509f-4952-b73f-084ea95b75de/scratchpad/split_r11.py`.
- Gemini left unquoted commas inside 8 note or event fields. The splitter re-joined them and the fields are now quoted: `1B` (Travancore-Cochin note), `1C` (Malabar 1969 note), `1G` (India 1955 note), `1I` (Kerala 1980 note), `1K` (1980 note), `1L` (CRR 1974 and 1976 notes), `2G` (South Korea 1961 and 1972 rows). Values are unchanged.
- Every one of the 560 data rows appears verbatim in the raw text (checked after the split).
- Prose notes that are not CSV rows (the preamble on territory, reporting dates and estimation flags; the 1.5 and 1.6 notes; the 3.1 note) are in no file. The 3.1 note is summarised below.
- Every table keeps Gemini's `status`, `source` and `note` columns. Tables 2A to 2G have no status column; their notes carry the Reported/Estimated flag where given.
- Reported and estimated counts come from the note text: a row with "Estimated" or "Interpolated" counts as estimated; a row with "Reported" counts as reported.

## 1. Kerala, Madras/Mysore and India, 1955-1980 (`1A` to `1N`)

Files: `1A_bank_offices.csv`, `1B_population_per_office.csv`, `1C_deposits_credit_rs_crore.csv`, `1D_credit_deposit_ratio.csv`, `1E_deposits_credit_share_of_income.csv`, `1F_currency_share_broad_money.csv`, `1G_postal_small_savings.csv`, `1H_co_op_bank_deposits_loans.csv`, `1I_chitty_kuri_turnover.csv`, `1J_rbi_bank_rate.csv`, `1K_deposit_lending_rates.csv`, `1L_slr_crr.csv`, `1M_priority_sector_advances.csv`, `1N_term_lending_institutions.csv`.

- Years: India 1955 to 1980. Kerala, Travancore-Cochin, Malabar and South Canara 1955 to 1980 in irregular steps. 1J is annual except 1956. 1N covers 1961 to 1980, selected years.
- Reported vs estimated (rows): 1A 47 reported, 1 estimated (48 rows). 1B 17 reported, 9 estimated (26). 1C 44 reported, 4 estimated (48). 1D 22 reported, 2 estimated (24). 1E 22 reported, 2 estimated (24). 1F 26 reported (26). 1G 12 reported, 5 estimated (17). 1H 30 reported (30). 1I 4 reported, 6 estimated (9). 1J 25 reported (25). 1K 19 reported (19). 1L 14 reported (14). 1M 16 reported (16). 1N 40 reported (40).
- Key figures:
  - 1A India scheduled commercial bank offices: 2858 (1955), 4390 (1961), 12013 (1971, end-June). Kerala: 242 (1961), 601 (1969), 978 (1972).
  - 1B persons per office, India: 104000 (1960), 82000 (1965), 41000 (1972). Kerala: 72000 (1960), 35000 (1969), 22000 (1972).
  - 1C aggregate deposits, Rs crore: Kerala 43.2 (1960), 152.5 (1969), 246.8 (1972). India 1746 (1960, end-March 1961 basis), 4646 (1969), 7610 (1972). Kerala bank credit: 27.8 (1960), 104.9 (1969), 175.4 (1972).
  - 1D credit-deposit ratio, percent: India 75.6 (1960), 77.6 (1965), 77.5 (1969), 72.0 (1972). Kerala 64.4 (1960), 62.3 (1965), 68.8 (1969), 71.1 (1972).
  - 1E deposits as share of income, percent: India deposits/NNP 12.4 (1960), 13.5 (1965), 14.1 (1969). Kerala deposits/NSDP 10.0 (1960), 12.1 (1965), 13.4 (1969), 19.8 (1975). The 1969 and 1975 Kerala NSDP figures do not match round 10; see scout notes.
  - 1F currency share of M3, percent: India 53.0 (1960), 51.9 (1961), 49.5 (1965), 41.7 (1969), 38.0 (1971).
  - 1J RBI Bank Rate, percent: 4.00 (1961), 6.00 (1965 to 1967), 5.00 (1968 to 1970), 6.00 (1971), 9.00 (1974 to 1980).
  - 1L SLR and CRR: SLR 25.00 of NDTL (1964), 29.00 (1972). CRR 3.00 of NDTL (1962, unified rate).
  - 1M priority-sector advances, Kerala SCBs: Rs 24.8 crore, 23.6 percent (1969); Rs 112.4 crore, 35.3 percent (1975).
  - 1N term lending, Kerala: KFC sanctions Rs 0.42 crore (1961, FY 1961-62); KSIDC sanctions Rs 0.35 crore (1961). IDBI sanctions Rs 21.3 crore (1964), Rs 73.3 crore (1970).
- 1961 and 1971 for this item: Kerala offices 242 (1961), no 1971 Kerala office count. India offices 4390 (1961), 12013 (1971). India currency share 51.9 (1961), 38.0 (1971). India bank rate 4.00 (1961), 6.00 (1971). India deposits and credit have no 1961 or 1971 row in 1C or 1D; the 1961 figure 1961.0 Rs crore appears only in 3B.

## 2. South Korea, Taiwan, Malaysia, Ceylon, 1955-1980 (`2A` to `2G`)

Files: `2A_m2_gdp.csv`, `2B_bank_deposits_gdp.csv`, `2C_private_credit_gdp.csv`, `2D_gross_domestic_saving_gdp.csv`, `2E_gross_fixed_investment_gdp.csv`, `2F_real_deposit_rate.csv`, `2G_financial_reform_dates.csv`.

- Years: 1955, 1960, 1965, 1970, 1975, 1980 for 2A to 2E (five-year steps). 2F has the same years plus 1968 for South Korea only. 2G lists reform dates, 1961 to 1977.
- Reported vs estimated (rows): 2A 23 reported, 1 estimated (24 rows). 2B 23 reported, 1 estimated (24). 2C 23 reported, 1 estimated (24). 2D 23 reported, 1 estimated (24). 2E 23 reported, 1 estimated (24). 2F 23 reported, 2 estimated (25). 2G 17 rows, no status column.
- Key figures (percent of GDP unless stated):
  - 2A M2/GDP, South Korea: 11.4 (1960), 12.1 (1965), 32.5 (1970), 31.1 (1975), 32.9 (1980).
  - 2A M2/GDP, others: Taiwan 21.8 (1960), 33.4 (1965), 41.6 (1970), 55.8 (1975), 64.2 (1980). Malaysia 28.6 (1965), 34.4 (1970). Ceylon 29.1 (1965), 27.8 (1970), 21.4 (1975).
  - 2B bank deposits/GDP, South Korea: 9.8 (1965), 28.4 (1970). The file's note gives time and savings deposits as 3.8 (1965) and 21.3 (1970).
  - 2C private credit/GDP, South Korea: 12.8 (1965), 32.1 (1970), 35.6 (1975).
  - 2D gross domestic saving/GDP, South Korea: 7.4 (1965), 15.7 (1970), 18.6 (1975).
  - 2E gross fixed investment/GDP, South Korea: 14.8 (1965), 25.5 (1970), 26.8 (1975).
  - 2F real deposit rate, percent per annum, South Korea: 12.6 (1965), 15.2 (1968), 6.8 (1970), -8.3 (1975), -4.1 (1980). The 1955 value is -38.5 (estimated).
  - 2G Korea reform dates: 1961-06-14 (commercial banks nationalised), 1965-09-30 (interest rate reform), 1972-08-03 (Presidential Emergency Decree), 1974-01-01 (National Investment Fund and HCI credit).
- Korea before and after 1965: M2/GDP 12.1 (1965), 32.5 (1970). Bank deposits/GDP 9.8 (1965), 28.4 (1970). The 1965 reform is dated 1965-09-30 in 2G.

## 3. Kerala's bank failures of 1960-61, and deposit insurance from 1962 (`3A` to `3C`)

Files: `3A_kerala_bank_failures_1960_61.csv`, `3B_deposit_growth_1959_65.csv`, `3C_deposit_insurance_1962_80.csv`.

- Years: 3A 11 banks, event dates 1960-05-30 to 1961-02-04. 3B 1959 to 1965. 3C 1962 to 1980.
- Reported vs estimated (rows): 3A 11 reported (of 11). 3B 14 reported (of 14). 3C 7 reported (of 7).
- Key points:
  - Palai Central Bank Ltd (Palai): event date 1960-08-08; liquidation order 1960-12-05; deposits Rs 9.82 crore; 25 branches; depositor recovery 63.5 percent (Gemini's figure).
  - Laxmi Bank Ltd (Akola, Maharashtra, not a Kerala bank): event date 1960-05-30; liquidation June 1960; deposits Rs 2.45 crore; recovery 45.0 percent. Gemini says its collapse alongside Palai triggered the Deposit Insurance Act 1961.
  - Nine other Kerala and South Indian banks (3A) were under moratoria between 1960-10-25 and 1961-02-04. Their deposits sum to Rs 7.50 crore (sum of the nine rows). Each was amalgamated (State Bank of Travancore, Canara Bank, South Indian Bank, Federal Bank, Punjab National Bank) with 100.0 percent recovery. The 3A note says Rs 8.1 crore; see scout notes.
  - 3B Kerala SCB deposits: Rs 45.8 crore (1959), 43.2 crore (1960, -5.7 percent), 48.9 crore (1961, +13.2 percent), 56.4 crore (1962, +15.3 percent), 93.4 crore (1965, +18.1 percent). The file says Kerala deposits peaked at Rs 47.6 crore in June 1960.
  - 3B India SCB deposits: Rs 1827.0 crore (1959, end-Dec), 1807.0 (1960, -1.1 percent), 1961.0 (1961, +8.5 percent), 2185.0 (1962, +11.4 percent), 3073.0 (1965, +12.1 percent).
  - 3C deposit insurance: started 1962-01-01 with a Rs 1500 limit; 23.1 percent of deposits insured (1962), 25.8 percent (1965). Limit raised to Rs 5000 (1968-01-01), Rs 10000 (1970-04-01), Rs 20000 (1976-01-01), Rs 30000 (1980-07-01). Insured share of deposits 74.8 percent by 1980.

## Scout notes (internal consistency, no web research)

1. Kerala NSDP conflicts with round 10. Table 1E gives Kerala NSDP Rs 1138 crore (1969) and Rs 2228 crore (1975). Round 10 gave total NSDP Rs 580.7 crore (1969-70) and Rs 722.7 crore (1975-76). The 1960 value agrees (Rs 432 crore here, Rs 432.2 crore in round 10). The 1969 and 1975 deposit/NSDP ratios (13.4 and 19.8) depend on the figure used. Could be a unit or definition change. Needs a decision.
2. Bank failures sum: the nine non-Palai Kerala banks in 3A sum to Rs 7.50 crore; the 3A note says Rs 8.1 crore. Palai's liquidation date also differs: 3B says "Palai liquidation in Aug 1960"; 3A gives a liquidation order of 1960-12-05.
3. India deposits have two bases: 1C gives Rs 1746 crore (1960) and 2950 (1965), end-March basis; 3B gives Rs 1807.0 (1960) and 3073.0 (1965), end-December basis. Both are labelled "Reported".
4. Currency share rounding (1F): 2098/3964 = 52.9 (stated 53.0); 4010/9639 = 41.6 (stated 41.7); 6705/22480 = 29.8 (stated 29.9). Other rows reproduce.
5. Year convention: several rows are labelled by year but dated to an end-March or FY basis (1C, 1F, 1G, 3B). The 1L CRR rows show the rate on the effective date, not at year end (1973 row 5.00, note says raised to 7.00 in Sept 1973; 1974 row 5.00, note says cut to 4.00 by 28 Dec 1974; 1976 row 5.00, note says raised to 6.00 in Nov 1976).
6. Lending rate: 1K gives the 1980 ceiling as 19.40; the 1979 note in the same table says 19.50 from July 1980 including interest tax. Minor.
7. Korea real deposit rates (2F) do not all reproduce from the stated inputs with the Fisher formula. 1955: 12% nominal vs 68% CPI gives -33.3; file has -38.5. 1980: 22.9 vs 28.7 gives -4.5; file has -4.1. 1965: 30% ceiling vs 13.6% CPI gives 14.4; file has 12.6 (the nominal rate used is not stated). Most other rows reproduce to about 0.1 point.
8. Korea 1972 deposit rates were "cut to 12%" (2G) and the 1975 nominal rate is 15.0 after the 1972 Decree (2F). Not a contradiction on its own; the file does not say what the rate was in between.
9. Checks that pass: 1D credit-deposit ratios recompute to within 0.1 point. 1E deposits/NNP and credit/NNP recompute. 1H India co-op totals add up (StCB + DCCB). 1M priority-sector figures agree with 1C Kerala credit (24.8 = 23.6 percent of 104.9; 112.4 = 35.3 percent of 318.6; 384.6 = 39.1 percent of 982.4). 2A M2 is at or above 2B deposits in every row. 3B growth rates recompute. 1A offices times persons per office gives Kerala populations of about 21 million (1969) and 25.2 million (1980), consistent with the file.
10. Unchecked claims: 3C says commercial banks fell from 292 (1961) to 109 (1965). The count basis is not stated and the figure is not in the tables. Also unchecked: that India was the second country after the USA to introduce deposit insurance.
11. Missing years: Kerala deposits and credit for 1961 and 1971 are absent from 1C, 1D and 1E (only 3B has Kerala 1961, Rs 48.9 crore). India deposits/NNP and credit/NNP are absent for 1961 and 1971. Kerala offices are absent for 1971. Items 2A to 2F are five-year steps, so there is no year-by-year series for the comparators.
12. Gemini's Reported flag is its own claim. The sources it names were not checked here.

## Claude's note on scout note 1 (2026-11-23)

The two NSDP series are most likely on different price bases rather than in conflict:
- Round 10's 432.2 to 580.7 (1960-61 to 1969-70) grows about 3.3% a year, which is a real (constant 1960-61 prices) rate.
- Round 11's 1,138 (1969) and 2,228 (1975) imply about 11% a year nominal, which fits current prices in a decade of 6-8% inflation.

Deposits are nominal, so the current-price series here is the right denominator. Round 11's deposit/NSDP ratios (13.4% in 1969,
19.8% in 1975) stand. This is a judgement, not a checked fact; it is logged and needs no more research (memory: good enough).
