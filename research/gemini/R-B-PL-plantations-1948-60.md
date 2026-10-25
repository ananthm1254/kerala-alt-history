# Gemini research R-B-PL: plantations and processing, Travancore-Cochin, Malabar and Kerala, 1948–60 (condensed intake)

## About this intake
- **Produced by** Gemini 3.8 Flash in Task mode, 2026-10-25, from Claude's prompt in `research/gemini/PROMPTS-phaseB.md`.
- **Source doc:** the Google Doc "kerala-research R-B-PL plantations 1948-60"
  (https://docs.google.com/document/d/1LTxaedtiAsJHxCGGJ8S5l5Iy_JyYzI8MkQv6eWWb9Fc/edit?usp=drivesdk&ouid=104669967478264825616).
  It has 171 lines, all read by Claude.
- **Use for:** T-0060 (commodities and plantations).
- **Tags:**
  - **[S]**: Claude opened the source on 2026-10-25 and found the figure.
  - **[W]**: unverified intake.
  - **[!]**: the quote is not in the cited source, or the figure conflicts with another source or its own arithmetic.

## Check, 2026-10-25
Downloads are in `SCRATCH\dl_rbpl\` (subfolders `tea`, `pic`, `ag`, `vay`). Five figures were checked.

1. **Tea, all-India, 1950–60** (Table 2B). Tea Digest 1999, Table 1A, p. 6. The PDF is a scan, so Claude rendered page 6 and read it. Area, labour, export and auction prices match. Production and yield for 1958–60 do not (see [!] below).
2. **Rubber and tea, Kerala 1955–56** (Tables 1A, 2A). *An Analytical Study on Agriculture in Kerala (1955–2014)*, §10.10 p. 110 and §10.5 p. 104. Both match.
3. **Replanting subsidy** (Table 1B). *Velimalai Rubber Co. v. Agricultural Income-Tax Officer* (Madras HC, 1990), para 8. The 1957 start, Rs 2,471/ha, 33,481 ha and Rs 6,96,09,031 match.
4. **Tea, Travancore-Cochin, 1953–54** (Table 2A). Plantation Inquiry Commission 1956, Table VII (OCR text). The 83,262 acres match. The Anamalais row is not in the OCR text, and its arithmetic does not match (see [!]).
5. **All-India tea, 1956–57** (cross-check). See the [!] conflict in the tea section.

**Not opened:**
- The Vayagool thesis PDF (digitalcommons) returned a bot-check page. Claude did not bypass it, so the rubber price and world output rows from it stay [W].
- R-B-AG's 1958–59 Kerala estates row is marked "not opened" in that file, so it cannot confirm anything here.

## Rubber
### Area and output
| Year | Coverage | Planted area | Production | Tag and source |
|---|---|---|---|---|
| 1950–51 | Kerala, private + estates | 88,366 ha + 47,443 ha = 135,809 ha | NOT FOUND | [W] Kurien 2001, p. 24 (not opened) |
| 1955–56 | Kerala | 78,457 ha | 21,680 MT | [S] Analytical Study §10.10 p. 110 |
| 1960–61 | Kerala | 122,628 ha | 23,175 MT | [W] Analytical Study §10.10 p. 110 (not checked) |
| 1960–61 | Kanyakumari (moved to Madras, Nov 1956) | 5,614 ha | NOT FOUND | [W] *History of Rubber Cultivation*, Ch. 1 p. 14 |
| 1964 | All-India | 381,000 acres | NOT FOUND | [W] Vayagool 1967 p. 110 (not opened) |
| 1965–66 | Kerala | 154,878 ha (94.02% of India) | 46,953 MT (92.92%) | [W] Analytical Study §10.11 p. 111 (not checked) |
| 1965–66 | All-India | 164,713 ha | 50,530 MT | [W] same |

- **[!] Area basis conflict:** Kerala planted area runs 135,809 ha (1950–51), 78,457 ha (1955–56), 122,628 ha (1960–61) and 154,878 ha (1965–66). The 1950–51 to 1955–56 fall is about 42%. The 1950–51 figure comes from a different source and may use another basis. Not resolved.
- **Yield per ha and tapped area:** NOT FOUND for any Kerala year.

### World (thousand long tons; Vayagool 1967, Tables 11 and 17) [W]
| Year | World | Rest of Asia (incl. India) |
|---|---|---|
| 1948 | 1,452.5 | NOT FOUND |
| 1950 | 1,777.5 | NOT FOUND |
| 1952 | 1,682.5 | NOT FOUND |
| 1954 | 1,810.0 | NOT FOUND |
| 1956 | 1,893 | 138.0 |
| 1957 | 1,905 | 135.9 |
| 1958 | 1,943 | 136.2 |
| 1959 | 2,043 | 144.6 |

The quoted country rows for 1956–59 add up to their world totals (Claude checked the quotes). India is not separated from Rest of Asia.

### Replanting and subsidy (Table 1B)
| Item | Value | Tag and source |
|---|---|---|
| Subsidy start | 1957 | [S] Velimalai 1990, para 8 |
| Subsidy rate | Rs 2,471 per ha | [S] Velimalai 1990, para 8 |
| Instalments | Rs 1,000; Rs 246; 5 × Rs 245 per ha | [W] split not grepped (the sum, 2,471, is correct) |
| "Equivalent to Rs 1,000 per acre" | — | [W] doc's own conversion; arithmetically right, not in the source |
| Cumulative replanting, 1957 to 30 Sep 1974 | 33,481 ha; Rs 6,96,09,031 | [S] Velimalai 1990, para 8 |
| Annual replanting, 1948–60 | NOT FOUND | — |
| Manure concession | holdings up to 6.07 ha (15 acres) | [W] not grepped |
| Tapping start; yield life | year 7; 25–30 years | [W] Kurien 2001, pp. 12, 27 (not opened) |
| "5th year for modern clones" | — | [!] not in the Kurien quote the doc cites |
| 1955–56 estates | 446 estates, 55.35% of planted area | [W] *Major Plantation Crops*, Ch. 1 p. 22 (not opened) |
| 1955–56 holdings under 2 ha | 25% of rubber area | [W] Johnson 2018 p. 19 (not opened) |

### Price (New York RSS 1, cents/lb; Vayagool 1967, Table 29 p. 97) [W]
1948 21.9; 1949 17.6; 1950 41.3; 1951 60.9; 1952 38.6; 1953 24.1; 1954 23.4; 1955 39.0; 1956 34.3; 1957 31.1; 1958 28.2; 1959 36.5; 1960 38.5.
Domestic grower price (Kottayam or RMA): NOT FOUND.
[!] The Table 29 quote at `rbpl.txt` line 41 is cut off mid-row.

## Tea (all-India, Tea Digest 1999, Table 1A, p. 6)
Calendar years as the source labels them. Area in ha. Production in thousand kg. Prices in Rs/kg.

| Year | Area | Production | Yield (printed) | Export UP | Auction avg | Labour (avg daily) | Tag |
|---|---|---|---|---|---|---|---|
| 1950 | 315,656 | 278,212 | 881 | 4.10 | 4.23 | 948,598 | [S] |
| 1951 | 316,870 | 285,399 | 901 | 4.66 | 3.74 | 933,497 | [S] |
| 1952 | 317,916 | 278,671 | 877 | 4.30 | 3.10 | 969,803 | [S] |
| 1953 | 318,642 | 278,777 | 875 | 4.59 | 4.26 | 969,610 | [S] |
| 1954 | 319,478 | 295,519 | 925 | 6.43 | 6.12 | 993,594 | [S] |
| 1955 | 320,238 | 307,704 | 961 | 6.82 | 4.35 | 989,656 | [S] |
| 1956 | 320,588 | 308,719 | 963 | 6.01 | 4.94 | 1,004,683 | [S] |
| 1957 | 323,285 | 310,802 | 961 | 6.15 | 4.39 | 1,004,257 | [S] |
| 1958 | 325,357 | 325,225 | 1,000 | 5.95 | 4.55 | 980,238 | [S] source; intake's 312,077 / 971 is [!] |
| 1959 | 326,494 | 325,955 | 988 | 5.90 | 5.04 | 919,405 | [S] source; intake's 325,225 / 1,000 is [!] |
| 1960 | 330,738 | 312,077 | 971 | 6.21 | 5.28 | 845,166 | [S] source; intake's 325,955 / 988 is [!] |

- **[!] Row shift, 1958–60:** the intake's Table 2B puts each production and yield one year early. Area, prices and labour are correct.
- **[!] Source internal check:** the printed 1959 and 1960 yields do not match the source's own production and area (about 998 and 944 by division). Not resolved.
- **[!] Quote check:** the intake's 1950 quote gives export quantity 181,437 and value 788,083. The source gives 200,780 and 804,214. The 1951 and 1952 quotes also differ slightly.
- **Kerala tea:** 1955–56 33,826 ha and 26,615 t [S] (Analytical Study §10.5 p. 104). 1956–57 Kerala 39,910 ha and 34,180 t [S] (§10.4 p. 104). 1965–66 39,921 ha and 43,567 t [W] (§10.5, not checked).
- **[!] All-India 1956–57 conflict:** the Analytical Study gives India 325,360 ha and 685,200 t (the source table reads "1956-57 39910 325360 12.27 34180 685200 4.99"). Tea Digest gives 320,588 ha and 308,719 thousand kg for 1956, and 323,285 ha and 310,802 thousand kg for 1957. Production differs by a factor of about 2.2. The Kerala share (4.99%) is consistent with 685,200 t. One source is wrong. Not resolved.
- **Tea, Travancore-Cochin, 1953–54** (Plantation Inquiry 1956, Table VII, pp. 17–18): 83,262 acres [S]. Yield 681.42 lb/acre matches the arithmetic. Malabar-Wynaad 12,675 acres, stated 696.00 lb/acre; the arithmetic gives 696.5 [!]. Anamalais 25,083 acres, stated 1,001.00 lb/acre; the arithmetic gives 1,005.0 [!]. The Anamalais row is not in the OCR text. Other regions [W].

## Coffee
| Year | Coverage | Bearing area | Production | Yield | Tag |
|---|---|---|---|---|---|
| 1950–51 | All-India | 92,523 ha | 18,893 MT | 204 kg/ha | [W] Coffee Board, *Database on Coffee* (2013), Table 1.7 |
| 1956–57 | Kerala | 18,640 ha (about 18% of India) | 4,340 t (about 10%) | NOT FOUND | [W] Analytical Study §10.6 p. 105 |
| 1960–61 | All-India | 120,321 ha | 68,169 MT | 567 kg/ha | [W] Table 1.7 |

Claude checked the yield arithmetic (18,893 / 92,523 = 204; 68,169 / 120,321 = 567). Regional coffee series for 1948–60: NOT FOUND, except 1956–57 Kerala.

## Employment
| Item | Value | Tag and source |
|---|---|---|
| All-India tea estates, average daily labour | 948,598 (1950) to 845,166 (1960); peak 1,004,683 (1956) | [S] Tea Digest 1999, Table 1A |
| Travancore registered factories, 1948–49 (1124 ME) | 603 factories (169 cashew, 155 coir, 89 tea); 76,000 workers | [W] Indian Labour Gazette, Vol. VIII No. 8 (1951), p. 584 (not opened) |
| Travancore-Cochin registered factories, 1947–48 | 79,100 workers | [W] same |
| Cashew factories, All-India | 1 (1941); 197 with 55,070 workers (1951); 212 with 52,817 workers (1952) | [W] *Cashew Industry and Caste Dynamics*, Ch. 3, pp. 86–87. District rows sum to the 1952 totals (checked). |
| 1952 cashew, Quilon / Trivandrum / Trichur | 154 / 5 / 3 factories; 39,887 / 1,499 / 521 workers | [W] same, Table 3 |
| 1952 cashew, Malabar / South Canara (Madras) | 4 / 9 factories; 1,744 / 6,686 workers | [W] same, Table 3 |
| Cashew production, Kerala | 58,000 t (1955–56); 81,678 t (1959–60); 83,000 t (1960–61) | [W] Indian Cashew Handbook 2002, pp. 18–19; Analytical Study §9.7 p. 90 (not checked) |
| Coir employment | "about 5 lakh" in "glorious years" (85% women) | [W] *Coir Industry Status*, 2015, Ch. I p. 20. Undated. |
| Kerala estate workers by crop and region | NOT FOUND | — |
| Annual cashew and coir worker counts, 1953–60 | NOT FOUND | — |

## Prices
| Item | Values | Tag and source |
|---|---|---|
| Tea auction and export prices, Rs/kg | see the tea table, 1950–60 | [S] Tea Digest 1999, Table 1A |
| Tea cost of production, South India, Rs per 100 lb (excl. commission) | 113.59 (1950); 109.79 (1951); 120.92 (1952); 124.72 (1953) | [W] Plantation Inquiry 1956, Ch. VII p. 79 (not checked) |
| Tea cost, Travancore-Cochin, 1953 | 131.35 Rs per 100 lb | [W] same |
| Rubber domestic grower price | NOT FOUND | — |

## NOT FOUND
- Rubber tapped area for any year; rubber yield per ha for any Kerala year.
- Rubber area by planting year (the 1955 age profile) and any yield-by-age schedule.
- Annual replanting area, 1948–60 (only the 1957–74 cumulative is given).
- Any measured tapping response to price in 1950–51 (no Kerala or India annual output for 1949–52).
- Kerala rubber output for 1948–54 and 1956–59.
- Kerala tea and coffee area and output for 1948–54 and 1957–60, except as listed above.
- Kerala estate employment by crop and region.
- Annual coir and cashew worker counts, 1948–60.
- Domestic rubber grower price (Kottayam or RMA).
- Kerala tea and coffee cost of production after 1953.

## For T-0060
- **Vintage profile:** the only planted-area anchors are Kerala 1950–51 (135,809 ha), 1955–56 (78,457 ha), 1960–61 (122,628 ha) and 1965–66 (154,878 ha). The 1955–56 dip conflicts with its neighbours, so the basis must be settled first. Use these as `weak` totals only. The doc has no planting-year breakdown.
- **Yield-by-age curve:** no schedule in the doc. The only inputs are tapping from year 7 and a 25–30 year life (Kurien, not opened). The "5th year" claim is not in the quote. Any curve is a weak assumption.
- **Tapping response to price (1950–51):** NY RSS 1 rose from 17.6 (1949) to 41.3 (1950) and 60.9 (1951), then fell to 38.6 (1952) [W]. The doc has no Kerala or India annual rubber output for 1949–52, so the response cannot be measured here. Tea is the only crop with an annual test. Its export price went 4.10 to 4.66 (1950–51) with output +2.6% and area +0.4%. It rose 6.0% in 1954, the same year the export price jumped from 4.59 to 6.43, and 4.1% in 1955 ([S] arithmetic). Use this as a benchmark, not a rubber parameter.
- **Weak assumptions:** the rubber price response, the replanting lag, the yield curve, and the coir and cashew employment (undated or one year only). Take the 1958–60 tea production from the source, not from the intake.

## Resolutions (Claude, 2026-10-25; the user: "for conflicts take what you think is the best")
1. **Rubber area basis.** Anchor Kerala's rubber area on the verified **78,457 ha for 1955–56** [S]. Drop the
   135,809 ha for 1950–51:
   - it comes from a source that was not opened (Kurien 2001);
   - it sums two series that may use another basis;
   - it implies a 42% fall in five years and a 56% rise in the next five, which a perennial crop with a 7-year
     gestation cannot do.

   Use 1960–61 (122,628 ha) and 1965–66 (154,878 ha) as `weak` trend points. Any 1950–51 area in T-0060 is a
   `weak` assumption with this reason.
2. **All-India tea, 1956–57.** The Analytical Study's 685,200 is in thousand **pounds**, not tonnes:
   685,200 × 0.4536 = 310,801 t, the Tea Digest's 1957 figure (310,802 thousand kg). Use the **Tea Digest** series for
   all-India tea.

   The same row's Kerala 34,180 is in the same unit, so 15,504 t. That clashes with the 26,615 t for 1955–56 (§10.5)
   and with the 1953–54 Plantation Inquiry figure (Travancore-Cochin 83,262 acres at 681.42 lb/acre, about 25,700 t).
   Drop the Analytical Study's 1956–57 row for Kerala tea. Anchor Kerala tea on 1953–54 (Plantation Inquiry, [S])
   and 1955–56 (§10.5, [S]).
3. **Tea rows 1958–60.** Use the source's years, the "[S] source" columns above. The intake's values sit one year
   early and are not used.
