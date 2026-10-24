status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: R-A1 (sim/design/D8-build-phase-A.md); research only, can run alongside any code task

# T-0037: Money stocks around 1950: banks, deposits, credit, currency, co-operatives (Travancore-Cochin, Ceylon, India)

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0037`, branch `agy/T-0037`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **The rule that matters most: every clause of an `[S]` line must be on the page it cites.** Open the page in this
  run, search its text, and put the exact phrase stating the number in the CSV's `quote` column (and after the line
  in the notes as `> "..."`). Do not add dates, causes or names the page does not state. If the phrase is not on the
  page, the line is `[?]` with what you searched. A missing number is fine. An unsupported number fails the task.
- **Copy the exact URL you opened**, never a tidied or guessed one. For archive.org books, the full text is usually
  at `https://archive.org/download/<identifier>/<file>_djvu.txt`.
- Real history only. Commit on your branch: `T-0037: money stocks around 1950`.

## Scope (the only files you may create or change)
- `research/real-money-stocks-1948-1955.md` (new)
- `sim/data/manual/finance_stocks_1948_1955.csv` (new), columns exactly:
  `year,region,measure,value,unit,tag,url,quote,note`
  - `measure` is one of:
    - banks and money: `bank_offices`, `scheduled_banks`, `nonscheduled_banks`, `bank_deposits`, `bank_credit`,
      `currency_circulation`;
    - co-operatives: `coop_societies`, `coop_members`, `coop_deposits`, `coop_loans_outstanding`;
    - small savings and chit funds: `postal_savings`, `chit_funds`;
    - failures: `bank_failures`, `deposits_in_failed_banks`;
    - `other`.
  - `region` is `travancore-cochin`, `travancore`, `cochin`, `malabar`, `madras_state`, `india` or `ceylon`.
- plus the task status line (set it to `done`) and `collab/reports/T-0037.md`

## Why
**The use.** The deep simulation's monthly ledger (`sim/design/D2-ledger.md` §7) needs an opening balance sheet at
the end of 1951: bank deposits and credit, currency with the public, co-operative credit, small savings.

**The comparators.** Travancore-Cochin is the closest real analogue. Ceylon is the sovereign comparator, and India
gives the ratios.

## What to find (each year 1948–1955 where possible)
1. **Travancore-Cochin.**
   - Banks: number of banks and offices, scheduled and non-scheduled; deposits and advances.
   - The 1938 Travancore National and Quilon Bank crash, and any later failures: count and deposits involved.
2. **Co-operatives** in Travancore-Cochin and Malabar: societies, members, deposits, loans outstanding.
3. **India**: deposits and credit of scheduled banks; currency with the public; deposits as a share of national
   income in 1950–51.
4. **Ceylon**: commercial bank deposits and advances, currency in circulation, 1950–52 (Central Bank of Ceylon
   annual reports).
5. **Chit funds and kuries** in Travancore-Cochin: any count or turnover figure.

**Likely sources** (open them and search the text):
- RBI *Report on Currency and Finance* and *Statistical Tables relating to Banks in India* (archive.org, RBI
  website);
- RBI *Report on Trend and Progress of Banking*;
- the *All-India Rural Credit Survey* (1954);
- Travancore-Cochin administration reports and statistical abstracts on archive.org;
- the Kerala district gazetteers (identifiers `dli.csl.3223` Quilon, `dli.csl.3235` Ernakulam, `dli.csl.3240`
  Trivandrum, `dli.csl.3246` Trichur, `dli.csl.3214` Alleppey);
- Central Bank of Ceylon annual reports (cbsl.gov.lk);
- Lok Sabha answers on eparlib.nic.in.

## Done when
- The research file has a section for each of items 1–5, with `[?]` and what was searched where nothing was found.
- Every `[S]` CSV row has a `url` and a `quote` containing its number.
- The report lists the URLs opened (count), and confirms each quote was found on its page.

## Context to read first (only these)
- `research/real/LOOKUP.md`
- `research/real-power-travancore-cochin-1948-1956.md` (the quote style to copy)

## Review
Merged 2026-10-24 by Claude, with corrections. Claude downloaded the six sources the tool log did not show and
found all 27 quotes from them in the text. 14 rows corrected (listed at the end of the research file): derived
figures retagged [C], four OCR-garbled gazetteer counts lowered to [W], two rows relabelled. The key gap remains:
no Travancore-Cochin bank deposits or advances, so T-0041 uses a Ceylon or India ratio (A-LD1). Usage 1.39 M
tokens, 2,881 s.
