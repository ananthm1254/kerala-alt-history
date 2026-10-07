---
description: Build or refresh the browsable wiki website
---

> Suggested approach only. Use your judgement: change the steps, tools or order if a better way fits the task.

The wiki is built by `tools/build_wiki.py` (set up during bootstrap, 2026-10-07):

1. Add any new entities that need stubs to `wiki/_meta/entities.yaml` (and alternative names under
   `aliases:`), or write pages directly in `wiki/<category>/<slug>.md`. Existing pages are never
   overwritten by the stub generator.
2. Build: `.venv/Scripts/python tools/build_wiki.py` → `site/` (HTML), via `.wiki_build/` (generated
   markdown). Preview: the `wiki` entry in `.claude/launch.json` (`--serve`, port 8000).
3. What the build does: resolves `[[Title]]`/`[[Title|label]]` by title or alias (skipping code),
   auto-links the first mention of known titles in each timeline line and in stub summaries,
   appends "What links here", generates category indexes, list pages (monarchs, dewans, prime
   ministers, elections, wars, acts, treaties, timeline) and a Wanted pages list, and checks every
   Wikipedia link against the API (cache: `wiki/_meta/enwiki_check.json`; unverifiable titles fall back
   to a search link).
4. Fix any MkDocs warnings. Still to add as the story grows: charts from `sim/runs/` embedded on
   pages, per-election and per-government list rows from page frontmatter.
5. Ask the user before setting up GitHub Pages or any publishing.
