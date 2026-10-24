status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude

# T-0030: External finance for development projects, 1948–1958: who lent or gave, on what terms, how fast

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0030`, branch `agy/T-0030`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **The rule that matters most (lesson of T-0026 and T-0027): every clause of an `[S]` line must be on the page it
  cites.** For each line: open (download) the page in this run, search its text for the number or fact, and copy the
  exact phrase that states it into the CSV's `quote` column or after the line as `> "..."`. If the phrase is not on the
  page, the line is not `[S]`. Use `[?]` and say what you searched. A missing number is fine. An unsupported number
  is a failure of the task.
- **Copy the exact URL you opened**, character for character. PDFs and OCR text files must be downloaded and searched,
  not guessed from their titles.
- Tags: `[S]` (on a page fetched in this run, with the quote), `[W]` (widely reported: URL of the best page, no
  quote needed, never used for a number), `[C]` (sources conflict: give both, each with its URL and quote), `[?]`.
- This is real history only. Do not write anything about the alternate Kerala.
- Commit on your branch: `T-0030: external finance terms 1948-58`.

## Scope (the only files you may create or change)
- `research/real-external-finance-1948-1958.md` (new): sections as Part 1 below, then a "Summary for the simulation"
  section (a table: source, kind, typical size, interest, maturity, grace, months from request or membership to
  signing, what it would fund), then sources.
- `sim/data/manual/external_finance_1948_1958.csv` (new), with exactly these columns:
  `source,borrower,date_signed,purpose,kind,amount_as_written,currency,amount_usd_m,interest_pct,maturity_years,grace_years,months_to_sign,tag,url,quote,note`
  - `source`: one of `world_bank`, `colombo_canada`, `colombo_australia`, `colombo_uk`, `colombo_nz`, `us_tca`
    (Point Four or Technical Cooperation), `us_eximbank`, `us_msa_foa` (Mutual Security or FOA economic aid),
    `ford_foundation`, `un_eptA` (UN Expanded Programme of Technical Assistance), `unicef`, `who`, `supplier_credit`,
    `foreign_partner`, `other`.
  - `kind`: `loan`, `grant`, `commodity_grant`, `technical_assistance`, `equity`, `supplier_credit`.
  - `months_to_sign`: months from the borrower's membership or first request to signature, only if both dates are on
    opened pages; empty otherwise.
  - Numbers have no commas. Empty when not found.
- plus the task status line (set it to `done`) and `collab/reports/T-0030.md`

## Part 1: what to find
1. **World Bank loans, 1948–1958, to India, Ceylon, Pakistan, Burma, Thailand and the Philippines.** For each loan:
   date signed, purpose, amount, interest rate, maturity, grace period. The best sources are the Bank's own loan
   agreements and annual reports (documents.worldbank.org, documents1.worldbank.org) and its project pages
   (projects.worldbank.org). Also, for Ceylon and Thailand: the date each joined the Bank, and the date of the first
   request for a loan if stated, so the delay can be measured. Note any loan for hydro power or electricity.
2. **The World Bank's 1950s lending policy for small members:** a mission report or annual report statement on what it
   lent for (power, transport, irrigation; not schools or hospitals?) and on the borrower's creditworthiness (foreign
   exchange, debt service). Quote it.
3. **Colombo Plan aid, 1951–1958**, by donor (Canada, Australia, Britain, New Zealand, and the United States after it
   joined): grant or loan; in equipment, commodities (for example wheat, with counterpart funds) or experts; the size
   of the first years' allocations to India, Ceylon and Pakistan; any named hydro or power projects financed
   (Canada: Kundah in Madras, Warsak in Pakistan, others). Include the Colombo Plan's technical cooperation scheme:
   experts sent and trainees received, in numbers, if found.
4. **US aid to South Asia, 1950–1955:** the Point Four general agreements (India 28 December 1950, others); the
   Indo-US Technical Cooperation Agreement of 5 January 1952 and its fund; Ceylon's and Burma's US aid if any (Burma
   ended its US aid in 1953?); grant or loan; what it paid for. The US Export-Import Bank's loans in Asia in those
   years, with terms.
5. **UN and foundations:** the UN Expanded Programme of Technical Assistance (from 1950), WHO and UNICEF programmes in
   India or Ceylon in 1950–1953 (malaria, BCG, maternity): what they supplied and what the country paid. The Ford
   Foundation in India from 1951–52 (community projects).
6. **Foreign partners and supplier credits:** examples from 1945–1958 India or Ceylon of a foreign firm supplying a
   plant on credit or taking equity. For example: the French contract for the Alwaye rare-earths plant, Travancore
   Titanium's foreign partners, Indian Aluminium (Alcan), the Sindri plant's suppliers, Hindustan Shipyard and
   Chantiers de l'Atlantique (if any), Rourkela (German firms, 1953–55), Bhilai (the Soviet credit of 1955, its rate and
   term). Give the terms where a page states them.
7. **Debt service in practice:** India's or Ceylon's external debt service in the early 1950s (amount a year, or as a
   share of export earnings), if a page states it.

## Done when
- The research file has a section for each of items 1–7. Each section either has lines with quotes, or `[?]` with
  what was searched.
- The CSV has at least 20 rows. Every `[S]` row has a `url` and a `quote` containing its number.
- The report `collab/reports/T-0030.md` lists the URLs fetched (count) and every `[C]` and `[?]` item, and confirms
  that every `[S]` row's quote was found on its page.

## Context to read first (only these)
- `research/real/LOOKUP.md`, `research/real-1949-1955-korea-boom.md` (tag style only).

## Review
Merged 2026-10-22 by Claude. 46 rows, 19 URLs, all opened in the run (dispatcher: 0 unseen). Claude downloaded the
World Bank 13th Annual Report text (documents1.worldbank.org .../810111468740132665/text/multi-page.txt) and found the
quoted rows: Ceylon 9 July 1954 $19,110,000 at 4 3/4%; Thailand's three loans of 27 October 1950; India's $18,500,000
of 18 April 1950. Grace periods are derived from the repayment years in that table (first repayment year minus the
signing year), not stated directly. The policy quotes (6th and 8th annual reports) and the Colombo Plan figures were
not re-checked by Claude. The summary table's ranges are the worker's synthesis of the rows, not a source.
