status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0021 and T-0023 (research only)

# T-0025: Monthly boom prices 1949-51 and the facts the 1950 proposal part 2 leans on

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0025`, branch `agy/T-0025`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **Real facts only.** Every line or data row is tagged `[S]` (a page or scan you fetched in this run, URL on the line),
  `[W]` (widely reported; best URL found), `[C]` (conflicting: give both) or `[?]` (not found: say what you searched).
  **Never tag from memory.** Open pages and scans (archive.org OCR of the UN Monthly Bulletin of Statistics, FAO
  Commodity reports, RBI Reports on Currency and Finance, Ceylon Central Bank annual reports, Indian Central Coconut
  Committee / Spices / Coir Board bulletins); do not rely only on search snippets. T-0010 (`research/real-prices-1948-1960.md`)
  used the UN Monthly Bulletin scans successfully: start there.
- Real history only; nothing about the alternate Kerala.
- Commit on your branch: `T-0025: boom prices and part 2 facts`.

## Scope (the only files you may create or change)
- `research/real-boom-prices-1949-1951.md` (new: notes, tagged)
- `sim/data/manual/world_prices_1948_1960.csv` (**append rows only**, same columns
  `series,period,value,unit,currency,market,source,url,tag,note`; never change or delete an existing row)
- plus the task status line and `collab/reports/T-0025.md`

## Part 1: monthly prices, January 1949 to December 1951 (append to the CSV)
For each, as many months as you can find (monthly averages), one unit and market per series, exactly as printed:
1. **Black pepper**: Cochin (Rs per candy or per cwt) and New York (US cents per lb). Series name `pepper_black`.
2. **Tea**: Colombo auction average (Ceylon Rs or cents per lb) and London auction average (pence per lb). `tea_auction`.
3. **Coir**: coir yarn (Alleppey/Cochin, Rs per cwt or candy) and coir mats or matting export unit values if monthly
   figures exist. `coir_yarn` (and `coir_mats` if found).
4. **Cashew kernels**: New York (US cents per lb), monthly. `cashew_kernels`.
5. **Copra and coconut oil, Cochin** (Rs per candy or ton). `copra`, `coconut_oil` with market `Cochin`.
6. **Rubber, RSS1**: check whether Singapore 1949-01..1949-09 and 1951-09..1951-12 monthly are available (the CSV has
   1949-10..1951-08). `rubber_rss1`.
Use the T-0010 conventions for `period` (YYYY-MM) and `note` (page or table number). Do not convert units.

## Part 2: facts (notes file, each a tagged line with a URL)
1. **Export duties during the boom**: what Ceylon, Malaya and India did with export duties on rubber, tea, pepper, coir and
   copra in 1950-51 (sliding scales, windfall duties, stabilisation funds; dates and rates).
2. **Travancore and Cochin customs before integration**: the split of customs revenue between export duties and import
   duties in 1947-48 to 1949-50 (the states' administration reports or budgets), and the export duty rates on pepper,
   coir, copra, tea, rubber and cashew then.
3. **The 1951 Census of India**: its reference date, and what it enumerated on caste (Scheduled Castes and Tribes only?),
   religion and mother tongue; Travancore-Cochin's 1951 census questions if they differed.
4. **The first Asian Games**, New Delhi, March 1951: the dates, the sports on the programme, the participating countries.
5. **Malaria control in South India and Ceylon, 1949-52**: the start dates and scale of DDT spraying in Travancore-Cochin,
   Madras (Malabar) and Mysore, and Ceylon's death-rate series 1945-52.
6. **Bank rates**: the Reserve Bank of India's rate 1950-51 (3% until 15 November 1951: confirm), Ceylon's (after its
   Central Bank opened on 28 August 1950).

## Done when
- The notes file exists; every Part 2 item has at least one tagged line with a URL (or `[?]` with what you searched).
- The CSV has the new rows, all tagged; the report gives the count of new rows per series and the months still missing.

## Context to read first (only these)
- `research/real-prices-1948-1960.md` (T-0010: sources that worked), the CSV's header and its rows for these series,
  `research/real/1950.md` (style)

## Review
Claude, 2026-10-22: merged (no-ff) after fixes on the branch (5c3899b). The dispatcher flagged 16 cited URLs never
opened in the run. The 77 Colombo rows (CBSL Table 32) cite a CBSL URL that returns 404; Claude fetched the real file
the run opened (archives/en/1951_13_Appendix_02_en.pdf) and checked the tea and rubber values: they match, so the URLs
were replaced. 13 note lines and 4 CSV rows (Singapore rubber Sep-Dec 1951, UN MBS Jun 1952) citing unopened URLs were
lowered to [W] and marked. Singapore rubber 1949 monthly averages exactly to the annual 38.19. Not used: the Gazette
pepper per candy (about Rs 874 per cwt at 500 lb, against the UN annual Rs 680 per cwt, inconsistent: [C] for later);
coir has 1951 prices only, so the windfall rule (1949 base) still cannot price it. Conflict to resolve later: the
pepper export duty is dated November 1949 in one note and the Finance Act 1950 in the earlier research file.
