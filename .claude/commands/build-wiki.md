---
description: Build or refresh the browsable wiki website
---

> Suggested approach only. Use your judgement: change the steps, tools or order if a better way fits the task.


1. If not set up yet: set up **MkDocs Material** (or Quartz if the user prefers) with:
   - wikilink support (`mkdocs-roamlinks-plugin` or `mkdocs-ezlinks-plugin`)
   - backlinks ("What links here")
   - search
   - category index pages generated from frontmatter `type`
   - list pages: Monarchs, Prime Ministers, Elections, Wars, Acts, Treaties, and a year-by-year timeline index
   - charts from `sim/runs/` outputs embedded as images or Plotly HTML
   - a "Wanted pages" list (links with no target)
2. Build with `mkdocs build` and fix any warnings.
3. Ask the user before setting up GitHub Pages or any publishing.
