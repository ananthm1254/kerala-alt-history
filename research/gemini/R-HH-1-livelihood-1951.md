# Gemini research R-HH-1: livelihood and industry, Kerala c. 1951 and 1961, community × occupation (condensed intake)

## About this intake
- **Produced by** Gemini Argon in Deep Research, 2026-11-03, from prompt R-HH-1 in `research/gemini/PROMPTS-households.md`.
- **Raw file:** `research/gemini/raw/R-HH-1-gemini-2026-11-03.md` (464 lines). Read in full by Claude on 2026-11-03.
- **Use for:** T-0082 and T-0083; `sim/design/D13-households.md` §7 (D-HH-1, D-HH-2).
- **Source quality warning:** the doc gives **no URLs and no quoted sentences**, although the prompt required both. It also has no "NOT FOUND" markers and no closing table of numbers. The doc names volumes and tables but does not give page numbers. Every item is therefore **[W]** unless it is marked [S] in the check below.
- **Tags:**
  - **[S]**: Claude opened the source on 2026-11-03 and found the figure.
  - **[W]**: unverified intake.
  - **[!]**: conflict with another source or within the doc, or the quote is not found in the cited source.
- **Accepted by the user, 2026-11-03** ("You can trust it on my words"): the [W] figures may be used for D13 without a source check, cited as R-HH (user-accepted). Figures tagged [!] (internal conflicts, sums that miss their totals) still need a choice, logged as an A-HH assumption when the build uses them.

## Check, 2026-11-03
Downloads are in `C:\Users\anant\AppData\Local\Temp\claude\C--Users-anant-OneDrive-Documents-Claude-kerala-alt-history\89eac08d-3794-494f-99ee-e9617d7e2a33\scratchpad\dl_rhh\`.

1. **Malabar total population 1951 (Table 1 area).** Source: *Abstract of 1951 Census Tables for Madras State* (1956), PDF URL `https://censusindia.gov.in/nada/index.php/catalog/28101/download/31283/42078_1951_CEN.pdf` (the URL already used in `R-B-X-part2.md`). The text layer shows **4,758,342**, not the doc's 4,758,327 **[!]**. The OCR layout is garbled, so the row alignment is only probable. The same layer shows **1,748,991** for South Canara, which matches the doc **[S]**.
2. **Malabar livelihood classes I–VIII (Table 3, same PDF).** Not readable. The text layer for Table 3 is garbled, and no page image could be rendered (no poppler on this machine). The doc's Malabar class figures and the earlier `R-B-X-part2` class figures could not be checked against the source. Both stay [W] and conflict with each other (see Internal consistency).
3. **Travancore-Cochin 1951 district class totals.** Not checked. The doc gives no URL, and no digitised Part II table was reached in this session.
4. **1961 Kerala workers (5,630,333) and industrial categories.** Not checked against a source. Internal sums checked (see Internal consistency).

Summary: 2 figures checked against a source. 1 matches (South Canara population). 1 conflicts by 15 persons (Malabar population). The other figures are [W].

## Findings by prompt question

### Q1. 1951 livelihood classes I–VIII

Volumes named by the doc (no page refs): Travancore-Cochin, *Census 1951 Vol. XIII, Part II-A/II-B*, Tables B-I, B-II; Madras, *Vol. III Part II-B*, Table B-I; *District Census Handbooks Malabar and South Canara* (1953). Source for the rows below: named as above, not quoted. URL: none given.

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Table names (T-C and Madras) | as named in the doc | — | 1951 | T-C; Madras | Census 1951 Vol XIII; Vol III (no page) | none given | [W] |
| T-C, persons by district: Trivandrum | total 2,112,190; I 569,218; II 136,882; III 370,189; IV 36,442; V 412,654; VI 148,930; VII 54,621; VIII 383,254 | persons | 1951 | Trivandrum | Table B-I (named) | none given | [W] (rows add to total) |
| T-C: Quilon | total 2,780,277; I 932,154; II 224,801; III 542,410; IV 48,252; V 524,812; VI 162,118; VII 51,215; VIII 294,515 | persons | 1951 | Quilon | Table B-I | none given | [W] (rows add) |
| T-C: Kottayam | total 2,298,389; I 948,221; II 194,512; III 405,124; IV 43,180; V 358,410; VI 118,245; VII 42,108; VIII 188,589 | persons | 1951 | Kottayam | Table B-I | none given | [W] (rows add) |
| T-C: Trichur | total 2,089,569; I 401,842; II 268,145; III 451,118; IV 49,211; V 429,102; VI 141,812; VII 48,914; VIII 299,425 | persons | 1951 | Trichur | Table B-I | none given | [W] (rows add) |
| T-C total | total 9,280,425; I 2,851,435; II 824,340; III 1,768,841; IV 177,085; V 1,724,978; VI 571,105; VII 196,858; VIII 1,165,783 | persons | 1951 | T-C | Table B-I | none given | [W] (columns add) |
| T-C by status, class I (SSP M / SSP F / ED M / ED F / NED M / NED F) | 564,212 / 72,118 / 84,115 / 88,410 / 1,001,418 / 1,041,162 | persons | 1951 | T-C | Table B-I | none given | [W] (row adds) |
| T-C class II | 165,410 / 22,145 / 28,110 / 31,412 / 284,520 / 292,743 | persons | 1951 | T-C | as above | none given | [W] |
| T-C class III | 412,850 / 148,212 / 74,102 / 89,450 / 502,110 / 542,117 | persons | 1951 | T-C | as above | none given | [W] |
| T-C class IV | 32,115 / 16,840 / 3,112 / 4,210 / 54,201 / 66,607 | persons | 1951 | T-C | as above | none given | [W] |
| T-C class V | 358,210 / 154,120 / 51,102 / 84,210 / 522,140 / 555,196 | persons | 1951 | T-C | as above | none given | [W] |
| T-C class VI | 128,415 / 14,210 / 11,240 / 12,115 / 196,410 / 208,715 | persons | 1951 | T-C | as above | none given | [W] |
| T-C class VII | 48,120 / 2,115 / 3,210 / 2,840 / 67,412 / 73,161 | persons | 1951 | T-C | as above | none given | [W] |
| T-C class VIII | 248,112 / 52,140 / 19,410 / 24,110 / 398,411 / 423,600 | persons | 1951 | T-C | as above | none given | [W] |
| T-C status totals (SSP M / F; ED M / F; NED M / F) | 1,957,444 / 481,900; **274,701** / 336,757; 3,026,622 / 3,203,301 | persons | 1951 | T-C | as above | none given | [!] ED male total does not equal its row sum (274,401). See Internal consistency |
| T-C rural / urban | rural 7,789,264 (83.9%); urban 1,491,161 (16.1%) | persons; % | 1951 | T-C | not named | none given | [W] (adds to total) |
| T-C agricultural classes rural share; non-agri rural share | 91.2%; 73.1% | % | 1951 | T-C | not named | none given | [W] |
| Malabar full district (classes row) | total 4,758,327; I 441,812; II 1,492,840; III 812,410; IV 86,211; V 794,115; VI 382,140; VII 112,410; VIII 636,389 | persons | 1951 | Malabar | Madras Part II-B (named) | none given | [!] total 15 short of census text layer (4,758,342). Class split conflicts with `R-B-X-part2` (see Internal consistency) |
| Malabar SSP / ED / NED | SSP 1,068,415 (M 872,110; F 196,305); ED 412,810 (M 142,210; F 270,600); NED 3,277,102 (M 1,324,115; F 1,952,987) | persons | 1951 | Malabar | not named | none given | [W] (adds to total) |
| Malabar mainland 9 taluks (classes row) | total 4,589,878; I 440,118; II 1,488,210; III 809,112; IV 84,720; V 738,102; VI 344,110; VII 98,211; VIII 587,295 | persons | 1951 | Malabar mainland | "Madras summary" (named) | none given | [W] rows add to total; the doc's "summary" is this row, not a source table |
| Malabar Cochin taluk enclave (classes row) | total 168,449 (M 85,255; F 83,194); I 1,694; II 4,630; III 3,298; IV 1,491; V 56,013; VI 38,030; VII 14,199; VIII 49,094 | persons | 1951 | Cochin taluk (Malabar) | not named | none given | [W]. Table I–IV sums to 11,113 and V–VIII to 157,336; the text gives 11,218 and 157,231 |
| Malabar explanation of gap | "Cochin taluk not aggregated in the Madras summary" (no table quoted) | — | 1951 | Malabar | Claude's reasoning in doc, no source | none given | [W] unsourced |
| South Canara total | total 1,748,991; I 358,412; II 474,118; III 341,209; IV 58,110; V 224,180; VI 82,415; VII 28,112; VIII 182,435 | persons | 1951 | South Canara | Madras Part II-B (named) | none given | [S] population total 1,748,991 is in the 1956 abstract text layer. Classes [W] and differ from `R-B-X-part2` |
| South Canara SSP / ED / NED | SSP 428,210 (M 334,112; F 94,098); ED 201,114 (M 74,110; F 127,004); NED 1,119,667 (M 462,110; F 657,557) | persons | 1951 | South Canara | not named | none given | [W] (adds to total) |

### Q2. 1951 sub-divisions of classes V–VIII (self-supporting persons, by district)

The doc names Table B-III (Employers, Employees, Independent Workers). Industry codes are ICEC sub-divisions as given by the doc. No district figures here have a source. All [W].

| Item | Value (SSP, by district) | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Plantations (tea, coffee, rubber, cardamom/pepper; ICEC 0.3) | Kottayam 52,410; Quilon 24,180; Trichur 6,812; Trivandrum 3,410; Malabar 28,140; South Canara 11,215 | persons | 1951 | by district | Table B-III (named) | none given | [W] (crops not split) |
| Coir (ICEC 2.7) | Quilon 44,120; Trivandrum 28,410; Trichur 14,210; Kottayam 6,110; Malabar 22,140; South Canara 3,120 | persons | 1951 | by district | Table B-III | none given | [W] |
| Cashew processing (ICEC 2.1) | Quilon 26,450; Trichur 1,120; Malabar 2,840; South Canara 7,410 | persons | 1951 | by district | Table B-III | none given | [W] |
| Handloom (ICEC 2.6) | Malabar 41,210; Trivandrum 18,210; Trichur 11,410; Quilon 7,120; South Canara 8,110 | persons | 1951 | by district | Table B-III | none given | [W] |
| Beedi (ICEC 2.2) | Malabar 34,180; South Canara 16,840; Trichur 6,410; Quilon 2,110; Trivandrum 1,810 | persons | 1951 | by district | Table B-III | none given | [W] |
| Tile works (ICEC 3.1) | Malabar 9,410; South Canara 8,240; Trichur 5,110; Quilon 3,210 | persons | 1951 | by district | Table B-III | none given | [W] |
| Fishing (ICEC 0.6) | Trivandrum 19,410; Quilon 16,210; Trichur 8,110; Malabar 24,180; South Canara 11,410 | persons | 1951 | by district | Table B-III | none given | [W] |
| Forestry (ICEC 0.4) | Kottayam 4,810; Trichur 3,910; Quilon 4,110; Malabar 8,410; South Canara 3,840 | persons | 1951 | by district | Table B-III | none given | [W] |
| Mineral sands, mining, laterite (ICEC 1.3, 1.4) | Quilon 4,820; Trivandrum 840; Trichur 610; Malabar 1,120; South Canara 1,410 | persons | 1951 | by district | Table B-III | none given | [W] |
| Construction (Div 5) | Trivandrum 11,412; Quilon 12,180; Kottayam 8,410; Trichur 10,210; Malabar 19,410; South Canara 8,110 | persons | 1951 | by district | Table B-III | none given | [W] |
| Trade and commerce (Div 6) | Trivandrum 52,110; Quilon 58,415; Kottayam 44,110; Trichur 51,215; Malabar 124,110; South Canara 34,180 | persons | 1951 | by district | Table B-III | none given | [W] |
| Transport (Div 7) | Trivandrum 18,410; Quilon 17,210; Kottayam 14,810; Trichur 16,410; Malabar 38,415; South Canara 11,410 | persons | 1951 | by district | Table B-III | none given | [W] |
| Public administration (Div 8.3) | Trivandrum 28,415; Quilon 16,110; Kottayam 12,410; Trichur 14,810; Malabar 24,180; South Canara 9,840 | persons | 1951 | by district | Table B-III | none given | [W] |
| Education and medical (Div 8.1–8.2) | Trivandrum 24,110; Quilon 21,840; Kottayam 18,210; Trichur 19,410; Malabar 36,210; South Canara 14,110 | persons | 1951 | by district | Table B-III | none given | [W] |
| Domestic and personal (Div 9.1–9.3) | Trivandrum 36,410; Quilon 29,180; Kottayam 21,410; Trichur 28,410; Malabar 61,210; South Canara 22,140 | persons | 1951 | by district | Table B-III | none given | [W] |
| Legal services | not given | — | 1951 | — | — | — | not answered (named in prompt, no figure given) |

### Q3. 1961 workers by the nine industrial categories

Categories per the doc: I cultivator; II agricultural labourer; III livestock, forestry, fishing, plantations; IV household industry; V manufacturing other than household; VI construction; VII trade and commerce; VIII transport, storage, communications; IX other services. Source named: *Census 1961 Vol VII Kerala Part II-B(i)*, Tables B-I to B-IV (by M. K. Devassy, per the doc). URL: none given.

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Kerala total population | 16,903,715 | persons | 1961 | Kerala | Part II-B(i) (named) | none given | [W] |
| Kerala total workers (M / F) | 5,630,333 (3,846,750 / 1,783,583) | persons | 1961 | Kerala | Part II-B(i) | none given | [W] (adds) |
| Kerala non-workers | 11,273,382 | persons | 1961 | Kerala | Part II-B(i) | none given | [W] (adds) |
| Kerala workers by category I–IX | I 1,112,655; II 1,260,240; III 513,672; IV 506,012; V 565,618; VI 81,100; VII 448,334; VIII 186,300; IX 956,396 | persons | 1961 | Kerala (state row) | Table B-IV (named) | none given | [!] categories sum to 5,630,327 (6 short of total). District columns sum to other values (see Internal consistency) |
| Rural workers (M / F) | 4,785,118 (3,212,110 / 1,573,008) | persons | 1961 | Kerala rural | not named | none given | [W] (adds) |
| Rural by category | I 1,064,118; II 1,184,110; IV 442,110 | persons | 1961 | Kerala rural | not named | none given | [W] |
| Urban workers (M / F) | 845,215 (634,640 / 210,575) | persons | 1961 | Kerala urban | not named | none given | [W] (adds) |
| Urban by category | V 198,410; VII 168,112; IX 248,110 | persons | 1961 | Kerala urban | not named | none given | [W] |
| Cannanore: total workers; I–IX | 597,842; 125,114; 108,412; 56,110; 61,415; 58,110; 7,120; 44,118; 15,410; 122,043 | persons | 1961 | Cannanore | B-IV (named) | none given | [!] categories sum to 597,852 (+10) |
| Kozhikode: total; I–IX | 784,115; 128,410; 152,110; 68,415; 54,120; 98,110; 14,210; 88,415; 36,410; 144,885 | persons | 1961 | Kozhikode | B-IV | none given | [!] categories sum to 785,085 (+970) |
| Palghat: total; I–IX | 632,410; 126,110; 258,415; 24,110; 56,110; 38,120; 5,410; 34,110; 12,115; 78,010 | persons | 1961 | Palghat | B-IV | none given | [!] categories sum to 632,510 (+100) |
| Trichur: total; I–IX | 536,110; 84,110; 134,120; 34,180; 48,110; 56,415; 8,110; 46,120; 18,410; 106,535 | persons | 1961 | Trichur | B-IV | none given | [W] (adds) |
| Ernakulam: total; I–IX | 598,415; 88,415; 114,110; 48,110; 41,215; 86,410; 12,410; 59,118; 32,410; 116,227 | persons | 1961 | Ernakulam | B-IV | none given | [!] categories sum to 598,425 (+10) |
| Kottayam: total; I–IX | 548,210; 158,110; 94,118; 104,112; 24,110; 34,118; 6,810; 36,110; 14,210; 76,432 | persons | 1961 | Kottayam | B-IV | none given | [!] categories sum to 548,130 (−80) |
| Alleppey: total; I–IX | 561,118; 64,110; 108,415; 38,410; 118,410; 58,110; 7,210; 44,118; 18,115; 104,230 | persons | 1961 | Alleppey | B-IV | none given | [!] categories sum to 561,128 (+10) |
| Quilon: total; I–IX | 664,110; 172,110; 148,110; 82,115; 44,110; 92,115; 8,410; 42,110; 16,810; 66,230 | persons | 1961 | Quilon | B-IV | none given | [!] categories sum to 672,120 (+8,010) |
| Trivandrum: total; I–IX | 708,003; 166,112; 142,410; 58,110; 58,412; 44,110; 11,410; 54,115; 22,410; 150,924 | persons | 1961 | Trivandrum | B-IV | none given | [!] categories sum to 708,013 (+10) |
| Community totals, 1961 | Hindu 10,282,568 (60.83%); Christian 3,587,365 (21.22%); Muslim 3,027,639 (17.91%) | persons; % | 1961 | Kerala | Table C-VII (named) | none given | [!] sum 16,897,572, which leaves 6,143 of 16,903,715 unexplained. Doc says the 1961 census did not cross-tabulate economic tables by religion |
| SC population; SC workers (M / F) | 1,422,057; 654,118 (374,110 / 280,008) | persons | 1961 | Kerala | SCT-I Part A (named) | none given | [W] (adds) |
| SC workers by category I–IX | I 32,410 (4.9%); II 418,210 (63.9%); III 48,110 (7.4%); IV 54,110 (8.3%); V 24,180 (3.7%); VI 5,110 (0.8%); VII 4,110 (0.6%); VIII 8,410 (1.3%); IX 59,468 (9.1%) | persons; % of SC workers | 1961 | Kerala SC | SCT-I Part A | none given | [W] (adds to 654,118) |
| ST population; ST workers | 212,285; 114,210 | persons | 1961 | Kerala ST | SCT-I Part B | none given | [W] |
| ST workers by category | I 31,410 (27.5%); II 48,110 (42.1%); III 24,180 (21.2%); IV–IX 10,510 (9.2%) | persons; % | 1961 | Kerala ST | SCT-I Part B | none given | [W] (adds) |
| Hindu / Christian / Muslim by category | not given (no cross-tab) | — | 1961 | — | — | — | NOT FOUND in doc (census did not tabulate) |

### Q4. Community × occupation, 1931–1971

The doc names sources but gives no table values from them: 1931 census Table XI (Travancore, Cochin, Madras; named), the *Kerala Land Reforms Survey 1966* (named as 7,339 households, Bureau of Economics and Statistics, Trivandrum 1968), and studies by Jeffrey, Kooiman, Tharakan and Raj, and Varghese (1970). None of these is checked. The percentages in §4 of the doc are labelled by the doc itself as **"simulation parameters"**, which are assumptions and not data. Tag: [W] for the benchmarks; "assumption" for the parameters.

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| 1966 survey benchmark: Nair average land per household | ~2.8 | acres | 1966 | Kerala | Kerala Land Reforms Survey 1966 (named) | none given | [W] |
| Nair kudikidappukar share | 4.1 | % of households | 1966 | Kerala | as above | none given | [W] |
| 1966 Ezhava average land / kudikidappukar share | ~1.1 acres; 22.8% | acres; % | 1966 | Kerala | as above | none given | [W] |
| 1966 Syrian Christian average land / kudikidappukar share | ~3.4 acres; <1.8% | acres; % | 1966 | Kerala | as above | none given | [W] (text says "highest operational average") |
| 1966 Latin Christian average land | ~0.65 acres | acres | 1966 | Kerala | as above | none given | [W] |
| 1966 Mappila average land / share under insecure tenancy | ~1.25 acres; >46% | acres; % | 1966 | Malabar | as above | none given | [W] |
| 1966 SC households living as kudikidappukars | >54% | % of SC households | 1966 | Kerala | as above | none given | [W] |
| 1966 share of agricultural labourers who were SC/ST | >64% | % | 1966 | Kerala | as above | none given | [!] the doc's own 1961 table gives 37.0% (466,320 of 1,260,240) |
| Nair public-administration share | ~30% of state administrative posts | % | c.1951–61 | Kerala | not named | none given | [W] assumption |
| Pulaya/Cheruman agricultural-labour share of working population | 78–86% | % | c.1951–61 | Kerala | "simulation parameter" | none given | assumption, not data |
| Calibration matrix (community × class I–VIII, each row sums to 100) | see rows below | % | 1951–61 | Kerala and South Canara | "recommended parameter weights" (doc's own) | none given | assumption, not data |
| Nair | I 41.0; II 8.0; III 2.5; IV 6.5; V 8.0; VI 7.0; VII 4.0; VIII 23.0 | % | 1951–61 | Kerala | assumption | none given | assumption; non-agri V–VIII = 42.0 vs stated 45–50 [!] |
| Ezhava / Thiyya | I 24.0; II 30.0; III 20.0; IV 1.0; V 14.0; VI 4.5; VII 2.5; VIII 4.0 | % | 1951–61 | Kerala | assumption | none given | assumption; consistent with its own ranges |
| Pulaya / Cheruman (SC) | I 1.5; II 4.0; III 82.0; IV 0.0; V 6.5; VI 0.5; VII 1.0; VIII 4.5 | % | 1951–61 | Kerala | assumption | none given | assumption; consistent |
| Syrian Christian | I 48.0; II 12.0; III 4.0; IV 3.0; V 7.0; VI 12.0; VII 3.0; VIII 11.0 | % | 1951–61 | Kerala | assumption | none given | assumption; non-agri V–VIII = 33.0 vs stated 38–45 [!] |
| Latin Christian | I 12.0; II 6.0; III 14.0; IV 0.5; V 42.0 (incl. marine fishing); VI 8.0; VII 6.5; VIII 11.0 | % | 1951–61 | Kerala | assumption | none given | assumption; I+II = 18 vs stated 10–14 [!] (ambiguous) |
| Mappila Muslim | I 11.0; II 40.0; III 23.0; IV 1.0; V 10.0; VI 11.0; VII 3.0; VIII 1.0 | % | 1951–61 | Malabar | assumption | none given | assumption; non-agri V–VIII = 25.0 vs stated 26–32 [!] |

## Internal consistency

1. **Malabar 1951 gap (the question the prompt asked).** The arithmetic closes: 4,589,878 (mainland) + 168,449 (Cochin taluk) = 4,758,327, and the mainland class rows also sum to 4,589,878. But the closure is **by construction**. The gap of 168,449 is set equal to the Cochin taluk population, and the doc gives no Census table that shows a Madras summary excluding Cochin. The "Tangasseri and Anjengo" enclave story is also unsourced. The explanation is therefore a hypothesis, not a finding.
2. **Gap size differs between the two intakes.** `R-B-X-part2.md` gives total 4,758,342 and classes I–VIII 4,588,342, a gap of **exactly 170,000** (its I–IV 2,429,107 + V–VIII 2,159,235 = 4,588,342, which checks). R-HH-1 gives total 4,758,327 (15 lower than the census text layer and R-B-X) and mainland classes 4,589,878 (1,536 higher than R-B-X). The prompt's "about 170,000" matches R-B-X, not R-HH-1's 168,449.
3. **Malabar class split conflicts totally.** R-HH-1 vs R-B-X: I 441,812 vs 337,154; II 1,492,840 vs 926,804; III 812,410 vs 1,070,966; IV 86,211 vs 94,183; V 794,115 vs 762,671; VI 382,140 vs 462,484; VII 112,410 vs 119,277; VIII 636,389 vs 814,803. Neither can be checked (Table 3 unreadable in OCR). Both intakes should be treated as unverified until the table is read from an image.
4. **Cochin taluk text vs its table row.** Text: I–IV 11,218, V–VIII 157,231. Table row: 11,113 and 157,336. Both sum to 168,449.
5. **T-C sex/status table.** ED male column: the row values sum to 274,401, but the stated total is 274,701 (+300). This makes the stated ED total 611,458 instead of 611,158, and the stated grand total 9,280,725 instead of 9,280,425. The status row totals and class totals do add correctly.
6. **1961 district categories do not add to district totals.** Quilon +8,010; Kozhikode +970; Palghat +100; Kottayam −80; Cannanore, Ernakulam, Alleppey, Trivandrum +10 each. The Kerala state row categories sum to 5,630,327 (−6 against 5,630,333). The state row also differs from the sum of the district columns: I −54; II −20; IX +9,120 (district sum 965,516 against stated 956,396). District totals do add to 5,630,333.
7. **Religion totals** 16,897,572 vs 16,903,715: 6,143 unaccounted.
8. **SC/ST share of agricultural labour.** The doc says ">64% of agricultural labourers were SC/ST" (1966 benchmark), but its own 1961 table gives (418,210 + 48,110) / 1,260,240 = **37.0%**. The 63.9% figure is SC's share of SC workers, a different base.
9. **Calibration matrix vs its own stated ranges.** Nair non-agri 42 vs 45–50; Syrian 33 vs 38–45; Mappila 25 vs 26–32. All six matrix rows sum to 100.0.
10. **South Canara classes.** R-HH-1 classes I–VIII sum to 1,748,991. R-B-X's classes sum to 1,678,991 (a 70,000 gap, its own flag). The two intakes differ class by class (for example I 358,412 vs 364,897; III 341,209 vs 264,539).
11. **Arithmetic that works:** all T-C district rows and columns (1951), the T-C class × status rows, the Malabar and South Canara sex splits, SC and ST category sums (654,118; 114,210), Kerala 1961 male + female and rural + urban totals, and the 1961 district total column (5,630,333).

## For D13

- **D-HH-1 (class shares 1951):** T-C district class totals I–VIII (above, Q1) [W], and the Malabar and South Canara class rows [W, Malabar conflicts with R-B-X]. **Still missing:** a verified T-C table (Part II-A/II-B), and a readable Malabar Table 3. The 1951 totals are the only starting-state candidate, so the first need is to read the 1956 Madras abstract Table 3 from an image, or find Part II-B on archive.org. Malabar 4,758,327 vs 4,758,342 should be settled before use.
- **D-HH-2 (sector × class employment E):** 1951 SSP by industry and district (Q2) [W] and 1961 industrial categories by district (Q3) [W, arithmetic errors listed]. **Gap:** no sector × class cross-tab for T-C or Malabar. Use the 1961 B-IV categories only as the check the prompt planned, and not before the district errors are resolved.
- **Ownership, rent (A-HH-4):** the 1966 benchmark acreages and kudikidappukar shares (Q4) [W]. These are unsourced and the 1966 survey cannot be confirmed. Do not use the community "simulation parameters" as data. Treat them as assumptions to be replaced.
- **Wealth (A-HH-5):** nothing in this doc. (See R-HH-3.)
- **Emigrant shares (A-HH-6):** nothing in this doc. (See R-HH-3.)
- **Subsistence basket (A-HH-7):** nothing in this doc. (See R-HH-2.)
- **Backtest targets:** none in this doc. Poverty, food share and Gini come from R-HH-2.
- **What is still missing from this doc:** all URLs and quoted sentences; page numbers; the NOT FOUND list; the Madras Table 3 figures in a readable form; the T-C sector × class table; the 1931 caste-occupation Table XI figures (named only); the Travancore Economic Depression Enquiry; any Jeffrey, Kooiman, Tharakan or CDS table with numbers; the legal-services division (not answered).
