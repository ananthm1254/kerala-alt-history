---
name: month-pages
description: Turn a reviewed steering run into the twelve draft month pages timeline/YYYY/01–12 — digests, a writers' brief whose fixed points carry the halts' answers and the settled contents of each impactful bill (Act titles, names, figures, canon decisions, what never happens), writer subagents, and a review (page lint, meta phrasing, void real-Kerala lines, hidden items, the dead, missing events, figures against the run, front matter), with open points kept out of the page bodies. Use in phase 5 of the year cycle (skill simulate) or to redraft a month after a rerun.
argument-hint: <year>
---

# Month pages from a run

The run is the authority for simulated items; the fact-checked `research/real/YYYY.md` for real ones; the halts' answers and the
review's page wording for what the user decided. The writer adds prose, not facts. Models: `timeline/1959/` and the brief
`collab/scratch/1959-months/BRIEF.md`. The 1952-58 version is in `collab/archive/skills-pre-1960/`.

## Steps
1. **Skeletons:** `python tools/month_plan.py YYYY-MM` for each month, if missing.
2. **Digests:** `python tools/month_digest.py RUN` (the run id) → `collab/scratch/YYYY-months/YYYY-MM.md`.
3. **The brief** (`collab/scratch/YYYY-months/BRIEF.md`). Sources, and only these: the digests, approved canon (`_year.md`, the steering
   file, `state/decisions.md`, the halts file), the real-world file, the run review. The **fixed points** are Claude's, written so writers
   don't invent:
   - **Government:** the head of state, the PM, the ministers named, the Speaker, the seat count, deaths and by-elections (or none).
   - **Each halt's answers as facts of the world**, never as "the user decided": the measures and their dates, debates held, bills
     withdrawn or deferred, budget figures.
   - **The settled contents of each impactful Act** (scope, rates, thresholds, who administers, penalties, commencement) and its Act
     number and assent date. Routine Acts: titles only.
   - **Act short titles** for catalogue labels and the year's Act and Ordinance count.
   - **Numbers that must match:** the budget line (give a deficit before and after the year's new taxes until A7), the Annual Plan by
     head, election results, year-end indicators (poverty as the 12-month mean, unemployment from the labour engine).
   - **The review's page wording** for engine text faults (a vote misreported, a stall "finished" next month).
   - **The real-world items' fates** (kept, altered, void, news only). Void real-Kerala events never appear as happening; never write
     "the Indian state of Kerala" or a Travancore-Cochin or Madras ministry as this world's.
   - **Never written as happening:** a list (draws the user declined, real events that are void here, measures that take effect later).
   - Names come only from the run, the registries, approved canon and the research file. Unsure details are left out and listed as
     open points.
   - **Words never used in the body** (only under "Draws and decisions"): run, digest, engine, simulation, seed, draw, halt, steer,
     lever, parameter, user, Claude, proposal, and the hidden-actor terms (covert, CIA, KGB, Soviet funds).
4. **Writers:** `writer` subagents, about four months each (A Jan-Apr, B May-Aug, C Sep-Dec). Each reads only the brief, its digests,
   its months of the real-world file and its correlation table, one model page and its skeletons. Stop and report at about 150k tokens.
   Reply in under 30 lines: the months written and the **open points**, which go to `collab/scratch/YYYY-months/OPEN-POINTS.md`, never into
   the page bodies. Every simulated item is cited `(S: RUN, Mon)`; `(R)` only for `[S]` lines of the real-world file.
5. **Review** (Claude):
   - `python tools/page_lint.py YYYY` first (meta phrases, hidden terms, the dead, front matter, figures against indicators, wikilinks).
   - Grep for void real-Kerala lines ("Indian state", "Travancore-Cochin government", "EMS ministry" as this world's) and for "Open
     points" or editorial notes in bodies; move them out.
   - **Missing events:** each halt answer, each impactful Act's assent, each draw and decision appears in its month; nothing announced
     "for August" that never happens.
   - **Timing:** a decision month is not an introduction month (check the bill history).
   - **Figures** against the digest and the brief.
   - **Front matter:** parse every page's YAML: `title`, `status: draft`, `sim_runs`, `real_sources`, `decisions`, `storylines`.
   - **Links:** titles agree with the wiki pages and the brief's Act titles.

   Fix inline; re-brief a writer only for a whole month.
6. **"Draws and decisions"** closes each page: the month's alternate draws with their p, and the decisions taken that month, "a proposal
   for the user, approved DATE" (year-approve rewords these at approval).
7. **Commit** ("YYYY month pages drafted (01-12, status draft) from RUN …").

## Notes
- The batch overview and "Decisions for you" in `_year.md` are Claude's own (skill simulate, phase 6).
- Act papers (skill bill-paper) come at approval, not here.
