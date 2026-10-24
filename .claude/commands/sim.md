---
description: Run or build a simulation for a specific event (e.g. /sim 1974 football Santosh Trophy, /sim 1961 monsoon failure)
argument-hint: <period> <what to simulate>
---

> Suggested approach only. Use your judgement: change the steps, tools or order if a better way fits the task.


Simulate: **$ARGUMENTS**

1. Run the triage in `sim/SPEC.md` §1. If it is not quantifiable, say so and stop.
2. Check `sim/ENGINES.md` for an engine that covers it. If one exists, run it.
3. If none exists, design the smallest engine that answers the question, following `sim/SPEC.md` §3:
   find real baseline data (and record sources in `sim/data/SOURCES.md`), write the engine and a
   backtest, run the backtest, and register the engine in `sim/ENGINES.md`.
4. Run it with a recorded seed. Save outputs to `sim/runs/<run-id>/` and append to `sim/runs/LOG.md`.
5. Report: the result, its uncertainty range (show percentiles if Monte Carlo), what drove it, and
   suggested narrative consequences. Do not write canon until the user approves.

For sentiment, movements, parties, seat maps and elections, use the politics package (`/politics`).
