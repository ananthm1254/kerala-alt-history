# The press: a monthly newspaper for each simulated month

*Design drafted 2026-10-26. Not canon. Everything here is a suggestion under the CLAUDE.md "your judgement first" rule;
change it if a better way appears and say so.*

## What it is
One **issue per simulated month**, written as the monthly review of a real newspaper: front page, the month's news
section by section, prices, abroad, sport, obituaries, an editorial, letters. It reads as if printed in that month.
It is a **presentation layer over approved canon**, not a source of canon: it adds no events, and every reported fact
traces to the month's timeline file.

Home: `press/YYYY/MM.md` (one file per issue), this design in `press/DESIGN.md`, the skeleton in `press/TEMPLATE.md`,
the checker in `tools/press_lint.py`, the command in `.claude/commands/newsletter.md`.

## The paper
- **Working title: *The Kerala Review*** ("A monthly record of public affairs"). Fictional, English-language, published at
  Trivandrum. (The cover price, "four annas" in the prototype, is a fictional detail; check it against canon currency before the backlog.) It is not any real paper
  (canon already mentions *Malayala Manorama* and *Deepika*; the Review never speaks as them).
  Alternatives for the user: *The Malabar & Travancore Review*, *The Kerala Chronicle*, a Malayalam masthead line under the English one.
- **House line:** moderate, liberal, pro-Constitution, sceptical of every party. Fixed across issues so it reads as one paper.
  Its **opinions are not canon** (editorials and letters may be wrong, partisan or hopeful).
- **Volume and number:** a volume is a calendar year (1947 = Vol. I, 1951 = Vol. V) and the number is the month (the first issue, Aug 1947, is Vol. I No. 8).
- **Date line:** "Trivandrum, 1 August 1951" (the issue goes out in the first days of the *next* month and covers the month).

## The hard rule: what leaves the simulation behind
The reader must never see the machinery. Tested by `tools/press_lint.py`.

| Never printed | Printed instead |
|---|---|
| Event markers (R) (◇) (◆) (S:), run ids, seeds, "draw", "hazard", "multiplier", "probability", "p =", "engine", "threshold" | Nothing; the fact is simply reported |
| Draw outcomes and odds ("0.35 ... a loan with no link") | The event: "Washington offers a wheat loan without conditions" |
| Counts of the Assembly's own bookkeeping (1,131 question notices, 38 divisions) | "More than a thousand questions"; "three walkouts" |
| Index values with a model base ("377, Aug 1939 = 100"), approval ratings, vote *intention* | A cost-of-living index as a paper would print it, only if a real paper of the time would; opinion polls only if canon has a named pollster |
| "Rice stocks 0.7 months", "73% of normal rainfall" | "Stocks are under a month's need"; "the rains have been about three-quarters of the usual" |
| Names of approvals ("approved by the user", "Claude's choice") | Nothing |
| Alternate-history tags in the body | One colophon on the last page (below) |

**Numbers that stay:** anything a newspaper would print and that canon fixes: vote tallies, budget totals (Rs lakh/crore),
prices, dates, casualty counts, census totals, names, titles, places, treaty dates, sports results.

**Colophon (every issue, last page):** "*The Kerala Review* is a work of alternate history. Events from 1 August 1947
onward are fictional." Matches the video rule that the ALTERNATE HISTORY tag always shows.

## Sections (omit any that has nothing this month; never pad with invention)
1. **Masthead and "In this issue"** (volume, number, date, price, one-line contents).
2. **Front page**: lead story (the month's biggest event), two or three secondary stories, a boxed "Cost of living" or "Today's rates" line.
3. **Government and the Assembly**: sittings, bills, divisions, walkouts, ministers, the Speaker; written as parliamentary reporting.
4. **Law and order / the courts**: strikes, police, tenancy cases, trials.
5. **The money page**: budget, Reserve Bank, trade, **Market report** (rubber, pepper, tea, coir, cashew, rice, with direction and size of moves).
6. **Land, rain and food**: monsoon, crops, rice position, ration, floods, epidemics (when a paper would say "health notes").
7. **Abroad**: the world news, tilted to what a Kerala reader cares about (Ceylon, India, Gulf, Malaya, Korea, the powers) plus Kerala's own diplomacy.
8. **India and the neighbours**: relations, border, trade, the Tamil and Kannada taluks, Pakistan.
9. **Schools, health and public works**: education, hospitals, roads, power, the Development Fund's projects.
10. **Letters and Culture**: books, films, festivals, Eid and Onam dates, religion, theatre, music (only canon items; see below).
11. **Sport**: results, tours, Games; "no fixtures of note" is fine.
12. **Obituaries and appointments**: deaths, honours, new posts.
13. **Editorial** (one or two leaders, 300-400 words, clearly opinion).
14. **Letters to the Editor** (two to four, fictional ordinary readers or named canon figures, opinion only, no new facts).
15. **Notices** (official gazette items from canon: Acts assented, public holidays, timetable changes).
16. **A year ago / Ten years ago** (from earlier approved issues or years; one or two lines, with link).
17. **Colophon**.

Length target 2,500-4,000 words; a quiet month may be 1,500. The 1951 files are 5-11 KB, so the paper is a thinning of the
timeline into narrative, not a copy.

## What may be invented (and what may not)
- **Allowed:** the paper's voice, headlines, ordering, ledes, transitions, descriptive colour that is implied by canon
  (a "crowded" gallery on the day of a vote), editorial opinion, letters from fictional minor readers, the paper's own
  staff names. Fictional staff, readers and advertisers go in `press/registry.yaml` so they stay consistent.
- **Not allowed:** a new event, number, date, appointment, death or cause; a direct quote from a named real or canon
  person that is not in canon (use reported speech: "the Finance Minister told the House that ..."); anything that
  contradicts the timeline.
- **Real events** that canon lists as (R) are reported as real, but follow the project rule: no real-world fact is
  stated that the timeline or `research/real/` does not carry. If a headline needs a fact the files lack, list it as a
  question instead (as in the article command).
- **Advertisements and classifieds:** an optional "Advertisements" page of period-style fictional notices, tagged in
  the registry, never carrying a fact about the state. Off by default; useful later for flavour.
- **Pictures:** captions only for now (`*[Photograph: ...]*`). Later the Gemini painting pipeline (`video/pipeline/agy_paint.py`)
  can make period-style plates; use public-domain or generated art only.

## How an issue is made (pipeline)
1. **Gate:** the source `timeline/YYYY/MM.md` has `status: approved` (draft months do not get an issue; a draft one is
   marked `status: draft` and only for preview).
2. **Brief:** read the month file; take `Headlines`, then the dated items in every section; drop `Indicators` and
   `Draws and decisions` tables except the plain facts they contain (price, rate, rainfall) in plain words. A small
   extractor can be added later (`tools/press_brief.py`, not written yet); for now the writer does it by reading.
3. **Draft:** in the `TEMPLATE.md` shape. Each story ends with a hidden source comment `<!-- src: Government and politics, 25 July -->` so audits can check it.
4. **Lint:** `python tools/press_lint.py press/1951/07.md` (forbidden markers, required frontmatter, the source being approved,
   source comments present).
5. **Continuity check:** compare dates and names with the month file (the `continuity-auditor` can do a batch;
   otherwise inline). Any number printed must exist in the month file.
6. **Build:** `tools/build_wiki.py` can pick up `press/**` later as a section; each issue links the previous and next
   issue and the month's timeline page. A print layout (two columns, serif, small caps) is a CSS job, and a PDF or
   page-image export is possible with Playwright, which the cloud box already has.
7. **Log:** one line in `state/decisions.md` per batch ("issues 1947-08 to 1948-12 drafted"), and the user approves
   the format on the first issue before the backlog is written.

## Cost and batching (subagent budget)
The CLAUDE.md cap is 6 Sonnet/Opus spawns per session, so do **not** spawn a writer per issue.
- Prototype and review the format inline (one issue, July 1951, is in `press/1951/07.md`).
- Backlog (Aug 1947 to Dec 1951, 53 issues): the user's local setup, one `writer` per year (about 5 spawns) or
  inline in a loop, with `scout` (Haiku) running the linter and fixing mechanical issues.
- Going forward, one issue is written in the same session that approves the month.

## Open decisions for the user
1. The paper's name and house line (above).
2. Backfill all 53 issues now, or start from one year (suggest 1951 as the pilot since it is the freshest and the richest).
3. Reader-facing links: keep `[[wiki links]]` (navigable) or strip them in the print view (suggest: keep, style as footnote-style "see also").
4. Whether to add the advertisements page and generated plates.
5. Malayalam masthead or headline lines (suggest: a Malayalam masthead strip only; body in English).
