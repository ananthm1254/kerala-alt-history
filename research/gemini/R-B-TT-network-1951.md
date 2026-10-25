# Gemini research R-B-TT: transport network, Travancore-Cochin, Malabar and South Canara, c. 1951 (condensed intake)

## About this intake
- **Produced by** Gemini 3.8 Flash in Task mode, 2026-10-25, from Claude's prompt in `research/gemini/PROMPTS-phaseB.md`.
- **Source doc:** the Google Doc "kerala-research R-B-TT transport network 1951"
  (https://docs.google.com/document/d/1gBrxcb_8U52VrP30hOH1nLU2kN9GJi5qIXnU_X8c11A/edit?usp=drivesdk&ouid=104669967478264825616).
  The extract has 276 lines (`wc -l`; the brief said 273). Claude read all of it, but long table cells were cut in the reading views, so quotes were not all read in full.
- **Use for:** T-0061 (travel time and prices).
- **Tags:**
  - **[S]**: Claude opened the source on 2026-10-25 and found the figure.
  - **[W]**: unverified intake.
  - **[!]**: the quote is not in the cited source, or the figure conflicts with another source or its own arithmetic.
- **Source URLs** (the tables give titles and pages; the URLs are here):
  - Census of India 1951, Vol. XIII Part I-A (Travancore-Cochin): https://censusindia.gov.in/nada/index.php/catalog/32541/download/35722/45936.pdf
  - Census 1961 DCHBs (censusindia.gov.in, catalog/download paths): Trivandrum 28682/31864/22065_1961_TRI.pdf; Quilon 28688/31870/22613_1961_SQI.pdf; Alleppey 28695/31877/22618_1961_ALL.pdf; Kottayam 28699/31881/22608_1961_KOT.pdf; Trichur 28735/31917/22063_1961_TRI.pdf; Palghat 28731/31913/51592_1961_PAL.pdf; Kozhikode 28725/31907/22059_1961_KOZ.pdf; Cannanore 28706/31888/22055_1961_CAN.pdf; Kanyakumari 29358/32539/22108_1961_KAN.pdf (all under https://censusindia.gov.in/nada/index.php/catalog/)
  - Prakash, *Economic History of Kerala* Part I (Malabar): https://keralaeconomy.com/admin/pdfs/ECONOMIC.pdf
  - Admin Report 1948–49 (pub. 1950): https://ia601500.us.archive.org/12/items/in.ernet.dli.2015.51613/2015.51613.Report-On-The-Administration-Of-Travancore-Cochin-1950_text.pdf
  - Karnataka State Gazetteer, South Kanara (1973): https://archive.org/stream/dli.csl.3277/3277_djvu.txt
  - Wikipedia (en): Kollam–Sengottai Chord Line; Thiruvananthapuram–Shoranur canal; Kollam–Thiruvananthapuram trunk line; Shoranur–Cochin Harbour section; Shoranur–Mangalore section; Timeline of Southern Railway zone; National Waterway 3; Kerala State Road Transport Corporation; State Highway 1 (Kerala); Varkala Tunnel; Cochin Port; Waterways transport in Kerala; Mangaluru (each at https://en.wikipedia.org/wiki/ + title)
  - indiaofthepast.org (article path not given in the doc; host returned 502)

## Check, 2026-10-25
Downloads are in `SCRATCH\dl_rbtt\`, where SCRATCH is `C:\Users\anant\AppData\Local\Temp\claude\C--Users-anant-OneDrive-Documents-Claude-kerala-alt-history\2155c92b-9861-4e41-8c85-c42ae094acb2\scratchpad`. Five figures were checked.

1. **Total road length, Travancore-Cochin, 1951: 7,500 miles** (Census 1951 Vol. XIII Part I-A, p. 7). The censusindia.gov.in download failed with CRYPT_E_REVOKED (revoked certificate). Source host certificate invalid, not opened. No certificate bypass. The figure stays [W].
2. **Malabar total roads, 1951: 2,224 miles** (Prakash, *Economic History of Kerala* Part I, Table 3.4, p. 52; `ECONOMIC.pdf`, 68 pp.). The text ("about 2224 miles") and the Table 3.4 total match. The nine taluk rows and the district category totals match Table 1B. Source-internal arithmetic conflict found (see Conflicts 2).
3. **Quilon–Sengottai line: 94.1 km (58.5 mi), opened 26 Nov 1904, old gauge 1,000 mm** (Wikipedia, *Kollam–Sengottai Chord Line*, infobox). Length, opening date and old gauge match. The infobox now shows broad gauge (1,676 mm) after the 2010 closure and 2018 reopening, so only the old-gauge field supports 1951 metre gauge.
4. **Train times, Nos. 163 and 47** (1963/1979 Bradshaw; indiaofthepast.org). Not opened: the host returned HTTP 502, and the Wayback Machine returned 429. The times stay [W].
5. **Thiruvananthapuram–Shoranur (West Coast) canal: 420 km; reaches 79 / 205 / 85 / 54 km** (Wikipedia, *Thiruvananthapuram–Shoranur canal*, 2024). All four match. The page also says the Ponnani–Shoranur stretch is not navigable at present. Sum and gap: Conflicts 13.

**Not opened (all [W]):** censusindia.gov.in (1951 Census, 1961 DCHBs; certificate revoked); indiaofthepast.org (502); Admin Report 1950 (archive.org); Karnataka State Gazetteer 1973 (archive.org); Wikipedia pages for SH1, NW3, Varkala Tunnel, Cochin Port, Shoranur–Mangalore, Kollam–Trivandrum, KSRTC; the route tables on the Kollam–Sengottai page (checked for gauge and opening date only).

## Table 1A: state and district road totals
| Figure | Number | Unit | Year | Source, page/table | URL | Tag |
|---|---|---|---|---|---|---|
| Travancore-Cochin total road length | 7,500 | miles | 1951 | Census 1951 Vol. XIII Part I-A, Intro p. 7 (PDF p. 16) | censusindia.gov.in catalog 32541, 45936.pdf | [W] source host certificate invalid, not opened; see Conflicts 1 |
| Travancore-Cochin road density | 1.5 | miles per sq mi of cultivated area | 1951 | same | same | [W]; implies 5,000 sq mi cultivated (7,500 ÷ 1.5, derived) |
| Travancore-Cochin metalled / unmetalled by district | NOT FOUND | miles | 1951 | — | — | — |
| Malabar total roads (all classes) | 2,224 | miles (≈3,579 km, derived) | 1951 | Prakash, *Economic History of Kerala* Pt I, Ch. 3, p. 52, Table 3.4 | keralaeconomy.com/admin/pdfs/ECONOMIC.pdf | [S] |
| Malabar metalled roads | 1,737 | miles | 1911–12 | Prakash Ch. 3, p. 51, Table 3.3 (cites Innes 1915; citation not checked) | same | [S] |
| Malabar unmetalled roads | 65 | miles | 1911–12 | same | same | [S] |
| Malabar metalled / unmetalled | 1,802 total; series 1891–92 1,588 / 46; 1901–02 1,695 / 52; 1906–07 1,714 / 63 | miles | 1891–1907 | Prakash Table 3.3 (extra series, in source, not in doc) | same | [S] |
| Malabar metalled / unmetalled 1951 | NOT FOUND | miles | 1951 | — | — | — |
| South Canara metalled / unmetalled | NOT FOUND | miles | 1951 | — | — | — |

## Table 1B: Malabar taluk roads, 1951 census (condensed to one row per taluk)
Source for every row: Prakash Table 3.4, p. 52 (PDF p. 52), citing the 1951 Census handbook, Malabar p. 4. Miles. Tag for all rows: [S] (the doc's rows match the source table). "–" = none listed.

| Taluk | NH | PH | MDR | ODR | VR | PWD | Municipal | Total |
|---|---|---|---|---|---|---|---|---|
| Chirakkal | – | 38 | 68 | 49 | 31 | – | 24 | 210 |
| Kottayam | – | 42 | 46 | 40 | 11 | – | 19 | 158 |
| Wynad | – | 26 | 140 | 25 | 23 | – | – | 214 |
| Kurumbranad | – | 30 | 56 | 39 | 11 | – | – | 136 |
| Kozhikode | – | 50 | 28 | 40 | 50 | – | 70 | 238 |
| Ernad | – | 67 | 142 | 30 | 67 | – | – | 306 |
| Walluvanad | – | 64 | 142 | 32 | 17 | – | – | 256 (printed; rows sum to 255) |
| Ponnani | – | – | 90 | 44 | 83 | – | – | 217 |
| Palghat | 42 | 13 | 98 | 90 | 155 | 8 | 67 | 473 |
| Fort Cochin | – | – | – | – | – | – | 16 | 16 |
| **Malabar total (printed)** | 42 | 330 | 811 | 389 | 448 | 8 | 196 | **2,224** |
| Sum of rows (derived) | 42 | 330 | 810 | 389 | 448 | 8 | 196 | 2,223 |

## Table 1C: roads by surface, 1961 handbooks (1961 boundaries; NOT 1951)
All rows [W] (not opened). Km unless stated. Arithmetic checked: every district's surface split and taluk split sums to its total.

| District (1961 boundary) | Total | Concrete | Bituminous | Water-bound macadam (metalled) | Unmetalled earthen | N.A. | Source | Tag |
|---|---|---|---|---|---|---|---|---|
| Trivandrum (excl. Kanyakumari) | 2,645.77 | 36.81 | 383.41 | 1,071.64 | 721.38 | 432.53 | DCHB Trivandrum, Stmt 24–25, pp. 33–34 | [W] |
| Quilon | 3,358.16 | 1.81 | 416.82 | 955.98 | 1,936.77 | 46.78 | DCHB Quilon, Stmt 25–26, pp. 35–36 | [W] |
| Alleppey | 2,371.69 | 16.09 | 257.51 | 528.67 | 1,363.10 | 206.32 | DCHB Alleppey, Stmt 23–24, pp. 34–35 | [W] |
| Kottayam | 3,435.04 | 22.73 | 443.25 | 833.52 | 1,908.05 | 227.49 | DCHB Kottayam, Stmt 22–23, p. 33 | [W] |
| Trichur | 2,088.34 | 18.40 | 381.33 | 673.07 | 763.62 | 251.92 | DCHB Trichur, Stmt 25–26, p. 38 | [W] |
| Palghat | 2,718.67 | 10.75 | 539.77 | 1,148.94 | 734.43 | 284.78 | DCHB Palghat, Stmt 27–28, p. 31 | [W] |
| Kozhikode | 2,526.64 | 6.03 | 643.84 | 943.77 | 810.03 | 122.97 | DCHB Kozhikode, Stmt 34–35, pp. 30–31 | [W] |
| Cannanore (incl. Kasaragod 309.99 + Hosdrug 209.21, ex-South Canara) | 2,424.98 | 6.79 | 561.71 | 592.34 | 1,203.00 | 61.14 | DCHB Cannanore, Stmt 37–38, p. 33 | [W] |
| Kanyakumari (ex-Trivandrum southern taluks; Madras), in miles | 827 mi 0 f (≈1,331 km, derived) | 35 mi 6 f | 278 mi 1 f | 448 mi 1 f | 65 mi 0 f | – | DCHB Kanyakumari, Table 4, p. 9 | [W] |

Trivandrum taluks (km): Chirayinkil 562.39; Nedumangad 719.78; Neyyattinkara 594.36; Trivandrum 769.24 (sum 2,645.77). Quilon taluks: Karunagapally 358.26; Kottarakara 685.93; Kunnathur 504.73; Pathanamthitta 662.54; Pathanapuram 519.42; Quilon 627.28 (sum 3,358.16). Alleppey, Kottayam and Trichur taluk splits also sum to their totals. [W]

## Table 1D: main routes and historic road lengths
| Route | Figure | Year | Source | Tag |
|---|---|---|---|---|
| Main Central Road, Trivandrum to Angamaly (old frontier) | 156 miles | 1877–78 (route); 1961 text | DCHB Trivandrum, p. 33 | [W] |
| Same road, Kesavadasapuram to Angamaly (SH1, modern) | 240.6 km (149.5 mi) | 2024 | Wikipedia SH1 (Kerala) | [W]; 2024 proxy, different start point |
| NH 47, Aramboly to Trivandrum via Nagercoil (in Kanyakumari) | 39 miles | 1961 | DCHB Kanyakumari, p. 9 | [W] |
| Trivandrum–Cape Comorin and Trivandrum–Colachel State Transport routes | 70 miles | 1938 / 1951 | DCHB Kanyakumari, pp. 9–10 | [W] |
| Quilon–Alleppey–Shertalai–Cochin coastal road | 92 miles | 1816 / 1961 | DCHB Alleppey, p. 33 | [W] |
| Trivandrum–Nedumangad–Thenmala (Shencottah) road | 45 miles | built 1868–75 | DCHB Trivandrum, p. 33 | [W] |
| Kottayam–Kumili ghat road | completed 1885 | — | DCHB Kottayam, p. 32 | [W] |
| Cochin–Munnar–Udumalpet road, Neriamangalam bridge | bridge 1935 | — | DCHB Kottayam, p. 32 | [W] |
| Devicolam–Kumili High Range road | 66 miles, opened 1951 | 1951 | DCHB Kottayam, p. 32 | [W] |
| Trichur–Coimbatore road (Palghat gap) | inaugurated 1844 | 1844 | DCHB Trichur, p. 37 | [W] |
| Madras–Calicut trunk road (Malabar section) | 94 miles | c. 1915 (text) | Prakash Ch. 3, p. 51 (text: "Madras – Calicut road (94 miles)") | [S] |
| Gudalur–Calicut ghat road | 40 miles | c. 1915 | Prakash p. 51 (text: "Gudalur – Calicut road (40Miles)") | [S] |
| Gudalur–Vayittin road | 19 miles | c. 1915 | Prakash p. 51 (text: "Vayittin road (19 miles)") | [S] |
| South Canara belt ghat roads (Sampaje to Kollur, 5 roads) | 5 roads | 1973 | Karnataka Gazetteer 1973, pp. 9–10 | [W] |

## Table 2A: railway lines and opening dates
| Line / section | Figure | Year | Source | Tag |
|---|---|---|---|---|
| Travancore-Cochin total railway | 171 miles (99 MG + 72 BG) | 1951 | Census 1951 Vol. XIII p. 7 | [W] not opened |
| Quilon–Sengottai (Shencottah) chord, MG | 94.1 km (58.5 mi); opened 26 Nov 1904; old gauge 1,000 mm | 1904 | Wikipedia Kollam–Sengottai Chord Line, infobox | [S] |
| Quilon–Punalur section | opened 1 June 1904 | 1904 | Wikipedia Timeline of Southern Railway zone | [W] |
| Sengottai–Punalur ghat, 5 tunnels | longest 2,800 ft | 1904 | DCHB Quilon, p. 36 | [W] |
| Quilon–Trivandrum (Kollam–Thiruvananthapuram), MG | 65 km (40 mi) | 1918 / 1931 | Wikipedia trunk line, infobox | [W] |
| Quilon–Chackai (Pettah) | opened 1 Jan 1918 | 1918 | DCHB Trivandrum, p. 34 | [W] |
| Chackai–Thampanoor (Trivandrum Central) | opened 4 Nov 1931 | 1931 | DCHB Trivandrum, p. 34 | [W] |
| Shoranur–Ernakulam, MG (first opened) | 62 mi (100 km); goods 2 Jun 1902, passengers 16 Jul 1902 | 1902 | Wikipedia Shoranur–Cochin Harbour section; DCHB Trichur p. 39 | [W]; Prakash confirms "June 1902" [S]; length conflict, Conflicts 7 |
| Shoranur–Ernakulam converted to BG | 107 km (66 mi); converted 24 Oct 1935 | 1935 | Wikipedia (infobox); Prakash p. 53: "converted into a broad gauge line in 1935" | [W] for date and length; [S] for year |
| Ernakulam Bridge Head–Cochin Pier | 4.07 miles; opened 1 Jul 1940 | 1940 | Wikipedia Timeline of Southern Railway zone | [W]; Prakash: extended "July 1940" [S] |
| Beypore–Tirur (Madras–Mangalore, Malabar) | 19 miles; opened 12 Mar 1861 | 1861 | Prakash p. 53, Table (text: "12th March, 1861") | [S] |
| Tirur–Kuttippuram | 9 miles; opened 1 May 1861 | 1861 | Prakash p. 53 | [S] |
| Kuttippuram–Pattambi | 12 miles; opened 23 Sep 1861 | 1861 | Prakash p. 53 (doc cell says 1862) | [S]; date [!] in doc, Conflicts 6 |
| Pattambi–Podanur (via Shoranur, Walayar) | 65 miles (105 km); opened 14 Apr 1862 | 1862 | Prakash p. 53; DCHB Palghat p. 31 (not opened) | [S] |
| Olavakkot–Palghat town (BG) | 3 miles; opened 2 Jan 1888 | 1888 | Prakash p. 53 | [S] |
| Kadalundi–Calicut (BG) | 10 miles; opened 2 Jan 1888 | 1888 | Prakash p. 53 | [S] |
| Calicut–Mangalore extension (BG) | "118 miles", completed 1907 (Kumbla–Mangalore 3 Jul 1907) | 1901–07 | Prakash p. 53 | [!] 118 mi is also the 1888 total of the six sections above; route table gives 221 km (137 mi), Conflicts 5 |
| Shoranur–Nilambur Road branch (BG) | 41.5 miles; built 1927; Rs 70 lakhs | 1927 | Prakash p. 53 (text: "41.5 miles in 1927") | [S] |
| Palghat–Pollachi (MG) | 33 miles total, 20 in Palghat taluk; opened 1932 | 1932 | Prakash p. 54 (text: "33 miles", "20 miles") | [S]; exact day 1 Apr [W] |

## Table 2B: station sequences and cumulative distances (route tables, Wikipedia)
All [W]: route tables not opened (the Kollam–Sengottai page's route table was not parsed). Km from origin. Modern route tables, not 1951 timetables.

| Line | Stations (km from origin) | Year | Source | Tag |
|---|---|---|---|---|
| Quilon–Trivandrum (0–65 km) | Kollam Jn 0; Eravipuram 5; Mayyanad 9; Paravur 14; Kappil 19; Edava 21; Varkala Sivagiri 24; Akathumuri 30; Kadakavur 32; Trivandrum Pettah 62; Trivandrum Central 65 | 1918 / 1931 | Wikipedia Kollam–Thiruvananthapuram trunk line | [W] |
| Quilon–Sengottai (0–94 km) | Kollam Jn 0; Kundara 13; Kottarakara 25; Punalur 44; Thenmala 65; Aryankavu 76; Bhagavathipuram 87; Sengottai 94 | 1904 | Wikipedia Kollam–Sengottai Chord Line | [W] (total 94.1 km [S] in 2A) |
| Shoranur–Cochin Harbour (0–107 km) | Shoranur Jn 0; Wadakkanchery 16; Thrissur 33; Irinjalakuda 57; Chalakudy 63; Angamaly 78; Aluva 87; Edappally 99; Ernakulam Jn 107 | 1902 / 1940 | Wikipedia Shoranur–Cochin Harbour section | [W] |
| Shoranur–Mangalore Central (0–307 km) | Shoranur Jn 0; Pallipuram 14; Pattambi 20; Kuttippuram 37; Tanur 53; Parappanangadi 61; Kadalundi 71; Ferok 76; Kozhikode 86; Koyilandy 111; Vadakara 132; Mahe 145; Thalassery 154; Kannur 175; Mangalore Central 307 | 1861–1907 | Wikipedia Shoranur–Mangalore section | [W] |
| Walayar–Shoranur (within Palghat) | "nearly 55 miles within the district" | 1862 / 1961 | DCHB Palghat p. 31 | [W] |

## Table 2C: train times (1963 / 1979 Bradshaw, not 1951)
| Train and sector | Time | Year | Source | Tag |
|---|---|---|---|---|
| No. 163 Tirunelveli–Quilon Passenger, Shencottah to Quilon (dep 16:40, arr 20:20) | 3 h 40 min | 1963 / 1979 | indiaofthepast.org (not opened, HTTP 502) | [W] |
| No. 47 Trivandrum–Cannanore Express, Quilon to Ernakulam (dep 22:50, arr 03:00) | 4 h 10 min | 1963 / 1979 | indiaofthepast.org (not opened) | [W] |
| No. 47, Ernakulam to Alwaye (dep 03:15, arr 03:45) | 30 min | 1963 / 1979 | indiaofthepast.org (not opened) | [W] |
| 1950–59 Bradshaw timetable journey times (Trivandrum–Quilon, Quilon–Sengottai, Shoranur–Cochin, Madras–Mangalore) | NOT FOUND | 1950s | — | — |

Derived (arithmetic only, from the table times and the route km in 2B): Shencottah–Quilon 94 km in 3 h 40 min = 25.7 km/h (15.9 mph). Ernakulam–Alwaye about 20 km (107 − 87 km) in 30 min = about 40 km/h.

## Table 3A: canals, rivers, lakes and boat times
| Waterway / section | Figure | Year | Source | Tag |
|---|---|---|---|---|
| TS (West Coast) canal, total route | 420 km | 2024 (route) | Wikipedia TS canal, Overview | [S] |
| TS canal, Kovalam–Kollam reach | 79 km (sub-reaches 11, 7.5, 11.5, 15.2, 12.8, 8.3, 12.7 km sum to 79.0) | 1825–1880 | Wikipedia TS canal, "Kovalam to Kollam" | [S] total; sub-reaches [W] |
| Kollam–Kottapuram incl. Udyogamandal (23 km) and Champakara (14 km) | 205 km | 1993 / 2024 | Wikipedia TS canal (205 km) | [S] |
| Kollam–Kottapuram main line | 168 km (104 mi) | 1993 / 2024 | Wikipedia National Waterway 3, lead | [W] |
| Kodungallur–Ponnani (Conolly canal) | 85 km | 2024 | Wikipedia TS canal | [S] |
| Ponnani–Shoranur (Bharathapuzha) | 54 km; "not at all in a navigable condition at present" | 2024 | Wikipedia TS canal | [S] |
| Varkala cliff tunnels | 924 ft (opened 15 Jan 1877); 2,364 ft (1880); outlay Rs 17 lakh | 1877–80 | DCHB Trivandrum, p. 36 | [W] |
| AVM canal, Colachel to Pozhiyoor | 11 km | 1860 | Wikipedia Waterways transport in Kerala; DCHB Trivandrum p. 36 | [W] |
| Kayamkulam lake | 19 miles long, 23 sq mi | 1961 | DCHB Alleppey, p. 35 | [W] |
| Vembanad lake | 52 miles (max breadth 9, mean 2, area 79 sq mi); "50 in 1951 report" | 1961 / 1951 | DCHB Alleppey p. 35; Census 1951 p. 5 | [!] two lengths, Conflicts 11 |
| Alleppey canals (16 principal): Alleppey–Changanacherry 19; Alleppey–Kottayam 17.5; Alleppey–Ambalapuzha 7; Alleppey–Talavadi 22 miles | as listed | 1961 | DCHB Alleppey, pp. 35–36 | [W] |
| Kottayam canals: Vaikom–Kottayam 16.5; Kottayam–Changanacherry 12; Aroothooty 2.25 miles | as listed | 1961 | DCHB Kottayam, pp. 33–34 | [W] |
| Tirur railway station to Cochin inland waterway | 93 miles total; 77 miles in Ponnani taluk | doc says 1947/1951; Prakash dates the system to the 1880s | Prakash Ch. 3, p. 46 (text: "93 miles (of which 77 miles...)") | [S] for distances; year [!], Conflicts 14 |
| Malabar navigable canals, 1873–74 (Table 3.1) | 46.0 miles total: Sultan's 3.0; Badagherry 3.0; Payoli 1.5; Conoley 6.0; Cootay & Tanoor 15.5; Ponnani & Chawghat 15.0; Edaturty 1.0; Calicut Bazar 1.0 | 1873–74 (title) | Prakash Ch. 3, p. 47, Table 3.1 | [S] |
| Kozhikode WCC, Badagara to Tirur | 74.25 miles total; 43.75 artificial cuts | 1961 | DCHB Kozhikode, p. 31 | [W] |
| Cannanore northern canal, Hosdrug to Athirangam; gap Azhikkal–Badagara | 34 miles; gap 30 miles | 1961 | DCHB Cannanore p. 34; DCHB Alleppey p. 35 | [W] |
| Boat journey times between main towns, 1951 | NOT FOUND | 1951 | — | — |
| Kollam–Alappuzha passenger boat (SWTD) | 85 km; 8 hours | 2024 | Wikipedia National Waterway 3 (not opened) | [W]; 2024 proxy |
| Thripunithura–Kochi boat | about 20 minutes | 2024 | Wikipedia NW3 (not opened) | [W]; 2024 proxy |
| Total navigable waterways in Kerala | 1,900 km (1,200 mi); 54% rivers | 2024 | Wikipedia NW3, Overview (not opened) | [W]; 2024 proxy |

## Table 3B: ports
| Port | Figure | Year | Source | Tag |
|---|---|---|---|---|
| Cochin port cargo | 3.17 lakh t (1920) to 21.4 lakh t (1936) | 1920–36 | Prakash Ch. 3, p. 49 (text: "from 3.17 lakh tones in 1920 to 21.4 lakhs tones in 1936") | [S] |
| Cochin port | major port declared 1932; channel 30 ft | 1932 | Prakash p. 49; Wikipedia Cochin Port (not opened) | [W] |
| Pre-1947 annual tonnage, Cannanore / Beypore | 4.59 lakh t / 2.76 lakh t (per year) | pre-1947 | Prakash pp. 47–48 (values found; port labels per doc) | [S] |
| Pre-1947 annual tonnage, Calicut / Tellicherry | 9 lakh t / 6 lakh t | pre-1947 | Prakash pp. 47–48 (not re-read) | [W] |
| Alleppey roadstead | 38 miles S of Cochin; open 9 months (Sep–May); anchor 2–3 miles offshore in 4–6 fathoms; pier 1,270 × 21 ft; 1,500 t per 24 h max | 1961 | DCHB Alleppey, p. 36 | [W] |
| Quilon roadstead | 40 miles N of Trivandrum, 48 miles S of Alleppey; 700 t per 24 h max | 1961 | DCHB Quilon, p. 37 | [W] |
| Koilthottam (Chavara) | 9 miles N of Quilon; 2,500 t/day; 240,000 t/yr ilmenite export capacity | 1961 | DCHB Quilon, p. 37 | [W] |
| Trivandrum (Valiathura) | 130 miles S of Cochin; concrete pier 703 ft, begun 1951, done Sep 1956; ~120 lighters | 1951 / 1956 | DCHB Trivandrum, p. 36 | [W] |
| Colachel | steamers under 4,800 t | 1961 | DCHB Kanyakumari, p. 10 | [W] |
| Ponnani / Azhikkal | vessels over 80 t anchor at sea; bar depth 5.5–6 ft (Azhikkal) | 1961 | DCHB Palghat p. 32; DCHB Cannanore p. 34 | [W] |
| Mangalore (Netravati boats; New Mangalore port opened 1974) | boats of about 3 t to Buntwal | 1951 / 1973 | Karnataka Gazetteer 1973, p. 10 (not opened) | [W] |
| Cochin and Mangalore 1951 tonnage | NOT FOUND | 1951 | — | — |

## Table 4: travel speeds and carts
| Item | Figure | Year | Source | Tag |
|---|---|---|---|---|
| Bus, bullock cart, steamer, country boat speeds (mph) c. 1950 | NOT FOUND (all four) | c. 1950 | — | — |
| Varkala Tunnel operating speed | 25 km/h (16 mph) | 2024 | Wikipedia Varkala Tunnel (not opened) | [W]; 2024 proxy |
| Bullock cart hire, Cochin | 1 anna 9 pies per mile (cooly / palanquin: 4 pies per mile) | 1844 / 1961 | DCHB Trichur, p. 37 | [W] |
| Bullock carts, Malabar | 10,961 (Jan 1940); 10,927 (Census 1951) | 1940 / 1951 | Prakash Ch. 1, p. 9, Table 1.2 | [S] |
| Country boats, Malabar | 7,860 (Jan 1940) | 1940 | Prakash Ch. 1, p. 9, Table 1.2 (column read as boats; OCR header partly lost) | [S] |

## Table 5: vehicles, bus services and fares
| Item | Figure | Year | Source | Tag |
|---|---|---|---|---|
| Registered motor vehicles, Travancore-Cochin | NOT FOUND (report p. 63 beyond the extraction limit) | 1951 | Admin Report 1948–49 (archive.org, not opened) | — |
| TSTD initial fleet: Commer PNF3 chassis; seats | 60 chassis; 23 leather seats (10 first class) | 1937–38 | Wikipedia KSRTC, History (not opened) | [W] |
| TSTD inauguration: parade / service buses, routes | 33 parade buses (20 Feb 1938); 39 service buses; 3 routes | 1938 | Wikipedia KSRTC, History | [W] |
| TSTD minimum fare | 0.5 chakram per mile | 1938 | Wikipedia KSRTC, History | [W]; only fare figure in the doc |
| Trivandrum–Cape Comorin / Colachel State Transport | 70 miles; 34 buses | 1938 / 1951 | DCHB Kanyakumari, pp. 9–10 | [W] |
| TS revenue increase from State Transport | Rs 5.37 lakh | 1948–49 | Admin Report 1948–49, Pt I, p. 8 (not opened) | [W] |
| Bus extension to Cochin / to Malabar | 1949 / 1956 | 1949 / 1956 | Wikipedia KSRTC, History | [W] |
| Kanyakumari district: bus routes; buses (state + private) | 84 routes; 112 buses (53 + 59) | 1961 | DCHB Kanyakumari, p. 9 | [W]; 1961 proxy, one district |
| Kanyakumari: taxis; public carriers | 74; 135 | 1961 | DCHB Kanyakumari, p. 9 | [W]; 1961 proxy |
| KSRTC takeover, 1 Apr 1965: bus routes; lorry routes; buses; lorries; other | 661; 36; 901; 51; 29 | 1965 | Wikipedia KSRTC, History | [W]; 1965 proxy |

## NOT FOUND
The brief's count of 15 includes two lines in the notes at the end of the doc. The table itself has 13 NOT FOUND rows.
- Travancore-Cochin road metalled / unmetalled by district, 1951 (Table 1A).
- Malabar metalled / unmetalled, 1951 (1A); South Canara metalled / unmetalled, 1951 (1A).
- Bradshaw timetable journey times, 1950–59 (2C).
- Boat journey times between main towns, 1951 (3A).
- Port tonnage 1951: Cochin, Calicut, Tellicherry, Cannanore, Beypore, Mangalore (3B; historic figures given for some).
- Bus, bullock cart, country boat and steamer speeds, c. 1950 (4).
- Registered motor vehicles, Travancore-Cochin, 1951 (5).

## Conflicts and gaps
1. **1951 total vs 1961 districts.** The 1951 figure is "about 7,500 miles" (12,070 km). The five 1961 Travancore-Cochin districts in Table 1C (Trivandrum excl. Kanyakumari, Quilon, Alleppey, Kottayam, Trichur) sum to 13,899.00 km (8,636 mi), about 15% more. Alleppey was part of 1951 Quilon, and Kanyakumari left Trivandrum in Nov 1956, so the boundaries differ too. Either the 1951 figure is on another basis or the decade added roads. Not resolved. The 1951 district split is not in the doc.
2. **Malabar taluk arithmetic (in the source itself).** Walluvanad's row sums to 255 (64+142+32+17) against 256 printed, and the MDR column sums to 810 against 811 printed. The printed grand total 2,224 matches the taluk totals (which use 256), so 2,224 is the figure to use, with ±1 mile.
3. **Malabar 1951 vs 1961 districts.** The 1961 Cannanore + Kozhikode + Palghat totals sum to 7,670.29 km (about 4,767 mi), about twice the 1951 Malabar total (3,579 km). Cannanore includes ex-South Canara Kasaragod and Hosdrug (519.20 km). The 1961 districts do not map onto the nine 1951 taluks, so 1961 km must not be added to the 1951 Malabar miles.
4. **South Canara 1951.** No 1951 road or rail total exists in the doc for South Canara. The only figures are 1961 Kasaragod and Hosdrug (519.20 km) and a 1973 ghat-road count. Those cannot stand in for 1951.
5. **Calicut–Mangalore 118 miles [!].** Route table: Shoranur–Mangalore 307 km, Shoranur–Kozhikode 86 km, so Kozhikode–Mangalore is 221 km (137.3 mi), not 118 mi. Prakash's text does say "118 miles" for the Calicut–Mangalore line completed 1907, but his own 1888 list (19+9+12+65+10+3 = 118 mi) totals 118 for different sections. The 118 figure looks like the pre-1907 network, misapplied.
6. **Kuttippuram–Pattambi date [!].** The doc's table cell gives 23 Sep 1862; the doc's own quote and Prakash give 23 Sep 1861. Also, 12 miles (19.3 km) against the route table's 17 km (Pattambi 20 km to Kuttippuram 37 km), a 2 km gap [W].
7. **Shoranur–Ernakulam length [!].** The 1902 row says 62 miles (100 km); the 1935 BG row and the route table say 107 km (66 mi). The doc does not explain a realignment.
8. **BG Shoranur–Cochin (1951 total 72 miles).** The 1935 line (66 mi) plus the 4.07-mile pier extension is 70.1 mi, a 1.9-mile gap [!, minor].
9. **Trivandrum port distance [!, minor].** Cochin–Alleppey 38 + Alleppey–Quilon 48 + Quilon–Trivandrum 40 = 126 mi, against 130 mi quoted for Trivandrum (Valiathura). The port is not at the city.
10. **Quilon–Trivandrum vs circular railway.** 1951 "99 miles" circular (MG) matches Quilon–Sengottai 58.5 mi plus Quilon–Trivandrum 40 mi = 98.5 mi. Consistent.
11. **Vembanad lake length [!].** The doc gives 52 miles (1961) and 50 miles (1951 report). Both are in the doc; neither is resolved.
12. **Main Central Road.** 156 miles (historic, Trivandrum to Angamaly) is set against 149.5 miles (2024, Kesavadasapuram to Angamaly). Different start points, so not a conflict, but do not treat them as one road.
13. **TS canal sum.** 79 + 205 + 85 + 54 = 423 km against the source's 420 km total (3 km, 0.7%). The 205 km includes the Udyogamandal and Champakara branches; the 168 km main line does not. Use 420 km and note the 2024 date.
14. **Tirur–Cochin inland waterway year [!].** The doc labels the 93-mile system 1947/1951. Prakash's passage says the system was connected "by the 1880's". The 1951 date is not in the cited text.
15. **Gauge trap.** The Quilon–Sengottai line is broad gauge today (infobox 1,676 mm, post-2010 conversion). Only the old-gauge field supports 1951 metre gauge.
16. **Year labels.** Most road and rail detail is 1961 or later and is used as 1951 proxy (Tables 1C, 2B, 3A, 3B, 4, 5). The doc marks some year fields only in the Year column; check each row when the model uses it.
17. **Quilon–Trivandrum timing.** The doc's route-table distances (Quilon–Sengottai 94 km; Quilon–Trivandrum 65 km) are not checked. Times are 1963/1979, so speeds derived from them are proxies.

## For T-0061
- **Road network by district.** 1961 surface totals (Table 1C) give km by district but are a proxy for 1951. The 1951 Malabar total (2,224 mi, [S]) by road class (Table 1B) is the only 1951 road data opened. The 1951 Travancore-Cochin total (7,500 mi) is unverified and conflicts with 1961 (Conflicts 1).
- **Rail links.** Quilon–Sengottai 94.1 km, MG in 1951 by the old-gauge field [S]; Shoranur–Ernakulam (100–107 km, [W] with a length conflict); Shoranur–Mangalore 307 km [W]. Kozhikode–Mangalore 221 km is derived, not 118 mi (Conflicts 5). Do not use the doc's 118-mile figure.
- **Rail times and speeds.** Only 1963/1979 timings (Nos. 163, 47) are in the doc, and the source host was down, so none are verified. Derived average: Shencottah–Quilon 25.7 km/h. Treat as a 1963/79 proxy; the 1950s timetable is NOT FOUND.
- **Canal links and distances.** TS canal 420 km [S] (2024 route); Kollam–Kottapuram 205 km incl. branches [S]; Kodungallur–Ponnani 85 km [S]; Ponnani–Shoranur 54 km [S] and not navigable at present; Tirur–Cochin inland 93 miles, 77 in Ponnani [S] (year conflict, Conflicts 14). Boat speeds and 1951 boat times are NOT FOUND.
- **Typical speeds by mode.** None for 1950 (all four modes NOT FOUND). Only proxies: Varkala Tunnel 25 km/h (2024, [W]); bullock-cart hire 1 anna 9 pies per mile (1844 benchmark, [W]). Any speed table needs a new source.
- **Vehicle and cart counts.** Malabar bullock carts 10,927 (1951) and country boats 7,860 (1940) [S]. Travancore-Cochin motor vehicles 1951: NOT FOUND. Proxies: Kanyakumari 1961 (112 buses, 74 taxis, 135 carriers, [W]); TSTD 1938 (33 parade buses, 39 service, [W]); KSRTC 1965 (901 buses, [W]).
- **Fares.** The only fare in the doc is the 1938 TSTD minimum of 0.5 chakram per mile [W]. No 1951 fare or freight rate is in the doc. T-0061 needs another source before it can model prices.
- **Port throughput.** Cochin cargo 3.17 lakh t (1920) to 21.4 lakh t (1936) [S] is the only port series opened; 1951 tonnage is NOT FOUND. Use it as a proxy only.
- **Suggested tags for T-0061 inputs:** use [S] rows directly; mark every 1961, 1965, 2024 or 1938 value as a proxy with its year in the model's input table.
