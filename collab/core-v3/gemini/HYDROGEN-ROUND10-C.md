# Hydrogen, round 10 C: Malaysia 1957-2010

Source: Gemini Hydrogen (medium), https://share.gemini.google/5uSSOenPlaHv, created 22 November 2026.
Full text: `raw/hydrogen-round10-C.txt`. Tables: `hydrogen-r10c/` (9 CSVs, 142 data rows, split by script).
Prompt: `PROMPTS-ROUND10.md`, Prompt C (Malaysia as the realistic path for the kingdom).
Condensed by Claude (Haiku). Values are copied as Gemini gave them; they have not been checked against the printed sources. The scout notes at the end are internal-consistency checks and magnitude checks only.

Notes on the split:
- The naive splitter drops any row whose notes field holds an unquoted comma. Here 8 plan rows (`3B`), 2 FTZ rows (`4B`, 1972 and 1995) and 5 TFP rows (`7A`, all but Collins & Bosworth 1960-94) have commas in the last column. They were repaired by joining the trailing fields into the last column (`status_and_source`, `key_thrust_and_source` or `notes_and_source`). No values changed and no rows were dropped.
- Every table keeps Gemini's last column (status or source) as the provenance label.
- Row counts: 1A 54 (1957-2010 annual), 2A 12 (every five years), 3A 15, 3B 8, 4A 12, 4B 7 (1972-2000, not 2005 as the header says), 5A 16, 6A 11, 7A 7. Total 142.
- Status counts below are row-level. A row is "reported" if its label says Reported only, "estimated" if Estimated only, and "mixed" if it has both. Mixed rows are not split figure by figure.

## 1. Growth, per head and population, 1957-2010 (`1A`)

Files: `1A_growth_percap_population_1957_2010.csv`.

- Years: 1957 to 2010, annual.
- Reported vs estimated: 51 reported, 3 estimated (1957-1959, deflated from Malaya nominal series). 0 mixed. Note that the 1960-1989 rows are labelled "Reported" although the PPP column is back-cast (see scout notes).
- Key figures:
  - real_gdp_growth_pct: 2.4 (1957), 0.5 (1958), 4.5 (1959), 7.8 (1960), 11.7 (1973), 0.8 (1975), -1.0 (1985), -7.4 (1998), -1.5 (2009), 7.5 (2010).
  - gdp_pc_const_2010_usd: 1235 (1960), 3437 (1985), 4139 (1990), 5803 (1998), 8248 (2010).
  - gdp_pc_ppp_intl_usd: 2021 (1960), 6775 (1990), 11241 (1998), 20426 (2010).
  - population_millions: 6.28 (1957), 8.16 (1960), 17.53 (1989), 28.21 (2010). The step from 6.70 (1959) to 8.16 (1960) is a series break (see scout notes).
- Averages of real growth (arithmetic means of the annual figures; computed by Claude, not in the source):
  - 1966-1973: 7.71%
  - 1974-1984: 7.16%
  - 1985-1996: 7.58%
  - 1999-2010: 5.12%

## 2. Sector shares of GDP and employment, 1957-2010 (`2A`)

Files: `2A_sector_shares_gdp_employment_1957_2010.csv`.

- Years: 1957, 1960, 1965, 1970, 1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010 (every five years, with 1957 and 1960).
- Reported vs estimated: 12 mixed. Broad shares are reported (Malaysia Plan documents, DOSM, BNM). Agricultural and mining sub-splits are estimated.
- Key figures:
  - gdp_agri_total_pct: 39.3 (1957), 13.6 (1995), 8.4 (2005), 10.1 (2010).
  - gdp_agri_rubber_pct: 23.5 (1957), 1.9 (1995), 1.1 (2010).
  - gdp_mfg_pct: 8.5 (1957), 19.7 (1985), 33.1 (1995), 30.7 (2005), 24.5 (2010).
  - gdp_services_const_pct: 45.8 (1957), 54.5 (2010).
  - emp_agri_pct: 58.5 (1957), 31.3 (1985), 13.3 (2010).
  - emp_mfg_pct: 6.4 (1957), 25.9 (1995), 28.7 (2005), 17.7 (2010).

## 3. Investment, saving, FDI and the Malaysia Plans (`3A`, `3B`)

Files: `3A_investment_saving_fdi_1957_2010.csv`, `3B_malaysia_plans_dev_spend_1966_2005.csv`.

- Years: 3A 1957 to 2010 (1957, 1960, 1965, 1970, 1975, 1980, 1982, 1985, 1990, 1995, 1997, 1998, 2000, 2005, 2010). 3B the First to Eighth Malaysia Plans, 1966-1970 to 2001-2005.
- Reported vs estimated: 3A 14 reported, 1 estimated (1957). 3B 8 reported (the file labels each plan with its source table). The 3B figures are actual expenditure, not allocations.
- Key figures, investment shares (3A, % of GDP):
  - gross_capital_formation_pct_gdp: 12.5 (1957), 14.2 (1960), 27.6 (1985), 36.4 (1982, the peak in the table), 43.6 (1995), 26.7 (1998), 23.4 (2010).
  - gross_domestic_savings_pct_gdp: 18.2 (1957), 23.4 (1960), 32.9 (1980), 39.7 (1995), 48.7 (1998), 39.3 (2010).
  - fdi_net_inflows_pct_gdp: 1.8 (1957), 5.2 (1982), 5.3 (1990), 3.0 (1998), 3.6 (2010).
- Key figures, Malaysia Plans (3B, actual development expenditure RM billion, economic sector %):
  - First Malaysia Plan (1MP), 1966-1970: 4.24, economic 63.3%, social 17.7%, security 15.7%, general admin 3.3%.
  - Fourth Malaysia Plan (4MP), 1981-1985: 46.32, economic 60.5%, social 21.5%.
  - Seventh Malaysia Plan (7MP), 1996-2000: 99.03, economic 47.9%, social 31.6%.
  - Eighth Malaysia Plan (8MP), 2001-2005: 170.00, economic 40.4%, social 37.8%.

## 4. Export composition and free trade zones (`4A`, `4B`)

Files: `4A_export_composition_1957_2010.csv`, `4B_free_trade_zones_penang_1972_2000.csv`.

- Years: 4A 1957 to 2010 (every five years). 4B 1972 to 2000 (7 rows).
- Reported vs estimated: 4A 12 reported. 4B 7 reported.
- Key figures, export shares (4A, % of gross merchandise exports):
  - rubber_pct: 59.8 (1957), 7.6 (1985), 1.4 (2010).
  - crude_petrol_lng_pct: 29.0 (1985 peak in the table), 10.4 (2010).
  - total_mfg_pct: 4.8 (1957), 22.4 (1980), 32.8 (1985), 58.8 (1990), 79.6 (1995), 85.2 (2000), 76.3 (2010).
  - ee_semicon_pct (electronics and semiconductors): 0.0 (1957), 10.7 (1980), 17.1 (1985), 33.3 (1990), 52.3 (1995), 61.7 (2000), 41.2 (2010).
- Free trade zones (4B), Penang and Bayan Lepas:
  - 1972: 10 firms, 4,500 employment, national FTZ share of manufactured exports 1.2%, Penang E&E exports RM 0.04 billion.
  - 1980: 48 firms, 47,200 employment, share 26.8%.
  - 1990: 94 firms, 88,400 employment, share 45.1%, E&E exports RM 11.40 billion.
  - 1995: 128 firms, 136,200 employment, share 52.4%, E&E exports RM 34.80 billion.
  - 2000: 152 firms, 154,600 employment, share 55.0%, E&E exports RM 88.50 billion.
- Prose facts in the same section: Free Trade Zone Act 1971; Bayan Lepas FTZ opened August 1972; Prai FTZ added around 1980.

## 5. External sector, ringgit and crises (`5A`)

Files: `5A_exchange_reserves_debt_1957_2010.csv`.

- Years: 1957, 1960, 1965, 1970, 1973, 1975, 1980, 1985, 1986, 1990, 1995, 1997, 1998, 2000, 2005, 2010.
- Reported vs estimated: 13 reported, 3 mixed (1957, 1960, 1965: reserves reported, debt estimated from the colonial ledgers).
- Key figures:
  - myr_per_usd_avg: 3.06 (1957-1965, Sterling Currency Board), 2.48 (1985), 3.92 (1998), 3.80 (2000), 3.79 (2005), 3.22 (2010).
  - reserves_months_imports: 7.8 (1957), 4.5 (1985), 3.2 (1997), 5.3 (1998), 8.1 (2010).
  - external_debt_pct_gni: 6.2 (1957), 68.9 (1985), 83.4 (1986, the peak in the table), 62.1 (1998), 54.8 (2010).
  - Regime changes (prose, from BNM): Sterling float ended 21 June 1973; managed float against a trade-weighted basket from September 1975; peg at RM 3.80 from 1-2 September 1998 with selective capital controls; peg abolished 21 July 2005.
- The 1985-86 recession: real GDP -1.0% in 1985 (see section 1). The 1997-98 crisis: real GDP -7.4% in 1998.

## 6. Human capital and labour (`6A`)

Files: `6A_literacy_enrolment_unemployment_1957_2000.csv`.

- Years: 1957, 1960, 1965, 1970, 1975, 1980, 1985, 1990, 1995, 1998, 2000.
- Reported vs estimated: 4 reported, 7 mixed (literacy in intercensal years estimated by interpolation).
- Key figures:
  - adult_literacy_pct: 51.0 (1957), 69.5 (1980), 82.9 (1990), 88.7 (2000).
  - primary_gross_enrol_pct: 82.0 (1957), 97.6 (2000).
  - secondary_gross_enrol_pct: 14.5 (1957), 44.5 (1975), 69.5 (2000).
  - tertiary_gross_enrol_pct: 0.6 (1957), 7.3 (1990), 25.7 (2000).
  - unemployment_rate_pct: 6.0 (1957), 7.4 (1970), 5.1 (1990), 3.1 (1995), 3.1 (2000).
- Prose: the Lewis turning point is dated to 1989-1991; unemployment is said to fall below 4.5% by 1991 (the table has no 1991 row); the real manufacturing wage acceleration (>5-7% p.a.) is asserted in prose only, with no wage series in the file.

## 7. Policy milestones and TFP (`7A`, prose)

Files: `7A_tfp_growth_accounting_studies.csv`. The policy items are prose only; no CSV.

- New Economic Policy (prose): poverty incidence 49.3% (1970) to a 16.7% target (1990), achieved 16.5% in Peninsular Malaysia. Corporate equity 1970: 2.4% Bumiputera, 34.3% non-Bumiputera, 63.3% foreign; 1990 target 30/40/30; 1990 actual (OPP2) 19.3% Bumiputera, 46.8% non-Bumiputera, 25.4% foreign, 8.5% nominee.
- HICOM incorporated November 1980; Proton established May 1983 (70:30 HICOM-Mitsubishi); Proton Saga launched July 1985; HICOM privatized to DRB in 1995 (prose).
- Multimedia Super Corridor launched August 1996; 15 km x 50 km, KLCC to KLIA.
- TFP and output-per-worker rows (`7A`):
  - World Bank (East Asian Miracle 1993), 1960-1989: growth 6.7, TFP 1.1 pa, TFP share 16.4%.
  - Collins & Bosworth (1996), 1960-1973: 4.2, TFP 1.4, share 33.3%. 1984-1994: 4.8, TFP 2.3, share 47.9%. 1960-1994: 4.2, TFP 1.5, share 35.7%.
  - Sarel (1997), 1978-1996: 7.3, TFP 2.0, share 27.4%.
  - Young (1994), 1970-1985: 4.1, TFP 0.4, share 9.8%.
- Reported vs estimated: 7 estimated (all rows are growth-accounting estimates).

## 8. Sources

No CSV. Bibliography in prose: DOSM (National Accounts, Censuses 1957, 1970, 1980, 1991, 2000, LFS, External Trade), BNM Annual Reports 1959-2010, EPU Malaysia Plans, World Bank WDI and IDS, Penn World Table, UNESCO UIS, World Bank (1993), Young (1994), Collins and Bosworth (1996), Sarel (1997), Rasiah (1994, 2001) and Athukorala (2011).

## Gaps Hydrogen listed

Hydrogen did not give a gaps list. The gaps visible in its own text:
- No real-growth series for 1957-1959; they are deflated estimates from the Malaya retail price index.
- The coverage changes: 1957-1965 is Malaya (Federation), 1963 onward adds Sabah and Sarawak, and 1965 onward excludes Singapore. The series do not link cleanly at these dates.
- Agricultural and mining sub-splits, and the 1957-1969 external debt, are estimated.
- Intercensal literacy is interpolated.
- The FTZ table stops at 2000, although its header says 1972-2005 (no 2001-2005 rows).
- No wage series; the wage turning point is prose only.
- No 1991 unemployment row.
- The NEP, HICOM and MSC items have no tables.
- Export growth and the composition table are only every five years.
- 2010 is the last year for all tables, with no 9MP or 10MP spending.

## Scout notes

- Population break 1959 to 1960: 6.70 to 8.16 million (+21.8%), against +3.1% to +3.5% in 1958-59 and +3.2% in 1961. With real growth of 7.8% in 1960, the per-capita levels (1141 to 1235, +8.2%) do not match growth minus population growth (about -14 points). This is a splice break, not a real figure.
- Otherwise, per-capita growth from the levels matches real growth minus population growth to within 1 point in every year 1958-2010, including 1985 (-3.6% per head against -1.0 and 3.1% population growth) and 1998 (-9.7% against -7.4).
- The 1985 (-1.0%) and 1998 (-7.4%) real growth figures match the expected magnitudes. The 3.80 peg from 1-2 September 1998 is consistent with the 1998 average of 3.92 and the 2000 figure of 3.80. The prose intraday low of 4.88 in January 1998 is not in the table.
- PPP per head is a constant 1.64 times constant-price per head in every year 1957-1990 (1885/1152, 2021/1235, 6775/4139), which is the back-cast construction. Those 1960-1989 rows are labelled "Reported", but the prose says the PPP is back-cast, so they should be estimates.
- Savings minus gross investment (an implied current-account balance) is +5.1 points in 1985, +22.0 in 1998 and +15.9 in 2010. The 1998 gap looks large; the sign and size of 1985 need checking before use.
- The implied annual imports (reserves x 12 / months) rise from 0.7 (1957) to 157.8 (2010) billion USD, but fall from 78.0 (1997) to 57.9 (1998), a 26% drop. Check the 1998 reserves or months figure. The 1970 rate of 3.08 also differs from the 3.06 par given in the prose.
- Manufacturing employment falls from 28.7% (2005) to 17.7% (2010), and manufacturing GDP share from 30.7% to 24.5%, while services employment rises from 56.3% to 68.5%. The file attributes this to the 2005-base SNA revision, but an 11-point fall in five years is large and should be checked.
- Growth-accounting rows (`7A`) measure output per worker, not GDP. Their periods do not match the growth table directly: the growth table gives 6.91% for 1960-1989 against the World Bank row of 6.7, and 7.18% for 1970-1985 against Young's 4.1. The Young row is labelled as Malaysia, but the prose says Young's 1994 paper examined the four tigers and only his PWT regression included Malaysia; the source of that row is unclear.
- The FTZ rows end in 2000 (header says 2005). Penang E&E exports of RM 88.50 billion in 2000 are not cross-checked against national exports, which the file does not give.
