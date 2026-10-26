# Gemini research R-B-X: NOT FOUND list and spot-check (part 3 of intake)

- **Source file:** `research/gemini/raw/R-B-X-gemini-2026-10-26.md`, lines 186–293 (NOT FOUND list).
- **Spot-check rows:** `research/gemini/R-B-X-phaseB-gaps.md`, parts 1–4.
- **Date:** 2026-10-26. Written by a Haiku scout. Nothing else was changed.

## NOT FOUND

### Part 1
- NSS Rounds 1–7 separate TC/South India consumer-expenditure weights (rural, urban); separate tapioca, fish, coconut-oil weights [NSS Rep. No. 1; NSS Rep. No. 2]
- CPI item weights, Trivandrum, Alleppey, Ernakulam, Kozhikode or Kottayam, 1945–56 [Indian Labour Gazette Vol. VIII No. 8; Kerala 1960 Review; Kerala 1961 Review]
- Monthly price indices Jan 1950–Dec 1953: all-India WPI, TC/Madras CPI, retail rice prices [IJSSER vol. 3 no. 9; India: A Reference Annual 1956; TC Admin Report 1124 M.E.]

### Part 2
- Statewide bank offices, deposits, advances, TC and Madras State, 1946–56 (scheduled and non-scheduled) [Vellukunnel v. RBI (1962); Palai Central Bank (Wikipedia); Kerala 1960 Review]
- Co-operative credit societies, TC and Malabar, 1948–56: societies, members, loans issued and outstanding [TC Admin Report 1124 M.E.]
- Bank-by-bank list of all bank failures in Travancore and TC, 1937–56, with dates and deposits frozen [Vellukunnel v. RBI (1962); Palai Central Bank (Wikipedia)]
- Notes in circulation and public bank deposits, TC 1950–51; all-India currency-to-deposit ratio by year [TC Admin Report 1124 M.E.; India: A Reference Annual 1956]
- TC exports by commodity 1948–56 (value); overseas remittance estimates from Ceylon, Malaya, Burma [Kerala 1961 Review; Abstract of 1951 Census Tables, Madras State]

### Part 3
- Seasonal rice area and output (Virippu, Mundakan, Puncha), 1945–61 [Kerala 1961 Review; Kerala 1963 Review; B.A. Prakash, CDS WP 220 (1987)]
- District crop tables 1950–56 (TC, South Canara); Malabar shares 1949–51; rice-only irrigation share; Kerala crop outputs 1955–61; land-use 1959–63 [Kerala 1961 Review; Prakash (1987)]

### Part 4
- 4(a)–(d) flood series: 1924 houses destroyed, deaths, wetland, relief; 1961 damage and relief; per-house relief rules 1920–65; flood-prone areas [Jacob and Joseph (2020); NIDM (2020)]

### Part 5
- Rubber tapped vs planted area; 1955 age and yield-by-age tables; replanting; estate workers and Kottayam rubber prices 1948–60 [Kerala 1961 Review; Estimates of Area and Production 1957–59]

### Part 6
- Registered deaths and IMR 1945–55; cholera, smallpox deaths 1945–60; malaria rates 1945–56; vaccinations 1948–53; Ceylon 1946/1953 age groups [Kerala 1960 Review; UNFPA Sri Lanka (2016)]

### Part 7
- 1951 Census workforce by age and status (TC); daily field wages 1950–60; coir and cashew piece-rate notices 1954–56; industrial disputes 1949–55 [1951 Census Abstract; Kerala 1963 Review]

### Part 8
- Departmental revenue and capital 1950–56; unit costs (hospital bed, road, dispensary, school); 1951 and 1956 teacher counts [TC Admin Report 1124 M.E.; Finance Commission Report 1952]

### Part 9
- Itemised abkari series 1950–56; kerosene, firewood, charcoal, electricity sales by consumer class 1948–56; full inter-industry input-output table [TC Admin Report 1124 M.E.; Kerala 1960 Review]

### Part 10
- Town lists with 1941/1951/1961 populations (TC 1951; Malabar 14 towns; South Kanara 9 towns); town definitions; district populations [1951 Census Abstract, Madras State; Kerala 1961 Review]

**NOT FOUND count:** Part 1: 3 · Part 2: 5 · Part 3: 2 · Part 4: 1 · Part 5: 1 · Part 6: 1 · Part 7: 1 · Part 8: 1 · Part 9: 1 · Part 10: 1 · Total: 17 items.

## Spot-check

Ten rows from the condensed file, chosen from unflagged rows (bank, money, price, crop). The one flood row has no unflagged alternative, so it is flagged. Quote check: figure, unit and year against the row. Source check: `curl -sL --max-time 20 <url> | head -c 4000`, with no `-k`.

Fetch results: five distinct URLs. Curl exit 0 on all, so no TLS errors. Four are PDFs, which print as binary. One is the HTML judgment page, where only the header came back in 4,000 bytes.

1. Palai Central Bank advances, 31 Dec 1955, Rs 355.02 lakhs (Part 2). **not checked:** quote has figure, unit and date; judgment page fetched, but figure not in first 4,000 bytes.
2. Palai Central Bank deposits, 3 Aug 1960, Rs 8.50 crores (Part 2). **not checked:** quote has figure and unit; date not in quote; judgment page fetched, but figure not in first 4,000 bytes. Internal check: 4 + 2.25 + 2.25 = 8.50 crores holds.
3. Kerala banking and insurance net product, 1957-58, Rs 4.7 crores (Part 1 table). **not checked (PDF):** quote has 4.7 and unit; year not in quote.
4. TC treasury cash balance, 16 Aug 1949 (1124 M.E.), Rs 574.16 lakhs. **not checked (PDF):** quote has figure and unit; date not in quote.
5. Rice, Kerala, 1958-59, 1,898,804 acres and 939,420 tons (Part 3). **not checked (PDF):** quote matches both figures and year.
6. Tapioca, Kerala, 1958-59, 553,207 acres and 1,527,298 tons (Part 3). **not checked (PDF):** quote matches both figures and year.
7. Coconut, Kerala, 1958-59, 1,175,425 acres and 3,248 million nuts (Part 3). **not checked (PDF):** quote matches both figures and year.
8. Irrigated area, Kerala, 12.67 lakh acres (Part 3). **not checked (PDF):** quote matches figure and unit; year not in quote.
9. Per-capita income, Kerala, 1957-58, about Rs 20 per month (Part 1). **not checked (PDF):** quote matches figure and unit; year not in quote.
10. Relief sanctioned, 1924 flood, Rs 10,000 and Rs 5,000 (Part 4; flagged as secondary source). **not checked (PDF):** quote matches both figures; year not in quote.

**Totals:** pass 0 · fail 0 · not checked 10.

**Notes:**
- The two Palai rows could be checked by reading further into the judgment page. The 4,000-byte limit stopped that.
- The Kerala review PDFs need text extraction before any row can be checked against them.
