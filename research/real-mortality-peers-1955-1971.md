# Real mortality comparators 1955-1971: crude death rate, infant mortality, life expectancy

Researched 2026-12-06. Tags: [S] stated by a source opened in this session; [?] weak; [E] my interpolation (none used in the tables except where marked). Nothing filled from memory.
Year type: calendar. Geography: nation-states as of the period (India = whole country; Ceylon = Sri Lanka; Malaysia = WPP "Malaysia" series, includes Sabah and Sarawak, so not strictly West Malaysia/Malaya; Taiwan = "China, Taiwan Province of China").

## 1. Primary series used (one named series per column)

All six non-Kerala countries: **UN World Population Prospects 2024 revision, "Demographic Indicators, Medium variant", estimates 1950-2023** (file `WPP2024_Demographic_Indicators_Medium.csv.gz`, columns CDR, IMR, LEx, downloaded from https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_Medium.csv.gz ). Values are the modelled UN estimates (smoothed; they blend registration, census and survey data), not the national registration counts. Cross-check: CDR matches the World Bank WDI series SP.DYN.CDRT.IN for 1960-71 (https://api.worldbank.org/v2/country/IND;LKA;MYS;KOR;THA/indicator/SP.DYN.CDRT.IN?format=json&date=1960:1971) and OWID (https://ourworldindata.org/grapher/crude-death-rate, WPP 2024).

### 1a. Crude death rate per 1,000 population, UN WPP 2024 (all [S])
| Year | IND | LKA | MYS | KOR | THA | TWN |
|---|---|---|---|---|---|---|
| 1955 | 21.1 [S] | 13.9 [S] | 15.1 [S] | 16.4 [S] | 17.0 [S] | 9.1 [S] |
| 1956 | 20.7 [S] | 13.1 [S] | 14.3 [S] | 15.2 [S] | 16.6 [S] | 8.8 [S] |
| 1957 | 20.5 [S] | 12.5 [S] | 13.5 [S] | 14.4 [S] | 16.2 [S] | 8.5 [S] |
| 1958 | 20.1 [S] | 11.8 [S] | 12.7 [S] | 14.2 [S] | 15.8 [S] | 8.3 [S] |
| 1959 | 19.7 [S] | 11.2 [S] | 12.0 [S] | 13.5 [S] | 15.4 [S] | 7.9 [S] |
| 1960 | 19.4 [S] | 10.7 [S] | 11.3 [S] | 13.0 [S] | 15.0 [S] | 7.3 [S] |
| 1961 | 19.2 [S] | 10.2 [S] | 10.7 [S] | 12.5 [S] | 14.6 [S] | 7.1 [S] |
| 1962 | 19.0 [S] | 9.8 [S] | 10.1 [S] | 12.1 [S] | 14.3 [S] | 6.7 [S] |
| 1963 | 18.7 [S] | 9.5 [S] | 9.5 [S] | 12.0 [S] | 13.9 [S] | 6.3 [S] |
| 1964 | 18.5 [S] | 9.2 [S] | 9.0 [S] | 11.8 [S] | 13.5 [S] | 6.1 [S] |
| 1965 | 19.4 [S] | 8.9 [S] | 8.5 [S] | 11.4 [S] | 13.0 [S] | 5.8 [S] |
| 1966 | 19.1 [S] | 8.6 [S] | 8.1 [S] | 11.6 [S] | 12.6 [S] | 5.7 [S] |
| 1967 | 18.8 [S] | 8.3 [S] | 7.9 [S] | 8.6 [S] | 12.2 [S] | 5.5 [S] |
| 1968 | 17.5 [S] | 8.1 [S] | 7.7 [S] | 8.5 [S] | 11.7 [S] | 5.5 [S] |
| 1969 | 17.3 [S] | 8.0 [S] | 7.5 [S] | 8.3 [S] | 11.2 [S] | 5.1 [S] |
| 1970 | 17.0 [S] | 7.8 [S] | 7.3 [S] | 8.0 [S] | 10.7 [S] | 4.7 [S] |
| 1971 | 16.8 [S] | 7.8 [S] | 7.0 [S] | 7.8 [S] | 10.3 [S] | 4.6 [S] |

Note the India step in 1965 (19.4 after 18.5) and the Korea step in 1967 (11.6 to 8.6): these are artefacts of WPP's splicing of different source periods, not real events. Treat 1964-67 India and 1966-67 Korea as weak ([?]) in dynamics, though each cell is stated by the source.

### 1b. Infant mortality per 1,000 live births, UN WPP 2024 (all [S])
| Year | IND | LKA | MYS | KOR | THA | TWN |
|---|---|---|---|---|---|---|
| 1955 | 162.9 [S] | 86.5 [S] | 91.1 [S] | 111.5 [S] | 109.1 [S] | 46.2 [S] |
| 1956 | 160.7 [S] | 83.2 [S] | 86.8 [S] | 102.0 [S] | 106.3 [S] | 43.8 [S] |
| 1957 | 158.9 [S] | 80.0 [S] | 82.6 [S] | 94.5 [S] | 103.6 [S] | 41.5 [S] |
| 1958 | 157.0 [S] | 76.6 [S] | 78.4 [S] | 88.0 [S] | 101.0 [S] | 39.4 [S] |
| 1959 | 155.1 [S] | 73.3 [S] | 74.2 [S] | 82.9 [S] | 98.3 [S] | 38.8 [S] |
| 1960 | 153.4 [S] | 70.2 [S] | 70.1 [S] | 78.5 [S] | 95.6 [S] | 34.1 [S] |
| 1961 | 152.1 [S] | 67.5 [S] | 66.2 [S] | 74.8 [S] | 92.9 [S] | 32.7 [S] |
| 1962 | 150.6 [S] | 65.2 [S] | 62.6 [S] | 71.5 [S] | 90.4 [S] | 30.1 [S] |
| 1963 | 149.2 [S] | 63.3 [S] | 59.2 [S] | 68.2 [S] | 87.8 [S] | 27.0 [S] |
| 1964 | 147.9 [S] | 61.7 [S] | 56.2 [S] | 65.0 [S] | 85.2 [S] | 27.7 [S] |
| 1965 | 153.3 [S] | 60.1 [S] | 53.4 [S] | 61.9 [S] | 82.6 [S] | 28.6 [S] |
| 1966 | 151.9 [S] | 58.6 [S] | 51.0 [S] | 58.6 [S] | 80.0 [S] | 26.3 [S] |
| 1967 | 150.5 [S] | 57.2 [S] | 48.9 [S] | 55.3 [S] | 77.3 [S] | 24.3 [S] |
| 1968 | 142.6 [S] | 55.8 [S] | 46.9 [S] | 52.0 [S] | 74.6 [S] | 22.4 [S] |
| 1969 | 141.2 [S] | 54.7 [S] | 45.0 [S] | 49.0 [S] | 71.8 [S] | 20.8 [S] |
| 1970 | 139.7 [S] | 53.6 [S] | 43.3 [S] | 45.9 [S] | 69.1 [S] | 19.3 [S] |
| 1971 | 138.2 [S] | 52.8 [S] | 41.4 [S] | 43.2 [S] | 66.4 [S] | 17.9 [S] |

### 1c. Alternative IMR: UN IGME 2025 estimates (the series behind World Bank WDI SP.DYN.IMRT.IN), per 1,000 live births
Source: https://ourworldindata.org/grapher/infant-mortality (UN Inter-agency Group for Child Mortality Estimation 2025; OWID gives per 100, multiplied by 10 here) and WDI https://api.worldbank.org/v2/country/IND;LKA;MYS;KOR;THA/indicator/SP.DYN.IMRT.IN?format=json&date=1960:1971 (1960-71 values agree). No Taiwan in IGME. Last column is the **Ceylon Registrar General's registered infant mortality**, from Meegama 1980, Table 1 (p. 15), "Administration Reports of the Registrar General of Ceylon ... Bulletin on Vital Statistics, 1976": https://wfs.dhsprogram.com/WFS-SR/ISI-WFS_SR-08_Meegama_1980_Socio-Economic%20Determinants%20of%20Infant%20and%20Child%20Mortality%20in%20Sri%20Lanka%20-%20An%20Analysis%20of%20Post-War%20Experience.pdf (read from the page image; the text layer is scrambled).
| Year | IND | LKA | MYS | KOR | THA | Ceylon registered (Registrar General) |
|---|---|---|---|---|---|---|
| 1955 | 161.7 [S] | 69.1 [S] | 91.6 [S] | 104.9 [S] | 133.0 [S] | 71 [S] |
| 1956 | 159.3 [S] | 67.7 [S] | 86.8 [S] | 95.1 [S] | 128.7 [S] | 67 [S] |
| 1957 | 156.9 [S] | 65.4 [S] | 82.2 [S] | 87.6 [S] | 124.7 [S] | 68 [S] |
| 1958 | 154.6 [S] | 62.6 [S] | 77.5 [S] | 82.0 [S] | 120.8 [S] | 64 [S] |
| 1959 | 152.5 [S] | 59.7 [S] | 72.8 [S] | 77.7 [S] | 116.9 [S] | 58 [S] |
| 1960 | 150.4 [S] | 57.1 [S] | 68.3 [S] | 74.4 [S] | 113.3 [S] | 57 [S] |
| 1961 | 148.4 [S] | 55.2 [S] | 63.9 [S] | 71.8 [S] | 109.7 [S] | 52 [S] |
| 1962 | 146.6 [S] | 54.3 [S] | 59.8 [S] | 69.4 [S] | 106.1 [S] | 53 [S] |
| 1963 | 145.0 [S] | 54.0 [S] | 56.2 [S] | 67.0 [S] | 102.6 [S] | 56 [S] |
| 1964 | 143.5 [S] | 53.6 [S] | 53.0 [S] | 64.4 [S] | 99.2 [S] | 57 [S] |
| 1965 | 142.0 [S] | 52.9 [S] | 50.2 [S] | 61.5 [S] | 95.9 [S] | 53 [S] |
| 1966 | 140.5 [S] | 51.8 [S] | 47.9 [S] | 58.4 [S] | 92.6 [S] | 54 [S] |
| 1967 | 139.2 [S] | 50.7 [S] | 45.9 [S] | 55.1 [S] | 89.1 [S] | 48 [S] |
| 1968 | 137.9 [S] | 49.6 [S] | 44.1 [S] | 51.7 [S] | 85.7 [S] | 50 [S] |
| 1969 | 136.4 [S] | 48.8 [S] | 42.5 [S] | 48.4 [S] | 82.2 [S] | 53 [S] |
| 1970 | 134.8 [S] | 48.3 [S] | 40.9 [S] | 45.3 [S] | 78.7 [S] | 48 [S] |
| 1971 | 133.1 [S] | 48.0 [S] | 39.2 [S] | 42.5 [S] | 75.2 [S] | 45 [S] |

IGME vs WPP differ materially: India 1963 145.0 vs 149.2; Sri Lanka 54.0 vs 63.3; Malaysia 56.2 vs 59.2; Korea 67.0 vs 68.2; Thailand 102.6 vs 87.8. Thailand and Sri Lanka differ most. Ceylon registered 56 (1963) sits near IGME 54, below WPP 63.

### 1d. Life expectancy at birth, both sexes, years, UN WPP 2024 (all [S])
| Year | IND | LKA | MYS | KOR | THA | TWN |
|---|---|---|---|---|---|---|
| 1955 | 43.7 [S] | 57.2 [S] | 52.8 [S] | 48.4 [S] | 48.1 [S] | 59.8 [S] |
| 1956 | 44.1 [S] | 57.9 [S] | 53.7 [S] | 50.2 [S] | 48.6 [S] | 60.3 [S] |
| 1957 | 44.4 [S] | 58.5 [S] | 54.5 [S] | 51.6 [S] | 49.1 [S] | 61.0 [S] |
| 1958 | 44.8 [S] | 59.3 [S] | 55.4 [S] | 51.8 [S] | 49.5 [S] | 61.0 [S] |
| 1959 | 45.3 [S] | 60.0 [S] | 56.3 [S] | 52.9 [S] | 50.1 [S] | 61.6 [S] |
| 1960 | 45.6 [S] | 60.6 [S] | 57.2 [S] | 53.8 [S] | 50.6 [S] | 62.5 [S] |
| 1961 | 45.8 [S] | 61.2 [S] | 58.0 [S] | 54.4 [S] | 51.1 [S] | 63.0 [S] |
| 1962 | 46.1 [S] | 61.6 [S] | 58.9 [S] | 55.0 [S] | 51.4 [S] | 63.8 [S] |
| 1963 | 46.5 [S] | 62.0 [S] | 59.7 [S] | 55.0 [S] | 52.0 [S] | 64.5 [S] |
| 1964 | 46.7 [S] | 62.4 [S] | 60.4 [S] | 55.3 [S] | 52.5 [S] | 64.9 [S] |
| 1965 | 45.6 [S] | 62.8 [S] | 61.1 [S] | 55.8 [S] | 53.1 [S] | 65.7 [S] |
| 1966 | 45.9 [S] | 63.2 [S] | 61.7 [S] | 55.4 [S] | 53.7 [S] | 66.1 [S] |
| 1967 | 46.2 [S] | 63.6 [S] | 62.0 [S] | 60.9 [S] | 54.3 [S] | 66.7 [S] |
| 1968 | 47.9 [S] | 63.9 [S] | 62.4 [S] | 60.9 [S] | 55.0 [S] | 66.8 [S] |
| 1969 | 48.3 [S] | 64.1 [S] | 62.9 [S] | 61.4 [S] | 55.7 [S] | 67.7 [S] |
| 1970 | 48.6 [S] | 64.4 [S] | 63.3 [S] | 62.2 [S] | 56.5 [S] | 69.0 [S] |
| 1971 | 48.9 [S] | 64.2 [S] | 63.8 [S] | 62.7 [S] | 57.1 [S] | 69.4 [S] |

Around 1960 and 1965: India 45.6 / 45.6 (the 1965 value dips because of the same splice), Sri Lanka 60.6 / 62.8, Malaysia 57.2 / 61.1, Korea 53.8 / 55.8, Thailand 50.6 / 53.1, Taiwan 62.5 / 65.7. Taiwan's own series (Ministry of Agriculture document, found via search, not opened in full): 64.4 in 1960, 68.2 in 1970 (https://kmweb.moa.gov.tw/redirect_files.php?id=170555) [?], about 2 years above WPP.

## 2. Real Kerala (state): no annual series exists for 1955-1971

Kerala has no annual reliable mortality series before the Sample Registration System (SRS) began in 1970-71. What exists:

| Item | Value | Tag | Source |
|---|---|---|---|
| CDR, decade 1951-60 | 16.1 (repo file) | [S] by repo file | `research/real-kerala-vital-rates-1951-2011.md` line 87 (Census actuary decadal estimate) |
| CDR, decade 1951-60 | **16.9** (India 22.5, Madras 22.5 text) | [S] | Table 59 of the UN/CDS 1975 study, citing Kerala State Planning Board, Economic Review 1974 (1975) p. 35. OCR garbles India's cell ("22.S"); the text beside it says Madras state 22.5. https://digitallibrary.un.org/record/415172/files/ST_ESA_29-E.pdf (Poverty, Unemployment and Development Policy: a case study of selected issues with reference to Kerala, ST/ESA/29, ch. on health, pp. 133-136, Tables 58-60) |
| CDR 1961-70 | 10.4 (repo file) | [S] by repo file | repo file line 88. CONFLICT NOTE: the UN study Table 59 gives 10.4 for **1968 rural** only, so the repo's decade figure may be the 1968 rural value mislabelled; unresolved |
| CDR rural, 1968 / 1970 / 1972 | 10.4 / 9.2 / 9.4 (India rural 16.8 / 17.3 / 18.9) | [S] | same Table 59 (rural only; 1970 and 1972 from SRS) |
| CDR 1971 (SRS) | 9.0 (rural 9.1, urban 8.4); India 14.9 | [S] | repo file line 30 (SRS Statistical Report, not re-opened) |
| IMR 1951 / 1961 / 1971 / 1981 | 128 / 94 / 61 / 34 (India 140 / 129 / 114 / 110) | [?] secondary, no source line seen | Parayil 1996, Third World Quarterly 17(5), Table 1 (opened; table layout garbled, ordering inferred from footnote 1991 = 16.5): https://library.fes.de/libalt/journals/swetsfulltext/11220652.pdf |
| IMR 1971 (SRS) | 58 (rural 60, urban 48); India 129 | [S] | repo file line 30. Parayil's 61 and India 114 for 1971 disagree with SRS, which makes his 1961 figure doubtful |
| IMR, 1921-30 | 210 (Kerala estimate); Travancore vital-statistics inquiry 1930: 120 | [S] | UN/CDS 1975 study, pp. 135-136 |
| IMR, Kerala before 1960 | "exceeded 100" (Kerala Fertility Survey, per a search snippet) | [?] not opened | search result only |
| Life expectancy 1941-50 | M 46.17 / F 50.00 | [S] (OCR) | UN/CDS study Table 60 citing R. S. Kurup 1973, Demographic Research Centre; the repo file gives 39.9/42.3 for the same decade, a CONFLICT (different estimators or OCR shift) |
| Life expectancy 1961-70 | M 60.57 / F 61.16 (bracketed, i.e. estimates) | [S] (OCR) | same Table 60; agrees with repo file (60.5 / 61.2). The 1951-60 row is lost in OCR; the repo file's 48.3/46.3 for 1951-60 is far below this decade-ratio, so the jump 1951-60 to 1961-70 is implausibly large (about 12 years) and the 1951-60 figure should be treated [?] |
| Registered IMR, Kerala districts 1957-60 | see `research/gemini/R-H1-health-1945-65.md` | under-registered | not redone |

Annual Kerala cells in 1955-71 other than 1971: none found. If the model needs annual values they must be [E] (for example interpolating a CDR from ~16 in the mid-1950s to ~9 by 1971 and IMR from ~95-100 in 1961 to 58 in 1971); I have not put any in the tables.

## 3. National registration series (partial)

- **Ceylon registered IMR**, 1955-71: table 1c, last column [S] (note it was also reported 1940-54, in Meegama Table 1). Ceylon registered CDR: only 1950, 1955 (11.0), 1960 (8.6), 1965 (8.8) in the repo file (`research/real-kerala-vital-rates-1951-2011.md` lines 148-152, from DCS); I did not re-open them [?]. WPP smoothed 1955 13.9, 1960 10.7, 1965 8.9: registered CDR is lower than WPP in the 1950s (registration incompleteness plus the WPP age-smoothing), converging by 1965. A search snippet quoting a garbled Hong Kong text archive gave Ceylon CDR 7.5 (1958), 7.1 (1959), 5.6 (1963), 5.0 (1964), 4.8 (1965): not used, it conflicts with the repo and is not identified as Ceylon.
- **Taiwan household registration**: crude death rate 11.47 (1950), 6.95 (1960), 4.90 (1970) from the Council for Economic Planning and Development 1991 data book table, seen via a search snippet only [?]. WPP (7.3 in 1960, 4.7 in 1970) is close. Registered infant mortality is known to be under-registered (Human Mortality Database Taiwan documentation, which starts its series in 1970: https://www.mortality.org/File/GetDocument/hmd.v6/TWN/Public/InputDB/TWNcom.pdf, opened) so no registered Taiwan IMR is given. Taiwan's CDR fell about 1.35 percent a year from 1952, with a bump in 1957 (influenza), per the same HMD note; WPP smooths this away (8.5 in 1957 vs 8.8 in 1956) [S for the HMD statement].
- **Malaya/Malaysia Department of Statistics, Korea, Thailand registered series**: not found. UN Demographic Yearbook 1957 (https://unstats.un.org/unsd/demographic-social/products/dyb/dybsets/1957%20DYB.pdf) Table 8 carries registered crude death rates 1930-56 but the OCR is unusable for these rows; other yearbooks (1964 etc.) were not read.
- **India**: no SRS before 1964-65 (UN/CDS 1975 study p. 133, SRS "introduced in 1964/65"; annual state estimates only from 1970-71). India all-India 1951-60 CDR (22.5 per Table 59, OCR-uncertain) and the Census actuary decadal values are the pre-SRS basis. SRS 1971: CDR 14.9, IMR 129 (repo file). The UN/CDS study gives all-India SRS 1972 CDR 16.9 and 1971 IMR 122 (p. 134), against the repo's 129 for 1971: a small discrepancy between SRS bulletin editions; use the Statistical Report values in the repo.

## 4. Values nearest 1963

| | CDR 1963 | IMR 1963 | e0 1963 |
|---|---|---|---|
| Kerala | ~10-13 [E, decade 1961-70 = 10.4 or 1951-60 = 16.1-16.9; 1968 rural 10.4] | ~85-95 [?] (94 in 1961, Parayil; 58 in 1971 SRS) | ~55-60 [E] (decade 1961-70 M 60.6 / F 61.2) |
| India | 18.7 [S] WPP | 149.2 WPP / 145.0 IGME [S] | 46.5 [S] |
| Sri Lanka | 9.5 WPP [S] | 63.3 WPP / 54.0 IGME / 56 registered [S] | 62.0 [S] |
| Malaysia | 9.5 [S] | 59.2 WPP / 56.2 IGME [S] | 59.7 [S] |
| South Korea | 12.0 [S] | 68.2 WPP / 67.0 IGME [S] | 55.0 [S] |
| Thailand | 13.9 [S] | 87.8 WPP / 102.6 IGME [S] | 52.0 [S] |
| Taiwan | 6.3 [S] | 27.0 WPP [S] (under-registered nationally) | 64.5 [S] |

## 5. Comparability notes

1. WPP series are modelled; they differ from registration and from each other by revision. IGME (infant) and WPP (infant) disagree by up to 15 per 1,000 for Thailand and Sri Lanka, so the peer IMR level is uncertain by about 10-15 per 1,000 for those countries.
2. Kerala and India were incompletely registered. Kerala's civil registration CDR in the 1940s was only 10-12 (repo file line 84 quoting the 1951 Census Report). Census actuary decadal rates are estimated from age-structure survival and have a margin of at least 1-2 per 1,000.
3. India's WPP series has a splice at 1965 and 1968; Korea at 1967. Use period averages (e.g. 1960-64) rather than single years for dynamics.
4. Malaysia in WPP includes Borneo territories from 1963 (Malaysia formed 1963); West Malaysia only was somewhat lower mortality in registered data, but I found no separate series.
5. Taiwan and Ceylon are the best-registered comparators; Taiwan's IMR is the lowest and fell fastest in the period, in line with a registered series that under-counts infant deaths.
6. Kerala is the only column without annual values: any annual Kerala series in the project is a simulation or [E].
