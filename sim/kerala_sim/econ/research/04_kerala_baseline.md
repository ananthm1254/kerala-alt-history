# 04 — Real Kerala economy 1947–2026: backtest baseline and sovereignty channels

Research stream 4 for the economic engine (`sim/kerala_sim/econ`). Part A lists the structural facts about **real** Kerala that a backtest has to reproduce, plus Sri Lanka as the out-of-sample comparator. Part B reasons from the approved canon in `state/world-state.md` (states at independence and at 1 January 1949) about what sovereignty changes, and puts a number on each channel where a real analogue exists.

**Rules used.** Every figure comes from a source I opened in this session, and the source is named next to it. Where the extraction was garbled (multi-column PDFs) and I had to realign columns, the figure is graded B or C and the realignment is explained. Figures I could not find are listed as **GAP**, not filled in. The machine-readable targets are in `04_backtest_targets.csv` (quality A = official table read cleanly; B = official or academic source with a realignment or second-hand quote; C = press, advocacy or an ambiguous table).

**Main sources** (short names used below):
- **ER2023-II**: Kerala State Planning Board, *Economic Review 2023*, Vol. II (statistical appendix), January 2024.
- **UoC**: University of Calicut SDE, *Kerala Economy* study material (2011 admission). It compiles DES and Economic Review tables from 1950-51 to 2011-12. It is secondary, so tables are B grade.
- **RBI-HBS**: RBI, *Handbook of Statistics on Indian States 2024-25* (11 Dec 2025), tables 8, 9, 19, 20, 25, 29, 33, 37, 49, 108, 168 and 176.
- **KMS2023**: GIFT/IIMAD, *Kerala Migration Survey 2023* (released 14 Jun 2024). The PDF is marked "draft, not to be quoted", so these figures are B grade.
- **NIPFP-SFS**: NIPFP, *State Fiscal Studies: Kerala* (c.1998), Table 2.1, sourced from CAG.
- **NIPFP-Ch9**: Ramalingom Aiyar and Kurup, "State Finances in Kerala", ch. 9 of NIPFP *State Finances in India* (c.1991), tables 9.3–9.15.
- **Prakash-CBS**: B. A. Prakash, *Public Expenditure in Kerala*, Centre for Budget Studies, CUSAT, 7 Mar 2019 (CAG and budget data).
- **EAC-PM**: EAC-PM Working Paper 31/2024, *Relative Economic Performance of Indian States 1960-61 to 2023-24*, Tables 3–4.
- **Nair1999**: P. R. Gopinathan Nair, "Return of Overseas Contract Workers … in Kerala", *International Migration* (IOM, 1999).
- **CBSL-Box**: Central Bank of Sri Lanka, *Annual Report 2021*, Box 1, Table B1.1.
- **CBSL-60**: CBSL, *60th anniversary: recent trends in the emerging economy of Sri Lanka* (2010).
- **WB-API**: World Bank WDI via api.worldbank.org, pulled 21 Oct 2026 (growth NY.GDP.MKTP.KD.ZG, remittances BX.TRF.PWKR.DT.GD.ZS, military MS.MIL.XPND.GD.ZS, GDP per head NY.GDP.PCAP.CD).

---

## PART A — Real Kerala 1947–2026

### A1. Structure of output

**A1.1 Three-sector shares of GSDP, long series**

Two secondary compilations of the same DES and Economic Review data disagree for 1960-61 and 1970-71. The UoC table (DES, constant prices) has primary at 56.0% in 1960-61. The Wikipedia table (citing ER 2016/2020) has 52.2%. Its 1980-81 and 1990-91 figures are rounded to whole numbers, and its 2000-01 and 2009-10 rows mix price bases, so I treat it as C grade.

| Year | Primary | Secondary | Tertiary | Basis and source | Grade |
|---|---|---|---|---|---|
| 1960-61 | 56.0 | 15.2 | 28.8 | constant prices, DES via UoC Table 1.1 | B |
| 1960-61 | 52.2 | 14.7 | 33.1 | constant prices (ER 2016/2020) via Wikipedia | C |
| 1970-71 | 49.4 | 16.3 | 34.2 | UoC Table 1.1 | B |
| 1980-81 | 39.2 | 24.4 | 36.4 | UoC Table 1.1 | B |
| 1993-94 | 32.2 | 20.3 | 47.5 | UoC Table 1.1 | B |
| 2000-01 | 25.3 | 19.5 | 55.2 | UoC Table 1.1 | B |
| 2009-10 | 12.0 | 20.7 | 67.3 | UoC Table 1.1 (1999-2000 base; the base change accounts for part of the fall) | B |
| 2011-12 | 9.5 | 20.2 | 70.3 | UoC Table 1.1 (2004-05 base) | B |
| 2011-12 | 15.2 | 27.4 | 57.5 | **current prices, 2011-12 base GSVA**, ER2023-II App. 1.1.10 (my shares) | A |
| 2019-20 | 11.5 | 23.3 | 65.2 | current prices, ER2023-II App. 1.1.7 | A |
| 2020-21 | 12.9 | 24.6 | 62.5 | current prices, ER2023-II App. 1.1.7 | A |
| 2022-23 | 10.7 | 25.2 | 64.1 | current prices, ER2023-II App. 1.1.7 | A |
| 2022-23 | 9.0 (agri & allied) | 28.4 | 62.6 | ER 2024 as reported by Onmanorama (2 Feb 2024); price basis not stated | C |

**Engine note.** The jump between the 2004-05 and 2011-12 series is a statistical artefact. The 2011-12 base moved construction and some services into the secondary sector. Calibrate on one series at a time and treat the base change as a break.

**A1.2 Finer split of GSVA at current prices (2011-12 base), ER2023-II App. 1.1.7 and 1.1.10**

| Activity | 2011-12 | 2019-20 | 2020-21 | 2022-23 |
|---|---|---|---|---|
| Agriculture, forestry and fishing | 14.39 | 11.16 | 12.50 | 10.39 |
| — crops | 8.64 | 4.28 | 4.81 | 3.94 |
| — livestock | 3.35 | 3.34 | 3.80 | 2.87 |
| — forestry and logging | 1.28 | 2.10 | 2.34 | 1.84 |
| — fishing and aquaculture | 1.12 | 1.45 | 1.56 | 1.74 |
| Mining and quarrying | 0.81 | 0.33 | 0.35 | 0.30 |
| Manufacturing | 10.17 | 9.23 | 9.79 | 9.51 |
| Electricity, gas, water | 1.39 | 1.45 | 1.67 | 1.85 |
| Construction | 15.79 | 12.62 | 13.17 | 13.82 |
| Trade, repair, hotels, restaurants | 15.82 | 20.83 | 17.23 | 18.26 |
| Transport, storage, communication | 8.32 | 6.85 | 6.16 | 6.64 |
| Financial services | 4.25 | 4.77 | 5.28 | 4.75 |
| Real estate, dwellings, professional services | 12.55 | 16.38 | 18.17 | 16.99 |
| Public administration | 4.71 | 3.66 | 3.61 | 3.94 |
| Other services | 11.79 | 12.71 | 12.06 | 13.55 |
| **Total GSVA (Rs lakh)** | 33,629,310 | 73,019,294 | 68,579,334 | 92,518,394 |

The 2022-23 row in the ER PDF extracts with the values offset by one line. I realigned it so that the components sum to the stated sector totals (secondary 23,301,933 = 25.19%).

RBI-HBS gives later current-price GSVA for 2023-24: total Rs 10,13,79,261 lakh; crops 3.67%, manufacturing 9.12%, construction 13.46%, services 66.41%. Manufacturing (about 9–10%) and construction (13–16%) have been stable for over a decade. Crops collapsed from 8.6% to 3.7%.

Older single figures:
- Manufacturing share of SDP was 12.25% in 1960-61, 12.45% in 1970-71 and 15.44% in 1989-90 (CUSAT thesis Dyuthi-T0112, quoted in search; B).
- The 1961-62 budget speech gave agricultural income as 47.5% of Kerala's income, against 45.2% for India (niyamasabha budget speech; B).

**A1.3 Workforce by sector — GAP.** I could not retrieve Kerala's census (1961–2011) or PLFS industry distribution in this session. The search results had the table titles but not the values. Things I did read:
- The worker share of population fell from 33.31% in 1961 to 28.91% in 1971, partly because the 1971 census changed its definition of a worker (Census 1971 paper; B).
- Kerala's worker-population ratio (15+) rose from 41.2 (2017-18) to 50.5 (2022-23) (Rajya Sabha annexure via search; B).
- Total workforce about 83 lakh, of whom 19 lakh women (UoC, c.2011; C).
- Organised-sector employment was 11.11 lakh in March 2010 and 10.88 lakh in March 2011 (UoC; B).

*Next step:* pull Census tables B-4 for 1991/2001/2011 and the C-series for 1961/1971, and PLFS annual report Table 41 (Kerala).

### A2. Growth by decade and income relative to India

**A2.1 Real SDP growth.** All from UoC tables 1.3, 1.4 and 1.7, which compile Economic Review data.

| Period | SDP growth % a year | Per-capita growth % a year | How derived |
|---|---|---|---|
| 1950-51 to 1960-61 | 2.61 | 0.48 | my CAGR on SDP 334 → 432 crore and PCI 247 → 259 (1960-61 prices) |
| 1960-61 to 1970-71 | 3.83 | 1.41 | 432 → 629; PCI 259 → 298 |
| 1970-71 to 1980-81 | 2.28 | 0.45 | 1,254.64 → 1,571.33; PCI 594 → 621 (1970-71 prices) |
| 1970s trend (UoC Table 1.4) | 1.97 | — | quoted, "at 1980-81 prices" |
| 1980-81 to 1990-91 | 3.25 | 1.87 | 3,822.73 → 5,262.34; PCI 1,508 → 1,815 (1980-81 prices) |
| 1980s trend (UoC Table 1.4) | 2.87 | — | quoted |
| 1990s trend (UoC Table 1.4) | 6.12 | — | quoted, "1990-91 to 99-00" |
| 1993-94 to 2000-01 | 5.0 | — | 23,851 → 33,565 (1993-94 prices) |
| 2000-01 to 2004-05 | 7.0 | — | 64,818 → 84,951 (1999-2000 prices) |
| 2011-12 to 2019-20 | — | 5.30 | RBI-HBS Table 20, per-capita NSDP 97,912 → 147,951 (2011-12 prices) |
| 2019-20 to 2020-21 | — | −10.4 | 147,951 → 132,531 (COVID) |
| 2011-12 to 2023-24 | — | 4.48 | → 165,587 |

Recent single years:
- GSVA growth at 2011-12 prices was 6.34% in 2023-24 and 6.59% in 2024-25 (ER 2025 via newkerala; C).
- GSDP growth at 2004-05 prices was 8.05% in 2010-11 and 9.51% in 2011-12 (UoC Table 1.5).
- The 1964-65 budget speech: state income +3% in 1962-63 (1960-61 prices), per-capita income Rs 297 → Rs 299 (B).

NIPFP-Ch9 says Kerala "had the highest economic growth rate in the country until 1971, but it has fallen behind the national average since then". Nair1999 says agricultural growth in the 1970s and 1980s was "extremely low and in some periods even negative", and "relatively high since the end of the 1980s" because rubber and pepper prices rose. That is the stagnation-then-turnaround the engine must reproduce.

**A2.2 Per-capita NSDP relative to India** (EAC-PM Table 4; extracted in raw mode because the layout extraction misaligned the rows; grade A for the numbers, with the caveat that NSDP excludes remittances):

| 1960-61 | 1970-71 | 1980-81 | 1990-91 | 2000-01 | 2010-11 | 2020-21 | 2023-24 |
|---|---|---|---|---|---|---|---|
| 84.6 | 93.8 | 82.4 | **74.1** | 121.5 | 129.5 | 152.8 | 152.5 |

Kerala's share of all-India GDP was 3.4% (1960-61), 3.8% (1970-71), 3.6% (1980-81), 3.2% (1990-91), 4.1% (2000-01), then 3.8% in 2010-11, 2020-21 and 2023-24 (EAC-PM Table 3).

Cross-checks:
- 1960 per-capita income Rs 265 against India Rs 306 (via search; C).
- A per-capita NSDP comparison at 1980-81 prices put Kerala about 11% below India in 1994-95, ranked 9th among general states (NIPFP document via search; B).
- Kannan and Hari (CDS WP 328, abstract) found that adding remittances ("modified state income") put Kerala's per-capita income 49% above India's by the end of the 1990s (B).

**Backtest target.** Relative income falls from about 0.85 to a trough of about 0.74 in 1990-91, then rises to about 1.5 by 2020. The **canon starts at 1.116 in 1947**, so real Kerala and canon Kerala diverge by about 0.27 on this index at the start of the run. That gap is the alternate-world premise (more modern capital, a state sector, no 1940s famine shock in Malabar, and so on). It is not something the engine should remove by calibration.

### A3. Land reform

| Item | Value | Source | Grade |
|---|---|---|---|
| Stay of Eviction Proceedings Act | 1957 | Wikipedia "Land reform in Kerala" via search | B |
| Kerala Agrarian Relations Bill (K. R. Gouri Amma) | introduced 1957; passed Oct 1960; struck down by the High Court | Wikipedia | B |
| Kerala Land Reforms Act 1963 | enforced April 1964; large transfers happened between enactment and enforcement | CPPR WP (2026) citing Oommen 1994 | B |
| Land transfers to evade the law, 1957–66 | more than 0.4 million acres | CPPR citing Radhakrishnan 1981 | B |
| Surplus land assessed as of | 1 April 1964 | CPPR | B |
| KLR (Amendment) Act 1969 | the law in force since then; ownership of all leased land vested in government | CPPR | B |
| Kudikidappukar (hutment dwellers) freed | "three lakh", with 1/10 acre homesteads | CPPR citing Oommen 1994: 122 | B |
| Homestead rights, 1957–96 | about 528,000 households | Studocu summary via search | C |
| Land transferred to households | "close to two million acres" to 1.3 million households | ResearchGate evaluation, quoting reports | C |
| Kaivasakudiyanmar (tenants) who got jenmavakasam | about 16 lakh of 25 lakh; land tribunals received more than 86 lakh applications | UoC | C |
| Ceiling | 5 standard acres (adult unmarried person, or family of 2–5) plus 1 per extra member; companies 10; in effect 12–15 ordinary acres | UoC; CPPR | B |
| Surplus land, cumulative to March 1997 | declared 137,692 acres; taken over 94,800; **distributed 64,253** | Lok Sabha reply (eparlib) via search | B |
| Who got the redistributed land (Herring 1983) | holders under 5 acres (84.2% of households) got 36.2%; the smallest 16.6% got 0.9%; the 15.8% above 5 acres got 63.8% | CPPR | B |
| Rice output around implementation | 12.98 lakh t (1970-71), 13.52 (1971-72), 13.76 (1972-73), 12.57 (1973-74), 13.31 (1975-76), 12.54 (1976-77) | CPPR citing Radhakrishnan 1981 | B |
| Operational holdings, 1966-67 | 60% under 1 acre; mean one-third acre | CPPR | B |

The effective date of 1 January 1970 is widely cited, but I did not confirm it in a source I opened: **unverified**.

**Engine reading.** The tenancy and homestead reform moved ownership on a very large scale (millions of acres). Ceiling redistribution was small (about 64,000 acres distributed in 27 years) and went mainly to the upper half of the peasantry. Rice output stayed flat at about 13 lakh t through the reform. The canon's Malabar and Canara Tenancy Act (Mar 1948) starts the same process about 20 years earlier.

### A4. The Gulf boom: emigrants and remittances

**A4.1 Emigrant stock (Kerala Migration Surveys)** — KMS2023 Table 3.1 (emigrants), Table 4.1 (returnees):

| KMS year | Emigrants | Change | Return emigrants |
|---|---|---|---|
| 1998 | 1,361,919 | — | 739,245 |
| 2003 | 1,838,478 | +35.0% | 893,942 |
| 2008 | 2,193,412 | +19.3% | 1,157,127 |
| 2011 | 2.28 million (Oman Daily Observer, 2012, reporting KMS 2011; C) | | 1.15 million |
| 2013 | **2,400,375** (peak) | +9.4% | 1,252,471 |
| 2016 | about 2.27 million (implied: 2018 was 1.49 lakh below 2016; TNM; C) | | |
| 2018 | 2,121,887 | −11.6% | 1,294,796 |
| 2023 | 2,154,275 (KMS text rounds to 2.2 M) | +1.5% | 1,790,758 |

Other 2023 figures:
- GCC share of emigrants fell from 89.2% (2018) to 80.5% (2023).
- Student emigrants rose from 129,763 (2018) to about 250,000 (2023), 11.3% of all emigrants.
- Women were 15.8% of emigrants in 2018 and 19.1% in 2023.
- Non-resident Keralites (emigrants plus returnees) rose from 3.41 M (2018) to 4 M (2023).

Before the surveys (Nair1999):
- Mass contract emigration began "in the early 1970s" after the 1973 oil price rise.
- A 1987 state survey counted 86,500 returnees over 1975–87, and a 1992-93 survey 124,000 by end-1992. Nair calls both "gross under-estimates" and puts the likely stock at about 500,000.
- A **Government of Kerala 1997 guesstimate** put Keralites in the Gulf at 1.6 million out of 2.85 million Indians: Saudi Arabia 800k, UAE 350k, Kuwait 125k, Bahrain 125k, Oman 100k, Qatar 100k.
- Rough estimates elsewhere (via search; C): Keralites in Kuwait rose from 500–600 in 1948 to about 3 lakh by 1972; in Oman from 20,000 in 1974 to nearly 1 lakh by 1998.

**A4.2 Shocks**

| Shock | Size | Source |
|---|---|---|
| Kuwait, Aug 1990 | "nearly 80,000 persons from Kerala" repatriated | Nair1999 (B) |
| 2008 crisis | total remittances still rose from 43,288 (2008) to 49,695 crore (2011) | KMS2023 Table 5.3 |
| Saudi nitaqat (2011–13), "nationalisation policies" | emigrant stock fell 2.78 lakh (−11.6%) between 2013 and 2018 | KMS2023 |
| COVID 2020–21 | 1.4 million NRKs returned (Kerala budget speech, 11 Mar 2022, quoted in KMS2023); returnee stock +495,962 (+38.3%) between 2018 and 2023, 18.4% citing job loss | KMS2023 (B) |

**A4.3 Remittances.** KMS2023 Table 5.2 (survey years) and Table 5.1 (annual, from RBI NRI-deposit and inward-remittance data):

| Year | Remittances (Rs crore) | % of NSDP | Ratio to state revenue receipts |
|---|---|---|---|
| 1998 | 13,652 | 25.5 | 1.9 |
| 2003 | 18,465 | 22.0 | 1.7 |
| 2008 | 43,288 | 30.7 | 1.7 |
| 2013 | 71,142 | 19.2 | 1.4 |
| 2018 | 85,092 | 13.5 | 1.0 |
| 2023 | 216,893 | 23.2 | 1.6 |

Annual series (Rs crore), Kerala against India (KMS2023 Table 5.1; columns realigned by count, with checks at 2017-18 = 85,092 and 2023-24 = 216,893):

| Year | Kerala | India | Year | Kerala | India |
|---|---|---|---|---|---|
| 2000-01 | 11,712 | 58,855 | 2012-13 | 64,090 | 396,600 |
| 2001-02 | 13,601 | 68,071 | 2013-14 | 70,857 | 412,360 |
| 2002-03 | 16,053 | 76,155 | 2014-15 | 65,650 | 436,418 |
| 2003-04 | 19,299 | 96,494 | 2015-16 | 67,031 | 440,950 |
| 2004-05 | 17,001 | 84,247 | 2016-17 | 69,170 | 429,453 |
| 2005-06 | 18,562 | 97,955 | 2017-18 | 85,092 | 447,850 |
| 2006-07 | 23,763 | 128,310 | 2018-19 | 114,506 | 553,000 |
| 2007-08 | 25,578 | 149,403 | 2019-20 | 121,433 | 601,241 |
| 2008-09 | 40,411 | 229,479 | 2020-21 | 132,891 | 617,882 |
| 2009-10 | 38,093 | 234,560 | 2021-22 | 144,640 | 674,336 |
| 2010-11 | 40,217 | 246,274 | 2022-23 | 190,734 | 907,792 |
| 2011-12 | 48,798 | 301,967 | 2023-24 | 216,893 | 1,038,750 |

Other figures and estimates:
- Kerala's share of India's remittances is about 21% in 2023 (KMS2023), and was below 20% in 2008–16.
- The first estimate of **outward** remittances was Rs 43,378 crore in 2023, about 20% of inward.
- Household remittances were Rs 37,058 crore in 2023. Remittances per emigrant household were Rs 96,185 (2018) and Rs 223,729 (2023). The share of households receiving remittances fell from 16% to 12%.
- Kannan and Hari (CDS WP 328, abstract): remittances were 17% of state income in 1991-92 and 24% in 1997-98, averaging 22% in the late 1990s. The year-by-year 1972–2000 series and their 1972–2020 IJLE update (vol. 63(4), 2020) were not accessible (paywall): **GAP for 1972–1997 annual remittances**.
- NRI deposits in Kerala were Rs 18,724 crore (2000-01) and Rs 240,975 crore (2023-24) (KMS2023 Table 5.1).
- Nair1999: NRI deposits were 40–45% of bank deposits in Kerala in the late 1990s. The credit-deposit ratio fell from 63% (1984-85) to 45% (Sep 1997).

### A5. Educated unemployment

**A5.1 Usual-status (adjusted) unemployment, per 1,000** (RBI-HBS tables 8–9; NSS up to 2011-12, PLFS from 2017-18; grade A):

| | 1993-94 | 1999-00 | 2004-05 | 2009-10 | 2011-12 | 2017-18 | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Kerala rural, all | 69 | 82 | 107 | 75 | 68 | 100 | 84 | 97 | 89 | 90 | 65 | 76 |
| India rural, all | 12 | 15 | 17 | 16 | 17 | 53 | 50 | 40 | 33 | 33 | 24 | 25 |
| Kerala urban, all | 103 | 102 | 156 | 73 | 61 | 132 | 97 | 104 | 116 | 103 | 76 | 67 |
| India urban, all | 45 | 47 | 45 | 34 | 34 | 78 | 77 | 70 | 67 | 63 | 54 | 51 |
| Kerala rural, women | 97 | 130 | 201 | 161 | 142 | 196 | 156 | 138 | 134 | 124 | 92 | 121 |
| Kerala urban, women | 187 | 200 | 334 | 168 | 139 | 275 | 188 | 167 | 173 | 150 | 129 | 109 |
| Kerala rural, men | 55 | 57 | 51 | 32 | 31 | 59 | 47 | 73 | 64 | 69 | 47 | 46 |
| Kerala urban, men | 66 | 56 | 62 | 29 | 27 | 66 | 52 | 75 | 87 | 79 | 48 | 42 |

Other unemployment figures:
- PLFS 15+ (ps+ss), all persons: 11.4% (2017-18, Rajya Sabha annexure; B); 7.0% in 2022-23 (men 4.8, women 10.7; rural 6.5, urban 7.6) (ER2023-II App. 7.2.1, A); 7.2% in 2023-24 (secondary; C).
- NSS 66th round (2009-10): Kerala 16.7% against India 6.6%. This is a different definition from the RBI table (UoC; B).
- NSS 1993-94, current weekly status: rural men 7.1%, rural women 12.9%, urban men 9.3%, urban women 22.2% (UoC).
- Youth unemployment: Kerala topped the PLFS quarterly youth rates (Q4 FY24, press). One report puts it at 40.5% (TNM; C). Earlier rounds before 1993-94 (27th, 32nd, 38th, 43rd): **GAP**.
- 1962: about 7.6 lakh unemployed (1962 Economic Review, via search; C).

**A5.2 Live register of employment exchanges**

| Date | Job seekers on the register | Source |
|---|---|---|
| 2005 | 35 lakh | UoC (B) |
| 2007 | 39.88 lakh | UoC |
| 2008 | 41.44 lakh | UoC |
| 30 Jun 2010 | **43.28 lakh** (25.47 lakh women) | UoC, Employment Directorate |
| 2019 | 37.5 lakh (23.70 lakh women) | TNM (C) |
| 31 Jul 2020 | 34.3 lakh | press (C) |
| 31 Aug 2025 | 22.98 lakh | ER 2025 via Onmanorama (C) |

In 2010 Kerala held about 11% of India's 386.5 lakh registrants. The unemployment allowance started in 1982 and had 2.836 lakh beneficiaries by March 2010 (UoC). A 1970s–1990s series is a **GAP**.

### A6. Consumption-led growth

- HCES 2022-23: Kerala had the **highest rural MPCE among major states, Rs 5,924**, against all-India rural Rs 3,773 and urban Rs 6,459. Kerala had the smallest urban-rural gap, 18% (Drishti/MoSPI via search; B). I did not confirm Kerala's urban 2022-23 figure (the Rs 7,078 often quoted is the 2023-24 all-India urban figure with imputation).
- Remittances were 1.6–1.9 times state revenue receipts throughout 1998–2023 (KMS2023 Table 5.2). That gives the scale of the household-income channel, which NSDP misses.
- Earlier NSS MPCE (1972-73 to 2011-12, Kerala against India), the consumption share of GSDP, and Kerala's NSS Gini: **GAP**. All-India Gini for reference: rural 0.266 → 0.237 and urban 0.314 → 0.284 from 2022-23 to 2023-24 (MoSPI HCES press note via search; B).

### A7. Fishing

- **Indo-Norwegian Project**, established at **Neendakara in 1953**, introduced mechanised boats, improved gear, ice and freezing; it moved to Ernakulam (fisheries only) in **1961** (keralamuseum.org; B).
- Before about 1960 the marine sector was non-mechanised (dugouts, plank boats), fishing within 5–6 miles of shore (same source).
- Dates of trawler, purse-seine and ring-seine introduction (commonly given as 1960s, late 1970s and 1980s): **unverified, GAP**.

Fish production (ER2023-II App. 3.4.3, lakh tonnes):

| Year | Kerala marine | Kerala inland | Kerala total | India total |
|---|---|---|---|---|
| 2017-18 | 4.84 | 1.89 | 6.73 | 125.9 |
| 2018-19 | 6.10 | 1.92 | 8.02 | 135.73 |
| 2019-20 | 4.75 | 2.05 | 6.80 | 141.64 |
| 2020-21 | 3.90 | 2.05 | 5.95 | 147.3 |
| 2021-22 | 6.01 | 2.25 | 8.26 | 162.48 |
| 2022-23 | 6.91 | 2.29 | 9.20 | — |

Other years:
- Marine yield 6.08 lakh t in 2003-04 and an estimated 6.68 lakh t in 1999-2000 (Wikipedia; C).
- CMFRI: 5.44 lakh t (2020), 6.10 lakh t (2024), 6.24 lakh t (2025) (CMFRI-based reports; B). These are calendar years, so they differ from the state's fiscal-year figures.

**Oil sardine (Kerala):**
- 3.99 lakh t in 2012, the peak (Deccan Chronicle/CMFRI; B).
- About 45,000 t in 2016 and 44,320 t in 2019 (B).
- ER2023-II App. 3.4.2: 44,499 t (2019-20), **6,762 t (2020-21)**, 12,340 t (2021-22), 136,946 t (2022-23).
- About 3,000 t in calendar 2021, then about 1.4 lakh t in 2023 (Mongabay; B).
- The 1994 collapse: **GAP**.
- Causes cited: El Niño warming and catching of juveniles.

### A8. Plantations and commodity prices

- Natural rubber price, Kottayam RSS-4, Rs per 100 kg (ER2023-II App. 3.1.15): 20,805 (2011-12, the peak year) → 17,682 → 16,602 → 13,257 → **11,306 (2015-16 trough)** → 13,549 → 12,980 → 12,595 → 13,522 → 14,185 → 17,101 (2021-22) → 15,652 (2022-23). Bangkok RSS-3 moved alongside, from 20,915 to 9,636 to 14,515.
- Rubber imports were 214,433 t of natural rubber in 2011-12 and 528,677 t in 2022-23 (Rubber Board via ER).
- 2022-23 (ER2023-II App. 3.1.13):
  - Rubber: area 549,780 ha, production 599,375 t (Rubber Board provisional).
  - Tea: 35,651 ha, 65,980 t.
  - Coffee: 85,957 ha, 72,425 t.
  - Cardamom: 40,345 ha, 22,165 t.
- Kerala tea was 61.5 M kg in 2011-12 (5.51% of India); the Cochin auction price was Rs 70.03/kg (2011-12 row; B).
- Kerala's share of national output in 2015 (Wikipedia citing MoSPI; C): rubber 84.1%, cardamom 70.2%, pepper 64.8%, coconut 35.8%. Kerala's share of national coconut output was about 70% in 1960-61 and 42% in 2011-12.
- Kerala's share of India's cashew area fell from 23% (1987-88) to 5.4% (UoC; B).
- Pepper crash: from about Rs 27,000 per quintal (1997) to about Rs 5,000–5,400 per quintal by about 2004 (India Together, CorpWatch; C). The OUP chapter on the agrarian crisis cites trade liberalisation, "particularly the free trade agreement with Sri Lanka", alongside falling coffee, tea and cardamom prices (B).
- Cardamom and coffee price series for 2000–2004: **GAP**.
- Rice area was 197,277 ha in 2012-13 and 190,171 ha in 2022-23; production was 508,299 t and 592,684 t; yield was 2,577 and 3,117 kg/ha against India's 2,462 kg/ha in 2012-13 (ER2023-II App. 3.1.5, A). Rice was over 1 Mt in 1960-61 (Wikipedia; C) and 12.98 lakh t in 1970-71 (CPPR; B).

### A9. Traditional industries

| Industry | Data point | Source | Grade |
|---|---|---|---|
| Coir | about 380,000 workers (1988 survey) → about 160,000 (2008 CSES study); about 200 days of work a year | Mint/CSES (2008) | B |
| Cashew | KSCDC (30 factories) and CAPEX together run 40 units with about 17,000 workers; KSCDC has made losses since 1974; 840 registered factories, almost all in Kollam; 1.5–2.5 lakh workers (conflicting); "over 80%" of units shut in two years (c.2017–19), leaving 0.35 M people jobless | Wikipedia, DownToEarth, Deccan Chronicle | C |
| Cashew | the 1960s labour reforms and minimum wages pushed processing to neighbouring states | Wikipedia "Cashew business in Kollam" | C |
| Handloom, Dinesh Beedi, tiles | **GAP** (no figures found) | — | — |

### A10. IT

- Technopark was conceived in March 1990 under Electronics Technology Parks Kerala; the foundation stone was laid in 1991 and the park was dedicated in Nov 1995 (Technopark documents and Wikipedia via search; B).
- Infopark's founding year of 2004 was **not confirmed**.

Technopark (ER2023-II App. 5.1.2; columns realigned):

| Year | Companies | Exports (Rs crore) | Employees |
|---|---|---|---|
| 2016-17 | 370 | 5,000 | 51,860 |
| 2017-18 | 400 | 6,450 | 56,000 |
| 2018-19 | 410 | 7,000 | 60,000 |
| 2019-20 | 450 | 7,890 | 62,000 |
| 2020-21 | 460 | 8,501 | 63,000 |
| 2021-22 | 465 | 9,775 | 64,000 |
| 2022-23 | 479 | 11,630 | 70,600 |

- Infopark (31 Aug 2023): 580 companies and 67,000 employees (ER2023-II App. 5.1.4; B).
- Kerala IT exports rose from Rs 9,753 crore (2016) to **Rs 17,536 crore (2022)** (KeralaIT newsletter, Dec 2022; B). Direct IT-park employment was about 1.10 lakh (C).

### A11. Tourism

- 1986: 95,567 foreign and 10,46,568 domestic tourists (Lok Sabha answer, 29 Dec 1989; OCR noisy, C). Kovalam alone had 44,626 foreign arrivals in 1986 and 39,526 in 1987.
- 2005: more than 300,000 foreign and 6 million domestic tourists, and more than Rs 7,000 crore earnings (minister, Sep 2006; C).
- 2006: 428,534 foreign arrivals.
- 2007: more than 5 lakh foreign arrivals, foreign-exchange earnings Rs 2,640.94 crore, total tourism revenue Rs 11,433 crore (Statistics Book 2007 via search; B).
- Foreign tourist visits (ER2023-II App. 5.3.1): 858,143 (2013), 923,366, 977,479, 1,038,419 (2016), 1,091,870, 1,096,407, **1,189,771 (2019)**, 340,755 (2020), 60,487 (2021), 345,549 (2022).
- Domestic visits: 22.33 M (2014), 31.41 M (2019), 7.17 M (2020), 1.05 M (2021, as printed).

### A12. Public finance (the transfers to be removed)

**A12.1 Central transfers as a share of state revenue expenditure, 1974–90** (NIPFP-Ch9 Table 9.13, A):

| 74-75 | 75-76 | 76-77 | 77-78 | 78-79 | 79-80 | 80-81 | 81-82 | 82-83 | 83-84 | 84-85 | 85-86 | 86-87 | 87-88 | 88-89 | 89-90 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 37.85 | 36.34 | 33.93 | 36.30 | 36.74 | 33.52 | 30.39 | 32.32 | 32.57 | 33.17 | 32.48 | 34.46 | 31.72 | 26.30 | 30.30 | 30.30 |

The all-states average was 37–45% over the same years. Kerala was always below average.

Other figures from NIPFP-Ch9:
- Total revenue receipts were Rs 288 crore (1974-75) and Rs 2,077 crore (1989-90).
- Own tax revenue as a share of SDP rose from 5.9% (1974-75) to 7.2, 7.8, 8.5, 9.2, 9.2, 9.4, 10.1 (1981-82), 9.3, 8.9, 9.7, 11.4 (1985-86), 11.1 and 11.4% (1987-88); it was 11.8% in 1989-90 (text).
- Kerala's tax elasticity over 1970-71 to 1985-86 was 2.58, the highest among the southern states.
- Non-tax revenue fell from 30.9% of own revenue (1974-75) to 14.0% (1989-90).
- The Ninth Finance Commission's grant to Kerala for 1990–95 was Rs 412.54 crore, 2.7% of the all-state total.

**A12.2 State finances as % of GSDP, 1985–97** (NIPFP-SFS Table 2.1, from CAG; columns realigned, B):

| | 1985-86 | 1990-91 | 1996-97 |
|---|---|---|---|
| Revenue receipts | 18.23 | 17.04 | 18.42 |
| Own tax revenue | 9.73 | 9.51 | 11.68 |
| Own non-tax revenue | 1.88 | 1.48 | 1.54 |
| **Central revenue transfers** | **6.62** | **6.06** | **5.19** |
| → share of revenue receipts | 36.3% | 35.6% | 28.2% |
| Revenue expenditure | 19.22 | 20.04 | 20.34 |
| Revenue deficit | 0.99 | 2.99 | 1.93 |
| Fiscal deficit | 4.29 | 5.66 | 4.55 |
| Outstanding debt | 30.84 | 32.74 | 34.23 |

**A12.3 2000s–2020s.**
- Fiscal crisis of 1998–2001: revenue deficit 3.3–5.2% of GSDP, fiscal deficit 4.8–6.6%, debt 25.2–32.9% (White Paper 2001 via Prakash-CBS; B).
- Debt to GSDP: 32.9% (2005-06), 33.5% (2010-11), 24.24% (2011-12, new GSDP base), 30.25% (2016-17), 30.69% (2017-18) (Prakash-CBS Table 3).
- Total outstanding liabilities were Rs 3,60,037 crore at end-March 2022, 38.5% of 2021-22 GSDP by my calculation (RBI-HBS Table 176).
- Government debt was estimated at 36.9% of GSDP in 2023-24 (C).

Revenue receipts and central transfers (ER2023-II App. 1.5.1; my shares):

| Year | Own tax (Rs cr) | Own non-tax | Central taxes and grants | Total revenue receipts | Central share | Central transfers % GSDP |
|---|---|---|---|---|---|---|
| 2010-11 | 21,722 | 1,931 | 7,338 | 30,991 | 23.7% | 2.72 |
| 2015-16 | 38,995 | 8,425 | 21,612 | 69,033 | 31.3% | — |
| 2017-18 | 46,460 | 11,199 | 25,361 | 83,020 | 30.5% | 3.61 |
| 2018-19 | 50,644 | 11,783 | 30,427 | 92,854 | 32.8% | — |
| 2020-21 | 47,661 | 7,327 | 42,629 | 97,617 | 43.7% | 5.52 |
| 2021-22 | 58,341 | 10,463 | 47,837 | 116,640 | 41.0% | 5.12 |
| 2022-23 | 71,968 | 15,118 | 45,639 | 132,725 | 34.4% | 4.36 |
| 2023-24 BE | 81,039 | 17,089 | 37,291 | 135,419 | 27.5% | — |

Other fiscal figures:
- Own tax to GSDP was 7.06% (2011-12) and 6.88% (2022-23), both my calculations. That is below the 1990s level of about 9.5–11.7% (series break; GST since 2017).
- Interest plus pensions were 32.6% (2011-12) and 32.4% (2018-19) of revenue expenditure (App. 1.5.5).
- Salaries jumped from 16% to 38% of [revenue expenditure] between 1998-99 and 1999-2000 (as printed in Prakash-CBS; B).
- Committed spending was about 77% of revenue receipts and interest 20.9% (2026 white-paper reporting; C).
- Lottery gross receipts were Rs 9,034 crore in 2017-18, about 22% of which is net (Prakash-CBS).

**What sovereignty removes:** central revenue transfers of about **6–6.6% of GSDP** (1985–91), 5.2% (1996-97), 2.7% (2010-11) and 4.4–5.5% (2020–23). That is **24–44% of state revenue receipts**, and **30–38% of revenue expenditure in 1974–90**. Sovereignty also gives Kerala the union taxes raised inside its territory (customs, union excise, income and corporation tax, the central half of GST). I did not find that sum in this session (**GAP**). It decides whether independence is net-positive or net-negative fiscally and should be the next research item (source to try: CBDT and CBIC regional collections, Cochin customs zone).

### A13. Prices and food

- Kerala's public distribution system dates from **1 July 1965** (Kerala Civil Supplies Department; B). The Kerala Rationing Order is from 1966. Statutory rationing is "from 1965 onwards" (Lok Sabha debate; B). Rationing was informal before that, with pressure building in 1964 (journal.fi article; C).
- The **canon** keeps wartime rationing continuously from the 1940s (rationing "kept", 1948). That is consistent with the real record that a public food distribution system came out of the 1942–43 crisis and survived the war (indiatogether; C).
- The most economically backward cards today get 30 kg of rice free per month; there were about 15,000 ration dealers around 2004 (C).
- CPI inflation, Kerala against India (RBI-HBS Table 108): 7.3/5.9 (2014-15), 4.2/4.9, 4.3/4.5, 6.0/3.6, 4.9/3.4, 6.1/4.8, 6.0/6.2, 4.2/5.5, 5.8/6.7, 5.0/5.4, 5.9/4.6 (2024-25). Kerala's CPI before 2014: **GAP**.

### A14. Poverty, inequality, HDI

Head-count poverty ratio (Planning Commission via UoC Tables 1.11–1.12; column realigned, B):

| Year (NSS round) | Kerala | India | Method |
|---|---|---|---|
| 1973-74 (27) | 59.79 | 54.88 | Lakdawala |
| 1977-78 (32) | 52.22 | 51.32 | " |
| 1983 (38) | 40.42 | 44.48 | " |
| 1987-88 (43) | 31.79 | 38.86 | " |
| 1993-94 (50) | 25.43 | 35.97 | " |
| 1999-2000 (55) | 12.72 | 26.10 | " |
| 2004-05 (61) | 15.0 | 27.5 | URP |
| 2009-10 (66) | 12.0 | 29.8 | Tendulkar |

Kerala's poverty fell below India's between 1977-78 and 1983. Other estimates:
- Datt and Ravallion put 1983 at 38.82% (poverty line Rs 89 MPCE).
- A 1970-71 estimate of 61.8% falling to 20.9% in 1986-87 is in UoC (source unclear; C).
- The Kerala state poverty line for 2009-10 was Rs 775.30 a month.
- Tendulkar 2011-12 (7.05%, often quoted) is not confirmed: **GAP**.

HDI (NHDR 2001):
- India 0.302 (1981), 0.381 (1991), 0.472 (2001).
- Kerala 0.638 (2001), ranked top in all three years (macroscan/Outlook via search; B).
- Kerala's 1981 and 1991 values were not confirmed: **GAP**.

Kerala Gini: **GAP**.

### A15. Demography

- TFR: about 5.6 in 1951-61 (C); replacement (2.1) reached about 1987–89, with sources differing (B); 2.8 (1981), 1.8 (1991), 1.7 (1994) (Nair IUSSP 2001 table; C); 1.8 (SRS 2013); 1.5 (SRS 2021 and 2023); 1.8 (NFHS-5).
- In 1988: birth rate 19.9 and death rate 6.0; IMR 24 against India's 94; life expectancy 67 for men and 70 for women (NIPFP-Ch9).
- SRS birth rate (RBI-HBS Table 2): 15.2 (2004), 14.8 (2010), 13.2 (2020), 12.3 (2023); India 24.1 → 18.4.
- SRS death rate (RBI-HBS Table 3): 6.1 (2004), 7.0 (2010), 9.0 (2021, COVID), 7.2 (2023). Kerala's death rate overtook India's around 2015–16 because Kerala is older.
- Population: 3,18,41,374 (2001), 3,34,06,061 (2011; decadal growth 4.9%; density 860). The 1991 census provisional figure was 290.11 lakh with a sex ratio of 1,040 (NIPFP-Ch9). Kasaragod (the Kerala part of canon Canara) had 13,07,375 people in 2011.
- Literacy: 47.18% (1951), 55.08, 69.75, 78.85, 89.81, 90.86, 93.91% (2011) (UoC Table 3.1).
- Ageing: about 20% of the population is projected to be aged 60+ in 2026, against about 12% for India (Nair projection; C). The 2011 census 60+ share: **GAP**.

### A16. Sri Lanka 1948–2026 (out-of-sample comparator)

**Growth** (WB-API, real GDP growth; my compound averages; A):

| Period | % a year | Note |
|---|---|---|
| 1948–2008 | 3.2 | CBSL-60, "annual average … since 1948" |
| 1961–1970 | 4.6 | |
| 1971–1977 | 3.7 | closed economy, United Front government |
| 1978 | 5.65 (WB); 8.4 in the year after the reforms (CBSL-60) | Nov 1977 liberalisation |
| 1978–1983 | 5.4 | |
| 1981–1990 | 4.2 | civil war, 1987–89 insurrection; some years below 2% (CBSL-60) |
| 1991–2000 | 5.2 | 2001: −1.55% |
| 2001–2010 | 5.2 | 2005–08 above 6.5% a year (CBSL-60) |
| 2011–2019 | 5.0 | 2012: 8.6% (WB) |
| 2020 / 2022 / 2023 / 2024 | −4.6 / **−7.35** / −2.0 / +5.0 | 2022 default year |

GDP per head (current US$, WB): 146 (1960), 187 (1970), 271 (1980), 491 (1990), 860 (2000), 2,808 (2010), 4,359 (2018), 3,343 (2022), 4,545 (2024).

**IMF programmes** (CBSL-Box Table B1.1; A):

| Facility | Date of arrangement |
|---|---|
| SBA | 15 Jun 1965 |
| SBA | 15 Jun 1966 |
| SBA | 6 May 1968 |
| SBA | 12 Aug 1969 |
| SBA | 18 Mar 1971 |
| SBA | 30 Apr 1974 |
| SBA | 2 Dec 1977 |
| EFF | 1 Jan 1979 (the only fully completed EFF) |
| SBA | 14 Sep 1983 |
| SAF | 9 Mar 1988 |
| ECF/ESAF | 13 Sep 1991 |
| SBA | 20 Apr 2001 |
| ECF + EFF | 18 Apr 2003 |
| SBA | 24 Jul 2009 |
| EFF | 3 Jun 2016 |

That is 16 programmes from 1965 to 2016, with the 2023 EFF as the 17th (LSE blog/Diplomat via search; B). For contrast, India had 7 programmes in 1951–93 (CBSL-Box).

**Default.** On 12 April 2022 the Finance Ministry suspended service on about US$51 bn of external debt, Sri Lanka's first post-independence default; ratings went to restricted default after the 30-day grace period (Daily Mirror, FT.lk, Scroll; B).

**Workers' remittances, % of GDP** (WB-API; A):

| 1975 | 1977 | 1978 | 1980 | 1985 | 1990 | 1995 | 2000 | 2005 | 2010 | 2015 | 2020 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.23 | 0.45 | 1.43 | 3.77 | 4.88 | 4.99 | 6.15 | 6.96 | 8.09 | 7.03 | 8.23 | 8.47 | 5.15 | 7.16 | 6.75 |

Sri Lanka peaks at about 8.5% of GDP. Kerala's peak was about 31% of NSDP (2008), roughly 3.5 times as remittance-dependent.

**Military spending, % of GDP** (WB-API; A):

| | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 | 1995 | 2000 | 2005 | 2009 | 2015 | 2020 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sri Lanka | 1.18 | 0.85 | 0.92 | 0.80 | 0.77 | 3.16 | 2.33 | **5.86** | 5.03 | 2.64 | 3.16 | 2.42 | 1.76 | 1.28 |
| India | 2.00 | 3.87 | 3.19 | 3.53 | 3.13 | 3.57 | 3.15 | 2.58 | 2.95 | 2.91 | — | 2.46 | 2.80 | 2.22 |

**Plantation trajectory.** Garments overtook tea as the top export earner: in 1997 garments earned about Rs 125 bn against tea about Rs 42 bn; in 2002, about Rs 219 bn against about Rs 62 bn (Sri Lanka Customs table via search; B). The tea, rubber and coconut share of exports in the 1950s and 1960s: **GAP** (source to use: CBSL Annual Report statistical appendix). Other Sri Lanka figures (CBSL-60):
- Poverty: 28.8% (1995/96), 22.7% (2002), 15.2% (2006/07), 8.9% (2009/10).
- Public debt peaked at 105.6% of GDP in 2002.
- CCPI inflation averaged about 11.5% from 1978.

---

## PART B — What sovereignty changes (from canon)

Canon baseline (world-state, approved): at independence income per head is **1.116 × India** (Maddison $1,096; Ceylon $1,710). The **state owns 53.5% of modern capital**. Revenue in 1947 was Rs 1,908 lakh, about 8% of output. In 1949 there is free trade with India and **an own tariff on third countries** (Treaty of Friendship), a **Kerala rupee at 1:1 to INR**, Indian notes legal tender until Aug 1950, defence of 6,200 regulars plus 6,200 reservists by Dec 1949 at **Rs 293 lakh a year**, and four divisions (Travancore, Cochin, Malabar, Canara) with **16.71 M people** on 1 Jan 1949.

| # | Sovereignty change | Economic channel | Real-world size, for calibration | Engine handling |
|---|---|---|---|---|
| 1 | **No central transfers** | The revenue budget loses what real Kerala got from Delhi | Real Kerala: 6.62% of GSDP (1985-86), 6.06% (1990-91), 5.19% (1996-97), 2.72% (2010-11), 5.52% (2020-21), 4.36% (2022-23); **24–44% of revenue receipts**; 30–38% of revenue expenditure in 1974–90 (A12) | Set transfers to zero, and **add** the union taxes collected in Kerala territory (customs at Cochin, excise, income tax). That figure is a GAP. Real Kerala ran revenue deficits of 1–5% of GSDP even with the transfers, so a sovereign Kerala at the same spending would need about 6–10% of GSDP in extra revenue or cuts unless the union-tax gain is large. |
| 2 | **Own customs and tariff** (free trade with India, own tariff on others; re-export revenue clause) | Customs revenue on non-Indian imports (rice, fertiliser, machinery, oil); the risk of trade deflection, with Kerala as a back door into India, which the treaty manages through the re-export clause | Canon 1947: customs, excise and stamps were Rs 1,581 lakh of Rs 1,908 lakh revenue (83%). Sri Lanka's analogue: the closed 1970–77 regime grew 3.7% a year against 5.4% in 1978–83 after liberalisation (A16). India's own tariff walls were among the world's highest until 1991, so a lower Kerala tariff than India's would create deflection pressure. | Make the tariff a policy lever with a deflection-leakage parameter tied to India's tariff gap. Customs is the dominant revenue source in the early decades. |
| 3 | **Own defence** | Fiscal cost; crowds out capital spending | Canon: Rs 293 lakh a year at full strength = 12.8% of the ME 1124 revenue budget (Rs 2,290 lakh) and about **1.2% of GDP** (my calculation using revenue ≈ 8% of output). Sri Lanka peacetime 0.77–1.18% (1960–80), war peak 5.86% (1995), 1.28% (2024); India 2.0–3.9% | Canon options 0.5–2% of GDP. Recommended default 1.0–1.3% in peacetime (Sri Lanka 1960s–70s), with a war-shock branch that can reach 3–6%. |
| 4 | **Own currency at 1:1 to INR** | Seigniorage; the monetary policy of a currency board or peg; balance-of-payments constraints now hit Kerala's own reserves (in real life, India pooled them) | Canon: Rs 19.6 crore of Kerala notes in about Rs 49 crore of circulation (Dec 1948). **6 June 1966: INR devalued from 4.76 to 7.50 per US$** (+57.6% in the dollar's rupee price); **July 1991: two steps, about 9% then 11% (about 19% combined)** (press and historical sources via search; B). Sri Lanka needed 16 IMF programmes (1965–2016) and defaulted in 2022, which shows the BoP fragility of a small open economy that has to import food. | Decision points in 1966 and 1991: follow India (keep the peg) or not. With free trade with India, keeping the peg minimises the border friction. A depreciation would raise the rupee cost of rice imports by the full amount, since Kerala imported about 0.47 Mt of rice in 1948 in canon. Remittances in convertible currency (from the 1970s) strengthen Kerala's reserves far more than Sri Lanka's (A4 against A16). |
| 5 | **India as a foreign partner; border effect** | Even with free trade, a sovereign border reduces trade (standards, transport, capital controls, labour mobility). Labour migration to India becomes international migration. | South Asian intra-regional trade is about 5% of total trade (World Bank, *A Glass Half Full*, 2018). For an Indian firm, trading with Bangladesh is about 15–20% costlier than with Brazil or Germany. India–Bangladesh trade is about 10% of Bangladesh's trade and 1% of India's. No McCallum-style estimate for India was found (GAP). The 2000s Indo-Sri Lanka FTA is cited as a cause of Kerala's pepper crash (A8), which shows that trade agreements can hurt Kerala's crop producers. | Use a border-effect multiplier on Kerala–India trade, between 1 (no effect) and the South Asian level. Default: start low (the treaty, no passports, rupee parity) and let it rise when relations sour. |
| 6 | **Four divisions incl. Canara and Kanyakumari/Shenkottai** | A larger territory adds a Tulu/Kannada/Konkani-speaking commercial belt (Mangalore port, Udupi banking) and Tamil-majority taluks; land-reform and language effects | Kasaragod alone had 13.07 lakh people in 2011 (A15). Dakshina Kannada and Udupi data were not gathered here (GAP). Canon: Canara 1.43 M of 16.31 M in 1948 (8.8%), and identity 0.51 against 0.99 statewide. | Give the divisions separate productivity and remittance parameters. Real-Kerala targets apply to Travancore, Cochin and Malabar, not to Canara. |
| 7 | **Large state sector (53.5% of modern capital)** | Public enterprise drives investment and dividends but can turn into a fiscal drag (real KSCDC losses since 1974; real Kerala's non-tax revenue fell from 30.9% to 14% of own revenue, 1974–90) | Canon 1947: state enterprises gave Rs 61 lakh of revenue (3.2%) | Return on state capital as an explicit parameter that drifts down under soft budgets; privatisation and nationalisation as policy levers. |
| 8 | **Higher starting income (1.116 × India)** | The run starts 0.27 above real Kerala's 1960-61 relative position (0.846). Convergence or divergence is set by investment, education returns, remittances and terms of trade. | Real path in A2.2: about 0.85–0.94 in the 1960s–70s, trough 0.74 in 1990-91, 1.22 in 2000-01, about 1.53 in 2020s | The backtest should match real Kerala's **growth rates and turning points** from real 1956 initial conditions, not its levels. Then apply the canon's initial conditions. |
| 9 | **Land reform 20 years earlier** (Malabar and Canara Tenancy Act, Mar 1948) | Earlier tenure security; the jenmi income shock arrives sooner; flat rice output was the real outcome | Real rice output stayed at about 12.5–13.8 lakh t through 1970–77 despite reform (A3) | Do not assume that tenancy reform alone raises yields. Real Kerala does not support it. |
| 10 | **Gulf emigration as a foreign country** | Kerala negotiates its own labour agreements with GCC states and its own emigration checks. It can exempt its citizens from India's ECR regime, or not. | Real stock rose to 1.36 M (1998) and 2.40 M (2013); remittances 22–31% of NSDP in 1998–2008 (A4) | Remittance module driven by the oil price, Gulf GDP and GCC nationalisation shocks (1990 Kuwait: about 80,000 returned; 2013–18 nitaqat: −2.78 lakh; 2020 COVID: 1.4 M returned). A sovereign Kerala with UN and GCC ties could get somewhat better access, but that is canon and should be proposed, not assumed. |

**Gaps that matter most for Part B**, in priority order:
1. Union taxes collected in Kerala territory (this decides the net fiscal effect of sovereignty).
2. Annual remittances for 1972–97 (Kannan and Hari 2020 tables).
3. Kerala's census and PLFS workforce by sector.
4. Kerala MPCE and Gini against India by NSS round.
5. Sri Lanka's plantation share of exports, 1950–77.
6. Dakshina Kannada and Udupi baseline.
7. Coir, cashew, beedi and handloom employment before 1988.
8. Dates of trawler and purse-seine introduction, and the 1994 sardine collapse.
