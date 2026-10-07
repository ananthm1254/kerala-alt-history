---
description: Write or expand a full Wikipedia-style article
argument-hint: <topic>
---

> Suggested approach only. Use your judgement: change the steps, tools or order if a better way fits the task.


Write a full article on **$ARGUMENTS** following `canon/style-guide.md`.

1. Grep `timeline/`, `wiki/` and `sim/runs/` for everything about the topic. Do not invent canon:
   if the article needs a fact that is not in canon, list it as a question for the user or mark it
   `[to be decided]`.
2. Pick the right category folder and slug. If a stub exists, expand it.
3. Write: lead, infobox, the sections that fit, See also. Link generously with `[[…]]`.
4. Include charts or tables from simulation outputs where useful (link the run id).
5. Add backlinks: append a `[[link]]` to this page in the most relevant related pages.
6. Commit: `git commit -m "wiki: <slug>"`.
