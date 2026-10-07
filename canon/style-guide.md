# Style Guide

*A starting convention. Claude Code may refine or replace it; if it does, update this file.*

## Timeline entries
- Pre-1947: one file per year, `timeline/1802.md`.
- 1947 onward: one file per month, `timeline/1953/04.md`.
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

- Body sections (use those that fit): lead paragraph (bold the title), infobox table, Background,
  Course/Provisions, Aftermath/Reception, Legacy, See also, Notes.
- Link with `[[Page Title]]` (Obsidian style). A link to a page that does not exist yet is fine;
  it goes onto the "wanted pages" list. Alternative names go in the page's `aliases:` frontmatter
  or in `wiki/_meta/entities.yaml` → `aliases:`; the build then links them too.
- Extra frontmatter in use: `born`, `died` (people), `tags` (e.g. `monarch-travancore`, `dewan`; the
  list pages are generated from these), `guide: true` (baseline item not yet confirmed by
  simulation), `stub: true` (remove when the article is written).
- Build/preview: see `.claude/commands/build-wiki.md`.
- Neutral encyclopaedic tone. In-universe voice: write as a Wikipedia editor in 2026 of this world.
- Real-history pages that are unchanged can be short, with a note "As in our history" and a link to
  the real Wikipedia article.

## Numbers
- Every number in an article cites its source: a real source (`research/`) or a sim run id.
- Currency: state the unit (Travancore fanam/rupee before 1947; decide the Kerala currency after).
