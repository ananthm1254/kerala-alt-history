# Composition of "general administration and police" spending, 1950-66 (search record)

Collected 2026-11-16 for D21 (the split of the canon head "general administration and police" into sub-heads; user decision 2026-11-16).

## What the head is in the model
Canon's head is the old fiscal model's "ordinary costs" line (sim/periods/y1888_1947.py, A-FV3: 74% of Travancore's 1887 revenue, grown with population
and prices), carried into the 1948 budget as "general administration and police" (Rs 1,279 lakh of Rs 2,133 lakh). It therefore stands for every civil
department except schools, health institutions, public works, interest, defence and missions: police, secretariat and districts, tax collection and
forests, justice and jails, the development departments, the palace and Devaswom, pensions, printing and the rest.

## Sources tried (none gave a head-wise table)
- Kerala budget speeches 1957-58 and 1958-59 (niyamasabha.org, `budget-1957-58-E.pdf`, `budget-1958-59-E.pdf`): totals and narrative only; 1957-58
  revenue expenditure Rs 3,015.56 lakh (A). No head-wise expenditure.
- Lok Sabha, 28 March 1957, Kerala budget and demands on account (eparlib.sansad.in, President's Rule): Demand XIII Administration of Justice on account
  Rs 14,79,000 (A, from the search snippet); the PDF could not be downloaded (connection reset), so the other demands are NEEDS-DATA.
- Travancore Administration Report 1112 ME / 1936-37 (archive.org pli.kerala.rare.34923): expenditure charged to revenue Rs 253.62 lakh including a
  Rs 16 lakh Devaswom fund contribution and Rs 12 lakh to a reserve fund (A); the major-head table is not in the OCR text. The narrative names the
  major heads: General Administration, Police, Jails, Justice, Education, Medical, Public Health, Public Works, Devaswoms, Palace (regrouped into
  Miscellaneous Political Expenditure and Pensions from 1112), Army, Pensions, Interest.
- RBI "Finances of State Governments" / Finance Commission tables: not reachable in this session (see research/real-budgets-1950-1966.md section 4).

## Shares used before 2026-11-16 pass (C, judgement; superseded by 'Recommended shares' below)
params/payroll.yaml `split.shares`, of the head in 1959: police 0.18, secretariat and districts 0.22, tax collection and forests 0.12, justice and jails
0.05, development departments 0.13, palace, civil list and Devaswom 0.08, pensions 0.08, other 0.14. They are not real figures: they set an order of
magnitude within the user's licence ("real records give bands, not targets"). Replace them when the Travancore-Cochin Administration Reports or the RBI
state-finance tables are read (next research pass: the major-head appendix of a Travancore-Cochin Administration Report 1950-55, or the Lok Sabha 1957
demands on account in full).

## Head-wise tables found (pass of 2026-11-16)
All amounts Rs lakh. "Grant" = demand-for-grants schedule (authorisation, not audited actual). Year type: fiscal Apr-Mar for 1956-58; Malayalam year 1124 ME = 17 Aug 1948-16 Aug 1949 for the Travancore and Cochin tables.
Every head-wise figure below was read from the schedules; the direct eparlib Lok Sabha PDFs stayed unreachable (host blocked / reset) but the Gazette of India Extraordinary prints the same schedules.

| # | Table | Geography / year | Grade | Source |
|---|---|---|---|---|
| T1 | Statement B, disbursements by major head, 1123 and 1124 ME (total Rs 953.91 lakh, ties exactly when summed) | Travancore 1124 ME | A | Report on the Administration of Travancore-Cochin 1124 ME (printed 1950), pp. 11-13 (PDF pp. 29-31): https://archive.org/details/in.ernet.dli.2015.51613 (OCR https://archive.org/download/in.ernet.dli.2015.51613/2015.51613.Report-On-The-Administration-Of-Travancore-Cochin-1950_djvu.txt) |
| T2 | Statement B, 42 heads (total Rs 389.41 lakh) | Cochin 1124 ME | A | same report, Cochin Statement B, p. 19-20 |
| T3 | Schedule, Travancore-Cochin Appropriation Act 1956 (Act 23 of 1956), 42 demands, total Rs 41.82 crore incl. capital and the vote on account | T-C 1956-57 | A | Gazette of India Extraordinary 23 May 1956 (pp. 563-566): https://archive.org/details/in.gazette.e.1956.649 |
| T4 | Schedule, Kerala Appropriation Bill/Act 1957, 5 months 1 Nov 1956-31 Mar 1957, Rs 28.65 crore | Kerala 1956-57 (part) | A | Gazette of India Extraordinary, Part II s.2, 22 Mar 1957 (Bill No. 6 of 1957, pp. 19-22): https://archive.org/details/in.gazette.e.1957.268 |
| T5 | Schedule, Kerala Appropriation (Vote on Account) Act 1957 (Act 8 of 1957, 30 Mar 1957), revenue account Rs 8.57 crore of Rs 12.47 crore total, for part of 1957-58 | Kerala 1957-58 | A | https://archive.org/details/in.gazette.e.1957.252 |

Key lines (lakh). T1 Travancore 1124: Police 40.68; General Administration 24.96; Land Revenue 27.94; Justice 25.17; Jails 4.32; Excise 14.54; Forest 36.18; Customs 3.24; Salt 2.42; Stamps 2.07; Income tax 3.28; Registration 8.09; Agriculture 14.61; Co-op 2.91; Industries 1.61; Village uplift 7.55; Palace 20.68, Panivagai 2.62, Maharaja's garage 4.90; Misc Political 7.46; Political pensions 3.38; Devaswoms 0.81 plus Devaswom Fund contribution 51.00; Superannuation 27.67; Stationery 11.31; Misc depts 6.30; Misc 7.82. Totals: Education 149.64; Medical 34.48 + Public Health 9.99; Civil Works 110.75 (+ water, electrical, maramat 10.14); Interest 52.66; Army 41.20; food subsidy 150.00; post-war reconstruction 56.40 (then deducted).
T2 Cochin 1124: Police 16.25; Gen Adm 6.94; Land Rev 8.86; Law and Justice 7.01; Jail 1.64; Palace 12.87; Pension and Gratuity 10.13; Income+Sales tax 10.77; Forests and Tramways 16.07; Education 66.63; Medical+Ayurveda+Public Health 26.46; Public Works 43.38; Interest 11.64; Miscellaneous 85.46 (food etc.).
T3-T5 revenue-account demands (I Agri Income-tax and Sales Tax, II Land Revenue, III Excise, IV Stamps, V Forest, VI Registration, VII Motor Vehicles, VIII Irrigation, Debt Charges, IX Heads of States/Ministers/Secretariat, X Legislature, XI Elections, XII District Admin and Misc, XIII Justice, XIV Jails, XV Police, XVI Scientific, XVII Education, XVIII Medical, XIX Public Health, XX Agriculture, XXI Rural Development, XXII Veterinary, XXIII Co-op, XXIV Industries, XXV Labour and Misc, XXVI Civil Works, XXVII Electricity, XXVIII Pensions, XXIX Stationery, XXX Miscellaneous, XXXI Community Development, XXXII Transport) are in the three gazettes; the calculation used the "Total" column (OCR digits in a few cells are uncertain, +-0.1 lakh).
Excluded from the 8-way base: VIII Irrigation, XXVII Electricity, XXXII Transport (commercial/works), Army, food and reconstruction items, capital demands.
Totals for the share check (T3 / T4 / T5): Education 711.4 / 421.9 / 214.4; Medical + Public Health 226.9 / 117.9 / 93.8; Civil Works 281.8 / 242.8 / 84.1; Debt charges 118.0 / 98.1 / 33.6; the 8 sub-heads together 1,177.9 / 736.6 / 356.4, about 41% of the revenue-account grants. T1: 8 sub-heads 368.4 of 953.9 (39%); T2: 140.0 of 389.4 (36%).

## Mapping and derived shares (of the 8 together; grade C = derived by us from A tables)
Mapping: police = Police. Secretariat/districts = Land Revenue + General Administration (IX voted, "Heads of States, Ministers, Secretariat") + District Admin and Misc (+ Accounts and Audit, Tours in 1124). Tax collection and forests = Agri Income-tax/Sales tax, Excise, Stamps, Forest, Registration, Motor vehicles tax (1124: also Customs, Salt, Income tax, Cochin matches/betel). Justice and jails = Justice + Jails (+ Village Courts). Development = Agriculture, Rural Development, Veterinary, Co-op, Industries, Community Development (1124: also Fisheries, Geology, village/backward uplift, Cochin panchayats). Palace/Devaswom = the CHARGED part of IX (Rajpramukh) plus the charged part of XXX Miscellaneous (inferred to be the Devaswom Fund contribution: T1 shows Rs 51.00 lakh and T3 charges exactly Rs 51,00,000, so the inference is firm for T3; privy purse itself is paid by the Union and is absent) ; 1124: Palace, Panivagai, garage, Misc Political, political pensions, Devaswoms and the Rs 51 lakh fund. Pensions = Superannuation/Pensions. Other = Legislature, Elections, Scientific, Labour and Misc, Stationery, voted Miscellaneous (1124: ports, mint, misc).

| Sub-head | Trav. 1124 | Cochin 1124 | T-C 1956-57 | Kerala Nov56-Mar57 | Kerala 1957-58 VoA |
|---|---|---|---|---|---|
| police | 0.110 | 0.116 | 0.096 | 0.091 | 0.113 |
| secretariat and districts | 0.147 | 0.126 | 0.091 | 0.098 | 0.098 |
| tax collection and forests | 0.190 | 0.250 | 0.124 | 0.121 | 0.122 |
| justice and jails | 0.080 | 0.069 | 0.055 | 0.046 | 0.060 |
| development departments | 0.078 | 0.171 | 0.381 | 0.408 | 0.353 |
| palace, civil list, Devaswom | 0.247 | 0.092 | 0.048 | 0.029 | 0.037 |
| pensions | 0.075 | 0.072 | 0.074 | 0.061 | 0.073 |
| other | 0.073 | 0.103 | 0.132 | 0.145 | 0.142 |
Rs lakh of the 8 together: 368.4 / 140.0 / 1,177.9 / 736.6 / 356.4. Pooled Travancore + Cochin 1124: police 0.112, secretariat 0.141, tax/forests 0.206, justice 0.077, development 0.104, palace/Devaswom 0.204, pensions 0.074, other 0.082.

## Recommended shares (replace the old C values; grade C from A tables; for the plan era 1956-66)
police 0.10, secretariat and districts 0.10, tax collection and forests 0.12, justice and jails 0.055, development departments 0.38, palace/civil list/Devaswom 0.04, pensions 0.07, other 0.135 (sum 1.00; mean of the three 1956-58 columns, rounded).
Plan-era variant if Industries and Community Development (centrally-aided plan items, Rs 3.1 crore of 11.8 crore in T3) are modelled elsewhere: police 0.13, secretariat 0.12, tax/forests 0.16, justice 0.07, development 0.16, palace/Devaswom 0.06, pensions 0.10, other 0.18 (T3-based, approx.).
Pre-plan variant (1948-50 period, pooled 1124): the pooled row above. In pre-plan years development was only 8-17% and the palace/Devaswom block 9-25% (Rs 51 lakh Devaswom Fund contribution plus the palace).

## Contradictions and cautions for the project
- Old C shares differ most on development (0.13 vs 0.35-0.41 in 1956-58: the Second Plan raised Industries, Rural Development and Community Development sharply), secretariat (0.22 vs 0.09-0.15), police (0.18 vs 0.09-0.12) and palace/Devaswom (0.08 vs 0.03-0.05 after 1956; 0.25 in Travancore 1948-49).
- The 8 sub-heads are only about 36-41% of the real revenue-account grants, against canon's 1948 head "general administration and police" at Rs 1,279 of 2,133 lakh (60%). T1 for Travancore 1124 ME (368 of 954; 39%, or 46% excluding the food subsidy and reconstruction transfers) suggests the old-model head is large against real civil spending; the canon head probably bundles education-adjacent or commercial items that the real accounts show separately.
- Grants are authorisations, T3 is a full-year figure including the vote on account, T4 is five months, T5 is a vote on account (period not stated in the text read). Shares are comparable across them; absolute lakh are not annual actuals.
- T-C 1956-57 Police Rs 112.7 lakh and Kerala 5 months Rs 67.4 lakh (annualised about Rs 162 lakh) show Kerala's Malabar addition raised police cost.

## Gaps
- No audited actuals by major head for 1950-55 or 1957-66 (Administration Reports 1950-56 not located on archive.org; gpura.org item 23292 is the 1955-56 report, not read; Kerala Appropriation Acts 1958-66 not yet searched; the Gazette-of-India scan search covered 1957 Nos. 100-330 only).
- Devaswom/Palace split inside IX and XXX is inferred; Rajpramukh vs ministers within IX cannot be separated.
