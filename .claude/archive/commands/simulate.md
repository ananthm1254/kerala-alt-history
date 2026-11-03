---
description: Simulate the next period of history (e.g. /simulate 1953-04, /simulate 1802, /simulate 1960-1965)
argument-hint: <period>
---

Simulate the period **$ARGUMENTS** in this world.

What the result should achieve:
- the real-world baseline for the period is researched and accurate;
- events across all domains (see CLAUDE.md goals) are proposed, each with a cause and a marker;
- anything measurable is quantified by simulation — run existing engines and build new ones
  whenever you judge an event needs it;
- the user sees a short, scannable proposal with the key decision points before it becomes canon;
- once approved: timeline, current state, storylines and wiki pages are updated and committed.

A workflow that tends to work (adapt, reorder or replace it as you see fit):
load the current state → research the real period → draft events → triage and run simulations →
present the proposal and stop for the user → write it all up and commit.

Choose the level of detail that fits the period: a quiet year may need a page; a war or election
month may need daily detail and several simulations.

**From 15 August 1947 the simulation is monthly:** follow `sim/MONTHLY.md`. In short:
- the year is the unit of approval;
- `tools/month_plan.py --year YYYY` gives the year's schedule and its decision points;
- `research/real/YYYY.md` holds the real world and its correlation table;
- a year proposal goes to the user;
- `tools/month_plan.py YYYY-MM` writes each month's skeleton from the calendar (`sim/calendar/`);
- the engines to build are listed in `sim/ENGINES-ROADMAP.md`.
- **Politics:** step the politics engine every year (or month) and hold elections when due. Its proposals go into
  the year proposal. See `/politics` and `sim/kerala_sim/politics/README.md`.
