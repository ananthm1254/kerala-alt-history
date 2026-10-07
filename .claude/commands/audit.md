---
description: Check continuity across timeline, wiki, state and simulations
argument-hint: [optional period range, e.g. 1947-1960]
---

> Suggested approach only. Use your judgement: change the steps, tools or order if a better way fits the task.


Use the `continuity-auditor` agent on **$ARGUMENTS** (or everything if empty).

It should check:
- people: ages, dead people reappearing, offices held by two people at once
- dates: events out of order, weekdays, reigns/terms that overlap
- numbers: canon numbers that don't match sim run outputs; world-state that doesn't match the latest runs
- links: broken `[[links]]`, pages with no inbound links, wanted pages (linked but missing)
- storylines: open storylines not touched for 10+ years of simulated time
- butterfly rules: events that break an approved rule

Report issues grouped by severity, with file paths and proposed fixes. Fix only after approval.
