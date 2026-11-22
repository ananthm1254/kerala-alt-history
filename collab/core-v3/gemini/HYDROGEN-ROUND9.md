# Hydrogen, round 9: data for the remaining engines (prompt E)

Source: Gemini Hydrogen (medium), https://share.gemini.google/2FHs79vcA3Ao, created 22 November 2026.
Full text: `raw/hydrogen-round9.txt`. Tables: `hydrogen-r9/` (20 CSVs, 379 data rows, split by script).
Split by `C:/Users/anant/AppData/Local/Temp/claude/4d1b5d278d1e03e0/4ecb60e5-d961-4266-868c-b0b38901bb60/scratchpad/split_r9.py`.
Condensed by Claude (Haiku). Values are copied as Gemini gave them; they have not been checked against the printed sources. The scout notes at the end are internal-consistency checks only.

Notes on the split:
- Table 1A (power stations) has no header line in the raw text. The header was added by hand in the script.
- The 8 source index ends with one footer line ("Continue this chat ...") that is not data. It was dropped.
- Every table keeps Gemini's `status` and `source_or_method` columns, except the 1A header, which the script adds.

## 1. Power (`1A_power_stations.csv`, `1B_power_generation_consumption_finance.csv`)

- Years: stations 1940-1987 (commissioning years); system table 1951-1991 (Kerala 1951, 1956, 1961, 1966, 1971, 1976, 1981, 1986, 1991; district rows 1961-1991).
- Reported vs estimated: 1A 14 reported, 1 estimated. 1B 15 reported, 6 estimated (Kerala 1951, South Canara 1961, Shenkottai 1961, 1971, 1981, 1991).
- Key figures:
  - Idukki_Stage_I, 1976, 390.00 MW (3x130 MW, Feb-Oct 1976).
  - Kerala 1971: installed_cap_mw 546.5, gross_gen_mu 2126.0, net_import_mu -346.2 (net export).
  - Kerala 1981: villages_electrified 1268, pct_villages_electrified 100.0.
  - Kerala 1991: installed_cap_mw 1476.5, gross_gen_mu 5494.0, net_import_mu 1368.0.
  - Kerala kseb_avg_tariff_paise_kwh: 23.5 (1981), 61.4 (1991).

## 2. Transport and irrigation (`2A_roads_vehicles_rail.csv`, `2B_cargo_ports.csv`, `2C_irrigated_area_by_source.csv`, `2D_irrigation_projects.csv`)

- Years: roads 1956-1991 (Kerala, South Canara, Kanyakumari 1961-1991, Shenkottai 1961-1991). Cargo 1951-1991. Irrigated area 1956-1991. Projects: start and completion years 1897-1998.
- Reported vs estimated: 2A 16 reported, 4 estimated (Shenkottai). 2B 22 reported. 2C 16 reported, 4 estimated (Shenkottai). 2D 21 reported.
- Key figures:
  - Kerala 1991 total_road_km 136148; motor_vehicles_total 648215; rail_total_km 984.
  - Cochin Port 1991 total_cargo_000t 7275 (imports 6218, exports 1057).
  - Kerala 2C net_irrigated_000ha 431.0 (1971), 228.1 (1976, after the EARAS land-use revision), 333.4 (1991).
  - Kallada major project: start 1961, completion 1998, net ayacut 53514 ha.
  - Pechiparai Dam (Kanyakumari): completion 1906, net ayacut 14200 ha.

## 3. Migration before and after 1973 (`3A_keralite_migrant_stocks_1951_71.csv`, `3B_gulf_stocks_remittances.csv`, `3C_survey_1987_and_tn_inmigration.csv`)

- Years: 3A 1951-1971 (four destinations, Kerala and South Canara). 3B 1971-1991 (Kerala 1971, 1973, 1976, 1978, 1980, 1983, 1987, 1991; South Canara and Kanyakumari 1981 and 1991). 3C 1951-1991 (1987 survey breakdown; Tamil Nadu-born stock in Kerala 1951-1991).
- Reported vs estimated: 3A 7 reported, 7 estimated. 3B 3 reported, 9 estimated. 3C 11 reported, 1 estimated.
- Key figures:
  - Kerala-born in Madras/TN: 276500 (1961, reported), 364200 (1971, reported).
  - Kerala-born in Malaya and Singapore: 69200 (1971, reported). Ceylon: 21500 (1971, estimated).
  - Gulf emigrant stock, Kerala 1987: 300900 (reported). Return emigrants 1970-86: 81719.
  - Remittances, Kerala 1987: Rs 1084 crore, 13.1% of NSDP (reported).
  - 1987 out-migrants: total 682300; overseas 330700; Gulf 300900 (44.1%); rest of India 351600 (51.5%).
  - TN-born stock in Kerala 1991: 248920 (reported).

## 4. Disputes and disasters (`4A_industrial_disputes.csv`, `4B_floods_droughts_landslides.csv`, `4C_epidemic_deaths.csv`)

- Years: disputes 1957-1991 (Kerala full run; South Canara and Kanyakumari 1971, 1981, 1991). Floods and droughts 1955-1992 (more before 1968). Epidemic deaths 1951-1991.
- Reported vs estimated: 4A 35 reported, 6 estimated. 4B 18 reported, 1 estimated. 4C 15 reported, 2 estimated (Kerala 1951, South Canara 1961).
- Key figures:
  - Kerala 1957: 250 disputes, 185935 workers, 1004.4 thousand mandays lost.
  - Kerala 1976 (Emergency trough): 41 disputes, 8946 workers, 67.8 thousand mandays.
  - Kerala 1961 flood: 115 deaths, 52400 houses damaged, Rs 18.5 crore damage.
  - Kerala 1983 drought: 412.0 thousand ha crop area affected, Rs 185.0 crore damage, 0 deaths recorded.
  - Kerala 1961 epidemic deaths: smallpox 890, cholera 145, malaria 84, enteric 2140, total 3259.

## 5. Environment (`5A_forest_area.csv`, `5B_fish_catch_fleet.csv`, `5C_river_sand_mining.csv`)

- Years: forest 1951-1991 (Kerala, South Canara, Kanyakumari, Shenkottai). Fish catch 1956-1991 (Kerala, South Canara, Kanyakumari). Sand mining 1961-1991, all estimates.
- Reported vs estimated: 5A 16 reported, 5 estimated (Kerala 1951, Shenkottai). 5B 16 reported. 5C 11 estimated, 0 reported.
- Key figures:
  - Kerala recorded forest: 10412 sq km (1956, 26.8% of 38863 sq km); 11278 (1976, 29.0%); 11222 (1991, 28.9%).
  - Kerala marine catch (000 t): total 268.6 (1961), 564.2 (1991). Mechanised trawlers 142 (1961) and 3890 (1991).
  - Kerala est_river_sand_000t: 420 (1961), 2850 (1981), 6840 (1991). No official tonnage register exists (Hydrogen's own note).

## 6. Justice (`6_crime_police_courts.csv`)

- Years: 1961-1991 (Kerala 1961-1991 at 5-year steps; South Canara and Kanyakumari 1961, 1971, 1981, 1991).
- Reported vs estimated: 15 reported, 0 estimated.
- Key figures:
  - Kerala total IPC cases: 15842 (1961), 71428 (1991).
  - Kerala civil and armed police strength: 12840 (1961), 35890 (1991).
  - Kerala high court pending: 14210 (1961), 118640 (1991). Subordinate courts: 84600 (1961), 448200 (1991).

## 7. Earlier gaps (`7A_land_reform_implementation.csv`, `7B_plan_outlay_expenditure.csv`, `7C_exports_abroad_vs_india.csv`)

- Years: land reform 1970-1991 (Kerala annual; South Canara 1981, 1991; Kanyakumari 1981). Plans 1951-1992 (ten plan periods). Exports 1956-1991 (1956, 1961, 1971, 1981, 1991; South Canara and Kanyakumari 1981, 1991).
- Reported vs estimated: 7A 25 reported. 7B 10 reported. 7C 5 reported, 29 estimated.
- Key figures:
  - Kerala tenancy cases, cumulative: disposed 3650400, allowed 2467400 (1991). Surplus land taken over 81240 acres, distributed 57640 acres (1991).
  - Plans, approved vs actual (Rs crore): Second Plan 87.00 vs 80.22 (92.2%); Sixth Plan 1550.00 vs 1645.28 (106.1%); Two Annual Plans 1342.00 vs 1284.60 (95.7%).
  - Kerala 1991 exports, foreign vs rest of India (Rs crore): cashew 669.09 vs 48.50; natural rubber 12.40 vs 742.00.

## Gaps Hydrogen listed (not found)

Hydrogen gave no separate gaps section. Its own admissions and the gaps visible in the tables:

- River sand (5C): no published annual tonnage before the late 1990s. All 11 rows are estimates from construction ratios.
- Gulf stocks (3B): Kerala has only eight years (1971, 1973, 1976, 1978, 1980, 1983, 1987, 1991). Five of them are estimates. The 1987 split by destination is only in 3C.
- Ceylon and Malaya (3A): Ceylon is all estimates. Malaya 1961 is interpolated.
- Rest-of-India exports (7C): 29 of 34 rows are estimates. Only natural rubber is reported.
- Minor irrigation (2D): no Kerala figures. Only one South Canara cluster row (1956-1991, vented dams and lift schemes).
- Power finances (1B): KSEB surplus and deficit, and tariff, are given only for Kerala and only at the census-year rows.
- Migration remittances by destination country: not given for any year other than 1987.

## Scout notes

- 1B Kerala 1986: gross 5357 + net import 412 = 5769 MU, but internal consumption is 4032 MU (30% loss). Other Kerala years show 15-21% losses. Check before use.
- 1B against 1A capacity: 1961 table 137.5 MW vs 162.5 MW from the station rows commissioned by 1961. 1966 table 192.5 MW vs about 360.5 MW from first-phase station capacities. 1971, 1976, 1986 and 1991 match the station sums.
- 1B revenue against sales x tariff: revenue is 1.1-1.3 times (internal consumption x tariff) in each Kerala year checked (1971 to 1991). Plausible.
- 3B remittances as % of NSDP recompute from Rs crore to within 0.1 in every Kerala row checked.
- 3B and 3C 1987 agree: Gulf 300900; overseas 330700; out-migrants 682300; return 81719. 1980 Gulf 186545 vs the note "90% of 2.10 lakh" (about 189000), a minor gap.
- 3B 1987 to 1991 jump: Gulf stock 300900 to 568000 (+89%) and remittances Rs 1084 to 1890 crore in four years. The 1991 row is back-cast from a 1998 survey. Implausibly steep; check before use.
- Row totals match their parts in every row checked: 4C epidemic totals, 6 crime heads vs total IPC (Kerala 1991: 71428), 5B fish totals, 2A road totals, 2B Cochin cargo.
- 6 high court pending is 0 for South Canara and Kanyakumari in every year. Treat as not recorded, not as zero pendency.
- 2C implied net sown area (net irrigated / net_irrigated_pct_nsa): about 1.81 million ha in 1956 and 2.25 million ha in 1991 for Kerala. The denominator drifts; check the pct column's definition.
- 2A odr_village_panchayat_km: Kerala 14890 km (1961) to 46820 km (1966). This is a definitional break (Panchayat roads transferred under the 1960 Act), not growth. Do not compare across it.
