status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: R-U1 part 2 (sim/design/D9-urban.md §4.4a, §7); research only; needed by the D-urban engine (phase D)

# T-0047: Sourced profiles of the eleven starting cities, around 1947–1951

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0047`, branch `agy/T-0047`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **The rule that matters most: every clause of an `[S]` line must be on the page it cites.** Open the page in
  this run and quote the phrase. Do not add details the page does not state. Not found: `[?]`. A thin profile is
  fine. An unsupported line fails the task.
- **Write as you go (T-0038 lesson, 2026-10-24).** A run is cut off after one hour, and anything not written is lost.
  Work city by city: after each city, write its YAML, add its section to the research file and `git commit`.
  Spend at most about 10 minutes searching for any one city; then leave keys empty or `[?]` and move on. Do not
  write helper scripts to scrape search engines.
- **Real history only, as of about 1947–1951** (the starting point). Later facts go under a separate heading,
  "later (real world, for comparison only)".
- **The alternate history is not your business here.** Do not read or use `canon/` or `timeline/`. The only
  project files you read are the ones in "Context".
- Commit on your branch: `T-0047: city profiles 1947-51`.

## Scope (the only files you may create or change)
- `sim/places/cities/<id>.yaml` (new), one per city, ids exactly:
  `trivandrum`, `cochin`, `calicut`, `quilon`, `mangalore`, `thrissur`, `alappuzha`, `cannanore`, `tellicherry`,
  `kottayam`, `palakkad`.
- `sim/places/cities/README.md` (new, the format below, 30 lines at most)
- `research/real-city-profiles-1947-1951.md` (new: the sources and quotes for every YAML line)
- plus the task status line (set it to `done`) and `collab/reports/T-0047.md`

## The YAML format (exactly these keys; leave a key as `[]` or `null` when nothing is found)
```yaml
id: cochin
wiki: "Cochin"                       # the project's page title (wiki/places/cochin.md exists; read its title only)
names_by_era: [{name: "Cochin", from: null, note: "..."}]
baseline_1951:
  population: {value: null, scope: "city proper | agglomeration", tag: "[S]", src: 1}
  area_sq_mi: {value: null, tag: "[?]", src: null}
  communities: [{group: "Christian", share_pct: null, tag: "[?]", src: null}]
  languages: []
functions:                           # what the city was for, each with a one-line evidence quote reference
  - {function: port, evidence: "harbour opened to ocean ships in 19xx", tag: "[S]", src: 2}
economic_base: []                    # main industries and trades, each with tag and src
institutions: []                     # colleges, hospitals, port trust, newspapers, big firms, courts: {name, kind, founded, tag, src}
culture: []                          # festivals, art forms, sports clubs and grounds, crafts: {name, kind, month_or_season, tag, src}
politics: []                         # party strongholds, unions, community organisations strong there: {item, tag, src}
links: []                            # rail, road, ports, waterways: {link, tag, src}
rivalries_pairings: []               # documented rivalries or pairings with other cities: {with, about, tag, src}
later_real_world: []                 # comparison only (after 1951)
sources:                             # numbered; src fields above point here
  1: {url: "...", quote: "..."}
```

## Context to read first (only these)
- `sim/design/D9-urban.md` §4.4a (why; do not edit it)
- The **first heading line only** of each `wiki/places/<id>.md`, for the `wiki` title
- `research/real/LOOKUP.md`

## Done when
- Eleven YAML files load with `yaml.safe_load`.
- Every non-null value has a `tag` and every `[S]` has a `src` whose source has a URL and a quote.
- The report gives, per city, the counts of `[S]` and `[?]` lines.

## Review
**Claude, 2026-10-24: accepted after two verification passes.**
- **First run (agy, 0.61 M tokens).** It used only web search and quoted search summaries as if they were the pages.
  The dispatcher's URL check flagged 56 of 60 URLs.
- **Follow-up (agy, 0.29 M).** It verified seven cities by fetching each page, then hit agy's weekly quota. Claude
  spot-checked four of its quotes against raw Wikipedia pages: all genuine.
- **Researcher subagent (Sonnet).** It verified cannanore, tellicherry, kottayam and palakkad: 11 lines downgraded
  to `[W]`, none deleted.
- **Final counts.** 135 `[S]`, 47 `[W]`, 11 `[?]`. All 11 files load, and every `[S]` line has a quoted source.
- **Conflicts between sources are recorded in the research file**, for the phase-D writers to resolve:
  - Tellicherry factory: 1694 or 1708;
  - Victoria College: 1866 or 1888;
  - Malayala Manorama: 1888 or 1890;
  - Palakkad Junction: 1861 or 1898.
