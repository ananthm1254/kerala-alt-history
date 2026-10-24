# Data Sources

Raw files are in `sim/data/raw/` (unchanged), hand-entered sourced tables in `sim/data/manual/`
(each row carries its source), derived tables in `sim/data/processed/` (built by
`kerala_sim.data.build_processed()`).

| Dataset | URL | Contents | Accessed | Notes |
|---|---|---|---|---|
| IMD sub-division monthly rainfall 1901–2015 | data.gov.in "Rainfall in India" (mirror: github.com/Charan-34/RAINFALL-TREND-ANALYSIS-IN-INDIA-1901-2015-) | Monthly/seasonal rainfall, 36 subdivisions incl. KERALA, COASTAL KARNATAKA | 2026-10-07 | `raw/imd_subdivision_rainfall_1901-2015.csv`; 528,115 bytes, identical to the data.gov.in file. IITM 1871–2016 series is behind a login (IRI Data Library) |
| IMD all-India area-weighted rainfall 1901–2015 | mirror: github.com/Ashu-Alt-hash/Rainfall_Area-Wt_India_1901-2015 | All-India monthly/seasonal | 2026-10-07 | `raw/imd_allindia_areawt_1901-2015.csv` |
| Maddison Project Database 2023 | https://dataverse.nl/api/access/datafile/421302 | GDP per head (2011$) and population by country | 2026-10-07 | `raw/mpd2023_web.xlsx`; India, Sri Lanka, UK, Indonesia, Malaysia extracted |
| Allen & Studer, Prices and wages in India 1595–1930 (v2) | https://gpih.ucdavis.edu/files/India_Allen-Studer_v2,pl.xls | Southern India rice price (g silver/kg), CPI, wages | 2026-10-07 | `raw/india_allen_studer_v2.xls`, sheet "south", cols 72 (rice) and 85 (cpi-ind) |
| VOC auction sales, Amsterdam 1650–1790 (de Zwart) | https://gpih.ucdavis.edu/files/VOC_auction_sales_1650-1790_(Pim_de_Zwart).xlsx | Prices and quantities incl. black pepper | 2026-10-07 | `raw/voc_auction_sales_1650-1790.xlsx` |
| Allen, London prices 1259–1914 | https://gpih.ucdavis.edu/files/Allen_London_South_Eng_1259-1914.xlsx | London prices & CPI | 2026-10-07 | downloaded for later use (no pepper column found) |
| Travancore censuses 1816–1941 (via Wikipedia "Travancore", "Religion in Kerala", citing Census of India 1931 vol XXVIII, 1941 vol XXV, Travancore census reports 1881, 1891) | en.wikipedia.org/wiki/Travancore ; /wiki/Religion_in_Kerala | Totals and religion | 2026-10-07 | `manual/census.csv` |
| Malabar district censuses 1871–1951 | en.wikipedia.org/wiki/Malabar_District (citing *Official Administration of the Madras Presidency* p.327) | Totals | 2026-10-07 | 1871 includes Nilgiri-Wynad |
| South Canara censuses | en.wikipedia.org/wiki/South_Canara ; Demographics of Madras Presidency | Totals 1871–1901, 1941, 1951 religion | 2026-10-07 | 1911–31 missing |
| Cochin State censuses 1875–1941 | Imperial Gazetteer via web search | Totals | 2026-10-07 | D-1: verify 1911/1921 order |
| Kerala (1956 boundaries) by religion 1901–1941 | en.wikipedia.org/wiki/Religion_in_Kerala (Census of India) | Totals and religion | 2026-10-07 | cross-check |
| *Imperial Gazetteer of India* (1908) vols V, X, XV, XVII, XXIV | archive.org: imperialgazettee05grea, …10grea, …15grea, …17greauoft, …24grea | 1901 taluk populations (Kasaragod 231,280; Mangalore 334,294; Uppinangadi 181,842; Amindivi 3,608), Cochin and Malabar religion shares, vaccination rates | 2026-10-07 | OCR text; figures checked by reading the passages |
| Nagam Aiya, *The Travancore State Manual* (1906), vol III | archive.org: dli.ernet.29166 | Travancore gross revenue 1807–1903, incidence of taxation 1875/1903 | 2026-10-07 | `manual/travancore_revenue.csv`; 1807-08 figure has an OCR ambiguity |
| Travancore Administration Reports 1872–1947 | archive.org (pli.kerala.rare.*, tdl.*), listed by search 2026-10-07 | Annual revenue, expenditure, vital statistics | — | Not yet extracted (D-4) |
| "Economic History of Kerala 1800–1947, Part I: Malabar" | https://keralaeconomy.com/admin/pdfs/ECONOMIC.pdf | Malabar 1837 non-agricultural share, 1857 agrestic slaves (12%), 1880s land-tax distribution | 2026-10-07 | Derived lower-bound population estimates |
| Timeline of major famines in India during British rule | en.wikipedia.org/wiki/Timeline_of_major_famines_in_India_during_British_rule | Famine years and regions | 2026-10-07 | `manual/famines_india.csv` |
| Battle infoboxes (17 engagements 1746–1803) | en.wikipedia.org (raw wikitext) | Strengths, results | 2026-10-07 | `raw/wikipedia_battle_infoboxes_2026-10-07.json`, curated in `manual/battles.csv` (drilled shares and European-officered flags are judgements, noted per row) |
| Travancore army c. 1750s | en.wikipedia.org/wiki/Nair_Brigade (Orme) | 50,000 men; 10,000 drilled Nairs | 2026-10-07 | calibrate.py |
| 1805 subsidy | en.wikipedia.org/wiki/Travancore_rebellion | Additional subsidy Rs 401,655; arrears Rs 662,669 | 2026-10-07 | shocks/real.yaml |

## Mappila outbreaks and Malabar eviction suits (added 2026-10-17)

| Dataset | Source | Contents | Accessed | Notes |
|---|---|---|---|---|
| `manual/mappila_outbreaks.csv` | Logan, *Malabar Manual* (1887) and C. Gopalan Nair, *The Moplah Rebellion, 1921* (1923) outbreak lists as reproduced on dharmadispatch.in / vishwabharath.com; Wikipedia "Mappila riots" (via military-history.fandom.com mirror); Innes, *Malabar Gazetteer* (1908) as quoted by madhyamamonline.com and CPPR "A Hundred Years Ago"; Wikipedia "Jenmi", "Fazal Pookoya Thangal"; Kerala Police Pandikkad PS page; JAS 36(2) 1977 correspondence | 29 outbreak rows 1836–1919 (9 of them weak year-only rows taken from `research/real-1858-1872.md` and `research/real-1873-1887.md`) + the 1921 rebellion as one flagged row (excluded by `engines/unrest.py`) | 2026-10-17 | **Incomplete**: Dale counts ~33 outbreaks 1836–1919 and Logan ~22 in 1836–54. archive.org and wikipedia.org were unreachable; rows come from web-search snippets, several via partisan sites reproducing the official list. 1855 Conolly date from general knowledge. Missing: 1873, 1877, 1880, 1883, 1898 etc. and most 1851 entries. Blank = unknown; never filled by guess. Per-row source and quality columns. |
| `manual/malabar_eviction_suits.csv` | — | header only, comment gives the one relative figure (suits +244%, decrees +441%, 1862–66 to 1877–80) | 2026-10-17 | No absolute figures retrieved. Leads: *Report of the Malabar Special Commission 1881–82* (Logan), Innes 1908, Panikkar 1989. |
| All-India wholesale price index 1914–1947 (1914 = 100) | anchors: economicsdiscussion.net (1920, 1929, 1933); others prior knowledge | spliced to the Allen–Studer CPI after 1920 (A-FV1) | 2026-10-19 | `manual/india_wpi_1914_1947.csv` |
| Economic Adviser wholesale index anchors 1947–48 (year ended Aug 1939 = 100) | RBI Annual Report 1953–54 (website.rbi.org.in); Indian budget speech 1949–50 (eparlib, via search snippet) | 290.5 (Jan 1947), 302 (decontrol, Nov 1947), 314.2 (Dec 1947), 390.1 (Jul 1948). The 1948 row of the 1914-based file is interpolated from these (A-K3), quality I | 2026-10-20 | `manual/india_wpi_ea1939_1947_1948.csv` |
| India export and import prices 1927–1939 (1914 = 100) | Glasgow thesis 11008053, Table 1.1, from *Index Numbers of Indian Prices 1861–1931* and supplements | macro terms of trade | 2026-10-19 | `manual/india_export_prices_1927_1939.csv` |
| India literacy 1891–1951 | census (prior knowledge; 1931 men/women searched) | macro schooling gap | 2026-10-19 | `manual/india_literacy.csv` |

## Politics engine (added 2026-10-20)

| Dataset | Source | Contents | Accessed | Notes |
|---|---|---|---|---|
| Census of India 2011, C-01 religion by sub-district (Kerala, Karnataka, Tamil Nadu), PCA and SC tables | censusindia.gov.in (xls) | Taluk population, religion, SC share, urban share, literacy, worker categories | 2026-10-20 | `raw/census2011/`; built into `politics/geography/taluks_base.csv` by `data/build_politics_data.py` |
| Wikipedia constituency articles (159) and the list of Kerala Legislative Assembly constituencies | en.wikipedia.org (raw wikitext) | Names, taluk or town, reservation, 2008 numbers | 2026-10-20 | `raw/wikipedia_constituencies/`; labels only (`constituency_names.csv`); manual taluk fixes in the build script |
| Kerala assembly results 1957–2026, candidate level | data-analytics Kerala assembly dataset (`assembly_kerala_detail.csv`) | Every candidate's party and votes by constituency and year | 2026-10-20 | `raw/data_analytics_kerala/`, copied to `manual/kerala_elections/candidates.csv`. 1982 labels most INC(I) candidates IND (D-PO-4). Cross-check parser of the Wikipedia pages: `data/build_kerala_elections.py` (fails 2001+) |
| Wikipedia Kerala Legislative Assembly election pages | en.wikipedia.org | Statewide results; cross-check 2021: LDF 45.43%, UDF 39.47%, 99/41 seats (front inference gives 45.3/39.4, 99/41) | 2026-10-20 | `raw/wikipedia_kerala_elections/` |
| Bundeswahlleiterin: Bundestag results 2013, 2017, 2021, 2025 (kerg files) and seat calculations | bundeswahlleiterin.de | First and second votes by constituency and Land; official seat distributions | 2026-10-20 | `raw/bundestag/`, `manual/bundestag/`; backtest B6 |
| Lokniti-CSDS, *Kerala Post Poll 2021: Survey findings* | lokniti.org (PDF) | Topline frequencies only (3,424 respondents) | 2026-10-20 | `raw/lokniti/`; no community cross-tabs (D-PO-2) |
| *Imperial Gazetteer of India* (1908) OCR | archive.org | Taluk tables | 2026-10-20 | `raw/imperial_gazetteer_1908/` (local only, git-ignored: 31 MB); tables garbled, unused (D-PO-1) |
| India national income per head 1948–49 | eparlib.nic.in (Lok Sabha debates, 2 March 1953, B. R. Bhagat), via search snippet | Rs 255 a head (official estimate); used to rescale the macro engine's rupee level (A-MA8b, D14) | 2026-10-20 | `manual/india_national_income_1948_49.csv` |

## Legislature engine (added 2026-10-20)

Research notes and the use of each source: `kerala_sim/legislature/RESEARCH.md`.

| Dataset | Source | Contents | Accessed | Notes |
|---|---|---|---|---|
| `manual/legislature_kerala_assemblies.csv` | Kerala Legislative Assembly history pages: niyamasabha.org/codes/ginfo_2_2.htm, ginfo_2_3.htm, ginfo_2_4.htm; PRS "Functioning of the 15th Kerala Legislative Assembly" | Sessions, sittings and bills passed per term: Travancore 1933-47, Travancore Representative Body and Cochin 1948-49, Travancore-Cochin 1949-56, Kerala 1957-2006 and 2021-26 | 2026-10-20 | Some end dates approximate (flagged per row) |
| `manual/legislature_kerala_acts_by_year.csv` | Kerala Legislative Assembly, "Bills passed since 1957" (niyamasabha.org/codes/bus_11_1.htm to bus_11_5.htm) | Acts per calendar year 1957-79 and the money Acts among them | 2026-10-20 | Counted by script; 1st KLA counts 82 against the site's 88, so a few low |
| `manual/legislature_kerala_ordinances_by_year.csv` | Kerala Legislative Assembly, "Ordinances promulgated since 1957" (niyamasabha.org/codes/bus_12_57.htm to bus_12_75.htm) | Ordinances per calendar year 1957-75 | 2026-10-20 | Highest ordinance number per year; President's-rule years flagged |
| `manual/legislature_kerala_no_confidence.csv` | Kerala Legislative Assembly, "Confidence / No Confidence Motions" (niyamasabha.org/codes/bus_2_1.htm to bus_2_14.htm) | 19 motions 1961-2020: mover, target, leave, votes, outcome | 2026-10-20 | Entry 5 of the Assembly's numbering not shown; 2005 and 2020 targets = the Chief Minister of the day |
| `manual/legislature_constituent_bodies.csv` | Wikipedia (Constituent Assembly of India; 1947 Burmese general election; Sri Lankan Constitution of 1972; Adoption of the Constitution of Ireland); Ambedkar, concluding speech 25 Nov 1949 (rgics.org transcript); National Assembly of Pakistan history (na.gov.pk, search summary); Daily FT and parliament.lk on the Soulbury constitution; niyamasabha.org ginfo_2_3 | How written constitutions were made 1937-72: who called the body, form, size, duration, sittings, amendments, adoption vote | 2026-10-20 | quality column: P rows rely partly on prior knowledge (flagged in notes) |
| `manual/legislature_other_benchmarks.csv` | PRS "The early years of India's Parliament"; dataful.in (Lok Sabha sittings); Lords Library (Commons sitting days, search summary); Parliament of Ceylon (Wikipedia); Colombo Telegraph (Ceylon Citizenship Bill division, citing Hansard); 15th KLA 2nd-session résumé (niyamasabha.nic.in PDF); niyamasabha.org bus_4.htm (adjournment motions discussed) | Lok Sabha and Commons sitting days, laws per year, private members' bills, Ceylon's houses, Travancore's 1932 houses, Kerala question and motion counts | 2026-10-20 | One figure per row, each with its own source |
