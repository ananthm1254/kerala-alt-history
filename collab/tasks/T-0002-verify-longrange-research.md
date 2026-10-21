status: claimed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-21 by Claude

# T-0002: Verify the long-range research notes (R-0001) against the web

## Goal
The eight research notes from R-0001 tag most lines `[S]` but contain no URLs, and some citations are invented
(see `research/_briefs/R-0001-review.md`). Make the tags honest: every line kept as `[S]` must have a source you
actually opened in this run.

## Scope (the only files you may create or change)
- `research/real-1949-1955-korea-boom.md`
- `research/real-ceylon-srilanka-1948-2009.md`
- `research/real-1955-1975-kerala-india.md`
- `research/real-gulf-migration-1970-2025.md`
- `research/real-industry-comparators-1960-1995.md`
- `research/real-it-finance-1965-2025.md`
- `research/real-kerala-misc-1950-2025.md`
- `research/real-electoral-systems-mmp.md`
- `research/data/`

## Steps
1. Read `research/_briefs/R-0001-review.md` first and apply its findings (fix the Kuwait dates, remove the invented
   case and the "Kerala Legislative Assembly 1950" citation, record the Rs 280/425 lakh Rajya Sabha figure).
2. Go through the files **in the order listed in Scope** (the first two matter most). For each `[S]` line, search the
   web and open a source. Then do one of the following:
   - **Confirmed:** keep `[S]` and add the URL in brackets at the end of the line.
   - **Different value found:** correct it, keep `[S]` with the URL, and add `(was: <old value>)`.
   - **Not found after a reasonable search:** change the tag to `[W]` (if it is plausible and sourced only to a book) or
     `[?]`.
   - **Citation does not exist:** delete the citation, tag `[?]`, and list it under "Removed citations" at the end of the
     file.
3. Do the same for each CSV: put a URL in the `source` column, or set `tag` to `W` or `?`.
4. Never invent a URL. Never mark `[S]` from memory. Only a page you fetched in this run counts.
5. **Work alone, one file at a time.** Do not invoke subagents (a first run on Sonnet spent its whole quota on four
   parallel subagents and saved nothing). After finishing each file, commit it on your branch
   (`T-0002: verify <file>`) so progress survives a quota stop. Say in the report which files are done.
6. Every URL you write must be one you opened with your web tools in this run; Claude cross-checks the URLs in
   the files against your tool log.

## Done when
- Every `[S]` line in the files you finished carries a URL you fetched.
- The report gives, per file, the counts before and after for `[S]`, `[W]`, `[C]` and `[?]`, and lists every value you
  changed.

## Checks to run
- none (Claude spot-checks your URLs afterwards)

## Context to read first
- `AGENTS.md`, `collab/PROTOCOL.md`, `research/_briefs/R-0001-review.md`,
  `research/_briefs/antigravity-longrange-research.md`

## Review
