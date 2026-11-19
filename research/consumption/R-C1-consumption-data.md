# R-C1: Consumption data for the QUAIDS calibration (D31)

Researcher sweep, 2026-11-19. Grades: A strong (primary table read directly), B fair (primary but small sample, OCR, or different
population), C weak (secondary or context only). Nothing here is invented; every "not found" is in the gaps list.
Scans were read from archive.org text/page images; OCR digits were checked against the page image where marked "image-read".

## 0. Summary table

| Item | Found? | Best source | Grade |
|---|---|---|---|
| 1. NSS 1950s-60s budget shares by class, Kerala/T-C/Madras/Malabar | NOT FOUND (no state tables reachable online) | - | - |
| 1b. NSS all-India 1950s-60s shares by class | NOT FOUND directly; only LES marginal budget shares (Radhakrishna-Murty, rounds 2-25) | IIASA WP-80-098 Table 3 | B |
| 2. Kerala-specific surveys 1950s | FOUND: Labour Bureau Family Living Survey, Alleppey and Alwaye, 1958-59 (industrial workers) | archive.org DLI scans | A (narrow population) |
| 3. Indian demand-system elasticities | PARTLY: LES (b parameters) for 1950-71; AIDS/QUAIDS studies are all post-1980 and not collected | IIASA WP-80-098 | B |
| 4. Ownership of radio, bicycle, sewing machine, watch | PARTLY: Alleppey/Alwaye 1958-59 worker families; all-India radio licences 1950, 1964, 1973, 1976; no Kerala census-of-houses 1971 figures retrieved | see section 4 | B/C |
| 5. Household saving rate | FOUND, but as % of GDP (gross, fiscal year), not of disposable income | Economic Survey 2007-08 Table 1.6 | A for what it is |
| 6. Diet by community | PARTLY: Alleppey beef/fish quantities and religion mix 1958-59; no community-by-diet survey of the 1950s-60s found | Alleppey Table 6.1, 3.2 | B/C |

## 1. NSS consumer expenditure 1950s-60s

### 1.1 What could not be found
No state-level (Travancore-Cochin, Kerala, Madras, Malabar, South Canara) NSS budget-share table for rounds 1-18, and no all-India
share-by-MPCE-class table for the 1950s-60s, was reachable. archive.org holds only "Tables with notes on consumer expenditure,
fourth round, Apr-Sep 1952" (a Tamil-library copy, id `tdl.37266-tables-with-notes-on-consumer-expenditure-foruth-round-april-septemper`,
not read) and NSS No. 169 (1963-64 round, `in.ernet.dli.2015.40445`, not read). The mospi.gov.in report series (e.g. Report 484) starts
at the 43rd round (1987-88). Next step if wanted: open those two scans (Digital Library of India) and the DLI copies of NSS Nos. 1-100.

### 1.2 Kerala position in NSS (qualitative, grade C)
Source: chapter "Kerala: A Strange Case of Poverty", Recherches de sciences sociales sur l'Asie du Sud vol. III, EHESS
(https://books.openedition.org/editionsehess/24308), citing Chatterjee & Bhattacharya (1974), Mukherjee (1969), Vaidyanathan (1974),
CDS (1975), Dandekar & Rath (1971). Figures as relayed by that chapter (I did not open the originals):
- Rural Kerala rank by MPCE among 15 states, 1957-68: third or fourth from bottom in early rounds, sixth in 1961-62, later lowest. Urban Kerala: fifth in earliest round, then among the three lowest.
- NSS 1963-64 (Mukherjee 1969): about 1/7 of rural and 1/5 of urban Kerala households in the bottom 10% of all-India households.
- NSS 1960-61 (Vaidyanathan 1974): poverty line Rs 11 per capita per month; nearly 1/4 of rural Kerala below it vs about 1/6 all-India.
- NSS 1961-62 calories: Kerala 1,620 kcal/day, lowest of states; CDS food-balance sheet 2,337-2,340 kcal for the same year. The chapter says the NSS under-reported tapioca, bananas, coconut oil and omitted coconut kernel. Implication for calibration: NSS Kerala shares for "other cereals/tapioca" and "oils" are likely too low.
- Dandekar & Rath (2,250 kcal norm): 91% of rural and 89% of urban Kerala below adequate intake (as relayed).
- Conflicting claim to treat with caution: a rural Kerala MPCE of about Rs 36 vs all-India about Rs 35 is for NSS 1970-71 (preliminary), not 1961-62.

### 1.3 Comparability caveat for early rounds
Datt (World Bank), "Poverty in India 1951-1994", https://documents1.worldbank.org/curated/en/253831468049773494/pdf/900360WP0Pover00Box385299B00PUBLIC0.pdf :
imputed (home-produced) consumption was 43.7% of rural and 10.8% of urban consumption in rounds 3-4 (as relayed by search result; grade C until the page is checked).

### 1.4 LES marginal budget shares, all-India, NSS rounds 2-25 (about 1950-71), by expenditure group
Source: R. Radhakrishna and K.N. Murty, "Models of Complete Expenditure Systems for India", IIASA WP-80-098 (May 1980),
https://pure.iiasa.ac.at/1371/1/WP-80-098.pdf, Table 3 "LES parameter estimates" (pdf pages 25-34; image-read). Groups are expenditure
groups at constant 1961-62 prices (17th round classes): I = Rs 0-8 per capita per month; II = 8-11 and 11-13; III = 13-15, 15-18, 18-21;
IV = 21-24, 24-28, 28-34; V = 34-43 and above. LES b = marginal budget share (sum 1 within a group); income elasticity = b / average
budget share. Model I and Model II differ only in estimation form. Grade B (published estimate; NSS data on broad groups; 9 groups, not 25).

| Group (rural all-India) | I (Model I / II) | IV (Model I / II) | V (Model I / II) |
|---|---|---|---|
| Cereals | 0.5774 / 0.5789 | 0.1791 / 0.1880 | 0.0802 / 0.0801 |
| Milk and products | 0.0361 / 0.0333 | 0.1560 / 0.1551 | 0.0726 / 0.0703 |
| Edible oil | 0.0405 / 0.0388 | 0.0230 / 0.0239 | 0.0279 / 0.0269 |
| Meat, fish, egg | 0.0271 / 0.0238 | 0.0296 / 0.0323 | 0.0128 / 0.0153 |
| Sugar and gur | 0.0247 / 0.0272 | 0.0405 (OCR "0.045") / 0.0399 | 0.0282 / 0.0260 |
| Other food | 0.1495 / 0.1497 | 0.1098 / 0.1119 | 0.0722 / 0.0703 |
| Clothing | 0.0152 / 0.0222 | 0.1370 / 0.1357 | 0.1216 / 0.1202 |
| Fuel and light | 0.0537 / 0.0516 | 0.0343 / 0.0322 | 0.0213 / 0.0209 |
| Other non-food | 0.0758 / 0.0746 | 0.2859 / 0.2810 | 0.5633 / 0.5700 |

Urban, Group I only (Model I / II): cereals 0.4870 / 0.4862; milk 0.0439 / 0.0452; oil 0.0451 / 0.0456; meat-fish-egg 0.0290 / 0.0356;
sugar 0.0303 / 0.0336; other food 0.1753 / 0.1799; clothing 0.0183 / 0.0172; fuel 0.0741 / 0.0700; other non-food 0.0970 / 0.0867.
Not read: rural groups II and III (pdf pages 26-27), urban groups II-V (pdf pages 31-34). Reading them is a 5-minute job if needed.
The paper also has a subgroup model (cereals, fruits and vegetables, other food) in Tables after Table 3, not read.
Use: gives the shape of the Engel curve (cereals marginal share falls from about 0.58 at the bottom to about 0.08 at the top;
non-food rises from about 0.08 to about 0.56). The same paper's data run NSS rounds 2-25, group price indices from Economic Adviser's wholesale price relatives.

## 2. Kerala-specific surveys (Labour Bureau Family Living Survey among Industrial Workers, 1958-59)

Publisher: Labour Bureau, Ministry of Labour and Employment, Govt of India (printed 1965). Population: families of industrial workers
(registered factories) in the centre; not the general population; urban; sample of 120 families in Alleppey for the durables module.
Kerala centres digitised: Alleppey (https://archive.org/details/in.ernet.dli.2015.502419) and Alwaye/Aluva
(https://archive.org/details/in.ernet.dli.2015.502420); general report https://archive.org/details/in.ernet.dli.2015.502416 (not read).
Quilon, Calicut, Trivandrum etc. were not among the 40 digitised centre reports found. Monthly figures, rupees, calendar month preceding
survey, 1958-59. Grade A for what they measure (but workers, deficits budgets: Alleppey average receipts Rs 78.23 vs consumption Rs 95.94).

### 2.1 Alleppey 1958-59, average consumption expenditure per family per month (Rs 95.94)
Report text ch. 5 (p. 31): food Rs 59.11 (62%); tobacco, pan, supari, intoxicants Rs 3.46 (about 3%; 3.60% in Table 5.2); fuel and light
Rs 4.58 (5%); housing, water, household appliances Rs 6.40 (7%); clothing, bedding, headwear, footwear Rs 7.49 (8%); other (personal care,
medical, transport, etc.) Rs 14.90 (15%). Average Rs 17.49 per capita, Rs 21.71 per adult consumption unit (Table 5.3). Share of families by
family income: below Rs 30: 4.22%; 30-60: 33.56%; 60-90: 31.89%; 90-120: 18.54%; 120-160: 5.34%; 160-210: 5.24%; 210+: 1.21%.

Table 5.2 (multiple-member families, percent of consumption): food 61.73; pan, supari, tobacco, alcohol 3.60; fuel and light 4.79; rent and
water 3.67; house upkeep, appliances, furniture, services 2.99; clothing, bedding, footwear, headwear 7.73; personal care 2.87;
education and reading 0.86; recreation 0.48; medical care 4.11; other (subscriptions, ceremonials, laundry etc.) 7.16.
Single-member families (2% of families): food 51.31%, clothing etc. 15.23%.

Table 5.7 (page 36-37, image-read): average monthly expenditure per FAMILY (Rs) by per capita income class (Rs per month), columns
<5 | 5-<10 | 10-<15 | 15-<20 | 20-<25 | 25-<35 | 35-<50 | 50-<65 | 65+ | All. Columns 1-2 and 8-9 have very few families; use the All column and
the middle columns.

| Item (Rs per family per month) | <5 | 5-10 | 10-15 | 15-20 | 20-25 | 25-35 | 35-50 | 50-65 | 65+ | All |
|---|---|---|---|---|---|---|---|---|---|---|
| Cereals and products | 23.85 | 27.78 | 32.07 | 31.99 | 27.42 | 32.04 | 30.97 | 14.87 | 20.32 | 30.12 |
| Pulses | 0.31 | 0.30 | 0.35 | 0.51 | 0.48 | 0.43 | 0.40 | 0.38 | 0.39 | 0.39 |
| Oilseeds, oils, fats | 0.76 | 0.81 | 0.94 | 1.08 | 0.90 | 1.22 | 1.17 | 0.82 | 0.86 | 0.95 |
| Meat, fish, eggs | 2.20 | 3.75 | 4.12 | 5.21 | 4.43 | 5.50 | 4.56 | 2.75 | 1.84 | 4.31 |
| Milk and products | 1.64 | 1.58 | 1.82 | 2.58 | 2.64 | 3.48 | 2.82 | 5.51 | 2.15 | 2.16 |
| Vegetables | 0.77 | 0.64 | 0.78 | 0.83 | 0.91 | 0.69 | 0.82 | 0.75 | 0.80 | 0.76 |
| Fruits | 1.79 | 2.10 | 2.92 | 3.54 | 2.35 | 4.40 | 3.08 | 6.01 | 3.64 | 2.90 |
| Condiments, spices, sugar | 3.84 | 4.59 | 4.95 | 5.39 | 5.10 | 6.72 | 4.36 | 2.16 | 4.18 | 5.04 |
| Non-alcoholic beverages | 0.98 | 1.07 | 1.00 | 1.15 | 0.98 | 1.17 | 0.86 | 0.82 | 0.51 | 1.05 |
| Prepared meals, refreshments | 4.26 | 7.89 | 11.06 | 14.18 | 13.09 | 16.89 | 15.08 | 8.97 | 9.11 | 11.43 |
| Food subtotal | 40.40 | 50.51 | 60.01 | 66.46 | 58.30 | 72.54 | 64.12 | 43.04 | 43.80 | 59.11 |
| Pan, supari | 0.66 | 0.72 | 0.72 | 0.71 | 0.78 | 0.81 | 0.72 | 0.70 | 1.17 | 0.73 |
| Tobacco products | 1.62 | 1.71 | 1.89 | 1.98 | 2.58 | 2.52 | 3.48 | 0.99 | 0.84 | 1.99 |
| Alcoholic beverages | 0.17 | 0.53 | 0.93 | 0.50 | 0.87 | 1.57 | - | 1.60 | 0.06 | 0.74 |
| Fuel and light | 4.47 | 4.34 | 4.44 | 4.79 | 4.85 | 5.46 | 4.23 | 2.78 | 3.44 | 4.58 |
| House rent, water, repairs | 2.42 | 4.66 | 5.54 | 4.88 | 4.53 | 8.24 | 3.57 | 2.80 | 3.81 | 5.13 |
| Furniture and furnishings | 0.70 | 0.28 | 0.34 | 0.85 | 0.10 | 0.42 | 0.71 | - | 0.42 | 0.43 |
| Household appliances | 0.29 | 0.40 | 0.93 | 1.04 | 1.31 | 0.53 | - | - | 5.03 | 0.84 |
| Clothing, bedding, headwear | 5.56 | 2.10 | 5.51 | 6.73 | 4.93 | 7.95 | 9.98 | 4.11 | 13.22 | 5.25 |
| Footwear | - | 0.08 | 0.13 | 0.11 | 0.15 | 0.22 | - | - | - | 0.11 |
| Miscellaneous (laundry etc.) | 1.77 | 1.67 | 2.17 | 2.44 | 2.22 | 2.50 | 2.78 | 2.53 | 2.24 | 2.13 |
| Medical care | 4.57 | 3.67 | 3.39 | 3.53 | 6.88 | 4.28 | 3.39 | 9.27 | 2.53 | 3.93 |
| Personal care | 2.22 | 2.25 | 2.73 | 2.89 | 2.76 | 3.71 | 4.27 | 2.36 | 1.97 | 2.75 |
| Education and reading | 0.46 | 0.58 | 0.93 | 0.90 | 0.32 | 1.85 | 1.02 | 0.27 | 0.05 | 0.83 |
| Recreation and amusement | 0.10 | 0.17 | 0.33 | 0.60 | 0.63 | 1.39 | 0.76 | 0.37 | 0.32 | (illegible) |
| Transport and communication | 0.36 | 0.79 | 0.70 | 1.04 | 2.35 | 2.39 | 2.91 | 1.47 | 1.37 | 1.12 |
| Subscriptions, gifts, ceremonials | 1.40 | 1.98 | 1.16 | 2.01 | 3.43 | 8.97 | 1.72 | 1.22 | 249.87 | 5.05 |
| Personal effects, misc. | - | 0.14 | 0.25 | 2.78 | 0.15 | 0.12 | 0.54 | 0.03 | 3.40 | 0.76 |
| Total consumption | 67.17 | 76.58 | 92.10 | 104.24 | 97.14 | 125.47 | 104.23 | 73.54 | 333.54 | 95.94 |

Note: the 65+ column has a Rs 249.87 subscription entry from one or two families (a wedding or similar); ignore that column. Recreation,
All column is illegible in the scan; Table 5.6 / Appendix would give it (not read). From the All column: shares of consumption are food 61.6%,
cereals 31.4%, prepared meals 11.9%, meat-fish-egg 4.5%, milk 2.3%, fruit 3.0%, spices-sugar 5.3%, pan and tobacco 2.8%, alcohol 0.8%,
fuel 4.8%, rent-and-repairs 5.3%, clothing 5.5%, footwear 0.1%, medical 4.1%, education 0.9%, transport 1.2%, personal care 2.9%
(my arithmetic from the table). The report notes food share varied little with income apart from the highest class.
Fraction of families reporting: prepared meals about 97%, non-alcoholic beverages 98%, alcoholic beverages 21%, furniture 20%, education
42%, recreation 40%, transport 51%, savings or investment 21%, remittances 2% (text after Table 5.7).

### 2.2 Alleppey quantities (Table 6.1, p. 41-42, image-read), per family per month
Rice 48.76 kg (358 families reporting); tapioca 11.79 kg (305 reporting); coconut oil 0.37 kg (351); fresh fish 6.29 kg (353); dry fish
0.12 kg (103); beef 1.50 kg (62); goat meat 0.07 kg (22); mutton 0.02 kg (21); pork 0 (2); hen egg 1.91 numbers (49); cow milk 1.64 l (121);
pulses small (arhar 0.23 kg, 163 reporting). The "families reporting" column counts families that reported quantities (358 in this
column evidently refers to a larger quantity subsample than the 120 durables subsample; unsure of the exact denominator, do not compute
penetration rates as final).
Nutrition (Table 6.2): consumed per family per day 8,408 kcal against 12,009 recommended (OCR; unsure of the units rounding), so calories
about 70% of the ICMR-based norm. Grade B.

### 2.3 Alwaye (Aluva) 1958-59
Average consumption Rs 153.01 per family per month: food Rs 85.77 (56%); tobacco, pan, supari Rs 5.01 (3%); alcohol Rs 1.27 (1%); fuel and
light Rs 6.63 (4%); housing, water, repairs, appliances, services Rs 11.05 (7%); clothing, bedding, headwear, footwear Rs 17.47 (12%);
other Rs 25.81 (17%). Food per adult unit Rs 19.63 a month. About 67% of families had deficit budgets (Alleppey: 80%).

## 3. Published demand-system estimates

- Radhakrishna and Murty 1980 (section 1.4 above): LES; NSS rounds 2-25 (1950-71), all-India rural and urban, five expenditure groups. Grade B. Elasticities = b / budget share, which can be computed from section 2 or from NSS shares when found.
- Radhakrishna and Murty's own text states food expenditure elasticities are large and "approach unity for poorer households" (via a search snippet of an ICRISAT report by K.N. Murty; unverified; grade C).
- K.N. Murty (1980), "Consumer behaviour in India: an application of the Rotterdam demand system", European Economic Review 14(2): 221-235, https://ideas.repec.org/a/eee/eecrev/v14y1980i2p221-235.html ; bibliographic record only, numbers not read. Period presumably NSS 1950s-70s; unsure.
- NOT collected: Meenakshi and Ray, Kumar et al., Gaiha et al. QUAIDS/AIDS studies. All I located (Gaiha, Kaicker, Imai, Thapa 2012, https://www.rieb.kobe-u.ac.jp/academic/ra/dp/English/DP2012-14.pdf) use NSS 1993-2009, so they are outside the 1950s-60s period and cannot calibrate historic elasticities; they are usable only as a late-period comparison.

## 4. Ownership of radios, bicycles, sewing machines, watches

All grade B or C. Only worker-family evidence for Kerala 1958-59.
- Alleppey 1958-59, Table 13.3 (families possessing selected durables; denominator about 120 families): sewing machine 1 (0.83%); wrist watch 6 (5.0%); clock or timepiece 6 (5.0%); gramophone 1 (0.83%); fountain pen 37 (30.8%); cot 55 (45.8%); chair 30 (25.0%); buffalo 21 (17.5%). Radio and bicycle not listed in the table text I read (OCR-read; image not checked). Grade B (n about 120).
- Alwaye 1958-59 (denominator about 59 families): radio set 1 (1.7%); wrist watch 10 (about 17%); bicycle 1 (1.7%); clock 10 (about 17%); chair 22 (37%); fountain pen 26 (44%). Grade B (n about 59, OCR percentages).
- All-India radio broadcast receiving licences (grade C; Lok Sabha / Rajya Sabha answers via search snippets, not opened): about 546,200 in 1950 (NCERT, https://sathee.iitk.ac.in/ncert-books/class-12/sociology/social-change-and-development-in-india/chapter-07-mass-media-and-communications); 4,309,814 at 31 Dec 1964 (https://eparlib.nic.in/bitstream/123456789/2882744/1/03_XI_26-04-1965_p36_p36_u2620.pdf); 14,033,919 at 31 Dec 1973 and 14,848,097 at 31 Dec 1974 (https://rsdebate.nic.in/bitstream/123456789/451114/1/PQ_88_09051974_S347_p47_p49.pdf); 17,359,710 at 31 Dec 1976 (https://rsdebate.nic.in/bitstream/123456789/433854/1/PQ_101_24061977_U590_p58_p59.pdf). A Kerala split was not retrieved.
- Census 1971 Housing Report and Tables, Kerala (Part IV, Series 9) exists on censusindia.gov.in (catalogue ids 31056, 31678 appeared); household-asset figures in 1971 were not retrieved, and I am not sure the 1971 houselist even asked about assets. Do not assume.
- Later reference, 2001 census (grade B, not our period): radio/transistor 59.2% of Kerala households vs 35.1% India; bicycle 18.5% Kerala vs 43.7% India (https://new.census.gov.in/nada/index.php/catalog/27643/download/30788/Data%20on%20Housing%20StockHousehold%20Amenities%20and%20Assets%20Presentation%20Kerala.pdf).

## 5. Household saving (India)

Source: Economic Survey 2007-08, Table 1.6 "Gross domestic savings and investment (as per cent of GDP)", 1999-00 series, household
sector, fiscal year (April-March), gross saving as % of GDP at market prices (NOT of disposable income):
https://www.indiabudget.gov.in/budget_archive/es2007-08/chapt2008/tab16.pdf . Grade A as a series, but a different denominator.

| FY | Household | Private corporate | Public | Total GDS |
|---|---|---|---|---|
| 1950-51 | 5.7 | 0.9 | 2.0 | 8.6 |
| 1951-52 | 5.1 | 1.3 | 2.7 | 9.0 |
| 1952-53 | 5.7 | 0.6 | 1.7 | 8.0 |
| 1953-54 | 5.4 | 0.8 | 1.5 | 7.6 |
| 1954-55 | 6.2 | 1.1 | 1.8 | 9.1 |
| 1955-56 | 9.0 | 1.2 | 2.1 | 12.3 |
| 1956-57 | 8.4 | 1.2 | 2.3 | 11.9 |
| 1957-58 | 6.8 | 0.9 | 2.3 | 10.0 |
| 1958-59 | 6.2 | 0.9 | 2.0 | 9.1 |
| 1959-60 | 7.6 | 1.2 | 2.1 | 10.8 |
| 1960-61 | 6.5 | 1.6 | 3.1 | 11.2 |
| 1961-62 | 6.2 | 1.7 | 3.3 | 11.2 |
| 1962-63 | 7.0 | 1.7 | 3.5 | 12.3 |
| 1963-64 | 6.3 | 1.7 | 3.8 | 11.9 |
| 1964-65 | 6.3 | 1.5 | 3.8 | 11.6 |
| 1965-66 | 8.6 | 1.4 | 3.6 | 13.7 |
| 1966-67 | 9.5 | 1.3 | 2.8 | 13.6 |
| 1967-68 | 8.1 | 1.1 | 2.4 | 11.6 |
| 1968-69 | 7.9 | 1.1 | 2.8 | 11.8 |
| 1969-70 | 9.7 | 1.3 | 3.0 | 14.0 |
| 1970-71 | 9.5 | 1.5 | 3.3 | 14.2 |

Older vintage (Economic Survey 2000-01 Appendix 1.5, https://indiabudget.gov.in/budget_archive/es2000-01/app1.5.pdf): household 6.2 (1950-51),
9.6 (1955-56), 7.3 (1960-61), 9.4 (1965-66), 10.1 (1970-71). Vintages differ by up to about 1 point, so any matching target should name the series.
Share of household saving held financially is a different series (RBI working group 1982, "Capital Formation and Saving in India 1950-51 to
1979-80"); not retrieved. Household saving as % of disposable income: NOT FOUND. Alleppey 1958-59 industrial-worker families: receipts
Rs 102.87 vs disbursements Rs 103.14 (Table 7.1, balancing difference -0.27 on average; 80% of families in deficit); savings and investments
Rs 2.07 of Rs 95.94 consumption plus ornaments Rs 0.76 (grade A for workers only; they dissave on net via debt, Rs 3.77 repaid).

## 6. Diet by community

- Alleppey 1958-59 (workers, about 120-family subsample): religion Hindu about 58.3% of families, Christian about 35.6% (OCR "3.vr)7", unsure), others about 6.1%
  (Table 3.2); average family size Hindu 5.74, Christian 5.38, other 6.0. Table 6.1 gives beef consumed by 62 reporting families (17% of the
  358-family quantity column; denominator uncertain), average 1.50 kg per family per month, against fresh fish 6.29 kg (353 reporting). No
  cross-tabulation of beef or fish by religion was found. Grade C for community inference.
- Alwaye 1958-59: beef reported by a handful of families; fresh fish by 99 families (OCR; unsure).
- Modern anchor (not our period): NSS 68th round 2011-12 all-India beef-eating incidence about 42% (Muslims), 27% (Christians), 5% (Hindu SC/ST), flagged as underreported; and a Tribune report that more than 80% of Malayali Hindus are non-vegetarian (https://www.tribuneindia.com/news/archive/nation/beef-no-taboo-for-kerala-hindus-153903). Grade C, wrong period, secondary.
- Kerala budget speech 1962-63 (R. Sankar, 9 Mar 1962), https://niyamasabha.nic.in/files/1962-Budjectspeech-Eng-budget-1962-63-E.pdf : states per capita fish consumption in Kerala is "very much more than elsewhere in India" and that tapioca and other tubers are consumed in large quantities. Grade C (political statement, no number retrieved).
- No 1950s-60s survey with diet by community in Kerala was found. For the model the community shifter will rest on the Alleppey sample plus modern NSS (grade C).

## 7. Gaps and what to do next

1. State-level NSS tables (rounds 1-18) by MPCE class: NOT FOUND. Candidate: DLI scans of NSS reports Nos. 1-150 (e.g. NSS No. 169, id `in.ernet.dli.2015.40445`; 4th-round tables, id `tdl.37266-...`), Sarvekshana 1977 onward, Chatterjee and Bhattacharya 1974 (EPW) and Mahalanobis Committee 1964 report. Need manual access.
2. All-India share-by-class for the 1950s-60s: only LES b parameters (above). Computing budget shares from b is not possible without the C (subsistence) parameters of groups II-III and the urban groups; those are in the same PDF (not read).
3. Disaggregation to the 25 groups: all sources give broad groups only (cereals, pulses, milk, oil, meat-fish-egg, sugar, spices, beverages, tobacco, fuel, clothing, durables). Rice vs other cereal, fish vs meat, toddy vs arrack vs foreign liquor, and tobacco types are only partly resolvable (Alleppey gives quantities; alcohol and tobacco are separate lines).
4. Price elasticities: no 1950s-70s Indian QUAIDS/AIDS estimates found. LES gives own-price elasticities derivable from b but I did not compute them; treat as grade C judgement.
5. Education, medical, entertainment, rent, conveyance shares in the 1950s general population: Alleppey and Alwaye workers only.
6. Kerala census 1971 household assets, Kerala radio licences by state, bicycle counts: not retrieved.
7. Household saving as share of disposable income: not found. The CSO series is as % of GDP only; the D31 note says A-HH-S1 gross saving was 6.2% of GDP in 1957-58 (collab/reports/1957-run-review.md line 30). The 1999-00 series gives 6.8% for FY 1957-58 and 6.2% for FY 1958-59; the 2000-01 vintage gives different values. This is not necessarily a contradiction (different vintage, fiscal vs calendar, Indian vs Kerala), but the target should state its series.
8. Labour Bureau general report and other Kerala-adjacent centres (Coonoor, Ammathi, Coimbatore, Madurai were scanned as series members but not read) were not used.

## 8. Contradictions with project claims
None found so far. One flag: the project's 6.2% of GDP household saving for 1957-58 is close to, but not equal to, the Economic Survey 1999-00 series value for FY 1957-58 (6.8%) and equals the FY 1958-59 value; check the vintage and year type used in A-HH-S1.
