# Taluk populations 1951 and 1961 (mapped to the 76 Census-2011 taluks), plus local bodies 1950s-60s

Companion file: `census-taluks-1951-1961.csv` (76 rows, one per taluk_id in the model's taluks.csv).
Compiled 2026-11-15. Territory: Kerala + old South Canara (Dakshina Kannada + Udupi) + 5 Tamil taluks of old Travancore (Shenkottai, and the four Kanyakumari taluks) that the model's list contains.

## 1. Sources (all Census of India digital library, censusindia.gov.in/nada; PDFs read as extracted text, tables A-I / A-II "Variation in population")

| id | Source | URL |
|---|---|---|
| S1 | District Census Handbook 9 Trivandrum, Census 1961 (1966) - Table A-II | https://censusindia.gov.in/nada/index.php/catalog/28682 |
| S2 | DCH 8 Quilon, Census 1961 (1967) - Table A-II | https://censusindia.gov.in/nada/index.php/catalog/28688 |
| S3 | DCH 7 Alleppey, Census 1961 - Table A-II + appendix | https://censusindia.gov.in/nada/index.php/catalog/28695 |
| S4 | DCH 6 Kottayam, Census 1961 (1966) - Table A-II + appendix | https://censusindia.gov.in/nada/index.php/catalog/28699 |
| S5 | DCH 5 Ernakulam, Census 1961 - Table A-II + appendix | https://censusindia.gov.in/nada/index.php/catalog/28711 |
| S6 | DCH 4 Trichur, Census 1961 - Table A-II + appendix | https://censusindia.gov.in/nada/index.php/catalog/28735 |
| S7 | DCH 3 Palghat, Census 1961 (1965) - Table A-II + appendix | https://censusindia.gov.in/nada/index.php/catalog/28759 |
| S8 | DCH 2 Kozhikode, Census 1961 - Table A-II | https://censusindia.gov.in/nada/index.php/catalog/28483 |
| S9 | DCH 1 Cannanore, Census 1961 (1965) - Table A-II + appendix | https://censusindia.gov.in/nada/index.php/catalog/28525 |
| S10 | Mysore State DCH, South Kanara, Census 1961 - Table A-II (taluks, 1901-1961) | https://censusindia.gov.in/nada/index.php/catalog/31358 |
| S11 | DCH Kanyakumari, Census 1961 (Madras vol. IX) - Table A-II, A-I | https://censusindia.gov.in/nada/index.php/catalog/29358 |
| S12 | Madras DCH Tirunelveli, Census 1961 (Shencottah taluk) | https://censusindia.gov.in/nada/index.php/catalog/31247 |
| S13 | Project file `research/gemini/R-D1-population-1931-71.md` (Census Table A-2 district series and state totals; Gemini intake, not re-verified) - used only for the 1971 district growth factors and as a check | repo; underlying: https://censusindia.gov.in/nada/index.php/catalog/43365 |

How the 1951 figures work: each 1961 handbook's Table A-II gives 1921-1961 population "adjusted according to the present (1961) jurisdiction" of every taluk. So the 1951 column is the 1951 census re-cut on 1961 taluk boundaries (the handbooks estimate transferred portions by area share), not the raw 1951 taluk figure. Where a block of OCR digits was garbled I resolved it with the handbook's own district totals and appendix tables (every district's taluk sum matches its printed total exactly, below).

## 2. Raw 1961-jurisdiction taluk figures (1951 adjusted / 1961), persons

- Trivandrum district (total 1,327,812 / 1,744,531): Chirayinkil 295,182/370,262; Nedumangad 251,046/344,725; Neyyattinkara 349,125/457,132; Trivandrum 432,459/572,412.
- Quilon (1,473,995 / 1,941,228): Pathanamthitta 251,779/333,310; Kunnathur 185,072/238,043; Karunagapally 212,041/265,187; Quilon 397,760/525,590; Kottarakara 250,202/331,361; Pathanapuram 177,141/247,737.
- Alleppey (1,521,303 / 1,811,252): Shertalai 254,774/311,527; Ambalapuzha 220,954/270,037; Kuttanad 135,887/169,219; Thiruvalla 273,030/305,625; Chengannur 177,579/198,846; Karthigapally 233,521/284,397; Mavelikkara 225,558/271,601.
- Kottayam, incl. the high range (1,327,668 / 1,732,880): Devikulam 83,002/123,153; Udumbanchola 20,056/155,584; Meenachil 279,087/309,830; Vaikom 182,837/215,420; Kottayam 353,590/422,039; Changanacherry 206,707/224,431; Kanjirappally 115,957/148,786; Peermade 86,432/133,635.
- Ernakulam, incl. Thodupuzha (1,530,143 / 1,859,913): Parur 186,467/221,183; Alwaye 174,458/226,545; Kunnathunad 182,908/229,282; Kanayannur 312,710/379,951; Cochin 260,869/313,977; Muvattupuzha 252,869/301,623; Thodupuzha 159,862/187,352.
- Trichur (1,362,665 / 1,639,862): Talappilly 276,262/319,588; Trichur 375,741/461,915; Chowghat 260,996/301,109; Cranganore 74,556/90,293; Mukundapuram 375,110/466,957.
- Palghat (1,565,167 / 1,776,566; includes Perintalmanna, Ponnani, Ottapalam, Palghat, Alathur, Chittur): 281,952/339,108; 261,971/302,910; 291,505/324,563; 273,489/296,217; 213,942/241,496; 242,308/272,272.
- Kozhikode (2,065,284 / 2,617,189): Badagara 262,208/319,913; Quilandy 291,883/366,343; Kozhikode 516,372/660,372; Tirur 480,550/561,212; Ernad 404,571/524,294; South Wynad 109,700/185,055.
- Cannanore (1,375,081 / 1,780,294): Kasaragod 224,015/271,015; Hosdrug 187,016/241,131; Taliparamba 211,061/310,723; Cannanore 323,829/391,636; Tellicherry 369,580/475,589; North Wynad 59,580/90,200.
- South Kanara (Mysore State, excludes Kasaragod; 1,330,917 / 1,563,837): Belthangady 79,098/106,452; Buntwal 153,159/179,163; Coondapur 175,170/195,136; Karkal 158,259/182,471; Mangalore 335,098/392,936; Puttur 134,521/181,592 (Sulya was inside Puttur); Udipi 295,612/326,087.
- Kanyakumari (Madras; 826,380 / 996,915): 1961 Vilavancode 317,551; Kalkulam 340,467; Agastheeswaram 276,605 (rural 170,398 + Nagercoil); Thovala 62,292. (Table A-I; Agastheeswaram total derived as district minus the other three, consistent with rural 170,398 + urban 106,207.) 1951 taluk split not found; district's 1951 adjusted total 826,380 allocated by 1961 shares (method `reported_1961_district_alloc_1951`).

## 3. Checks

State totals (Kerala 1961 territory = the 69 non-Canara, non-Tamil taluks in the CSV): taluk sum 1951 = 13,549,117 (known 13,549,118, diff -1); 1961 = 16,903,713 (known 16,903,715, diff -2). Both within rounding of the handbook splits. All nine Kerala district handbook totals above are reproduced exactly by their taluk sums.
South Kanara 1951 = 1,330,917, 1961 = 1,563,837 (exact to Mysore handbook; Kasaragod/Hosdurg are inside the Kerala sum). Kanyakumari 1961 = 996,915 (exact). Kasaragod district (Kasaragod+Hosdurg) = 411,031 / 512,146, matching the Table A-2 figure quoted in S13.

Totals by 2011 district in the CSV (1951 / 1961): Kasaragod 411,031/512,146; Kannur 904,470/1,177,948; Wayanad 169,280/275,255; Kozhikode 1,070,463/1,346,628; Malappuram 1,067,321/1,302,850; Palakkad 1,382,967/1,559,222; Thrissur 1,362,665/1,639,862; Ernakulam 1,370,281/1,672,561; Idukki 349,352/599,724; Kottayam 1,138,178/1,320,506; Alappuzha 1,180,587/1,439,999; Pathanamthitta 666,539/808,013; Kollam 1,148,171/1,504,468; Thiruvananthapuram 1,327,812/1,744,531; Udupi 629,041/703,694; Dakshina Kannada 701,876/860,143; Tenkasi (Shenkottai) 100,000/112,000 est.; Kanyakumari 826,380/996,915.
Disagreement with S13: the Gemini-quoted "Table A-2 by modern district" series differs for several districts (e.g. Kannur 1951 1,004,167 vs 904,470 here; Kozhikode 1,265,610 vs 1,070,463; Palakkad 1,172,451 vs 1,382,967), and its Thiruvananthapuram 1951 = 1,327,668 equals the Kottayam handbook's figure, not Trivandrum's (1,327,812). Wayanad, Kasaragod and Thrissur agree exactly. I trust the handbook-derived sums (they add to the state total); the S13 district table should not be used without re-checking, and I did not chase the cause (likely different allocation of 1961 taluks to modern districts, or Gemini transcription errors).

## 4. Split rules (23 taluks `split_from_parent`; the parent is named in `parent_1951`)

Shares are 2011 taluk population within the pool; the same shares are applied to 1951 and 1961.
- Pathanamthitta pool: 1961 Pathanamthitta + Kunnathur + Thiruvalla + Chengannur -> 2011 Kunnathur, Adoor, Ranni, Kozhenchery, Mallappally, Thiruvalla, Chengannur (Adoor, Ranni, Kozhenchery, Mallappally were created 1982-83 from several parents; pooling avoids guessing which). Note this overrides "direct" reading for Kunnathur, Thiruvalla and Chengannur.
- Muvattupuzha 1961 -> Muvattupuzha, Kothamangalam (336,224 : 238,403).
- Cranganore + Mukundapuram 1961 -> Kodungallur, Mukundapuram.
- Ottapalam + Ponnani (Palghat district) 1961 -> Ottappalam 2011 (Pattambi, Cherpulassery and Shornur are in 2011 Ottappalam). Method marked split_from_parent (two parents merged).
- Malappuram pool: 1961 Ernad + Tirur (Kozhikode district) + Perintalmanna (Palghat district) -> 2011 Ernad, Nilambur, Perinthalmanna, Tirur, Tirurangadi, Ponnani and Mannarkad (Mannarkad belongs to Palakkad district but sat inside old Perintalmanna/Walluvanad).
- South Wynad 1961 -> Sulthanbathery, Vythiri. North Wynad -> Mananthavady (direct).
- Puttur 1961 -> Puttur, Sulya.
- Direct maps (`reported`): everything else, including Devikulam, Udumbanchola, Thodupuzha, Peerumade directly from the 1961 Idukki-area taluks (Thodupuzha was then in Ernakulam district, Devikulam/Udumbanchola/Peermade in Kottayam district). Where a 2011 taluk was later enlarged or shrunk by boundary changes (e.g. Kunnathunad, Chengannur) the direct map carries the 1961 area, so 1961 shares understate or overstate by whatever moved.
- Shenkottai: estimate (see weak points). Kanyakumari taluks: 1961 reported, 1951 allocated.
- pop1971 for every row is an ESTIMATE = pop1961 x (2011-district 1971/1961 growth from S13's Table A-2 series; 1.20 for the Canara districts and Kanyakumari; 1.15 for Shenkottai). Kerala-territory sum 21,213,985 vs actual 21,347,375 (0.6% low). Do not treat as taluk data.

## 5. Weak points

1. Shenkottai: 1961 total not located; 112,000 is rural 90,156 (reported, Tirunelveli DCH) plus about 22,000 assumed for Shencottah municipality; 1951 100,000 is a rough back-projection. Tirunelveli handbook says only part of the old Shencottah taluk (67.8 sq mi, 59,036 people in 1951) was added to Tirunelveli; the 2011 Shenkottai taluk is not the same area. Treat as 2 sig. figs at best.
2. Pooled rows (Pathanamthitta pool, Malappuram pool, Wayanad, Kothamangalam, Sulya, Kodungallur/Mukundapuram) rely on 2011 shares; individual taluk figures can be off 10-30%, pool totals are solid.
3. 1951 values are the handbooks' area-share re-cuts; Peermade/Udumbanchola/Kanjirappally 1951 are heavily adjusted (Udumbanchola 20,056 in 1951 reflects a taluk created in 1956 from Devikulam; the High Range growth 1951-61 of 70+ percent is real settlement but partly artefact).
4. Kanyakumari 1951 by taluk is an allocation; Nagercoil's growth means Agastheeswaram's 1951 share may be slightly high or low.
5. OCR digit garbling: all figures were cross-checked against district sums, but a single-digit error that preserves a sum is possible only where the pool was not summed; unlikely.
6. Not collected (not cheap): urban share by taluk 1961 and SC share by district 1961. The same handbooks contain them (urban/rural by taluk statement, "Statement 64"-type tables; SC counts in the General Population tables) if wanted; 1971 real taluk figures were not fetched.

## 6. Part B: local bodies, 1950s-60s (short)

Sources: the district handbooks above (L1 = the "Local Self-Government" paragraph in each, 4-5 lines on number of panchayats and municipal towns), plus L2 https://www.wikipedia.org (Kozhikode/Kochi corporation pages as pointers only), L3 https://dop.lsgkerala.gov.in/en/article/1 (could not be fetched, certificate error).

Laws and dates
- Travancore-Cochin Panchayat Act II of 1950 (Travancore-Cochin; replaced the Village Panchayat Regulation VII of 1100 M.E.). First elections under it, new panchayats came into existence 15 August 1953 (Quilon, Alleppey, Kottayam, Ernakulam, Trichur, Trivandrum handbooks; Kerala's own panchayat-department histories agree on 1953).
- Madras Village Panchayats Act 1950 (in force 1 April 1951; replaced the 1920 Madras Local Boards Act regime and the April 1948 lapse of the 1916 Act): governed Malabar panchayats until the Kerala Panchayats Act 1960, "progressive enforcement with effect from 20 June 1960" (Kozhikode handbook, para 127). Same Madras Act applied in South Canara until Mysore State took over: Mysore Village Panchayats and Local Boards Act 1959, term 4 years (Mysore, South Kanara handbook).
- Kerala Panchayats Act 1960 (Act 32 of 1960; replaced by the Kerala Panchayat Raj Act 1994, Act 13 of 1994). First elections under it 1963.
- Kerala Municipalities Act 1960, in force 1 September 1961 (Cannanore handbook); Kerala Municipal Corporations Act 1961.
- Panchayat Delimitation Committee: one-man committee appointed 22 June 1959, reported March 1960 (all Travancore-Cochin district handbooks).
- Kozhikode: municipality 1866 (Madras Act 10 of 1865); Corporation 1962. Cochin Corporation 1967 (Ernakulam, Mattancherry, Fort Cochin merged; council resolution of 9 July 1960 requested it). Trivandrum: corporation (status already held in 1961 per the Trivandrum handbook; the 1940 date is as given in the task, not re-sourced here).
- Term length and ward size under the 1960 Act: not found (unsure; the Mysore Act's 4-year term is the only term I verified).

Counts at 1 March 1961 (district handbooks; panchayat count / municipal towns)
Trivandrum 70 / 2 + Trivandrum corporation (Attingal, Neyyattinkara); Quilon 87 / 1 (Quilon); Alleppey 93 / 5 (Alleppey, Kayamkulam, Mavelikkara, Shertalai, Thiruvalla); Kottayam 76 / 4 (Changanacherry, Kottayam, Palai, Vaikom); Ernakulam not found / 7 (Alwaye, Fort Cochin, Mattancherry, Ernakulam, Perumbavoor, Muvattupuzha, Parur); Trichur 78 / 3 (Irinjalakuda, Kunnamkulam, Trichur); Palghat 112 / 2 (Chittur-Thathamangalam, Palghat); Kozhikode about 85 / 2 (Badagara, Calicut); Cannanore 197 / 2. Eight districts sum to 798 panchayats; the commonly quoted 892 for the state (at formation, 1956; one web source) would imply about 94 in Ernakulam, plausible but unverified. Municipal towns in Kerala districts, 1961: 2+1+5+4+7+3+2+2+2 = 28, plus the Trivandrum corporation (Calicut, one of the 28, became a corporation in 1962).
South Kanara 1961 (Mysore handbook): 392 panchayats (17 town + 375 village) with 5,590 seats in all (about 14 per panchayat; 875 seats reserved for women, 571 for SC/ST), constituted in 1960 (except Coondapur, Karkal, Puttur), 4-year term. Two municipalities: Mangalore (constituted 1856, Grade I, 1961 population about 142,231, 36 members after the 1 December 1962 reconstitution) and Udipi (1935, Grade III, 1961 pop 24,592, 20 members), both under the Madras District Municipalities Act 1920.
Kasaragod/Hosdurg (then in Cannanore district) are inside the Cannanore figures above; Kasaragod municipality was formed 1966 (per Wikipedia table).
Population per panchayat 1961 (derived): about 16.9 million people, roughly 85% rural, over about 890 panchayats gives roughly 16,000 persons per panchayat (rough, uses the unverified 892).

Gaps: Ernakulam's panchayat count, Kerala-wide 1963 panchayat count, 1953 counts by district, member-per-panchayat rules under the 1950 and 1960 Acts, 1953/1963 turnout and exact election dates.

## Correction used by the model (Claude, 2026-11-15)

The CSV above put the whole 1961-jurisdiction Ponnani taluk (261,971 / 302,910) into 2011 Ottappalam, so 2011 Ponnani and the
other Malappuram taluks were filled from a pool that did not contain it: Ottappalam's 1961-2011 growth came out 1.48 against
1.85 for the rest of Palakkad district (Palakkad, Alathur, Chittur), and the Malappuram taluks 3.16. The model's copy
(`sim/data/manual/taluk_pop_1951_1971.csv`, method `split_corrected`) gives Ottappalam the 1961 Ottapalam taluk plus 59.3% of
1961 Ponnani, the share that makes its 1961-2011 growth equal the rest of the district's (1.846); the remaining 40.7% goes to
the Malappuram pool in proportion. 1951 uses the same share; 1971 is rescaled by the 1961 change. Totals are unchanged.
Weak (assumption A-DM2-11).
