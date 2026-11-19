# Phase 4 real baseline: trade (T1), society (K4), crime and justice (J1)

Researcher run 2026-11-19. Tags: [P] official statistics, [S] scholarly, [W] Wikipedia/press/secondary. NEEDS-DATA = not found; nothing has been guessed.
Existing files not redone: real-trade-1950s.md, real-kerala-india-trade-1950s.md, real-trade-targets-1950s.md, world-commodity-elasticities.md, society-calibration.md, real-towns-urbanisation-1951-2011.md, real-payroll-1950-1966.md, data/cochin_port_traffic.csv.
Caveat for the whole file: Kerala-only export series by commodity do not exist in the sources reached. All commodity figures below are ALL-INDIA (DGCI&S); Kerala is the dominant producer of cashew kernels, coir, pepper, cardamom (with Karnataka/Tamil Nadu), rubber and a large share of marine exports, but Kerala shares by commodity are NEEDS-DATA (the 1955-56 shares are in real-kerala-india-trade-1950s.md).
CSVs: data/kerala_exports_by_commodity.csv, india_export_destinations_shares.csv, cashew_world_trade_1973_1981.csv, kerala_religion_census.csv, kerala_crime_ipc.csv, kerala_police_strength.csv, kerala_court_pendency.csv, kerala_political_violence.csv, india_prison_population.csv.

---------------------------------------------------------------------
## T1. TRADE
---------------------------------------------------------------------

### T1.1 India's exports of Kerala-relevant goods, benchmark years [P]
Source: Economic Survey 1999-2000 Appendix 7.3(A) "Principal Exports" (DGCI&S), https://indiabudget.gov.in/budget_archive/es2000-01/app7.3-A.pdf (1960-61 to 1996-97 columns); 2000-01 from Economic Survey 2007-08 table 7.3(A) https://indiabudget.gov.in/budget_archive/es2007-08/chapt2008/tab73a.pdf. Fiscal years (April-March). Quantity in thousand tonnes (kt), value Rs crore (cr). "Spices" = all spices, not only pepper and cardamom.

| Commodity | 1960-61 | 1970-71 | 1980-81 | 1990-91 | 2000-01 |
|---|---|---|---|---|---|
| Cashew kernels kt | 43.6 | 60.6 | 32.3 | 55.5 | 83.8 |
| Cashew kernels Rs cr | 19 | 57 | 140 | 447 | 1,883 |
| Spices kt | 47.2 | 46.9 | 84.2 | 103.3 | 244.9 |
| Spices Rs cr | 17 | 39 | 11 (as printed; looks wrong, NEEDS-DATA) | 239 | 1,619 |
| Fish and preparations kt | 19.9 | 32.6 | 69.4 | 158.9 | 502.6 |
| Fish Rs cr | 5 | 31 | 217 | 960 | 6,367 |
| Coir yarn and manufactures Rs cr | 6 | 13 | 17 | 48 | 221 |
| Tea and mate kt | 199.2 | 199.1 | 229.2 | 199.1 | 202.4 |
| Tea Rs cr | 124 | 148 | 426 | 1,070 | 1,976 |
| Coffee kt | 19.7 | 32.2 | 87.3 | 86.5 | 184.9 |
| Coffee Rs cr | 7 | 25 | 214 | 252 | 1,185 |
| India total exports Rs cr | 642 | 1,535 | 6,711 | 32,553 | n/a |

Later points (same tables): cashew kernels 1995-96 70.8 kt / Rs 1,237 cr; 1999-2000 92.5 kt / Rs 2,451 cr. Fish 1995-96 310.1 kt / Rs 3,381 cr; 1999-2000 390.6 kt / Rs 5,114 cr. Coir 1995-96 Rs 210 cr.
Rubber, ginger, pepper and cardamom are NOT separate lines in this table. NEEDS-DATA: pepper, cardamom, ginger, rubber, tea-by-state. Probable sources: Spices Board annual statistics, Coir Board annual reports, MPEDA, Rubber Board "Indian Rubber Statistics", RBI Handbook of Statistics on the Indian Economy.

Key facts
1. Cashew kernel volume is flat to falling 1960-1980 (43.6 -> 32.3 kt) while value rose, because raw-nut supply from East Africa collapsed after the early 1970s (see T1.3). The 1980-81 trough is a supply shock, not weak demand.
2. Fish exports grew about 25-fold in volume 1960-2000; the sector shifted from dried fish (markets Sri Lanka, Burma, Singapore) to frozen shrimp [W, i-scholar/ICAR review via search; single-source].
3. Coir yarn and manufactures were only Rs 6 cr in 1960-61 and Rs 48 cr in 1990-91; in nominal terms a small export compared with cashew.
4. Coir Board series (via a 2003 conference paper by a former Coir Board chairman, https://ccriindia.org/trade_and_market_or_coir.html; I saw only a search summary, verify) [S]: 1970-71 52,211 t Rs 1,387.34 lakh; 1986-87 23,214 t Rs 3,144.46 lakh; 1990-91 27,926 t Rs 4,832.85 lakh. The Rs 13.9 cr and Rs 48.3 cr match the Economic Survey lines. Volume halved 1970-1990 as exports moved from fibre/yarn to mats, matting, rubberised coir.
5. Coir Board established 7 July 1954 under the Coir Industry Act 1953 [P, Lok Sabha committee report 1961 via search, https://eparlib.nic.in/bitstream/123456789/58172/1/ec_02_154_1961.pdf].

### T1.2 Destinations of India's exports (all goods) [P]
Source: Economic Survey 1999-2000 App 7.4(A) Direction of Trade, https://indiabudget.gov.in/budget_archive/es99-2000/app7.4.pdf. Percent of India's total exports, fiscal years. "Russia" = former USSR before 1992-93 (footnote, per a later edition).

| Partner | 1960-61 | 1970-71 | 1980-81 | 1990-91 |
|---|---|---|---|---|
| UK | 26.9 | 11.1 | 5.9 | 6.5 |
| USA | 16.0 | 13.5 | 11.1 | 14.7 |
| Japan | 5.5 | 13.3 | 8.9 | 9.3 |
| USSR/Russia | 4.5 | 13.7 | 18.3 | 16.1 |
| Eastern Europe (incl. USSR) | 7.0 | 21.0 | 22.1 | 17.9 |
| OPEC | 4.1 | 6.4 | 11.1 | 5.6 |
| Saudi Arabia | 0.5 | 0.9 | 2.5 | 1.3 |
| Germany (marked @ 1990-91) | 3.1 | 2.1 | 5.7 | 7.8 |
| Netherlands | 1.3 | 0.9 | 2.3 | 2.0 |
| Canada | 2.7 | 1.8 | 0.9 | 0.9 |
| EU | 36.2 | 18.4 | 21.6 | 27.5 |

Key facts
1. UK share fell from 26.9% to 5.9% 1960-1980: the sterling-area orientation of Kerala's tea/coir/spice trade (UK was the big coir-mat and tea buyer) was replaced by the Soviet bloc, which took 21-22% in 1970-1980.
2. USSR bloc payments were rupee-clearing under bilateral agreements. Cashew and pepper were prime Soviet-bloc lines (T1.3, T1.4). Soviet bloc fell to 3-4% by 1995-96 after 1991; this is the single biggest real destination shock for cashew and pepper.
3. Commodity-by-destination matrices for Kerala goods: NEEDS-DATA except the partial cashew, pepper and cardamom points below.

### T1.3 Cashew: world market and competitors [S]
Source: Coulter, J., "The market for cashew nuts" (Tropical Products Institute monograph, 1982), https://gala.gre.ac.uk/id/eprint/12207/ (Tables 1, 3, 7; text sections 3, 5). Kilotonnes. Data CSV: data/cashew_world_trade_1973_1981.csv.

| Item | Value |
|---|---|
| World kernel trade 1962 / 1972 | 51 kt / 102 kt |
| World kernel exports 1973 / 1976 / 1978 / 1979 | 95.6 / 99.0 / 63.3 / 72.7 kt |
| India kernel exports 1973, 74, 75, 76 | 56.1, 64.4, 59.8, 55.3 kt |
| India kernel exports 1977, 78, 79, 80(est) | 39.2, 23.8, 27.3, 36.5 kt |
| Mozambique kernels 1973 / 1976 / 1979 | 29.6 / 21.1 / 11.8 kt |
| Brazil kernels 1973 / 1976 / 1980 | 6.0 / 9.3 / 14.5 kt |
| Tanzania 1973-79 | 3.7-6.1 kt |
| China (processing imported nuts) 1976-79 | 5.6, 5.7, 6.0, 5.0 kt |
| India raw nut output (avg 1972/73-75/76; 1976/77-79/80) | 130; 142 kt |
| Mozambique / Tanzania / Brazil output same periods | 174, 70 / 118, 70 / 41, 62 kt |
| Total raw nut output of main producers, same periods | 484; 362 kt |
| World raw-nut exports (mainly Tanzania, Mozambique to India) 1973, 1974, 1975, 1978, 1979 | 154.4, 207.8, 179.1, 44.2, 3.9 kt |
| Imports of kernels, average 1973-76 / 1977-80: USA | 45.3 / 32.2 kt |
| USSR | 26.4 / 15.8 kt |
| Canada | 4.8 / 3.8 kt |
| West Germany, Netherlands, UK | 2.8, 2.8, 3.3 / 2.8, 3.0, 2.6 kt |
| Japan | 4.1 / 4.0 kt |
| Australia | 3.1 / 2.8 kt |
| Total (main markets) | 97.0 / 70.6 kt |

Key facts
1. India supplies over half of world kernel exports in every year except 1978-79; North America plus USSR take 70-80% of world imports 1973-80; Western Europe about 14%, Japan/Far East about 7%, Australasia about 4% (1977-80).
2. USSR is supplied almost exclusively by India under a bilateral agreement tied to Soviet aid repayment; projected 20,000 t+ a year for the 1980s. Kernel imports per capita 1977-80: Netherlands 215 g, Hong Kong 200 g, Australia 200 g, Canada 165 g, USA 150 g, USSR 60 g.
3. Kernels enter the USA, EU, Canada (MFN) and Japan duty-free unroasted (Table 9). Tariff elasticity is therefore not the binding variable; supply and price are.
4. India relied on raw nuts from Tanzania and Mozambique; their exports (208 kt in 1974) fell to 4 kt by 1979, so Indian processors (heavily in Kollam) ran short. India's own raw-nut crop was 130-150 kt (Table 1). Price ratio: in 1970 LWP (large whole pieces) price was 71% of the 45s [Coulter 5.5].
5. Competitor price levels: India's kernel prices are the highest of exporters (Table 4); Brazil rising from low base (Table 3). Vietnam is not a factor before the 1990s: NEEDS-DATA for 1990 and 2000 Vietnam/Brazil/Mozambique kernel exports (FAOSTAT / Cashew Export Promotion Council).

### T1.4 Pepper and cardamom [S, P]
Cornell WP 99-20 (FAOSTAT-based; https://ageconsearch.umn.edu/record/127693/files/Cornell_Dyson_wp9920.pdf) [S]:
- World pepper exports about 50,000 t in 1961, about 150,000 t in 1997 (tripled). Indian exports about 17,000 t to about 38,000 t. India's share about one half in 1962, about a quarter in 1997.
- India's production and exports flat from early 1960s to mid-1980s; Indonesia, Malaysia, Brazil captured growth. 1974 production shares (ICAR 1978 seminar via search): India about 24%, Indonesia 23%, Malaysia 22%, Brazil 14% [S, secondary].
- Record Indian exports 50,000 t in 1986 (stock drawdown). Domestic market 19,000-22,000 t in late 1980s.
- Exports to the Soviet bloc 20,600 t average 1988-90, 8,000 t average 1993-95. Indian pepper carries a price premium; the Soviet bilateral agreements kept price high and insulated producers. Post-1989 India shifted to North America.
- Indian production cost per kg 39% above world (the paper).
Lok Sabha answers [P, via search summaries, verify before use]: pepper to USSR 17,570 t 1987-88; 9,540 t 1988-89; 20,020 t 1989-90 (https://eparlib.nic.in/bitstream/123456789/849303/1/09_III_07-09-1990_p116_p116_u5102.pdf); total India pepper exports 36,981 t 1988-89, 34,482 t 1989-90, 31,871 t 1990-91 (https://eparlib.nic.in/bitstream/123456789/41458/1/10_II_29111991_p228_p228_t232.pdf). A Rajya Sabha speaker in 1986 claimed the USA took about half of Indian pepper (74,500 t figure for 1985-86 given in the debate conflicts with a Kerala thesis figure of 37,620 t; https://rsdebate.nic.in/bitstream/123456789/319539/1/PQ_140_18111986_S202_p11_p14.pdf); treat as unverified.
Cardamom [P, via search]: India exports 2,321 t (Rs 30.17 cr) in 1981-82, 258 t (Rs 5.44 cr) in 1983-84 (Lok Sabha 2 Aug 1985, https://eparlib.nic.in/bitstream/123456789/949015/1/08_III_02-08-1985_p19_p22_s172.pdf). Guatemala as competitor: NEEDS-DATA (no source reached).
NEEDS-DATA: Indian pepper exports 1960, 1970, 1980 by tonne; cardamom 1960-2000; ginger; Indonesia/Vietnam/Brazil exports 1980/1990/2000 (International Pepper Community Yearbook; FAOSTAT).

### T1.5 Marine products [W]
- Frozen shrimp entered the export basket around 1953 (single source); frozen items overtook dried in 1961; USA principal buyer of frozen shrimp until 1976, Japan principal buyer from 1977 until about 2002, then Western Europe (https://agritech.tnau.ac.in/fishery/fish_export.html and a review at https://i-scholar.in/index.php/CURS/article/download/220980/204559 via search).
- MPEDA constituted 1972 under the MPEDA Act 1972, HQ Cochin.
- Quantities and values: use the Economic Survey rows in T1.1. Kerala/Cochin share of marine exports: NEEDS-DATA (IndiaStat tables "Exports of Marine Products 1970-71, 1980-81, 1990-91" paywalled).

### T1.6 Elasticities and Armington [S]
- Armington meta-analysis (Bajzik et al. 2020, via https://en.wikipedia.org/wiki/Armington_elasticity): 3,524 estimates, corrected median 3.8, range about 2.5-5.1. Existing project file world-commodity-elasticities.md holds the commodity detail.
- India sector export-demand: Wijeweera and Reppas (2025), Foreign Trade Review 60(3), ARDL 1994-2021: price elasticities generally inelastic and often insignificant, income elasticities large (https://ideas.repec.org/a/sae/fortra/v60y2025i3p347-361.html). Not usable as 1950-2000 calibration.
- Dastagiri (2017, Outlook on Agriculture) tea/coffee export responsiveness: abstract is ambiguous (reports 61.4 and 13.5%); NEEDS-DATA, read paper before use.
- Developing-country import elasticities: NEEDS-DATA beyond the above.

### T1.7 India's tariff and licensing regime [P/S]
Source: Panagariya, "India's Trade Policy and a Road Map for Its Liberalization", Mercatus 2024, https://drupal.the1991project.com/sites/default/files/2024-07/4955_Panagariya_India_Trade_Policy_MR_v1_compressed.pdf, Table 1 and narrative. Applied MFN top rate by fiscal year.

| FY | Top tariff |
|---|---|
| 1990/91 | 355% |
| 1991/92 | 150% |
| 1992/93 | 110% |
| 1993/94 | 85% |
| 1994/95 | 65% |
| 1995/96 | 50% |
| 1997/98 | 40% (some sources say 45%) |
| 2007/08 | 10% |

Averages (via search summaries of WTO 1998, secondary [W]): 1990-91 simple average 113%, import-weighted 87%; import-weighted average 24.6% in 1996-97, 30.2% in 1999-2000. Verify against WTO Trade Policy Review India 1998 before use.
Narrative [S, Panagariya]: import-licensing and exchange control inherited from WWII; by the early 1960s non-essential consumer-goods imports fully banned and intermediate/capital imports under strict licensing; marginal relaxation in the second half of the 1970s (rupee depreciation, Middle East remittances), accelerated in the 1980s (OGL lists, export incentives); 1991 crisis: rupee devalued 18.3%, licensing withdrawn for raw materials, intermediates and capital goods; consumer-goods licensing ended only in 2001 after a WTO ruling (the quoted source says 2001; another says 1999 ruling, consistent).
NEEDS-DATA: average tariff 1950-1980 (not found); Kerala-specific imports by good (cashew raw nuts, rice and wheat, fertiliser, machinery, edible oils) and partner after 1960; the 1955-56 snapshot is in existing files.

### T1.8 Cochin port [P/W]
Existing data: data/cochin_port_traffic.csv (not redone). Cochin Port milestones (https://cochinport.gov.in/history): first ship 26 May 1928; experimental palletised cargo 1966; open berth Q9 1969; a first container-vessel call in 1973 (search summary says "first container vessel at an Indian port"; treat as unverified). Cochin share of Kerala's trade: NEEDS-DATA. Best lead: Thomas and Sankaranarayanan, "International Trade and Cochin Port 1881-1980" (CUSAT thesis), https://dyuthi.cusat.ac.in/xmlui/handle/purl/3135 (PDF could not be downloaded in this session).

---------------------------------------------------------------------
## K4. SOCIETY
---------------------------------------------------------------------

### K4.1 Population by religion, Kerala as now constituted [S]
Source: K.C. Zachariah, "Religious Denominations of Kerala", CDS Working Paper 468 (April 2016), Table 1 (from censuses), https://www.cds.edu/wp-content/uploads/WP468.pdf. Counts; percentages computed. Full counts in data/kerala_religion_census.csv. "Other" is residual (Sikh, Buddhist, Jain, others, not stated).

| Census | Hindu | Muslim | Christian | Total |
|---|---|---|---|---|
| 1951 | 8,344,351 (61.6%) | 2,374,598 (17.5%) | 2,825,720 (20.9%) | 13,544,669 |
| 1961 | 10,282,568 (60.9%) | 3,027,639 (17.9%) | 3,587,365 (21.2%) | 16,897,572 |
| 1971 | 12,683,277 (59.4%) | 4,162,718 (19.5%) | 4,494,089 (21.1%) | 21,340,084 |
| 1981 | 14,801,347 (58.2%) | 5,409,687 (21.3%) | 5,233,865 (20.6%) | 25,444,899 |
| 1991 | 16,668,587 (57.3%) | 6,788,354 (23.3%) | 5,621,510 (19.3%) | 29,078,451 |
| 2001 | 17,920,105 (56.3%) | 7,863,842 (24.7%) | 6,057,427 (19.0%) | 31,841,374 |
| 2011 | 18,282,492 (54.7%) | 8,873,472 (26.6%) | 6,141,269 (18.4%) | 33,406,061 |

Decadal growth (same table): Muslims +26.1% (1941-51), +27.5, +37.5, +30.0, +25.5%; Christians +24.8, +27.0, +25.3, +16.5, +7.4%; Hindus +24.6, +23.2, +23.4, +16.7, +12.6%. The 1981 census was the first to show more Muslims than Christians. Muslims overtook Christians because of higher fertility plus Christian emigration; Christian population grew only 84,000 in 2001-11 (Zachariah).
Note: a Wikipedia table gives Hindu 1971 59.4 and the same counts (consistent). Project issue: 1951 here is Kerala within present borders; the Travancore-Cochin and Malabar parts differ strongly (Malabar 1951 had a high Muslim share; see Wikipedia Malabar District via 1951 Madras census handbook, https://en.wikipedia.org/wiki/Religion_in_Kerala; numbers not extracted). NEEDS-DATA: religion split for Travancore, Cochin, Malabar separately 1951 (Census of India 1951 Travancore-Cochin and Madras volumes).
2011 districts (Zachariah Table 3): Muslim 70.4% Malappuram, 39.4% Kozhikode, 37.3% Kasaragod, 29.5% Kannur, 29.0% Palakkad, 28.8% Wayanad; Christian 43.6% Kottayam and Idukki, 38.3% Pathanamthitta, 38.1% Ernakulam, 24.3% Thrissur; Hindu 68.9% Alappuzha, 66.9% Thiruvananthapuram and Palakkad.

### K4.2 Communities within religions [S]
Zachariah WP 468 (Kerala Migration Survey 2011 base; counts 2011): Ezhava 7.215 million (about 21.6% of 33.4 m); Nairs a little under 4 million (about 12%); Sunni Muslims 8.3 million; Syro-Malabar Catholics about 2.346 m; Latin Catholics about 933,000; Jacobite 483,000; Orthodox 494,000; Mar Thoma 405,000. Ezhava plus Sunni Muslims over 46% of the state. Nairs and Nadars have started to decline; Shia Muslims decreasing. Ezhavas the most dispersed caste, Nadars the most concentrated.
Wikipedia (via Religion in Kerala, 2011): Thomas Christians 70.73% of Christians, Latins 13.3% (conflicts with Zachariah's 933,000/6.14 m = 15%; use Zachariah). [W]
1968 Kerala Socio-Economic Survey: Nair share 14.41% (secondary, Wikipedia Demographics of Nair community; primary report not seen); forward castes 33% of population, about half of them Syrian Christians (W via search). Ezhavas in 1941 Travancore: 17.5% of population but 4.2% of professional jobs (E.M.S. Namboodiripad citing Travancore Economic Survey; https://www.marxists.org/subject/india/cpi(m)/kerala-society-politics/ems-84-7.pdf) [S]. Land: a fragment attributes 1.4% of Ezhavas, 1.9% of Muslims and 0.1% of SC households to a (cut-off) land-holding category in the 1968 survey; category NEEDS-DATA.
NEEDS-DATA: Scheduled Caste sub-groups (Pulaya, Paraya) shares; Nair/Ezhava share by Census before 1941; 1961 Census Vol VII Part I-C subsidiary tables (digitised at https://gpura.org/item/1968-census-of-india-1961) may hold community counts.

### K4.3 Scheduled Castes and Tribes [P/W]
- 2001: SC 3,123,941 (9.8%); ST 364,189 (1.14%).
- 2011: SC about 3.04 million (9.1%); ST 484,839 (about 1.5%). (Press and Census 2011 abstract; https://www.indiaspend.com/wp-content/uploads/2020/09/INDIA_CENSUS_ABSTRACT-2011-Data_on_SC-STs.pdf.)
- 1951-1991: NEEDS-DATA. The Wikipedia "Demographics of Kerala" percent column is unlabelled and was not used. Census of India SC/ST special tables (censusindia.gov.in/nada/index.php/catalog/42910 and /12466) should hold them.

### K4.4 Gaps between communities [S/P]
- Sachar Committee 2006: Muslims 10.4% of Kerala state government employment (about 2.69 lakh employees) against a population share of 24.7% (2001) (Kerala government memorandum quoting Sachar, via search; a KSSP-based table gives 11.4% against 26.9%). PSUs: 9.5% Muslims in Kerala state PSUs. Verify against the Sachar report Chapter on state profiles.
- Emigration (KMS 2011, Zachariah): Hindus 56% of population but 36% of emigrants; Muslims 41% of emigrants (26.6% of population); Christians 22% of emigrants (19% of population). Emigrants per 100 households: Mar Thoma 59.4, Syro-Malabar 26.4. Nairs high among Hindus; Sunnis about the same as Mar Thoma.
- Education: Christians best educated among the three religions; among Hindus only Brahmins and Nairs approach Christian secondary-education rates; Muslims and other castes lower (Zachariah).
- Literacy by community, land owned by community, poverty by community: NEEDS-DATA beyond the above (Paloli Mohammed Kutty committee report 2008 and NSS 55th round unit-level data are the leads; the Kerala Development Report 2008 may carry them).

### K4.5 Reservation [P/S]
- 1936: Travancore Communal Reservation Order (named in a University of Kerala thesis catalogue entry, https://sgbeta.inflibnet.ac.in/items/a0965e4d-87b2-4d46-854c-dd67bbb8aaa9/full) [S, title only]. 1952: Travancore-Cochin replaced fixed group quotas by a communal-reservation system on a committee report (same source, via search).
- Nettur P. Damodaran chaired the Backward Class Reservation Commission appointed 1967 under E.M.S. Namboodiripad's government; report 1970, published 1971 (https://en.wikipedia.org/wiki/Nettur_P._Damodaran) [W]. Recommendations NEEDS-DATA.
- Kumara Pillai Commission (1961/1964 per brief): NOT verified; NEEDS-DATA.
- Kerala PSC rules (https://www.keralapsc.gov.in/node/168) [P]: Rule 14 unit of 20 posts: 2 SC/ST (of every 5, 1 ST and 4 SC), 8 OBC (40%), 10 open merit. Rule 17(2)(a), out of every 40 OBC appointments, other posts: Ezhava/Thiyya/Billava 14, Muslims 12, Latin Catholics and Anglo-Indians 4, Nadars 2, SC converts to Christianity 1, Viswakarma 3, Dheevara 1, other OBC 3. Last-grade service: 11, 10, 4, 3, 2, 2, 2, 6. Reservation capped at 50% of a year's vacancies (Rule 15). Rule 14 notes: amendment deemed effective 17 Dec 1958; amendment effective 12 March 1970; GO MS 20/70/PD of 21 Jan 1970. These are present rules, not the 1950s-1970s quotas; dates when each sub-quota was introduced are NEEDS-DATA. The 10% SC/ST, 40% OBC split is as printed; do not assume it for earlier periods.

### K4.6 Community organisations [W]
- SNDP Yogam: registered 15 May 1903, HQ Kollam (https://en.wikipedia.org/wiki/Sree_Narayana_Dharma_Paripalana_Yogam). Membership: NEEDS-DATA.
- Nair Service Society: founded 31 Oct 1914 as Nair Brithya Jana Sangham, renamed NSS 11 July 1915, HQ Perunna, Changanassery (https://en.wikipedia.org/wiki/Nair_Service_Society). Membership: NEEDS-DATA.
- IUML Kerala unit founding and membership, KPMS, Catholic bishops' council dates, Samastha: NEEDS-DATA (not reached).

### K4.7 Communal and political violence [W/P]
- Thalassery (Tellicherry) riots: began 28 or 29 December 1971 (sources differ), roughly four days then sporadic into early 1972; Justice Joseph Vithayathil Commission appointed February 1972 (via Asianet/Sabrang/Thread Reader snippets). Deaths, injuries, property and mosque damage: NEEDS-DATA. Called the first major communal riot in post-independence Kerala.
- Marad, Kozhikode (https://en.wikipedia.org/wiki/Marad_massacre, flagged for citations): 3-4 January 2002 clash, five deaths (the article gives 3 Hindu plus 2 Muslim in the text, 2 plus 3 in the infobox); 2 May 2003 attack, eight Hindu fishermen killed plus one attacker killed accidentally (nine). Judge Thomas P. Joseph commission reported Feb 2006, tabled Sept 2006. Dec 2008 special court convicted 63, acquitted 76; Jan 2009 62 life sentences (the article also says 63; inconsistent).
- Kannur and state political killings (press, [W]): about 216 deaths in Kannur 1969-2016, 69 in 2000-2016 (31 BJP-RSS, 30 CPI(M)) per police data under RTI; statewide 172 political murders 2000-2017 (CPI(M) 85, RSS/BJP 65, Congress 11, IUML 11); Kannur 36% of state political murders in 15 years from 2000 (NCRB) (https://www.thenewsminute.com/kerala/kannur-s-trail-blood-how-every-major-party-kerala-has-history-political-violence-69636; https://theprint.in/politics/inside-kerala-cycle-rss-cpm-revenge-killings/30764). Official series: NEEDS-DATA. Another tally: 200 Kannur deaths 1972-2017 (78 CPI(M), 68 RSS, 36 Congress), source conflict.
- Inter-caste marriage rates and caste mobility indicators: NEEDS-DATA.

---------------------------------------------------------------------
## J1. CRIME, POLICE, JUSTICE
---------------------------------------------------------------------

### J1.1 IPC crime [P/S]
All-India IPC series 1951-1981 [S] from Chakraborty (SATP Faultlines 14), https://www.satp.org/satporgtp/publication/faultlines/volume14/Article5.htm:

| Year | Population m | IPC crimes '000 | Rate per 100,000 |
|---|---|---|---|
| 1951 | 361.1 | 650 | 179.9 |
| 1961 | 437.7 | 625 | 142.9 |
| 1971 | 551.2 | 953 | 172.8 |
| 1981 | 690.1 | 1,386 | 200.8 |

All-India by head [P] (MoSPI Statistical Abstract India 2006, Table 31.1, NCRB; mospi URL in CSV): 1991 total 1,678,375 (murder 39,174; dacoity 10,831; robbery 26,428; burglary 132,087; theft 362,928; riots 105,309); 2000 1,771,084 (murder 37,399; riots 80,456); 2005 1,822,602 (murder 32,719; riots 56,235).
Kerala 2005 [P] (same Table 31.1, calendar year): murder 388; dacoity 110; robbery 621; burglary 4,110; theft 5,454; riots 6,535; other IPC 87,132; total 104,350. Kerala riots (6,535) are 6.3% of Kerala IPC but 11.6% of India's 56,235 riots; Kerala's total is 5.7% of India's 1,822,602 while Kerala has about 3% of India's population (population share approximate, not sourced).
Rates: Kerala 1990 about 230.5 per lakh (eighth-highest state; opinion column citing NCRB, https://swaminomics.org/kerala-debate-its-crime-data-does-tell-a-grim-story-2/) [W]; 2009 Kerala 341.5 vs India 181.4 (highest of states; NCRB Crime in India 2009, https://www.latestlaws.com/wp-content/uploads/2018/07/National-Crime-Record-Bureau-Report-NCRB-2009.pdf) [P]; 2012 455.8 [W]; 2022 661 vs 258.1 (Onmanorama citing NCRB) [W].
NEEDS-DATA: Kerala IPC totals and heads for 1953-2004 (NCRB Crime in India annual volumes 1953-; Kerala Police/SCRB historical tables; Kerala Statistics). The Kerala Police web pages carry only 2008+ charts (and one unlabeled series); Kerala_Police_Activity_Report_2018.pdf (https://keralapolice.gov.in/storage/pages/custom/ckFiles/file/Kerala_Police_Activity_Report_2018.pdf) is too large for this tool and may contain longer series. Crimes against women by year: NEEDS-DATA.
Reporting caveat: NCRB states that better reporting systems can raise recorded rates; Kerala's high rate partly reflects registration practice (NCRB guidance via search; verify).

### J1.2 Police [P/W]
- Kerala 2005 actual strength (31 Dec) [P]: civil 35,216, armed 7,878, total 43,094; 110.9 per 100 sq km; 1.3 per 1,000 population; 3.9 IPC cases per civil policeman (MoSPI SA 2006 Tables 31.15-31.16). India: 1991 total 1,152,586 (civil 903,849, armed 248,737), 1.4 per 1,000; 2005 1,342,858, 1.2 per 1,000.
- Kerala sanctioned strength about 62,618 in recent BPRD data (Wikipedia Kerala Police; date unclear), 484 law-and-order stations (one source says 564 incl. special; another 1,117) [W]. Sanctioned about 193 per lakh vs actual about 182 (IndiaSpend/IANS summaries via search) [W].
- Institutions: Kerala Police formed 1 Nov 1956 from Travancore (1936 state police) and Cochin forces; Kerala Police Act 1960; first women's police station India, Kozhikode 1973 [W].
- Pre-1990 Kerala strength and stations: NEEDS-DATA here; see real-payroll-1950-1966.md for posts.
- Rajan case [W/P]: engineering-college student P. Rajan (Calicut REC) arrested about 29 Feb to 1 March 1976 during the Emergency and died in custody at the Kakkayam camp; father T.V. Eachara Warrier's habeas corpus petition (High Court order April 1977); K. Karunakaran resigned as Chief Minister 25 April 1977 (The Wire); Wikipedia's 1978 conflicts (https://en.wikipedia.org/wiki/Rajan_case, https://thewire.in/politics/remembering-rajan-the-innocent-victim-of-brutal-emergency-excesses). Police firing and custodial death counts by year: NEEDS-DATA.

### J1.3 Courts [P]
- India: 20.39 judges per million (Lok Sabha, Nov 2019, sanctioned strength, Census 2011 base); all-India High Court pending 607,918 at end 1977 (Law Commission). Kerala High Court pending 157,430 on 31 Jan 2016 (Rajya Sabha). Today about 20.5 lakh total in Kerala (NJDG via Kerala Kaumudi). 
- 1950-2000 Kerala High Court pendency and subordinate court pendency, judges per million: NEEDS-DATA. Lead: Lok Sabha 6 Dec 1991 Q (court-wise HC pendency 1988-90, https://eparlib.nic.in/bitstream/123456789/17521/1/10_II_06121991_p227_p230_T179.pdf; download failed here) and Law Commission 120th report.
- Disposal by courts (conviction rates) per state is in MoSPI SA 2006 Tables 31.2-31.3; Kerala rows not extracted. Charge-sheeting rate 2022 96.0%, highest in India (NCRB via Onmanorama) [W].

### J1.4 Prisons [W]
India prison population (not Kerala): 196,221 (1993), 216,402 (1995), 275,605 (1998), 272,079 (2000) (prisonstudies.org/country/india). Kerala prison population, capacity, occupancy by year: NEEDS-DATA (NCRB Prison Statistics India 1995-; dataful.in/datasets/19005 is a consolidated series).

### J1.5 Excise and liquor crime
Not redone (see abkari/R-C2-abkari-data.md). Illicit-liquor deaths and abkari cases by year beyond that file: NEEDS-DATA.

---------------------------------------------------------------------
## Contradictions or cautions for the project
1. The brief said "1961 Kumara Pillai commission" and "1970 Nettur". Sources reached say Nettur commission was appointed 1967, reported 1970, published 1971; the Kumara Pillai commission could not be confirmed.
2. Marad is 2002 (January) and 2003 (May): two separate incidents, not one.
3. Cashew: Indian kernel exports in volume are not monotone; 1980-81 (32.3 kt) is below 1960-61 (43.6 kt).
4. Zachariah's Table 1 prints 54.9% Hindu for 2011 but his counts give 54.7% (18,282,492/33,406,061); use counts.
5. Economic Survey spice value for 1980-81 (Rs 11 cr, $14 m) is inconsistent with 84.2 kt and the neighbouring years; do not use as printed.
