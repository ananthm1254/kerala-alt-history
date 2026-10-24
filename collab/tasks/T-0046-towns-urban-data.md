status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: R-U1 part 1 (sim/design/D9-urban.md §7, D8); research only; needed by T-0043

# T-0046: Towns and urbanisation data: 1951 towns, city populations 1961–2011, municipal finance, urban–rural gaps, agglomeration estimates

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0046`, branch `agy/T-0046`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **The rule that matters most: every clause of an `[S]` line must be on the page it cites.** Open the page or
  file in this run, and put the exact phrase or table row stating the number in `quote`. Do not add dates, causes
  or names the page does not state. Not found: `[?]` and what you searched. A missing number is fine. An
  unsupported number fails the task.
- **Copy the exact URL you opened.** For archive.org books, use the full-text file
  `https://archive.org/download/<identifier>/<file>_djvu.txt`.
- **Write as you go (T-0038 lesson, 2026-10-24).** A run is cut off after one hour, and anything not written is lost.
  Work item by item: after each numbered item, append its rows to the CSV, add its section to the research file and
  `git commit`. Spend at most about 10 minutes searching for any one item; then write `[?]` with what you searched
  and move on. Do not write helper scripts to scrape search engines.
- Real history only. Commit on your branch: `T-0046: towns and urbanisation data`.

## Scope (the only files you may create or change)
- `research/real-towns-urbanisation-1951-2011.md` (new)
- `sim/data/manual/towns_1951.csv` (new), columns exactly:
  `town,district_1951,state_1951,status,population,area_sq_mi,tag,url,quote,note`
  - `status`: `municipality`, `town`, `cantonment`, `town_panchayat` or `other`.
  - `state_1951`: `travancore-cochin`, `madras` (Malabar and South Kanara districts).
- `sim/data/manual/urban_series.csv` (new), columns exactly:
  `year,region,measure,value,unit,tag,url,quote,note`
  - `measure`: `urban_share_pct`, `urban_population`, `towns_count`, `city_population` (the city named in `note`),
    `municipal_revenue`, `municipal_expenditure`, `property_tax`, `urban_mpce`, `rural_mpce`, `urban_wage`,
    `rural_wage`, `agglomeration_elasticity`, `other`.
- plus the task status line (set it to `done`) and `collab/reports/T-0046.md`

## What to find
1. **Census 1951: every town** in Travancore-Cochin and in the Malabar and South Kanara districts of Madras, with
   its population and status (municipality or other), and the urban share by district.
   - Sources: the Census of India 1951 volumes for Travancore-Cochin and Madras (archive.org), and the district
     census handbooks.
2. **Populations by census year (1961, 1971, 1981, 1991, 2001, 2011)** for: Thiruvananthapuram, Kochi (and
   Ernakulam, Mattancherry, Fort Kochi where given separately before 1967), Kozhikode, Mangaluru, Kollam, Thrissur,
   Alappuzha, Kannur, Thalassery, Kottayam, Palakkad.
   - The city proper and the urban agglomeration, kept separate (`note`).
3. **Kerala's urban share** 1961–2011, with the number of statutory towns and census towns in each census. Say
   what each census says caused any jump (quote it).
4. **Municipal finance** around 1955–1965 for any Travancore-Cochin or Kerala municipality, or the state total:
   revenue by head (property tax, profession tax, grants), and expenditure.
5. **Urban and rural** monthly consumption per head (NSS rounds in the 1950s–60s, Kerala or Travancore-Cochin), and
   urban and rural wages for comparable work.
6. **Agglomeration**: published estimates of the elasticity of productivity or wages with respect to city size.
   - At least two review or meta-analysis sources, with their ranges.
   - Any estimate for Indian cities, labelled as such.
   - Quote the range exactly.

## Done when
- The research file has one section per item 1–6, with `[?]` and what was searched where nothing was found.
- Every `[S]` CSV row has a `url` and a `quote` containing its number.
- The report gives row counts per item and confirms each quote was found on its page.

## Context to read first (only these)
- `research/real/LOOKUP.md`
- `research/real-power-travancore-cochin-1948-1956.md` (the quote style)
- `sim/design/D9-urban.md` (why this is needed; do not edit it)

## Review
**Claude, 2026-10-24: accepted after one follow-up.**
- **First run.** The 1951 towns (124, all with quotes) and the Census 2011 city series were good. Each district's
  town populations add up to its census urban total, with these exceptions:
  - Trichur is 32,692 over: exactly the three supplementary towns (Cranganur, Thrippunithura, Njarackal), which the
    district total leaves out;
  - Kottayam is 6 under and Malabar 5 over: reading slips not traced to a row.

  But the rows for the 1961–2011 urban share, the NSS consumption, the wages and the India agglomeration elasticity
  cited pages that were never opened (the URLs only appeared inside the script that wrote the CSV). The dispatcher's
  URL check now counts only URLs a tool fetched.
- **The follow-up** sourced each of these from a page it opened:
  - urban population and share from the State Planning Board's Economic Review 2011, ch. 2;
  - NSS from DES Kerala (1989) p. 19;
  - elasticities from Chauvin et al. (NBER w22002: India 0.076), Melo et al. (mean 0.058) and Combes and Gobillon
    (IZA DP 8508: 0.04–0.07, about 0.02 with controls).

  The wages are `[?]`, and the 1961, 1971 and 2011 town counts are `[?]`. Measure names now follow the spec.
- **Checks.** Claude checked the elasticity quotes in the downloaded papers, and the NSS row on the page image.
  From the same table Claude added the NSS 28th round (1973–74) and 38th round (1983) rows (rural/urban 44/56 and
  145/176).
- **Tokens:** 1.12 M first run plus the follow-up (see usage.csv).
