# Towns, Urbanisation, and Urban Economies in Kerala (1951–2011)

Compiled 2026-10-24 by Antigravity for Task T-0046 (Phase R-U1 part 1; sim/design/D9-urban.md §7, D8).
Primary sources: Census of India 1951 District Census Handbooks (Trivandrum, Quilon, Kottayam, Trichur, Malabar, South Kanara); Census of India 1961–2011 Primary Census Abstracts and Town Directories; National Sample Survey (NSS) rounds; Kerala Municipal Finance reports / Economic Reviews; academic literature on urban agglomeration elasticities.

Tags:
* `[S]` Checked against opened primary document / table row in this run; exact quote containing the number recorded.
* `[W]` Widely cited secondary literature / context.
* `[C]` Conflicting estimates or variant definitions documented and reconciled.
* `[?]` Searched in primary records but not found or not published.

---

## 1. Census 1951: Towns and Urban Population in Travancore-Cochin, Malabar, and South Kanara

### 1.1 District Urban Summary (1951 Baseline) [S]
Sources: Census of India 1951:
* Travancore-Cochin: *District Census Handbook: Trivandrum* (1952), Table A-I "Area, Houses and Population" (pp. 4-5); *District Census Handbook: Trichur* (1952), Table A-I (pp. 4-5).
  URLs:
  * Trivandrum / TC State: `https://censusindia.gov.in/nada/index.php/catalog/29924/download/33105/20623_1951_TRI.pdf`
  * Quilon: `https://censusindia.gov.in/nada/index.php/catalog/29926/download/33107/20626_1951_QUI.pdf`
  * Kottayam: `https://censusindia.gov.in/nada/index.php/catalog/29927/download/33108/23587_1951_KOT.pdf`
  * Trichur: `https://censusindia.gov.in/nada/index.php/catalog/29925/download/33106/23588_1951_TRI.pdf`
* Madras State (Malabar District): *1951 Census Handbook: Malabar District* (1953), Table A-I (p. 23) and Table A-IV (pp. 28-29).
  URL: `https://censusindia.gov.in/nada/index.php/catalog/28430/download/31612/20493_1951_MAL.pdf`
* Madras State (South Kanara District): *District Handbook: South Kanara District* (1953), Table A-I (p. 21) and Table A-IV (pp. 25-26).
  URL: `https://censusindia.gov.in/nada/index.php/catalog/30068/download/33249/7746_1951.pdf`

| District / State | Total Population | Rural Population | Urban Population | Urban Share (%) | Number of Towns | Area Total (sq mi) | Area Urban (sq mi) |
|---|---|---|---|---|---|---|---|
| **Travancore-Cochin State** | 9,280,425 | 7,792,133 | 1,488,292 | 16.037% | 98 | 9,143.9 | 298.2 |
| Trivandrum District | 2,154,192 | 1,630,942 | 523,250 | 24.290% | 38 | 1,491.8 | 97.0 |
| Quilon District | 3,026,822 | 2,619,252 | 407,570 | 13.465% | 24 | 2,729.6 | 99.1 |
| Kottayam District | 1,783,771 | 1,592,017 | 191,754 | 10.750% | 18 | 2,954.1 | 56.8 |
| Trichur District | 2,315,540 | 1,949,922 | 365,718 | 15.794% | 18 (21 incl. suppl.) | 1,968.4 | 45.3 |
| **Malabar District (Madras)** | 4,758,342 | 4,250,367 | 507,975 | 10.675% | 14 | 5,844.0 | [?] (not split in A-I) |
| **South Kanara District (Madras)** | 1,748,991 | 1,506,806 | 242,185 | 13.847% | 9 | 4,044.0 | [?] (not split in A-I) |

> Quotes:
> * Travancore-Cochin: `"TOTAL 9,143'9 8,845'7 298'2 4,130 98 ... 9,280,425 7,792,133 1,488,292"` (Trivandrum DCHB, Table A-I, pp. 4-5)
> * Trivandrum District: `"Trivandrum Total 1,491'8 1,394'8 97'0 1,495 38 ... 2,154,192 1,630,942 523,250"` (Table A-I, pp. 4-5)
> * Quilon District: `"Quilon Total 2,729'6 2,636'5 99'1 1,288 24 ... 3,026,822 2,619,252 407,570"` (Table A-I, pp. 4-5)
> * Kottayam District: `"Kottayam Total 2,954-1 2,897'3 56'8 756 18 ... 1,783,771 1,592,017 191,754"` (Table A-I, pp. 4-5)
> * Trichur District: `"Trichur District 2,315,540 1,949,922 365,718"` (Trichur DCHB, Table A-I, pp. 4-5)
> * Malabar District: `"District Total ... 1,495 14 756,986 ... 4,758,342 4,250,367 507,975"` (Malabar DCHB, Table A-I, p. 23)
> * South Kanara District: `"District Total 4,044 (4,007) ... 633 9 274,675 ... 1,748,991 1,506,806 242,185"` (South Kanara DCHB, Table A-I, p. 21)

### 1.2 Full Catalogue of 1951 Towns [S]
All 124 towns across the three territories are tabulated in `sim/data/manual/towns_1951.csv` with their exact name, 1951 district, state, administrative status, 1951 population, source URL, and exact quote from the census handbook.
* **Travancore-Cochin (98 tabulated + 3 supplementary towns)**:
  * **Trivandrum District (38 towns)**: Trivandrum (Corporation, 186,931), Nagercoil (M, 79,284), Colachel (M, 13,606), Padmanabhapuram (M, 13,397), Kuzhithura (M, 10,860), Neyyattinkara (M, 16,376), Attingal (M, 18,668), plus 31 non-municipal conservancy towns (Kannyakumari 5,218; Suchindram 4,535; Aramboly 7,638; Azhakiapandipuram 2,950; Bhoothappandy 6,469; Thazhakudi 3,830; Kadiapattanam 9,537; Iraniel 9,113; Thiruvithamkode 7,450; Tiruvattar 1,931; Kulasekharam 4,894; Karingal 3,107; Thengappattanam 8,408; Thuthur 7,734; Kollamkode 7,015; Arumana 9,141; Parassala 3,000; Balaramapuram 6,250; Poovar 4,964; Vizhinjam 9,441; Nemom 4,412; Ooruttumbalam 3,046; Thirumala 4,390; Poonthura 5,662; Kattakkada 2,601; Nedumangad 3,098; Vamanapuram 7,327; Chirayinkil 11,517; Kadakkavur 7,957; Kilimanur 5,827; Varkala 5,666).
  * **Quilon District (24 towns)**: Alleppey (M, 116,278), Quilon (M, 66,126), Thiruvalla (M, 20,709), Shenkotta (M, 17,332), Mavelikkara (M, 17,274), Kayamkulam (M, 13,177); and 18 non-municipal towns (Punalur 18,995; Chengannur 14,561; Adur 13,745; Ampalapuzha 13,416; Harippad 11,843; Pathanapuram 11,050; Samburvadakara 8,564; Kottarakkara 8,436; Pandalam 7,674; Karunagapally 7,419; Sherthalla 7,116; Oachira 6,392; Achamputhur 6,092; Pathanamthitta 5,846; Kozhencherry 5,426; Puliyara 3,906; Ayikkudi 3,348; Elathur 2,845).
  * **Kottayam District (18 towns)**: Kottayam (M, 44,204), Changanachery (M, 36,289), Vaikom (M, 15,646), Palai (M, 13,421); and 14 non-municipal towns (Mundakkayam 10,762; Muvattupuzha 10,159; Ettumanur 8,994; Kanjirappalli 8,362; Kothamangalam 7,651; Thalayolapparampu 6,496; Piravam 5,242; Thodupuzha 5,141; Erattupettah 4,771; Kuthattukulam 4,687; Ponkunnam 4,402; Munnar 2,938; Azhutha 1,775; Vandiperiyar 808).
  * **Trichur District (18 tabulated + 3 supplementary towns)**: Mattancheri (M, 73,904), Trichur (M, 69,515), Ernakulam (M, 62,283), Chittur-Thathamangalam (M, 23,746), Irinjalakkuda (M, 19,804), Parur (M, 18,241), Alwaye (M, 16,354), Kunnamkulam (M, 15,359); and 10 non-municipal towns (Eriyad 11,892; Chalakkudi 10,847; Perumpavur 8,022; Azhikkode 7,119; Nemmara 6,135; Ollur 5,827; Kalady 5,663; Eruthempadi 4,909; Nalleppalli 3,337; Kozhinjampara 2,761); plus 3 non-tabulated towns listed in Table A-V Supplement (Cranganur 12,862; Thrippunithura 11,066; Njarackal 8,764).
* **Malabar District (Madras) (14 towns)**: Kozhikode (M / City, 158,724), Palghat (M / City, 69,504), Cannanore (MC, 42,431), Tellicherry (M, 40,040), Fort Cochin (M, 29,881), Panthalayini (P, 29,001), Ponnani (P, 23,606), Ottapalam (P, 22,695), Badagara (P, 20,964), Feroke (P, 19,463), Tanur (P, 17,888), Tirukandayur (P, 11,830), Shoranur (P, 11,596), Manjeri (P, 10,357).
* **South Kanara District (Madras) (9 towns)**: Mangalore (M / City, 117,083), Kasaragod (P, 22,708), Udipi (M, 20,451), Hosdrug / Kanhangad (P, 19,305), Coondapur (P, 16,147), Karkal (P, 13,818), Bantval (P, 11,678), Puttur (P, 11,197), Mulki (P, 9,798).

---
