# Real budgets and fiscal record, Travancore-Cochin / Kerala 1950-1966, Ceylon 1950-1966

Companion data: `research/real-budgets-1950-1966.csv` (long format, 226 rows). Grades: A = read in an official document; B = secondary or OCR-garbled official; W = weak/indirect.
Collected 2026-11-16. Context ran short of the full brief, so many requested items are NOT FOUND (see Gaps).

## 1. Main source (primary): Kerala Budget Speeches
Kerala Legislature (Niyamasabha) Budget Speeches, English PDFs, pattern `https://www.niyamasabha.org/Budget/budget-YYYY-YY-E.pdf`
(the `.nic.in` host resets connections from this sandbox; the `.org` host works). Years fetched: 1957-58, 1958-59, 1959-60, 1960-61 (March 1960), 1961-62, 1962-63, 1963-64, 1964-65, 1967-68 (interim, March 1967), 1968-69, 1969-70.
Not available at that URL: 1965-66 and 1966-67. Kerala was under President's Rule from Sept 1964 (assembly dissolved) through March 1967, so those budgets went through Parliament. They are inferred from later speeches' "Accounts for 1965-66" and "Revised estimate for 1966-67".
All figures are fiscal years (April-March), Kerala state, Rs crore or Rs lakh as stated (1 crore = 100 lakh).

"Revenue" in the speeches = revenue receipts (Revenue Account). "Capital expenditure" = capital outlay outside the revenue account. "Loans and advances" is reported separately (net). BE = budget estimate, RE = revised estimate. Several years have two BEs (original and final after new taxation); both are in the CSV.

### 1a. Revenue account and capital, by year (Rs crore unless noted)

| Year | Receipts | Rev. expenditure | Surplus/deficit | Capital outlay | Loans & adv. (net) | Basis |
|---|---|---|---|---|---|---|
| 1956-57, Apr-Oct 1956 (Travancore-Cochin, 7 months) | 10.95 | 10.63 | +0.32 | 3.43 | n/a | Actual |
| 1956-57, Nov-Mar (Kerala, 5 months) | 12.96 | 11.29 | +1.67 | 5.55 | n/a | Actual (1958-59 speech). 1957-58 speech gave estimate 13.04 / 13.74 / 8.23 |
| 1957-58 | 28.25 | 29.66 | -1.41 | 7.48 (RE) | n/a | Actual (rev/exp); RE capital. BE: 30.23 / 30.16 / 8.52 |
| 1958-59 | 35.22 | 35.62 | -0.40 | 7.89 (BE) | n/a | Actual rev/exp. BE 33.62 / 34.17 |
| 1959-60 | 39.53 (RE) | n/a | -2.74 actual deficit | 8.77 (RE) | 4.39 (BE) | BE 38.47 / 39.25 / cap 8.28 |
| 1960-61 | n/a | 47.55 (RE) | -0.76 actual deficit | 8.65 (RE) | 4.48 (BE, Mar 1960) | BE Mar 1960: 42.95 / 44.94 / cap 9.06; final BE exp 45.95, cap 9.78 |
| 1961-62 | 54.72 (RE) | 60.80 (RE) | -6.41 actual | 10.05 (RE) | 6.13 (BE Mar 1961) | Mar 1961 BE 47.25 / 54.01 / 10.54; final BE after new taxes 55.43 / 60.78 |
| 1962-63 | 66.89 (RE) | 65.57 (RE) | -0.32 actual | 13.86 (RE) | 7.19 (BE) | BE 67.66 / 67.57 / 13.30 |
| 1963-64 | 75.16 (RE) | 70.04 (RE) | n/a actual | 12.90 (RE) | 9.38 (BE) | BE before new taxes 71.67 / 70.87 / 11.45; BE with taxes 75.22 |
| 1964-65 | 79.58 (BE) | 76.00 (BE) | +3.58 (BE) | 13.88 (BE) | 18.13 (BE) | No later accounts read |
| 1965-66 | n/a | n/a | +0.27 actual (BE -2.19) | n/a | n/a | Capital + loans overshot budget by 5.57; year-end cash +10.11 incl. Rs 9.30 cr RBI ways-and-means advance |
| 1966-67 | 105.38 (RE) | 101.19 (RE) | | 12.56 (RE) | n/a | BE 103.12 / 99.31 / cap 10.96 |
| 1967-68 | 126.14 (RE) | ~122.80 (derived from RE surplus 3.34) | +1.54 actual | 23.49 (interim BE) | 15.78 (interim BE) | Interim BE 116.83 / 110.52; final BE (June 1967) 123.49, surplus 1.35 |
| 1968-69 | 132.02 (RE) | 136.56 (RE) | -4.54 (RE) | 18.79 (BE) | 14.42 (BE) | BE 131.00 (derived) / 144.69 / -13.68 |
| 1969-70 | 135.27 (BE) | 146.70 (BE) | -11.43 (BE) | | | Capital-account deficit 8.63 |

Note on the 1957-58 speech: a "revised" Kerala budget presented June 1957 by C. Achutha Menon (the first EMS ministry), not the preliminary Budget presented to Parliament before April 1957. Preliminary receipts were Rs 2,650.28 lakh, rising to Rs 2,790.32 lakh in the revised budget, plus Rs 232.57 lakh of new taxation giving Rs 3,022.89 lakh. Actual revenue came in 198.26 lakh short.

Derived quantities (my arithmetic from the above, not read from a table):
- Capital outlay as a share of revenue expenditure was about 25 per cent in 1957-58 (7.48 / 29.66), 22 per cent in 1959-60 (8.77 / ~39.5), 17 per cent in 1961-62, 21 per cent in 1962-63 and 18 per cent in 1963-64.
- Revenue expenditure grew from 29.66 (1957-58) to ~101 (1966-67), roughly 3.4 times in nine years, mostly after the Third Finance Commission award (1962) and Plan "committed expenditure".

### 1b. Travancore-Cochin 1950-56
NOT FOUND. Only the final seven months of 1956-57 (above). The T-C budgets for 1950-51 to 1955-56 were not located in a reachable source. A Rajya Sabha debate on the 1953-54 budget (rsdebate.nic.in, not opened) mentions a T-C revenue gap arbitrarily fixed at Rs 280 lakh and a grant-in-aid of Rs 425 lakh (one MP's statement, grade W). Leads: T-C Appropriation Accounts / Finance Accounts, Travancore-Cochin Administration Reports, Rajya Sabha / Lok Sabha debates on "Travancore-Cochin budget" (rsdebate.nic.in / eparlib.nic.in, unreachable from this sandbox), 1957-58 Kerala Statistical Abstract (dli.csl.4472, page-image OCR garbled).

## 2. Plan outlays

### Second Plan (1956-61)
- Planning Commission outlay for Kerala: Rs 87 crore (state sector), set before the 1957 ministry took office; Rs 94 crore including centrally sponsored schemes. The Plan was split Travancore-Cochin Rs 68 crore, Malabar Rs 19 crore. Kerala requested Rs 2 crore more; refused (1957-58 speech).
- Spending: Rs 45.51 crore to end of 1958-59 (1960-61 speech), Rs 57.97 crore to end of 1959-60, Rs 22.05 crore RE for 1960-61; total Rs 80.02 crore (1961-62 speech). A later speech cited Rs 80.22 crore = 92.2 per cent (grade B; snippet only).
- Annual plan provision: 1957-58 Rs 17.90 crore (interim 15.15); 1959-60 BE 22.02; 1960-61 BE roughly 22 (final Budget).
- Breakdown of Second Plan spending by head: NOT FOUND.

### Third Plan (1961-66)
- Target Rs 170 crore (state sector, excl. centrally sponsored and Central sector), by head (1961-62 speech, Rs crore and share):
  agriculture and allied 42.97 (25.3 per cent); irrigation and power 59.19 (34.8); industries 17.20 (10.1); transport and communications 10.88 (6.4); social services 37.93 (22.3); miscellaneous 1.83 (1.1).
- Annual outlays: 1961-62 gross provision 28.15, RE state 27.72; 1962-63 gross 34.01 (state 30.99, PC ceiling 30.26); 1963-64 gross 36.80 (state 32.88, ceiling 32.8); 1964-65 PC-agreed 44.17, budgeted 44.37, gross 50.14; central assistance for 1964-65 fixed at 26.20 after the budget was prepared (state own resources assessed at 14.67).
- About Rs 90 crore spent by the end of 1963-64 (about 53 per cent). Mid-term appraisal said real regional income fell in 1961-62 (floods) and rose 3 per cent in 1962-63. The 1964 speech said social services and transport outlays were expected to be "considerably exceeded" in the Third Plan.
- Total actual Third Plan spending: about Rs 182.3 crore (18,231.01 lakh), NITI Aayog Library abstract via a search snippet (grade W; not verified).
- Power: first year (1961-62) actual 6.36; 1962-63 RE 7.73; 1963-64 BE 11.4 (Rs crore).

### Annual Plans 1966-69
- 1966-67, 1967-68: the Planning Commission "plan holiday" years. For Kerala: 1967-68 state sector provisionally 50.56 (gross budget 58.10, centrally sponsored share 7.46); 1968-69 budgeted 50.17 (Planning Commission suggested 44.27), power 15.50 incl. Idukki 8.00 and rural electrification 1.50. Central assistance 1968-69: 30.40 for the state Plan (grant 6.69, loan 23.71).
- 1966-67 Plan figure: NOT FOUND. Actual spending by head for any plan: NOT FOUND (the Fourth Plan document, archive.org `in.ernet.dli.2015.43662`, contains sector tables but OCR is poor and I did not locate a 1961-66 or 1966-69 head-wise table in the time available).

## 3. Wage bill, pay and dearness allowance
A salaries and allowances share of revenue expenditure could not be found. What the speeches give:

| Date | Event | Source |
|---|---|---|
| FY 1957-58 | EMS government considered pay revision for low-paid staff; "unable wholly to satisfy" | 1958-59 speech |
| FY 1957-58/58-59 | Piecemeal raises (Malabar village officers, State Transport, contingent staff, primary teachers, panchayat staff, nurses) cost about Rs 225 lakh a year | 1958-59 speech |
| 1 Apr 1958 | General revision of pay (Pay Revision Committee under R. Sankaranarayana Iyer; G.O. (P) 150/1958/Fin of 23 Mar 1958, per Kerala 10th PRC history, grade B). RE 1958-59 expenditure rose by 1.64 crore | 1960-61 speech; 10th PRC report (Scribd copy, unverified) |
| 1958-59 | Teachers: scale Rs 40-120 (school final plus secondary training) and Rs 80-165 (B.A., B.T.), same in government and aided schools; direct payment of aided-school teachers' salaries through headmasters | 1958-59 speech |
| 1959-60 | Additional ~Rs 3 crore a year for enhanced pay of government officers including teachers; "no revision of pay in the near future" | 1959-60 speech |
| 1961-62 | Central assistance (about Rs 1.5 crore) for special dearness allowance to the low paid discontinued; house rent allowance for non-gazetted staff introduced (Rs 5, later Rs 7 a month from 1 Apr 1962; cost Rs 25 lakh p.a.) | 1961-62, 1962-63 speeches |
| 1 Apr 1962 | Dearness allowance above Rs 10 a month treated as "dearness pay" counting for pension, capped at Rs 60 a month; full DA/pay merger refused; cost Rs 7 lakh p.a. (plus Rs 3 lakh for private teachers) | 1962-63 speech |
| 1 Apr 1962 | Police pay: Head Constables Rs 55-3-85, Constables Rs 40-2-60; cost Rs 3 lakh p.a. | 1962-63 speech |
| 1 Apr 1964 | DA up Rs 3 a month for basic below Rs 100, Rs 5 for Rs 100-200; about 2,35,000 employees including private-school teachers covered; cost about Rs 1 crore | 1964-65 speech |
| 1965 | First "Pay Commission" (G.O. (P) 74/65/Fin of 27 Feb 1965, per 10th PRC history; grade B). Scales not found | 10th PRC report (Scribd, unverified) |
| 1966-67 | Advance grant Rs 108 lakh to private colleges after revision of scales | 1967-68 speech |
| 1 Jan 1967 / 1 Dec 1967 | Central rates of DA for state staff and aided-school teachers would cost Rs 6 crore a year (Rs 7+ crore in 1967-68 with arrears); a lower increase from 1 Dec 1967 cost Rs 1 crore in-year | 1967-68, 1968-69 speeches |
| 1 Apr 1968 | Revision of pay scales of low-paid employees; Central DA from 1 Jun 1968; further DA increases cost Rs 8.00 crore a year (Rs 10.36 crore in 1968-69 BE) | 1969-70, 1968-69 speeches |
| 1969 | Second Pay Commission appointed (G.O. 290/1969/Fin of 9 Jun 1969 per 10th PRC history; the speech of March 1969 says a Pay Commission had tentative conclusions already, so there may be a naming mismatch; unresolved) | 1969-70 speech |

Rough scale of the DA problem: DA for the low paid was Rs 3 to Rs 5 a month in the 1964 increase against basic pay below Rs 200. The 1964 speech implies about 2.35 lakh government and aided-school employees. That is a headcount for state government employees plus private-school teachers covered by the DA, grade A as a single figure from the speech, but not split between categories.

Employee counts by grade, average pay by grade (peon, clerk, gazetted), teacher numbers, and the wage bill as a share of revenue expenditure: NOT FOUND, except the figures in the table above. The Vellodi Administrative Re-organisation and Economy Committee (report 31 Jan 1967) estimated possible savings of Rs 1.85 crore; its report is the best lead for staffing numbers.

## 4. Revenue expenditure by major head (education, police, medical, PWD, debt)
NOT FOUND as a year series. Fragments only:
- Education was the largest driver of rises: 1959-60 revision of teachers' pay, direct payment, takeover of Malabar District Board schools (1961-62 speech). Interest on debt rose Rs 53 lakh in 1960-61 RE from new GoI loans.
- Finance Commission reports (Third, `dli.csl.19`; Fourth, `dli.csl.532` on archive.org) contain state-wise tables, but the OCR is unreadable for Kerala rows and I could not map headings, so none is recorded as data. One use: the Third FC OCR table lists Kerala with totals 2825, 3521 and 3819 (Rs lakh); I could not tell which years or concept, so they are not used.
- Fourth Finance Commission: Kerala grant under Article 275 Rs 20.82 crore a year (total about Rs 104.1 crore over five years, 1966-71), grade B from OCR.

## 5. State Domestic Product, employees, teachers, beds
- Kerala SDP for 1950-66: NOT FOUND (indiastat and RBI tables seen in search results were empty in extraction). The Third Plan target was to raise regional income 5 per cent a year; the 1964 speech says regional income fell in 1961-62 and rose 3 per cent in 1962-63.
- Statistical Abstract of Kerala 1958-59 (dli.csl.4472) and 1959-60 (dli.csl.4372) are on archive.org with OCR text, but the tables for teachers and public employment were not legible.
- Hospital beds: existing project file `research/gemini/R-B-H-health-1945-65.md` cites Kartha 2020 for Travancore 1947: 140 institutions, over 3,300 beds; 1956: 186, over 4,500; Kerala end of First Plan: 270 institutions, over 7,600 beds. Not independently checked here.

## 6. Ceylon (Central Bank of Ceylon annual reports)
Source: Central Bank of Ceylon, Annual Report 1965, Part II(E) Government Finance, Table II(E)1 and II(E)4 (PDF text extracted with OCR errors) `https://www.cbsl.gov.lk/sites/default/files/cbslweb_documents/publications/annual_report/archives/en/1965_07_Part_02_e_en.pdf`. Also reports for 1963 and 1964 (same folder, `1963_09_Part_02_g_en.pdf`, `1964_09_Part_02_g_en.pdf`).
Fiscal year October to September. Ceylon rupees, Rs million. "Recurrent" and "capital" are from the CBSL cash-basis table; before 1960/61 they are "chargeable to revenue" and "chargeable to loan funds" treated as comparable (CBSL footnote a).

| FY | Revenue | Recurrent | Capital | Net cash deficit |
|---|---|---|---|---|
| 1954/55 | 1,158.6 | 864.9 (revised to include Rs 36.0m food subsidy) | 215.5 | surplus 127.6 |
| 1955/56 | 1,257.2 | 1,014.4 | 211.0 | OCR unclear |
| 1956/57 | 1,260.5 | 1,105.2 | 213.3 | -196.4 |
| 1957/58 | 1,280.0 | 1,280.1 (doubtful, does not reconcile) | 282.6 | -222.3 |
| 1958/59 | 1,330.4 | 1,432.2 | 303.4 | -413.4 |
| 1959/60 | 1,403.8 | 1,511.9 | 306.6 | -417.5 |
| 1960/61 | 1,513.9 | 1,540.8 | 419.9 | -462.5 |
| 1961/62 | 1,620.6 | 1,580.7 | 480.6 | -456.1 |
| 1962/63 | 1,593.4 | 1,596.4 | 402.3 | -391.7 |
| 1963/64 | 1,759.0 | 1,834.1 | 402.5 | -461.7 |
| 1964/65 | 1,816.4 | 1,803.6 | 467.7 | -442.5 |

- Total voted expenditure: 1962/63 1,998.7; 1963/64 2,236.6; 1964/65 2,271.3. The 1965/66 original estimate for total expenditure (economic classification) was 2,430.8, current 1,762.8.
- Current expenditure detail, 1963/64 and 1964/65 actual (provisional): food subsidies 375.4 and 290.0; education 309.3 and 329.0; health 147.8 and 153.5; interest on public debt 113.7 and 105.9; pensions 130.2 and 143.3; government enterprises 234.1 and 246.9; total current 1,753.6 and 1,731.9. 1965/66 original estimate education 334.5, health 159.0.
- 1950-54 (World Bank reports, quoted in search results, not opened, grade W): ordinary budget surplus about Rs 160 million in 1950; total expenditure Rs 1,184 million in 1952/53 and Rs 992 million in 1953/54 (food subsidy cuts); development and social investment Rs 1,240 million over 1947/48 to 1952/53. Food subsidy Rs 131.6m (1950/51), 12.5m (1953/54), 105.5m (1956/57), 193m (1959/60) per a Colombo Telegraph article citing the Central Bank (grade W; not verified).
- Public service wage bill (personal emoluments): NOT FOUND, though CBSL table 20 of Appendix II should have it. Six-Year Programme (1954/55-1959/60) and Ten-Year Plan (1959-68) investment totals: NOT FOUND (Ten Year Plan scanned at archive.org `micro_IA40244302_0021/0022`, not read).
- Ceylon GNP/GDP series (CBSL Appendix charts) is not extractable from the PDF text.

## 7. India-wide ratios
NOT DONE (low priority). Leads: indiastat "Combined Revenue Expenditure of India (1950-51, 1955-56, 1960-61 to 1965-66)", MoSPI old-series National Accounts Statistics (1960-61 edition, tables T3 to T6), and RBI Bulletin "Finances of State Governments".

## 8. Contradictions and surprises for the project
- Kerala ran revenue deficits in almost every year (surplus only 1956-57 five months, 1962-63 BE, 1963-64, 1964-65 BE, 1965-66, 1967-68 and likely 1966-67), but these were small, and the deficit in 1961-62 (6.41) reflected the committed Plan expenditure and the end of central DA assistance. A "persistent deficit" story is reasonable, but not a large one until 1968-69.
- Capital outlay stayed at 8 to 14 crore until 1966-67, then doubled in the 1967-68 interim budget (23.49). Loans and advances (to KSEB) are separate and can exceed capital outlay (1964-65 BE: 18.13 against capital 13.88).
- The Second Plan actual (80 crore) is below the 87 crore target; the Third Plan was reportedly overspent (about 182 against 170).
- Budget speeches give 1958 and 1964 as pay and DA milestones; formal "Pay Commission" starts in 1965 per the 10th PRC history, which matters if the module needs pay-revision years: 1958 (1 Apr), 1962 (DA merge into dearness pay for pension; constables), 1964 (DA), 1965 commission (effective date and scales not found), 1967-68 (central rates of DA), 1968 (1 Apr scale revision for low paid), 1969 commission.
- Any statement in the baseline draft about total state wage bill or Plan outlay should be checked against these figures; I did not read the baseline draft.

## 9. Gaps, in priority order
1. T-C 1950-56 annual totals; Kerala 1964-65 and 1965-66 actuals, 1966-67 BE and actual, 1960-61 and 1959-60 actual revenue and expenditure totals.
2. Wage bill share; employees; teachers; pay by grade; Pay Commission scales.
3. Plan actual spending by head (Second and Third Plans, annual plans).
4. Ceylon 1950/51 to 1953/54 table, 1965/66 actuals, public service wage bill, Six-Year and Ten-Year Plan totals.
5. Kerala SDP, India ratios.
Suggested access: eparlib.nic.in and rsdebate.nic.in (blocked here), the Finance Commission reports via image reading rather than OCR, the Kerala 10th Pay Revision Commission report (Chapter 2 history) via a working PDF, CBSL Annual Reports 1950 to 1960 (same folder pattern; 1950-1959 files not tried).
