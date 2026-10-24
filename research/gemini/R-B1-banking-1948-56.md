# Gemini research R-B1: banking in India and Travancore-Cochin, 1948–56 (condensed intake)

Produced by Gemini 3.8 Flash in Task mode, 2026-10-25, from a prompt by Claude. Source doc: Google Doc "kerala-research R-B1
banking 1948-56" (https://docs.google.com/document/d/15cvf6tKMRXmb7ein-Ocq5ztugQ-uB7jAC86Qlx9HX_g). Claude condensed the key
rows below. **Unreviewed intake, tag [W]:** each figure is to be checked against its source page before it enters `sim/data`.

## Scheduled commercial banks, India (RBI, *Selected Banking Indicators 1947–1997*)
Last Friday of the month. Tables 1A (https://rbi.org.in/Scripts/BankingIndicatorsDisplay.aspx?Id=16) and 1B (Id=17). Rs crore.

| Date | Aggregate deposits | Bank credit | Credit/deposit |
|---|---|---|---|
| Dec 1948 | 963.15 | 442.08 | 45.9% |
| Mar 1949 | 915.85 | 496.46 | 54.2% |
| Dec 1949 | 853.89 | 410.62 | 48.1% |
| Mar 1950 | 854.80 | 462.32 | 54.1% |
| Dec 1950 | 882.22 | 445.15 | 50.5% |
| Mar 1951 | 906.21 | 546.87 | 60.3% |
| Dec 1951 | 869.28 | 542.53 | 62.4% |
| Mar 1952 | 850.97 | 580.49 | 68.2% |
| Dec 1952 | 847.52 | 468.33 | 55.3% |
| Dec 1953 | 848.16 | 461.10 | 54.4% |
| Dec 1954 | 941.86 | 538.49 | 57.2% (foreign bills included from May 1954) |
| Dec 1955 | 1,037.97 | 635.62 | 61.2% |
| Dec 1956 | 1,112.60 | 788.43 | 70.9% |

- Ratios are computed by Gemini from the two columns.
- **Verified 2026-10-25** (`VERIFY-2026-10-25.md`, page fetched, row quoted): Dec 1950 deposits 88,222 and credit 44,515;
  Mar 1951 deposits 90,621 and credit 54,687 (Rs lakh, Table 1A, Id=16, "as on the last Friday of Month"). These four
  figures are [S]; the other rows remain [W].
- All reporting commercial banks (balance-sheet basis, 31 Dec; Table 2, Id=26): deposits and advances, Rs crore, with the
  credit-deposit ratio:

  | Year | Deposits | Advances | Credit/deposit |
  |---|---|---|---|
  | 1950 | 998.36 | 535.39 | 53.6% |
  | 1951 | 973.83 | 641.55 | 65.9% |

## Travancore-Cochin
- **State-level bank deposits, advances and office counts, 1948–56: NOT FOUND.**
  - The state table in *Statistical Tables Relating to Banks in India 1959* (archive.org in.ernet.dli.2015.73164,
    Table 14) could not be read.
  - The Administration Report 1948-49 (in.ernet.dli.2015.51613) has its banking chapter beyond the readable pages.
- **1954 Banking Inquiry survey:** 163 banks, 136 small "hamlet" banks, 16 with deposits above Rs 40 lakh, 95 with
  working capital below Rs 10 lakh. Source: RBI *Report on Currency and Finance 2006-07*, Ch. III, para 3.49.
- **Travancore Credit Bank, 30 June 1948:** deposits Rs 23.05 lakh, loans outstanding Rs 41.27 lakh, paid-up capital
  Rs 24.67 lakh. Source: RBI *Review of the Co-operative Movement in India 1946-48*, p. 32.
- **Cochin Co-operative Land Mortgage Bank, end 1947-48:** loans outstanding Rs 13.63 lakh, debentures Rs 10 lakh (same
  source, pp. 31–32).
- **Co-operative credit societies, statewide loans outstanding (stock), 1948–56: NOT FOUND.**

## Currency, India (RBI *Handbook of Statistics*, Table 43, Rs crore)
| Year | Currency in circulation | Currency with the public |
|---|---|---|
| 1950-51 | not printed | 1,405 |
| 1951-52 | 1,292 | 1,249 |
| 1952-53 | 1,273 | 1,228 |
| 1953-54 | 1,330 | 1,289 |
| 1954-55 | 1,417 | 1,377 |
| 1955-56 | 1,614 | 1,571 |

## Use in the project
- **F2 (`collab/reviews/validator-T-0041-T-0045.md`):** the opening bank-credit line used 97.5%, which is net liabilities
  to deposits. The Indian scheduled banks' credit-deposit ratio was about **50% (Dec 1950) to 60% (Mar 1951)**. Use this
  as the A-LD1 analogue until a Travancore-Cochin figure exists.
- **Definitions** (from the doc's notes):
  - "net liabilities" is not deposits;
  - Form-A "bank credit" is a stock;
  - co-operative "loans issued" is a flow, while "loans outstanding" is a stock.
