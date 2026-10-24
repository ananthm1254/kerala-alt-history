# Style Guide

*A starting convention. Claude Code may refine or replace it; if it does, update this file.*

## Timeline entries
- Pre-1947: one file per year, `timeline/1802.md`.
- 1947 onward: one file per month, `timeline/1953/04.md`, plus a year file `timeline/1953/_year.md` (the year
  proposal, then the overview). From 1947 the month format is the template `timeline/_templates/month.md`,
  instantiated by `tools/month_plan.py` with only the sections due that month (`sim/MONTHLY.md` §4). It supersedes
  the short example below, which shows the line style.
- Format:

```markdown
---
period: 1953-04
summary: One-line summary of the month.
sim_runs: [econ-1953-04, elec-1953-gen]
---

# April 1953

## Politics
- **3 April** (◆) The [[Pattom Thanu Pillai]] ministry survives a no-confidence motion, 61–52. (S: elec-1953-gen)

## Economy
- (S) Quarterly GDP growth 0.8%; rice price index 112 (econ-1953-04). Coir exports fall after …

## Society · Culture · Sport · Infrastructure · Environment · Foreign relations
…
```

## Wiki pages
- Location: `wiki/<category>/<slug>.md`. Slug = lowercase, hyphens: `kerala-constitution-act-1932`.
- Categories: `people, wars, battles, acts, treaties, elections, governments, parties, places,
  institutions, economy, society, religion, culture, sport, science, infrastructure, disasters,
  organisations, lists`.
- Frontmatter:

```yaml
---
title: Kerala Constitution Act, 1932
type: act            # matches category
date: 1932-03-14
status: alternate    # real | altered-real | alternate
related: [chithira-thirunal, legislature-of-kerala]
sim_runs: []
---
```

- **Articles follow Wikipedia's format and style exactly** (user instruction, 2026-10-17). In order:
  1. `# Title`, then an optional hatnote: a short italic line ending in `{: .hatnote }` on its own line.
  2. An **infobox** floated right:
     `<div class="infobox" markdown="1">`, `<div class="infobox-title">…</div>`, optional
     `<div class="infobox-sub">…</div>` group headers, and two-column `| | |` tables. Close it with `</div>`.
  3. A **lead** of one to three paragraphs that opens with the bolded title and summarises the whole article.
  4. Sections in Wikipedia order. For wars: Background, Course of the war, Aftermath. For people: Early
     life, Career, Death, Legacy. For acts and treaties: Background, Provisions or Terms, Aftermath. Then See also, Notes and References.
  5. **Citations** as footnotes `[^key]`, listed after a `## References` heading that holds the marker
     `{{references}}`. Every number cites a real source or a sim run id.
  - Write in an encyclopaedic, neutral, past-tense register: no bullet-point prose in the body, and no (R)/(◆) markers
    in articles. The status chip under the title and a Notes section say what is alternate.
  - The site theme (`tools/wiki.css`) imitates Wikipedia's Vector 2022 skin: Contents on the left, serif
    headings, and a grey infobox. Red links mark pages not yet written.
  - Template: `wiki/wars/second-anglo-mysore-war.md`. Older pages written before 2026-10-17 are still in the old format and
    should be converted when next touched.
- Link with `[[Page Title]]` (Obsidian style). A link to a page that does not exist yet is fine;
  it goes onto the "wanted pages" list. Alternative names go in the page's `aliases:` frontmatter
  or in `wiki/_meta/entities.yaml` → `aliases:`; the build then links them too.
- Extra frontmatter in use: `born`, `died` (people), `tags` (e.g. `monarch-travancore`, `dewan`; the
  list pages are generated from these), `guide: true` (baseline item not yet confirmed by
  simulation), `stub: true` (remove when the article is written).
- Superseded pages are moved (never deleted) to `wiki/_archive/`, which the build skips. Put the old title in
  the replacing page's `aliases:` (and remove or replace its `entities.yaml` entry) so old links still resolve and
  no stub is regenerated. Example: the 1855 slavery stub, replaced by [[Emancipation Proclamation (1850)]].
- Build/preview: see `.claude/commands/build-wiki.md`.
- Neutral encyclopaedic tone. In-universe voice: write as a Wikipedia editor in 2026 of this world.
- Real-history pages that are unchanged can be short, with a note "As in our history" and a link to
  the real Wikipedia article.

## Numbers
- Every number in an article cites its source: a real source (`research/`) or a sim run id.
- Currency: state the unit (Travancore fanam/rupee before 1947; decide the Kerala currency after).
