status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: R-A2 (sim/design/D8-build-phase-A.md); research only, can run alongside any code task; needed by T-0039

# T-0038: Kerala vital rates and age structure 1951–2011 (for the cohort model's backtest)

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0038`, branch `agy/T-0038`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **The rule that matters most: every clause of an `[S]` line must be on the page it cites.** Open the page or
  file in this run, and put the exact phrase or table row that states the number in `quote`. If not found: `[?]` and
  what you searched. A missing number is fine. An unsupported number fails the task.
- **Copy the exact URL you opened.** For spreadsheets or PDFs, give the file URL and the table and row in `note`.
- Real history only. Commit on your branch: `T-0038: Kerala vital rates and age structure 1951-2011`.

## Scope (the only files you may create or change)
- `research/real-kerala-vital-rates-1951-2011.md` (new)
- `sim/data/manual/kerala_vital_rates.csv` (new), columns exactly:
  `year,region,measure,age_group,sex,value,unit,tag,url,quote,note`
  - `measure`:
    - `cbr`, `cdr`, `imr`, `tfr`, `asfr` (age_group 15-19 … 45-49);
    - `asdr` (age-specific death rate; age_group 0, 1-4, 5-9 … 85+);
    - `e0` (life expectancy at birth), `mean_age_marriage_f`, `sex_ratio`.
  - `region`: `kerala`, `travancore-cochin`, `malabar`, `india`, `sri_lanka`.
  - `sex`: `f`, `m`, `t`.
- `sim/data/manual/kerala_census_age.csv` (new), columns exactly:
  `year,region,age_group,sex,persons,tag,url,quote,note`
  - Census age distributions in 5-year groups for 1951, 1961, 1971, 1981, 1991, 2001, 2011 (Kerala; and
    Travancore-Cochin plus Malabar for 1951 if Kerala is not given).
- `sim/data/manual/kerala_census1961_edu_activity.csv` (new), columns exactly:
  `region,sex,age_group,education,activity,persons,tag,url,quote,note`
  - The Census 1961 (or 1971) cross-table of educational level by economic activity for Kerala, if it can be found.
    Otherwise an empty file with the header, and a note in the research file on what was searched.
- plus the task status line (set it to `done`) and `collab/reports/T-0038.md`

## Why
**The use.** The deep simulation's cohort kit (`sim/design/D8-build-phase-A.md` A-5a) must reproduce real Kerala
from 1951 to 2011, using real rates.

**The backtest bar.** Total population within 3% at every census, and the 0–14 share within 2 points. That needs
the real rates (SRS from 1970–71; census-based estimates before) and the real census age tables.

## What to find
1. **SRS Kerala** (1970–2011): CBR, CDR, IMR, TFR every year. ASFR by 5-year age group and ASDR by age and sex at
   least every five years (SRS statistical reports and *SRS Based Abridged Life Tables*).
2. **Before SRS** (1951–1970): Kerala or Travancore-Cochin estimates of birth and death rates. Sources: census
   actuarial reports, *Kerala Economy* (DES), Zachariah's demographic studies (CDS, Thiruvananthapuram), and the
   UN study *Poverty, Unemployment and Development Policy: a case study of selected issues with reference to Kerala*
   (1975).
3. **Census age tables** (5-year groups by sex) for Kerala 1961–2011, and Travancore-Cochin plus Malabar district
   for 1951.
4. **Life expectancy at birth** by sex in Kerala, by decade.
5. **Sri Lanka**: CBR, CDR and TFR 1950–1980 (comparator only; UN or Sri Lanka Registrar General).
6. **The Census 1961 education × activity table** for Kerala (item 3 of Scope).

**Likely sources:**
- censusindia.gov.in (tables C-13 and C-14 age data; the SRS statistical reports PDFs);
- the archive.org Census 1951 and 1961 volumes (Travancore-Cochin, Madras, Kerala);
- CDS working papers (cds.edu);
- Kerala Economic Review statistical appendices (spb.kerala.gov.in);
- the UN Demographic Yearbook.

## Done when
- The research file has one section per item 1–6, with `[?]` and what was searched where nothing was found.
- Every `[S]` CSV row has a `url` and a `quote` containing its number.
- The report gives the counts of rows per measure and per census year, and confirms each quote was found on its
  page.

## Context to read first (only these)
- `research/real/LOOKUP.md`
- `sim/data/manual/census.csv` (the existing pre-1951 census rows; do not change it)

## Review
Merged 2026-10-24 by Claude, with corrections. The first run hit agy's one-hour limit with nothing written (1.90
M tokens); a 0.24 M follow-up wrote the files from what it had downloaded. Checked: the census totals 1961-2001
match the real censuses; 1971-2001 groups sum to the totals; 1961 groups fall 1.43 M short (lowered to [W]); 1951
is the 10% sample in ten-year groups; 2011 ages missing. The SRS series were checked against the PDF's text
(the IMR column is scattered by the text layer; read in order it matches). Labels normalised to the spec. The
education x activity table was not found (a scanned image). Corrections are listed at the end of the research file.
