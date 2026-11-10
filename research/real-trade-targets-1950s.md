# Real 1950s targets for trade, reserves and money (T-0098)

Purpose: a target table of real figures for the trade and reserves rebuild (D14 phase 2, T-0093) and the
validation table of D14 phase 7. The simulated Kerala is an independent commodity exporter on a currency board,
so **Ceylon** is the closest comparator, **India** the neighbour, and **Travancore-Cochin / Kerala** the territory.
Research only: no code, no simulation.

Tags (AGENTS.md rule 4):
- `[S]` — read on a page or in a file I opened in this task, and the figure is there;
- `[W]` — my arithmetic on sourced numbers (shown), or a figure from a secondary compilation I did not re-open,
  or a value read from a garbled OCR line;
- `[C]` — sources disagree (both given);
- `[?]` — searched and not found.

## Sources (all opened in this task unless marked)

- **S1** Central Bank of Ceylon, *Annual Report of the Monetary Board to the Minister of Finance for the Year 1956*,
  Appendix II "Statistical Tables", 58 pages. PDF:
  `https://www.cbsl.gov.lk/sites/default/files/cbslweb_documents/publications/annual_report/archives/en/1956_09_Appendix_02_en.pdf`
  Tables used: 1 (money supply), 2 (analysis of changes), 24A (balance of payments, 1954-56), 25 (external assets),
  26 (total external trade), 27-29 (trade indices).
- **S2** Reserve Bank of India, *Report on Currency and Finance for the Year 1955-56*. Full text (DLI scan):
  `https://archive.org/download/in.ernet.dli.2015.100621/2015.100621.Reserve-Bank-Of-India-Report-On-Currency-And-Finance1955-56_djvu.txt`
  Used: "Overall Balance of Payments during the First Five Year Plan" (p. 70), Statement 90 "India's Foreign Exchange
  Reserves" (pp. 230-231), Statement 17 "National Income by Industrial Origin" (p. 127), the investment/saving
  table (p. 126) and the text that dates the 7 per cent saving rate.
- **S3** Central Statistical Organisation, *Statistical Abstract of India 1956-57*. Full text (DLI scan):
  `https://archive.org/download/dli.csl.4432/4432_djvu.txt`
  Used: No. 247 "Value of Total Trade in Merchandise and Treasure" (p. 762), Appendix C "National Income of India
  (At Current Prices)" (p. 747).
- **S4** United Nations, ECAFE, *Economic Survey of Asia and the Far East 1956* (Bangkok, February 1957). PDF:
  `https://digitallibrary.un.org/nanna/record/3939787/files/Survey1956.pdf?withWatermark=0&withMetadata=0&registerDownload=1&version=1`
  Used: Special Table M "National income" (p. 192), Table P "Relationships between national income and other
  aggregates" (p. 195), General Tables 4 "Value of exports and imports and balance of trade" (p. 200),
  6 "Value of imports by principal commodity groups" (pp. 207-209), 7 "Value of exports by principal commodities and/or
  commodity groups" (p. 209), 14 "Currency and banking" (p. 217). Tables read off the page images, not the OCR.
- **S5** Donald R. Snodgrass, *Ceylon: An Export Economy in Transition* (Richard D. Irwin for the Economic Growth
  Center, Yale, 1966). PDF:
  `https://noolaham.net/project/990/98924/98924.pdf`
  Used: Table 6-1 "Gross National Product at Current Market Prices, 1946-60" (p. 126), Table 6-3 (p. 128).
- **S6** Reserve Bank of India, *Handbook of Statistics on Indian Economy*, Table 143 "Key Components of India's
  Balance of Payments — Rupees", series from 1951-52.
  `https://www.rbi.org.in/scripts/PublicationsView.aspx?id=13731`
- **S7** (not re-opened in this task) `research/real-trade-1950s.md`, which quotes the Kerala budget speech for
  1958-59 (`https://www.budget.kerala.gov.in/build/budget_speech/1958/1958.pdf`) for Kerala's 1955-56 export total.
- **S8** (not re-opened in this task) `research/real-money-stocks-1948-1955.md`, which quotes RBI Statement 25
  (scheduled bank deposits, 1950-51 and 1955-56) and the Travancore-Cochin co-operative and savings-bank deposits.

Could not be opened: the NCAER *Techno-Economic Survey of Kerala* (1962) — archive.org's catalogue has no copy and no
full text anywhere reachable; the unescap.org copy of the ECAFE 1956 survey (HTTP 403 — the UN digital library copy S4
was used instead); the RBI Handbook XLSX downloads (bot protection returns an HTML challenge page — the HTML table S6
was used instead); CBSL annual reports for 1950-51, 1953-55 (the archive holds only the 1952 and 1956 appendices).

---

## 1. Ceylon: trade, income and the export basket

### 1a. Exports, imports and the trade balance, 1950-56

Ceylon's customs values, **Rs million**, calendar year. Source: S1, Table 26, "Exports (f.o.b.)", "Imports (c.i.f.)",
"Balance of trade". `[S]`

| Year | Exports | Imports | Balance |
|---|---|---|---|
| 1950 | 1,563 | 1,167 | +396 |
| 1951 | 1,904 | 1,559 | +345 |
| 1952 | 1,502 | 1,702 | -200 |
| 1953 | 1,568 | 1,608 | -40 |
| 1954 | 1,809 | 1,397 | +412 |
| 1955 | 1,940 | 1,460 | +480 |
| 1956 | 1,735 | 1,627 | +106 |

Cross-check: S4 Table 4 gives Ceylon's *monthly averages* for the same years (1951: exports 159, imports 130;
1952: 125/142; 1953: 131/134; 1954: 151/116; 1955: 162/122; 1956: exports 156, imports 149 for the year) `[S]`.
Multiplying by 12 reproduces S1 within Rs 10-20 m a year.

The balance-of-payments presentation (S1, Table 24A) gives merchandise on a BoP basis for 1954-56:
1954 exports 1,794.1 / imports 1,363.1; 1955 1,962.6 / 1,447.0; 1956 1,843.2 / 1,510.7 `[S]`. Those differ from the
customs figures above (freight and coverage) `[C]`; the customs series is used throughout this file.

### 1b. National income at current prices

Two published estimates, both opened, agreeing within about 1.5 per cent on the market-price concept.

**Net national product at factor cost** (Ceylon's official "national income"), Rs million (S4, Table P) `[S]`:

| Year | GDP at market prices | less indirect taxes | GDP at factor cost | net income payments abroad | **National income** |
|---|---|---|---|---|---|
| 1949 | 3,077 | -175 | 2,902 | -29 | **2,873** |
| 1950 | 4,096 | -202 | 3,894 | -54 | **3,840** |
| 1951 | 4,735 | -163 | 4,572 | -64 | **4,508** |
| 1952 | 4,530 | -65 | 4,465 | -45 | **4,420** |
| 1953 | 4,641 | -185 | 4,456 | -38 | **4,418** |
| 1954 | 5,014 | -299 | 4,715 | -47 | **4,668** |
| 1955 | 5,514 | -282 | 5,232 | -60 | **5,172** |

**GNP at current market prices**, Rs million (S5, Table 6-1, "UN concept" column) `[S]`:
1950 4,046.7; 1951 4,752.9; 1952 4,492.9; 1953 4,679.2; 1954 4,950.7; 1955 5,546.7; **1956 5,087.8**.
S5's level for 1950-55 sits within 1.5 per cent of S4's "GDP at market prices" each year `[W]` (my comparison), so the
two series are the same concept measured twice; 1956 exists only in S5.

1956 national income at factor cost: `[?]` (S4 stops at 1955; no 1957 survey was opened).

### 1c. The three main exports as shares of exports

Values in Rs million a month (S4, Table 7) `[S]`, converted to shares of the year's export total from S1 Table 26
`[W]` (my arithmetic; export total ÷ 12 gives the monthly total the table is expressed in).

| Year | Tea | Rubber | Coconut products | Three together |
|---|---|---|---|---|
| 1951 | 42.0% | 30.6% | 17.0% | 89.6% |
| 1952 | 48.2% | 24.8% | 15.6% | 88.6% |
| 1953 | 52.7% | 21.5% | 15.7% | 89.8% |
| 1954 | 62.1% | 15.8% | 12.1% | 90.0% |
| 1955 | 61.5% | 18.1% | 11.8% | 91.4% |

(1951 monthly values: tea 66.7, coconut 26.9, rubber 48.5; 1955: 99.5, 19.0, 29.2 `[S]`. 1948 is in the table but is
outside the window.) The big three never fell below 88.6 per cent of exports in these years `[W]`.

---

## 2. Ceylon: the import mix

S4, Table 6, "Value of imports by principal commodity groups", monthly averages in Rs million `[S]`. Shares are my
arithmetic on the same table's annual import total (S1 Table 26 ÷ 12) `[W]`. The table has no 1950 and no 1956 column
(it jumps 1948, 1951-1955 and then quarters of 1955-56), so 1951 and 1955 are shown.

| Group | 1951 (Rs m/month) | 1951 share | 1955 (Rs m/month) | 1955 share |
|---|---|---|---|---|
| Food | 56.6 | 43.6% | 50.3 | 41.3% |
| — of which cereals and cereal preparations | 32.3 | 24.9% | 26.1 | 21.4% |
| Mineral fuels, lubricants | 10.6 | 8.2% | 12.0 | 9.9% |
| Chemicals | 6.2 | 4.8% | 7.6 | 6.2% |
| Textiles | 17.5 | 13.5% | 11.3 | 9.3% |
| Machinery | 6.7 | 5.2% | 7.1 | 5.8% |
| Transport equipment | 6.6 | 5.1% | 6.9 | 5.7% |
| Other manufactured goods | 21.3 | 16.4% | 21.8 | 17.9% |
| **Listed groups** | 125.5 | 96.6% | 117.0 | 96.2% |

Rice, flour and sugar are not given as separate lines anywhere in S1 or S4; only "cereals and cereal preparations"
(21-25 per cent of imports) is separated `[?]` for the three separately. The 3-4 per cent of the import bill not in
the table is beverages, tobacco and unclassified items `[W]`.

Machinery and transport equipment together were 10.3 per cent of imports in 1951 and 11.5 per cent in 1955 `[W]`.

---

## 3. Ceylon: external assets (reserves) and cover

S1, Table 25, "External Assets of Ceylon", Rs million at face value according to books abroad, end of period `[S]`.
Columns: Government, Government agencies and institutions, Currency Board/Central Bank, commercial banks, total.
The Currency Board's assets were transferred to the Central Bank on 28 August 1950 `[S]` (S1, footnote c).

| End of | Government | Gov. agencies | CB / Central Bank | Commercial banks | Total |
|---|---|---|---|---|---|
| 1949 | 86.8 | 235.8 | 514.9 | 96.2 | 933.7 |
| 1950 | 76.8 | 365.7 | 560.4 | 173.7 | 1,076.6 |
| 1951 | 76.1 | 291.3 | 670.8 | 147.0 | 1,185.3 |
| 1952 | 65.9 | 310.6 | 403.4 | 57.1 | 836.9 |
| 1953 (4th qtr) | 65.5 | 228.4 | 246.6 | 66.7 | 607.2 |
| 1954 | 52.2 | 225.8 | 527.1 | 90.1 | 895.2 |
| 1955 | 80.8 | 237.2 | 658.8 | 177.9 | 1,154.7 |
| 1956 | 70.6 | 243.1 | 744.7 | 120.9 | 1,179.3 |

**Cover in months of imports.** Numerator: government + agencies + central bank (the "official" reserves), and, in the
second column, all external assets including the commercial banks; denominator: that year's imports ÷ 12. `[W]`
(my arithmetic on the `[S]` figures above and section 1a).

| Year | Official reserves (Rs m) | Months of imports | All external assets (Rs m) | Months of imports |
|---|---|---|---|---|
| 1950 | 1,002.9 | 10.3 | 1,076.6 | 11.1 |
| 1951 | 1,038.2 | 8.0 | 1,185.3 | 9.1 |
| 1952 | 779.9 | 5.5 | 836.9 | 5.9 |
| 1953 | 540.5 | 4.0 | 607.2 | 4.5 |
| 1954 | 805.1 | 6.9 | 895.2 | 7.7 |
| 1955 | 976.8 | 8.0 | 1,154.7 | 9.5 |
| 1956 | 1,058.4 | 7.8 | 1,179.3 | 8.7 |

**The Korean boom and its aftermath.** Total external assets rose from Rs 933.7 m at end-1949 to Rs 1,185.3 m at
end-1951 (+27 per cent in two years, +Rs 142.9 m in 1950 alone), then fell to Rs 836.9 m at end-1952 and Rs 607.2 m by
the fourth quarter of 1953 — a loss of Rs 578 m, or 49 per cent of the 1951 peak `[W]` (my arithmetic on S1 Table 25).
Cover fell from 10.3 months to 4.0. The recovery to 8.0 months by 1955 is the second (tea and rubber) boom `[W]`.
Consistently, S1 Table 2 shows the central bank's *net* external assets going Rs 739.1 m (1950) → 802.1 m (1951) →
439.0 m (1952) → 306.5 m (1953) → 647.5 m (1954) → 864.4 m (1955) `[S]`.

---

## 4. Ceylon: money supply, currency share, and money over income

S1, Table 1, Rs million at end of year `[S]`: currency held by the public, demand deposits held by the public,
money supply (= the two), and the demand-deposit percentage S1 prints in its last column.

| End of | Currency held by public | Demand deposits | Money supply | Currency share | Money / national income |
|---|---|---|---|---|---|
| 1949 | 243.9 | 405.5 | 649.4 | 37.6% | 22.6% |
| 1950 | 325.4 | 585.4 | 910.7 | 35.7% | 23.7% |
| 1951 | 377.4 | 628.8 | 1,006.2 | 37.5% | 22.3% |
| 1952 | 356.6 | 539.2 | 895.8 | 39.8% | 20.3% |
| 1953 | 335.3 | 491.5 | 826.8 | 40.6% | 18.7% |
| 1954 | 341.8 | 615.3 | 957.1 | 35.7% | 20.5% |
| 1955 | 384.5 | 688.4 | 1,072.9 | 35.8% | 20.7% |
| 1956 | 401.1 | 725.7 | 1,126.8 | 35.6% | 22.1%* |

Currency share = (1 − S1's printed demand-deposit percentage) `[W]`. Money/income is my arithmetic on the money supply
above and the national income of section 1b `[W]`; *1956 uses GNP at market prices (S5), because 1956 national income at
factor cost is `[?]`, so it is not strictly comparable with the rows above.

S4 Table 14 gives the same series for 1951-1955 (1,006 / 896 / 827 / 957 / 1,073) and for 1948 (607) `[S]`, agreeing
with S1. The 1952 money supply appears as 894.2 in the 1952 annual report and 895.8 in the 1956 one — a revision `[C]`.

---

## 5. India

### 5a. Exports, imports, trade balance

Rs crore. 1950-51 is from S2, "Overall Balance of Payments during the First Five Year Plan", p. 70 `[S]`; 1951-52 to
1956-57 from S6, Table 143 `[S]`. The two sources overlap and disagree slightly for 1951-52 to 1955-56 — S2 has
1955-56 exports 642.2 and imports 747.7 against S6's 640 and 773 `[C]`; the S6 figures are the later revision and are
used from 1951-52 on.

| Year | Exports (f.o.b.) | Imports (c.i.f.) | Trade balance |
|---|---|---|---|
| 1950-51 | 646.8 | 650.3 | -3.5 |
| 1951-52 | 730 | 964 | -234 |
| 1952-53 | 602 | 633 | -31 |
| 1953-54 | 540 | 592 | -52 |
| 1954-55 | 597 | 690 | -93 |
| 1955-56 | 640 | 773 | -133 |
| 1956-57 | 635 | 1,102 | -467 |

S3, No. 247 gives the raw DGCI&S totals in lakhs of rupees for 1951-52 to 1956-57 (e.g. 1956-57 exports 607.03,
imports 671.23 — the last figure is the one legible in the OCR; treat it as `[W]`). DGCI&S and BoP values differ by
coverage and valuation `[C]`; the BoP series is used here because it is the one comparable with Ceylon's f.o.b./c.i.f.
customs series.

### 5b. National income and the trade shares

National income (net national product at factor cost), in **hundred crore rupees**: 1950-51 95.3, 1951-52 99.7,
1952-53 98.2, 1953-54 104.9, 1954-55 99.1 (S4, Table P, "Net national product or national income") `[S]`.
1954-55 96.1 in S3 Appendix C `[C]`. 1955-56 99.9 and 1956-57 114.1 from S3 Appendix C, row "Net national product at
factor cost" `[W]` — those two cells came off a badly garbled OCR line (`99 9`, `1:4 l`) and must be checked against
the page image before they are used as a target.

| Year | Exports / NI | Imports / NI | Trade balance / NI |
|---|---|---|---|
| 1950-51 | 6.8% | 6.8% | 0.0% |
| 1951-52 | 7.3% | 9.7% | -2.3% |
| 1952-53 | 6.1% | 6.4% | -0.3% |
| 1953-54 | 5.1% | 5.6% | -0.5% |
| 1954-55 | 6.0% | 7.0% | -0.9% |
| 1955-56 | 6.4% | 7.7% | -1.3%* |
| 1956-57 | 5.6% | 9.7% | -4.1%* |

All cells are my arithmetic `[W]` on the `[S]` trade figures above and the national income (×100 to turn "hundred
crore" into crore). *Rows resting on the OCR-read 1955-56 and 1956-57 national income are `[W]` twice over.

### 5c. Foreign exchange reserves and cover

S2, Statement 90 "India's Foreign Exchange Reserves": assets, liabilities and net assets in **crore rupees**, end of
fiscal year, with the statement's own movement column (which reconciles exactly: 834.86 − 180.27 = 654.59, and so on)
`[S]`. **Unit warning:** the OCR reads the unit line as "(Lakhs of Rupees)", which cannot be right — Rs 963.86 lakh
would be Rs 9.6 crore — and the levels, the reconciliations and the report's own text in crore all point to
**crore rupees**. The printed page should be checked at review.

| End of | Assets | Liabilities | Net assets | Net assets / imports (months) |
|---|---|---|---|---|
| 1950-51 | 963.86 | 129.00 | 834.86 | 15.4 |
| 1951-52 | 795.34 | 140.75 | 654.59 | 8.1 |
| 1952-53 | 813.79 | 102.79 | 711.00 | 13.5 |
| 1953-54 | 844.78 | 87.07 | 757.71 | 15.4 |
| 1954-55 | 827.64 | 75.81 | 751.83 | 13.1 |
| 1955-56 | 842.60 | 80.86 | 761.74 | 11.8 |
| 1956-57 | — | — | ~541 | 5.9 |

Months of imports are my arithmetic `[W]` (net assets ÷ that year's imports ÷ 12). 1956-57 is derived `[W]`: the
statement stops at 1955-56, and S6's Table 143 records a reserves *decrease* of Rs 221 crore in 1956-57, so
761.74 − 221 ≈ 540.7 crore. S4 Table 14 independently gives the RBI's gold and foreign assets as Rs 7.75 thousand
million (Rs 775 crore) at end-1955 `[S]`, consistent with the statement.

The pattern is the mirror image of Ceylon's: cover is high at the start of the Plan (15.4 months), halves in the
Korean-boom import surge of 1951-52 (8.1), recovers, and collapses again only in the 1956-57 payments crisis (5.9).

### 5d. The import mix

S4, Table 6, India rows, monthly averages in Rs million `[S]`; shares are my arithmetic on the year's total imports
from S4 Table 4 (1951: 712 a month; 1955: 540 a month) `[W]`. India's figures are for the 12 months beginning April
of the year stated (S4's time-reference note) `[S]`, so "1955" is 1955-56.

| Group | 1951 (Rs m/month) | 1951 share | 1955 (Rs m/month) | 1955 share |
|---|---|---|---|---|
| Food and drink | 175.8 | 24.7% | 61.4 | 11.4% |
| Raw materials, mainly unmanufactured | 186.9 | 26.2% | 131.3 | 24.3% |
| — of which cotton, raw and waste | 94.3 | 13.2% | 44.6 | 8.3% |
| — of which mineral oils (fuel) | 53.2 | 7.5% | 46.1 | 8.5% |
| Articles wholly or mainly manufactured | 270.7 | 38.0% | 318.4 | 59.0% |
| — of which machinery | 79.7 | 11.2% | 90.2 | 16.7% |
| — of which transport equipment | 24.4 | 3.4% | 42.5 | 7.9% |
| — of which base metals and manufactures | 33.2 | 4.7% | 62.7 | 11.6% |
| **The three broad groups** | 633.4 | 89.0% | 511.1 | 94.6% |

Machinery plus transport equipment was 14.6 per cent of imports in 1951 and 24.6 per cent in 1955 `[W]`. Textiles are
not a separate import line in S4 for India `[?]`; cloth imports sit inside "articles wholly or mainly manufactured".

### 5e. Money supply and currency share (for comparison with Ceylon)

S4, Table 14, thousand million rupees, end of period `[S]`: India's money supply 18.65 at end-1950 and 19.65 at
end-1955; of which net active currency 12.16 and 13.09, deposit money 6.50 and 6.64.

| | Money supply | Currency share | Money / national income |
|---|---|---|---|
| End-1950 | Rs 1,865 crore | 65.2% | 19.6% |
| End-1955 | Rs 1,965 crore | 66.6% | 19.7% |

Shares and ratios are my arithmetic `[W]` (currency ÷ money supply; money supply ÷ national income of 5b, 1950-51
9,530 crore and 1955-56 9,990 crore). Definitions differ from S8's ("currency with the public" there includes
currency held by banks), which is why this gives 19.6 against 20.3 per cent on the other definition `[C]`.

---

## 6. Travancore-Cochin and Kerala: totals for exports, imports and trade

**Not found** `[?]`. In this task I tried the NCAER *Techno-Economic Survey of Kerala* (1962) — no full text is
online (archive.org returns no copy; the eHRAF page only describes it) — and archive.org's catalogue for a
Travancore-Cochin statistical abstract or trade return (no copy). What the fetched record does offer:

- The 1958-59 Kerala budget speech: "According to the figures for 1955-56 the total value of our export commodities
  was **Rs. 53.09 crore**; of this no less than **Rs. 47.86 crore** was the prices fetched by commercial crops and
  their bye-products", and agricultural production Rs 180 crore, industrial Rs 20 crore, for 1955-56 `[W]` — quoted
  from S7, which reports it as `[S]` from the fetched speech; I did not re-open the speech in this task. Kerala there
  includes Malabar.
- Travancore-Cochin's 1948-49 customs *duties*, not trade values: import duty Rs 18.87 lakh, export duty Rs 52.42 lakh
  `[W]` (S7, §3, from the 1948-49 administration report). Not usable as a trade total.
- Coasting trade and inland trade tables exist in S3 (No. 260-262, "trade registered at the ports in States"), but
  they are by trade block and not by commodity value for Travancore-Cochin in a form the OCR can be trusted for `[?]`.

So the state's trade with the rest of India and abroad remains `[?]`, as S7 already recorded.

## 7. Household saving and deposits

**India.**
- Domestic saving as a per cent of national income: "an increase in the rate of domestic saving from the **current
  level of about 7 per cent** of national income to about 10 per cent in 1960-61" `[S]` (S2, p. 126, the Second Plan
  frame). The same page's table has "Domestic Savings as per cent of National Income: 4.98 / 7.00 / 9.72" and
  "Investment as per cent of National Income: 4.94 / 7.31 / 10.69" for 1950-51, 1955-56 and 1960-61 `[W]` (the header
  row is lost in the OCR; the 7.00 is dated to "current" = 1955-56 by the text).
- These are *total* domestic saving, not the household rate; a household-only rate for the mid-1950s `[?]`.
- Bank deposits over income: scheduled bank gross deposits Rs 877.59 crore in 1950-51 against national income
  Rs 9,530 crore = **9.2 per cent**; Rs 1,016.59 crore in 1955-56 against Rs 9,990 crore = **10.2 per cent** `[W]`
  (my arithmetic on the deposits in S8, §3, and the income above).
- Post-office savings bank balances: Rs 185.06 crore (1950-51) to Rs 293.50 crore (1955-56) `[W]` (S8, §3) — about
  1.9 and 2.9 per cent of national income `[W]`.

**Travancore-Cochin / Kerala.**
- Commercial bank deposits for the state: `[?]` (S8, §1, records that the RBI published no state aggregate for Part B
  states before the mid-1950s and that the secondary estimate of Rs 20-25 crore could not be tied to a primary line).
- Co-operative society deposits in Travancore-Cochin: Rs 1.06 crore (1951-52) and Rs 1.52 crore (1955-56) `[W]`
  (S8, §2). Government and Anchal savings bank deposits: Rs 8.57 crore at integration in 1949 `[W]` (S8, §1).
- State income for Travancore-Cochin, to turn any of these into a ratio: `[?]`.

---

## 8. Targets for the simulated Kerala

Ceylon ranges are 1950-56 (1950-55 where the denominator is national income); India's, 1950-51 to 1956-57. All are
read off the tables above.

| Quantity | Ceylon, 1950-56 | India, 1950-57 | Better guide, and why |
|---|---|---|---|
| Exports / national income | 34.0-42.2% | 5.1-7.3% | **Ceylon.** A small open economy whose exports are a third to two-fifths of income; India is a continental economy at a twentieth. |
| Imports / national income | 28.2-38.5% | 5.6-9.7% | **Ceylon**, for the same reason, and because almost all its imports were goods it could not make. |
| Trade balance / national income | -4.5% to +10.3% | -4.1% to 0.0% | **Ceylon.** It shows the commodity-cycle swing (+10% in the Korean boom, −4.5% after it) that a commodity exporter on a currency board must reproduce; India's balance is small and negative throughout. |
| Import mix: food | 41-44% | 11-25% | **Ceylon.** A rice-importing economy, like Kerala; India was near self-sufficient in food except in the 1951 shortage. |
| Import mix: textiles | 9-14% | not separable | **Ceylon.** India's cloth imports were small and are not a separate line in the source. |
| Import mix: petroleum and fuel | 8-10% | 7.5-8.5% | Either; the two agree closely. |
| Import mix: machinery + transport equipment | 10-11.5% | 14.6-24.6% | **India**, for the investment-goods share: Ceylon's import of capital goods was small. Use the Ceylon total and India's split. |
| Import mix: other (incl. other manufactures) | 16-18% | about 20-30% (remainder) | **Ceylon.** |
| Reserves / imports (months) | 4.0-10.3 (official), 4.5-11.1 (all external assets) | 5.9-15.4 | **Ceylon.** A currency board holds the monetary authority's assets, not the commercial banks'; the 4-10 month band around a commodity cycle is the shape to match. |
| Money supply / national income | 18.7-23.7% | 19.6-19.7% | Either on the level (they agree); **Ceylon** on the cycle — money moves with reserves and export prices. |
| Currency share of money supply | 35.6-40.6% | 65-67% | **Ceylon.** A monetised plantation economy with a dense network of small banks; India's note-heavy money stock is the outlier, not the model. |

Two cautions for the build:
- The Ceylon numbers are **customs** values (f.o.b./c.i.f.) while the Indian ones are **BoP** values; a simulation
  that posts exports and imports should be compared with the Ceylon customs series, not a BoP series.
- Ceylon's denominator here is **national income at factor cost** (S4). On a GNP-at-market-prices basis every ratio
  falls by about 6 per cent (5,172 against 5,514 for 1955). Say which one the test uses.

---

## 9. What was not found, and what could not be opened

`[?]` Ceylon's national income at factor cost for 1956 (S4 stops at 1955; only GNP at market prices, S5, exists).
`[?]` Rice, flour and sugar as separate import lines for Ceylon; only "cereals and cereal preparations".
`[?]` Ceylon's import mix for 1950 and 1956 (S4 has 1948, 1951-55 and quarters only).
`[?]` India's textiles as a separate import line.
`[?]` India's foreign exchange reserves at end-1956-57 from a primary table (only the derived Rs 541 crore above).
`[?]` Any total for Travancore-Cochin's or Kerala's exports, imports or trade with the rest of India, 1950-57.
`[?]` A household (as against total) saving rate for India in the mid-1950s.
`[?]` Commercial bank deposits for Travancore-Cochin, and a state income to divide them by.

Sources not opened: NCAER *Techno-Economic Survey of Kerala* (1962) — not online; unescap.org's ECAFE 1956 PDF
(403); the RBI Handbook XLSX files (bot challenge); the CBSL 1950, 1951, 1953, 1954, 1955 annual reports (not in
the archive); IMF *International Financial Statistics* (not attempted — S1, S2 and S4 covered every series asked for).
