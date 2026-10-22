status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude

# T-0033: Electric power in Travancore-Cochin (and India) 1948–1956: capacity, load, sales, shortages

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0033`, branch `agy/T-0033`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **The rule that matters most: every number on an `[S]` line must be on the page it cites.** Download (open) the
  page in this run, search its text, and put the exact phrase that states the number in the CSV's `quote` column (and
  after the line in the notes as `> "..."`). If the phrase is not on the page, the line is `[?]` with what you
  searched. A missing number is fine. An unsupported number fails the task.
- **Copy the exact URL you opened.** For archive.org books, the full text is usually at
  `https://archive.org/download/<identifier>/<file>_djvu.txt`. Download and search that file.
- Real history only. Commit on your branch: `T-0033: power in Travancore-Cochin 1948-56`.

## Scope (the only files you may create or change)
- `research/real-power-travancore-cochin-1948-1956.md` (new)
- `sim/data/manual/power_tc_1948_1956.csv` (new), columns exactly:
  `year,region,measure,value,unit,tag,url,quote,note`
  - `measure` is one of: `installed_mw`, `peak_load_mw`, `units_generated_m`, `units_sold_m`, `consumers`,
    `industrial_share_pct`, `load_shedding`, `tariff_paise_per_unit`, `other`.
  - `region` is `travancore-cochin`, `travancore`, `cochin`, `malabar`, `madras_state` or `india`.
- plus the task status line (set it to `done`) and `collab/reports/T-0033.md`

## What to find (for each year 1948–1956 where possible)
1. Travancore-Cochin: installed capacity; peak (maximum) demand or peak load; units generated and sold; number of
   consumers; the share of industrial consumers; any power cuts, load shedding or waiting lists for industrial
   connections; tariffs.
2. The big industrial users of the Pallivasal system around 1950: FACT, the Indian Aluminium smelter at Alwaye, the
   titanium plant, the rayon plant, cement. Their load in kW or units, if stated.
3. When Sengulam's units came on (dates and MW) and what that did to supply.
4. All-India comparison: installed capacity and units generated in 1950–51 (the First Plan document or the First Plan
   review: `https://archive.org/download/dli.ernet.471571/471571-Review%20Of%20The%20First%20Five%20Year%20Plan_djvu.txt`).

Likely sources (open them and search the text): Travancore-Cochin administration reports and statistical abstracts on
archive.org; the Kerala State Electricity Board's history pages; the Kerala district gazetteers on archive.org
(identifiers `dli.csl.3223` Quilon, `dli.csl.3235` Ernakulam, `dli.csl.3240` Trivandrum, `dli.csl.3246` Trichur,
`dli.csl.3214` Alleppey); Central Water and Power Commission reports; the Planning Commission's First Plan documents;
Lok Sabha answers on eparlib.nic.in.

## Done when
- The research file has a section for each of items 1–4 (with `[?]` and what was searched where nothing was found).
- Every `[S]` CSV row has a `url` and a `quote` containing its number.
- The report lists the URLs opened (count), and confirms that each quote was found on its page.

## Context to read first (only these)
- `research/real/LOOKUP.md`, `research/real-external-finance-1948-1958.md` (the quote style).

## Review
Merged 2026-10-22 by Claude. Claude downloaded every cited page and found all 39 quotes on them; checked the context of the bare-number quotes for 1951 (33,180 kW, 163.834 MU sit in the Travancore-Cochin row). One unsupported date (Sengulam unit 1 on 1 May 1954) marked [?]; the year 1954 stands. Used for A-51m: the 1951 grid load (30 MW) and its growth (8%) are kept, now derived from the data.
